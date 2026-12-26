"""Development fixture signals only. A flag prompts review."""
import json
import re
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parents[2]
counts = Counter()
for file in sorted((root / "examples").glob("*/*.json")):
    for family in json.loads(file.read_text()):
        variants = family["variants"]
        signals = []
        if len(variants) == 2 and variants[0]["answer"] == variants[1]["answer"]:
            signals.append("identical answer")
        for variant in variants:
            tokens = set(re.findall(r"\w+", (variant["question"]+" "+variant["statement"]).casefold()))
            if variant["target_placement"].startswith("none") and family["target_lemma"] in tokens:
                signals.append("lemma spelling in control input")
            if variant["answer"] in ("Áno.", "Nie."):
                signals.append("binary response")
        print(family["id"], sorted(set(signals)))
        counts["flagged" if signals else "abstain"] += 1
print(dict(counts))
