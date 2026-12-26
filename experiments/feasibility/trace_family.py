"""Reconstruct the candidate and control from a pinned local UD release."""
import hashlib
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == "f3b4d37ac0c4baf08758aaa590f914c9dfbe3afbaa55b1a46c20caf52e11c2d4"
locator = "wikipedia:cernobyl009:cernobyl009-p6s3"
block, = [s for s in path.read_text().split("\n\n") if f"# sent_id = {locator}" in s.splitlines()]
statement, = [line.removeprefix("# text = ") for line in block.splitlines() if line.startswith("# text = ")]
row, = [line.split("\t") for line in block.splitlines() if "\tpod\tpod\tADP\t" in line]
start = statement.index(" pod ") + 1
end = start + len(row[1])
control = statement[:start] + "nad" + statement[end:]
assert statement[:start] == control[:start] and statement[end:] == control[end:]
assert "pod" not in control.casefold().split()
for kind, text, answer in [("published", statement, "Obal."), ("derived", control, "Prach.")]:
    print(json.dumps(dict(family="spatial-cover", source="UD Slovak-SNK r2.15 dev",
                          license="CC BY-SA 4.0", sentence=locator, token=row[0],
                          source_features=row[5], span=[start, end], origin=kind,
                          statement=text, question="Čo je vyššie, obal alebo prach?",
                          answer=answer, status="awaiting independent review"), ensure_ascii=False))
