"""Regulus audio for newly authored plans, synthesised independently at each player speed.

Each clip is level-matched against the Lili recording of the same text at the
same player speed (the reference master_preview uses), content-addressed and
cached, so a rerun synthesises nothing. Speeds are never stretched from one
another: normal, slow and careful (slow with phrase pauses) are each their own
synthesis; a one-word text's careful clip is its isolated slow recording.
"""
import dataclasses
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.append(str(HERE))

from regulus_preview import REVISION, SCALES  # noqa: E402
from synthesize import collect  # noqa: E402
from voice_levels import ENCODER, decode, encode, match_level, speech_level  # noqa: E402

# Player speed, Regulus mode.
SPEEDS = (('normal', 'normal'), ('slow', 'slow'), ('careful', 'words'))


class RenderError(Exception):
    def __init__(self, text, mode, reason):
        super().__init__('Regulus could not render %r (%s): %s' % (text, mode, reason))
        self.text, self.mode, self.reason = text, mode, reason


@dataclass(frozen=True)
class Deferred:
    done: tuple
    remaining: tuple


def scale(mode):
    return SCALES['slow'] if mode == 'words' else SCALES[mode]


def model_dir(environ):
    """The installed Regulus model directory, as fetch_regulus resolves it."""
    import fetch_regulus
    return fetch_regulus.default_root(environ)


def asset_name(text, mode, reference):
    config = dict(mode=mode, length_scale=scale(mode), revision=REVISION, reference=reference, encoder=ENCODER)
    return hashlib.sha256(json.dumps([text, config], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:24] + '.mp3'


def jobs(text, lili_speeds):
    """(speed, mode, Lili reference, asset file) for each separately synthesised speed of text."""
    one_word = len(text.split()) == 1
    return tuple((speed, mode, lili_speeds[speed]['assets'][text],
                  asset_name(text, mode, lili_speeds[speed]['assets'][text]))
                 for speed, mode in SPEEDS if not (one_word and speed == 'careful'))


def process_synth(executable, work):
    """`executable MODE OUT.wav`, text on stdin: the process seam ($VOCAB_REGULUS_SYNTH)."""
    def synth(text, mode):
        fd, name = tempfile.mkstemp(suffix='.wav', dir=work)
        os.close(fd)
        wav = Path(name)
        subprocess.run([executable, mode, str(wav)], input=text.encode('utf-8'), check=True)
        return wav
    synth.parallel = True
    return synth


@lru_cache(maxsize=1)
def _engine(directory):
    from regulus_preview import load_engine
    return load_engine(Path(directory))


def model_synth(directory, work):
    """The in-process Regulus model of directory, loaded once."""
    def synth(text, mode):
        from regulus_preview import synthesize_pcm, write_wav
        engine, rate = _engine(str(directory))
        fd, name = tempfile.mkstemp(suffix='.wav', dir=work)
        os.close(fd)
        wav = Path(name)
        write_wav(wav, synthesize_pcm(engine, text, mode), rate)
        return wav
    return synth


def default_synth(work):
    exe = os.environ.get('VOCAB_REGULUS_SYNTH')
    return process_synth(exe, work) if exe else model_synth(model_dir(os.environ), work)


def _place(source, target):
    if target.is_file():
        return
    part = target.with_name(target.name + '.%d.part' % os.getpid())
    shutil.copyfile(source, part)
    os.replace(part, target)


def render_text(text, out, lili_speeds, cache, synth):
    """Synthesise, master and cache every missing speed of text; {speed: 'regulus/<file>'}."""
    def make(mode, reference, name):
        cached = cache / name
        if cached.is_file():
            return cached
        try:
            signal = decode(synth(text, mode))
            speech_level(signal)
            pcm = match_level(signal, decode(out / 'media' / reference))
        except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError) as error:
            raise RenderError(text, mode, str(error)) from error
        part = cache / (name + '.%d.tmp.mp3' % os.getpid())
        encode(part, pcm)
        os.replace(part, cached)
        return cached
    def one(job):
        speed, mode, reference, name = job
        _place(make(mode, reference, name), out / 'media' / 'regulus' / name)
        return speed, 'regulus/' + name
    # A separate synthesis process per speed may run side by side; the in-process model runs one at a time.
    with ThreadPoolExecutor(max_workers=3 if getattr(synth, 'parallel', False) else 1) as workers:
        placed = dict(workers.map(one, jobs(text, lili_speeds)))
    return placed if 'careful' in placed else {**placed, 'careful': placed['slow']}


def is_cached(text, lili_speeds, cache):
    return all((cache / name).is_file() for _, _, _, name in jobs(text, lili_speeds))


def admitted(texts, budget, render_one):
    """(text, placed) for each text rendered in turn, stopping at the first the budget refuses.

    The first text always starts; each later one only while budget allows twice the longest time measured so far.
    One text at a time with either synthesiser, so the allowance measures the unit it admits.
    """
    longest = 0.0
    for n, text in enumerate(texts):
        if n and not dataclasses.replace(budget, request_timeout=2 * longest).allows():
            return
        began = budget.clock()
        placed = render_one(text)
        longest = max(longest, budget.clock() - began)
        yield text, placed


def render(plans, out, lili_audio, cache_dir, synth=None, budget=None):
    """{speeds: {normal|slow|careful: {assets: {text: 'regulus/<file>'}}}, paths: [plan names]}, or Deferred.

    A new text starts only while budget allows twice the longest synthesis measured so far; the first always starts.
    """
    import agents
    budget = budget or agents.UNLIMITED
    out, cache = Path(out), Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    (out / 'media' / 'regulus').mkdir(parents=True, exist_ok=True)
    speeds = lili_audio['speeds']
    texts = collect(plans)
    cached = tuple(t for t in texts if is_cached(t, speeds, cache))
    known = frozenset(cached)
    new = tuple(t for t in texts if t not in known)
    with tempfile.TemporaryDirectory(dir=cache) as work:
        synthesise = synth or default_synth(work)
        reused = tuple((t, render_text(t, out, speeds, cache, synthesise)) for t in cached)
        rendered = tuple(admitted(new, budget, lambda t: render_text(t, out, speeds, cache, synthesise)))
    if len(rendered) < len(new):
        return Deferred(cached + tuple(t for t, _ in rendered), new[len(rendered):])
    assets = dict(reused + rendered)
    return dict(speeds={speed: dict(assets={t: a[speed] for t, a in assets.items()}) for speed, _ in SPEEDS},
                paths=list(dict.fromkeys(p['name'] for p in plans)))
