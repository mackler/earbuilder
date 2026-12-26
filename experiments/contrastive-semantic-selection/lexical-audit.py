"""Corroborate compatible source tags locally, then probe development frequency and word overlap."""
from collections import Counter,defaultdict
import json,lzma,re
from pathlib import Path
def read(n):return json.loads(Path(n+'.json').read_text())
rows=[r for r in read('screen') if 'source' in r]; tags={};freq=Counter()
for part in ['','-test','-train']:
    for line in Path('/tmp/vocab-ud215'+part+'.conllu').read_text().splitlines():
        if line.startswith('# sent_id = '):sid=line[12:]
        f=line.split('\t')
        if len(f)==10 and f[0].isdigit():
            if part:tags[sid,f[0]]=f[4]
            else:freq[f[1].casefold()]+=1
need={r['alt'].casefold() for r in rows}
inv=defaultdict(set)
with lzma.open('/tmp/vocab-ma.xz','rt') as f:
    for line in f:
        w,s,t=line.rstrip().split('\t')
        if s in need:inv[s].add(t)
p=read('packet');o=[]
for r in rows:
    anchor=next(h for h in p[r['id']]['anchors'] if h['locator']==r['locator']);t=tags[r['locator'],anchor['token']]
    w,v=r['form'].casefold(),r['alt'].casefold();freqs=[freq[w],freq[v]]
    other=r['s' if r['placement']=='Q' else 'q'].casefold()
    o.append(dict(key=r['key'],source_tag=t,alternate_same_tag=t in inv[v],freq=freqs,
        origin='tie' if freqs[0]==freqs[1] else 'correct' if freqs[0]>freqs[1] else 'wrong',
        shared_prefix=[s for s in re.findall(r'\w+',other) if len(s)>=4 and s[:4] in {w[:4],v[:4]}],
        asymmetrical_ne=w.startswith('ne')!=v.startswith('ne')))
Path('lexical-audit.json').write_text(json.dumps(o,ensure_ascii=False,indent=2))
print(len(o),sum(x['alternate_same_tag'] for x in o),Counter(x['origin'] for x in o),sum(bool(x['shared_prefix']) for x in o))
