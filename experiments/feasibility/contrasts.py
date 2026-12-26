"""Exploratory candidate generation from pinned UD anchors. Print locally."""
from pathlib import Path
import sys

anchors = {}
for block in Path(sys.argv[1]).read_text().strip().split("\n\n"):
    metadata = dict(line[2:].split(" = ", 1) for line in block.splitlines()
                    if line.startswith("# ") and " = " in line)
    anchors[metadata["sent_id"]] = metadata["text"]

# Same question for all variants of each anchor. An absent answer means abstain.
trials = [
    ("wikipedia:ba01S1270Sa:.ar.", "odmietol", "Ako sa postavil k tvrdeniam o svojej vine?",
     [("poprel", "Nesúhlasil s nimi."), ("priznal", None), ("preskúmal", None)]),
    ("wikipedia:cernobyl009:cernobyl009-p6s3", "pod", "Čo je vyššie, obal alebo prach?",
     [("nad", "Prach."), ("za", None), ("na", None)])]
for locator, target, question, candidates in trials:
    source = anchors[locator]
    for change, answer in candidates:
        words = source.split(" ")
        assert words.count(target) == 1
        words[words.index(target)] = change
        print(locator, change, " ".join(words), question, answer, sep="\t")
