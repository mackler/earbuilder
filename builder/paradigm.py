"""The paradigm of a headword in the Slovak Morphological Database, its negated forms included.

Forms are never invented: every practice unit and every out-of-scope entry is
a row of the database. Identical spellings with several analyses share one
practice unit, because their audio is identical, but keep every tag.

A negated form is a unit marked `negated`: a verb row under the lemma whose SNK tag
ends in '-', or any row under the separate headword 'ne' + lemma (the database files
negated adjectives there, with ordinary tags). Negated units are sourced attested-only.
Out of scope are only the forms filed under another headword that are not negations.
"""
from dataclasses import dataclass
from itertools import groupby

import word_catalog


@dataclass(frozen=True)
class Unit:
    spelling: str
    tags: tuple
    negated: bool = False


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


ANALYTIC_FUTURE = 'Future tense is analytic (budem + infinitive) and has no one-word forms in the database.'


def is_verb(tag):
    return tag.startswith('V')


def is_negated(lemma, headword, tag):
    """A negated form of lemma: any row under 'ne' + lemma, or a verb row under the lemma whose last
    SNK position, negation, is '-'. Adjective rows under the lemma carry no negation marker."""
    return headword == 'ne' + lemma or (headword == lemma and is_verb(tag) and tag.endswith('-'))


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


def separate_reason(headword, tag):
    if tag.startswith('G'):
        return 'participle filed under the separate headword ' + headword
    return 'form filed under the separate headword ' + headword


def units_of(rows):
    """rows: (spelling, tag, negated). One unit per spelling with its distinct tags sorted; negated if any row is.

    One sort to group and one to order: O(n log n) in the n rows."""
    grouped = groupby(sorted(rows), key=lambda row: row[0])
    units = (Unit(form, tuple(dict.fromkeys(tag for _, tag, _ in group)), any(n for _, _, n in group))
             for form, group in ((form, tuple(group)) for form, group in grouped))
    return tuple(sorted(units, key=lambda u: (u.tags[0], u.spelling)))


def notes_of(rows):
    verbs = tuple(tag for _, _, tag in rows if is_verb(tag))
    analytic = bool(verbs) and all(tag_aspect(t) == 'e' for t in verbs) and not any(tag_form(t) == 'B' for t in verbs)
    return (ANALYTIC_FUTURE,) if analytic else ()


def paradigm(lemma, lemma_rows, related_rows):
    own = tuple(row for row in lemma_rows if row[0] == lemma)
    related = related_headwords(lemma, own)
    negation = 'ne' + lemma
    practised = own + tuple(row for row in related_rows if row[0] == negation)
    units = units_of(tuple((form, tag, is_negated(lemma, headword, tag)) for headword, form, tag in practised))
    separate = tuple(sorted((OutOfScope(form, tag, headword, separate_reason(headword, tag))
                             for headword, form, tag in related_rows if headword in related and headword != negation),
                            key=lambda o: (o.headword, o.form, o.tag)))
    affirmative = tuple(row for row in own if not is_negated(lemma, row[0], row[2]))
    return Paradigm(lemma, units, separate, notes_of(affirmative))


def read_paradigm(lemma, path):
    """Two streaming passes over the xz database: the lemma, then its related headwords."""
    own = tuple(tuple(row) for row in word_catalog.rows(path) if row[0] == lemma)
    related = related_headwords(lemma, own)
    related_rows = tuple(tuple(row) for row in word_catalog.rows(path) if row[0] in related)
    return paradigm(lemma, own, related_rows)
