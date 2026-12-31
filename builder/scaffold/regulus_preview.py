"""Render a bounded, local Slovak voice audition. --all extends normal speech to every path."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from synthesize import collect

REVISION='c0f0aadf7f67f6dc06e784477dabe6b566d8b0aa'
FINGERPRINTS={'voices.json':'4dec459dd60cc4b6eb119fb21349ded6d658168303148dd8aa0dd29cb3334907',
              'text.onnx':'9707f00634269e68d58bc200c5e0b78bb484fc257ecdafff7a38c0e375b205de',
              'decoder.onnx':'d4e84fa8edc5162519e05d43c8b23a36022f59f568e039b5e0bbfd961303bf32',
              'regulus5.onnx':'963ddf11b5ffe2561c6b353d4dc62f51915147f0343de51df3f3c3da7b2b9109'}
# Seed-zero takes identified in the owner's listening notes.
RETAKES={('obliecť','moderate'):7,('obliecť','very slow'):7}
ROOT=Path(__file__).resolve().parents[1]
DECK=ROOT/'demo/listening-paths'
SCALES={'normal':1.04,'moderate':1.22,'slow':1.45,'very slow':1.7,'words':1.45}
def load_engine(model,verify=True):
    """The Regulus engine of an installed model directory and its sample rate; verify checks the pinned graphs."""
    sys.path.insert(0,str(model.resolve()))
    from tts_slovak import SlovakTTS, SAMPLE_RATE
    if verify:
        for name,expected in FINGERPRINTS.items():
            with (model/'web'/name).open('rb') as model_file:
                if hashlib.file_digest(model_file,'sha256').hexdigest()!=expected:
                    raise ValueError(f'{name} differs from the pinned Regulus revision')
    return SlovakTTS.from_pretrained(model,vocoder='regulus5'),SAMPLE_RATE
def spoken(text,mode):
    # A comma invokes the Slovak frontend's minor phrase-boundary token |2.
    return re.sub(r'(?<=\w)\s+(?=\w)',', ',text) if mode=='words' else text
def synthesize_pcm(engine,text,mode,seed=0):
    """One independent synthesis of text in a mode, as little-endian float32 samples."""
    return engine(spoken(text,mode),voice='sk_a',seed=seed,length_scale=SCALES[mode]).astype('<f4')
def write_wav(path,pcm,rate):
    tmp=Path(path).with_suffix(f'.{os.getpid()}.tmp.wav')
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-f','f32le','-ar',str(rate),'-ac','1',
                    '-i','pipe:0','-c:a','pcm_f32le',str(tmp)],input=pcm.astype('<f4').tobytes(),check=True)
    tmp.replace(path)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('model',type=Path)
    parser.add_argument('--all',action='store_true')
    args=parser.parse_args()
    import numpy as np
    engine,SAMPLE_RATE=load_engine(args.model)
    plans=json.loads((DECK/'sequences.json').read_text())
    samples=['obliecť','vyzliecť','pod','otvorili','obliecť si','čo si máš obliecť','Máš si obliecť kabát.',
             'Robí to človek na obrázku?','Čo bolo najprv?',*[p['steps'][-1]['text'] for p in plans]]
    baseline=json.loads((DECK/'audio.json').read_text())
    assert all(t in baseline['assets'] for t in samples)
    out=ROOT/'.build/regulus-raw'
    media=out/'media';media.mkdir(exist_ok=True,parents=True)
    manifest=out/'recordings.json'
    records=json.loads(manifest.read_text())['records'] if manifest.exists() else {}
    def generate(text,mode):
        seed=RETAKES.get((text,mode),0)
        config=dict(provider='Regulus',revision=REVISION,voice='sk_a',vocoder='regulus5',seed=seed,length_scale=SCALES[mode],
                    mode=mode,sample_rate=SAMPLE_RATE,format='MP3',word_gap_ms=0)
        key=hashlib.sha256(json.dumps([text,config],sort_keys=True).encode()).hexdigest()[:24]
        target=media/(key+'.mp3')
        if key in records and target.is_file():return
        start=time.monotonic()
        pcm=synthesize_pcm(engine,text,mode,seed)
        if not len(pcm) or not np.isfinite(pcm).all() or np.max(np.abs(pcm))<.001:raise ValueError(text)
        tmp=target.with_suffix('.tmp.mp3')
        subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SAMPLE_RATE),'-ac','1','-i','pipe:0','-q:a','4',str(tmp)],input=pcm.tobytes(),check=True)
        tmp.replace(target)
        records[key]=dict(text=text,utterance=hashlib.sha256(text.encode()).hexdigest(),file=target.name,config=config,
                          seconds=len(pcm)/SAMPLE_RATE,render_seconds=round(time.monotonic()-start,3),review='awaiting owner listening')
        pending=manifest.with_suffix('.tmp')
        pending.write_text(json.dumps(dict(samples=samples,records=records),ensure_ascii=False,indent=2))
        pending.replace(manifest)
    for t in samples:generate(t,'normal')
    for t in [samples[0],samples[5],samples[7],samples[9]]:
        for m in ['moderate','slow','very slow']:generate(t,m)
    for t in collect(plans if args.all else plans[:1]):generate(t,'normal')
    data=json.loads(manifest.read_text())
    return data

if __name__=='__main__':main()
