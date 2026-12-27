"""Draw a reversible two-frame coat action and counterbalanced physical layers."""
from pathlib import Path
from PIL import Image, ImageDraw
import hashlib
def scene(kind,order=0,palette=0):
    im=Image.new('RGB',(480,180),'#faf7eb');d=ImageDraw.Draw(im)
    for n in range(2):
        x=30+n*252
        on=(n^order)==1
        d.rounded_rectangle((x-12,10,x+159,168),8,outline='#899293',width=2)
        if kind=='coat':
            d.line((x+123,48,x+123,136),fill='#75583c',width=4)
            d.line((x+104,50,x+142,50),fill='#75583c',width=4)
            d.ellipse((x+28,27,x+53,54),fill='#ac795c')
            d.line((x+32,104,x+26,149),fill='#35414e',width=9);d.line((x+45,104,x+55,149),fill='#35414e',width=9)
            d.polygon([(x+22,56),(x+53,56),(x+62,83),(x+55,86),(x+48,70),(x+50,108),(x+26,108),(x+29,70),(x+16,89),(x+10,85)],fill='#779ca3')
            cx=x+(38 if on else 123);cy=54
            d.polygon([(cx-12,cy),(cx+12,cy),(cx+27,cy+32),(cx+18,cy+36),(cx+12,cy+22),(cx+16,cy+63),(cx-16,cy+63),(cx-12,cy+22),(cx-18,cy+36),(cx-27,cy+32)],fill=['#b44e32','#9656a0'][palette])
            d.line((cx,cy+4,cx,cy+62),fill='#efe4c8',width=2)
        else:
            d.rectangle((x,82,x+140,97),fill='#777b7d')
            y=128 if on else 48
            d.ellipse((x+53,y-9,x+71,y+9),fill=['#8e5a93','#247091'][palette])
    if kind=='coat':
        d.line((208,83,256,83),fill='#283b44',width=4);d.polygon([(258,83),(245,76),(245,90)],fill='#283b44')
    return im
def save_image(im,folder):
    from io import BytesIO
    buf=BytesIO();im.save(buf,format='PNG');data=buf.getvalue()
    name=hashlib.sha256(data).hexdigest()[:20]+'.png'
    (folder/name).write_bytes(data);return name
if __name__=='__main__':
    import sys
    out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
    for k in ('coat','layers'):
        for order in range(2):
            for pal in range(2):print(k,order,pal,save_image(scene(k,order,pal),out))
