"""Mechanical comparison and two-stage blind packet. Run after both model arms finish."""
from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
import json,re,random

def read(n): return json.loads(Path(n+'.json').read_text())
def write(n,v): Path(n+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def words(s): return re.findall(r"\w+|[^\w\s]",s)
def digest(x): return sha256(json.dumps(x,ensure_ascii=False).encode()).hexdigest()[:16]
def spans(s,w):return list(re.finditer(r'(?<!\w)'+re.escape(w)+r'(?!\w)',s))
def preservation(src,derived,form):
    left,right=words(src),words(derived)
    edits=SequenceMatcher(None,left,right,autojunk=False).get_opcodes()
    def neighbors(ts):
        if ts.count(form)!=1:return []
        i=ts.index(form)
        return [ts[max(0,i-1):i],ts[i+1:i+2]]
    return dict(opcodes=[(op,left[a:b],right[c:d]) for op,a,b,c,d in edits],
        retained_in_order=sum(b-a for op,a,b,c,d in edits if op=='equal'),
        original_tokens=len(left),derived_tokens=len(right),immediate_context=[neighbors(left),neighbors(right)])
def baseline(t,placement):
    prior=[r for r in families if r['word']==t['word']]
    if not prior:return dict(status='abstain',reason='No candidate survived the frozen semantic and form rules')
    r=prior[0];s=r['sentence'];q=r['question'];a,b=r['answers']
    if placement=='Q':
        q=s[:-1]+'?';s=r['sentence'];a,b='Áno.','Nie.'
    return dict(locator=r['locator'],s=s,q=q,a=a,b=b,alternative=r['alternative_form'],strategy=r['dimension'] if placement=='S' else 'polar confirmation',sense=r['senses'])
targets=read('basic');families=read('baseline-work/candidates');forms=read('baseline-work/target-spellings')
arms={'A':[dict(baseline(t,p),id=t['id'],placement=p) for t in targets for p in ('S','Q')]}
for arm in 'BC':arms[arm]=read('arm-'+arm)
ledger=[]; packet={};key=[]; mapping={}
for arm,rows in arms.items():
    assert {(r['id'],r['placement']) for r in rows}=={(t['id'],p) for t in targets for p in 'SQ'} and len(rows)==2*len(targets),arm
    for r in rows:
        t=targets[r['id']];pl=r['placement']
        base=dict(arm=arm,id=t['id'],word=t['word'],placement=pl,pos=t['pos'],population=t['population'],order=t['order'],has_source=bool(t['anchors']),submission=r)
        ledger.append(base)
        if r.get('status')=='abstain':base['outcome']='abstain';continue
        base['outcome']='mechanical failure'
        h=next((h for h in t['anchors'] if h['locator']==r['locator']),None)
        if not h:base['failure']='unrecognized source';continue
        s,q=r['s'],r['q'];x=s if pl=='S' else q;w=h['form'];m=spans(x,w)
        base['source']=h;base['exact_target']=len(m)==1
        base['derivation']='verbatim' if x==h['text'] else ('derived interrogative' if pl=='Q' else 'changed statement')
        base['preservation']=preservation(h['text'],x,w)
        if len(m)!=1:base['failure']='missing or ambiguous exact target';continue
        alt=r['alternative'];y=x[:m[0].start()]+alt+x[m[0].end():]
        ss,qq=(y,q) if pl=='S' else (s,y)
        prohibited=set(forms.get(t['word'],[]))|{t['word'],w.casefold()}
        leaks=sorted(set(re.findall(r'\w+',(' '.join([ss,qq,r['b']])).casefold())) & prohibited)
        checks=dict(single_word=alt.isalpha() and alt.casefold()!=w.casefold(),anchor=x==h['text'] if pl=='S' else q.endswith('?'),different_keys=r['a'].casefold()!=r['b'].casefold(),target_free=not leaks)
        base.update(outcome='formal pass' if all(checks.values()) else 'mechanical failure',checks=checks,leaks=leaks,masked=x[:m[0].start()]+'[…]'+x[m[0].end():],mutated=y)
        pair=[]
        for st,qu in [(s,q),(ss,qq)]:
            iid=digest([st,qu]);packet[iid]=dict(id=iid,statement=st,question=qu);pair.append(iid)
        kid=digest([pair,h['locator'],r['a'],r['b']]);mapping.setdefault(kid,[]).append([arm,t['id'],pl])
        if not any(k['id']==kid for k in key):key.append(dict(id=kid,prompts=pair,answers=[r['a'],r['b']],placement=pl,source=h,masked=base['masked']))
rng=random.Random(261226);items=list(packet.values());rng.shuffle(items);rng.shuffle(key)
write('ledger',ledger);write('blind',items);write('evaluation-key',key);write('private-map',mapping)
