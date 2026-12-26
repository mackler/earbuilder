"""Verify submissions, freeze checkpoint choices, and prepare anonymous evaluator materials."""
from pathlib import Path
from collections import defaultdict
from difflib import SequenceMatcher
import json,re,random,hashlib,shutil,lzma
def read(n):return json.loads(Path(n+'.json').read_text())
def write(n,v):Path(n+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def digest(s):return hashlib.sha256(str(s).encode()).hexdigest()[:15]
def tokens(s):return re.findall(r'\w+',s.casefold())
def bounds(s):
    # Conservative for known source abbreviations, decimals and quoted discourse.
    clean=re.sub(r'\b(?:napr|tzv|sv|stor)\.', 'ABBR',s,flags=re.I)
    clean=re.sub(r'(?<=\d)\.(?=\d)','',clean)
    return len(re.findall(r'[.!?]+(?=[“”"»]*\s+[A-ZÁÄČĎÉÍĽĹŇÓÔŔŠŤÚÝŽ]|[“”"»]*$)',clean.strip()))
def anon_image(path):
    if not path:return None
    src=Path(path);name='anonymous/'+digest(src.read_bytes())+src.suffix
    Path('anonymous').mkdir(exist_ok=True);shutil.copyfile(src,name)
    return name
packet=read('packet');lemmas={p['lemma'] for p in packet}; forms=defaultdict(set)
with lzma.open('/tmp/vocab-ma.xz','rt') as f:
    for ln in f:
        w,form,tag=ln.rstrip().split('\t')
        if w in lemmas:forms[w].add(form.casefold())
ledger=[];prompts={};keys=[];selection=[]
for arm in 'ABCDE':
    if not Path('arm-'+arm+'.json').exists():continue
    rows=read('arm-'+arm)
    for p in packet:
        for pl in ('SQ' if arm=='A' else 'Q'):
            history=sorted([r for r in rows if r['id']==p['id'] and r['placement']==pl],key=lambda x:x['attempt'])
            assert history,(arm,p['id'],pl)
            for row in history:
                rid=digest((arm,p['id'],pl,row['attempt']));rec=dict(key=rid,arm=arm,id=p['id'],placement=pl,attempt=row['attempt'],internal=row.get('internal'),status=row['status'])
                ledger.append(rec)
                if row['status']!='candidate':continue
                h=next((h for h in p['anchors'] if h['locator']==row.get('locator')),None)
                if not h:rec['fail']=['locator'];continue
                s,q,a,b=[row[k].strip() for k in ('s','q','a','b')]
                x=s if pl=='S' else q
                w=h['form'];pat=r'(?<!\w)'+re.escape(w)+r'(?!\w)'
                alt=row['alt'];matches=list(re.finditer(pat,x))
                if not alt.isalpha() and len(matches)==1:
                    start,end=matches[0].span();tail=x[end:]
                    if alt.startswith(x[:start]) and alt.endswith(tail):
                        alt=alt[start:len(alt)-len(tail) if tail else None]
                y,n=re.subn(pat,lambda m:alt,x)
                v=(y,q,b) if pl=='S' else (s,y,b)
                forbidden=forms[p['lemma']]|{w.casefold(),p['lemma']}
                fail=[]
                if n!=1 or not alt.isalpha() or w.casefold()==alt.casefold():fail.append('literal one-word contrast')
                if pl=='S' and x!=h['text']:fail.append('verbatim statement')
                if not q.endswith('?') or any(bounds(t)!=1 for t in [s,q,a,b]):fail.append('one sentence per slot or unresolved boundary')
                if set(tokens(' '.join(v))) & forbidden:fail.append('target in control')
                if a==b:fail.append('unchanged key')
                pic=row.get('image') if arm in 'DE' else None
                if arm in 'DE' and (not pic or not Path(pic).is_file()):fail.append('no rendered scene')
                l=h['text'].split();r=x.split();ops=SequenceMatcher(None,l,r).get_opcodes()
                rec.update(fail=fail,s=s,q=q,a=a,b=b,mutated=y,source=h['text'],form=w,locator=h['locator'],alt=alt,image=pic,
                    source_words=len(l),unchanged_words=sum(j-i for op,i,j,k,m in ops if op=='equal'),
                    changes=[(op,l[i:j],r[k:m]) for op,i,j,k,m in ops if op!='equal'])
                if fail:continue
                ids=[]
                for st,qu,an in [(s,q,a),v]:
                    im=anon_image(pic);iid=digest((st,qu,im));ids.append(iid)
                    prompts[iid]=dict(id=iid,s=st,q=qu,image=im)
                keys.append(dict(key=rid,ids=ids,answers=[a,b],source=h['text'],form=w,alt=row['alt'],placement=pl,
                    alternate_image=anon_image(row.get('alternate_image')),counterbalance={k:v for k,v in row.items() if k.startswith(('counter','swapped','alternate_image_answer'))}))
            for budget in ([1,3,5] if p['nested'] and pl=='Q' and arm in 'ABC' else [1]):
                eligible=[r for r in history if r['attempt']<=budget]
                chosen=([r for r in eligible if r.get('internal')=='pass'] or eligible)[-1]
                selection.append(dict(arm=arm,id=p['id'],placement=pl,budget=budget,key=digest((arm,p['id'],pl,chosen['attempt']))))
write('screen',ledger);write('selection',selection)
rng=random.Random(261227);rng.shuffle(keys)
for batch in range(3):
    subset={r['key'] for r in ledger if r['arm'] in ('A','BC','DE')[batch]};sub=sorted([k for k in keys if k['key'] in subset],key=lambda k:k['key']);ids={i for k in sub for i in k['ids']}; blind=[prompts[i] for i in sorted(ids)];rng.shuffle(blind)
    write('blind-'+str(batch),blind);write('keys-'+str(batch),sub)
