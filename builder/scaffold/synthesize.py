"""Batch independent utterances through the existing Piper adapter. Content-keyed audio cache."""
import hashlib,json,subprocess,tempfile,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def collect(plans):
    words=set()
    for p in plans:
        for step in p['steps']:words.update([step['text'],step['contrast']])
        for group in p['groups']:
            for segment in group.get('questionPreparation',[]):words.add(segment['text'])
            for pair in group['pairs']:words.update([pair['statement'],pair['variant'],pair['question'],*pair['answers']])
            words.update(group['control'][k] for k in ('statement','question','answer'))
    return sorted(words)
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def render(plans,out,python,voice):
    out.mkdir(exist_ok=True,parents=True)
    adapter=ROOT.parent/'experiments/slice/piper_cpu.py'
    config=dict(model=digest(voice),config=digest(str(voice)+'.json'),adapter=digest(adapter),length_scale=1,
                runtime=subprocess.check_output([python,str(adapter),'--version'],text=True).strip(),method='independent utterance synthesis')
    phrases=collect(plans)
    def synthesize_rate(rate):
        scale=rates[rate]
        renderer=adapter if rate!="careful" else Path(__file__).with_name("careful_speech.py")
        provenance=dict(config,length_scale=scale)
        if rate=="careful":provenance.update(adapter=digest(renderer),method="word-separated synthesis",gap_ms=120)
        # Preserve the natural onset and release when a word is heard alone.
        def settings(text):
            if rate=='careful' and len(text.split())==1:
                return dict(config,length_scale=scale)
            return provenance
        assets={s:hashlib.sha256(json.dumps([s,settings(s)],sort_keys=True).encode()).hexdigest()[:24]+'.mp3' for s in phrases}
        missing=[s for s,name in assets.items() if not (out/name).is_file()]
        batches=[(renderer,missing)]
        if rate=='careful':
            batches=[(adapter,[s for s in missing if len(s.split())==1]),
                     (renderer,[s for s in missing if len(s.split())>1])]
        for engine,batch in batches:
            if not batch:continue
            with tempfile.TemporaryDirectory(dir=out) as tmp:
                subprocess.run([python,str(engine),'-m',voice,'--length-scale',str(scale),'-d',tmp],
                               input='\n'.join(batch)+'\n',text=True,check=True)
                for i,s in enumerate(batch):
                    path=Path(tmp)/assets[s]
                    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(Path(tmp)/f'{i}.wav'),
                                    '-codec:a','libmp3lame','-threads','1','-q:a','4',str(path)],check=True)
                    path.replace(out/assets[s])
        if rate=='careful':provenance=dict(provenance,isolated_word_voice=dict(config,length_scale=scale))
        return dict(voice=provenance,assets=assets)
    rates={'normal':1,'slow':1.55,'careful':1.85}
    with ThreadPoolExecutor(max_workers=3) as pool:
        profiles=dict(zip(rates,pool.map(synthesize_rate,rates)))
    return dict(**profiles['normal'],speeds=profiles)
if __name__=='__main__':
    bundle=Path(sys.argv[1])
    data=render(json.loads((bundle/'sequences.json').read_text()),bundle/'media',*sys.argv[2:])
    (bundle/'audio.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
