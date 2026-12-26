"""Materialize frozen investigator-authored families and factorial probes."""
import itertools,json,random,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
def save(name,value):
    Path(name+'.json').write_text(json.dumps(value,ensure_ascii=False,indent=2))
op=json.loads(Path('opportunities.json').read_text())
def source(lemma,index):
    return next(r for r in op if r['lemma']==lemma)['hits'][index]
rows=[]
def row(f,s,q,a,variant,axes,image=None):
    ident=hashlib.sha256(repr((f,s,q,image,axes)).encode()).hexdigest()[:10]
    rows.append(dict(id=ident,family=f,s=s,q=q,a=a,variant=variant,axes=axes,image=image))
def control(f,s,q,a):
    row(f,s,q,a,'control',{})
sources={'leg':source('noha',0),'driver':source('auto',0),'factory':source('otvoriť',0),'visit':source('prísť',1)}
for alt,swap,order in itertools.product(range(2),repeat=3):
    names=['Boris','Milan'][::1-2*swap]
    facts=[names[0]+' mal uzáver tepny medzi kolenom a členkom',names[1]+' mal uzáver tepny medzi lakťom a zápästím']
    s=', kým '.join(facts[::1-2*order])+'.'
    q='U ktorého pacienta vykonal lekár urgentnú operáciu pre upchatie cievy v jednej z pacientových '+['nôh','rúk'][alt]+'?'
    s=s[:-1]+' a oboch museli okamžite operovať.'
    row('leg',s,q,['U Borisa.','U Milana.'][swap^alt],['source','contrast'][alt],dict(association=swap,order=order))
control('leg','Na prízemí je čakáreň a nad ňou ambulancia.','Kam pôjdeš po schodoch na vyšetrenie?','Do ambulancie.')
Path('pictures').mkdir(exist_ok=True)
for swap,order,color in itertools.product(range(2),repeat=3):
    img=Image.new('RGB',(540,195),'#f8f4e8'); d=ImageDraw.Draw(img)
    for i in range(2):
        x=15+265*(i^order); bus=i==1; shirt=['#b13b38','#2358a0'][i^swap]
        body=['#e6bb60','#8aa896'][color^i]
        if bus:
            d.rounded_rectangle((x,52,x+236,143),radius=9,fill=body,outline='#242833',width=3)
            for j in range(5):d.rectangle((x+8+j*44,59,x+43+j*44,97),fill='#dbeaf1')
        else:
            d.polygon([(x,117),(x+18,105),(x+54,70),(x+133,70),(x+172,104),(x+197,113),(x+197,142),(x,142)],fill=body,outline='#252b32')
            d.polygon([(x+29,104),(x+58,75),(x+127,75),(x+155,104)],fill='#dbeaf1')
        dx=x+(22 if bus else 64);dy=83 if bus else 88
        d.ellipse((dx-6,dy-10,dx+6,dy+2),fill='#99674c');d.rectangle((dx-9,dy+3,dx+9,dy+13),fill=shirt)
        for off in [30,205 if bus else 160]:d.ellipse((x+off-13,129,x+off+13,155),fill='#323540')
    pic=f'pictures/v{swap}{order}{color}.png';img.save(pic)
    for alt in range(2):
        q='Ktorý muž bol zatknutý za riadenie '+['auta','autobusu'][alt]+' pod vplyvom alkoholu?'
        row('driver','Oboch vodičov policajti po dychovej skúške odviedli v putách.',q,['Ten v červenom.','Ten v modrom.'][swap^alt],['source','contrast'][alt],dict(association=swap,position=order,paint=color),pic)
control('driver','Hliadka vyrazila hneď po zotmení.','Bolo vtedy ešte poludnie?','Nie.')
for f,word,alt,q,a,b in [
 ('factory','otvorili','zatvorili','Znamenalo to začiatok alebo koniec jej prevádzky?','Začiatok.','Koniec.'),
 ('visit','Prišli','Odišli','Keď to tí ľudia urobili, bolo ich na tom mieste viac alebo menej než tesne predtým?','Viac.','Menej.')]:
    s=sources[f]['text']
    for i in range(2):row(f,s if not i else s.replace(word,alt),q,[a,b][i],['source','contrast'][i],{})
control('factory','Učeň odniesol náradie do skladu.','Kde ho teraz máme hľadať?','V sklade.')
control('visit','V delegácii boli dvaja lekári a jedna učiteľka.','Koľko osôb tam bolo spolu?','Tri.')
save('sources',sources);save('keys',rows)
blind=[{k:r[k] for k in ('id','s','q','image')} for r in rows]
random.Random(702).shuffle(blind);save('blind',blind)
