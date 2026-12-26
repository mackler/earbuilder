"""Extract short dictionary constructions, search independently published anchors and retain evidence levels."""
from ufal.udpipe import Model,Pipeline,ProcessingError
from pathlib import Path
from collections import Counter,defaultdict
import json,re,itertools,time
def read(n):return json.loads(Path(n+'.json').read_text())
def save(n,v):Path(n+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
T=read('targets');wanted={r['lemma']:r['form'] for r in T};index=read('inventory');auto=read('automatic');ud={}
for part in ('test','train'):
 for block in Path('/tmp/vocab-ud215-'+part+'.conllu').read_text().split('\n\n'):
    if not block.strip():continue
    id=next(l[12:] for l in block.splitlines() if l.startswith('# sent_id = '))
    ud[id]=[l.split('\t') for l in block.splitlines() if l and l.split('\t')[0].isdigit()]
model=Model.load('/tmp/source-sk.udpipe');pipe=Pipeline(model,'tokenize',Pipeline.DEFAULT,Pipeline.DEFAULT,'conllu')
def parse(s):
 raw=pipe.process(s,ProcessingError());return [l.split('\t') for l in raw.splitlines() if l and l.split('\t')[0].isdigit()]
def edge(rs,r):
 h=next((z for z in rs if z[0]==r[6]),None)
 return (r[2],r[7],h[2]) if h else None
result=[];types=defaultdict(Counter)
for line in open('/tmp/vocab-kaikki.jsonl'):
 r=json.loads(line);w=r['word']
 if w not in wanted:continue
 for sense in r.get('senses',[]):
    for ex in sense.get('examples',[]):
        s=ex.get('text','')
        if ex.get('type')!='example' or not s:continue
        phrase=not bool(re.search(r'[.!?]$',s));types[w]['fragment' if phrase else 'sentence-shaped']+=1
        if not phrase:continue
        rs=parse(s);lem=[z[2] for z in rs];edges={edge(rs,z) for z in rs}-{None}
        flags=Counter(); evidence=[]
        for h in index:
            if h['form']!=wanted[w]:continue
            sentences=[ud[h['id']]] if h['source']=='UD' else auto[h['id']]
            for rr in sentences:
                text=[z[2] for z in rr];surf=[z[1].casefold() for z in rr];sf=[z[1].casefold() for z in rs]
                subs=[text[i:i+len(lem)] for i in range(len(text))]
                labels=[]
                if any(surf[i:i+len(sf)]==sf for i in range(len(surf))):labels.append('exact')
                if lem in subs:labels.append('lemma sequence')
                if any(all(t in text[i:i+len(lem)+3] for t in lem) for i in range(len(text))):labels.append('bounded unordered')
                if edges and edges<={edge(rr,z) for z in rr}:labels.append('dependency frame')
                # A relaxed retrieval proposal; partial graph match is never a sense verdict.
                common=edges&{edge(rr,z) for z in rr}
                if any(w in (a,c) and rel not in ('punct','det','case') for a,rel,c in common):labels.append('partial frame')
                if labels:
                    evidence.append(dict(id=h['source']+'/'+h['id'],matches=labels));flags.update(labels)
        result.append(dict(lemma=w,target=wanted[w],pattern=s,sense=sense.get('id'),source='English Wiktionary via cached Kaikki Slovak JSONL',edges=sorted(edges),hits=evidence,counts=flags))
save('patterns',result);save('dictionary-types',types)
