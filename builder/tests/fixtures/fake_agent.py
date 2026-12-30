"""Shared behaviour of the fake Codex and Claude Code executables (test fixtures)."""
import json, os, re, sys, time
from pathlib import Path

def parse_header(prompt):
    first = prompt.split('\n', 1)[0]
    if not first.startswith('EARBUILDER-REQUEST '):
        return {}
    return dict(part.split('=', 1) for part in first.split()[1:] if '=' in part)

def last_json_block(prompt):
    blocks = re.findall(r'```json\n(.*?)\n```', prompt, re.S)
    if not blocks:
        return None
    try:
        return json.loads(blocks[-1])
    except ValueError:
        return None

def log(entry):
    path = os.environ.get('FAKE_AGENT_LOG')
    if path:
        with open(path, 'a', encoding='utf-8') as out:
            out.write(json.dumps(entry, ensure_ascii=False) + '\n')

def next_of(key, entry):
    if not isinstance(entry, list):
        return entry
    path = os.environ.get('FAKE_AGENT_LOG')
    positions_path = Path(path + '.positions.json') if path else None
    positions = json.loads(positions_path.read_text()) if positions_path and positions_path.exists() else {}
    index = positions.get(key, 0)
    if positions_path:
        positions[key] = index + 1
        positions_path.write_text(json.dumps(positions, ensure_ascii=False))
    return entry[min(index, len(entry) - 1)]

def encodable(text):
    try:
        text.encode('utf-8')
        return True
    except UnicodeEncodeError:
        return False

def dumps(value):
    """JSON as UTF-8 where it encodes; otherwise with ASCII escapes, as a real provider sends a lone surrogate."""
    text = json.dumps(value, ensure_ascii=False)
    return text if encodable(text) else json.dumps(value)

def as_text(value):
    return value if isinstance(value, str) else '```json\n' + dumps(value) + '\n```'

def ids(prompt):
    block = last_json_block(prompt)
    rows = block if isinstance(block, list) else (block or {}).get('items', [])
    return [r['id'] for r in rows if isinstance(r, dict) and 'id' in r]

def expand(entry, prompt):
    """{"fakeJudgment": {"items": v, "group": v, "reason": r}} judges every id in the prompt alike;
    {"fakeAnswers": text} answers every id of a blind prompt with text."""
    if isinstance(entry, dict) and 'fakeAnswers' in entry:
        return {'answers': {i: entry['fakeAnswers'] for i in ids(prompt)}}
    if isinstance(entry, dict) and 'fakeJudgment' in entry:
        spec = entry['fakeJudgment']
        reason = spec.get('reason', 'fake verdict')
        return {'items': {i: {'verdict': spec.get('items', 'pass'), 'reason': reason} for i in ids(prompt)},
                'group': {'verdict': spec.get('group', 'pass'), 'reason': reason}}
    return entry

def fixture_response(h, prompt):
    path = os.environ.get('FAKE_AGENT_FIXTURE')
    if not path:
        return None
    table = json.loads(Path(path).read_text(encoding='utf-8'))
    p, u, l, a = (h.get(k, '-') for k in ('purpose', 'unit', 'level', 'assessor'))
    for key in (f'{p} {u} {l} {a}', f'{p} {u} {l}', f'{p} {u}'):
        if key in table:
            return as_text(expand(next_of(key, table[key]), prompt))
    return None

def preamble():
    """FAKE_AGENT_STDERR / _STDERR_BYTES write stderr first; FAKE_AGENT_SLEEP then waits."""
    if 'FAKE_AGENT_STDERR' in os.environ:
        sys.stderr.write(os.environ['FAKE_AGENT_STDERR'] + '\n')
        sys.stderr.flush()
    if os.environ.get('FAKE_AGENT_STDERR_BYTES'):
        sys.stderr.buffer.write(b'\xff\xfe diagnostic\n')
        sys.stderr.buffer.flush()
    if os.environ.get('FAKE_AGENT_SLEEP'):
        time.sleep(float(os.environ['FAKE_AGENT_SLEEP']))

def run(default):
    prompt = sys.stdin.read()
    preamble()
    h = parse_header(prompt)
    log({'argv': sys.argv[1:], 'header': h, 'stdin': prompt, 'cwd': os.getcwd()})
    code = int(os.environ.get('FAKE_AGENT_EXIT', '0'))
    only = os.environ.get('FAKE_AGENT_EXIT_PURPOSE')
    if code and (not only or only == h.get('purpose')):
        sys.stderr.write('fake agent failed on purpose\n')
        sys.exit(code)
    text = fixture_response(h, prompt)
    return text if text is not None else default(h, prompt)
