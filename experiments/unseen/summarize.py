"""Compare frozen model answers after blind predictions have been persisted."""
import json
from pathlib import Path
import sys
from collections import defaultdict

p=Path(sys.argv[1])
def read(name): return json.loads((p/(name+".json")).read_text())
ver, predictions, masked = (read(n) for n in ("verification","solver","masked-solver"))
items=read("items")
witness=defaultdict(list)
for file in map(Path,sys.argv[2:]):
    for block in file.read_text().strip().split("\n\n"):
        locator=next(line[12:] for line in block.splitlines() if line.startswith("# sent_id = "))
        for line in block.splitlines():
            fields=line.split("\t")
            if len(fields)==10 and fields[3]=="VERB":
                witness[fields[2],fields[1].lower(),fields[4]].append(locator)
rows=[]
for a in read("attempts"):
    if "mutation" not in a: continue
    check=ver[a["locator"]]
    evidence=[]
    for i,origin in enumerate(("published","derived")):
        ident=check["blind_ids"][i]
        expected=items[a["locator"]+"/"+origin]["answer"]
        match=(a["lemma"],a["counterpart"].lower(),a["alternative_tag"])
        evidence.append(dict(origin=origin,expected=expected,blind=predictions[ident],
                             agrees=expected==predictions[ident],masked=masked[ident]))
    rows.append(dict(lemma=a["lemma"],locator=a["locator"],variants=evidence,
                     other_ud_counterpart_witness=next((loc for loc in witness[match] if loc!=a["locator"]),None),
                     mechanics=all(check["mechanical"].values()), independent_text_pass=check["text_gate_pass"]))
(p/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
print("Families:",len(rows),"mechanical:",sum(r["mechanics"] for r in rows),
      "both answers independently recovered:",sum(all(v["agrees"] for v in r["variants"]) for r in rows),
      "both masked abstain:",sum(all(v["masked"]=="inconclusive" for v in r["variants"]) for r in rows),
      "UD counterpart witnesses:",sum(bool(r["other_ud_counterpart_witness"]) for r in rows),
      "independently reviewed pass:",sum(r["independent_text_pass"] for r in rows))
