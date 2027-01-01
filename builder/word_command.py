"""`vocab word-report LEMMA`: one report of every form of a word, from the records its slices left behind.

It reads the senses file (Stop when missing or invalid), the paradigm, each meaning's outcome snapshot
(STORE/outcomes/<lemma>/<spelling>/sense-<n>.json), the authoring records and the request logs, and saves the
report as STORE/reports/<lemma>.json. It starts no agent request. A meaning without a snapshot, in a store authored
before snapshots were saved, takes its outcome from the latest form report of its unit that holds the meaning.
"""
import json
import unicodedata
from pathlib import Path

import author_form
import author_report
import request_log
import word_report
from author_form import Stop


def read_json(path, kind):
    try:
        return json.loads(Path(path).read_bytes().decode('utf-8'))
    except (OSError, UnicodeDecodeError, ValueError) as error:
        raise Stop('unusable %s %s: %s' % (kind, path, error))


def accepted(parsed, kind, path):
    if isinstance(parsed, word_report.InvalidSnapshot):
        raise Stop('unusable %s %s: %s' % (kind, path, parsed.reason))
    return parsed


def form_reports(home):
    """(path, value, ReportIdentity) of every per-form report in STORE/reports, classified before anything reads it."""
    def classified(path):
        value = read_json(path, 'report')
        return path, value, accepted(word_report.report_identity(value), 'report', path)
    found = (classified(path) for path in sorted((home / 'reports').glob('*.json')))
    return tuple(f for f in found if isinstance(f[2], word_report.ReportIdentity))


def legacy_snapshots(home, lemma, unit, reports):
    """{number: snapshot} of the unit's form reports, each meaning from the latest report that holds it."""
    nfc = lambda text: unicodedata.normalize('NFC', text)  # noqa: E731
    own = [(path, value) for path, value, who in reports
           if nfc(who.lemma) == nfc(lemma) and nfc(who.form) == unit.spelling and who.tag in unit.tags]
    found = {}
    for path, value in sorted(own, key=lambda pv: pv[0].stat().st_mtime_ns):
        checked = accepted(word_report.parse_legacy_report(value, lemma, unit.spelling, unit.tags), 'report', path)
        for snap in author_report.meaning_snapshots(checked):
            found[snap['sense']] = (path, snap)
    return {n: accepted(word_report.parse_snapshot(snap, lemma, unit.spelling, n), 'report', path)
            for n, (path, snap) in found.items()}


def outcomes_of(home, lemma, units, senses):
    """{(spelling, number): snapshot} from the stored snapshots, with the legacy fallback where one is missing."""
    reports = None
    found = {}
    for w in units:
        spelling = w.unit.spelling
        legacy = None
        for s in senses:
            path = home / 'outcomes' / lemma / spelling / ('sense-%s.json' % s.number)
            if path.is_file():
                found[(spelling, s.number)] = accepted(
                    word_report.parse_snapshot(read_json(path, 'outcome snapshot'), lemma, spelling, s.number),
                    'outcome snapshot', path)
                continue
            if legacy is None:
                reports = form_reports(home) if reports is None else reports
                legacy = legacy_snapshots(home, lemma, w.unit, reports)
            if s.number in legacy:
                found[(spelling, s.number)] = legacy[s.number]
    return found


def run(a, state, home):
    """The whole-word report, saved as STORE/reports/<lemma>.json; Stop for a stop."""
    lemma = unicodedata.normalize('NFC', a.lemma)
    senses, meta = author_form.read_senses(
        lemma, a.senses or author_form.data_root() / 'senses' / (author_form.file_name(lemma) + '.json'))
    paradigm = author_form.read_word_paradigm(lemma, a.morphology or author_form.source_path('morphology'))
    units = word_report.word_units(paradigm)
    attempted = frozenset((w.unit.spelling, s.number) for w in units for s in senses
                          if (home / 'authoring' / lemma / w.unit.spelling / ('sense-%s.json' % s.number)).is_file())
    runs, baseline = request_log.read(home, lemma)
    value = word_report.report(lemma, meta, paradigm, senses, outcomes_of(home, lemma, units, senses), attempted,
                               runs, baseline)
    author_form.write_json(home / 'reports' / ('%s.json' % lemma), value)
    return value
