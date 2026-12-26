from pathlib import Path
import json,hashlib
from collections import defaultdict
def load(n):return json.loads(Path(n).read_text())
def save(n,v):Path(n+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
def rank(s):return hashlib.sha256(('261228/'+s).encode()).hexdigest()
excluded=set(load('../unseen/run/train/scope.json')['prior_targets'])
for path,key in [('../contrastive-semantic-selection/packet.json','lemma'),('../llm-semantic-comparison/basic.json','word'),('../lexical/evidence/targets.json','word'),('../unseen/run/train/attempts.json','lemma')]:
 excluded.update(r[key] for r in load(path) if key in r)
groups=['noun','verb','adj','adv','prep','pron'];frame=defaultdict(set)
diagnostics=[('ruka','ruku','noun'),('mať','mám','verb'),('ísť','ide','verb'),('čakať','čaká','verb'),('pod','pod','prep'),('dobrý','dobrý','adj'),('už','už','adv'),('čpavkový','čpavkový','adj'),('nado','nado','prep')]
used=excluded|{w for w,_,_ in diagnostics};rows=[]
for line in open('/tmp/vocab-kaikki.jsonl'):
 r=json.loads(line);w=r['word']
 if w.isalpha() and r.get('lang_code')=='sk' and any(s.get('glosses') and not s.get('form_of') and 'form-of' not in s.get('tags',[]) for s in r.get('senses',[])):frame[r['pos']].add(w)
for g in groups:
 words=frame[g]-used;used.update(words);rows.extend(dict(pop='primary',lemma=w,form=w,pos=g) for w in sorted(words,key=lambda x:rank(g+'/'+x))[:2])
rows.extend(dict(pop='diagnostic',lemma=w,form=f,pos=g) for w,f,g in diagnostics)
save('targets',rows)
