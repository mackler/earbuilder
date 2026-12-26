from pathlib import Path
from collections import Counter,defaultdict
import json,statistics
def read(n):return json.loads(Path(n+'.json').read_text())
def write(n,v):Path(n+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
P=read('packet');rows={x['key']:x for x in read('screen')};j={x['key']:x for b in range(3) for x in read('judged-'+str(b))}
assert set(j)=={k for k,r in rows.items() if r.get('fail')==[]}
raw={(arm,r['id'],r['placement'],r['attempt']):r for arm in 'ABCDE' for r in read('arm-'+arm)}
data=[]
for slot in read('selection'):
 r=rows[slot['key']]; p=P[r['id']];v=raw[r['arm'],r['id'],r['placement'],r['attempt']]
 data.append(dict(**slot,population='primary' if p['pop']=='primary' else 'diagnostic',diagnostic=p['pop'],
     lemma=p['lemma'],pos=p['pos'],form=(p['anchors'] or [{}])[0].get('form'),has_source=bool(p['anchors']),selected_attempt=r['attempt'],
     strategy=v.get('strategy','unsupported'),declared_facts=len(v.get('facts',[])),assigned_facts=p['facts'],structure=r.get('fail'),verdict=j.get(r['key'],{}).get('verdict',r['status'] if 'fail' not in r else 'structural rejection'),
     retained_words=r.get('unchanged_words'),source_words=r.get('source_words'),positions=v.get('positions'),counterbalance=v.get('counterbalanced')))
write('outcomes',data)
for s in 'SQ':
 for a in 'ABCDE':
    for pop in ['primary','diagnostic']:
        g=[r for r in data if r['arm']==a and r['placement']==s and r['population']==pop and r['budget']==1]
        if g:print(a,s,pop,len(g),Counter(r['verdict'] for r in g))
for a in 'ABC':
 for b in [1,3,5]:
    g=[r for r in data if r['arm']==a and r['placement']=='Q' and r['budget']==b and P[r['id']]['nested']]
    print('repair',a,b,Counter(r['verdict'] for r in g))
# Position-only solver: guess first enumerated fact, irrespective of question.
out=[]
for arm in 'BCE':
 for context in ['base','counterbalanced']:
    pairs=[]
    for r in data:
        if r['budget']!=1 or r['arm']!=arm or not r['positions']:continue
        c=r if context=='base' else r.get('counterbalance')
        if not isinstance(c,dict):continue
        pos=c.get('positions'); n=r['declared_facts']
        if n>=2 and isinstance(pos,list) and len(pos)==2 and all(isinstance(p,int) and 1<=p<=n for p in pos):
            pairs.append((pos,n))
    if pairs:out.append(dict(arm=arm,context=context,pairs=len(pairs),correct=sum(x==1 for p,n in pairs for x in p),trials=2*len(pairs),
        expected_random_correct=sum(2/n for p,n in pairs),original_first=sum(p[0]==1 for p,n in pairs)))
write('position',out)
print(out)
