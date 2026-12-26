"""Independent evidence views; no semantic gold is imputed from class labels."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import json,re,random,unicodedata
P=Path("evidence")
def load(n):return json.loads((P/(n+".json")).read_text())
def save(n,x):(P/(n+".json")).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def toks(s):return re.findall(r"[^\W\d_]+",s.casefold(),re.UNICODE)
def norm(s):return "".join(c for c in unicodedata.normalize("NFD",s.casefold()) if not unicodedata.combining(c))
def blocks(path):
    for b in Path(path).read_text().strip().split("\n\n"):
        id=next(l[12:] for l in b.splitlines() if l.startswith("# sent_id = "))
        yield id,[r.split("\t") for r in b.splitlines() if r and r[0].isdigit() and r.split("\t")[0].isdigit()]
freq=Counter(); co=Counter()
for _,rs in blocks("/tmp/vocab-ud215.conllu"):
    words=[r[2] for r in rs];freq.update(words);co.update(zip(words,words[1:]))
raw=load("candidates");unique={}
for f in raw:
    id=(f["locator"],f["token"],f["alternative"])
    unique[id]=f
ids={k[0] for k in unique}
data={i:r for path in ["/tmp/vocab-ud215-test.conllu","/tmp/vocab-ud215-train.conllu"] for i,r in blocks(path) if i in ids}
probes=[]
spellings=load("target-spellings")
for (loc,token,alternative),f in unique.items():
    group="/".join((loc,token,alternative))
    s,m=f["sentence"],f["mutated"];i=f["offset"];src=f["source_form"];alt=f["alternative_form"];q=f["question"]
    masked=s[:i]+"[…]" + s[i+len(src):]
    assert masked==m[:i]+"[…]"+m[i+len(alt):]
    rows=data[loc];j=next(j for j,r in enumerate(rows) if r[0]==token)
    prev=rows[j-1][2] if j else "";nxt=rows[j+1][2] if j+1<len(rows) else ""
    words=[f["word"],alternative]
    counts=[freq[w] for w in words];coll=[co[prev,w]+co[w,nxt] for w in words]
    # Pairwise origin inference. Success would leak labels if original polarity is known.
    def origin(scores):return "abstain" if scores[0]==scores[1] else ("correct" if scores[0]>scores[1] else "incorrect")
    root_clue=[w for w in toks(q) if len(w)>=4 and any(norm(x)[:4]==norm(w)[:4] for x in (src,alt))]
    # Remove material outside the comma-delimited clause containing the target.
    left=s.rfind(",",0,i)+1;end=s.find(",",i);end=len(s) if end<0 else end
    reduced=s[left:end].strip()
    alternatives=[r["alternative_form"] for r in raw if r["locator"]==loc and r["token"]==token and r["alternative"]!=alternative]
    flags=[]
    if f["dimension"]=="Temporal" and rows[j][7]=="advmod":flags.append("reference event needs contextual grounding")
    if f["dimension"]=="Possession":
        objects=[r[2] for r in rows if r[6]==token and r[7]=="obj"]
        if not objects:flags.append("no annotated direct object for ownership question")
    if f["dimension"]=="Direction" and any(r[7]=="obj" for r in rows):flags.append("check direction of actual motion versus gaze or metaphor")
    if f["dimension"]=="Kind" and rows[j][7] in ("appos","conj"):flags.append("check reference or figurative classification")
    neg=[x.casefold().startswith("ne") for x in (src,alt)]
    leak=any(f["word"] in toks(x) for x in (m,q,f["answers"][1]))
    # Additional lexical coverage from morphological inventory is checked downstream.
    probes.append(dict(family=group,original=s,substitute=m,question=q,masked=masked,
        grammar_view=masked.replace("[…]","["+f["features"]+"]"),masked_pair_identical=True,
        morphology_only_pair_identical=True, alternate_potential_fillers=sorted(set(alternatives)),
        reduced_clause=reduced,reduced_context_changed=reduced!=s,root_overlap=root_clue,
        polarity_prefix_asymmetric=neg[0]!=neg[1],dev_unigram=counts,dev_local_pairs=coll,
        frequency_origin_prediction=origin(counts),collocation_origin_prediction=origin(coll),
        real_world_and_valency_flags=flags,resource_class_answer_change=f["answers"][0]!=f["answers"][1],
        contextual_answer_change="unknown",explicit_lemma_leak=leak))
    forms=set(spellings[f["word"]])|{f["word"]}
    probes[-1]["distractor_form_collisions"]=sorted(forms.intersection(toks(" ".join([m,q,f["answers"][1]]))))
    probes[-1]["alternative_sentences"]=[s[:i]+x+s[i+len(src):] for x in sorted(set(alternatives))]
save("probes",probes)
for field in ("frequency_origin_prediction","collocation_origin_prediction","polarity_prefix_asymmetric","reduced_context_changed","explicit_lemma_leak"):
    print(field,Counter(p[field] for p in probes))
print("flagged",sum(bool(p["real_world_and_valency_flags"]) for p in probes),"other filler",sum(bool(p["alternate_potential_fillers"]) for p in probes))
