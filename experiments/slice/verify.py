"""Verify the pinned end-to-end pilot and its persistent outputs."""
import csv
import json
from pathlib import Path
import subprocess
import sys

for path in map(Path, sys.argv[1:]):
    inventory = json.loads((path/"inventory.json").read_text())
    items = json.loads((path/"items.json").read_text())
    with (path/"attempts.tsv").open() as stream:
        trials = list(csv.DictReader(stream, delimiter="\t"))
    assert inventory["morphological_tags"] and items
    for row in trials:
        i = int(row["offset"])
        orig, word = row["original"], row["form"]
        assert orig[i:i+len(word)] == word
        assert row["variant"][:i] == orig[:i]
        assert row["variant"][i+len(row["replacement"]):] == orig[i+len(word):]
    for item in items.values():
        assert not item["production_eligible"]
        assert "observed_placement" in item
        if item["status"].startswith("blocked"):
            assert "audio" not in item
            continue
        audio = item["audio"]
        file = path/audio["path"]
        assert audio["bytes"] == file.stat().st_size
        assert audio["seconds"] > audio["pause_seconds"] >= 0.25
        from storage import digest
        assert digest(file) == audio["sha256"]
        subprocess.run(["ffmpeg","-v","error","-i",file,"-f","null","-"], check=True)
    print(inventory["lemma"], len(trials), "trials;", len(items), "review items")
