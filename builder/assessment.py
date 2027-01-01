"""Two blind Claude Code assessments per exercise group (ADR-004, ADR-011).

Each assessment is a fresh session in its own empty directory: it first
answers the group's questions without the key, and the answers are
checkpointed in the store before a second turn shows it the key. Records are
kept, never replaced once judged, and replayed without new requests.
"""
import datetime
import json
import os
import re
import secrets
import tempfile
from dataclasses import dataclass
from functools import reduce
from pathlib import Path

import agents
from utf8_text import unencodable_path
from interchange import check, obj, enum, TEXT, run_core

PROMPTS = Path(__file__).resolve().parent / 'prompts'
REQUIRED = 2
MAX_ASSESSORS = 3
MAX_BLIND_ATTEMPTS = 2
RATING = obj(verdict=enum('pass', 'fail', 'uncertain'), reason=TEXT)
DECISIONS = {'pass': 'Passed', 'fail': 'Failed', 'uncertain': 'Unsure'}
DISPOSITIONS = {'Reviewed': 'reviewed', 'NeedsRepair': 'needs-repair', 'AwaitingReview': 'awaiting-review'}


@dataclass(frozen=True)
class Incomplete:
    reason: str


@dataclass(frozen=True)
class Assessment:
    assessment_id: str
    assessor: int
    status: str
    evaluation: object
    reason: str
    calls: tuple
    record: str = ''
    session: str = ''


@dataclass(frozen=True)
class GroupReview:
    review_id: str
    assessment_id: str
    disposition: str
    reasons: tuple
    assessments: tuple
    calls: tuple


def assessment_id(plan, group):
    """Identity of what an assessor judges: more than the receipt key review_id covers."""
    from scaffold.package import assessment_id as package_assessment_id
    return package_assessment_id(plan, group)


def blind_rows(group, aliases):
    """aliases maps item id to alias; the rows carry no answers, roles or source metadata."""
    mapping = {aliases[item['id']]: item['id'] for item in group['items']}
    by_id = {item['id']: item for item in group['items']}
    rows = [dict(id=alias, statement=by_id[mapping[alias]]['statement'], question=by_id[mapping[alias]]['question'])
            for alias in sorted(mapping)]
    return mapping, rows


def fill(template, header, data):
    text = (PROMPTS / template).read_text(encoding='utf-8')
    return text.replace('{{header}}', header).replace('{{data}}', json.dumps(data, ensure_ascii=False, indent=1))


def blind_prompt(header, rows):
    return fill('blind-v1.md', header, rows)


def role(item_id, group):
    if item_id.startswith('control'):
        return 'control (target-free distractor); its stated purpose: ' + group['controlPurpose']
    return 'pair original, with the target form' if item_id.endswith('a') else 'pair variant, with the contrast form'


def judgment_prompt(header, plan, group, mapping, answers):
    from scaffold.package import audible_steps
    by_id = {item['id']: item for item in group['items']}
    data = dict(
        meaning=dict(lemma=plan['vocabulary']['lemma'], form=plan['form'], tags=[plan['vocabulary']['tag']] + plan['vocabulary']['sharedTags'],
                     sense=plan['meaning'], senseGloss=plan['vocabulary'].get('senseGloss', ''),
                     contrast=plan['contrast'], contrastMeaning=plan['contrastMeaning']),
        level=group['level'], controlPurpose=group['controlPurpose'],
        items=[dict(id=alias, statement=by_id[mapping[alias]]['statement'], question=by_id[mapping[alias]]['question'],
                    answer=by_id[mapping[alias]]['answer'], role=role(mapping[alias], group),
                    yourAnswer=answers[alias])
               for alias in sorted(mapping)],
        source=plan['source'], setAside=plan['source'].get('basis', {}).get('setAside', []),
        steps=audible_steps(plan))
    return fill('judge-v1.md', header, data)


def reply_value(text):
    fences = re.findall(r'```json[ \t]*\n(.*?)```', text, re.S)
    try:
        return json.loads(fences[-1] if fences else text)
    except ValueError:
        return None


def parse_answers(text, mapping):
    value = reply_value(text)
    unusable = unencodable_path(value)
    if unusable:
        return Incomplete('the blind reply has unusable text at ' + unusable)
    answers = value.get('answers') if isinstance(value, dict) else None
    if not isinstance(answers, dict) or set(answers) != set(mapping):
        return Incomplete('the blind reply does not answer exactly every id')
    if not all(isinstance(x, str) and x.strip() for x in answers.values()):
        return Incomplete('the blind reply has an empty answer')
    return answers


def judgment_problem(value, mapping):
    """Why value is not a judgment of exactly the ids of mapping and the group, or None."""
    if not isinstance(value, dict) or set(value) != {'items', 'group'} or not isinstance(value['items'], dict) \
            or set(value['items']) != set(mapping):
        return 'the judgment does not judge exactly every id and the group'
    try:
        for rating in [value['group'], *value['items'].values()]:
            check(rating, RATING)
    except ValueError as error:
        return 'malformed judgment: ' + str(error)
    return None


def parse_judgment(text, mapping):
    value = reply_value(text)
    unusable = unencodable_path(value)
    if unusable:
        return Incomplete('the judgment has unusable text at ' + unusable)
    problem = judgment_problem(value, mapping)
    return Incomplete(problem) if problem else value


def evaluation(judgment):
    items = ','.join(DECISIONS[judgment['items'][alias]['verdict']] for alias in sorted(judgment['items']))
    return 'Independent Model %s [%s]' % (DECISIONS[judgment['group']['verdict']], items)


def judgment_reasons(judgment):
    return tuple(('group' if alias is None else 'item') + ' ' + r['verdict'] + ': ' + r['reason']
                 for alias, r in [(None, judgment['group'])] + sorted(judgment['items'].items())
                 if r['verdict'] != 'pass')


# The record store ------------------------------------------------------------

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def record_path(record_dir, aid, assessor):
    return Path(record_dir) / ('%s-%d.json' % (aid, assessor))


# Ordinary storage failures; a RuntimeError (a stop) is never caught here.
STORAGE_ERRORS = (OSError, ValueError)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _strings(value, *names):
    return isinstance(value, dict) and all(isinstance(value.get(n), str) for n in names)


def _string_map(value):
    return isinstance(value, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in value.items())


def record_problem(record):
    """The first fault of a stored record's fields and their relations, or None."""
    if not isinstance(record, dict):
        return 'the record is not an object'
    if not _strings(record, 'assessment_id', 'review_id'):
        return 'assessment_id and review_id must be strings'
    if not (_is_int(record.get('assessor')) and _is_int(record.get('attempts'))):
        return 'assessor and attempts must be integers'
    if not 0 <= record['attempts'] <= MAX_BLIND_ATTEMPTS:
        return 'attempts must be from 0 to %d' % MAX_BLIND_ATTEMPTS
    aliases, mapping = record.get('aliases'), record.get('mapping')
    if not _string_map(aliases) or len(set(aliases.values())) != len(aliases):
        return 'aliases must be an object of distinct strings'
    if not _string_map(mapping) or mapping != {alias: item for item, alias in aliases.items()}:
        return 'mapping must be the inverse of aliases'
    calls = record.get('calls')
    if not isinstance(calls, list) or not all(_strings(c, 'provider', 'purpose', 'unit') for c in calls):
        return 'calls must be a list of objects with provider, purpose and unit'
    if 'pending' in record and not (_strings(record['pending'], 'sessionDir')
                                    and _is_int(record['pending'].get('attempt'))
                                    and 1 <= record['pending']['attempt'] <= MAX_BLIND_ATTEMPTS):
        return 'pending must hold an attempt from 1 to %d and a sessionDir' % MAX_BLIND_ATTEMPTS
    purposes = [c['purpose'] for c in calls]
    if 'judgment' in record and 'checkpoint' not in record:
        return 'a judgment needs the checkpoint of its blind answers'
    if 'checkpoint' in record:
        if not _strings(record, 'checkpoint', 'session', 'sessionDir'):
            return 'a checkpoint needs string checkpoint, session and sessionDir'
        if not record['session'].strip() or purposes not in (['blind'], ['blind', 'judgment']) \
                or any(c['provider'] != 'claude' for c in calls):
            return 'a checkpoint needs a session and its blind turn in calls'
        answers = record.get('answers')
        if not _string_map(answers) or set(answers) != set(mapping):
            return 'answers must answer exactly the aliases with strings'
    if 'judgment' in record:
        if purposes != ['blind', 'judgment']:
            return 'a judgment needs its blind and judgment turns in calls'
        if not isinstance(record.get('judged'), str):
            return 'judged must be a string'
        problem = judgment_problem(record['judgment'], mapping)
        if problem:
            return problem
    if 'abandoned' in record and not isinstance(record['abandoned'], str):
        return 'abandoned must be a string'
    return None


@dataclass(frozen=True)
class Expected:
    """The identity of the assessment a record path was built for."""
    assessment_id: str
    review_id: str
    assessor: int
    item_ids: tuple


def expected_of(plan, group, assessor):
    from scaffold.package import review_id
    return Expected(assessment_id(plan, group), review_id(plan, group), assessor, tuple(item_ids(group)))


def _session_dir_pattern(expected):
    """The session-directory names of the expected assessor: '<assessment>-<assessor>-<attempt>', attempt as '%d' writes it."""
    return re.escape('%s-%d-' % (expected.assessment_id, expected.assessor)) + '([1-9][0-9]*)'


def _own_session_dir(record, expected):
    """Whether sessionDir names one of the record's attempts, matched directly rather than enumerated."""
    m = re.fullmatch(_session_dir_pattern(expected), Path(record['sessionDir']).name)
    return bool(m) and len(m.group(1)) <= len(str(record['attempts'])) and int(m.group(1)) <= record['attempts']


def record_fits(record, expected):
    """Why a well-formed record does not belong to the expected assessment, or None."""
    if record['assessment_id'] != expected.assessment_id:
        return 'assessment_id does not match the requested assessment'
    if record['review_id'] != expected.review_id:
        return 'review_id does not match the requested group'
    if record['assessor'] != expected.assessor:
        return 'assessor does not match the requested assessor'
    if set(record['aliases']) != set(expected.item_ids):
        return 'aliases do not fit the items of the assessed group'
    if 'checkpoint' in record and not _own_session_dir(record, expected):
        return 'sessionDir does not belong to this assessor'
    return None


def _unusable(path, reason):
    return Incomplete('unusable assessment record %s: %s' % (path, reason))


def load_record(path, expected):
    """The stored record, None when there is no file, or Incomplete for one that cannot be used."""
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return None
    except OSError as error:
        return _unusable(path, 'could not read it: ' + str(error))
    try:
        value = json.loads(data.decode('utf-8'))
    except ValueError as error:
        return _unusable(path, str(error))
    unusable = unencodable_path(value)
    if unusable:
        return _unusable(path, unusable + ' must be valid UTF-8 text')
    problem = record_problem(value) or record_fits(value, expected)
    return _unusable(path, problem) if problem else value


def _remove_part(part):
    """Remove a temporary file that was created: '', or the text to append to the failure."""
    if part is None:
        return ''
    try:
        Path(part).unlink(missing_ok=True)
        return ''
    except OSError as error:
        return '; could not remove the partial file %s: %s' % (part, error)


def create_record(path, record):
    """Create the record; os.link refuses an existing destination and never overwrites it."""
    part = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False, suffix='.part') as out:
            part = out.name
            json.dump(record, out, ensure_ascii=False, indent=1)
        os.link(part, path)
    except STORAGE_ERRORS as error:
        return Incomplete('could not create the assessment record %s: %s%s' % (path, error, _remove_part(part)))
    leftover = _remove_part(part)
    return Incomplete('created the assessment record %s%s' % (path, leftover)) if leftover else record


def update_record(path, record):
    """Atomic replace, allowed only while the stored record lacks a judgment and is not abandoned."""
    stored = load_record(path, Expected(record['assessment_id'], record['review_id'], record['assessor'],
                                        tuple(record['aliases'])))
    if isinstance(stored, Incomplete):
        return stored
    if stored is not None and ('judgment' in stored or 'abandoned' in stored):
        raise ValueError('a judged or abandoned assessment record is never rewritten: ' + str(path))
    part = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False, suffix='.part') as out:
            part = out.name
            json.dump(record, out, ensure_ascii=False, indent=1)
        os.replace(part, path)
        return record
    except STORAGE_ERRORS as error:
        return Incomplete('could not write the assessment record %s: %s%s' % (path, error, _remove_part(part)))


def storage_failure(aid, assessor, path, reason, calls):
    """An incomplete assessment that keeps the calls incurred so far."""
    return Assessment(aid, assessor, 'incomplete', None, reason, tuple(calls), str(path))


def stored_calls(record):
    return tuple(agents.Call(c['provider'], c['purpose'], c['unit'], True, False) for c in record.get('calls', []))


def call_identity(call):
    return dict(provider=call.provider, purpose=call.purpose, unit=call.unit)


def outcome(record, path, status, calls, reason=''):
    return Assessment(record['assessment_id'], record['assessor'], status,
                      evaluation(record['judgment']) if status == 'complete' else None,
                      reason, tuple(calls), str(path), record.get('session', ''))


def stored_state(record, path):
    """The Assessment of a judged or abandoned record, returned with no request."""
    if 'abandoned' in record:
        return outcome(record, path, 'abandoned', stored_calls(record), record['abandoned'])
    if 'judgment' in record:
        return outcome(record, path, 'complete', stored_calls(record), '; '.join(judgment_reasons(record['judgment'])))
    return None


def abandon(path, record, reason, calls):
    stored = update_record(path, dict(record, abandoned=reason))
    if isinstance(stored, Incomplete):
        return storage_failure(record['assessment_id'], record['assessor'], path,
                               reason + '; could not record it: ' + stored.reason, calls)
    return outcome(stored, path, 'abandoned', calls, reason)


# Turns -----------------------------------------------------------------------

def unit_of(plan):
    return plan['vocabulary']['form']


def blind_turn(plan, gi, assessor, record_dir, cache_dir, budget=agents.UNLIMITED):
    """Create the record if needed and send turn 1, stopping after the checkpoint."""
    group = plan['groups'][gi]
    aid = assessment_id(plan, group)
    path = record_path(record_dir, aid, assessor)
    record = load_record(path, expected_of(plan, group, assessor))
    if record is None:
        from scaffold.package import review_id
        aliases = {item['id']: secrets.token_hex(6) for item in group['items']}
        mapping, _ = blind_rows(group, aliases)
        record = create_record(path, dict(assessment_id=aid, review_id=review_id(plan, group), assessor=assessor,
                                          aliases=aliases, mapping=mapping, attempts=0, calls=[]))
    if isinstance(record, Incomplete):
        return storage_failure(aid, assessor, path, record.reason, ())
    mapping, rows = blind_rows(group, record['aliases'])
    header = agents.header('blind', unit_of(plan), group['level'], assessor)
    prompt = blind_prompt(header, rows)
    cached = agents.lookup('claude', prompt, 'blind', unit_of(plan), cache_dir) if 'pending' in record else None
    action = blind_action(record, cached)
    if isinstance(action, Return):
        return stored_state(record, path) or outcome(record, path, 'checkpointed', stored_calls(record))
    if isinstance(action, Abandon):
        return abandon(path, without_pending(record), 'assessor %d %s' % (assessor, action.reason), ())
    if isinstance(action, Recover):
        reply, session_dir = action.reply, action.session_dir
    elif agents.deferred(budget, None):
        return outcome(record, path, 'incomplete', (), agents.DEFERRED)
    else:
        session_dir = Path(record_dir) / 'sessions' / ('%s-%d-%d' % (aid, assessor, action.attempt))
        try:
            session_dir.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            return storage_failure(aid, assessor, path, 'could not create the session directory %s: %s'
                                   % (session_dir, error), ())
        record = update_record(path, dict(record, attempts=action.attempt,
                                          pending=dict(attempt=action.attempt, sessionDir=str(session_dir))))
        if isinstance(record, Incomplete):
            return storage_failure(aid, assessor, path, record.reason, ())
        reply = agents.claude(prompt, 'blind', unit_of(plan), cache_dir, session_dir, timeout=budget.request_timeout)
        if isinstance(reply, agents.Failure):
            reason = 'assessor %d blind turn failed: %s' % (assessor, reply.reason)
            record = update_record(path, without_pending(record))
            if isinstance(record, Incomplete):
                return storage_failure(aid, assessor, path, reason + '; ' + record.reason, (reply.call,))
            if action.attempt >= MAX_BLIND_ATTEMPTS:
                return abandon(path, record, reason, (reply.call,))
            return outcome(record, path, 'incomplete', (reply.call,), reason)
    record = without_pending(record)
    answers = parse_answers(reply.text, mapping)
    if isinstance(answers, Incomplete):
        return abandon(path, dict(record, calls=[call_identity(reply.call)]),
                       'assessor %d: %s' % (assessor, answers.reason), (reply.call,))
    record = update_record(path, dict(record, session=reply.session, sessionDir=str(session_dir), answers=answers,
                                      checkpoint=now(), calls=[call_identity(reply.call)]))
    if isinstance(record, Incomplete):
        return storage_failure(aid, assessor, path, record.reason, (reply.call,))
    return outcome(record, path, 'checkpointed', (reply.call,))


def item_ids(group):
    return [item['id'] for item in group['items']]


@dataclass(frozen=True)
class Return:
    """The record is judged, abandoned or checkpointed: nothing to send."""


@dataclass(frozen=True)
class Recover:
    """An interrupted attempt whose reply was cached: process it in that attempt's directory."""
    reply: object
    session_dir: Path


@dataclass(frozen=True)
class Start:
    attempt: int


@dataclass(frozen=True)
class Abandon:
    reason: str


def blind_action(record, cached):
    """The next blind-turn action, from the stored record and the cached reply of a pending attempt."""
    if 'abandoned' in record or 'judgment' in record or 'checkpoint' in record:
        return Return()
    if 'pending' in record and cached is not None:
        return Recover(cached, Path(record['pending']['sessionDir']))
    attempt = record['attempts'] + 1
    return Abandon('blind attempt limit reached') if attempt > MAX_BLIND_ATTEMPTS else Start(attempt)


def without_pending(record):
    return {k: v for k, v in record.items() if k != 'pending'}


def assess(plan, gi, assessor, record_dir, cache_dir, budget=agents.UNLIMITED):
    first = blind_turn(plan, gi, assessor, record_dir, cache_dir, budget)
    if first.status != 'checkpointed':
        return first
    group = plan['groups'][gi]
    path = Path(first.record)
    record = load_record(path, expected_of(plan, group, assessor))
    if not isinstance(record, dict):
        reason = record.reason if isinstance(record, Incomplete) else 'the checkpointed record %s is missing' % path
        return storage_failure(first.assessment_id, assessor, path, reason, first.calls)
    header = agents.header('judgment', unit_of(plan), group['level'], assessor)
    prompt = judgment_prompt(header, plan, group, record['mapping'], record['answers'])
    cached = agents.lookup('claude', prompt, 'judgment', unit_of(plan), cache_dir, record['session'])
    if agents.deferred(budget, cached):
        return outcome(record, path, 'incomplete', first.calls, agents.DEFERRED)
    reply = agents.claude(prompt, 'judgment', unit_of(plan), cache_dir, record['sessionDir'], resume=record['session'],
                          timeout=budget.request_timeout)
    calls = first.calls + ((reply.call,) if hasattr(reply, 'call') else ())
    if isinstance(reply, agents.Failure):
        return abandon(path, record, 'assessor %d judgment turn failed: %s' % (assessor, reply.reason), calls)
    judgment = parse_judgment(reply.text, record['mapping'])
    if isinstance(judgment, Incomplete):
        return abandon(path, dict(record, calls=record['calls'] + [call_identity(reply.call)]),
                       'assessor %d: %s' % (assessor, judgment.reason), calls)
    stored = update_record(path, dict(record, judgment=judgment, judged=now(),
                                      calls=record['calls'] + [call_identity(reply.call)]))
    if isinstance(stored, Incomplete):
        return storage_failure(first.assessment_id, assessor, path, stored.reason, calls)
    record = stored
    return outcome(record, path, 'complete', calls, '; '.join(judgment_reasons(judgment)))


def passing(assessment):
    return run_core('[' + assessment.evaluation + ']', 'admit', '1').strip() == 'Reviewed'


def review_group(plan, gi, record_dir, cache_dir, budget=agents.UNLIMITED):
    """Assessors in order until two are complete, one complete assessment fails, or the limit is reached."""
    from scaffold.package import review_id
    group = plan['groups'][gi]
    aid = assessment_id(plan, group)

    def step(state, assessor):
        done, stopped = state
        if stopped or sum(x.status == 'complete' for x in done) >= REQUIRED:
            return state
        result = assess(plan, gi, assessor, record_dir, cache_dir, budget)
        halt = result.status == 'incomplete' or (result.status == 'complete' and not passing(result))
        return done + (result,), halt

    assessments, stopped = reduce(step, range(1, MAX_ASSESSORS + 1), ((), False))
    complete = tuple(x for x in assessments if x.status == 'complete')
    evaluations = ','.join(x.evaluation for x in complete)
    disposition = DISPOSITIONS[run_core('[' + evaluations + ']', 'admit', str(REQUIRED)).strip()]
    limit = (('assessment session limit reached',)
             if disposition == 'awaiting-review' and not stopped and len(assessments) == MAX_ASSESSORS else ())
    reasons = tuple(x.reason for x in assessments if x.reason) + limit
    calls = tuple(c for x in assessments for c in x.calls)
    return GroupReview(review_id(plan, group), aid, disposition, reasons, assessments, calls)


def receipt(review):
    """The reviews.json receipt of a reviewed group, as a one-element tuple; () otherwise."""
    if review.disposition != 'reviewed':
        return ()
    complete = [x for x in review.assessments if x.status == 'complete']
    sessions = ', '.join(x.session for x in complete)
    return ((review.review_id, dict(verdict='pass', reviewer='Claude Code sessions %s (model, provisional)' % sessions,
                                    evidence=[x.record for x in complete], assessmentId=review.assessment_id)),)
