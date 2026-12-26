"""Render a locally shuffled listening sample. Run with isolated Piper Python."""
import hashlib,json,random,subprocess,io,wave,os
from pathlib import Path
from piper_tts import PiperVoice
def read(n):return json.loads(Path(n+'.json').read_text())
out=Path('listening');out.mkdir(exist_ok=True)
from piper_tts.config import PiperConfig
from onnxruntime import SessionOptions, InferenceSession
from functools import lru_cache
model=Path('/tmp/sk_SK-lili-medium.onnx')
options=SessionOptions()
options.intra_op_num_threads=2
options.inter_op_num_threads=1
voice=PiperVoice(config=PiperConfig.from_dict(json.loads(Path(str(model)+'.json').read_text())),session=InferenceSession(str(model),sess_options=options,providers=['CPUExecutionProvider']))
@lru_cache(maxsize=128)
def pcm(s):
    buf=io.BytesIO()
    with wave.open(buf,'wb') as f:voice.synthesize_wav(s,f)
    buf.seek(0)
    with wave.open(buf,'rb') as f:return f.readframes(f.getnframes()),f.getframerate()
rows=read('key')
prompts={r['id']:r for r in read('blind')}
examples=[]
for row in rows:
    variants=list(zip(row['prompts'],row['keys'],['original','contrast']))
    variants.append((*row['control'],'control'))
    if row.get('swap'):
        variants.extend(zip(*row['swap'],['swap-original','swap-contrast']))
    for identifier,answer,mode in variants:
        item=prompts[identifier]
        examples.append((row['id'],mode,item['s'],item['q'],answer,item['image']))
random.Random(613).shuffle(examples)
pause=float(os.environ.get('RESPONSE_SECONDS','3'))
index=[];private=[]
for i,(k,mode,s,q,a,pic) in enumerate(examples,1):
    chunks=[pcm(t) for t in (s,q,a)];hz=chunks[0][1];assert all(rate==hz for _,rate in chunks)
    seq=chunks[0][0]+bytes(round(.25*hz)*2)+chunks[1][0]+bytes(round(pause*hz)*2)+chunks[2][0]
    name=f'{i:02d}.mp3'
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(hz),'-ac','1','-i','pipe:0','-codec:a','libmp3lame',str(out/name)],input=seq,check=True)
    subprocess.run(['ffmpeg','-v','error','-i',str(out/name),'-f','null','-'],check=True)
    image=''
    if pic:
        data=Path(pic).read_bytes();image=hashlib.sha256(data).hexdigest()[:12]+'.png';(out/image).write_bytes(data)
    index.append(f'<section><h2>{i:02d}</h2>'+ (f'<img src="{image}" alt="Exercise scene">' if image else '')+f'<audio controls preload="none" src="{name}"></audio></section>')
    private.append(dict(file=name,family=k,variant=mode,s=s,q=q,a=a,pause=pause,seconds=len(seq)/(2*hz),image=image))
(out/'index.html').write_text('<!doctype html><meta charset=utf-8><title>Listening review</title><style>body{font:16px sans-serif;max-width:720px;margin:auto}img{display:block;max-width:100%;max-height:340px}section{margin:2em 0}</style><h1>Listening review</h1><p>Play in order. Answer aloud during the pause. Record uncertainty before hearing the supplied answer.</p>'+''.join(index))
Path('audio-key.json').write_text(json.dumps(private,ensure_ascii=False,indent=2))
