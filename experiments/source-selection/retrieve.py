from pathlib import Path
from collections import defaultdict,Counter
from difflib import SequenceMatcher
import json,bz2,lzma,hashlib,re,time
start=time.monotonic()
def read(n):return json.loads(Path(n+'.json').read_text())
def write(n,v):Path(n+'.json').write_text(json.dumps(v,indent=2,ensure_ascii=False))
def words(s):return re.findall(r'\w+',s)
def rand(s):return hashlib.sha256(('261228/'+s).encode()).hexdigest()
P=read('targets');targets={r['form']:r for r in P};forms=defaultdict(lambda:defaultdict(set))
with lzma.open('/tmp/vocab-ma.xz','rt') as f:
 for line in f:
    w,v,t=line.rstrip().split('\t')
    if w in ('ruka','mať'):forms[w][v].add(t)
inv=[];counts=Counter();para=defaultdict(lambda:defaultdict(set))
pos={'noun':'NOUN','verb':'VERB AUX','adj':'ADJ','adv':'ADV PART','pron':'PRON DET','prep':'ADP'}
for part in ['test','train']:
 for block in Path('/tmp/vocab-ud215-'+part+'.conllu').read_text().split('\n\n'):
    if not block.strip():continue
    m=dict(l[2:].split(' = ',1) for l in block.splitlines() if l.startswith('# ') and ' = ' in l);s=m['text']
    rs=[z.split('\t') for z in block.splitlines() if z and z.split('\t')[0].isdigit()]
    for r in rs:
        if r[2] in forms:para[r[2]][r[1].lower()].add(r[4])
    for w in {r[1] for r in rs}&targets.keys():
        t=targets[w];matched=[r for r in rs if r[1]==w and r[2]==t['lemma'] and r[3] in pos[t['pos']].split()]
        if matched:inv.append(dict(form=w,source='UD',id=m['sent_id'],text=s,credit='Gajdošová, Šimková, Zeman; UD Slovak-SNK r2.15 CC BY-SA 4.0',genre=m['sent_id'].split(':')[0],features=matched[0][5],finite=any('VerbForm=Fin' in r[5] for r in rs)))
rawforms=defaultdict(set)
with bz2.open('/tmp/slk_sentences_detailed.tsv.bz2','rt') as f:
 for line in f:
    id,lang,s,author,*_=line.rstrip('\n').split('\t')
    if not author or author=='\\N':continue
    ws=words(s)
    for lemma in forms:rawforms[lemma].update(w.lower() for w in ws if w.lower() in forms[lemma])
    for w in set(ws)&targets.keys():inv.append(dict(form=w,source='Tatoeba',id=id,text=s,credit=author+' via Tatoeba CC BY 2.0 FR',genre='contributed example',features=None,finite=None))
write('inventory',inv)
write('paradigms',{w:{v:dict(tags=sorted(tags),UD=sorted(para[w].get(v,set())),Tatoeba_spelling=v in rawforms[w]) for v,tags in tab.items()} for w,tab in forms.items()})
def score(r):
 s=r['text'];ws=words(s);return sum([2*(s.endswith('?')),2*(s.count(r['form'])==1),int(6<=len(ws)<=32),int(',' in s),int(r['finite']==True),-2*bool(re.search(r'\d{4}',s)),-int(s.startswith(('On ','Ona ','To ','A ','Ale ')))])
plans=[];summary=[]
for p in P:
 matches=[r for r in inv if r['form']==p['form']];seen=set();dups=0;pool=[]
 for r in sorted(matches,key=lambda r:(r['source']!='UD',rand(r['id']))):
    k=' '.join(words(r['text'].casefold()))
    if k in seen:dups+=1;continue
    if not r['text'].rstrip('“”"').endswith(('.','!','?')):continue
    seen.add(k);pool.append(r)
 summary.append(dict(**p,raw=dict(Counter(r['source'] for r in matches)),distinct=len(pool),duplicates=dups))
 for arm in ['A','B']:
    subset=[r for r in pool if arm=='B' or r['source']=='UD'];subset.sort(key=lambda r:rand(r['source']+r['id']))
    for n in (1,5,10,20):
        prefix=subset[:n]
        for method in ['random','source-priority','ranked']:
            sel=min(prefix,key=lambda r:0 if method=='random' else (r['source']!='UD' if method=='source-priority' else -score(r))) if prefix else None
            plans.append(dict(form=p['form'],arm=arm,n=n,ordering=method,available=len(prefix),selected=(sel['source']+'/'+sel['id'] if sel else None)))
write('coverage',summary);write('plan',plans)
packet={r['source']+'/'+r['id']:r for r in inv if r['source']+'/'+r['id'] in {z['selected'] for z in plans if z['form'] in ('ruku','mám','pod')}}
write('generation-packet',packet)
print('seconds',time.monotonic()-start,'rows',len(inv),'packet',len(packet))
