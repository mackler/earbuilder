"""Generate the two slow deliveries for the complete pilot path and all audition texts."""
import argparse
import hashlib
import json
from pathlib import Path

from regulus_preview import ROOT, DECK, REVISION, SCALES, load_engine, synthesize_pcm, write_wav
from synthesize import collect

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('model',type=Path)
    parser.add_argument('mode',choices=['slow','words'])
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--text',action='append',help='Render a specific expression from the selected path or audition')
    args=parser.parse_args()
    engine,SAMPLE_RATE=load_engine(args.model,verify=False)
    p=ROOT/'.build/regulus-raw'
    audition=json.loads((p/'recordings.json').read_text())
    plans=json.loads((DECK/'sequences.json').read_text())
    texts=set(audition['samples'])|set(collect(plans if args.all else plans[:1]))
    if args.text:
        if not set(args.text)<=texts:parser.error('Unknown expression in selected scope')
        texts=set(args.text)
    cache=ROOT/'.build/regulus-delivery'/args.mode
    cache.mkdir(exist_ok=True,parents=True)
    for text in sorted(texts,key=lambda t:(t not in audition['samples'],len(t),t)):
        if args.mode=='words' and len(text.split())==1:continue
        if args.mode=='slow' and any(r['text']==text and r['config']['mode']=='slow' for r in audition['records'].values()):continue
        stem=hashlib.sha256(text.encode()).hexdigest()
        target=cache/(stem+'.wav')
        if target.is_file():continue
        write_wav(target,synthesize_pcm(engine,text,args.mode),SAMPLE_RATE)
if __name__=='__main__':main()
