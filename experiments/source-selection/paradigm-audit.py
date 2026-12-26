"""Complete POS-filtered inventory. Analyse candidate-token contexts rather than assigning all syncretic cells."""
from pathlib import Path
from collections import defaultdict
import json,re,bz2,time
from ufal.udpipe import Model,Pipeline,ProcessingError
def load(n):return json.loads(Path(n+'.json').read_text())
start=time.monotonic();model=Model.load('/tmp/source-sk.udpipe');pipe=Pipeline(model,'tokenize',Pipeline.DEFAULT,Pipeline.DEFAULT,'conllu')
def parse(s):
 out=pipe.process(s,ProcessingError())
 return [l.split('\t') for l in out.splitlines() if l and l.split('\t')[0].isdigit()]
forms=load('paradigms');table={}
for w,fs in forms.items():
 for v,x in fs.items():
    tags=[t for t in x['tags'] if t.startswith('V' if w=='mať' else 'S')]
    if tags:table[v]=dict(word=w,tags=tags,UD=[t for t in x['UD'] if t in tags],automatic={})
pre=load('automatic');pattern=re.compile(r'\b(?:'+'|'.join(map(re.escape,table))+r')\b',re.I);n=0
with bz2.open('/tmp/slk_sentences_detailed.tsv.bz2','rt') as f:
 for line in f:
    id,_,s,credit,*_=line.rstrip('\n').split('\t')
    if credit in ('','\\N') or not pattern.search(s):continue
    rs=[z for sentence in pre[id] for z in sentence] if id in pre else parse(s)
    n+=1
    for r in rs:
        x=table.get(r[1].casefold()); 
        if x and r[2]==x['word'] and r[3] in ('NOUN','AUX','VERB'):
            x['automatic'].setdefault(r[3]+'|'+r[5],dict(id=id,credit=credit))
Path('paradigm-contexts.json').write_text(json.dumps(table,ensure_ascii=False,indent=2))
print('sentences',n,'seconds',time.monotonic()-start)
