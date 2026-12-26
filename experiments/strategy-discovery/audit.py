"""Check the presented families, report finite-design shortcut accuracy and costs."""
import json, collections,csv,hashlib
from pathlib import Path
def read(name):return json.loads(Path(name+'.json').read_text())
def ids(rows):return {r['id'] for r in rows}
keys=read('keys'); targets=read('opportunities')
assert len(keys)==len(ids(keys))==32 and ids(keys)==ids(read('blind'))
for file in ['elicited','replication-answers']:
    replies=read(file)
    assert ids(keys)==(set(replies) if isinstance(replies,dict) else ids(replies))
with open('attempts.tsv') as f:assert [x['lemma'] for x in csv.DictReader(f,delimiter='\t')]==[r['lemma'] for r in targets]
pairs=0
for v in keys:
    if v['variant']!='source':continue
    other=next(r for r in keys if (r['family'],r['axes'],r['variant'])==(v['family'],v['axes'],'contrast'))
    assert other['image']==v['image']
    original=(v['s']+' '+v['q']).split();alt=(other['s']+' '+other['q']).split()
    assert len(original)==len(alt) and sum(x!=y for x,y in zip(original,alt))==1 and v['a']!=other['a']
    pairs+=1
def score(rows,features):
    # Upper bound for a lookup using only the named features in this finite design.
    cells=collections.defaultdict(collections.Counter)
    for r in rows:cells[features(r)][r['a']]+=1
    return sum(max(c.values()) for c in cells.values())
result={}
for family in read('sources'):
    rows=[r for r in keys if r['family']==family and r['variant']!='control']
    result[family]=dict(n=len(rows),question_only=score(rows,lambda r:r['q']),statement_only=score(rows,lambda r:r['s']),
        picture_only=score(rows,lambda r:r['image']),isolated_selector=score(rows,lambda r:r['variant']),
        masked_pair=score(rows,lambda r:tuple(sorted(r['axes'].items()))))
Path('audit.json').write_text(json.dumps(dict(pairs=pairs,finite_design_lookup_correct=result),indent=2))
print(pairs,result)
