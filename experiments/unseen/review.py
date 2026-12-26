"""Blind all initial answers across the entire pack before revealing any model answer."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"slice"))
from review_tool import collect
from storage import save

def run(directory, output, reviewer, ask=input, display=print):
    blind=json.loads((directory/"blind.json").read_text())
    checks=json.loads((directory/"verification.json").read_text())
    items=json.loads((directory/"items.json").read_text())
    results=json.loads(output.read_text()) if output.exists() else {}
    if any(row.get("reviewer")!=reviewer for row in results.values()):
        raise ValueError("use a separate record for each reviewer")
    if ask("Have you independently reviewed Slovak and avoided the answer key for these items? [yes/no] ").strip().lower()!="yes":
        return
    for prompt in blind:
        ident=prompt["id"]
        if ident not in results:
            display(prompt["statement"]+"\n"+prompt["question"])
            answer=ask("Supply possible answers, or enter unknown: ").strip()
            if not answer:
                raise ValueError("initial answer required")
            results[ident]=dict(possible_answers=answer,reviewer=reviewer,independent=True)
            save(output,results)
    for family,record in checks.items():
        for origin,ident in zip(("published","derived"),record["blind_ids"],strict=True):
            if results[ident].get("complete"): continue
            def persist(row):
                results[ident]=row.copy()
                save(output,results)
            collect(items[family+"/"+origin],ask,display,persist,results[ident])
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("run",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("reviewer")
    args=p.parse_args()
    run(args.run,args.output,args.reviewer)
