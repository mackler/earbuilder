"""The affirmative paradigm of a headword in the Slovak Morphological Database.

Forms are never invented: every practice unit and every out-of-scope entry is
a row of the database. Identical spellings with several analyses share one
practice unit, because their audio is identical, but keep every tag.
"""
from dataclasses import dataclass

import word_catalog


@dataclass(frozen=True)
class Unit:
    spelling: str
    tags: tuple


@dataclass(frozen=True)
class OutOfScope:
    form: str
    tag: str
    headword: str
    reason: str


@dataclass(frozen=True)
class Paradigm:
    lemma: str
    units: tuple
    out_of_scope: tuple
    notes: tuple


NEGATION_REASON = 'negated form; outside the affirmative paradigm'
ANALYTIC_FUTURE = 'Future tense is analytic (budem + infinitive) and has no one-word forms in the database.'


def is_verb(tag):
    return tag.startswith('V')


def is_negated_verb(tag):
    """The last position of an SNK verb tag is negation; '-' is negated."""
    return is_verb(tag) and tag.endswith('-')


def tag_form(tag):
    return tag[1:2]


def tag_aspect(tag):
    return tag[2:3]


def is_third_plural_present(tag):
    return len(tag) == 6 and tag.startswith('VK') and tag[3:] == 'pc+'


def related_headwords(lemma, lemma_rows):
    """Headwords under which the database may file forms of the lemma."""
    stems = (lemma[:-1] + 'ný', lemma[:-1] + 'tý') if lemma.endswith('ť') else ()
    active = tuple(form + ending for row_lemma, form, tag in lemma_rows
                   if row_lemma == lemma and is_third_plural_present(tag)
                   for ending in ('ci', 'úci'))
    return frozenset(('ne' + lemma,) + stems + active)


def separate_reason(lemma, headword, tag):
    if headword == 'ne' + lemma:
        return 'negated verb filed under the separate headword ' + headword
    if tag.startswith('G'):
        return 'participle filed under the separate headword ' + headword
    return 'form filed under the separate headword ' + headword


def units_of(rows):
    by_spelling = {}
    for _, form, tag in rows:
        by_spelling[form] = by_spelling.get(form, frozenset()) | {tag}
    units = (Unit(form, tuple(sorted(tags))) for form, tags in by_spelling.items())
    return tuple(sorted(units, key=lambda u: (u.tags[0], u.spelling)))


def notes_of(rows):
    verbs = tuple(tag for _, _, tag in rows if is_verb(tag))
    analytic = bool(verbs) and all(tag_aspect(t) == 'e' for t in verbs) and not any(tag_form(t) == 'B' for t in verbs)
    return (ANALYTIC_FUTURE,) if analytic else ()


def paradigm(lemma, lemma_rows, related_rows):
    own = tuple(row for row in lemma_rows if row[0] == lemma)
    in_scope = tuple(row for row in own if not is_negated_verb(row[2]))
    negated = tuple(sorted((OutOfScope(form, tag, lemma, NEGATION_REASON)
                            for _, form, tag in own if is_negated_verb(tag)),
                           key=lambda o: (o.tag, o.form)))
    related = related_headwords(lemma, own)
    separate = tuple(sorted((OutOfScope(form, tag, headword, separate_reason(lemma, headword, tag))
                             for headword, form, tag in related_rows if headword in related),
                            key=lambda o: (o.headword, o.form, o.tag)))
    return Paradigm(lemma, units_of(in_scope), negated + separate, notes_of(in_scope))


def read_paradigm(lemma, path):
    """Two streaming passes over the xz database: the lemma, then its related headwords."""
    own = tuple(tuple(row) for row in word_catalog.rows(path) if row[0] == lemma)
    related = related_headwords(lemma, own)
    related_rows = tuple(tuple(row) for row in word_catalog.rows(path) if row[0] in related)
    return paradigm(lemma, own, related_rows)
