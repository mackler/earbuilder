"""Bind demo attestations to elicited stimuli; a later text edit invalidates the receipt."""
import json
from pathlib import Path
from scaffold.package import review_id
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'demo/listening-paths'
def evidence(name):return json.loads((ROOT/'scaffold/evidence'/(name+'.json')).read_text())
plans=json.loads((out/'sequences.json').read_text())
first=evidence('initial-verdicts')['groups'];receipts={}
for i,p in enumerate(plans):
    for g in p['groups']:
        expected=sorted((x[f],x['question'],x['image'],x['answers'][j]) for x in g['pairs'] for j,f in enumerate(['statement','variant']))
        c=g['control'];expected.append((c['statement'],c['question'],c['image'],c['answer']))
        if i==2 and g['level']=='short':
            key=evidence('final-repair-key')
            actual=[(s,q,'',key[1][id]) for id,s,q in evidence('final-repair-blind')]
            assert key[0]==g['source'] and evidence('final-repair-verdict')['verdict'].startswith('Pass')
            reviewer='independent model, final factory revision';ref='final-repair-verdict.json'
        else:
            key=evidence('initial-key');actual=[]
            for x in evidence('initial-blind'):
                pi,level,ans,src=key[x['id']]
                if pi==i and level==g['level']:
                    assert src==g['source'];actual.append((x['s'],x['q'],x['pic'],ans))
            assert any(v['plan']==i and v['level']==g['level'] and v['verdict']=='pass' for v in first)
            reviewer='independent model, initial frozen packet';ref='initial-verdicts.json'
        assert sorted(expected)==sorted(actual)
        receipts[review_id(p,g)]=dict(verdict='pass',reviewer=reviewer,evidence=ref)
(out/'reviews.json').write_text(json.dumps(receipts,indent=2))
