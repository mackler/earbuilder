"""The Codex and Claude Code boundary (ADR-011), with a reply cache and a request ledger.

Invocations (Codex's flags follow its documented CLI; it is not installed in
the development container, where the fakes in tests/fixtures verify the
protocol; Claude Code's flags were checked with `claude --help`):

- Codex: codex exec --sandbox read-only --skip-git-repo-check -C <empty dir>
  --output-last-message <file> -   (prompt on stdin)
- Claude Code: claude -p --output-format json --tools ""   (prompt on stdin,
  working directory the assessment's own empty directory), plus
  --resume <session_id> for a second turn.

The executables are $VOCAB_CODEX and $VOCAB_CLAUDE, defaulting to codex and
claude. Cost fields in Claude Code's output are ignored and never recorded.
"""
import json
import os
import subprocess
import tempfile
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

TIMEOUT = 1200


@dataclass(frozen=True)
class Call:
    provider: str
    purpose: str
    unit: str
    cached: bool


@dataclass(frozen=True)
class Reply:
    text: str
    session: object
    call: Call
    key: str


@dataclass(frozen=True)
class Failure:
    reason: str
    call: Call


def header(purpose, unit, level=None, assessor=None):
    """The first line of every prompt, which names the request."""
    def field(value):
        return '-' if value is None else str(value)
    return 'EARBUILDER-REQUEST purpose=%s unit=%s level=%s assessor=%s' % (
        field(purpose), field(unit), field(level), field(assessor))


def parse_header(line):
    words = line.split('\n', 1)[0].split()
    if not words or words[0] != 'EARBUILDER-REQUEST':
        return None
    fields = dict(w.split('=', 1) for w in words[1:] if '=' in w)
    return fields if set(fields) == {'purpose', 'unit', 'level', 'assessor'} else None


def cache_key(provider, prompt, resume_key):
    return sha256(json.dumps([provider, prompt, resume_key], ensure_ascii=False).encode()).hexdigest()


def _cached(cache_dir, key):
    path = Path(cache_dir) / (key + '.json')
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else None


def _store(cache_dir, key, text, session):
    directory = Path(cache_dir)
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=directory, delete=False, suffix='.part') as out:
        json.dump({'text': text, 'session': session}, out, ensure_ascii=False)
    os.replace(out.name, directory / (key + '.json'))


def _request(provider, prompt, purpose, unit, cache_dir, resume_key, start):
    """Answer from the reply cache, or run start() -> (text, session) | failure reason, and cache it."""
    key = cache_key(provider, prompt, resume_key)
    hit = _cached(cache_dir, key)
    if hit is not None:
        return Reply(hit['text'], hit['session'], Call(provider, purpose, unit, True), key)
    call = Call(provider, purpose, unit, False)
    outcome = start()
    if isinstance(outcome, str):
        return Failure(outcome, call)
    text, session = outcome
    _store(cache_dir, key, text, session)
    return Reply(text, session, call, key)


def _run(argv, prompt, cwd):
    """Run an agent process; a failure is its reason, never an exception."""
    try:
        result = subprocess.run(argv, input=prompt, text=True, capture_output=True, cwd=cwd, timeout=TIMEOUT)
    except subprocess.TimeoutExpired as error:
        return 'timed out after %d s: %s' % (TIMEOUT, (error.stderr or '')[-500:] if isinstance(error.stderr, str) else '')
    except OSError as error:
        return 'could not start %s: %s' % (argv[0], error)
    if result.returncode:
        return 'exit %d: %s' % (result.returncode, result.stderr[-500:])
    return result


def codex(prompt, purpose, unit, cache_dir):
    def start():
        with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as out:
            last = Path(out) / 'last-message.txt'
            result = _run([os.environ.get('VOCAB_CODEX', 'codex'), 'exec', '--sandbox', 'read-only',
                           '--skip-git-repo-check', '-C', work, '--output-last-message', str(last), '-'],
                          prompt, work)
            if isinstance(result, str):
                return result
            text = last.read_text(encoding='utf-8') if last.is_file() else ''
            return (text, None) if text.strip() else 'no last message: ' + result.stderr[-500:]
    return _request('codex', prompt, purpose, unit, cache_dir, None, start)


def claude(prompt, purpose, unit, cache_dir, workdir, resume=None):
    session = resume.session if isinstance(resume, Reply) else resume
    resume_key = resume.key if isinstance(resume, Reply) else resume

    def start():
        argv = [os.environ.get('VOCAB_CLAUDE', 'claude'), '-p', '--output-format', 'json', '--tools', '']
        result = _run(argv + (['--resume', session] if session else []), prompt, str(workdir))
        if isinstance(result, str):
            return result
        try:
            value = json.loads(result.stdout)
        except ValueError:
            return 'unparsable output: ' + result.stdout[-500:]
        if not isinstance(value, dict) or not isinstance(value.get('result'), str) or not isinstance(value.get('session_id'), str):
            return 'output lacks result or session_id: ' + result.stdout[-500:]
        return value['result'], value['session_id']
    return _request('claude', prompt, purpose, unit, cache_dir, resume_key, start)


def ledger(calls):
    """Provider requests actually started, and reuse events, in total and per form."""
    def count(selected):
        started = [c for c in selected if not c.cached]
        return {'codex': sum(c.provider == 'codex' for c in started),
                'claude': sum(c.provider == 'claude' for c in started),
                'reused': sum(c.cached for c in selected)}
    calls = tuple(calls)
    overall = count(calls)
    units = tuple(dict.fromkeys(c.unit for c in calls))
    return dict(total=overall['codex'] + overall['claude'], **overall,
                per_form={u: count([c for c in calls if c.unit == u]) for u in units})
