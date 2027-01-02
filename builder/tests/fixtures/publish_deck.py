#!/usr/bin/env python3
"""`publish_deck.py OUT [--sense N]... [--slice SLICE] [--negated]`: copy the písať-free baseline of the shipped deck to OUT and
publish the canned písať scenario into it: the infinitive with author-form, or with --slice present the present-tense
forms' meaning 1 with author-slice (slice_scenario), or with --slice past-imperative-transgressive meaning 1 of
písal, píš and píšuc with author-slice (later_slice_scenario, PUBLISH_ROWS). With --negated, the infinitive's
publication is followed by that of the negated infinitive nepísať, which no scenario sentence carries, so every
meaning of it is excluded as unattested, as authoring and publication produce it.

EARBUILDER_SHIPPED_DECK, read only here, names the deck that SHIPPED and baseline copy (by default
demo/listening-paths), so that the tests can be run against a deck that already carries published písať
material. The program never reads it.

Fakes only: the fake Codex and Claude Code, a fake Piper Python and a fake
Regulus synthesiser, so no request leaves the machine and no real speech is
made. It prints the store path; the inputs and fake logs sit beside OUT.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

FIX = Path(__file__).resolve().parent
sys.path.insert(0, str(FIX))
import authoring_scenario as sc  # noqa: E402

SHIPPED = Path(os.environ.get('EARBUILDER_SHIPPED_DECK') or sc.BUILDER / 'demo' / 'listening-paths')


def baseline(out):
    """out: a copy of SHIPPED without any písať material, whose bundle is rebuilt from the stripped files.

    It drops písať's plans, their groups' receipts, their voice paths and písať's coverage entry; the media
    files and asset maps stay, referenced by no plan.
    """
    sys.path.insert(0, str(sc.BUILDER))
    from scaffold.package import review_id
    out = Path(out)
    shutil.copytree(SHIPPED, out)

    def read(name):
        return json.loads((out / name).read_text(encoding='utf-8'))

    def write(name, value):
        (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    plans = read('sequences.json')
    removed = [p for p in plans if p.get('vocabulary', {}).get('lemma') == sc.LEMMA]
    write('sequences.json', [p for p in plans if p not in removed])
    gone = {review_id(p, g) for p in removed for g in p['groups']}
    if (out / 'reviews.json').is_file():
        write('reviews.json', {k: v for k, v in read('reviews.json').items() if k not in gone})
    names = {p['name'] for p in removed}
    audio = read('audio.json')
    voice = audio.get('voices', {}).get('sk_a')
    if voice is not None:
        stripped = dict(voice, paths=[n for n in voice.get('paths', []) if n not in names])
        write('audio.json', dict(audio, voices=dict(audio['voices'], sk_a=stripped)))
    if (out / 'coverage.json').is_file():
        coverage = {k: v for k, v in read('coverage.json').items() if k != sc.LEMMA}
        if coverage:
            write('coverage.json', coverage)
        else:
            (out / 'coverage.json').unlink()
    (out / 'bundle.js').unlink()
    subprocess.run([sys.executable, str(sc.BUILDER / 'vocab'), '--home', str(out.with_name(out.name + '.refresh')),
                    'sequence-refresh', str(out)], check=True, capture_output=True)
    shutil.rmtree(out.with_name(out.name + '.refresh'), ignore_errors=True)
    return out


def places(out):
    out = Path(out).resolve()
    return dict(out=out, store=out.with_name(out.name + '.store'), inputs=out.with_name(out.name + '.inputs'))


def prepare(out, copy=True, write_inputs=sc.write_inputs):
    """A fresh store, the scenario inputs, a dummy Lili voice and (with copy) the baseline of the shipped deck.

    write_inputs writes the scenario's inputs into a directory, authoring_scenario's by default."""
    where = places(out)
    for key in ('store', 'inputs') + (('out',) if copy else ()):
        shutil.rmtree(where[key], ignore_errors=True)
    if copy:
        baseline(where['out'])
    inputs = write_inputs(where['inputs'])
    voice = where['inputs'] / 'fake-voice.onnx'
    voice.write_bytes(b'not a voice model: a test fixture')
    voice.with_name(voice.name + '.json').write_text('{}')
    return dict(where, **inputs, voice=voice, piper_log=where['inputs'] / 'piper.log',
                regulus_log=where['inputs'] / 'regulus.log')


def environment(inputs, **extra):
    env = sc.environment(inputs)
    env.update(VOCAB_REGULUS_SYNTH=str(FIX / 'fake_regulus.py'), FAKE_REGULUS_LOG=str(inputs['regulus_log']),
               FAKE_PIPER_LOG=str(inputs['piper_log']))
    for k in ('FAKE_REGULUS_SILENT', 'FAKE_REGULUS_SILENT_AFTER'):
        env.pop(k, None)
    env.update(extra)
    return env


def author(inputs, *extra, env=None, publish=True, prefix=()):
    """author-form for the scenario, publishing into inputs['out'] unless publish is False; prefix as sc.author_form."""
    options = publish_options(inputs) if publish else ()
    return sc.author_form(inputs['store'], inputs, *extra, *options, env=env or environment(inputs), prefix=prefix)


def author_negated(inputs):
    """author-form písať nepísať VIe- for the scenario, publishing into inputs['out']: argv as sc.author_form's."""
    argv = [sys.executable, str(sc.BUILDER / 'vocab'), '--home', str(inputs['store']), 'author-form', sc.LEMMA,
            'nepísať', 'VIe-', '--senses', str(sc.SENSES), '--morphology', str(inputs['morphology']),
            '--treebank', str(inputs['treebank']), *publish_options(inputs)]
    return subprocess.run(argv, capture_output=True, text=True, env=environment(inputs))


def publish_options(inputs):
    return ('--publish', str(inputs['out']), '--piper-python', str(FIX / 'fake_piper_python.py'),
            '--lili', str(inputs['voice']))


def author_present(inputs):
    """author-slice písať present --sense 1 for slice_scenario, publishing into inputs['out']."""
    import slice_scenario as ss
    return ss.author_slice(inputs['store'], inputs, '--sense', '1', *publish_options(inputs), env=environment(inputs))


def later_inputs(directory):
    import later_slice_scenario as ls
    return ls.write_inputs(directory, rows=ls.PUBLISH_ROWS)


def author_later(inputs):
    """author-slice písať past-imperative-transgressive --sense 1 for later_slice_scenario, publishing into
    inputs['out']."""
    import later_slice_scenario as ls
    return ls.author_slice(inputs['store'], inputs, '--sense', '1', *publish_options(inputs), env=environment(inputs))


def main(argv):
    """publish_deck.py OUT [--sense N]... [--slice SLICE]: with --sense, only those meanings are drafted and
    published; with --slice present, meaning 1 of the present-tense forms is; with --slice
    past-imperative-transgressive, meaning 1 of písal, píš and píšuc is; --sense is refused with --slice."""
    import argparse
    parser = argparse.ArgumentParser(prog='publish_deck.py')
    parser.add_argument('out')
    parser.add_argument('--sense', action='append', default=[])
    parser.add_argument('--slice', choices=('present', 'past-imperative-transgressive'))
    parser.add_argument('--negated', action='store_true')
    a = parser.parse_args(argv)
    if a.slice:
        if a.sense or a.negated:
            parser.error('--sense and --negated are not used with --slice')
        import slice_scenario as ss
        if a.slice == 'present':
            inputs = prepare(a.out, write_inputs=ss.write_inputs)
            done = author_present(inputs)
        else:
            inputs = prepare(a.out, write_inputs=later_inputs)
            done = author_later(inputs)
        if done.returncode:
            sys.stderr.write(done.stderr)
            return done.returncode
        if json.loads(done.stdout)['renderDeferred']:
            print('publish_deck.py: rendering was deferred', file=sys.stderr)
            return 1
        print(inputs['store'])
        return 0
    inputs = prepare(a.out)
    if a.sense:
        inputs['fixture'].write_text(json.dumps({'draft písať': [sc.draft_reply(n) for n in a.sense]},
                                                ensure_ascii=False), encoding='utf-8')
    done = author(inputs, *[x for n in a.sense for x in ('--sense', n)])
    if done.returncode:
        sys.stderr.write(done.stderr)
        return done.returncode
    report = json.loads(done.stdout)
    if report['renderDeferred']:
        print('publish_deck.py: rendering was deferred', file=sys.stderr)
        return 1
    if a.negated:
        done = author_negated(inputs)
        if done.returncode:
            sys.stderr.write(done.stderr)
            return done.returncode
    print(inputs['store'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
