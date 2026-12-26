"""Run from the repository root with the two pinned research inputs."""
from collections import defaultdict
from pathlib import Path
import lzma
import sys
import json

# Diagnostic requests, not an exhaustive expert-approved inventory.
targets = dict(zip("vziať byť odmietnuť všetok ruka pekný pod už zámok báť brať".split(),
                   "vezmem som odmietol všetky rúk pekná pod už zámku bojím beriem".split()))
rows = defaultdict(set)
with lzma.open(sys.argv[1], "rt", encoding="utf8") as database:
    for line in database:
        lemma, form, tag = line.rstrip("\n").split("\t")
        if lemma in targets:
            rows[lemma].add((form, tag))

hits = defaultdict(list)
for sentence in Path(sys.argv[2]).read_text().strip().split("\n\n"):
    locator = next(line[12:] for line in sentence.splitlines() if line.startswith("# sent_id = "))
    for line in sentence.splitlines():
        if line.startswith("#"):
            continue
        index, form, lemma, pos, tag, features, *_ = line.split("\t")
        if lemma in targets:
            hits[lemma].append((form.casefold(), locator, index, pos, features))

for lemma, requested in targets.items():
    entries = rows[lemma]
    forms = {form for form, tag in entries}
    feature_sets = defaultdict(set)
    for form, tag in entries:
        feature_sets[form].add(tag)
    exact = [row for row in hits[lemma] if row[0] == requested]
    print(json.dumps(dict(lemma=lemma, request=requested, rows=len(entries), forms=len(forms),
                          multitag_forms=sum(len(tags)>1 for tags in feature_sets.values()),
                          requested_tags=sorted(feature_sets.get(requested, [])),
                          corpus_tokens=len(hits[lemma]), exact_hits=len(exact),
                          first_two=exact[:2]), ensure_ascii=False))
