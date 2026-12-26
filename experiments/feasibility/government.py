"""Compare dictionary case sets on the adjacent preposition/noun in I-04."""
import json
import lzma
import re
import sys
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[2]
family, = [f for f in json.loads((root/"examples/invalid/known-failures.json").read_text())
           if f["id"] == "I-04"]
pairs = [re.findall(r"\w+", v["statement"].casefold())[-2:] for v in family["variants"]]
words = {w for pair in pairs for w in pair}
cases = defaultdict(set)
with lzma.open(sys.argv[1], "rt", encoding="utf8") as stream:
    for line in stream:
        lemma, form, tag = line.rstrip("\n").split("\t")
        if form in words and tag.startswith(("E", "S")) and tag[-1].isdigit():
            cases[form, tag[0]].add(tag[-1])
for prep, noun in pairs:
    governed = cases[prep, "E"]
    available = cases[noun, "S"]
    print(prep, noun, sorted(governed), sorted(available),
          "compatible" if governed & available else "conflict" if governed and available else "unknown")
