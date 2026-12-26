"""Measure attested surface coverage for every dictionary form in the pilot."""
import json
import lzma
import sys
from collections import defaultdict
from pathlib import Path

lemmas = [json.loads(line)["lemma"] for line in
          Path(__file__).with_name("coverage.jsonl").read_text().splitlines()]
forms = {lemma: set() for lemma in lemmas}
contexts = defaultdict(set)
with lzma.open(sys.argv[1], "rt", encoding="utf8") as stream:
    for line in stream:
        lemma, form, tag = line.rstrip("\n").split("\t")
        if lemma in forms:
            forms[lemma].add(form)
for block in Path(sys.argv[2]).read_text().strip().split("\n\n"):
    for line in block.splitlines():
        fields = line.split("\t")
        if len(fields) == 10 and fields[2] in forms:
            contexts[fields[2]].add(fields[1].casefold())
print("lemma\tdictionary_surfaces\tattested_surfaces\tunattested_surfaces")
for lemma in lemmas:
    missing = sorted(forms[lemma] - contexts[lemma])
    print(lemma, len(forms[lemma]), len(forms[lemma] & contexts[lemma]),
          ",".join(missing), sep="\t")
