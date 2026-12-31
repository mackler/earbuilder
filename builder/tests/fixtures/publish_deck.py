#!/usr/bin/env python3
"""`publish_deck.py OUT`: copy the shipped deck to OUT and publish the canned písať scenario into it.

Fakes only: the fake Codex and Claude Code, a fake Piper Python and a fake
Regulus synthesiser, so no request leaves the machine and no real speech is
made. It prints the store path; the inputs and fake logs sit beside OUT.
"""
import json
import shutil
import sys
from pathlib import Path

FIX = Path(__file__).resolve().parent
sys.path.insert(0, str(FIX))
import authoring_scenario as sc  # noqa: E402

SHIPPED = sc.BUILDER / 'demo' / 'listening-paths'


def places(out):
    out = Path(out).resolve()
    return dict(out=out, store=out.with_name(out.name + '.store'), inputs=out.with_name(out.name + '.inputs'))


def prepare(out, copy=True):
    """A fresh store, the scenario inputs, a dummy Lili voice and (with copy) a copy of the shipped deck."""
    where = places(out)
    for key in ('store', 'inputs') + (('out',) if copy else ()):
        shutil.rmtree(where[key], ignore_errors=True)
    if copy:
        shutil.copytree(SHIPPED, where['out'])
    inputs = sc.write_inputs(where['inputs'])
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


def author(inputs, *extra, env=None, publish=True):
    """author-form for the scenario, publishing into inputs['out'] unless publish is False."""
    options = (('--publish', str(inputs['out']), '--piper-python', str(FIX / 'fake_piper_python.py'),
                '--lili', str(inputs['voice'])) if publish else ())
    return sc.author_form(inputs['store'], inputs, *extra, *options, env=env or environment(inputs))


def main(argv):
    if len(argv) != 1:
        print('usage: publish_deck.py OUT', file=sys.stderr)
        return 2
    inputs = prepare(argv[0])
    done = author(inputs)
    if done.returncode:
        sys.stderr.write(done.stderr)
        return done.returncode
    report = json.loads(done.stdout)
    if report['renderDeferred']:
        print('publish_deck.py: rendering was deferred', file=sys.stderr)
        return 1
    print(inputs['store'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
