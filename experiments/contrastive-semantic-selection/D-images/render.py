"""Run with python3 and Pillow. All coordinates are local to these drawings."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent
BLUE, RED, INK = '#3285c0', '#cd5748', '#263648'

def spirit(d, x, color):
    d.ellipse((x-25,96,x+25,148),fill=color)
    d.polygon([(x-25,123),(x+25,123),(x+25,163),(x+12,155),(x,164),(x-13,155),(x-25,164)], fill=color)
    for dx in (-10,10):
        d.ellipse((x+dx-3,115,x+dx+3,123),fill=INK)

def house(d, colors):
    d.rectangle((40,81,209,192), fill='#fff3da',outline=INK,width=4)
    d.polygon([(24,82),(125,15),(226,82)],fill='#875948')
    d.rectangle((282,150,294,193),fill='#846646')
    d.ellipse((250,66,325,151),fill='#98b87b')
    for x,c in zip((135,355),colors):
        spirit(d,x,c)

def planets(d, colors):
    d.ellipse((81,42,267,170),outline=INK,width=3)
    d.polygon([(162,35),(178,42),(162,50)],fill=INK)
    d.line((203,103,337,103),fill=INK,width=3)
    d.polygon([(337,96),(350,103),(337,110)],fill=INK)
    d.ellipse((149,81,193,125),fill='#edb539')
    for x,c in zip((81,306),colors):
        d.ellipse((x-15,88,x+15,118),fill=c,outline=INK,width=2)

def bees(d, colors):
    for x,c in zip((105,300),colors):
        d.rounded_rectangle((x-57,98,x+57,186),radius=28,fill=c,outline=INK,width=3)
        d.ellipse((x-12,149,x+12,177),fill=INK)
    for x,y in ((44,72),(102,52),(156,75),(69,118),(154,130)):
        d.ellipse((x-4,y-12,x+6,y),fill='#cce9f1',outline=INK)
        d.ellipse((x-10,y-4,x+10,y+7),fill='#efb639',outline=INK)
        d.line((x,y-3,x,y+6),fill=INK,width=3)

for name,draw in [('spirits',house),('orbits',planets),('hives',bees)]:
    for index,colors in enumerate(((BLUE,RED),(RED,BLUE))):
        im = Image.new('RGB',(410,210),'#faf8f1')
        draw(ImageDraw.Draw(im),colors)
        im.save(OUT / f'{name}-{index}.png')

def person(d,x,y):
    d.ellipse((x-8,y-26,x+8,y-10),fill=INK)
    d.polygon([(x,y-10),(x-14,y+19),(x+14,y+19)],fill=INK)
    for dx in (-6,6):
        d.line((x+dx,y+17,x+dx,y+30),fill=INK,width=3)

for swap in (0,1):
    im = Image.new('RGB',(410,210),'#faf8f1')
    d = ImageDraw.Draw(im)
    for i in (0,1):
        x = 205*i
        color = (BLUE,RED)[i ^ swap]
        d.rectangle((x+10,35,x+197,184),outline=INK,width=3)
        d.rectangle((x+110,38,x+193,181),fill=color)
        d.line((x+110,38,x+110,93),fill=INK,width=5)
        d.line((x+110,146,x+110,181),fill=INK,width=5)
        person(d,x+(114 if i==0 else 47),122)
        if i==0:
            d.line((x+48,120,x+85,120),fill=INK,width=3)
            d.polygon([(x+83,114),(x+94,120),(x+83,126)],fill=INK)
        else:
            for px in (x+57,x+154):
                d.arc((px-4,94,px+9,113),65,290,fill=INK,width=4)
            for px in range(x+71,x+148,9):
                d.line((px,103,px+4,103),fill=INK,width=2)
    im.save(OUT / f'apartments-{swap}.png')
