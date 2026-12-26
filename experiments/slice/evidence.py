"""Produce scope-limited coverage, auditable proxy metrics and abstention denominators."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from storage import key, save
from judgments import ReplayProvider, evaluate_reviews

runs = Path(sys.argv[1])
reviews = json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else {}
audio_reviews = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv)>3 else {}
coverage = []
metrics = []
decisions = {}
for path in sorted(runs.glob("*/items.json")):
    d = path.parent
    items = json.loads(path.read_text())
    inventory = json.loads((d/"inventory.json").read_text())
    replay = ReplayProvider({})
    judgments = {}
    with (d/"attempts.tsv").open() as stream:
        attempts = list(csv.DictReader(stream, delimiter="\t"))
    for name, item in items.items():
        identity = key(["text",d.name,name,item["statement"],item["question"],item["answer"]])
        independent = reviews.get(identity,{})
        auto = "fail" if item["status"].startswith("blocked") else "inconclusive"
        decisions[identity] = auto
        judgments[name] = dict(structure="pass" if all(item[k].strip() for k in ("statement","question","answer")) else "fail",
            exact_placement=item["observed_placement"], automated=auto,
            linguistic=replay.judge(name,item), independent=independent or None)
        accepted = independent.get("complete") and set(independent["gates"].values()) == {"pass"}
        coverage.append(dict(lemma=inventory["lemma"], intended_target=(d/"target.txt").read_text().strip(),
            surface=inventory["form"], context=name, origin=item["origin"], placement=item["placement"],
            occurrence=item.get("locator"), morphological_inventory=bool(inventory["morphological_tags"]),
            raw_tags=inventory["morphological_tags"], attested_target_anchor=item["origin"]=="published",
            candidate=True, independently_pedagogically_accepted=bool(accepted),
            audio_rendered="audio" in item, independently_reviewed_audio=item.get("audio",{}).get("sha256") in audio_reviews,
            status=item["status"], acoustic_distinctness="unmeasured"))
    save(d/"judgments.json",judgments)
    for method in ("SourceFirst","ContrastFirst"):
        rows = [r for r in attempts if r["strategy"]==method]
        candidates = [r for r in rows if r["verdict"].startswith("candidate")]
        sources = {r["locator"] for r in rows}
        surviving = {r["locator"] for r in candidates}
        reasons = Counter(r["verdict"] for r in rows if r not in candidates)
        case_conflicts = sum(n for reason,n in reasons.items() if "case government" in reason)
        metrics.append(dict(lemma=inventory["lemma"],strategy=method,requested_forms=1,
            retrieved_tokens=inventory["published_hits"],examined_sentences=len(sources),
            attempted=len(rows), literal_mutations=sum(r["original"]!=r["variant"] for r in rows),
            grammar_confirmed=None, explicit_case_conflicts=case_conflicts,
            template_answer_changes=len(candidates), provisional_families=len(surviving),
            rejection_reasons=dict(reasons),review_pending=len(candidates),
            source_utilization=[len(surviving),len(sources)],mutation_candidate_yield=[len(candidates),len(rows)],
            eligible_for_promotion=[0,len(candidates)],model_calls=0,model_cost_eur=0))
save(runs/"coverage.json",coverage)
save(runs/"metrics.json",metrics)
rates, differences = evaluate_reviews(reviews,decisions)
save(runs/"review-summary.json",dict(error_rate_counts=rates,disagreements=differences,
     human_review_seconds=sum(r.get("seconds",0) for r in reviews.values())))
