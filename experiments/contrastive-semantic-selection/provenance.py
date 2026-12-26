"""Build reviewable cross-links from source and generated scene to audio and final judgment."""
import json,hashlib
from pathlib import Path
def load(n):return json.loads(Path(n+'.json').read_text())
m={r['key']:r for r in load('screen')}
judges={r['key']:r for b in range(3) for r in load('judged-'+str(b))}
repeat={r['key']:r for r in load('replicate-judged')}
out=[]
for r in load('audio-key'):
    x=m[r['family']];j=judges.get(x['key'],{});p=load('packet')[x['id']]
    out.append(dict(file='listening/'+r['file'],scene='listening/'+r['image'] if r['image'] else None,
        role=r['variant'],lemma=p['lemma'],target_form=x['form'],original=x['source'],locator=x['locator'],
        base=x['s' if x['placement']=='S' else 'q'],contrasted=x['mutated'],utterances=[r['s'],r['q'],r['a']],
        provenance='UD Slovak-SNK r2.15; CC BY-SA 4.0. See rights.md',status='review material',
        family_verdict=j.get('verdict'),family_reason=j.get('reason'),replication=repeat.get(x['key'],{}).get('verdict')))
Path('media-catalogue.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
