"""Compare replay on duplicated coverage records and rollback after process exit."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time

if len(sys.argv) == 2:
    db = sqlite3.connect(sys.argv[1])
    db.execute("insert into items values ('interrupted','pending')")
    os._exit(19)
rows = [(r["lemma"], json.dumps(r)) for r in map(json.loads, Path(__file__).with_name("coverage.jsonl").read_text().splitlines())]
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/"db"
    db = sqlite3.connect(path)
    db.execute("create table items(id text primary key, payload text not null)")
    for batch in [rows, rows]:
        start = time.perf_counter()
        with db:
            db.executemany("insert or ignore into items values (?,?)", batch)
        print("sqlite seconds", time.perf_counter()-start)
    assert subprocess.run([sys.executable, __file__, path]).returncode == 19
    assert db.execute("select count(*) from items").fetchone() == (len(rows),)
    flat = Path(tmp)/"items.jsonl"
    for batch in [rows, rows]:
        start = time.perf_counter()
        saved = dict(json.loads(flat.read_text())) if flat.exists() else {}
        saved.update(batch)
        stage = flat.with_suffix(".tmp")
        stage.write_text(json.dumps(list(saved.items())))
        stage.replace(flat)
        print("flat seconds", time.perf_counter()-start)
    assert len(json.loads(flat.read_text())) == len(rows)
    print("bytes sqlite/flat", path.stat().st_size, flat.stat().st_size)
