from PIL import Image,ImageDraw
im=Image.new('RGB',(540,245),'#f4f3ed');d=ImageDraw.Draw(im)
for shift,roof,y in [(0,'#ad5343',135),(260,'#3d6696',58)]:
 for x in (30,101,172):
    left=shift+x;d.rectangle((left,y,left+42,y+48),fill='#dcc6a3',outline='#3e423e',width=2)
    d.polygon([(left-5,y),(left+21,y-21),(left+47,y)],fill=roof)
 d.rectangle((shift, y+50,shift+250,242),fill='#888064')
d.rectangle((0,157,250,210),fill='#68b7ce')
for x in range(8,235,29):d.arc((x,161,x+24,169),0,180,fill='#e0f5f8',width=2)
d.rectangle((260,200,530,213),fill='#68b7ce')
im.save('towns.png')
