"""Staged publication of authored plans into a deck: plans, receipts, Lili and Regulus audio and coverage.

Everything is built in DECK/../.publish-<pid> first. The deck changes only at
the commit, once every render succeeded and none was deferred: new media files
first (unreferenced until the bundle changes), then the JSON files and
player.js, and bundle.js last. Every merge is idempotent, so a rerun repairs a
commit that a kill or a failed move interrupted; a failed move raises
CommitInterrupted. A publication holds a lock on the deck directory from its
first read through its commit, so a second publication to the deck waits, and
it removes only the staging directories of processes that have ended.
"""
import copy
import dataclasses
import json
import os
import re
import shutil
from pathlib import Path

from scaffold import synthesize
from scaffold.install_voice import merged_voice, regulus_full
from scaffold.locking import deck_lock
from scaffold.package import finish, lessons_of
import scaffold.regulus_render as regulus_render

PAUSE = 3
VOICE = 'sk_a'
LABEL = 'Regulus · Slovak male (preview)'
GROUP_FIELDS = ('items', 'probes', 'reviewed', 'reviewId')


@dataclasses.dataclass(frozen=True)
class Published:
    render_deferred: bool


class CommitInterrupted(OSError):
    """A move or directory creation of the commit failed: the deck may be partly updated; a rerun completes it."""


def alive(pid):
    """Whether process pid exists (one owned by another user counts)."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


STAGING = re.compile(r'\.publish-(\d+)')


def stale_stagings(parent, alive=alive):
    """The .publish-<pid> directories of parent whose process has ended, sorted; other names are left alone."""
    def stale(entry):
        match = STAGING.fullmatch(entry.name)
        return match is not None and entry.is_dir(follow_symlinks=False) and not alive(int(match.group(1)))
    with os.scandir(parent) as entries:
        return tuple(sorted(Path(e.path) for e in entries if stale(e)))


def read(directory, name, default=None):
    path = Path(directory) / name
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() or default is None else default


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def place(source, target):
    """A hard link to source at target, or a copy where linking fails (another filesystem)."""
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(source, target)
    except OSError:
        shutil.copyfile(source, target)


def stage_media(deck, staging):
    for f in sorted((deck / 'media').rglob('*')):
        if f.is_file():
            place(f, staging / 'media' / f.relative_to(deck / 'media'))


def stored_plan(plan):
    """A plan as sequences.json keeps it: without what package.validate and finish complete."""
    return dict(plan, groups=[{k: v for k, v in g.items() if k not in GROUP_FIELDS} for g in plan['groups']])


def merged_plans(existing, plans):
    """A plan already in the deck is replaced at its position; new plans are appended in their given order."""
    fresh = {p['name']: stored_plan(p) for p in plans}
    known = {p['name'] for p in existing}
    return [fresh.get(p['name'], p) for p in existing] + [fresh[n] for n in fresh if n not in known]


def merged_coverage(existing, lemma, coverage):
    """coverage.json: {lemma: coverage}, with the lemma's fresh coverage rows merged into the deck's.

    A fresh row replaces the row of its meaning, form and tag, and refreshes the rows of the same meaning and form
    whose tags it lists in sharedWith: every analysis of one unit carries one outcome (form_coverage), so those rows
    take its outcome and keep their own tag and sharedWith. Rows of other meanings, forms, tags and lemmas are kept."""
    previous = existing.get(lemma, {})
    fresh = {coverage_key(r) for r in coverage['rows']}
    outcomes = {}
    for r in coverage['rows']:
        outcomes.setdefault((r['sense'], r['form']), (r, frozenset(r['sharedWith']) | {r['tag']}))

    def refreshed(old):
        model, tags = outcomes.get((old['sense'], old['form']), (None, frozenset()))
        return dict(model, **{k: old[k] for k in OWN_FIELDS}) if old['tag'] in tags else old
    rows = [refreshed(r) for r in previous.get('rows', []) if coverage_key(r) not in fresh] + coverage['rows']
    senses = {s['id']: s for s in previous.get('senses', []) + coverage['senses']}
    order = [s['id'] for s in coverage['senses']] + [i for i in senses if i not in {s['id'] for s in coverage['senses']}]
    rank = {sid: n for n, sid in enumerate(order)}
    return dict(existing, **{lemma: dict(previous, **{k: v for k, v in coverage.items() if k not in ('rows', 'senses')},
                                         senses=[senses[i] for i in order],
                                         rows=sorted(rows, key=lambda r: rank.get(r['sense'], len(rank))))})


def completed_coverage(entries, lemma):
    """coverage.json with the lemma's entry completed: a row for every unit, tag and meaning it lists.

    Every existing row stays identical. A missing analysis takes the outcome of a row of the same meaning and
    form whose tag or sharedWith names it, with its own tag and sharedWith, as merged_coverage's refresh does;
    else it is form_coverage.placeholder_row. The rows are in one order, whatever order the merge gave them, so
    that a repeated publication writes the same file: meaning, unit and tag order, then every row outside those
    analyses in its order. An entry without units, and other lemmas, are kept.
    O(R·T + S·Σ_u T_u²) for R rows, T the largest tag count, S meanings and T_u the tags of unit u."""
    import form_coverage
    entry = entries.get(lemma)
    if not entry or 'units' not in entry:
        return entries
    rows = entry.get('rows', [])
    present = {coverage_key(r): r for r in rows}
    models = {}
    for r in rows:
        for t in [r['tag'], *r['sharedWith']]:
            models.setdefault((r['sense'], r['form'], t), r)

    def missing(sense, unit, tag):
        own = dict(tag=tag, sharedWith=[t for t in unit['tags'] if t != tag])
        model = models.get((sense, unit['form'], tag))
        return dict(model, **own) if model else form_coverage.placeholder_row(sense, unit['form'], tag, unit['tags'])
    grid = [(s['id'], u, t) for s in entry.get('senses', []) for u in entry['units'] for t in u['tags']]
    keys = {(sense, u['form'], t) for sense, u, t in grid}
    completed = [present.get((sense, u['form'], t)) or missing(sense, u, t) for sense, u, t in grid]
    return dict(entries, **{lemma: dict(entry, rows=completed + [r for r in rows if coverage_key(r) not in keys])})


# The fields of a coverage row that describe its own analysis; the rest are the outcome its unit shares.
OWN_FIELDS = ('tag', 'sharedWith')


def coverage_key(row):
    return (row['sense'], row['form'], row['tag'])


def render_lili(plans, cache, python, voice, budget):
    """synthesize.render one plan per batch; a batch after the first starts only within twice the longest so far."""
    def merge(total, part):
        return dict(voice=part['voice'], assets={**total.get('assets', {}), **part['assets']},
                    speeds={s: dict(p, assets={**total.get('speeds', {}).get(s, {}).get('assets', {}), **p['assets']})
                            for s, p in part['speeds'].items()})
    total, longest = {}, None
    for plan in plans:
        if longest is not None and not dataclasses.replace(budget, request_timeout=2 * longest).allows():
            return None
        began = budget.clock()
        total = merge(total, synthesize.render([plan], cache, python, voice))
        longest = max(longest or 0.0, budget.clock() - began)
    return total


def with_lili(audio, lili):
    """The deck's audio maps with the new texts' Lili files; a text the deck already has keeps its recording."""
    speeds = {s: dict(p, assets={**lili['speeds'].get(s, {}).get('assets', {}), **p['assets']})
              for s, p in audio['speeds'].items()}
    return dict(audio, assets={**lili['assets'], **audio['assets']}, speeds=speeds)


def only_new(rendered, previous):
    """Rendered speeds without the texts the voice already has, so published recordings never change."""
    known = previous.get('speeds', {})
    return {s: dict(assets={t: f for t, f in p['assets'].items() if t not in known.get(s, {}).get('assets', {})})
            for s, p in rendered['speeds'].items()}


def commit(staging, deck):
    """Move the staged files into the deck, bundle.js last; CommitInterrupted, naming the file, if a move fails."""
    def move(source, target, make_parent=False):
        try:
            if make_parent:
                target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(source, target)
        except OSError as error:
            raise CommitInterrupted(error.errno, 'could not move %s into the deck: %s' % (target, error)) from error
    for f in sorted((staging / 'media').rglob('*')):
        target = deck / 'media' / f.relative_to(staging / 'media')
        if f.is_file() and not target.exists():
            move(f, target, make_parent=True)
    for name in ('sequences.json', 'reviews.json', 'audio.json', 'coverage.json', 'index.html', 'player.js'):
        move(staging / name, deck / name)
    move(staging / 'bundle.js', deck / 'bundle.js')


def publish(deck, store, lemma, plans, receipts, coverage, python, voice, budget):
    """Published(render_deferred); a RenderError or a failed Lili batch propagates with the deck unchanged."""
    deck, store = Path(deck).resolve(), Path(store)
    with deck_lock(deck):
        return locked_publish(deck, store, lemma, plans, receipts, coverage, python, voice, budget)


def locked_publish(deck, store, lemma, plans, receipts, coverage, python, voice, budget):
    """publish, under the deck lock. Only ended processes' staging directories are removed, and then our own
    name, which this process has not created yet and so belongs to an ended process that had the same pid."""
    bundle = lessons_of(deck / 'bundle.js')
    staging = deck.parent / ('.publish-%d' % os.getpid())
    for stray in stale_stagings(deck.parent) + ((staging,) if staging.exists() else ()):
        shutil.rmtree(stray, ignore_errors=True)
    try:
        (staging / 'media').mkdir(parents=True)
        stage_media(deck, staging)
        sequences = merged_plans(read(deck, 'sequences.json'), plans)
        reviews = {**read(deck, 'reviews.json', {}), **dict(receipts)}
        cache = store / 'scaffold-audio'
        lili = render_lili(plans, cache, python, voice, budget) if plans else dict(assets={}, speeds={})
        if lili is None:
            return Published(True)
        for name in {n for p in lili['speeds'].values() for n in p['assets'].values()}:
            place(cache / name, staging / 'media' / name)
        audio = with_lili(read(deck, 'audio.json'), lili)
        if plans:
            rendered = regulus_render.render(plans, staging, lili, store / 'regulus-cache', budget=budget)
            if isinstance(rendered, regulus_render.Deferred):
                return Published(True)
            voices = audio.get('voices', {})
            previous = voices.get(VOICE, {})
            added = only_new(rendered, previous)
            normal = {**rendered['speeds']['normal']['assets'], **previous.get('speeds', {}).get('normal', {}).get('assets', {})}
            full = regulus_full(plans, staging / 'media', audio, normal, PAUSE)
            audio = dict(audio, voices=dict(voices, **{VOICE: merged_voice(previous, previous.get('label', LABEL),
                                                                          rendered['paths'], added, full)}))
        write(staging / 'sequences.json', sequences)
        write(staging / 'reviews.json', reviews)
        write(staging / 'audio.json', audio)
        write(staging / 'coverage.json',
              completed_coverage(merged_coverage(read(deck, 'coverage.json', {}), lemma, coverage), lemma))
        finish(copy.deepcopy(sequences), staging, audio, PAUSE, reviews, bundle)
        commit(staging, deck)
        return Published(False)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
