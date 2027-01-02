"""The authoring report of one form of a word: what was produced, admitted, exhausted and remains. Pure.

It shows request counts and durations, never money or token figures.
"""
import agents

# Least advanced first: a meaning's status is its least advanced group's.
ORDER = ('uncovered', 'exhausted', 'not-admitted', 'awaiting-review', 'admitted')


def meaning_status(groups):
    return min((g.status for g in groups), key=ORDER.index) if groups else 'uncovered'


def group_row(g):
    return dict(reviewId=g.review_id, level=g.level, status=g.status, reasons=list(g.reasons))


def longest(calls, provider):
    started = [c.seconds for c in calls if c.provider == provider and c.started and not c.cached]
    return max(started) if started else None


def planless_status(row):
    """A meaning without groups: 'unattested' when its coverage row excludes it, else 'uncovered'."""
    return 'unattested' if row.get('status') == 'unattested' else 'uncovered'


def report(lemma, form, tag, senses_meta, coverage, drafts, statuses, calls, deferred, unfinished, render_deferred, *,
           set_aside=()):
    """senses_meta: {url, edition, retrieved}; coverage: the form's coverage report; drafts: {number: plan};
    statuses: {number: (GroupStatus, ...)}; calls: every agents.Call of this command; set_aside: the imported
    sentences not sent to Codex, as {sense, sourceId, text}, in meaning order."""
    rows = {r['sense']: r for r in coverage['rows']}

    def meaning(sense):
        plan = drafts.get(sense['number'])
        groups = statuses.get(sense['number'], ())
        status = meaning_status(groups) if groups else planless_status(rows.get(sense['id'], {}))
        return dict(number=sense['number'], gloss=sense['gloss'], status=status,
                    basis=plan['source']['basis']['kind'] if plan else None,
                    reason=rows.get(sense['id'], {}).get('reason', ''), groups=[group_row(g) for g in groups])
    meanings = [meaning(s) for s in coverage['senses']]
    numbered = [(s['number'], g) for s in coverage['senses'] for g in statuses.get(s['number'], ())]
    calls = tuple(calls)
    return dict(
        lemma=lemma, form=form, tag=tag, url=senses_meta['url'], edition=senses_meta['edition'],
        retrieved=senses_meta['retrieved'], meanings=meanings,
        produced=[drafts[s['number']]['name'] for s in coverage['senses'] if drafts.get(s['number'])],
        admitted=[dict(sense=n, reviewId=g.review_id, level=g.level) for n, g in numbered if g.status == 'admitted'],
        exhausted=[dict(sense=n, reviewId=g.review_id, level=g.level, reasons=list(g.reasons))
                   for n, g in numbered if g.status == 'exhausted'],
        remaining=[dict(sense=m['number'], status=m['status'], reason=m['reason'])
                   for m in meanings if m['status'] == 'uncovered'] +
                  [dict(sense=n, reviewId=g.review_id, level=g.level, status=g.status, reason='; '.join(g.reasons))
                   for n, g in numbered if g.status != 'admitted'],
        setAside=list(set_aside),
        deferred=bool(deferred), unfinished=list(unfinished), renderDeferred=bool(render_deferred),
        requests=agents.ledger(calls),
        requestSeconds=dict(codex=longest(calls, 'codex'), claude=longest(calls, 'claude')),
        coverage=coverage)


def tagged(entry, **where):
    """A listed entry with where it belongs (its form and tag, and in the word report its slice)."""
    return dict(entry, **where)


def slice_report(lemma, slice_name, meta, forms, calls, deferred, render_deferred):
    """The report of a slice of a word's forms. forms: the per-form reports of report(), in slice order;
    calls: every agents.Call of the command. Each listed entry carries its form and tag."""
    def listed(key):
        return [tagged(entry, form=f['form'], tag=f['tag']) for f in forms for entry in f[key]]
    calls = tuple(calls)
    coverage = dict(forms[0]['coverage'], rows=[r for f in forms for r in f['coverage']['rows']]) if forms else {}
    return dict(
        lemma=lemma, slice=slice_name, url=meta['url'], edition=meta['edition'], retrieved=meta['retrieved'],
        forms=[dict(form=f['form'], tag=f['tag'], meanings=f['meanings']) for f in forms],
        produced=[name for f in forms for name in f['produced']],
        admitted=listed('admitted'), exhausted=listed('exhausted'), remaining=listed('remaining'),
        unfinished=listed('unfinished'), setAside=listed('setAside'),
        deferred=bool(deferred), renderDeferred=bool(render_deferred),
        requests=agents.ledger(calls),
        requestSeconds=dict(codex=longest(calls, 'codex'), claude=longest(calls, 'claude')),
        coverage=coverage)


SNAPSHOT_FORMAT = 'meaning-outcome-v1'
SNAPSHOT_LISTS = ('admitted', 'exhausted', 'remaining', 'unfinished', 'setAside')


def grouped(entries, key):
    """{key(entry): [entries with that key, in order]}, in one pass."""
    groups = {}
    for entry in entries:
        groups.setdefault(key(entry), []).append(entry)
    return groups


def meaning_snapshots(report):
    """One outcome snapshot per meaning of a form report, in meaning order: what the report holds of it alone.

    {format, lemma, form, tag, sense, senseId, meaning, produced, admitted, exhausted, remaining, unfinished,
    setAside, rows}; produced is the distinct plans of the meaning's coverage rows. O(M + E) for M meanings and
    E entries and rows."""
    ids = {s['number']: s['id'] for s in report['coverage']['senses']}
    lists = {key: grouped(report[key], lambda e: e['sense']) for key in SNAPSHOT_LISTS}
    rows = grouped(report['coverage']['rows'], lambda r: r['sense'])

    def snapshot(meaning):
        number, sense_id = meaning['number'], ids.get(meaning['number'])
        own = rows.get(sense_id, [])
        return dict(format=SNAPSHOT_FORMAT, lemma=report['lemma'], form=report['form'], tag=report['tag'], sense=number,
                    senseId=sense_id, meaning=meaning,
                    produced=list(dict.fromkeys(r['plan'] for r in own if r['plan'] is not None)),
                    **{key: lists[key].get(number, []) for key in SNAPSHOT_LISTS}, rows=own)
    return tuple(snapshot(m) for m in report['meanings'])
