from ufal.udpipe import Model,Pipeline,ProcessingError
from pathlib import Path
from collections import Counter
import json,time
start=time.monotonic();model=Model.load('/tmp/source-sk.udpipe')
assert model
pipe=Pipeline(model,'tokenize',Pipeline.DEFAULT,Pipeline.DEFAULT,'conllu')
def parse(s):
 e=ProcessingError();raw=pipe.process(s,e);assert not e.occurred(),e.message
 return [[r.split('\t') for r in b.splitlines() if r and r.split('\t')[0].isdigit()] for b in raw.strip().split('\n\n')]
def save(n,v):Path(n+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
rows=json.load(open('inventory.json'));parsed={}
for r in rows:
 if r['source']=='Tatoeba' and r['id'] not in parsed:parsed[r['id']]=parse(r['text'])
save('automatic',parsed)
c=Counter()
for b in Path('/tmp/vocab-ud215-test.conllu').read_text().split('\n\n')[:100]:
 gold=[r.split('\t') for r in b.splitlines() if r and r.split('\t')[0].isdigit()]
 s=next(r[9:] for r in b.splitlines() if r.startswith('# text = '));pred=parse(s);c['tested']+=1
 if len(pred)!=1 or [x[1] for x in pred[0]]!=[x[1] for x in gold]:continue
 c['aligned_sentences']+=1
 for x,y in zip(gold,pred[0]):
    c['tokens']+=1
    for label,i in [('lemma',2),('upos',3),('features',5),('head',6)]:c[label]+=x[i]==y[i]
    c['labeled_head']+=x[6:8]==y[6:8]
save('annotation-metrics',dict(c,elapsed=time.monotonic()-start,unique=len(parsed)))
