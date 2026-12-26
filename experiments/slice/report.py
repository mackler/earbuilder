"""Summarize completed three-lemma runs without counting synthetic evidence as accepted."""
import json
from pathlib import Path
import sys

runs = Path(sys.argv[1])
print("| Lemma | Strategy | Form hits | Anchors selected | Attempts | Anchors with provisional contrast |")
print("|---|---|---:|---:|---:|---:|")
duration = disk = elapsed = total = 0
for directory in ("pod", "refusal", "take"):
    path = runs/directory
    def read(name):
        return json.loads((path/name).read_text())
    inventory = read("inventory.json")
    for strategy, stats in read("comparison.json").items():
        print(f"| {inventory['lemma']} | {strategy} | {inventory['published_hits']} | "
              f"{stats['inspected_anchors']} | {stats['substitutions']} | {stats['anchors_with_candidate']} |")
    for item in read("items.json").values():
        if item["status"].startswith("blocked"):
            continue
        audio = item["audio"]
        total += 1
        disk += audio["bytes"]
        duration += audio["seconds"]
        elapsed += audio["render_seconds"]
print(f"\n{total} review MP3s, {duration:.1f} s decoded, {disk:,} bytes, "
      f"{elapsed:.1f} s summed synthesis/encode/decode wall time. "
      "Concurrent runs overlap. Direct provider charges €0. Independently accepted items: 0.")
