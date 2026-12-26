import json,re,time,sqlite3,statistics,hashlib,bz2
from pathlib import Path
from collections import Counter,defaultdict
from difflib import SequenceMatcher
def load(n):return json.loads(Path(n+'.json').read_text())
def save(n,v):Path(n+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
P=load('targets');rows=load('inventory');auto=load('automatic');summary=load('coverage')
# Only flagged candidates share a length band and the same queried spelling.
near=[];group=defaultdict(dict)
for r in rows:group[r['form']][r['text']]=r
for form,rs in group.items():
 buckets=defaultdict(list)
 for t,r in rs.items():
    ws=re.findall(r'\w+',t.lower())
    for k in range(len(ws)-1,len(ws)+2):
        for other,o in buckets[k]:
            if len(ws)>=4 and SequenceMatcher(None,t.lower(),other.lower(),autojunk=False).ratio()>=.9:near.append([r['source']+'/'+r['id'],o['source']+'/'+o['id']])
    buckets[len(ws)].append((t,r))
save('near-duplicates',near)
q={}
for source in ('UD','Tatoeba'):
 rs=list({r['id']:r for r in rows if r['source']==source}.values());lens=[len(re.findall(r'\w+',r['text'])) for r in rs]
 q[source]=dict(unique=len(rs),median_tokens=statistics.median(lens),min_tokens=min(lens),max_tokens=max(lens),commas=sum(',' in r['text'] for r in rs),question_mark=sum(r['text'].endswith('?') for r in rs),register_metadata=dict(Counter(r['genre'] for r in rs)),context_flag=sum(bool(re.match(r'^(Ale |On |Ona |To |A )',r['text'])) for r in rs))
checked=[]
pos={'noun':{'NOUN'},'verb':{'VERB','AUX'},'adj':{'ADJ'},'adv':{'ADV','PART'},'pron':{'PRON','DET'},'prep':{'ADP'}}
for p in P:
 rs=[r for r in rows if r['source']=='Tatoeba' and r['form']==p['form']]
 ok=[r for r in rs if any(z[1]==p['form'] and z[2]==p['lemma'] and z[3] in pos[p['pos']] for sent in auto[r['id']] for z in sent)]
 checked.append(dict(**p,raw=len(rs),confirmed=len(ok),single_sentence=sum(len(auto[r['id']])==1 for r in ok),feature_bundles=sorted({z[5] for r in ok for sent in auto[r['id']] for z in sent if z[1]==p['form'] and z[2]==p['lemma']})))
save('source-profile',q);save('analysed-coverage',checked)
# Index/retrieve measurements on the same small authorized inventory.
t=time.perf_counter();db=sqlite3.connect(':memory:');db.execute('create table hits (w text, source text, id text, sentence text)');db.executemany('insert into hits values(?,?,?,?)',[(r['form'],r['source'],r['id'],r['text']) for r in rows]);db.execute('create index word on hits(w)');setup=time.perf_counter()-t
size=db.execute('pragma page_count').fetchone()[0]*db.execute('pragma page_size').fetchone()[0]
t=time.perf_counter()
for _ in range(100):
 for p in P:db.execute('select id from hits where w=? limit 20',(p['form'],)).fetchall()
save('index-cost',dict(build_seconds=setup,bytes=size,queries=100*len(P),seconds=time.perf_counter()-t))
res=load('responses');judged={x['family']:x['verdict'] for x in load('judged')}
out=[]
for plan in load('plan'):
 if plan['form'] not in ('ruku','mám','pod'):continue
 i=next((i for i,r in enumerate(res) if r['source']==plan['selected'] and r['mode']=='fixed'),None)
 out.append(dict(**plan,response=i,verdict=judged.get(i,'abstain')))
save('pool-outcomes',out)
for arm in ('A','B'):
 for n in (1,5,10,20):
    print(arm,n,[(m,Counter(r['verdict'] for r in out if (r['arm'],r['n'],r['ordering'])==(arm,n,m))) for m in ['random','source-priority','ranked']])
print(q['UD']['unique'],q['Tatoeba']['unique'],len(near),q['UD']['median_tokens'],q['Tatoeba']['median_tokens'])
print([(x['lemma'],x['confirmed']) for x in checked])
