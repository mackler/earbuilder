"""One immutable log of the provider requests of each author-form and author-slice run.

STORE/requests/<lemma>/runs/<run id>.json holds every call of one run, replay-only runs included, and is never
rewritten. STORE/requests/<lemma>/baseline.json, written once with the lemma's first log, lists the spellings
already authored before request logging began: their requests no log holds. The whole-word report adds the logs
up; it starts no request.

The pure part builds and parses the values; save, read and prior_spellings are the file boundary.
"""
import json
from dataclasses import dataclass

import agents
import author_form

FORMAT = 'request-log-v1'
BASELINE_FORMAT = 'request-baseline-v1'
COMMANDS = ('author-form', 'author-slice')
PROVIDERS = ('codex', 'claude')


@dataclass(frozen=True)
class RunLog:
    lemma: str
    command: str
    scope: str
    calls: tuple


@dataclass(frozen=True)
class InvalidLog:
    reason: str


@dataclass(frozen=True)
class Baseline:
    """The spellings authored before request logging began."""
    spellings: tuple


@dataclass(frozen=True)
class Unlogged:
    """Nothing has been logged for the lemma."""


def entry(lemma, command, scope, calls):
    """The log of one run: every call, without its duration."""
    return dict(format=FORMAT, lemma=lemma, command=command, scope=scope,
                calls=[dict(provider=c.provider, purpose=c.purpose, unit=c.unit, cached=c.cached, started=c.started)
                       for c in calls])


def call_problem(index, value):
    """Why value is not a logged call, or None."""
    where = 'calls[%d]' % index
    if not isinstance(value, dict):
        return where + ' is not an object'
    if value.get('provider') not in PROVIDERS:
        return where + '.provider is not codex or claude'
    for field in ('purpose', 'unit'):
        if not isinstance(value.get(field), str):
            return '%s.%s is not a string' % (where, field)
    for field in ('cached', 'started'):
        if not isinstance(value.get(field), bool):
            return '%s.%s is not true or false' % (where, field)
    return None


def parse(value):
    """A RunLog, or InvalidLog naming the field that is wrong: the typed constructor at the input boundary."""
    if not isinstance(value, dict):
        return InvalidLog('the log is not an object')
    if value.get('format') != FORMAT:
        return InvalidLog('format is not ' + FORMAT)
    for field in ('lemma', 'command', 'scope'):
        if not isinstance(value.get(field), str):
            return InvalidLog(field + ' is not a string')
    if value['command'] not in COMMANDS:
        return InvalidLog('command is not author-form or author-slice')
    calls = value.get('calls')
    if not isinstance(calls, list):
        return InvalidLog('calls is not a list')
    problem = next((p for p in (call_problem(i, c) for i, c in enumerate(calls)) if p), None)
    if problem:
        return InvalidLog(problem)
    return RunLog(value['lemma'], value['command'], value['scope'],
                  tuple(agents.Call(c['provider'], c['purpose'], c['unit'], c['cached'], c['started']) for c in calls))


def baseline_entry(lemma, spellings):
    return dict(format=BASELINE_FORMAT, lemma=lemma, spellings=list(spellings))


def parse_baseline(value):
    if not isinstance(value, dict) or value.get('format') != BASELINE_FORMAT:
        return InvalidLog('format is not ' + BASELINE_FORMAT)
    spellings = value.get('spellings')
    if not isinstance(spellings, list) or not all(isinstance(x, str) for x in spellings):
        return InvalidLog('spellings is not a list of strings')
    return Baseline(tuple(spellings))


def run_id(now, pid):
    """The name of a run's log: its UTC start time, to the microsecond, and its process id."""
    return '%s-%d' % (now.strftime('%Y%m%dT%H%M%S%fZ'), pid)


# Files -------------------------------------------------------------------------

def directory(home, lemma):
    return home / 'requests' / lemma


def prior_spellings(home, lemma):
    """The spellings that have an authoring record (STORE/authoring/<lemma>/<spelling>/sense-*.json), sorted."""
    root = home / 'authoring' / lemma
    if not root.is_dir():
        return ()
    return tuple(sorted(d.name for d in root.iterdir() if d.is_dir() and any(d.glob('sense-*.json'))))


def save(home, lemma, run_id, value, prior):
    """The baseline from prior when it is absent (created exclusively, never rewritten), then the run's log."""
    base = directory(home, lemma)
    try:
        base.mkdir(parents=True, exist_ok=True)
        with open(base / 'baseline.json', 'x', encoding='utf-8') as out:
            json.dump(baseline_entry(lemma, prior), out, ensure_ascii=False, indent=1)
    except FileExistsError:
        pass
    except OSError as error:
        raise author_form.Stop('could not write %s: %s' % (base / 'baseline.json', error))
    author_form.write_json(base / 'runs' / (run_id + '.json'), value)


def read_value(path, parser):
    try:
        parsed = parser(json.loads(path.read_bytes().decode('utf-8')))
    except (OSError, ValueError) as error:
        raise author_form.Stop('unusable request log %s: %s' % (path, error))
    if isinstance(parsed, InvalidLog):
        raise author_form.Stop('unusable request log %s: %s' % (path, parsed.reason))
    return parsed


def read(home, lemma):
    """(every RunLog in name order, the Baseline or Unlogged); Stop for an unusable file. O(F log F + B)."""
    base = directory(home, lemma)
    runs = tuple(read_value(f, parse) for f in sorted((base / 'runs').glob('*.json'))) if (base / 'runs').is_dir() else ()
    baseline = base / 'baseline.json'
    return runs, (read_value(baseline, parse_baseline) if baseline.is_file() else Unlogged())


def logged(home, lemma, command, scope, run_id, prior, author, calls_of):
    """author() with its calls logged: after it returns, or from a Stop that carries calls, which is re-raised."""
    try:
        value = author()
    except author_form.Stop as stop:
        if stop.calls:
            save(home, lemma, run_id, entry(lemma, command, scope, stop.calls), prior)
        raise
    save(home, lemma, run_id, entry(lemma, command, scope, calls_of(value)), prior)
    return value
