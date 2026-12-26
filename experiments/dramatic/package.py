"""Split the shuffled listening material by independently adjudicated family."""
import json
import shutil
from pathlib import Path

def load(name):
    return json.loads(Path(name + '.json').read_text())

passes = {row['id'] for row in load('verdicts') if row['verdict'].lower() == 'pass'}
passes &= {row['id'] for row in load('replication-verdicts') if row['verdict'].lower() == 'pass'}
rows = load('audio-key')
for directory, accepted in [('review', True), ('diagnostics', False)]:
    out = Path(directory)
    out.mkdir(exist_ok=True)
    sections = []
    for row in rows:
        if (row['family'] in passes) != accepted:
            continue
        track = row['file']
        shutil.copyfile(Path('listening') / track, out / track)
        picture = ''
        if row['image']:
            image = row['image']
            shutil.copyfile(Path('listening') / image, out / image)
            picture = f'<img src="{image}" alt="Exercise scene">'
        sections.append(f'<section><h2>{len(sections)+1}</h2>{picture}<audio controls preload="none" src="{track}"></audio></section>')
    (out / 'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Slovak listening review</title><style>body{font:18px sans-serif;max-width:650px;margin:auto}section{margin:2em 0}img{display:block;max-width:100%}</style><h1>Slovak listening review</h1><p>Listen and answer aloud during the pause. Record your answer, uncertainty and any unnatural wording before consulting the key.</p>' + ''.join(sections))
