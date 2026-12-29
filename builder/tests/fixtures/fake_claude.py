#!/usr/bin/env python3
"""A fake `claude -p --output-format json` for tests: never a real agent request."""
import json, os, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fake_agent

def default(h, prompt):
    if h.get('purpose') == 'blind':
        return fake_agent.as_text({'answers': {i: 'Áno.' for i in fake_agent.ids(prompt)}})
    if h.get('purpose') == 'judgment':
        return fake_agent.as_text({'items': {i: {'verdict': 'pass', 'reason': 'fake pass'} for i in fake_agent.ids(prompt)},
                                   'group': {'verdict': 'pass', 'reason': 'fake pass'}})
    return json.dumps({'echo': h}, ensure_ascii=False)

args = sys.argv[1:]
text = fake_agent.run(default)
session = args[args.index('--resume') + 1] if '--resume' in args else str(uuid.uuid4())
session = os.environ['FAKE_AGENT_SESSION'] if 'FAKE_AGENT_SESSION' in os.environ else session
if os.environ.get('FAKE_AGENT_STDOUT_BYTES'):
    sys.stdout.buffer.write(b'\xff\xfe')
elif 'FAKE_AGENT_STDOUT' in os.environ:
    print(os.environ['FAKE_AGENT_STDOUT'])
else:
    print(json.dumps({'type': 'result', 'result': text, 'session_id': session, 'total_cost_usd': 0}, ensure_ascii=False))
