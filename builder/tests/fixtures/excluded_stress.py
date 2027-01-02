#!/usr/bin/env python3
"""`excluded_stress.py DECK OUT`: copy DECK to OUT (removed first) with 300 further excluded písať forms.

A fixture of the worst input of the word page's excluded section: it adds rows to a produced deck, so the
producer-to-consumer checks never read it. In the copy's coverage.json, under písať, it appends 300 units
forma000..forma299 (VIe-, slice other) and one unattested row for each, in the first meaning; it gives one
existing excluded row a reason of 2,000 unbroken x characters; then it refreshes the copy with sequence-refresh.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

BUILDER = Path(__file__).resolve().parents[2]
REASON = 'no published sentence found for this meaning'


def main(argv):
    deck, out = Path(argv[0]), Path(argv[1])
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(deck, out)
    entries = json.loads((out / 'coverage.json').read_text(encoding='utf-8'))
    entry = entries['písať']
    forms = ['forma%03d' % i for i in range(300)]
    sense = entry['senses'][0]['id']
    entry['units'] = entry['units'] + [dict(form=f, tags=['VIe-'], slice='other') for f in forms]
    excluded = [r for r in entry['rows'] if r['status'] == 'unattested']
    if not excluded:
        sys.exit('excluded_stress.py: the deck has no excluded row')
    excluded[0]['reason'] = 'x' * 2000
    entry['rows'] = entry['rows'] + [dict(sense=sense, form=f, tag='VIe-', status='unattested', reason=REASON,
                                          sharedWith=[], plan=None, basis=None, category=None, admittedLevels=[])
                                     for f in forms]
    (out / 'coverage.json').write_text(json.dumps(entries, ensure_ascii=False), encoding='utf-8')
    home = out.with_name(out.name + '-home')
    subprocess.run([sys.executable, str(BUILDER / 'vocab'), '--home', str(home), 'sequence-refresh', str(out)],
                   check=True, stdout=subprocess.DEVNULL)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
