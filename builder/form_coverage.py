"""Coverage of a word's paradigm, one row per chosen meaning and analysis (tag).

Identical spellings share one practice unit, and every tag of that unit
carries the same outcome, but each tag is its own row. Pure: the authoring
command gathers the outcomes and this module only reports them.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Admitted:
    plan_name: str
    basis_kind: str
    category: str
    admitted_levels: tuple


@dataclass(frozen=True)
class AwaitingReview:
    plan_name: str
    basis_kind: str
    category: str
    admitted_levels: tuple
    reason: str


@dataclass(frozen=True)
class NotAdmitted:
    plan_name: str
    basis_kind: str
    category: str
    admitted_levels: tuple
    reasons: tuple


@dataclass(frozen=True)
class Uncovered:
    reason: str


STATUS = {Admitted: 'admitted', AwaitingReview: 'awaiting-review', NotAdmitted: 'not-admitted', Uncovered: 'uncovered'}
NOT_ATTEMPTED = Uncovered('not attempted')


def one_line(reasons):
    return '; '.join(r.replace('\n', ' ') for r in reasons)


def reasons_of(outcome):
    if isinstance(outcome, Admitted):
        return ()
    if isinstance(outcome, NotAdmitted):
        return outcome.reasons
    return (outcome.reason,)


def material(outcome):
    """The plan fields of a row: present for every outcome with a plan, null for Uncovered."""
    if isinstance(outcome, Uncovered):
        return dict(plan=None, basis=None, category=None, admittedLevels=[])
    return dict(plan=outcome.plan_name, basis=outcome.basis_kind, category=outcome.category,
                admittedLevels=list(outcome.admitted_levels))


def row(sense, unit, tag, outcome):
    return dict(sense=sense.id, form=unit.spelling, tag=tag, status=STATUS[type(outcome)],
                reason=one_line(reasons_of(outcome)), sharedWith=[t for t in unit.tags if t != tag],
                **material(outcome))


def report(paradigm, senses, outcomes, edition):
    """The coverage report: {edition, senses, notes, rows, outOfScope}; a missing unit is 'not attempted'."""
    return dict(edition=edition,
                senses=[dict(id=s.id, number=s.number, gloss=s.gloss) for s in senses],
                notes=list(paradigm.notes),
                rows=[row(sense, unit, tag, outcomes.get((sense.id, unit.spelling), NOT_ATTEMPTED))
                      for sense in senses for unit in paradigm.units for tag in unit.tags],
                outOfScope=[dict(form=o.form, tag=o.tag, headword=o.headword, reason=o.reason)
                            for o in paradigm.out_of_scope])
