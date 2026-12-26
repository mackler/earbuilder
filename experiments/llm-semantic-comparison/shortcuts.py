"""Measure two crude shortcuts without supplying the target meaning or knowing the arm."""
from pathlib import Path
from collections import Counter
import json,re
def load(n):return json.loads(Path(n+'.json').read_text())
def tok(s):return re.findall(r'\w+',s.casefold())
freq=Counter()
for line in Path('/tmp/vocab-ud215.conllu').read_text().splitlines():
    f=line.split('\t')
    if len(f)==10 and f[0].isdigit():freq[f[1].casefold()]+=1
out=[]
for r in load('ledger'):
    if 'mutated' not in r:continue
    p=r['submission'];u=r['source']['form'].casefold();v=p['alternative'].casefold()
    order=[]
    if r['placement']=='Q':
        context=tok(p['s'])
        for answer in [p['a'],p['b']]:
            overlaps=[context.index(w) for w in tok(answer) if len(w)>2 and w in context]
            order.append(min(overlaps) if overlaps else None)
    out.append(dict(arm=r['arm'],id=r['id'],placement=r['placement'],dev_counts=[freq[u],freq[v]],
        more_frequent_original='tie' if freq[u]==freq[v] else freq[u]>freq[v],
        first_answer_word_positions=order,
        original_fact_first=None if len(order)!=2 or None in order or order[0]==order[1] else order[0]<order[1]))
Path('shortcuts.json').write_text(json.dumps(out,indent=2)+'\n')
print('origin',Counter(r['more_frequent_original'] for r in out))
print('order',Counter(r['original_fact_first'] for r in out if r['placement']=='Q'))
