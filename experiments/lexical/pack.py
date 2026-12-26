"""Deduplicate text prompts, randomize all origins together, retain a private scoring key."""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import json,random
P=Path("evidence")
def load(n):return json.loads((P/(n+".json")).read_text())
def save(n,d):(P/(n+".json")).write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n")
items={};mapping=defaultdict(list)
def add(s,q,family,variant,answer,competence):
    id=sha256(json.dumps([s,q],ensure_ascii=False).encode()).hexdigest()[:16]
    items[id]=dict(id=id,statement=s,question=q)
    mapping[id].append(dict(family=family,variant=variant,answer=answer,competence=competence))
for f in load('candidates'):
    fam='/'.join([f['locator'],f['token'],f['alternative']])
    for i,(s,ans) in enumerate(zip([f['sentence'],f['mutated']],f['answers'])):
        add(s,f['question'],fam,i,ans,"lexical")
for n,r in enumerate(load('synthetic-composition')):
    for i,cell in enumerate(r.get('cells',[])):
        add(cell['statement'],r['question'],f"synthetic-square-{n}",i,cell['answer'],"combined")
rows=list(items.values());random.Random(4178).shuffle(rows)
save("review-pack",rows);save("review-map",{id:list({json.dumps(r,sort_keys=True):r for r in rs}.values()) for id,rs in mapping.items()})
(P/'review-pack.md').write_text('# Slovak exercise review\n\nRecord possible answers or uncertainty for every prompt before inspecting the key.\n\n'+'\n\n'.join(f"{i}. {r['statement']}  \n   {r['question']}" for i,r in enumerate(rows,1))+'\n')
