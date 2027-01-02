"""`vocab author-form`: senses, sources, Codex drafting, gates, two assessments and the report of one form.

The I/O lives here; the decisions are the pure functions of drafting,
form_coverage and author_report. Nothing is fetched: the JÚĽŠ dictionary and
the SNK corpus forbid automated queries (web_sources.AUTOMATION), so meanings
come from the hand-copied senses file and sentences from it, the local UD
treebank and sentences imported with `vocab import`.

A meaning's authoring record (STORE/authoring/<lemma>/<form>/sense-<n>.json)
that holds a plan, an abstention or a final gate failure is frozen: it is never
drafted again here. Redrafting is the owner's deliberate, separate step: `vocab redraft`.
"""
import dataclasses
import datetime
import json
import lzma
import os
import re
import tempfile
import time
import unicodedata
from functools import lru_cache, reduce
from pathlib import Path

import agents
import assessment
import author_report
import drafting
import form_coverage
import paradigm as paradigms
import source_data
import sources
import web_sources

TREEBANK_SPLITS = ('ud-snk-train', 'ud-snk-dev', 'ud-snk-test')


class Stop(Exception):
    """A stop before or instead of a report: exit status 1, the problem on stderr as JSON."""
    def __init__(self, problem, calls=()):
        super().__init__(problem)
        self.problem, self.calls = problem, tuple(calls)

    def value(self):
        return dict(problem=self.problem, **({'requests': agents.ledger(self.calls)} if self.calls else {}))


# Inputs -----------------------------------------------------------------------

def file_name(lemma):
    """The lemma without diacritics, as data/senses/pisat.json is named; only the file name drops them."""
    return ''.join(c for c in unicodedata.normalize('NFD', lemma) if not unicodedata.combining(c))


def data_root():
    root = source_data.data_root(os.environ, source_data.REPO)
    if isinstance(root, source_data.InvalidRoot):
        raise Stop(root.reason)
    return root


def manifest():
    entries = source_data.parse_manifest(json.loads(source_data.MANIFEST.read_text(encoding='utf-8')))
    if isinstance(entries, source_data.ManifestError):
        raise Stop('invalid source manifest: ' + entries.reason)
    return entries


def source_path(source_id):
    return data_root() / next(e.path for e in manifest() if e.id == source_id)


def read_senses(lemma, path):
    try:
        value = json.loads(Path(path).read_bytes().decode('utf-8'))
    except (OSError, ValueError) as error:
        raise Stop('cannot read the senses file %s: %s' % (path, error))
    parsed = web_sources.parse_manual_senses(lemma, value)
    if isinstance(parsed, web_sources.Unavailable):
        raise Stop('%s: %s' % (path, parsed.reason))
    return parsed, dict(url=value['url'], edition=value['edition'], retrieved=value['retrieved'])


def retrieved_date(path):
    """The date the file was written, which source_data.py does when it downloads it."""
    return datetime.date.fromtimestamp(Path(path).stat().st_mtime).isoformat()


def treebank_sentences(paths, lemma):
    """The lemma's sentences of each CoNLL-U file, with provenance from the manifest entry of its file name."""
    by_name = {Path(e.path).name: e for e in manifest()}

    def one(path):
        entry = by_name.get(Path(path).name)
        if entry is None:
            raise Stop('no source manifest entry for the treebank file %s' % path)
        try:
            text = Path(path).read_text(encoding='utf-8')
            provenance = web_sources.treebank_provenance(entry, retrieved_date(path))
        except (OSError, ValueError) as error:
            raise Stop('cannot read the treebank file %s: %s' % (path, error))
        return web_sources.treebank_sentences(text, provenance, lemma)
    return tuple(s for path in paths for s in one(path))


def imported_sentences(state):
    """Sentences imported by hand with `vocab import`; their meaning is not established."""
    return tuple(web_sources.source_sentence(v['text'], v['kind'], 'manual', v['edition'], v['locator'], '',
                                             v['usage'], None)
                 for v in state.get('sources', {}).values())


def closeness_partition(paradigm, unit, sense, sentences):
    """(kept, set aside): the sentences carrying a form of the word or a collocate of the meaning, and the rest."""
    score = drafting.sentence_scorer(paradigm, unit, sense)
    scored = tuple((s, drafting.kept_import(unit, score(s))) for s in sentences)
    return tuple(s for s, near in scored if near), tuple(s for s, near in scored if not near)


def relevant(paradigm, unit, sense, sentences):
    """Imported sentences that carry a form of the word or a collocate of the meaning."""
    return closeness_partition(paradigm, unit, sense, sentences)[0]


def set_aside(paradigm, unit, sense, imported):
    """The imported sentences the closeness filter keeps from Codex for this meaning: {sense, sourceId, text}.

    They may have been gathered for another word, and ADR-011 limits Codex to the word's own sentences.
    """
    return tuple(dict(sense=sense.number, sourceId=s.id, text=s.text)
                 for s in closeness_partition(paradigm, unit, sense, imported)[1])


def select_unit(paradigm, form, tag):
    unit = next((u for u in paradigm.units if web_sources.same_spelling(u.spelling, form) and tag in u.tags), None)
    if unit is None:
        raise Stop('the morphology has no form %s with the tag %s under %s' % (form, tag, paradigm.lemma))
    return unit


# Authoring records -------------------------------------------------------------

def record_path(home, lemma, spelling, number):
    """STORE/authoring/<lemma>/<spelling>/sense-<n>.json, a meaning's authoring record."""
    return home / 'authoring' / lemma / spelling / ('sense-%s.json' % number)


def read_record(path):
    try:
        return json.loads(path.read_bytes().decode('utf-8')) if path.is_file() else {}
    except (OSError, ValueError) as error:
        raise Stop('unusable authoring record %s: %s' % (path, error))


@dataclasses.dataclass(frozen=True)
class UnusableRecord:
    reason: str


def redraft_generation(record):
    """The meaning's redraft generation (0 when the record names none), or UnusableRecord."""
    if not isinstance(record, dict):
        return UnusableRecord('the record must be a JSON object')
    value = record.get('redraftGeneration', 0)
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return UnusableRecord('redraftGeneration must be a non-negative integer')


def write_json(path, value):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False, suffix='.part') as out:
            json.dump(value, out, ensure_ascii=False, indent=1)
        os.replace(out.name, path)
    except (OSError, ValueError) as error:
        raise Stop('could not write %s: %s' % (path, error))


def without(record, key):
    return {k: v for k, v in record.items() if k != key}


def drafted_record(record, result, pool_ids):
    """The record after a drafting result; frozen results carry 'result', failures 'lastFailure'."""
    if isinstance(result, drafting.Drafted):
        return dict(without(record, 'lastFailure'), result=dict(kind='drafted'), plan=result.plan, pool=pool_ids)
    if isinstance(result, drafting.Abstained):
        return dict(without(record, 'lastFailure'), result=dict(kind='abstained', reason=result.reason), pool=pool_ids)
    if isinstance(result, drafting.GateFailed):
        return dict(without(record, 'lastFailure'), result=dict(kind='gate-failed', errors=list(result.errors)),
                    pool=pool_ids)
    if isinstance(result, drafting.DraftIncomplete):
        return record if result.reason == agents.DEFERRED else dict(record, lastFailure=dict(reason=result.reason))
    return without(record, 'lastFailure')


def failure_assessor(entry):
    """The assessor a stored groupFailures entry belongs to, or None when it names none.

    An entry written before entries carried their assessor names it in a leading 'assessor N', as
    assessment.blind_turn writes its reasons.
    """
    if isinstance(entry.get('assessor'), int):
        return entry['assessor']
    leading = re.match(r'assessor (\d+)\b', entry.get('reason', ''))
    return int(leading.group(1)) if leading else None


def owns(entry, assessment):
    """Whether a stored failure belongs to assessment: its own assessor's, or one that names no assessor."""
    return failure_assessor(entry) in (None, assessment.assessor)


def group_failures(record, reviews):
    """groupFailures after the reviews: set by a failure with its assessor, kept by that assessor's deferral,
    cleared once its assessor's assessment is no longer the incomplete one or none is incomplete."""
    def updated(failures, review):
        incomplete = [x for x in review.assessments if x.status == 'incomplete']
        stored = failures.get(review.review_id)
        if not incomplete:
            return without(failures, review.review_id)
        last = incomplete[-1]
        if last.reason == agents.DEFERRED:
            return failures if stored is None or owns(stored, last) else without(failures, review.review_id)
        return dict(failures, **{review.review_id: dict(assessor=last.assessor, reason=last.reason)})
    failures = reduce(updated, reviews, dict(record.get('groupFailures', {})))
    return dict(record, groupFailures=failures) if failures else without(record, 'groupFailures')


def reported_status(status, review, failures):
    """The group's status as reported: a stored failure, not a later deferral, supplies its last reason.

    failures is the record's groupFailures after group_failures. Only an awaiting group whose last
    assessment was deferred takes the stored reason, and only the stored failure of that assessment's own
    assessor (or one naming no assessor); any other status is its own account.
    """
    last = review.assessments[-1] if review.assessments else None
    stored = failures.get(review.review_id)
    if (status.status != 'awaiting-review' or stored is None or last is None
            or (last.status, last.reason) != ('incomplete', agents.DEFERRED) or not owns(stored, last)):
        return status
    reason = form_coverage.assessor_reason(dataclasses.replace(last, reason=stored['reason']))
    return dataclasses.replace(status, reasons=status.reasons[:-1] + (reason,))


def uncovered_reason(record, result):
    frozen = record.get('result', {})
    if frozen.get('kind') == 'abstained':
        return 'abstained: ' + frozen['reason']
    if frozen.get('kind') == 'gate-failed':
        return 'drafts failed the gates: ' + '; '.join(frozen['errors'])
    if isinstance(result, drafting.NotDrafted):
        return result.reason
    stored = record.get('lastFailure', {}).get('reason')
    return 'drafting incomplete: %s; a rerun retries' % (stored or result.reason)


def meaning_outcome(unit, record, result):
    """The coverage outcome of a meaning without a plan.

    A negated form is excluded as Unattested when no candidate carries it verbatim, or when the drafter abstained
    on it: it is never modified instead. A gate or provider failure, or undone work, stays Uncovered."""
    if isinstance(result, drafting.Unattested):
        return form_coverage.Unattested(result.reason)
    if unit.negated and record.get('result', {}).get('kind') == 'abstained':
        return form_coverage.Unattested(drafting.UNATTESTED_REASON)
    return form_coverage.Uncovered(uncovered_reason(record, result))


# The command -------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class Meaning:
    sense: object
    record: dict
    outcome: object
    statuses: tuple
    calls: tuple
    deferred: bool
    reviews: tuple


def author_meaning(context, sense):
    paradigm, unit, store, budget = context['paradigm'], context['unit'], context['store'], context['budget']
    path = record_path(store, paradigm.lemma, unit.spelling, sense.number)
    record = read_record(path)
    generation = redraft_generation(record)
    if isinstance(generation, UnusableRecord):
        raise Stop('unusable authoring record %s: %s' % (path, generation.reason))
    result, calls, deferred = None, (), False
    if 'result' not in record:
        sentences = context['treebank'] + sense.examples + relevant(paradigm, unit, sense, context['imported'])
        result = drafting.draft_for_sense(paradigm, unit, sense, sentences, context['contrast_rows_of'],
                                          store / 'agent-cache', budget, generation=generation)
        calls = tuple(getattr(result, 'calls', ()))
        if isinstance(result, drafting.ProviderUnavailable):
            raise Stop(result.reason, tuple(c for group in context['calls'] for c in group) + calls)
        deferred = isinstance(result, drafting.DraftIncomplete) and result.reason == agents.DEFERRED
        pool = [c.sentence.id for c in drafting.candidate_pool(paradigm, unit, sense, sentences)]
        updated = drafted_record(record, result, pool)
        if updated != record:
            write_json(path, updated)
        record = updated
    plan = record.get('plan')
    if not plan:
        return Meaning(sense, record, meaning_outcome(unit, record, result), (), calls,
                       deferred, ())
    reviews = tuple(assessment.review_group(plan, gi, store / 'assessments', store / 'agent-cache', budget)
                    for gi in range(len(plan['groups'])))
    updated = group_failures(record, reviews)
    failures = updated.get('groupFailures', {})
    statuses = tuple(reported_status(form_coverage.group_status(g['level'], r), r, failures)
                     for g, r in zip(plan['groups'], reviews))
    if updated != record:
        write_json(path, updated)
    review_calls = tuple(c for r in reviews for c in r.calls)
    held = any(x.status == 'incomplete' and x.reason == agents.DEFERRED for r in reviews for x in r.assessments)
    return Meaning(sense, updated, form_coverage.outcome_of(plan, statuses), statuses, calls + review_calls,
                   deferred or held, reviews)


def unfinished_of(meaning):
    plan = meaning.record.get('plan') or {}
    levels = {(r.review_id): g['level'] for g, r in zip(plan.get('groups', []), meaning.reviews)}
    drafting_failure = ([dict(sense=meaning.sense.number, reason=meaning.record['lastFailure']['reason'])]
                        if 'lastFailure' in meaning.record else [])
    return drafting_failure + [dict(sense=meaning.sense.number, reviewId=rid, level=levels.get(rid, ''),
                                    reason=f['reason'])
                               for rid, f in meaning.record.get('groupFailures', {}).items()]


def budgets(a, start, clock):
    deadline = None if a.deadline_seconds is None else start + a.deadline_seconds
    agent = (agents.REPLAY_ONLY if a.replay_only else
             agents.RequestBudget(deadline, a.request_timeout or agents.TIMEOUT, clock))
    return agent, agents.RequestBudget(deadline, 0, clock)


@dataclasses.dataclass(frozen=True)
class Lexical:
    """The word's inputs: its meanings, the senses file's provenance, the chosen meanings and its paradigm."""
    senses: tuple
    meta: dict
    chosen: tuple
    paradigm: object
    morphology: object


@dataclasses.dataclass(frozen=True)
class Sentences:
    """The sentences every form of the word drafts from, and the contrast rows of other lemmas."""
    treebank: tuple
    imported: tuple
    contrast_rows_of: object


@dataclasses.dataclass(frozen=True)
class FormResult:
    """One form's authoring: its meanings, coverage rows, plans and this form's own calls."""
    unit: object
    tag: str
    done: tuple
    coverage: dict
    drafts: dict
    calls: tuple
    deferred: bool
    unfinished: tuple
    set_aside: tuple


def lexical_inputs(a):
    root = None if a.senses and a.morphology and a.treebank else data_root()
    senses, meta = read_senses(a.lemma, a.senses or root / 'senses' / (file_name(a.lemma) + '.json'))
    chosen = tuple(s for s in senses if not a.sense or s.number in a.sense)
    unknown = set(a.sense) - {s.number for s in senses}
    if unknown:
        raise Stop('no meaning numbered %s in the senses file' % ', '.join(sorted(unknown)))
    morphology = a.morphology or source_path('morphology')
    return Lexical(senses, meta, chosen, read_word_paradigm(a.lemma, morphology), morphology)


def read_word_paradigm(lemma, path):
    """The lemma's paradigm from the morphology database at path; Stop for an unreadable file."""
    try:
        return paradigms.read_paradigm(lemma, path)
    except (OSError, EOFError, ValueError, lzma.LZMAError) as error:
        raise Stop('cannot read the morphology %s: %s' % (path, error))


def sentence_inputs(a, state, lexical):
    contrast_rows_of = lru_cache(maxsize=None)(lambda other: sources.inventory(other, lexical.morphology))
    treebank = treebank_sentences(a.treebank or tuple(source_path(s) for s in TREEBANK_SPLITS), a.lemma)
    return Sentences(treebank, imported_sentences(state), contrast_rows_of)


def kept_rows(rows, tags):
    """The coverage rows whose tag is one of tags, in their order."""
    wanted = frozenset(tags)
    return [r for r in rows if r['tag'] in wanted]


def author_unit(lexical, sentences, unit, tag, home, agent_budget, prior_calls=(), row_tags=()):
    """One form's meanings authored in turn; Stop for a stop.

    prior_calls: one tuple of agents.Call per earlier form of the command. The calls stay grouped, one group
    per earlier form and then per earlier meaning, and are flattened only for a Stop.
    row_tags: the tags whose coverage rows the form keeps, every one carrying the unit's outcome; () keeps only tag's."""
    paradigm, chosen = lexical.paradigm, lexical.chosen
    context = dict(paradigm=paradigm, unit=unit, store=home, budget=agent_budget, treebank=sentences.treebank,
                   imported=sentences.imported, contrast_rows_of=sentences.contrast_rows_of)
    done = reduce(lambda acc, sense: acc + (author_meaning(dict(context, calls=prior_calls + tuple(m.calls for m in acc)),
                                                           sense),), chosen, ())
    one_form = dataclasses.replace(paradigm, units=(unit,), out_of_scope=())
    coverage = form_coverage.report(one_form, chosen, {(m.sense.id, unit.spelling): m.outcome for m in done},
                                    lexical.meta['edition'])
    coverage = dict(coverage, rows=kept_rows(coverage['rows'], row_tags or (tag,)))
    return FormResult(unit, tag, done, coverage,
                      {m.sense.number: m.record['plan'] for m in done if m.record.get('plan')},
                      tuple(c for m in done for c in m.calls), any(m.deferred for m in done),
                      tuple(u for m in done for u in unfinished_of(m)),
                      tuple(e for sense in chosen for e in set_aside(paradigm, unit, sense, sentences.imported)))


def publication_coverage(lexical, coverage):
    """The coverage a publication stores: the rows authored, every meaning of the senses file, the paradigm's
    units in word order ({form, tags, slice}) and its out-of-scope forms. The deck completes the other rows."""
    import word_report
    return dict(coverage, senses=[dict(id=s.id, number=s.number, gloss=s.gloss) for s in lexical.senses],
                units=[dict(form=w.unit.spelling, tags=list(w.unit.tags), slice=w.slice)
                       for w in word_report.word_units(lexical.paradigm)],
                outOfScope=[dict(form=o.form, tag=o.tag, headword=o.headword, reason=o.reason)
                            for o in lexical.paradigm.out_of_scope])


def form_report(lexical, result, render_deferred, form):
    """The authoring report of one form; form is the spelling the report carries."""
    return author_report.report(lexical.paradigm.lemma, form, result.tag, lexical.meta,
                                result.coverage, result.drafts, {m.sense.number: m.statuses for m in result.done},
                                result.calls, result.deferred, list(result.unfinished), render_deferred,
                                set_aside=result.set_aside)


def this_run():
    """The id of this run's request log, from the clock and the process id: read here, at the boundary."""
    import request_log
    return request_log.run_id(datetime.datetime.now(datetime.timezone.utc), os.getpid())


def run(a, state, home, clock=time.monotonic):
    """The authoring report of one form, saved under STORE/reports; Stop for a stop.

    clock is the monotonic time source of both budgets; the deadline counts from its first reading. The run's
    calls are logged (request_log) once authoring ends, before publication."""
    import request_log
    start = clock()
    lexical = lexical_inputs(a)
    unit = select_unit(lexical.paradigm, a.form, a.tag)
    sentences = sentence_inputs(a, state, lexical)
    agent_budget, render_budget = budgets(a, start, clock)
    lemma = lexical.paradigm.lemma
    result = request_log.logged(home, lemma, 'author-form', '%s %s' % (a.form, a.tag), this_run(),
                                request_log.prior_spellings(home, lemma),
                                lambda: author_unit(lexical, sentences, unit, a.tag, home, agent_budget),
                                lambda r: r.calls)
    published = (publish(a, home, result.done, publication_coverage(lexical, result.coverage), render_budget)
                 if a.publish else dict(renderDeferred=False))
    report = form_report(lexical, result, published['renderDeferred'], a.form)
    save_report(home, report)
    return report


def save_report(home, report):
    """STORE/reports/<lemma>-<form>-<tag>.json, named by the report's own lemma, form and tag, and one outcome
    snapshot per meaning, STORE/outcomes/<lemma>/<NFC form>/sense-<n>.json, which a later run of that meaning
    replaces while the snapshots of other meanings stay."""
    write_json(home / 'reports' / ('%s-%s-%s.json' % (report['lemma'], report['form'], report['tag'])), report)
    form = unicodedata.normalize('NFC', report['form'])
    for snapshot in author_report.meaning_snapshots(report):
        write_json(home / 'outcomes' / report['lemma'] / form / ('sense-%s.json' % snapshot['sense']), snapshot)


def plans_and_receipts(done):
    """The plans of the meanings that have one, and the receipts of their admitted groups."""
    return ([m.record['plan'] for m in done if m.record.get('plan')],
            [r for m in done for review in m.reviews for r in assessment.receipt(review)])


def publish(a, home, done, coverage, render_budget):
    """Stage and commit the meanings' plans, admitted receipts, audio and coverage into the deck --publish names.

    done may hold the meanings of several forms; coverage then holds every form's rows, in one commit."""
    import subprocess
    from scaffold import publish as publishing
    import scaffold.regulus_render as regulus_render
    plans, receipts = plans_and_receipts(done)
    voice = a.lili or source_path('lili-model')
    try:
        published = publishing.publish(a.publish, home, a.lemma, plans, receipts, coverage,
                                       a.piper_python or '/usr/bin/python3', voice, render_budget)
    except regulus_render.RenderError as error:
        raise Stop(str(error))
    except publishing.CommitInterrupted as error:
        raise Stop('publication interrupted during its commit, so the deck may be partly updated; '
                   'rerun the same command to complete it: %s' % error)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise Stop('publication failed, the deck is unchanged: %s' % error)
    return dict(renderDeferred=published.render_deferred)


# Redrafting --------------------------------------------------------------------

def redrafted_record(record):
    """The record a redraft leaves: only the raised redraft generation, so the meaning is no longer frozen;
    or the UnusableRecord of an unusable one."""
    generation = redraft_generation(record)
    return generation if isinstance(generation, UnusableRecord) else {'redraftGeneration': generation + 1}


def path_component(value):
    """Whether value names one directory entry: not empty, '.' or '..', and without '/' or NUL."""
    return value not in ('', '.', '..') and '/' not in value and '\0' not in value


def redraft(a, home):
    """`vocab redraft LEMMA FORM SENSE`: unfreeze one authored meaning. No cache entry is deleted; the raised
    generation enters every drafting cache key, so no earlier reply is replayed."""
    lemma, form = unicodedata.normalize('NFC', a.lemma), unicodedata.normalize('NFC', a.form)
    for name, value in (('lemma', lemma), ('form', form), ('sense', a.sense)):
        if not path_component(value):
            raise Stop('the %s must be a single path component: %r' % (name, value))
    path = record_path(home, lemma, form, a.sense)
    if not path.is_file():
        raise Stop('no authoring record for %s %s sense %s: %s' % (lemma, form, a.sense, path))
    updated = redrafted_record(read_record(path))
    if isinstance(updated, UnusableRecord):
        raise Stop('unusable authoring record %s: %s' % (path, updated.reason))
    write_json(path, updated)
    return {'record': str(path), 'redraftGeneration': updated['redraftGeneration']}
