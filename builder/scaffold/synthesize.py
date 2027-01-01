"""Batch independent utterances through the existing Piper adapter. Content-keyed audio cache."""
import hashlib,json,subprocess,tempfile,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if not __package__:sys.path.append(str(ROOT))  # run as a script or as `synthesize`: main imports scaffold.locking
def collect(plans):
    words=set()
    for p in plans:
        for step in p['steps']:words.update([step['text'],step['contrast']])
        for group in p['groups']:
            for task in group.get('tasks',[]):words.update(task['phrases'])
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
    careful=Path(__file__).with_name('careful_speech.py')
    isolated=dict(config,length_scale=1.55)
    connected=dict(isolated,adapter=digest(careful),method='aligned connected utterance')
    boundaries=Path(__file__).with_name('piper_boundaries.py')
    separated=dict(isolated,adapter=digest(boundaries),method='in-model phrase boundaries')
    def profile(provenance):
        assets={}
        for text in phrases:
            settings=isolated if provenance!=config and len(text.split())==1 else provenance
            assets[text]=hashlib.sha256(json.dumps([text,settings],sort_keys=True).encode()).hexdigest()[:24]+'.mp3'
        return dict(voice=provenance,assets=assets)
    profiles={name:profile(settings) for name,settings in
              [('normal',config),('slow',connected),('careful',separated)]}
    for name in ('slow','careful'):profiles[name]['voice']=dict(profiles[name]['voice'],isolated_word_voice=isolated)
    def batch(engine,scale,names,selected):
        missing=[text for text in selected if any(not (out/profiles[n]['assets'][text]).is_file() for n in names)]
        if not missing:return
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            subprocess.run([python,str(engine),'-m',voice,'--length-scale',str(scale),'-d',tmp],
                           input='\n'.join(missing)+'\n',text=True,check=True)
            def encode(job):
                index,text,name=job
                stem=f'{index}-{name}' if engine==careful else str(index)
                target=out/profiles[name]['assets'][text]
                path=Path(tmp)/target.name
                subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(Path(tmp)/(stem+'.wav')),
                                '-codec:a','libmp3lame','-threads','1','-q:a','4',str(path)],check=True)
                path.replace(target)
            with ThreadPoolExecutor(max_workers=3) as workers:
                list(workers.map(encode,[(i,t,n) for i,t in enumerate(missing) for n in names]))
    batch(adapter,1,['normal'],phrases)
    batch(adapter,1.55,['slow'],[s for s in phrases if len(s.split())==1])
    multi=[s for s in phrases if len(s.split())>1]
    batch(careful,1.55,['slow'],multi)
    batch(boundaries,1.55,['careful'],multi)
    return dict(**profiles['normal'],speeds=profiles)
def main(argv):
    """`synthesize.py DECK PYTHON VOICE`: render DECK's texts with Piper and rewrite its audio.json, under the deck lock."""
    from scaffold.locking import deck_lock
    bundle=Path(argv[0])
    with deck_lock(bundle):
        data=render(json.loads((bundle/'sequences.json').read_text()),bundle/'media',*argv[1:])
        (bundle/'audio.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
if __name__=='__main__':
    main(sys.argv[1:])
