"""Record reproducible masking and answer-change probes for each emitted item."""
import json
import re
import sys
from pathlib import Path

def normalized(text):
    return re.findall(r"\w+", text.casefold())

def analyze(directory):
    path = Path(directory)
    forms = set((path/"lemma-forms.txt").read_text().splitlines())
    items = json.loads((path/"items.json").read_text())
    findings = {}
    for key, item in items.items():
        s, q, a = (item[k] for k in ("statement", "question", "answer"))
        def mask(text):
            return re.sub(r"\w+", lambda m: "[…]" if m[0].casefold() in forms else m[0], text)
        other = next((candidate for peer, candidate in items.items()
                      if peer != key and peer.rsplit("/",1)[0] == key.rsplit("/",1)[0]), None)
        same_answer = None if other is None else normalized(other["answer"]) == normalized(a)
        echo = sorted(set(normalized(s)) & set(normalized(q)) & forms)
        findings[key] = dict(masked_statement=mask(s), masked_question=mask(q),
            target_lemma_echo=echo, identical_paired_answer=same_answer,
            model_answer_tokens_given_in_question=sorted(set(normalized(a)) & set(normalized(q))),
            masking_interpretation="A reviewer must decide whether remaining cues determine the answer.",
            semantic_review="pending", acoustic_review="pending")
    (path/"probes.json").write_text(json.dumps(findings,ensure_ascii=False,indent=2)+"\n")

if __name__ == "__main__":
    analyze(sys.argv[1])
