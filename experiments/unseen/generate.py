"""Held-out evaluation adapter. Run from this directory."""
import hashlib
import json
import lzma
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

here = Path(__file__).resolve().parent
repo = here.parents[1]
corpus, morphology, output = map(Path,sys.argv[1:])
for path, wanted in [(corpus,"ed843ed9dd26b22586fd7b550a807cf020320bb426c7225f4355195bc00caf3a"),
                     (morphology,"1367796465abb0262019fb2c112d33ed45584efd3e8fc989a93dbd4efb388753")]:
    allowed = {wanted, "886953abbb9eab9d807af619a6a138903bac6a2892c92e611ed33289e6e7c91f"} if path == corpus else {wanted}
    if hashlib.sha256(path.read_bytes()).hexdigest() not in allowed:
        raise ValueError(f"wrong source edition: {path}")
prior = {json.loads(l)["lemma"] for l in (repo/"experiments/feasibility/coverage.jsonl").read_text().splitlines()}
for fixtures in (repo/"examples").glob("*/*.json"):
    prior.update(row["target_lemma"] for row in json.loads(fixtures.read_text()))
ledger = []
counts = Counter()
for block in corpus.read_text().strip().split("\n\n"):
    counts["sentences"] += 1
    rows = [line.split("\t") for line in block.splitlines() if not line.startswith("#")]
    finite = [r for r in rows if "VerbForm=Fin" in r[5]]
    if len(finite)!=1: continue
    verb, = finite
    if verb[3]!="VERB" or verb[7]!="root" or verb[2] in prior: continue
    feat = dict(f.split("=",1) for f in verb[5].split("|"))
    if (feat.get("Person") not in ("1","2") or feat.get("Number")!="Sing" or feat.get("Mood")!="Ind"): continue
    sentence = next(l[9:] for l in block.splitlines() if l.startswith("# text = "))
    locator = next(l[12:] for l in block.splitlines() if l.startswith("# sent_id = "))
    attempt = dict(locator=locator,lemma=verb[2],token=verb[0],surface=verb[1],tag=verb[4],
                   features=verb[5],person=feat["Person"],sentence=sentence)
    ledger.append(attempt)
    if len(rows)>20 or not sentence.endswith(".") or any(r[7].startswith("nsubj") or
        (r!=verb and any(x in r[5] for x in ("Person=1","Person=2"))) for r in rows):
        attempt["reject"]="sentence or contextual filter"
        continue
    end=0
    for r in rows:
        start=sentence.find(r[1],end)
        if start<0 or sentence[end:start].strip(): break
        if r==verb:
            attempt["offset"]=start
            break
        end=start+len(r[1])
    if "offset" not in attempt: attempt["reject"]="original span ambiguous"
selected=[a for a in ledger if "reject" not in a]
lexicon=defaultdict(list)
lemmas={a["lemma"].encode() for a in selected}
with lzma.open(morphology,"rb") as stream:
    for line in (stream if lemmas else ()):
        if line.split(b"\t",1)[0] in lemmas:
            lemma,form,tag=line.decode().rstrip().split("\t")
            lexicon[lemma].append((form,tag))
pending=[]
payload=[]
for a in selected:
    forms=lexicon[a["lemma"]]
    if (a["surface"].lower(),a["tag"]) not in forms:
        a["reject"]="source analysis absent from dictionary"
        continue
    pending.append(a)
    payload.append("\t".join([a["person"],a["tag"],str(a["offset"]),a["surface"],a["sentence"],
                              *(t+"="+f for f,t in forms)]))
results=subprocess.run(["runghc","-i../slice","Pair.hs"],input="\n".join(payload)+"\n" if payload else "",
                       capture_output=True,text=True,check=True)
items={}
seen=set()
for a,line in zip(pending,results.stdout.splitlines(),strict=True):
    status,*fields=line.split("\t")
    if status=="reject":
        a["reject"]=fields[0]
        continue
    if a["lemma"] in seen or len(seen)>=8:
        a["reject"]="duplicate lemma or budget"
        continue
    seen.add(a["lemma"])
    tag,alt,changed,base,other=fields
    a.update(counterpart=alt,alternative_tag=tag,mutation=changed)
    for origin,s,answer in [("published",a["sentence"],base),("derived",changed,other)]:
        items[a["locator"]+"/"+origin]=dict(statement=s,question="Kto vykonáva dej – hovoriaci alebo oslovený?",
            answer=answer,origin=origin,competence="grammatical person of the finite verb",lemma=a["lemma"],
            source_token=a["token"],production_eligible=False)
output.mkdir(parents=True,exist_ok=True)
for name,obj in [("attempts",ledger),("items",items),("scope",dict(counts,prior_targets=sorted(prior),families=len(seen)))]:
    (output/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
print(counts, len(ledger),"eligible roots;",len(seen),"candidate families")
