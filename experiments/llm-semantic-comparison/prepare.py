"""Reuse the frozen lexical pilot as an isolated driver with a new sampling protocol."""
from pathlib import Path
import json,os
here=Path.cwd()
previous=here.parent/'lexical'
def load(p):return json.loads(p.read_text())
def save(n,v):(here/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
src=(previous/'study.py').read_text()
src=src.replace('seed=4178','seed=261226').replace('4178/','261226/').replace('OUT=Path("evidence")','OUT=here/"baseline-work"')
src=src.replace('# More-specific', '''excluded.update(r["word"] for r in load(previous/"evidence/targets.json"))
excluded.update(r["alternative"] for r in load(previous/"evidence/attempts.json"))
excluded.update(r["lemma"] for r in earlier if "lemma" in r)
# More-specific''').replace('frame[g][:6]', 'frame[g][:2] if g!="quantifier"')
src=src.replace('elif doc(id) not in blocked:', 'elif doc(id) not in blocked and id not in oldids:')
a=src.index('diagnostic=[]');b=src.index('needed=',a)
src=src[:a]+'''pool=[(g,w) for g in frame for w in frame[g] if (g,w) not in primary and opportunity(g,w)]
targets=[("primary",g,w) for g,w in primary]+[("enriched",g,w) for g,w in sorted(pool,key=lambda x:rank("/".join(x)))[:4]]
'''+src[b:]
a=src.index('    for arm in ("source-first"',src.index('ledger=[]'));b=src.index('        row=dict',a)
src=src[:a]+'''    for arm in ["contrast-first" if targets.index((population,g,w))%2 else "source-first"]:
        ordered=pool if arm=="source-first" else sorted(pool,key=lambda h:len(h[2]))
'''+src[b:]
oldids={id for r in load(previous/'evidence/targets.json') for id in r['selected']}
os.chdir(previous)
exec(compile(src,'adapted-study','exec'))
basic=[];hybrid=[]
for i,(pop,g,w) in enumerate(targets):
    pool=contexts(g,w)
    chosen=(sorted(pool,key=lambda h:len(h[2])) if i%2 else pool)[:2]
    anchors=[dict(locator=id,text=s,form=rs[n][1],tag=rs[n][5],token=rs[n][0]) for id,s,rs,n in chosen]
    row=dict(id=i,word=w,pos=g,population=pop,order='contrast-first' if i%2 else 'source-first',anchors=anchors)
    basic.append(row)
    hybrid.append(dict(row,options=[dict(locator=r['locator'],word=r['alternative'],form=r.get('alternative_form'),dimension=r['dimension']) for r in trials if r['word']==w],syntax=[[r[1:4]+r[6:8] for r in h[2]] for h in chosen]))
(here/'basic.json').write_text(json.dumps(basic,ensure_ascii=False,indent=2))
(here/'hybrid.json').write_text(json.dumps(hybrid,ensure_ascii=False,indent=2))
