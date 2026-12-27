"""Bind a group receipt only if every displayed stimulus passes independent review."""
import json
from pathlib import Path
from scaffold.package import review_id

ROOT=Path(__file__).resolve().parents[1]
deck=ROOT/'demo/listening-paths'
evidence=ROOT/'scaffold/evidence'

def read(path):
    return json.loads(path.read_text())

def normalize(answer):
    text=answer.casefold().strip(' .!?')
    return {'pravý obrázok':'pravý','ľavý obrázok':'ľavý'}.get(text,text)

def bind():
    judgments={}
    for packet,verdict in [('task-blind','task-blind-verdict'),('task-grounded-blind','task-grounded-verdict'),
                           ('task-property-blind','task-property-verdict')]:
        for stimulus,row in zip(read(evidence/(packet+'.json')),read(evidence/(verdict+'.json'))['rows'],strict=True):
            judgments[tuple(stimulus)]=(row,verdict)
    receipts={}
    for plan in read(deck/'sequences.json'):
        for group in plan['groups']:
            expected=[]
            for pair in group['pairs']:
                for side,answer in zip(('statement','variant'),pair['answers'],strict=True):
                    trial=[pair[side],pair['question'],pair['image']]
                    if group['direction']:trial.insert(0,group['direction'])
                    expected.append((trial,answer))
            for control in [group['control'],*group.get('otherControls',[])]:
                trial=[control[k] for k in ('statement','question','image')]
                if plan['visual']=='coat':trial.insert(0,'Look at the coat in either panel.')
                expected.append((trial,control['answer']))
            sources=set()
            passed=True
            for stimulus,answer in expected:
                row,source=judgments[tuple(stimulus)]
                sources.add(source+'.json')
                passed &= row['verdict']=='pass' and normalize(row['answer'])==normalize(answer) and bool(row['evidence'])
            receipts[review_id(plan,group)]=dict(verdict='pass' if passed else 'revise',reviewer='Independent blind model review',
                                                  evidence=sorted(sources))
    (deck/'reviews.json').write_text(json.dumps(receipts,indent=2))
if __name__=='__main__':bind()
