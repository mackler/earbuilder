"""Independent mechanical checks; imports no generator functions."""
import json
import lzma
import random
import re
import sys
from pathlib import Path
from collections import defaultdict
from hashlib import sha256

root,corpus,morph = map(Path,sys.argv[1:4])
if sha256(corpus.read_bytes()).hexdigest() not in {
        "ed843ed9dd26b22586fd7b550a807cf020320bb426c7225f4355195bc00caf3a",
        "886953abbb9eab9d807af619a6a138903bac6a2892c92e611ed33289e6e7c91f"}:
    raise ValueError("unrecognized UD input")
if sha256(morph.read_bytes()).hexdigest() != "1367796465abb0262019fb2c112d33ed45584efd3e8fc989a93dbd4efb388753":
    raise ValueError("unrecognized dictionary")
partition = "test" if sha256(corpus.read_bytes()).hexdigest().startswith("ed843ed9") else "train"
attempts = json.loads((root/"attempts.json").read_text())
items = json.loads((root/"items.json").read_text())
prior = set(json.loads((root/"scope.json").read_text())["prior_targets"])
library = {}
for block in corpus.read_text().strip().split("\n\n"):
    meta = dict(line[2:].split(" = ",1) for line in block.splitlines() if line.startswith("# ") and " = " in line)
    library[meta["sent_id"]]=(meta["text"],[l.split("\t") for l in block.splitlines() if not l.startswith("#")])
pairs = [a for a in attempts if "mutation" in a]
wanted = {a["lemma"].encode() for a in pairs}
forms=defaultdict(set)
with lzma.open(morph,"rb") as stream:
    for line in (stream if wanted else ()):
        if line.partition(b"\t")[0] in wanted:
            lemma,form,tag=line.decode().rstrip().split("\t")
            forms[lemma].add((form,tag))
review = json.loads(Path(sys.argv[4]).read_text()) if len(sys.argv)>4 else {}
checks={}
blind=[]
masked_by_id={}
for a in pairs:
    family=a["locator"]
    source,tokens=library[family]
    row,=[r for r in tokens if r[0]==a["token"]]
    base,other=(items[family+"/"+k] for k in ("published","derived"))
    offset=a["offset"]
    expected=source[:offset]+a["counterpart"]+source[offset+len(row[1]):]
    first="Person=1" in row[5]
    lex=forms[row[2]]
    flags=dict(published=base["statement"]==source, unseen=row[2] not in prior,
               span=source[offset:offset+len(row[1])]==row[1],
               strict=expected==other["statement"] and base["statement"]!=other["statement"],
               lexical_identity=(row[1].lower(),row[4]) in lex and
                      (a["counterpart"].lower(),a["alternative_tag"]) in lex,
               feature_isolation=row[4][:4]+row[4][5:]==a["alternative_tag"][:4]+a["alternative_tag"][5:]
                      and {row[4][4],a["alternative_tag"][4]}=={"a","b"},
               answer_change=(base["answer"],other["answer"])==
                      (("Hovoriaci.","Oslovený.") if first else ("Oslovený.","Hovoriaci.")),
               fixed_question=base["question"]==other["question"])
    identifiers=[]
    for k,item in [("published",base),("derived",other)]:
        identity=sha256(json.dumps(["text",partition,family+"/"+k,item["statement"],item["question"],item["answer"]],
                                 sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        identifiers.append(identity)
        literal = row[1] if k=="published" else a["counterpart"]
        text=item["statement"]
        masked_by_id[identity]=text[:offset]+"[…]"+text[offset+len(literal):]
        blind.append(dict(id=identity,statement=item["statement"],question=item["question"]))
    judgments=[review.get(i,{}) for i in identifiers]
    checks[family]=dict(mechanical=flags,blind_ids=identifiers,
                        both_reviewed=all(j.get("complete") for j in judgments),
                        text_gate_pass=all(flags.values()) and all(j.get("complete") and j.get("independent") is True and j.get("reviewer") and
                        set(j.get("gates",{}))=={"grammar","naturalness","semantic correctness","target necessity",
                        "freedom from shortcuts","counterfactual sensitivity","intended form","acceptable alternatives",
                        "conversational relevance"} and set(j["gates"].values())=={"pass"} for j in judgments))
random.Random(219).shuffle(blind)
for name,obj in [("verification",checks),("blind",blind),("masked",[dict(p,statement=masked_by_id[p["id"]]) for p in blind])]:
    (root/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
print(sum(all(c["mechanical"].values()) for c in checks.values()),"mechanical passes;",
      sum(c["both_reviewed"] for c in checks.values()),"reviewed;",sum(c["text_gate_pass"] for c in checks.values()),"text passes")
