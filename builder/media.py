"""Local deck export. Keep item mappings and assessment history in private storage."""
import hashlib,json,math,os,random,secrets,shutil,tempfile
from pathlib import Path
from interchange import ROOT,exercises
from sources import key
from scene_answers import FEEDBACK, scene_response
import sys
sys.path.insert(0,str(ROOT.parent/'experiments/feasibility'))
from render import render

def file_digest(path):
    with open(path,'rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def deck(args,state,home):
    if not math.isfinite(args.pause) or not .25<=args.pause<=60:raise ValueError('Pause must be 0.25–60 seconds')
    if len(set(args.revisions))!=len(args.revisions):raise ValueError('Duplicate group revision')
    out=Path(args.directory).resolve()
    if out.exists():raise ValueError('Select a new deck directory')
    out.parent.mkdir(parents=True,exist_ok=True)
    piper=shutil.which(args.piper)
    if not piper:raise ValueError('Missing Piper executable')
    signature=[file_digest(piper),file_digest(args.voice),file_digest(args.voice+'.json'),args.pause]
    rows=[]
    for ident in args.revisions:
        r=state['revisions'][ident]
        if r['status']!='reviewed':raise ValueError('Deck requires independent passing judgments for '+ident)
        rows.extend((ident,e) for e in exercises(r['proposal']))
    random.SystemRandom().shuffle(rows)
    deck_id=secrets.token_hex(10);mapping={};sections=[]
    cache=home/'audio';cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        build=Path(temp)/'deck';build.mkdir()
        for index,(revision,e) in enumerate(rows,1):
            alias=secrets.token_hex(10);filename=alias+'.mp3'
            text={field:e[field] for field in ('statement','question','answer')}
            cached=cache/(key([signature,text])+'.mp3')
            if not cached.exists():
                staged=cache/(alias+'.partial.mp3')
                try:
                    render(text,'1',str(staged),piper=(piper,args.voice),batch=True,pause=args.pause)
                    os.replace(staged,cached)
                finally:staged.unlink(missing_ok=True)
            shutil.copyfile(cached,build/filename);visual=''
            if e['picture']:
                picture=secrets.token_hex(10)+'.png'
                shutil.copyfile(home/(e['picture']+'.png'),build/picture)
                visual=scene_response(e,picture)
            mapping[alias]=dict(revision=revision,item=e['id'],number=index)
            sections.append(f'<section id="clip-{index}"><h2>{index}</h2>{visual}<audio controls preload="none" src="{filename}"></audio><p>Clip <code>{alias}</code></p></section>')
        (build/'index.html').write_text('<!doctype html><meta charset=utf-8><title>Slovak listening</title><style>body{max-width:48em;margin:auto;font:18px sans-serif}section{margin:2em 0}img{display:block;max-width:100%}</style><h1>Slovak listening</h1><p>Choose an answer when choices are shown. Otherwise answer aloud during the pause. Use the clip ID to record your response.</p>'+''.join(sections)+FEEDBACK)
        # The private mapping is recoverable if interrupted between publishing and the next state save.
        receipt=home/('deck-'+deck_id+'.json')
        receipt.write_text(json.dumps(mapping))
        build.rename(out)
    state['decks'][deck_id]=mapping
    return dict(deck=deck_id,directory=str(out),clips=len(rows),pause=args.pause)
