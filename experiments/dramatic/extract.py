from pathlib import Path
import json,re,collections
forms={'dať':'dám dáš daj dajte','ísť':'idem ideš choď choďte','čakať':'čakám čakáš čakaj','ruka':'ruka ruky ruke ruku rukou rúk rukám rukách rukami','dom':'dom domu dome domov','dobrý':'dobrý dobrá dobré','sám':'sám sama sami','už':'už','ešte':'ešte','pod':'pod'}
lex={v:w for w,vs in forms.items() for v in vs.split()}
hits=[];seen=collections.Counter()
def register(src,pg,who,txt):
 txt=re.sub(r'\([^()]*\)',' ',txt);txt=' '.join(txt.split())
 for sentence in re.split(r'(?<=[.!?])\s+',txt):
    if not re.search(r'[.!?]$',sentence) or len(sentence)>380:continue
    for w in sorted(set(re.findall(r'\w+',sentence.lower()))&lex.keys()):
        seen[src,w]+=1
        if seen[src,w]<=6:hits.append(dict(id=len(hits),source=src,page=pg,speaker=who,text=sentence,form=w,lemma=lex[w]))
pages=Path('/tmp/drama-artur.txt').read_text().split('\f')
for page in pages[1:]:
 f=re.search(r'ARTÚR\s+20\d\d(?:\s*[–-]\s*20\d\d)?\s+([^\n]+)',page)
 if not f:continue
 src=f[1].strip();pg=page.strip().splitlines()[-1].strip()
 if not pg.isdigit():continue
 chunk=page[:f.start()];turn=None
 for line in chunk.splitlines()+['']:
    m=re.match(r'^([A-ZÁÄČĎÉÍĽĹŇÓÔŔŠŤÚÝŽ][A-ZÁÄČĎÉÍĽĹŇÓÔŔŠŤÚÝŽ ]{1,33})\s+(?=[(A-ZÁÄČĎÉÍĽĹŇÓÔŔŠŤÚÝŽ.])(.+)',line)
    if turn and (m or not line.strip()):
        if not re.search(r'spiev|pieseň|refrén|trojhlas',turn[1],re.I):register(src,pg,*turn)
        turn=None
    if m:turn=[m[1],m[2]]
    elif turn and line.startswith(' '):turn[1]+=' '+line.strip()
lines=Path('/tmp/drama-reader.txt').read_text().split('\n')
for i,line in enumerate(lines):
 if not (4211<=i+1<=4329):continue
 m=re.match(r'^\s*(Miluša|Orieška|Grófka|Suchay|Capková)(?: \([^:]+\))?: (.*)',line)
 if not m:continue
 txt=m[2];j=i+1
 while j<len(lines) and re.match(r'^ {12,}\S',lines[j]):
    txt=txt[:-1]+lines[j].strip() if txt.endswith('-') else txt+' '+lines[j].strip();j+=1
 if 'Spievanky' not in txt:register('Ján Palárik – Dobrodružstvo pri obžinkoch',102 if i<4243 else 103 if i<4291 else 104,m[1],txt)
register('J. G. Tajovský – Ženský zákon',110,'Anička','Jaj, už osem hodín, a ešte nejde. Ide, už ide Miško!')
Path('candidates.json').write_text(json.dumps(hits,ensure_ascii=False,indent=2));Path('coverage.json').write_text(json.dumps({w:dict(lemma=k,hits=sum(v for (s,f),v in seen.items() if f==w)) for w,k in lex.items()},ensure_ascii=False,indent=2))
for x in hits:print(x['id'],x['page'],x['form'],x['text'][:105])
