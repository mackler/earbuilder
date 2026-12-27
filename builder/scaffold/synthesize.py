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
    def synthesize_rate(scale):
        provenance=dict(config,length_scale=scale)
        assets={s:hashlib.sha256(json.dumps([s,provenance],sort_keys=True).encode()).hexdigest()[:24]+'.mp3' for s in phrases}
        missing=[s for s,name in assets.items() if not (out/name).is_file()]
        if missing:
            with tempfile.TemporaryDirectory(dir=out) as tmp:
                subprocess.run([python,str(adapter),'-m',voice,'--length-scale',str(scale),'-d',tmp],
                               input='\n'.join(missing)+'\n',text=True,check=True)
                for i,s in enumerate(missing):
                    path=Path(tmp)/assets[s]
                    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(Path(tmp)/f'{i}.wav'),
                                    '-codec:a','libmp3lame','-threads','1','-q:a','4',str(path)],check=True)
                    path.replace(out/assets[s])
        return dict(voice=provenance,assets=assets)
    rates={'normal':1,'slow':1.55,'fast':0.82}
    with ThreadPoolExecutor(max_workers=3) as pool:
        profiles=dict(zip(rates,pool.map(synthesize_rate,rates.values())))
    return dict(**profiles['normal'],speeds=profiles)
if __name__=='__main__':
    bundle=Path(sys.argv[1])
    data=render(json.loads((bundle/'sequences.json').read_text()),bundle/'media',*sys.argv[2:])
    (bundle/'audio.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
