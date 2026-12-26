"""Exploratory synthetic-carrier composition. Always outside the authentic trial."""
from pathlib import Path
from collections import defaultdict
import json,lzma,subprocess
P=Path('evidence')
families=json.loads((P/'candidates.json').read_text())
pairs=sorted({(r['word'],r['alternative'],r['pole']) for r in families if r['dimension']=='Possession'})
remaining=4-len(json.loads((P/'combined.json').read_text()))
pairs=pairs[:remaining]
needed={x.encode() for a,b,_ in pairs for x in (a,b)}
known=defaultdict(lambda:defaultdict(set))
with lzma.open('/tmp/vocab-ma.xz','rb') as src:
    for line in src:
        if line.partition(b'\t')[0] in needed:
            w,f,t=line.decode().rstrip().split('\t')
            known[w][t].add(f)
out=[]
for w,v,pole in pairs:
    row=dict(origin='synthetic exploratory carrier',lemmas=[w,v],pole=pole,
             source='authored carrier Zajtra {finite verb} obraz.',status='no complete grid')
    out.append(row)
    tag='VKdsa+'
    swap=subprocess.check_output(['/tmp/lexical-apply','person',tag],text=True).strip()
    if not all(len(known[l][t])==1 for l in (w,v) for t in (tag,swap)):continue
    grid={};question='Kto koná a ako sa mení vlastníctvo obrazu?'
    for l in (w,v):
        for t in (tag,swap):
            f=next(iter(known[l][t]));grid[l,t]=f
    def apply(s,src,dst):
        return subprocess.check_output(['/tmp/lexical-apply','Possession',pole,s,'7',src,dst],text=True).splitlines()
    start='Zajtra '+grid[w,tag]+' obraz.'
    lexical,_,a,b=apply(start,grid[w,tag],grid[v,tag])
    person=apply(start,grid[w,tag],grid[w,swap])[0]
    commutes=apply(lexical,grid[v,tag],grid[v,swap])[0]==apply(person,grid[w,swap],grid[v,swap])[0]
    row.update(status='mechanical only',commutes=commutes,question=question,cells=[
        dict(statement='Zajtra '+grid[l,t]+' obraz.',answer=dict(person='Hovoriaci.' if t==tag else 'Oslovený.',
        lexical=a if l==w else b),lemma=l,tag=t) for l in (w,v) for t in (tag,swap)])
(P/'synthetic-composition.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print([(r['lemmas'],r['status']) for r in out])
