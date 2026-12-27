"""Master the Regulus pilot against matching Lili references and publish its manifest."""
import argparse
import hashlib
import json
import os

from pathlib import Path
from math import log10

from regulus_preview import ROOT,DECK,REVISION,SCALES,RETAKES
from voice_levels import ENCODER,decode,encode,match_level,speech_level

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--raw',type=Path,default=ROOT/'.build/regulus-raw')
    parser.add_argument('--partial',action='store_true',help='Publish available comparison clips only')
    args=parser.parse_args()
    source=json.loads((args.raw/'recordings.json').read_text())
    audition=ROOT/'demo/speech-comparison'
    profiles=json.loads((DECK/'audio.json').read_text())['speeds']
    texts=set(source['samples'])|{r['text'] for r in source['records'].values()}
    out=DECK/'media/regulus';out.mkdir(exist_ok=True,parents=True)
    manifest=audition/'recordings.json'
    previous=json.loads(manifest.read_text())['records'] if manifest.exists() else {}
    records={}
    def add(text,raw,config):
        mode=config['mode']
        reference=profiles[{'normal':'normal','words':'careful'}.get(mode,'slow')]['assets'][text]
        config=dict(config,level_reference=reference,encoder=ENCODER,master='K-weighted active speech matched, smooth 0.80 peak ceiling')
        # Preserve the exact reviewed clip even when another MP3 encoder is installed.
        for old_key,old in previous.items():
            if (old['text']==text and dict(old['config'],encoder=ENCODER)==config
                    and (out/old['file']).is_file()):
                records[old_key]=old
                return old
        key=hashlib.sha256(json.dumps([text,config],sort_keys=True).encode()).hexdigest()[:24]
        dest=out/(key+'.mp3')
        signal=decode(raw)
        ref=decode(DECK/'media'/reference)
        if not dest.is_file():
            pcm=match_level(signal,ref)
            tmp=dest.with_suffix(f'.{os.getpid()}.tmp.mp3')
            encode(tmp,pcm)
            tmp.replace(dest)
        rendered=decode(dest)
        record=dict(text=text,utterance=hashlib.sha256(text.encode()).hexdigest(),file=dest.name,config=config,
                    seconds=len(rendered)/24000,level_difference_db=round(20*log10(speech_level(rendered)/speech_level(ref)),2),
                    peak=round(float(abs(rendered).max()),4),review='awaiting review of revised recording')
        records[key]=record
        return record
    for original in source['records'].values():
        if original['config']['seed']!=RETAKES.get((original['text'],original['config']['mode']),0):continue
        if original['config']['mode'] in ('words','phrases'):continue
        current=add(original['text'],args.raw/'media'/original['file'],original['config'])
        current['render_seconds']=original['render_seconds']
    for mode in ['slow','words']:
        cache=ROOT/'.build/regulus-delivery'/mode
        for text in sorted(texts):
            if mode=='words' and len(text.split())==1:
                slow=next((r for r in records.values() if r['text']==text and r['config']['mode']=='slow'),None)
                if slow:
                    records['words-'+slow['utterance']]=dict(slow,config=dict(slow['config'],mode='words',method='same isolated Slow recording'))
                continue
            wav=cache/(hashlib.sha256(text.encode()).hexdigest()+'.wav')
            if not wav.is_file():continue
            add(text,wav,dict(provider='Regulus',revision=REVISION,voice='sk_a',vocoder='regulus5',seed=0,
                              mode=mode,length_scale=SCALES['slow'],sample_rate=24000,format='MP3',
                              method='minor phrase boundaries in model input' if mode=='words' else 'connected synthesis'))
    for text in ([] if args.partial else source['samples']):
        for mode in ['normal','slow','words']:
            if not any(r['text']==text and r['config']['mode']==mode for r in records.values()):
                raise ValueError(f'Missing {mode} audition for {text}')
    data=dict(samples=source['samples'],records=records,previousNotesKey='slovak-voice-audition-'+next(iter(source['records'])))
    if not args.partial:(audition/'recordings.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    data['baseline']={t:{m:profiles[m]['assets'][t] for m in ['normal','slow','careful']} for t in data['samples']}
    pending=audition/f'.clips-{os.getpid()}.tmp'
    pending.write_text('window.AUDITION='+json.dumps(data,ensure_ascii=False)+';\n')
    pending.replace(audition/'clips.js')

if __name__=='__main__':main()
