"""Provider contract and evaluation. Recorded judgments are integration fixtures."""
from collections import Counter
import json
from pathlib import Path

PROMPT = """Review Slovak S/Q/A. Mask the target and solve again. Identify clause redundancy,
shared-root echoes, binary patterns, world knowledge, agreement-only cues and prosodic
uncertainty. Compare counterfactual answer sets. Discuss naturalness, entailment,
paraphrases and competing readings. Return decision and reasons. Abstain on missing evidence."""
class ReplayProvider:
    name = "manually-constructed-replay-v1"
    def __init__(self, replies):
        self.replies = replies

    def judge(self, identity, item):
        value = self.replies.get(identity, {"decision":"inconclusive","reasons":["no recorded judgment"]})
        if not isinstance(value,dict) or value.get("decision") not in {"pass","fail","inconclusive"}:
            raise ValueError("malformed provider verdict")
        reasons = value.get("reasons")
        if not isinstance(reasons,list) or not reasons or not all(isinstance(r,str) and r.strip() for r in reasons):
            raise ValueError("missing provider evidence")
        return dict(value, provider=self.name, simulated=True, prompt="adversarial-v1")

def evaluate_reviews(records, decisions):
    counts = Counter()
    differences = []
    for ident, record in records.items():
        if not record.get("complete"):
            continue
        gates = set(record["gates"].values())
        human = "fail" if "fail" in gates else "inconclusive" if "inconclusive" in gates else "pass"
        automatic = decisions.get(ident,"inconclusive")
        counts[human] += 1
        counts["compared"] += 1
        counts["false_accept"] += human == "fail" and automatic == "pass"
        counts["false_reject"] += human == "pass" and automatic == "fail"
        counts["abstentions"] += automatic == "inconclusive"
        if automatic != human:
            differences.append(dict(id=ident,automatic=automatic,human=human))
    return {k:[counts[n],counts[d]] for k,n,d in [
        ("false_acceptance","false_accept","fail"),("false_rejection","false_reject","pass"),
        ("automatic_inconclusive","abstentions","compared")]}, differences

if __name__ == "__main__":
    import sys
    records = json.loads(Path(sys.argv[1]).read_text())
    decisions = json.loads(Path(sys.argv[2]).read_text())
    print(json.dumps(evaluate_reviews(records,decisions),indent=2))
