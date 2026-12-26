"""Human review. Store first answers before revealing the model or rating prompts."""
import argparse
import csv
import json
import random
import shutil
import time
from pathlib import Path
from storage import key, save

GATES = ("grammar", "naturalness", "semantic correctness", "target necessity",
         "freedom from shortcuts", "counterfactual sensitivity", "intended form",
         "acceptable alternatives", "conversational relevance")
CHOICES = ("pass", "fail", "inconclusive")

def collect(item, ask, display, persist, previous=None):
    start = time.monotonic()
    record = dict(previous or {})
    display(item["statement"]+"\n"+item["question"])
    if "possible_answers" not in record:
        record["possible_answers"] = ask("Your possible answers (or 'unknown'): ")
        persist(record.copy())
    display("MODEL — "+item["answer"])
    if item.get("competence"):
        display("Intended competence — "+item["competence"])
    gates = {}
    for gate in GATES:
        while True:
            value = ask(f"{gate} [pass/fail/inconclusive]: ").strip().lower()
            if value in CHOICES:
                gates[gate] = value
                break
    record.update(gates=gates, notes=ask("Alternatives or reasons: "),
                  seconds=time.monotonic()-start, complete=True)
    persist(record)

def load_items(root):
    for manifest in sorted(root.glob("*/items.json")):
        for identifier, item in json.loads(manifest.read_text()).items():
            yield manifest.parent, identifier, item

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["pack","text","heldout","audio"])
    parser.add_argument("runs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, default=4178)
    args = parser.parse_args()
    if args.mode == "audio":
        results = json.loads(args.output.read_text()) if args.output.exists() else {}
        for recording in sorted(args.runs.glob("*.mp3")):
            from storage import digest
            identity = digest(recording)
            if identity in results:
                continue
            print("Listen to",recording)
            start = time.monotonic()
            heard = input("What did you hear, and which answer did you give? ")
            gates = {}
            for gate in ("intelligibility","vowel length","stress","naturalness","intonation",
                         "speaking rate","pause duration","freedom from audio clues","usefulness"):
                while True:
                    value = input(gate+" [pass/fail/inconclusive]: ").strip().lower()
                    if value in CHOICES:
                        gates[gate] = value
                        break
            results[identity] = dict(gates=gates, heard=heard,seconds=time.monotonic()-start)
            save(args.output,results)
        return
    rows = list(load_items(args.runs))
    if args.mode == "heldout":
        source = Path(__file__).resolve().parent.parent/"feasibility/heldout.tsv"
        with source.open() as stream:
            rows = [(source.parent,str(i),r) for i,r in enumerate(csv.DictReader(stream,delimiter="\t"))]
    random.Random(args.seed).shuffle(rows)
    if args.mode == "pack":
        args.output.mkdir(parents=True,exist_ok=False)
        index = {}
        for path, ident, item in rows:
            if "audio" not in item:
                continue
            name = f"{len(index)+1:03}.mp3"
            shutil.copyfile(path/item["audio"]["path"],args.output/name)
            index[name] = [path.name, ident, item["audio"]["sha256"]]
        save(args.output.with_suffix(".key.json"),index)
        return
    results = json.loads(args.output.read_text()) if args.output.exists() else {}
    for path, ident, item in rows:
        identity = key([args.mode, path.name, ident, item["statement"], item["question"], item["answer"]])
        if results.get(identity,{}).get("complete"):
            continue
        def persist(record):
            results[identity] = dict(record, family=ident, run=path.name, split=args.mode)
            save(args.output,results)
        collect(item,input,print,persist,results.get(identity))

if __name__ == "__main__":
    main()
