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
import shutil
import subprocess
import tempfile
import time
import unicodedata
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from utf8_text import encodable

TIMEOUT = 1200
clock = time.monotonic


@dataclass(frozen=True)
class Call:
    provider: str
    purpose: str
    unit: str
    cached: bool
    started: bool = True
    seconds: float = 0.0


@dataclass(frozen=True)
class RequestBudget:
    """A command's deadline (None for none) and the timeout each request is given."""
    deadline: object
    request_timeout: int
    clock: object

    def allows(self):
        """Whether a request given request_timeout would end by the deadline."""
        return self.deadline is None or self.clock() + self.request_timeout <= self.deadline


UNLIMITED = RequestBudget(None, TIMEOUT, time.monotonic)
# A deadline no request can meet: every request is refused, cached replies are still used.
REPLAY_ONLY = RequestBudget(float('-inf'), TIMEOUT, time.monotonic)
DEFERRED = 'deferred: request budget'


def deferred(budget, cached):
    """Whether a request whose cached reply is `cached` (None for none) is held back by the budget."""
    return cached is None and not budget.allows()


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


def cache_key(provider, prompt, resume_key, generation=0):
    """The reply cache key; a meaning's redraft generation above 0 enters it, so no earlier reply matches."""
    fields = [provider, prompt, resume_key] + ([generation] if generation else [])
    return sha256(json.dumps(fields, ensure_ascii=False).encode()).hexdigest()


def stderr_tail(value):
    """The last 500 characters of a process's stderr, bytes decoded leniently."""
    if value is None:
        return ''
    text = value.decode('utf-8', errors='replace') if isinstance(value, bytes) else value
    return text[-500:]


# Provider errors Codex reports inside a reply it returns with exit status 0. A closed list matched exactly
# (case-sensitive substrings): such a reply is a provider failure, never drafted content.
PROVIDER_ERRORS = ('exceeded retry limit, last status: 429 Too Many Requests',)


def provider_error(text):
    """The first entry of PROVIDER_ERRORS that occurs in text exactly, or None."""
    return next((entry for entry in PROVIDER_ERRORS if entry in text), None)


def _reported_failure(outcome):
    """A Codex outcome whose reply reports a listed provider error becomes that failure's reason."""
    if not isinstance(outcome, tuple):
        return outcome
    entry = provider_error(outcome[0])
    return outcome if entry is None else 'provider error in reply: ' + entry


def usable_session(value):
    """A session id that can be stored and passed to --resume: non-blank, encodable, no control character."""
    return (isinstance(value, str) and bool(value.strip()) and encodable(value)
            and not any(unicodedata.category(ch) == 'Cc' for ch in value))


def _valid_entry(provider, value):
    """A reply's shape: non-empty encodable text, and a session key: usable for Claude, None for Codex.

    A Codex text that reports a listed provider error is never a usable entry, so it is requested again."""
    if not isinstance(value, dict) or not isinstance(value.get('text'), str) or not value['text'] \
            or not encodable(value['text']):
        return False
    if 'session' not in value:
        return False
    session = value['session']
    if provider == 'codex':
        return session is None and provider_error(value['text']) is None
    return usable_session(session)


def _refusal(prompt, resume):
    """Why a request may not start (unusable prompt or stored session id), or None."""
    if not isinstance(prompt, str) or not encodable(prompt):
        return 'unusable prompt text'
    if isinstance(resume, str) and not usable_session(resume):
        return 'unusable stored session id'
    return None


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
    except (OSError, ValueError) as error:
        reason = 'could not cache reply: ' + str(error)
        return reason + (_remove_part(part) if part else '')


def _remove_part(part):
    """Remove a partial cache file: '' when done, else the text to append to the cache error."""
    try:
        Path(part).unlink(missing_ok=True)
        return ''
    except OSError as error:
        return '; could not remove the partial file %s: %s' % (part, error)


def _resume_key(resume):
    return resume.key if isinstance(resume, Reply) else resume


def lookup(provider, prompt, purpose, unit, cache_dir, resume=None, generation=0):
    """The cached reply for this request, or None; never starts a process."""
    if _refusal(prompt, resume):
        return None
    key = cache_key(provider, prompt, _resume_key(resume), generation)
    hit = _cached(provider, cache_dir, key)
    return None if hit is None else Reply(hit['text'], hit['session'], Call(provider, purpose, unit, True, False), key)


def _request(provider, prompt, purpose, unit, cache_dir, resume, start, generation=0):
    """Answer from the reply cache, or run start() -> (text, session) | reason | NotStarted, and cache it."""
    refusal = _refusal(prompt, resume)
    if refusal:
        return Failure(refusal, Call(provider, purpose, unit, False, False))
    hit = lookup(provider, prompt, purpose, unit, cache_dir, resume, generation)
    if hit is not None:
        return hit
    began = clock()
    outcome = start()
    seconds = clock() - began
    if isinstance(outcome, NotStarted):
        return Failure(outcome.reason, Call(provider, purpose, unit, False, False))
    call = Call(provider, purpose, unit, False, True, seconds)
    if isinstance(outcome, str):
        return Failure(outcome, call)
    text, session = outcome
    key = cache_key(provider, prompt, _resume_key(resume), generation)
    stored = _store(cache_dir, key, text, session)
    return Failure(stored, call) if stored else Reply(text, session, call, key)


def _run(argv, prompt, cwd, timeout=None):
    """Run an agent process: (stdout text, stderr bytes), NotStarted, or a failure reason; never an exception."""
    limit = TIMEOUT if timeout is None else timeout
    try:
        result = subprocess.run(argv, input=prompt.encode('utf-8'), capture_output=True, cwd=cwd, timeout=limit)
    except subprocess.TimeoutExpired as error:
        return 'timed out after %d s: %s' % (limit, stderr_tail(error.stderr))
    except (OSError, ValueError) as error:
        return NotStarted('could not start %s: %s' % (argv[0], error))
    if result.returncode:
        return 'exit %d: %s' % (result.returncode, stderr_tail(result.stderr))
    try:
        return result.stdout.decode('utf-8'), result.stderr
    except UnicodeDecodeError as error:
        return 'undecodable output: %s; stderr: %s' % (error, stderr_tail(result.stderr))


def _make_workdir():
    """A fresh directory with work/ and out/ inside, or NotStarted; never an exception."""
    try:
        root = Path(tempfile.mkdtemp(prefix='earbuilder-codex-'))
    except OSError as error:
        return NotStarted('could not create a working directory: ' + str(error))
    try:
        (root / 'work').mkdir()
        (root / 'out').mkdir()
        return root
    except OSError as error:
        problem = _remove(root)
        return NotStarted('could not create a working directory: ' + str(error) +
                          ('' if problem is None else '; could not remove the working directory: ' + problem))


def _remove(path):
    """Remove a directory tree: None, or the reason it could not be removed."""
    try:
        shutil.rmtree(path)
        return None
    except OSError as error:
        return str(error)


def _after_cleanup(outcome, problem):
    """Combine a process outcome with a failure to remove its working directory; a reply is then discarded."""
    if problem is None:
        return outcome
    note = 'could not remove the working directory: ' + problem
    if isinstance(outcome, NotStarted):
        return NotStarted(outcome.reason + '; ' + note)
    if isinstance(outcome, str):
        return outcome + '; ' + note
    return note + '; a reply was received and discarded'


def _run_codex(prompt, root, timeout=None):
    work, last = root / 'work', root / 'out' / 'last-message.txt'
    result = _run([os.environ.get('VOCAB_CODEX', 'codex'), 'exec', '--sandbox', 'read-only',
                   '--skip-git-repo-check', '-C', str(work), '--output-last-message', str(last), '-'],
                  prompt, str(work), timeout)
    if not isinstance(result, tuple):
        return result
    _, stderr = result
    try:
        text = last.read_bytes().decode('utf-8') if last.is_file() else ''
    except (OSError, UnicodeDecodeError) as error:
        return 'could not read last message: ' + str(error)
    return (text, None) if text.strip() else 'no last message: ' + stderr_tail(stderr)


def codex(prompt, purpose, unit, cache_dir, timeout=None, generation=0):
    def start():
        root = _make_workdir()
        if isinstance(root, NotStarted):
            return root
        outcome = _run_codex(prompt, root, timeout)
        return _reported_failure(_after_cleanup(outcome, _remove(root)))
    return _request('codex', prompt, purpose, unit, cache_dir, None, start, generation)


def claude(prompt, purpose, unit, cache_dir, workdir, resume=None, timeout=None):
    session = resume.session if isinstance(resume, Reply) else resume

    def start():
        argv = [os.environ.get('VOCAB_CLAUDE', 'claude'), '-p', '--output-format', 'json', '--tools', '']
        result = _run(argv + (['--resume', session] if session else []), prompt, str(workdir), timeout)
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
