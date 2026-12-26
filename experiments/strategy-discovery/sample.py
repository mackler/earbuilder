import json,random
from pathlib import Path
rng=random.Random(701)
frames=['ruka noha izba cesta mesto deň noc kniha dvere voda','stôl dom okno auto strom pes mačka most človek dieťa','prísť odísť dostať stratiť otvoriť zavrieť začať skončiť zostať čakať']
dataset=Path('/tmp/strategy-dev.conllu').read_text().strip().split('\n\n')
rows=[]
for arm,frame,outside in zip(['S1','S2','S3'],frames,['vraj','lebo','či']):
 for lemma in rng.sample(frame.split(),5)+[outside]:
    hits=[]
    for block in dataset:
        lines=block.splitlines()
        meta=dict(x[2:].split(' = ',1) for x in lines if x.startswith('# ') and ' = ' in x)
        tokens=[x.split('\t') for x in lines if not x.startswith('#')]
        found=[t[:6] for t in tokens if t[2]==lemma]
        if found and len(meta['text'].split())<=18 and lemma!=outside:
            hits.append(dict(source=meta['sent_id'],text=meta['text'],tokens=found))
        if len(hits)==3:break
    rows.append(dict(arm=arm,lemma=lemma,scope=lemma!=outside,hits=hits))
Path('opportunities.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
for r in rows:print(r['arm'],r['lemma'],[h['text'] for h in r['hits']])
