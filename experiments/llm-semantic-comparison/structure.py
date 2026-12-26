"""Post-evaluation sentence-boundary screen, including the frozen model-passing subset."""
from pathlib import Path
import re,json
def load(n):return json.loads(Path(n+'.json').read_text())
out=[]
for r in load('ledger'):
    if r['outcome']=='abstain':continue
    p=r['submission']
    # Flag an internal terminal mark followed by whitespace and a capital.
    # Abbreviations may match. Verify flagged items manually before adjudicating.
    hits={k:re.findall(r'[.!?]\s+[A-ZÁÄČĎÉÍĽĹŇÓÔŔŠŤÚÝŽ]',p[k]) for k in ('s','q','a','b')}
    out.append(dict(arm=r['arm'],id=r['id'],placement=r['placement'],possible_extra_sentences={k:v for k,v in hits.items() if v}))
Path('structure.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
