"""The slices of a word's paradigm that one authoring command covers.

Pure: a slice is chosen from the paradigm the morphology database gives, so
its forms are never invented.
"""
from dataclasses import dataclass

import paradigm

SLICES = ('present',)


@dataclass(frozen=True)
class UnknownSlice:
    name: str


@dataclass(frozen=True)
class NoForms:
    lemma: str
    name: str


NUMBERS = 'sp'
PERSONS = 'abc'


def is_present(tag):
    """An affirmative present-indicative SNK verb tag: VK, aspect, number, person, '+'."""
    return (len(tag) == 6 and paradigm.is_verb(tag) and tag.startswith('VK')
            and tag[3] in NUMBERS and tag[4] in PERSONS and tag[5] == '+')


def person_order(pair):
    """Number, then person, then spelling; defined only for present tags."""
    unit, tag = pair
    return (NUMBERS.index(tag[3]), PERSONS.index(tag[4]), unit.spelling)


def slice_forms(p, name):
    """The slice's (unit, tag) pairs in person/number order, or an error value."""
    if name not in SLICES:
        return UnknownSlice(name)
    pairs = tuple(sorted(((unit, tag) for unit in p.units for tag in unit.tags if is_present(tag)),
                         key=person_order))
    return pairs if pairs else NoForms(p.lemma, name)
