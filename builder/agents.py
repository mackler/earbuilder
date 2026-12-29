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
    started: bool = True


@dataclass(frozen=True)
class NotStarted:
    reason: str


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


def stderr_tail(value):
    """The last 500 characters of a process's stderr, bytes decoded leniently."""
    if value is None:
        return ''
    text = value.decode('utf-8', errors='replace') if isinstance(value, bytes) else value
    return text[-500:]


def _valid_entry(provider, value):
    """A reply's shape: non-empty text, and a non-blank session for Claude or None for Codex."""
    if not isinstance(value, dict) or not isinstance(value.get('text'), str) or not value['text']:
        return False
    session = value.get('session')
    return session is None if provider == 'codex' else isinstance(session, str) and bool(session.strip())


def _cached(provider, cache_dir, key):
    path = Path(cache_dir) / (key + '.json')
    try:
        value = json.loads(path.read_bytes().decode('utf-8')) if path.is_file() else None
    except (OSError, UnicodeDecodeError, ValueError):
        return None
    return value if _valid_entry(provider, value) else None


def _store(cache_dir, key, text, session):
    """Cache a reply atomically; a failure is its reason, never an exception."""
    part = None
    try:
        directory = Path(cache_dir)
        directory.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=directory, delete=False, suffix='.part') as out:
            part = out.name
            json.dump({'text': text, 'session': session}, out, ensure_ascii=False)
        os.replace(part, directory / (key + '.json'))
        return None
    except OSError as error:
        if part:
            Path(part).unlink(missing_ok=True)
        return 'could not cache reply: ' + str(error)


def _resume_key(resume):
    return resume.key if isinstance(resume, Reply) else resume


def lookup(provider, prompt, purpose, unit, cache_dir, resume=None):
    """The cached reply for this request, or None; never starts a process."""
    key = cache_key(provider, prompt, _resume_key(resume))
    hit = _cached(provider, cache_dir, key)
    return None if hit is None else Reply(hit['text'], hit['session'], Call(provider, purpose, unit, True, False), key)


def _request(provider, prompt, purpose, unit, cache_dir, resume, start):
    """Answer from the reply cache, or run start() -> (text, session) | reason | NotStarted, and cache it."""
    hit = lookup(provider, prompt, purpose, unit, cache_dir, resume)
    if hit is not None:
        return hit
    outcome = start()
    if isinstance(outcome, NotStarted):
        return Failure(outcome.reason, Call(provider, purpose, unit, False, False))
    call = Call(provider, purpose, unit, False)
    if isinstance(outcome, str):
        return Failure(outcome, call)
    text, session = outcome
    key = cache_key(provider, prompt, _resume_key(resume))
    stored = _store(cache_dir, key, text, session)
    return Failure(stored, call) if stored else Reply(text, session, call, key)


def _run(argv, prompt, cwd):
    """Run an agent process: (stdout text, stderr bytes), NotStarted, or a failure reason; never an exception."""
    try:
        result = subprocess.run(argv, input=prompt.encode('utf-8'), capture_output=True, cwd=cwd, timeout=TIMEOUT)
    except subprocess.TimeoutExpired as error:
        return 'timed out after %d s: %s' % (TIMEOUT, stderr_tail(error.stderr))
    except OSError as error:
        return NotStarted('could not start %s: %s' % (argv[0], error))
    if result.returncode:
        return 'exit %d: %s' % (result.returncode, stderr_tail(result.stderr))
    try:
        return result.stdout.decode('utf-8'), result.stderr
    except UnicodeDecodeError as error:
        return 'undecodable output: %s; stderr: %s' % (error, stderr_tail(result.stderr))


def codex(prompt, purpose, unit, cache_dir):
    def start():
        with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as out:
            last = Path(out) / 'last-message.txt'
            result = _run([os.environ.get('VOCAB_CODEX', 'codex'), 'exec', '--sandbox', 'read-only',
                           '--skip-git-repo-check', '-C', work, '--output-last-message', str(last), '-'],
                          prompt, work)
            if not isinstance(result, tuple):
                return result
            _, stderr = result
            try:
                text = last.read_bytes().decode('utf-8') if last.is_file() else ''
            except (OSError, UnicodeDecodeError) as error:
                return 'could not read last message: ' + str(error)
            return (text, None) if text.strip() else 'no last message: ' + stderr_tail(stderr)
    return _request('codex', prompt, purpose, unit, cache_dir, None, start)


def claude(prompt, purpose, unit, cache_dir, workdir, resume=None):
    session = resume.session if isinstance(resume, Reply) else resume

    def start():
        argv = [os.environ.get('VOCAB_CLAUDE', 'claude'), '-p', '--output-format', 'json', '--tools', '']
        result = _run(argv + (['--resume', session] if session else []), prompt, str(workdir))
        if not isinstance(result, tuple):
            return result
        stdout, stderr = result
        try:
            value = json.loads(stdout)
        except ValueError:
            return 'unparsable output: %s; stderr: %s' % (stdout[-500:], stderr_tail(stderr))
        entry = {'text': value.get('result'), 'session': value.get('session_id')} if isinstance(value, dict) else None
        if not _valid_entry('claude', entry):
            return 'output lacks result or session_id: %s; stderr: %s' % (stdout[-500:], stderr_tail(stderr))
        return entry['text'], entry['session']
    return _request('claude', prompt, purpose, unit, cache_dir, resume, start)


def ledger(calls):
    """Provider requests actually started, and reuse events, in total and per form."""
    def count(selected):
        started = [c for c in selected if c.started and not c.cached]
        return {'codex': sum(c.provider == 'codex' for c in started),
                'claude': sum(c.provider == 'claude' for c in started),
                'reused': sum(c.cached for c in selected)}
    calls = tuple(calls)
    overall = count(calls)
    units = tuple(dict.fromkeys(c.unit for c in calls))
    return dict(total=overall['codex'] + overall['claude'], **overall,
                per_form={u: count([c for c in calls if c.unit == u]) for u in units})
