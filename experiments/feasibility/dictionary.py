"""Count examples with a whole-token match for each diagnostic spelling."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

requests = {r["lemma"]: r["request"] for r in map(json.loads, Path(__file__).with_name("coverage.jsonl").read_text().splitlines())}
counts = {lemma: Counter() for lemma in requests}
with open(sys.argv[1], encoding="utf8") as stream:
    for entry in map(json.loads, stream):
        lemma = entry["word"]
        if lemma == "báť sa":
            lemma = "báť"
        if lemma not in requests or entry.get("lang_code") != "sk":
            continue
        stats = counts[lemma]
        stats["entries"] += 1
        for sense in entry.get("senses", []):
            stats["senses"] += 1
            for example in sense.get("examples", []):
                stats["examples"] += 1
                if requests[lemma] in re.findall(r"\w+", example.get("text", "").casefold()):
                    stats["matches"] += 1
                    stats["referenced"] += bool(example.get("ref"))
print("lemma entries senses examples matches referenced")
for lemma, stats in counts.items():
    print(lemma, *(stats[key] for key in ("entries", "senses", "examples", "matches", "referenced")))
