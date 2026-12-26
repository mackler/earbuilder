"""Post-hoc construction diagnostics with local morphology, ordered gaps and case government."""
import json,lzma
from pathlib import Path
from collections import defaultdict,Counter
def load(n):return json.loads(Path(n+'.json').read_text())
patterns=load('patterns');auto=load('automatic');rows=load('inventory')
from ufal.udpipe import Model,Pipeline,ProcessingError
model=Model.load('/tmp/source-sk.udpipe');pipe=Pipeline(model,'tokenize',Pipeline.DEFAULT,Pipeline.DEFAULT,'conllu')
def tokens(s):return [z.split('\t') for z in pipe.process(s,ProcessingError()).splitlines() if z and z.split('\t')[0].isdigit()]
pat=[tokens(p['pattern']) for p in patterns];needed={z[2] for rs in pat for z in rs};morph=defaultdict(set)
with lzma.open('/tmp/vocab-ma.xz','rt') as f:
 for line in f:
    w,form,t=line.rstrip().split('\t')
    if w in needed:morph[w].add(form)
ud={}
for part in ('test','train'):
 for b in Path('/tmp/vocab-ud215-'+part+'.conllu').read_text().strip().split('\n\n'):
    k=next(l[12:] for l in b.splitlines() if l.startswith('# sent_id = '))
    ud[k]=[l.split('\t') for l in b.splitlines() if l and l.split('\t')[0].isdigit()]
def case(z):return next((c for c in z[5].split('|') if c.startswith('Case=')),None)
out=[]
for p,ps in zip(patterns,pat):
 found=[]
 for r in rows:
    if r['form']!=p['target']:continue
    for rs in [ud[r['id']]] if r['source']=='UD' else auto[r['id']]:
        lem=[z[2] for z in ps];labels=set()
        for i in range(len(rs)-len(ps)+1):
            span=rs[i:i+len(ps)]
            if all(z[1].casefold() in morph[w] or z[1].casefold()==w for w,z in zip(lem,span)):
                labels.add('inflectional expansion')
                if all(case(u) is None or case(u)==case(v) for u,v in zip(ps,span)):labels.add('case compatible expansion')
        for start in range(len(rs)):
            if rs[start][2]!=lem[0]:continue
            j=1
            for z in rs[start+1:start+len(ps)+3]:
                if j<len(lem) and z[2]==lem[j]:j+=1
            if j==len(lem):labels.add('ordered gaps')
        if labels:found.append(dict(source=r['source']+'/'+r['id'],labels=sorted(labels)))
 out.append(dict(pattern=p['pattern'],sense=p['sense'],found=found))
Path('pattern-expansions.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
