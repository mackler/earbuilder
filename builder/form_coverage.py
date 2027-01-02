"""Coverage of a word's paradigm, one row per chosen meaning and analysis (tag).

Identical spellings share one practice unit, and every tag of that unit
carries the same outcome, but each tag is its own row. Pure: the authoring
command gathers the outcomes and this module only reports them.
"""
from dataclasses import dataclass
from itertools import accumulate

import assessment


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
class Exhausted:
    """Every assessor slot was used without the two required passes (owner decision, 31 Dec 2026)."""
    plan_name: str
    basis_kind: str
    category: str
    admitted_levels: tuple
    reasons: tuple


@dataclass(frozen=True)
class Uncovered:
    reason: str


@dataclass(frozen=True)
class Unattested:
    """A negated form with no published sentence found carrying it in this meaning: excluded, not pending work."""
    reason: str


STATUS = {Admitted: 'admitted', AwaitingReview: 'awaiting-review', NotAdmitted: 'not-admitted', Exhausted: 'exhausted',
          Uncovered: 'uncovered', Unattested: 'unattested'}
NOT_ATTEMPTED = Uncovered('not attempted')


def one_line(reasons):
    return '; '.join(r.replace('\n', ' ') for r in reasons)


def reasons_of(outcome):
    if isinstance(outcome, Admitted):
        return ()
    if isinstance(outcome, (NotAdmitted, Exhausted)):
        return outcome.reasons
    return (outcome.reason,)


def material(outcome):
    """The plan fields of a row: present for every outcome with a plan, null for Uncovered and Unattested."""
    if isinstance(outcome, (Admitted, AwaitingReview, NotAdmitted, Exhausted)):
        return dict(plan=outcome.plan_name, basis=outcome.basis_kind, category=outcome.category,
                    admittedLevels=list(outcome.admitted_levels))
    return dict(plan=None, basis=None, category=None, admittedLevels=[])


def analysis_row(sense_id, form, tag, tags, outcome):
    """The row of the analysis tag of the unit form with tags, carrying outcome: the one shape of every row."""
    return dict(sense=sense_id, form=form, tag=tag, status=STATUS[type(outcome)],
                reason=one_line(reasons_of(outcome)), sharedWith=[t for t in tags if t != tag],
                **material(outcome))


def row(sense, unit, tag, outcome):
    return analysis_row(sense.id, unit.spelling, tag, unit.tags, outcome)


def placeholder_row(sense_id, form, tag, tags):
    """The row of an analysis never attempted: what row() gives for a unit of tags with NOT_ATTEMPTED."""
    return analysis_row(sense_id, form, tag, tags, NOT_ATTEMPTED)


def insertion_points(sense_ids, rows):
    """{anchor: [sense id, ...]}: where the missing rows of each meaning go, in sense_ids order.

    The anchor is the index of the meaning's last row; a meaning without rows takes the anchor of the nearest
    preceding meaning that has one, or -1, the very start. O(R + S) for R rows and S meanings."""
    last = {r['sense']: i for i, r in enumerate(rows)}
    anchors = tuple(accumulate(sense_ids, lambda previous, sid: last.get(sid, previous), initial=-1))[1:]
    points = {}
    for sid, anchor in zip(sense_ids, anchors):
        points.setdefault(anchor, []).append(sid)
    return points


def completed_rows(senses, units, rows):
    """A row for every meaning x unit x tag: the existing row, else the outcome of a row of the same meaning and
    form whose tag or sharedWith names the tag (with its own tag and sharedWith), else placeholder_row.

    senses: [{id, ...}]; units: [{form, tags, ...}]. Every existing row stays identical and in its place (a later
    row repeating a key is dropped). The missing rows of a meaning, in unit and tag order, follow its last existing
    row; those of a meaning without rows follow the rows of the nearest preceding meaning that has some, or open
    the list. Rows given in meaning order therefore stay in meaning order.
    O(S + R·T + S·Σ_u T_u²) for S meanings, R rows, T the largest tag count and T_u the tags of unit u."""
    def key(r):
        return (r['sense'], r['form'], r['tag'])
    first = dict(reversed([(key(r), i) for i, r in enumerate(rows)]))
    kept = [r for i, r in enumerate(rows) if first[key(r)] == i]
    models = {}
    for r in kept:
        for t in [r['tag'], *r['sharedWith']]:
            models.setdefault((r['sense'], r['form'], t), r)

    def missing(sense, unit, tag):
        model = models.get((sense, unit['form'], tag))
        own = dict(tag=tag, sharedWith=[t for t in unit['tags'] if t != tag])
        return dict(model, **own) if model else placeholder_row(sense, unit['form'], tag, unit['tags'])

    def added(sense_ids):
        return [missing(sid, u, t) for sid in sense_ids for u in units for t in u['tags']
                if (sid, u['form'], t) not in first]
    points = insertion_points([s['id'] for s in senses], kept)
    return added(points.get(-1, [])) + [x for i, r in enumerate(kept) for x in [r, *added(points.get(i, []))]]


def report(paradigm, senses, outcomes, edition):
    """The coverage report: {edition, senses, notes, rows, outOfScope}; a missing unit is 'not attempted'."""
    return dict(edition=edition,
                senses=[dict(id=s.id, number=s.number, gloss=s.gloss) for s in senses],
                notes=list(paradigm.notes),
                rows=[row(sense, unit, tag, outcomes.get((sense.id, unit.spelling), NOT_ATTEMPTED))
                      for sense in senses for unit in paradigm.units for tag in unit.tags],
                outOfScope=[dict(form=o.form, tag=o.tag, headword=o.headword, reason=o.reason)
                            for o in paradigm.out_of_scope])


# Review outcomes of a plan's groups -------------------------------------------

@dataclass(frozen=True)
class GroupStatus:
    review_id: str
    level: str
    status: str
    reasons: tuple


def assessor_reason(x):
    """An assessment's reason as 'assessor N: ...'; a complete assessment without faults is 'pass'."""
    own = 'assessor %d' % x.assessor
    text = x.reason[len(own):].lstrip(': ') if x.reason.startswith(own) else x.reason
    return '%s: %s' % (own, text or ('pass' if x.status == 'complete' else x.status))


def is_exhausted(review):
    """Every assessor slot used, each assessment finished (complete or abandoned), without admission."""
    return (review.disposition != 'reviewed' and len(review.assessments) == assessment.MAX_ASSESSORS
            and all(x.status in ('complete', 'abandoned') for x in review.assessments))


def group_status(level, review):
    """The status of one group's review: admitted, exhausted, not-admitted or awaiting-review, in that order."""
    if review.disposition == 'reviewed':
        return GroupStatus(review.review_id, level, 'admitted', ())
    reasons = tuple(assessor_reason(x) for x in review.assessments)
    if is_exhausted(review):
        status = 'exhausted'
    elif review.disposition == 'needs-repair':
        status = 'not-admitted'
    else:
        status = 'awaiting-review'
    return GroupStatus(review.review_id, level, status, reasons)


def outcome_of(plan, statuses):
    """One per-form outcome from a plan's group statuses: exhausted, then not-admitted, then awaiting, else admitted."""
    basis = plan['source']['basis']
    fields = (plan['name'], basis['kind'], basis['category'],
              tuple(g.level for g in statuses if g.status == 'admitted'))

    def reasons(status):
        return tuple(g.level + ': ' + r for g in statuses if g.status == status for r in g.reasons)
    if any(g.status == 'exhausted' for g in statuses):
        return Exhausted(*fields, reasons('exhausted'))
    if any(g.status == 'not-admitted' for g in statuses):
        return NotAdmitted(*fields, reasons('not-admitted'))
    if any(g.status == 'awaiting-review' for g in statuses):
        return AwaitingReview(*fields, one_line(reasons('awaiting-review')) or 'awaiting review')
    return Admitted(*fields)
