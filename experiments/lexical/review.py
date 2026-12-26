"""Two-phase independent-review interview. Output stays local."""
from pathlib import Path
import json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'slice'))
from storage import save
out=Path(sys.argv[1])
reviewer=sys.argv[2]
packet=json.loads(Path('evidence/review-pack.json').read_text())
saved=json.loads(out.read_text()) if out.exists() else {}
if any(r['reviewer']!=reviewer for r in saved.values()):sys.exit('Separate file per reviewer required')
if input("Independent Slovak reviewer, with no access to the key? [yes/no] ")!='yes':sys.exit(1)
for row in packet:
    id=row['id']
    if id in saved:continue
    print(row['statement'],row['question'],sep='\n')
    t=time.monotonic()
    answers=input("Your possible answers, or unknown: ").strip()
    if not answers:sys.exit('Answer required')
    saved[id]=dict(reviewer=reviewer,answers=answers,seconds=time.monotonic()-t)
    save(out,saved)
key=json.loads(Path('evidence/review-map.json').read_text())
for row in packet:
    id=row['id'];record=saved[id]
    if record.get('complete'):continue
    print(row['statement'],row['question'],key[id][0]['answer'],sep='\n')
    families={entry["family"] for entry in key[id]}
    for peer in packet:
        if peer["id"]!=id and any(entry["family"] in families for entry in key[peer["id"]]):
            print("Compare:",peer["statement"],"| Your answer:",saved[peer["id"]]["answers"])
    t=time.monotonic()
    decisions={}
    for gate in ('grammar','naturalness','answerability','lexical necessity','morphological necessity',
                 'non-redundancy','alternative readings resolved','shortcut resistance','counterfactual sensitivity',
                 'conversational suitability'):
        while True:
            verdict=input(gate+' [pass/fail/inconclusive/na]: ').strip()
            if verdict in ('pass','fail','inconclusive') or (verdict=='na' and gate=='morphological necessity' and key[id][0]['competence']=='lexical'): break
        decisions[gate]=verdict
    record.update(gates=decisions,notes=input('Reasons / acceptable paraphrases: '),complete=True,
                  seconds=record['seconds']+time.monotonic()-t)
    save(out,saved)
