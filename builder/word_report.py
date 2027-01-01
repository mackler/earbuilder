"""The whole word: its forms in word order across the authoring slices. Pure.

The infinitive comes first, then each author-slice slice in slices.SLICES order, then every other unit.
"""
from dataclasses import dataclass
from functools import reduce

import paradigm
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

    O(n·k + m log m) for n units with k tags, as slices.slice_forms."""
    infinitive = tuple(('infinitive', u) for u in p.units if any(is_infinitive(t) for t in u.tags))
    sliced = tuple((name, u) for name in slices.SLICES for u in slice_units(p, name))
    placed = infinitive + sliced
    rest = tuple(('other', u) for u in p.units)

    def first(acc, entry):
        seen, out = acc
        return acc if entry[1] in seen else (seen | {entry[1]}, out + (WordUnit(*entry),))
    return reduce(first, placed + rest, (frozenset(), ()))[1]
