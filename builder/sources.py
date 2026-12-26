"""Authorized local inputs. Keep raw lexical tags and published evidence separate."""
import json,lzma
import re
from pathlib import Path
from hashlib import sha256
def key(value):return sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:24]
def inventory(lemma,path):
    result={}
    prefix=(lemma+'\t').encode()
    with lzma.open(path,'rb') as stream:
        for line in stream:
            if line.startswith(prefix):
                _,form,tag=line.decode().rstrip('\n').split('\t')
                result.setdefault(form,[]).append(tag)
    return {f:sorted(set(tags)) for f,tags in result.items()}
KINDS=('dictionary','corpus','textbook','course','radio-play','stage-play','screenplay','literature','journalism')
def publish(state,kind,edition,locator,text,usage):
    if kind not in KINDS or not all(v.strip() for v in (edition,locator,text,usage)):
        raise ValueError("Published source requires an allowed kind, edition, locator, text and usage basis")
    r=dict(kind=kind,edition=edition,locator=locator,text=text,usage=usage)
    ident=key(r);state['sources'].setdefault(ident,r)
    return ident
def retrieve(state,path,edition,usage,lemma,form):
    hits=[]
    for block in Path(path).read_text().strip().split('\n\n'):
        lines=block.splitlines()
        tokens=[l.split('\t') for l in lines if not l.startswith('#')]
        matches=[t[:6] for t in tokens if len(t)>=6 and t[2]==lemma and t[1]==form]
        if matches:
            meta=dict(l[2:].split(' = ',1) for l in lines if l.startswith('# ') and ' = ' in l)
            ident=publish(state,'corpus',edition,meta['sent_id'],meta['text'],usage)
            state['sources'][ident]['tokens']=matches+[
                t for t in state['sources'][ident].get('tokens',[]) if t not in matches]
            hits.append(ident)
    return hits

def check_agreement(proposal,request,inventories):
    """Check fully known adjective inflections against the selected feature cell."""
    original=request['features']
    if request['pos']!='ADJ' or not re.fullmatch(r'A.[mifn][sp][1-7].*',original):
        return []
    errors=[]
    for family in proposal['families']:
        alt=family['alternative'].casefold()
        tags={tag for inventory in inventories.values() for form,raw in inventory['forms'].items()
              if form.casefold()==alt for tag in raw if tag.startswith('A')}
        if tags and all(tag[2:5]!=original[2:5] for tag in tags):
            errors.append(['F10',f'{alt} lacks selected adjective gender, number and case {original[2:5]} in the loaded inventory'])
    return errors

def senses(lemma,path):
    found=[]
    with Path(path).open() as stream:
        for line in stream:
            entry=json.loads(line)
            if entry.get('lang_code')!='sk' or entry.get('word')!=lemma:continue
            for sense in entry.get('senses',[]):
                found.append(dict(pos=entry['pos'],sense_id=sense.get('id'),glosses=sense.get('glosses',[]),
                    guides=[x['text'] for x in sense.get('examples',[]) if x.get('text')]))
    return found
