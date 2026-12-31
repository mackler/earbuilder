#!/usr/bin/env python3
"""A fake Python for synthesize.render's Piper engines (tests only; never real speech).

`fake_piper_python.py ADAPTER --version` prints a version. For
`fake_piper_python.py ENGINE -m VOICE --length-scale S -d DIR` it writes, for
each stdin line i, 0.3 s of a 440 Hz sine as DIR/i.wav and DIR/i-slow.wav, the
stems synthesize.render reads, and logs the call to FAKE_PIPER_LOG.
"""
import json, math, os, struct, sys, wave
from pathlib import Path

args = sys.argv[1:]
if args[1:] == ['--version']:
    print('fake-piper 1.0')
    sys.exit(0)
directory = Path(args[args.index('-d') + 1])
lines = [l for l in sys.stdin.read().split('\n') if l]
log = os.environ.get('FAKE_PIPER_LOG')
if log:
    with open(log, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'engine': Path(args[0]).name, 'scale': args[args.index('--length-scale') + 1],
                            'texts': lines}, ensure_ascii=False) + '\n')
rate = 22050
frames = struct.pack('<%dh' % (rate * 3 // 10),
                     *(int(0.3 * 32767 * math.sin(2 * math.pi * 440 * i / rate)) for i in range(rate * 3 // 10)))
for i, _ in enumerate(lines):
    for stem in (str(i), '%d-slow' % i):
        with wave.open(str(directory / (stem + '.wav')), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(frames)
