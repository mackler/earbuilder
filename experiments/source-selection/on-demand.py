from pathlib import Path
import json,time
from ufal.udpipe import Model,Pipeline,ProcessingError
model=Model.load('/tmp/source-sk.udpipe');p=Pipeline(model,'tokenize',Pipeline.DEFAULT,Pipeline.DEFAULT,'conllu')
rows=json.loads(Path('generation-packet.json').read_text());texts=[r['text'] for r in rows.values() if r['source']=='Tatoeba']
t=time.perf_counter()
for s in texts:
    error=ProcessingError();p.process(s,error);assert not error.occurred()
Path('on-demand.json').write_text(json.dumps(dict(candidates=len(texts),seconds=time.perf_counter()-t,excludes='model startup and network'),indent=2))
