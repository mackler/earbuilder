"""Serialize local review items, run adversarial signals and render review audio."""
import csv
import json
import sys
import subprocess
from pathlib import Path
import os
import time
import math
from storage import save as atomic_save, key as fingerprint, digest
started = time.monotonic()

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "feasibility"))
from render import render
from probes import analyze

word, directory, piper, voice = sys.argv[1:]
out = Path(directory)
with (out / "attempts.tsv").open() as stream:
    attempts = list(csv.DictReader(stream, delimiter="\t"))
items = {}
def add(key, fields, **metadata):
    if key in items and any(items[key][k] != v for k,v in fields.items()):
        raise ValueError("Conflicting item identity: "+key)
    if key not in items:
        items[key] = dict(**fields, **metadata, production_eligible=False)

def sqa(statement, question, answer):
    return dict(statement=statement, question=question, answer=answer)

for row in attempts:
    if not row["verdict"].startswith("candidate"):
        continue
    for kind, placement, text, answer in (
        ("published", "S", row["original"], row["answer"]),
        ("derived", "none", row["variant"], row["variant_answer"])):
        add(row["locator"] + "/" + kind, sqa(text, row["question"], answer),
            origin=kind, placement=placement, competence="relative height",
            reason="Inverting the relation exchanges the upper and lower objects.",
            locator=row["locator"], token=row["token"],
            flags=["binary choice", "real-world plausibility", "technical register"],
            acceptable_alternatives=[], status="awaiting review")

if word == "pod":
    for placement, relation, answer in [("Q","pod","Zošit."), ("none","nad","Pero.")]:
        add("desk/" + placement, sqa("Na stole leží zošit, na ňom kniha a navrchu pero.",
            f"Čo je {relation} knihou?", answer), origin="synthetic", placement=placement,
            competence="identify requested spatial relation", flags=["order cue"],
            reason="Hold the statement fixed while the question selects a different object.",
            acceptable_alternatives=[], status="synthetic review only")
else:
    fixtures = json.loads((here.parents[1] / "examples/valid/morphology-and-production.json").read_text())
    for family in fixtures:
        if family["target_lemma"] != word:
            continue
        for i, variant in enumerate(family["variants"]):
            add(f"{family['id']}/{i}", sqa(*(variant[k] for k in ("statement","question","answer"))),
                origin="synthetic", placement=variant["target_placement"], reason=family["reason"],
                competence=family.get("competency","target retrieval"),
                acceptable_alternatives=family.get("acceptable_alternative_answers", []) if i == 0 else [],
                flags=["independent review required"], status="synthetic review only")

def save(name, data):
    atomic_save(out / name, data)

inventory = json.loads((out/"inventory.json").read_text())
def audit_items(items, out, inventory):
    payload = "".join("\t".join(item[k] for k in ("statement","question","answer"))+"\n"
                      for item in items.values())
    audit = subprocess.run(["runghc", "Audit.hs", out/"lemma-forms.txt", inventory["form"]],
                           input=payload, text=True, capture_output=True, check=True)
    expected = {"S": "[Statement]", "Q": "[Question]", "A": "[Answer]", "none": "[]",
                "none_of_exact_form": "[]"}
    for item, result in zip(items.values(), audit.stdout.splitlines(), strict=True):
        exact, lemma = result.split("\t")
        item["observed_placement"] = dict(exact_form=exact, possible_lemma=lemma)
        if exact != expected[item["placement"]] or (item["placement"] == "none" and lemma != "[]"):
            item["status"] = "blocked: placement mismatch"
audit_items(items, out, inventory)
save("items.json", items)
analyze(out)
summary = {}
for strategy in ("SourceFirst", "ContrastFirst"):
    rows = [r for r in attempts if r["strategy"] == strategy]
    selected = {r["locator"] for r in rows}
    candidates = {r["locator"] for r in rows if r["verdict"].startswith("candidate")}
    summary[strategy] = dict(inspected_anchors=len(selected), substitutions=len(rows),
                             anchors_with_candidate=len(candidates), accepted=0,
                             outcome="attempted" if rows else "no attested selected form")
save("comparison.json", summary)
pause = float(os.environ.get("VOCAB_PAUSE_SECONDS", "3"))
if not math.isfinite(pause) or not 0.25 <= pause <= 60:
    raise ValueError("pause must be 0.25 through 60 seconds")
config = dict(pause=pause, voice=digest(voice), voice_config=digest(voice+".json"),
              engine=subprocess.check_output([piper,"--version"],text=True,timeout=30).strip(),
              ffmpeg=subprocess.check_output(["ffmpeg","-version"],text=True,timeout=30).splitlines()[0],
              speed=1, prompt="authored-templates-v1", renderer=digest(here.parent/"feasibility/render.py"))
save("configuration.json", config)
save("validation-time.json", {"seconds":time.monotonic()-started})
for i, (key, item) in enumerate(items.items()):
    if item["status"].startswith("blocked"):
        continue
    name = f"review-{i+1:02d}.mp3"
    item["audio_use"] = "listening experiment pending independent text and audio review"
    cache = out / (name+".json")
    identity = fingerprint([config, key, [item[f] for f in ("statement","question","answer")]])
    cached = json.loads(cache.read_text()) if cache.exists() else {}
    if cached.get("identity") == identity and (out/name).exists() and digest(out/name) == cached["sha256"]:
        item["audio"] = cached
    else:
        temporary = out / ("staging-"+name)
        seconds, size, elapsed = render(item, "1", temporary, [piper, voice], batch=True, pause=pause)
        temporary.replace(out/name)
        item["audio"] = dict(path=name, seconds=seconds, bytes=size, render_seconds=elapsed,
                             pause_seconds=pause, listening_review="pending", identity=identity,
                             sha256=digest(out/name))
        atomic_save(cache,item["audio"])
    save("items.json", items)
