"""Create two revisioned requests via the real CLI. No recorded verdicts are replayed."""
import json,os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
store=Path(sys.argv[1]).resolve();work=Path(sys.argv[2]).resolve();work.mkdir(parents=True,exist_ok=True)
app=[str(root/'builder/vocab'),'--home',str(store)]
def run(*args):return json.loads(subprocess.check_output(app+list(map(str,args)),text=True))
def save(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2))
research=root/'experiments/strategy-discovery'
old=json.loads((research/'keys.json').read_text());sources=json.loads((research/'sources.json').read_text())
def exercise(i,s,q,a,pic='',mentions=()):
    return dict(id=i,statement=s,question=q,answer=a,alternatives=[],picture=pic,
                mentions=[dict(mention=m,answer=v) for m,v in mentions])
for family,word,form,tag,sense,alt,strategy in [
 ('leg','noha','nôh','SSfp2','dolná končatina človeka','rúk','S1'),
 ('driver','auto','auta','SSns2','osobné motorové vozidlo','autobusu','S2')]:
    source=sources[family]
    run('inventory',word,os.environ.get('VOCAB_MORPH','/tmp/vocab-ma.xz'))
    ids=run('retrieve',os.environ.get('VOCAB_UD','/tmp/strategy-dev.conllu'),'UD Slovak-SNK r2.15 dev',
            'CC BY-SA 4.0; Gajdošová, Šimková et al.; UD conversion Daniel Zeman',word,form)
    request=run('request',word,form,sense,'NOUN',tag)
    src=next(i for i in ids if request['sources'][i]['locator']==source['source'])
    pairs=[];pictures={}
    for original in [r for r in old if r['family']==family and r['variant']=='source']:
        axes=original['axes']
        variant=next(r for r in old if r['family']==family and r['variant']=='contrast' and r['axes']==axes)
        pic='';mentions=[]
        if family=='leg':
            first,last=original['s'].split(', kým ')
            s='Lekár oboch pacientov hneď operoval: '+first+', kým '+last.split(' a oboch')[0]+'.'
            mentions=[('Boris','U Borisa.'),('Milan','U Milana.')]
        else:
            img=original['image']
            if img not in pictures:pictures[img]=run('picture',research/img)
            pic=pictures[img];s='Oboch vodičov polícia prichytila opitých za volantom a na mieste ich zadržala.'
        pairs.append(dict(original=exercise(original['id'],s,original['q'],original['a'],pic,mentions),
                          variant=exercise(variant['id'],s,variant['q'],variant['a'],pic,mentions),
                          axes=[dict(axis=k,value=str(v)) for k,v in axes.items()]))
    if family=='leg':
        controls=[dict(exercise=exercise('waiting','Boris čakal na chodbe, kým Milan sedel v čakárni na prízemí.',
                'U koho zistila sestra teplotu, ak merala iba v čakárni?','U Milana.',mentions=mentions),
                purpose='Same patients and answer style; first name predicts the wrong patient.')]
    else:
        controls=[dict(exercise=exercise('shirt','Obaja muži dnes nastúpili do práce v rovnakom čase.',
                'Majú obaja muži košeľu rovnakej farby?','Nie.',pairs[0]['original']['picture']),
                purpose='Same image, a new question and answer; fixed image or a shirt-colour response fails.')]
    p=dict(version='1',request=request['id'],generator='authoring-agent-demo-v1',strategy=strategy,competence='Lexical',justification='',
           families=[dict(source=src,placement='Question',alternative=alt,distinction=sense,
                          derivation='Interrogative selects a participant while retaining the published predicate and target complement.',
                          modality='Picture' if pictures else 'Audio',pairs=pairs)],controls=controls)
    outfile=work/(family+'.json');save(outfile,p)
    # Preserve an intentionally defective first proposal to exercise diagnosis and repair.
    broken=json.loads(json.dumps(p));pair=broken['families'][0]['pairs'][0]
    pair['variant']['answer']=pair['original']['answer']
    invalid=work/(family+'-invalid.json');save(invalid,broken)
    assert run('submit',invalid)['status']=='invalid'
    rev=run('submit',outfile);assert rev['status']=='draft',rev['diagnostics']
    run('freeze',rev['id']);run('blind',rev['id'],work/(family+'-blind'))
    (work/(family+'.revision')).write_text(rev['id'])
    print(family,rev['id'],flush=True)
