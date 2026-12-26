"""Development probes. Use original provisional labels only to interpret results."""
import json
from pathlib import Path
from storage import save
from judgments import ReplayProvider
from probes import normalized

root = Path(__file__).resolve().parents[2]
provider = ReplayProvider({
    "I-02":{"decision":"fail","reasons":["Trnava clause alone supplies the destination"]},
    "I-05":{"decision":"fail","reasons":["Rejecting an offer does not entail having another job"]}})
results = {}
for file in sorted((root/"examples").glob("*/*.json")):
    for family in json.loads(file.read_text()):
        variants = family["variants"]
        flags = []
        answers = [normalized(v["answer"]) for v in variants]
        if len(variants)>1 and all(a==answers[0] for a in answers):
            flags.append("invariant model answer")
        if all(a in (["áno"],["nie"]) for a in answers):
            flags.append("binary answer pattern")
        if any(family["target_lemma"] in normalized(v["question"]) and
               family["target_form"] in normalized(v["statement"]) for v in variants):
            flags.append("inflected target echoed as lemma")
        results[family["id"]] = dict(signals=flags,replay=provider.judge(family["id"],variants))
save(Path(__file__).with_name("development-results.json"),results)
