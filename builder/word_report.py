"""The whole word: its forms in word order across the authoring slices. Pure.

The infinitive comes first, then each author-slice slice in slices.SLICES order, then every other unit.
"""
import dataclasses
import unicodedata
from dataclasses import dataclass

import author_report
import form_coverage
import paradigm
import request_log
import slices


@dataclass(frozen=True)
class WordUnit:
    slice: str
    unit: paradigm.Unit


WORD_SLICES = ('infinitive',) + slices.SLICES


def is_infinitive(tag):
    """An affirmative SNK infinitive tag: VI, aspect, '+'."""
    return len(tag) == 4 and tag.startswith('VI') and tag[2] in slices.ASPECTS and tag[3] == '+'


def slice_units(p, name):
    """The units of an author-slice slice in slice order; () when the paradigm has none of its forms."""
    forms = slices.slice_forms(p, name)
    return tuple(unit for unit, _ in forms) if isinstance(forms, tuple) else ()


def word_units(p):
    """Every unit of the paradigm once, as a WordUnit, in word order: the infinitive, each slice, then the rest.

    The first occurrence of a unit decides its place and its slice; the removal of repeats is one linear pass.
    O(n·k + m log m) for n units with k tags, as slices.slice_forms."""
    infinitive = tuple(('infinitive', u) for u in p.units if not u.negated and any(is_infinitive(t) for t in u.tags))
    sliced = tuple((name, u) for name in slices.SLICES for u in slice_units(p, name))
    entries = infinitive + sliced + tuple(('other', u) for u in p.units)
    first = dict(reversed([(u, name) for name, u in entries]))
    return tuple(WordUnit(first[u], u) for u in dict.fromkeys(u for _, u in entries))


# The whole-word report -----------------------------------------------------------

@dataclass(frozen=True)
class ReportIdentity:
    lemma: str
    form: str
    tag: str


@dataclass(frozen=True)
class NotAFormReport:
    """A value of STORE/reports that is not a per-form report: a slice report, the word report or another file."""


@dataclass(frozen=True)
class InvalidSnapshot:
    reason: str


def nfc(text):
    return unicodedata.normalize('NFC', text)


def report_identity(value):
    """ReportIdentity of a per-form report read from STORE/reports, NotAFormReport for another value, or
    InvalidSnapshot naming the field of a per-form report that is not of its type. Nothing else is read first."""
    if not isinstance(value, dict) or not all(k in value for k in ('lemma', 'form', 'tag', 'meanings')):
        return NotAFormReport()
    bad = next((k for k in ('lemma', 'form', 'tag') if not isinstance(value[k], str)), None)
    if bad:
        return InvalidSnapshot(bad + ' is not a string')
    if not isinstance(value['meanings'], list):
        return InvalidSnapshot('meanings is not a list')
    return ReportIdentity(value['lemma'], value['form'], value['tag'])


# The closed shapes of the entries of a snapshot's lists, besides their sense: required and optional fields, each
# a string unless STRINGS (a list of strings). author_report.report and author_form.unfinished_of write them.
STRINGS = 'strings'
ENTRY_FIELDS = {
    'admitted': (dict(reviewId=str, level=str), {}),
    'exhausted': (dict(reviewId=str, level=str, reasons=STRINGS), {}),
    'remaining': (dict(status=str, reason=str), dict(reviewId=str, level=str)),
    'unfinished': (dict(reason=str), dict(reviewId=str, level=str)),
    'setAside': (dict(sourceId=str, text=str), {}),
}
LISTS = tuple(ENTRY_FIELDS)
MEANING_FIELDS = ('number', 'gloss', 'status', 'reason')
ROW_FIELDS = ('sense', 'form', 'tag', 'status', 'reason')


def of_type(value, kind):
    if kind == STRINGS:
        return isinstance(value, list) and all(isinstance(x, str) for x in value)
    return isinstance(value, kind)


def entry_problem(key, index, entry, number):
    """Why entry is not an entry of the list key for meaning number, or None."""
    where = '%s[%d]' % (key, index)
    if not isinstance(entry, dict):
        return where + ' is not an object'
    if entry.get('sense') != number:
        return where + '.sense is not ' + number
    required, optional = ENTRY_FIELDS[key]
    extra = set(entry) - {'sense'} - set(required) - set(optional)
    if extra:
        return '%s has the unknown field %s' % (where, sorted(extra)[0])
    fields = dict(required, **{k: v for k, v in optional.items() if k in entry})
    wrong = next((f for f, kind in fields.items() if f not in entry or not of_type(entry[f], kind)), None)
    return '%s.%s is missing or of the wrong type' % (where, wrong) if wrong else None


def row_problem(index, row):
    where = 'rows[%d]' % index
    if not isinstance(row, dict):
        return where + ' is not an object'
    wrong = next((f for f in ROW_FIELDS if not isinstance(row.get(f), str)), None)
    if wrong:
        return '%s.%s is not a string' % (where, wrong)
    if not of_type(row.get('sharedWith'), STRINGS):
        return where + '.sharedWith is not a list of strings'
    if not (row.get('plan') is None or isinstance(row.get('plan'), str)) or 'plan' not in row:
        return where + '.plan is not a string or null'
    return None


def first(problems):
    return next((p for p in problems if p), None)


def snapshot_problem(value, lemma, spelling, number):
    if not isinstance(value, dict):
        return 'the snapshot is not an object'
    if value.get('format') != 'meaning-outcome-v1':
        return 'format is not meaning-outcome-v1'
    for field, expected in (('lemma', lemma), ('form', spelling)):
        if not isinstance(value.get(field), str) or nfc(value[field]) != nfc(expected):
            return '%s is not %s' % (field, expected)
    if value.get('sense') != number:
        return 'sense is not ' + number
    wrong = next((f for f in ('tag', 'senseId') if not isinstance(value.get(f), str)), None)
    if wrong:
        return wrong + ' is not a string'
    meaning = value.get('meaning')
    if not isinstance(meaning, dict) or not all(isinstance(meaning.get(f), str) for f in MEANING_FIELDS):
        return 'meaning is not an object with a string number, gloss, status and reason'
    missing = next((f for f in ('produced',) + LISTS + ('rows',) if not isinstance(value.get(f), list)), None)
    if missing:
        return missing + ' is missing or not a list'
    if not of_type(value['produced'], STRINGS):
        return 'produced is not a list of strings'
    return (first(entry_problem(key, i, e, number) for key in LISTS for i, e in enumerate(value[key])) or
            first(row_problem(i, r) for i, r in enumerate(value['rows'])))


def parse_snapshot(value, lemma, spelling, number):
    """The snapshot of STORE/outcomes/<lemma>/<spelling>/sense-<number>.json, in its closed shape, or
    InvalidSnapshot naming the field: the report reads no field this has not checked."""
    problem = snapshot_problem(value, lemma, spelling, number)
    return InvalidSnapshot(problem) if problem else value


def objects_with(value, field, fields, kinds=()):
    """Why value[field] is not a list of objects with the string fields (and the fields of kinds), or None."""
    items = value.get(field)
    if not isinstance(items, list):
        return field + ' is missing or not a list'
    for i, item in enumerate(items):
        if not isinstance(item, dict) or not all(isinstance(item.get(f), str) for f in fields):
            return '%s[%d] is not an object with a string %s' % (field, i, ' and '.join(fields))
        for f, check in kinds:
            if not check(item):
                return '%s[%d].%s is missing or of the wrong type' % (field, i, f)
    return None


def legacy_problem(value, lemma, spelling, tags):
    if not isinstance(value, dict):
        return 'the report is not an object'
    wrong = next((f for f in ('lemma', 'form', 'tag') if not isinstance(value.get(f), str)), None)
    if wrong:
        return wrong + ' is not a string'
    if nfc(value['lemma']) != nfc(lemma):
        return 'lemma is not ' + lemma
    if nfc(value['form']) != nfc(spelling):
        return 'form is not ' + spelling
    if value['tag'] not in tags:
        return 'tag is not one of ' + ', '.join(tags)
    coverage = value.get('coverage')
    plan_ok = ('plan', lambda r: 'plan' in r and (r['plan'] is None or isinstance(r['plan'], str)))
    return (objects_with(value, 'meanings', MEANING_FIELDS) or
            (None if isinstance(coverage, dict) else 'coverage is missing or not an object') or
            objects_with(coverage, 'senses', ('id', 'number')) or objects_with(coverage, 'rows', ('sense',), (plan_ok,)) or
            first(objects_with(value, key, ('sense',)) for key in LISTS))


def parse_legacy_report(value, lemma, spelling, tags):
    """A saved form report of the unit spelling with tags, checked in every field that
    author_report.meaning_snapshots reads, or InvalidSnapshot naming the field."""
    problem = legacy_problem(value, lemma, spelling, tags)
    return InvalidSnapshot(problem) if problem else value


def tally(calls):
    """agents.ledger(calls) in one pass: O(C) where the ledger filters the calls once per form."""
    def zero():
        return dict(codex=0, claude=0, reused=0)
    overall, per_form = zero(), {}
    for c in calls:
        own = per_form.setdefault(c.unit, zero())
        for counts in (overall, own):
            if c.started and not c.cached and c.provider in ('codex', 'claude'):
                counts[c.provider] += 1
            if c.cached:
                counts['reused'] += 1
    return dict(total=overall['codex'] + overall['claude'], **overall, per_form=per_form)


UNREPORTED = 'authored, but no report holds its outcome; rerun its slice with --replay-only'
SESSION_LIMIT = 'assessment session limit reached; '


def in_meaning_order(sense_list, rows):
    """rows sorted stably by the rank of their meaning in sense_list, unlisted meanings last: the order a deck's merge
    leaves them in, so that the report and the deck are completed by one rule. O(S + P log P)."""
    rank = {s['id']: n for n, s in enumerate(sense_list)}
    return sorted(rows, key=lambda r: rank.get(r['sense'], len(rank)))


def report(lemma, meta, paradigm, senses, outcomes, attempted, runs, baseline):
    """The whole-word report from the stored records; every snapshot already accepted by parse_snapshot.

    outcomes: {(spelling, meaning number): snapshot}; attempted: the (spelling, number) that have an authoring
    record; runs: request_log.RunLog tuple; baseline: request_log.Baseline or Unlogged. Pure; it reads nothing.
    O(C + U log U + S·Σ_u T_u² + P log P) for C calls, U units, S meanings, T_u unit u's tags, P the snapshots' size."""
    units = word_units(paradigm)
    slice_of = {w.unit.spelling: w.slice for w in units}
    rank = {w.unit.spelling: i for i, w in enumerate(units)}
    cells = tuple((w, s, outcomes.get((w.unit.spelling, s.number))) for w in units for s in senses)

    def tagged(entry, w, tag):
        return author_report.tagged(entry, slice=w.slice, form=w.unit.spelling, tag=tag)

    def missing_reason(w, s):
        return UNREPORTED if (w.unit.spelling, s.number) in attempted else 'not attempted'

    def meaning(w, s, snap):
        if snap:
            return {f: snap['meaning'][f] for f in MEANING_FIELDS}
        return dict(number=s.number, gloss=s.gloss, status='uncovered', reason=missing_reason(w, s))

    def remaining(w, s, snap):
        if not snap:
            return [tagged(dict(sense=s.number, status='uncovered', reason=missing_reason(w, s)), w, w.unit.tags[0])]
        return [tagged(dict(e, reason=SESSION_LIMIT + e['reason']) if e['status'] == 'exhausted' else e, w, snap['tag'])
                for e in snap['remaining']]

    def listed(key):
        return [tagged(e, w, snap['tag']) for w, _, snap in cells if snap for e in snap[key]]
    reported = {w.unit.spelling for w, _, snap in cells if snap}
    names = WORD_SLICES + (('other',) if any(w.slice == 'other' for w in units) else ())
    calls = tuple(c for r in runs for c in r.calls)
    by_slice = tally(tuple(dataclasses.replace(c, unit=slice_of.get(c.unit, 'other')) for c in calls))['per_form']
    zero = dict(codex=0, claude=0, reused=0)
    if isinstance(baseline, request_log.Baseline):
        spellings = set(baseline.spellings)
    else:
        spellings = {sp for sp, _ in attempted} | {sp for sp, _ in outcomes}
    unrecorded = [dict(slice=slice_of.get(sp, 'other'), form=sp)
                  for sp in sorted(spellings, key=lambda sp: (rank.get(sp, len(rank)), sp))]
    sense_list = [dict(id=s.id, number=s.number, gloss=s.gloss) for s in senses]
    unit_list = [dict(form=w.unit.spelling, tags=list(w.unit.tags), slice=w.slice) for w in units]
    out_of_scope = [dict(form=o.form, tag=o.tag, headword=o.headword, reason=o.reason) for o in paradigm.out_of_scope]
    return dict(
        lemma=lemma, url=meta['url'], edition=meta['edition'], retrieved=meta['retrieved'],
        slices=[dict(name=n, forms=[w.unit.spelling for w in units if w.slice == n],
                     reported=[w.unit.spelling for w in units if w.slice == n and w.unit.spelling in reported])
                for n in names],
        forms=[dict(slice=w.slice, form=w.unit.spelling, tag=w.unit.tags[0], reported=w.unit.spelling in reported,
                    meanings=[meaning(w, s, outcomes.get((w.unit.spelling, s.number))) for s in senses])
               for w in units],
        produced=[dict(slice=w.slice, form=w.unit.spelling, tag=snap['tag'], sense=s.number, plan=plan)
                  for w, s, snap in cells if snap for plan in snap['produced']],
        admitted=listed('admitted'), exhausted=listed('exhausted'), unfinished=listed('unfinished'),
        remaining=[e for w, s, snap in cells for e in remaining(w, s, snap)],
        outOfScope=out_of_scope,
        requests=dict(tally(calls), per_slice={n: by_slice.get(n, zero) for n in names + tuple(
                          k for k in by_slice if k not in names)},
                      runs=len(runs), unrecorded=unrecorded, complete=not unrecorded),
        coverage=dict(edition=meta['edition'], senses=sense_list, notes=list(paradigm.notes), units=unit_list,
                      rows=form_coverage.completed_rows(sense_list, unit_list, in_meaning_order(
                          sense_list, [r for _, _, snap in cells if snap for r in snap['rows']])),
                      outOfScope=out_of_scope))
