"""Original text-free stage tableaux. Two matched alternatives for each visual test."""
from PIL import Image,ImageDraw
from pathlib import Path
out=Path('scenes');out.mkdir(exist_ok=True)
def person(d,x,y,dress,shoes):
    d.ellipse((x-12,y-100,x+12,y-76),fill='#aa704f')
    d.line((x-1,y-73,x-20,y-40),fill='#aa704f',width=7)
    d.line((x+1,y-73,x+20,y-40),fill='#aa704f',width=7)
    d.polygon([(x-8,y-76),(x+8,y-76),(x+18,y-34),(x-18,y-34)],fill=dress)
    for a in [-8,8]:
        d.line((x+a,y-33,x+a,y),fill='#ae7658',width=6)
        d.rounded_rectangle((x+a-4,y-3,x+a+7,y+3),radius=2,fill='#222835' if shoes else '#ae7658')
for n in range(2):
    im=Image.new('RGB',(410,200),'#fbf5e9');d=ImageDraw.Draw(im)
    d.rectangle((30,20,380,168),outline='#726255',width=3);d.rectangle((30,159,380,169),fill='#ba9269')
    person(d,196,154,'#b84041',n==0)
    if n:person(d,305,154,'#507985',True)
    im.save(out/f'room{n}.png')
