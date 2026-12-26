from pathlib import Path
import hashlib,json,re
from collections import defaultdict
P=Path('../llm-semantic-comparison')
def load(p):return json.loads(Path(p).read_text())
def rank(s):return hashlib.sha256(('261227/'+s).encode()).hexdigest()
def save(n,x):Path(n+'.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
old=load(P/'basic.json');excluded={x['word'] for x in old}
excluded.update(r['submission'].get('alternative','').casefold() for r in load(P/'ledger.json'))
excluded.update(r['word'] for r in load('../lexical/evidence/targets.json'))
excluded.update(r['alternative'] for r in load('../lexical/evidence/attempts.json'))
excluded.update(load('../unseen/run/train/scope.json')['prior_targets'])
excluded.update(r['lemma'] for r in load('../unseen/run/train/attempts.json') if 'lemma' in r)
blocked=set()
def doc(x):return x.rsplit(':',1)[0]
for t in old:blocked.update(doc(h['locator']) for h in t['anchors'])
for r in load('../lexical/evidence/targets.json'):blocked.update(map(doc,r['selected']))
for r in load('../unseen/run/train/attempts.json'):blocked.add(doc(r['locator']))
def blocks(path):
 for b in Path(path).read_text().strip().split('\n\n'):
    lines=b.splitlines();m=dict(l[2:].split(' = ',1) for l in lines if l.startswith('# ') and ' = ' in l)
    yield m,[l.split('\t') for l in lines if l and l.split('\t')[0].isdigit()]
blocked.update(doc(m['sent_id']) for m,_ in blocks('/tmp/vocab-ud215.conllu'))
upos={'pron':{'PRON','DET'},'prep':{'ADP'},'adv':{'ADV'},'adj':{'ADJ'},'noun':{'NOUN'},'verb':{'VERB'}}
frame=defaultdict(list); hits=defaultdict(list)
for line in open('/tmp/vocab-kaikki.jsonl'):
 r=json.loads(line);w=r['word'];g=r['pos']
 if g in upos and w.isalpha() and w not in excluded and r.get('lang_code')=='sk':
    for s in r.get('senses',[]):
        if not s.get('form_of') and 'form-of' not in s.get('tags',[]):frame[g,w].extend(s.get('glosses',[]))
used=set();targets=[]
for g in upos:
 words=sorted({w for (p,w),v in frame.items() if p==g and v and w not in used},key=lambda w:rank(g+'/'+w)); used.update(words)
 targets.extend(('primary',g,w) for w in words[:2])
for part in ['test','train']:
 for m,rs in blocks('/tmp/vocab-ud215-'+part+'.conllu'):
    if doc(m['sent_id']) in blocked:continue
    for r in rs:
        for g,poss in upos.items():
            if r[3] in poss and (g,r[2]) in frame:hits[g,r[2]].append((m,rs,r))
for cat,pat in [('space','above|below|inside|outside'),('event','open|close|leave|arrive'),('quantity','many|few|much|little'),('abstract','hope|belief|idea|reason')]:
 options=[(g,w) for (g,w),gl in frame.items() if hits.get((g,w)) and w not in {x[2] for x in targets} and any(re.search(r'\b('+pat+r')\b',v,re.I) for v in gl)]
 if options:
    g,w=min(options,key=lambda x:rank('/'.join(x)));targets.append((cat,g,w))
nested=sorted(range(len(targets)),key=lambda i:rank('repair/'+str(i)))[:8];out=[]
for i,(pop,g,w) in enumerate(targets):
 hs=hits[g,w];chosen=[];seen=set()
 for m,rs,r in hs:
    if len(chosen)==2:break
    if r[1]!=hs[0][2][1] or m['sent_id'] in seen:continue
    seen.add(m['sent_id']);chosen.append(dict(locator=m['sent_id'],text=m['text'],form=r[1],token=r[0],features=r[5],syntax=[[z[1],z[2],z[3],z[6],z[7]] for z in rs]))
 out.append(dict(id=i,pop=pop,pos=g,lemma=w,nested=i in nested,facts=2+i%2,order='contrast-first' if i%2 else 'source-first',visual_order='scene-first' if i//2%2 else 'source-first',anchors=chosen))
save('packet',out)
