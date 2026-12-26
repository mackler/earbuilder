"""Aggregate paired opportunities, preserving missing evidence as explicit abstentions."""
from collections import defaultdict,Counter
from pathlib import Path
import json
def read(n):return json.loads(Path(n+'.json').read_text())
ledger=read('ledger'); judge=read('judgments'); mapping=read('private-map')
verdict={tuple(slot):r['verdict'] for r in judge for slot in mapping[r['id']]}
assert set(mapping)=={r['id'] for r in judge}
tags={(r['arm'],r['id'],r['placement']):r['same_tag_attested'] for r in read('audit')}
codes=read('coding')
result={}
for dims in [('arm','population','placement'),('arm','pos','placement'),('arm','strategy'),('arm','derivation')]:
    groups=defaultdict(Counter)
    for r in ledger:
        p=r['submission'];slot=(r['arm'],r['id'],r['placement'])
        group=tuple(codes[r['arm']].get(str(r['id']),'none') if x=='strategy' else str(r.get(x,p.get(x,'none'))) for x in dims)
        c=groups[group];c['slots']+=1;c['sourced']+=int(r['has_source']);c[r['outcome']]+=1
        if r['outcome']=='abstain':continue
        c['submitted']+=1;c['attested alternative tag']+=int(tags.get(slot,False))
        c['exact target']+=int(r.get('exact_target',False))
        c['target free']+=int(r.get('checks',{}).get('target_free',False))
        if slot in verdict:c['model '+verdict[slot]]+=1
        if verdict.get(slot)=='pass' and r['outcome']=='formal pass':c['both passes']+=1
    result['/'.join(dims)]={' / '.join(k):dict(c) for k,c in sorted(groups.items())}
Path('measurements.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
for k,c in result['arm/population/placement'].items():print(k,c)
