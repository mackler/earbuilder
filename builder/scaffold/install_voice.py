"""Attach cached normal-speed recordings to a local demo deck, without changing its proposals."""
import copy
import json
from pathlib import Path
from scaffold.package import finish, full_audio, lessons_of
from scaffold.synthesize import collect

ROOT=Path(__file__).resolve().parents[1]
SPEED_MODES=[('normal','normal'),('slow','slow'),('careful','words')]

def regulus_full(plans,media,audio,assets,pause=3):
    """Each item's baseline complete-exercise file mapped to its file assembled from assets, as the deck builds both."""
    from scaffold.package import validate
    full={}
    for plan in plans:
        trial=copy.deepcopy(plan);validate(trial)
        full_audio([trial],media,audio,pause)
        old=[e['full'] for g in trial['groups'] for e in g['items']]
        full_audio([trial],media,dict(assets=assets),pause)
        full.update(zip(old,[e['full'] for g in trial['groups'] for e in g['items']],strict=True))
    return full

def merged_voice(previous,label,paths,speeds,full):
    """A voice entry whose new paths, assets and full files extend the previous entry's, which are all kept."""
    previous=previous or {}
    kept=previous.get('speeds',{})
    return dict(label=label,paths=list(dict.fromkeys([*previous.get('paths',[]),*paths])),
                speeds={s:dict(kept.get(s,{}),assets={**kept.get(s,{}).get('assets',{}),**speeds[s]['assets']}) for s in speeds},
                full={**previous.get('full',{}),**full})

def install(deck,manifest,voice_id='sk_a',label='Regulus · Slovak male (preview)',folder='regulus'):
    def read(name):return json.loads((deck/name).read_text())
    audio=read('audio.json');plans=read('sequences.json')
    records=json.loads(manifest.read_text())['records'].values()
    speeds={}
    for speed,mode in SPEED_MODES:
        assets={r['text']:folder+'/'+r['file'] for r in records
                if r['config']['mode']==mode and r['config']['voice']==voice_id}
        speeds[speed]=dict(assets=assets)
        for file in assets.values():
            if not (deck/'media'/file).is_file():raise FileNotFoundError(file)
    available=[p['name'] for p in plans if all(text in speeds['normal']['assets'] for text in collect([p]))]
    if not available:raise ValueError('No complete normal-speed listening path for this voice')
    # Use the same check, timing and segment assembler as the baseline deck.
    full=regulus_full([p for p in plans if p['name'] in available],deck/'media',audio,speeds['normal']['assets'])
    voices=audio.setdefault('voices',{})
    voices[voice_id]=merged_voice(voices.get(voice_id),label,available,speeds,full)
    finish(plans,deck,audio,3,read('reviews.json'),lessons_of(deck/'bundle.js'))
    (deck/'audio.json').write_text(json.dumps(audio,ensure_ascii=False,indent=2))
if __name__=='__main__':install(ROOT/'demo/listening-paths',ROOT/'demo/speech-comparison/recordings.json')
