"""Attach cached normal-speed recordings to a local demo deck, without changing its proposals."""
import copy
import json
from pathlib import Path
from scaffold.package import finish, full_audio
from scaffold.synthesize import collect

ROOT=Path(__file__).resolve().parents[1]
def install(deck,manifest,voice_id='sk_a',label='Regulus · Slovak male (preview)',folder='regulus'):
    def read(name):return json.loads((deck/name).read_text())
    audio=read('audio.json');plans=read('sequences.json')
    records=json.loads(manifest.read_text())['records'].values()
    speeds={}
    for speed,mode in [('normal','normal'),('slow','slow'),('careful','words')]:
        assets={r['text']:folder+'/'+r['file'] for r in records
                if r['config']['mode']==mode and r['config']['voice']==voice_id}
        speeds[speed]=dict(assets=assets)
        for file in assets.values():
            if not (deck/'media'/file).is_file():raise FileNotFoundError(file)
    available=[p['name'] for p in plans if all(text in speed['assets']
               for speed in speeds.values() for text in collect([p]))]
    if not available:raise ValueError('No complete listening path at all three speeds for this voice')
    assets=speeds['normal']['assets']
    # Use the same check, timing and segment assembler as the baseline deck.
    from scaffold.package import validate
    full={}
    for plan in plans:
        if plan['name'] not in available:continue
        trial=copy.deepcopy(plan);validate(trial)
        full_audio([trial],deck/'media',audio,3)
        old=[e['full'] for g in trial['groups'] for e in g['items']]
        full_audio([trial],deck/'media',dict(assets=assets),3)
        full.update(zip(old,[e['full'] for g in trial['groups'] for e in g['items']],strict=True))
    audio.setdefault('voices',{})[voice_id]=dict(label=label,paths=available,
                                                speeds=speeds,full=full)
    finish(plans,deck,audio,3,read('reviews.json'))
    (deck/'audio.json').write_text(json.dumps(audio,ensure_ascii=False,indent=2))
if __name__=='__main__':install(ROOT/'demo/listening-paths',ROOT/'demo/speech-comparison/recordings.json')
