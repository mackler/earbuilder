"""Stratified counts with original opportunity denominators. No human or learner labels."""
import json
from pathlib import Path
from collections import defaultdict,Counter
rows=json.loads(Path('outcomes.json').read_text())
tables={}
for dims in [('arm','placement','population','budget'),('arm','placement','pos','budget'),('arm','strategy','budget'),('arm','form','budget'),('arm','diagnostic','budget')]:
    counts=defaultdict(Counter)
    for r in rows:
        k='/'.join(str(r[d]) for d in dims);c=counts[k]
        c['opportunities']+=1;c['sourced']+=int(r['has_source'])
        c['selected candidate']+=int(r['structure'] is not None)
        c['structural pass']+=int(r['structure']==[])
        c[r['verdict']]+=1
    tables['/'.join(dims)]=dict(counts)
Path('tables.json').write_text(json.dumps(tables,ensure_ascii=False,indent=2))
