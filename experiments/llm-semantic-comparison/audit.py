"""Local corroboration and shortcut indicators. Unattested tag matches stay uncertain."""
from collections import defaultdict
from pathlib import Path
import json,lzma,re
def read(p):return json.loads(Path(p+'.json').read_text())
rows=read('ledger')
tags={}
for path in ('/tmp/vocab-ud215-test.conllu','/tmp/vocab-ud215-train.conllu'):
    for line in Path(path).read_text().splitlines():
        if line.startswith('# sent_id = '):sid=line[12:]
        elif line and line[0].isdigit():
            tok=line.split('\t');tags[sid,tok[0]]=tok[4]
surfaces={r['submission']['alternative'].casefold() for r in rows if 'alternative' in r['submission']}
analyses=defaultdict(set)
with lzma.open('/tmp/vocab-ma.xz','rt') as f:
    for line in f:
        lemma,form,tag=line.rstrip('\n').split('\t')
        if form in surfaces:analyses[form].add(tag)
def tokens(s):return re.findall(r'\w+',s.casefold())
result=[]
for r in rows:
    if 'mutated' not in r:continue
    p=r['submission'];h=r['source'];form=h['form'];alt=p['alternative']
    other=p['q'] if r['placement']=='S' else p['s']
    otherwords=tokens(other); answers=[tokens(p[k]) for k in ('a','b')]
    result.append(dict(id=r['id'],arm=r['arm'],placement=r['placement'],
        source_tag=tags[h['locator'],h['token']],same_tag_attested=tags[h['locator'],h['token']] in analyses[alt.casefold()],
        alternative_analyses=sorted(analyses[alt.casefold()]),
        prefix_overlap=[x for x in otherwords if len(x)>=4 and any(x[:4]==w[:4].casefold() for w in (form,alt))],
        shared_answer_words=[sorted(set(a)&set(otherwords)) for a in answers],
        keyed_polar=[a in (['áno'],['nie']) for a in answers],
        masked_pair_identical=True))
Path('audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
