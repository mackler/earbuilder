"""Human three-stage packet; stop after each stage and preserve the reviewer's response."""
from pathlib import Path
import json,hashlib,random
def load(n):return json.loads(Path(n+'.json').read_text())
def save(n,x):Path('review',n+'.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
def ident(x):return hashlib.sha256(str(x).encode()).hexdigest()[:16]
Path('review').mkdir(exist_ok=True)
items={};pairs=[];sources=[]
for r in load('screen'):
    if 'source' not in r:continue
    pic=None
    if r['image']:
        data=Path(r['image']).read_bytes();pic='../anonymous/'+hashlib.sha256(str(data).encode()).hexdigest()[:15]+'.png'
    ids=[]
    for s,q in [(r['s'],r['q']),(r['mutated'] if r['placement']=='S' else r['s'],r['mutated'] if r['placement']=='Q' else r['q'])]:
        key=ident((s,q,pic));ids.append(key);items[key]=dict(id=key,s=s,q=q,picture=pic)
    pairs.append(dict(pair=r['key'],prompts=ids,answers=[r['a'],r['b']]))
    sources.append(dict(pair=r['key'],locator=r['locator'],source=r['source'],target=r['form']))
rng=random.Random(261227);items=list(items.values());rng.shuffle(items);rng.shuffle(pairs);rng.shuffle(sources)
save('01-prompts',items);save('02-pairs',pairs);save('03-sources',sources)
