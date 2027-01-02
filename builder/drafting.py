"""Candidate sentences, the draft prompt, the reply shape and mechanical gates for a form.

Model output is untrusted: its complete shape is checked before any field is
used, and the plan the player receives is completed deterministically.
"""
import copy
import json
import re
from dataclasses import dataclass
from pathlib import Path

import agents
import web_sources
from utf8_text import unencodable_path

PROMPTS = Path(__file__).resolve().parent / 'prompts'
QUOTES = ' “”.«»'
CATEGORY_ORDER = {'corpus': 0, 'treebank': 1, 'dictionary': 2}
POS = {'V': 'VERB', 'S': 'NOUN', 'A': 'ADJ', 'P': 'PRON', 'N': 'NUM', 'D': 'ADV', 'E': 'ADP', 'O': 'CCONJ', 'T': 'PART', 'J': 'INTJ'}


@dataclass(frozen=True)
class Candidate:
    sentence: object
    closeness: int


@dataclass(frozen=True)
class Draft:
    sequence: dict
    contrast_lemma: str
    basis: dict


@dataclass(frozen=True)
class Abstention:
    reason: str


@dataclass(frozen=True)
class DraftError:
    reason: str


nfc = web_sources.nfc
same_spelling = web_sources.same_spelling


def words(text):
    return re.findall(r'\w+', nfc(text))


def has_word(text, spelling):
    return nfc(spelling) in words(text)


def lemma_spellings(paradigm):
    return web_sources.paradigm_spellings(paradigm) | {paradigm.lemma}


# Candidates -----------------------------------------------------------------

def attested_only(unit):
    """A negated form is sourced attested-only: ADR-008's modification never applies to it."""
    return unit.negated


def sentence_scorer(paradigm, unit, sense):
    """A function from a sentence to its closeness rank for the unit in the meaning.

    The paradigm and the meaning are read once, here, not once per sentence: 0 for the target, 1 for another
    form, 2 for a dictionary example of this meaning or a collocate, else 3."""
    target = nfc(unit.spelling)
    others = frozenset(nfc(u.spelling) for u in paradigm.units if not u.negated) - {target}
    near = frozenset(nfc(c) for c in web_sources.collocates(sense, paradigm))

    def score(sentence):
        tokens = frozenset(words(sentence.text))
        if target in tokens:
            return 0
        if tokens & others:
            return 1
        if (sentence.category == 'dictionary' and sentence.sense_id == sense.id) or tokens & near:
            return 2
        return 3
    return score


def closeness(paradigm, unit, sense, sentence):
    return sentence_scorer(paradigm, unit, sense)(sentence)


def sourceable(unit, closeness_rank):
    """Whether a candidate of this closeness may source the unit: an attested-only unit needs its exact spelling."""
    return closeness_rank == 0 or not attested_only(unit)


def kept_import(unit, closeness_rank):
    """Whether an imported sentence of this closeness is sent to Codex: it must be sourceable and carry a form of
    the word or a collocate of the meaning (closeness below 3)."""
    return closeness_rank < 3 and sourceable(unit, closeness_rank)


def candidate_pool(paradigm, unit, sense, sentences):
    """Dictionary examples of the chosen meaning or of none (an unlabelled import); ordered by closeness, category, id.

    For an attested-only unit only the candidates carrying its exact spelling (closeness 0) are kept.

    An unlabelled dictionary sentence is treated as a treebank one: the drafter states the meaning and the
    assessors judge it. An example labelled with another meaning is dropped.
    """
    kept = {s.id: s for s in sentences if s.category != 'dictionary' or s.sense_id in (sense.id, None)}
    score = sentence_scorer(paradigm, unit, sense)
    scored = (Candidate(s, score(s)) for s in kept.values())
    pool = (c for c in scored if sourceable(unit, c.closeness))
    return tuple(sorted(pool, key=lambda c: (c.closeness, CATEGORY_ORDER.get(c.sentence.category, 9), c.sentence.id)))


# Prompt ---------------------------------------------------------------------

def prompt_data(paradigm, unit, sense, pool, previous):
    data = dict(lemma=paradigm.lemma, target=unit.spelling, tags=list(unit.tags),
                meaning=dict(id=sense.id, number=sense.number, gloss=sense.gloss, phrases=list(sense.phrases)),
                forms=sorted(lemma_spellings(paradigm)),
                candidates=[dict(source_id=c.sentence.id, closeness=c.closeness, category=c.sentence.category,
                                 text=c.sentence.text, edition=c.sentence.edition, locator=c.sentence.locator)
                            for c in pool])
    if isinstance(previous, str):
        data['previousReply'] = previous[-4000:]
    elif previous is not None:
        data['previousDraft'] = dict(sequence=previous.sequence, contrastLemma=previous.contrast_lemma, basis=previous.basis)
    return data


def prompt_purpose(previous, feedback):
    """'repair' when there is a previous reply (a Draft or its raw text) or feedback on it, else 'draft'."""
    return 'draft' if previous is None and not feedback else 'repair'


ATTESTED_ONLY_PROMPT = ('\n- The target is a negated form, sourced attested-only: use verbatim a candidate that carries it in the '
                        'given meaning. Never modify a sentence for it (a "modified" basis is refused); if no candidate '
                        'carries the meaning, abstain.')


def draft_prompt(paradigm, unit, sense, pool, previous, feedback):
    """previous: None, the Draft to repair, or the raw text of a reply that could not be parsed."""
    purpose = prompt_purpose(previous, feedback)
    notes = ('' if not feedback else
             '\nRepair the previous draft (in the data block). Faults found in it:\n' +
             ''.join('- ' + ' '.join(f.split()) + '\n' for f in feedback))
    template = (PROMPTS / 'draft-v2.md').read_text(encoding='utf-8')
    return (template.replace('{{header}}', agents.header(purpose, unit.spelling))
            .replace('{{sourcing}}', ATTESTED_ONLY_PROMPT if attested_only(unit) else '')
            .replace('{{feedback}}', notes)
            .replace('{{data}}', json.dumps(prompt_data(paradigm, unit, sense, pool, previous), ensure_ascii=False, indent=1)))


# Reply shape ----------------------------------------------------------------

class Fault(Exception):
    """A shape fault at a JSON path; raised and caught only inside parse_reply."""


def fault(path, problem):
    raise Fault(path + ': ' + problem)


def check_object(value, path, required, optional=()):
    if not isinstance(value, dict):
        fault(path, 'must be an object')
    for key in value:
        if key not in required and key not in optional:
            fault(path + '.' + key, 'unexpected key')
    for key in required:
        if key not in value:
            fault(path + '.' + key, 'missing')


def check_string(value, path):
    if not isinstance(value, str):
        fault(path, 'must be a string')


def check_strings(value, path, keys):
    for key in keys:
        if key in value:
            check_string(value[key], path + '.' + key)


def check_list(value, path):
    if not isinstance(value, list):
        fault(path, 'must be a list')


def check_paired(value, path, first, second):
    """Two optional keys that are present together or not at all."""
    for present, absent in ((first, second), (second, first)):
        if present in value and absent not in value:
            fault(path + '.' + absent, 'missing: %s and %s come together' % (first, second))


def check_replacement(text, path):
    """A string package.validate uses as a re.sub replacement, so a backslash is never let through."""
    if '\\' in text:
        fault(path, 'must not contain a backslash')


def check_step(step, path):
    keys = ('text', 'contrast', 'derivation', 'meaning', 'contrastMeaning')
    check_object(step, path, keys, ('alternative', 'contrastChange'))
    check_strings(step, path, keys + ('alternative', 'contrastChange'))
    check_paired(step, path, 'alternative', 'contrastChange')
    if 'alternative' in step:
        check_replacement(step['alternative'], path + '.alternative')


def check_pair(pair, path):
    check_object(pair, path, ('statement', 'variant', 'question', 'answers', 'image', 'context'))
    check_strings(pair, path, ('statement', 'variant', 'question', 'context'))
    answers = pair['answers']
    if not isinstance(answers, list) or len(answers) != 2 or not all(isinstance(a, str) for a in answers):
        fault(path + '.answers', 'must be a list of two strings')
    if pair['image'] != '':
        fault(path + '.image', 'must be ""')


def check_group(group, path, level):
    if isinstance(group, dict) and 'otherControls' in group:
        fault(path + '.otherControls', 'authored sequences have exactly one control per group')
    check_object(group, path, ('level', 'derivation', 'controlPurpose', 'pairs', 'control'))
    check_strings(group, path, ('level', 'derivation', 'controlPurpose'))
    if group['level'] != level:
        fault(path + '.level', 'must be ' + level)
    check_list(group['pairs'], path + '.pairs')
    for i, pair in enumerate(group['pairs']):
        check_pair(pair, '%s.pairs[%d]' % (path, i))
    control = group['control']
    check_object(control, path + '.control', ('statement', 'question', 'answer', 'image'))
    check_strings(control, path + '.control', ('statement', 'question', 'answer'))
    if control['image'] != '':
        fault(path + '.control.image', 'must be ""')


def check_sequence(seq, path='$.sequence'):
    names = ('name', 'form', 'contrast', 'meaning', 'contrastMeaning')
    check_object(seq, path, names + ('steps', 'groups'), ('version', 'statementMeanings'))
    check_strings(seq, path, names)
    check_replacement(seq['contrast'], path + '.contrast')
    if 'version' in seq and (seq['version'] != 1 or isinstance(seq['version'], bool)):
        fault(path + '.version', 'must be 1 if present')
    if 'statementMeanings' in seq:
        meanings = seq['statementMeanings']
        if not isinstance(meanings, dict) or not all(isinstance(v, str) for v in meanings.values()):
            fault(path + '.statementMeanings', 'must be an object of strings')
    check_list(seq['steps'], path + '.steps')
    if len(seq['steps']) < 2:
        fault(path + '.steps', 'needs at least two steps')
    for i, step in enumerate(seq['steps']):
        check_step(step, '%s.steps[%d]' % (path, i))
    check_list(seq['groups'], path + '.groups')
    if len(seq['groups']) != 2:
        fault(path + '.groups', 'needs exactly two groups, short then authentic')
    for i, (group, level) in enumerate(zip(seq['groups'], ('short', 'authentic'))):
        check_group(group, '%s.groups[%d]' % (path, i), level)


def check_set_aside(items, path):
    check_list(items, path)
    for i, item in enumerate(items):
        at = '%s[%d]' % (path, i)
        check_object(item, at, ('source_id', 'reason'))
        check_strings(item, at, ('source_id', 'reason'))


def check_basis(basis, path='$.basis'):
    if not isinstance(basis, dict) or basis.get('kind') not in ('verbatim', 'modified'):
        fault(path + '.kind', 'must be verbatim or modified')
    if basis['kind'] == 'verbatim':
        check_object(basis, path, ('kind', 'source_id', 'setAside'))
    else:
        check_object(basis, path, ('kind', 'source_id', 'closeness', 'edits', 'setAside'))
        if not isinstance(basis['closeness'], int) or isinstance(basis['closeness'], bool):
            fault(path + '.closeness', 'must be an integer')
        check_list(basis['edits'], path + '.edits')
        for i, edit in enumerate(basis['edits']):
            at = '%s.edits[%d]' % (path, i)
            check_object(edit, at, ('from', 'to', 'reason'))
            check_strings(edit, at, ('from', 'to', 'reason'))
    check_string(basis['source_id'], path + '.source_id')
    check_set_aside(basis['setAside'], path + '.setAside')


def reply_json(text):
    fences = re.findall(r'```json[ \t]*\n(.*?)```', text, re.S)
    body = fences[-1] if fences else text
    try:
        return json.loads(body)
    except ValueError as error:
        fault('$', 'the reply holds no valid json object (%s)' % error)


def parse_reply(text):
    try:
        value = reply_json(text)
        unusable = unencodable_path(value)
        if unusable:
            fault(unusable, 'must be valid UTF-8 text')
        if isinstance(value, dict) and value.get('status') == 'abstain':
            check_object(value, '$', ('status', 'reason'))
            check_string(value['reason'], '$.reason')
            return Abstention(value['reason'])
        check_object(value, '$', ('status', 'sequence', 'contrastLemma', 'basis'))
        if value['status'] != 'draft':
            fault('$.status', 'must be draft or abstain')
        check_sequence(value['sequence'])
        check_string(value['contrastLemma'], '$.contrastLemma')
        check_basis(value['basis'])
        return Draft(value['sequence'], value['contrastLemma'], value['basis'])
    except Fault as error:
        return DraftError(str(error))


# Gates ----------------------------------------------------------------------

def bare(text):
    return text.strip(QUOTES)


def pool_by_id(pool):
    return {c.sentence.id: c for c in pool}


def apply_edits(original, edits):
    """The text after the edits in order, or None when a 'from' does not occur exactly once."""
    text = original
    for edit in edits:
        if text.count(edit['from']) != 1:
            return None
        text = text.replace(edit['from'], edit['to'])
    return text


def gate_known_sources(draft, pool):
    known = pool_by_id(pool)
    errors = () if draft.basis['source_id'] in known else ('basis source_id is not a candidate in the pool',)
    return errors + tuple('setAside source_id %s is not a candidate in the pool' % s['source_id']
                          for s in draft.basis['setAside'] if s['source_id'] not in known)


def gate_exact_spelling(draft, pool):
    accounted = {s['source_id'] for s in draft.basis['setAside'] if s['reason'].strip()}
    if draft.basis['kind'] == 'verbatim':
        accounted |= {draft.basis['source_id']}
    return tuple('exact-spelling candidate %s is neither used nor listed in basis.setAside with a reason' % c.sentence.id
                 for c in pool if c.closeness == 0 and c.sentence.id not in accounted)


def verbatim_matches(original, final):
    """A verbatim final step equals its source up to surrounding quotation marks and the full stop."""
    return bare(final) == bare(original)


def edits_reproduce(original, edits, final):
    """The recorded edits, applied in order to the original, give the final step text exactly (ADR-008)."""
    return apply_edits(original, edits) == final


def gate_final_text(draft, unit, pool):
    candidate = pool_by_id(pool).get(draft.basis['source_id'])
    if candidate is None:
        return ()
    final = draft.sequence['steps'][-1]['text']
    original = candidate.sentence.text
    errors = () if has_word(final, unit.spelling) else ('the final step lacks the target spelling ' + unit.spelling,)
    if draft.basis['kind'] == 'verbatim':
        return errors + (() if verbatim_matches(original, final) else ('a verbatim final step must equal the source sentence',))
    return errors + (
        (() if edits_reproduce(original, draft.basis['edits'], final) else
         ('the edits applied in order to the original do not give the final step text',)) +
        (('the original already contains the target spelling; use it verbatim',) if has_word(original, unit.spelling) else ()) +
        (() if draft.basis['closeness'] == candidate.closeness else
         ('basis closeness %d differs from the candidate closeness %d' % (draft.basis['closeness'], candidate.closeness),)))


def gate_form(draft, unit):
    return () if same_spelling(draft.sequence['form'], unit.spelling) else ('the sequence form must be ' + unit.spelling,)


def nfc_index(rows):
    """rows keyed by NFC spelling; canonically equivalent keys keep all their tags, first seen first."""
    index = {}
    for key, tags in rows.items():
        known = index.get(nfc(key), ())
        index = {**index, nfc(key): known + tuple(t for t in dict.fromkeys(tags) if t not in known)}
    return index


def gate_contrast(draft, unit, paradigm, contrast_rows):
    if same_spelling(draft.contrast_lemma, paradigm.lemma):
        return ('contrastLemma must be another word than ' + paradigm.lemma,)
    form = draft.sequence['contrast']
    return () if unit.tags[0] in nfc_index(contrast_rows).get(nfc(form), ()) else (
        'contrast form %s lacks the tag %s under %s' % (form, unit.tags[0], draft.contrast_lemma),)


def gate_controls(draft, paradigm):
    spellings = {nfc(s).casefold() for s in lemma_spellings(paradigm)}
    def mentions(text):
        return any(w.casefold() in spellings for w in words(text))
    return tuple('the %s group control contains a form of %s' % (g['level'], paradigm.lemma)
                 for g in draft.sequence['groups']
                 if any(mentions(g['control'][k]) for k in ('statement', 'question', 'answer')))


def gate_control_purpose(draft):
    return tuple('the %s group lacks a controlPurpose' % g['level'] for g in draft.sequence['groups']
                 if not g['controlPurpose'].strip())


def gate_attested(draft, unit):
    """A negated target is sourced attested-only: a modified basis is refused (ADR-008 never applies to it)."""
    return (('%s is a negated form, sourced attested-only: its source must carry it verbatim; '
             'ADR-008 modification never applies' % unit.spelling,)
            if attested_only(unit) and draft.basis['kind'] == 'modified' else ())


def gates(draft, unit, pool, paradigm, contrast_rows):
    return (gate_attested(draft, unit) +
            gate_known_sources(draft, pool) + gate_exact_spelling(draft, pool) + gate_final_text(draft, unit, pool) +
            gate_form(draft, unit) + gate_contrast(draft, unit, paradigm, contrast_rows) +
            gate_controls(draft, paradigm) + gate_control_purpose(draft))


# Plan -----------------------------------------------------------------------

def resolved_set_aside(basis, pool):
    known = pool_by_id(pool)
    return [dict(source_id=s['source_id'], reason=s['reason'], text=known[s['source_id']].sentence.text,
                 edition=known[s['source_id']].sentence.edition, locator=known[s['source_id']].sentence.locator,
                 category=known[s['source_id']].sentence.category)
            for s in basis['setAside'] if s['source_id'] in known]


def to_plan(draft, paradigm, unit, sense, pool):
    """The deterministic completion of a gated draft: never trusted from the model."""
    seq = copy.deepcopy(draft.sequence)
    candidate = pool_by_id(pool)[draft.basis['source_id']]
    s = candidate.sentence
    modified = draft.basis['kind'] == 'modified'
    kind = 'attested' if attested_only(unit) else draft.basis['kind']
    source = dict(edition=s.edition, locator=s.locator, text=seq['steps'][-1]['text'],
                  basis=dict(kind=kind, original=s.text,
                             edits=copy.deepcopy(draft.basis['edits']) if modified else [],
                             closeness=candidate.closeness, category=s.category, acquisition=s.acquisition,
                             retrieved=s.retrieved, terms=s.terms, setAside=resolved_set_aside(draft.basis, pool)))
    tag = unit.tags[0]
    vocabulary = dict(lemma=paradigm.lemma, sense=seq['meaning'], pos=POS.get(tag[:1], 'X'), form=seq['form'],
                      tag=tag, sharedTags=list(unit.tags[1:]), grammar='SNK tag ' + tag,
                      contrastLemma=draft.contrast_lemma, contrastForm=seq['contrast'],
                      senseId=sense.id, senseGloss=sense.gloss)
    groups = [dict(g, source=copy.deepcopy(source)) for g in seq['groups']]
    return dict(seq, version=1, name=paradigm.lemma + ' · ' + unit.spelling + ' · ' + sense.number,
                vocabulary=vocabulary, source=source, visual='none', pictures=[], prepPictures=[], groups=groups)


def validated(plan):
    """The plan as scaffold.package.validate completes it (with items and probes), or its errors."""
    from scaffold.package import validate
    copied = copy.deepcopy(plan)
    try:
        validate(copied)
    except (ValueError, KeyError, TypeError, IndexError, re.error) as error:
        return None, (type(error).__name__ + ': ' + str(error),)
    return copied, ()


# Drafting through Codex --------------------------------------------------------

MAX_DRAFTS = 3


@dataclass(frozen=True)
class Drafted:
    plan: dict
    calls: tuple


@dataclass(frozen=True)
class Abstained:
    reason: str
    calls: tuple


@dataclass(frozen=True)
class GateFailed:
    errors: tuple
    calls: tuple


@dataclass(frozen=True)
class NotDrafted:
    reason: str
    calls: tuple = ()


@dataclass(frozen=True)
class ProviderUnavailable:
    reason: str
    calls: tuple


@dataclass(frozen=True)
class DraftIncomplete:
    reason: str
    calls: tuple


UNATTESTED_REASON = 'no published sentence found for this meaning'


@dataclass(frozen=True)
class Unattested:
    """A negated form with no candidate carrying it verbatim: excluded in this meaning, without a request."""
    reason: str = UNATTESTED_REASON
    calls: tuple = ()


def draft_for_sense(paradigm, unit, sense, sentences, contrast_rows_of, cache_dir, budget=agents.UNLIMITED,
                    generation=0):
    """A plan for one meaning of one form, drafted by Codex and repaired from gate and parse errors.

    generation: the meaning's redraft generation, which enters every request's cache key when above 0.

    At most MAX_DRAFTS requests; only deterministic gate and parse errors are fed back (ADR-011).
    """
    pool = candidate_pool(paradigm, unit, sense, sentences)
    if not pool and attested_only(unit):
        return Unattested()
    if not pool:
        return NotDrafted('no published or modifiable sentence carries %s in this meaning' % unit.spelling)

    def attempt(previous, feedback, calls, n):
        prompt = draft_prompt(paradigm, unit, sense, pool, previous, feedback)
        purpose = prompt_purpose(previous, feedback)
        if agents.deferred(budget, agents.lookup('codex', prompt, purpose, unit.spelling, cache_dir,
                                                 generation=generation)):
            return DraftIncomplete(agents.DEFERRED, calls)
        reply = agents.codex(prompt, purpose, unit.spelling, cache_dir, timeout=budget.request_timeout,
                             generation=generation)
        calls = calls + (reply.call,)
        if isinstance(reply, agents.Failure):
            unavailable = not reply.call.started and reply.reason.startswith('could not start')
            return (ProviderUnavailable if unavailable else DraftIncomplete)(reply.reason, calls)
        parsed = parse_reply(reply.text)
        if isinstance(parsed, Abstention):
            return Abstained(parsed.reason, calls)
        if isinstance(parsed, DraftError):
            errors, previous = (parsed.reason,), reply.text
        else:
            errors, previous = gates(parsed, unit, pool, paradigm, contrast_rows_of(parsed.contrast_lemma)), parsed
            if not errors:
                plan, errors = validated(to_plan(parsed, paradigm, unit, sense, pool))
                if not errors:
                    return Drafted(plan, calls)
        return GateFailed(errors, calls) if n >= MAX_DRAFTS else attempt(previous, errors, calls, n + 1)

    return attempt(None, (), (), 1)
