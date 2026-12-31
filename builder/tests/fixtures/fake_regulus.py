#!/usr/bin/env python3
"""A fake Regulus synthesiser for tests: `fake_regulus.py MODE OUT.wav`, text on stdin.

It writes 0.3 s of a 220 Hz sine at 24 kHz mono, never real speech, and
logs {mode, text} to FAKE_REGULUS_LOG. FAKE_REGULUS_SILENT=1 writes silence;
FAKE_REGULUS_SILENT_AFTER=N writes silence once N distinct texts were logged.
"""
import json, math, os, struct, sys, wave
from pathlib import Path

mode, out = sys.argv[1], Path(sys.argv[2])
text = sys.stdin.read()
log = os.environ.get('FAKE_REGULUS_LOG')
seen = set()
if log and Path(log).exists():
    seen = {json.loads(l)['text'] for l in Path(log).read_text(encoding='utf-8').splitlines()}
if log:
    with open(log, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'mode': mode, 'text': text}, ensure_ascii=False) + '\n')
after = os.environ.get('FAKE_REGULUS_SILENT_AFTER')
silent = os.environ.get('FAKE_REGULUS_SILENT') == '1' or (after is not None and len(seen - {text}) >= int(after))
rate = 24000
samples = [0 if silent else int(0.3 * 32767 * math.sin(2 * math.pi * 220 * i / rate)) for i in range(rate * 3 // 10)]
with wave.open(str(out), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(struct.pack('<%dh' % len(samples), *samples))
