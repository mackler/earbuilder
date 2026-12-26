"""Build blind playlist from consensus lexical examples and earlier visual baseline."""
from pathlib import Path
import json,random,shutil
out=Path('review')
out.mkdir(exist_ok=True)
consensus=set.intersection(*[{r['family'] for r in json.loads(Path(name+'.json').read_text()) if r['verdict']=='pass'} for name in ['verdicts','replication-verdicts']])
entries=[]
for root,ids in [(Path('.'),consensus),(Path('../dramatic'),{5,7})]:
    for row in json.loads((root/'audio-key.json').read_text()):
        if row['family'] in ids and row['variant'] in ('source','original','contrast','control','swap-original','swap-contrast'):
            entries.append((root,row))
random.Random(703).shuffle(entries)
sections=[];index=[]
for i,(root,row) in enumerate(entries,1):
    path=root/'listening';track=f'{i:02}.mp3'
    shutil.copyfile(path/row['file'],out/track)
    img=row['image']
    if img:shutil.copyfile(path/img,out/img)
    sections.append(f'<section><h2>{i}</h2>'+ (f'<img src="{img}" alt="Exercise scene">' if img else '')+f'<audio controls src="{track}"></audio></section>')
    index.append(dict(clip=track,origin=str(root),**row))
(out/'index.html').write_text('<!doctype html><meta charset=utf-8><title>Slovak listening review</title><style>body{max-width:720px;margin:auto;font:18px sans-serif}img{display:block;max-width:100%}</style><h1>Listening review</h1><p>Answer aloud during the pause. Record ambiguity and natural alternatives before reading the keys.</p>'+''.join(sections))
Path('review-key.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
