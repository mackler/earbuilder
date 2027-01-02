"""The slices of a word's paradigm that one authoring command covers.

Pure: a slice is chosen from the paradigm the morphology database gives, so
its forms are never invented.

- SLICES is a closed set: `present`, and `past-imperative-transgressive`, which is one slice because one command
  drives it. An unknown name is an UnknownSlice; a paradigm without any of the slice's forms is NoForms.
- A slice is a tuple of parts, each a closed set of affirmative SNK verb tag shapes with a sort key. The
  past-imperative-transgressive slice's parts are, in order: the past tense (l-participle, VL + aspect + number +
  person + gender + '+'), the imperative (VM + aspect + number + person + '+') and the transgressive (VH + aspect
  + '+'). Every other tag, negated ones included, is refused and skipped, and so is every negated unit.
- One pair per spelling: authoring records, reply caches and assessments are keyed by spelling, so a spelling
  with several analyses is authored once. Its representative tag is the first of its tags (already sorted) that
  the earliest accepting part accepts; for písať's units that is the unit's first tag, the one the plan carries.
- Order: part, then the part's key of the representative tag, then spelling. Past is ordered by number then
  gender, the imperative and the present by number then person, the transgressive by spelling alone.
- Complexity: O(n·k + m log m) for n units with k tags each and m selected units (the parts are a constant).
- slice_tags gives every tag of a unit that the slice accepts: the analyses whose coverage rows the form keeps.
"""
from dataclasses import dataclass

import paradigm


@dataclass(frozen=True)
class UnknownSlice:
    name: str


@dataclass(frozen=True)
class NoForms:
    lemma: str
    name: str


ASPECTS = 'dej'
NUMBERS = 'sp'
PERSONS = 'abc'
GENDERS = 'mifnho'


def is_present(tag):
    """An affirmative present-indicative SNK verb tag: VK, aspect, number, person, '+'."""
    return (len(tag) == 6 and paradigm.is_verb(tag) and tag.startswith('VK')
            and tag[3] in NUMBERS and tag[4] in PERSONS and tag[5] == '+')


def is_past(tag):
    """An affirmative past-tense (l-participle) SNK verb tag: VL, aspect, number, person, gender, '+'."""
    return (len(tag) == 7 and tag.startswith('VL') and tag[2] in ASPECTS and tag[3] in NUMBERS
            and tag[4] in PERSONS and tag[5] in GENDERS and tag[6] == '+')


def is_imperative(tag):
    """An affirmative imperative SNK verb tag: VM, aspect, number, person, '+'."""
    return (len(tag) == 6 and tag.startswith('VM') and tag[2] in ASPECTS and tag[3] in NUMBERS
            and tag[4] in PERSONS and tag[5] == '+')


def is_transgressive(tag):
    """An affirmative transgressive SNK verb tag: VH, aspect, '+'."""
    return len(tag) == 4 and tag.startswith('VH') and tag[2] in ASPECTS and tag[3] == '+'


@dataclass(frozen=True)
class Part:
    accepts: object
    key: object


def number_person(tag):
    return (NUMBERS.index(tag[3]), PERSONS.index(tag[4]))


def number_gender(tag):
    return (NUMBERS.index(tag[3]), GENDERS.index(tag[5]))


PARTS = {
    'present': (Part(is_present, number_person),),
    'past-imperative-transgressive': (Part(is_past, number_gender), Part(is_imperative, number_person),
                                      Part(is_transgressive, lambda tag: ())),
}
SLICES = tuple(PARTS)
DESCRIPTIONS = {'present': 'present-tense', 'past-imperative-transgressive': 'past-tense, imperative or transgressive'}


def part_of(parts, tag):
    """The index of the first of the parts that accepts tag, or None: the one acceptance test of every slice."""
    return next((i for i, part in enumerate(parts) if part.accepts(tag)), None)


def placed(parts, unit):
    """(part index, representative tag) of the earliest part accepting one of the unit's tags, or None.

    The representative is the first of the unit's tags that this part accepts. A negated unit is in no slice:
    slices are affirmative, and a negated unit under the 'ne' headword may carry '+' tags."""
    if unit.negated:
        return None
    accepted = ((part_of(parts, tag), tag) for tag in unit.tags)
    return min(((i, tag) for i, tag in accepted if i is not None), key=lambda it: it[0], default=None)


def slice_tags(unit, name):
    """The unit's tags that any part of the slice accepts, in unit order; () for an unknown slice."""
    parts = () if unit.negated else PARTS.get(name, ())
    return tuple(tag for tag in unit.tags if part_of(parts, tag) is not None)


def slice_forms(p, name):
    """The slice's (unit, representative tag) pairs, one per unit, in slice order; or an error value."""
    if name not in PARTS:
        return UnknownSlice(name)
    parts = PARTS[name]
    placements = ((unit, placed(parts, unit)) for unit in p.units)
    found = tuple((at[0], unit, at[1]) for unit, at in placements if at is not None)
    pairs = tuple((unit, tag) for _, unit, tag in
                  sorted(found, key=lambda f: (f[0], parts[f[0]].key(f[2]), f[1].spelling)))
    return pairs if pairs else NoForms(p.lemma, name)
