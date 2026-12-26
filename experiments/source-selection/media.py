"""Reuse the preceding local Slovak speech renderer and its pause/assembly settings."""
from pathlib import Path
import json
base=Path('../contrastive-semantic-selection/audio.py').read_text()
a=base.index('rng=random.Random');b=base.index('rng.shuffle',a)
selection="""rng=random.Random(261228);examples=[]
responses=read('responses')
for i in (1,6):
 r=responses[i];w=read('sources-used')[r['source']]['form']
 examples.extend([(i,'original',r['s'],r['q'],r['a'],None),(i,'contrast',r['s'],r['q'].replace(w,r['alt']),r['b'],None)])
s='V Dolnej Vsi majú všetky strechy červenú farbu a v Hornej Vsi modrú.'
examples.extend([('visual','original',s,'Ktoré mesto bolo pod vodou?','Dolná Ves.','towns.png'),('visual','contrast',s,'Ktoré mesto bolo nad vodou?','Horná Ves.','towns.png'),('control','unrelated','Po víchrici spočítali v každej obci domy.','Koľko domov vidíš v obci s modrými strechami?','Tri.','towns.png')])
"""
exec(compile(base[:a]+selection+base[b:],'shared-audio','exec'))
