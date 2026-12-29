#!/usr/bin/env python3
"""A fake `codex exec` for tests: never a real agent request."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fake_agent

def default(h, prompt):
    return json.dumps({'echo': h}, ensure_ascii=False)

args = sys.argv[1:]
text = fake_agent.run(default)
import os
last = Path(args[args.index('--output-last-message') + 1])
if os.environ.get('FAKE_AGENT_INVALID_UTF8'):
    last.write_bytes(b'\xff\xfe')
else:
    last.write_text(text, encoding='utf-8')
