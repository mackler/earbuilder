"""Serialize frozen interactive generator responses; no model or service invoked on replay."""
import json,random,hashlib
from pathlib import Path
def load(n):return json.loads(Path(n+'.json').read_text())
def save(n,v):Path(n+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
packet=load('generation-packet');inventory=load('inventory')
# One generation response per selected source. Format: source suffix, context, question, replacement, keys.
proposals=[
('durovic06-002-p2s2',None,'Institutional supervision has no single-word spatial opposite with compatible scope in this sentence.'),
('laska005-p8s3','Ján ma prebral stisnutím dlane a Peter ma prebral potiahnutím za lakeť.','Kto ma chytil za ruku, aby som sa spamätala?','lakeť','Ján.','Peter.'),
('laska070-p6s1','Adam ma pri behu držal za dlaň a Boris ma pri behu držal tesne nad zápästím.','Kto ma chytil za ruku, keď sme bežali dolu kopcom až k svetlám?','predlaktie','Adam.','Boris.'),
('laska109-p1s1','Chris mi na privítanie potriasol dlaňou a pri odchode ma objal.','Kedy mi Chris stisol ruku?','rameno','Pri privítaní.','Pri odchode.'),
('bsnk131:.k.',None,'Anatomical idiom and offensive characterization are poor material for the listening goal.'),
('Psia_koza_132-p1s12','Môžem sa stretnúť so scenáristom a túžim sa stretnúť so spisovateľom.','S kým mám príležitosť byť prvý raz?','chcem','So scenáristom.','So spisovateľom.'),
('6366540','V Dolnej Vsi povodeň zatopila všetky ulice a Horná Ves zostala vysoko nad hladinou.','Ktoré mesto bolo pod vodou?','nad','Dolná Ves.','Horná Ves.'),
('12668839',None,'Source contains a riddle plus a second sentence. The riddle discloses the answer by background knowledge.'),
('12690800',None,'An alternative body part destroys the idiomatic construction.'),
('13085848',None,'Fixed expression pod zub and apparent spelling error; no compatible contrast.'),
('13085869',None,'Changing only the preposition destroys the food idiom.'),
('13659607','Lekár mi prikázal zostať doma a dovolil mi čítať.','Čo mám robiť ak som COVID 19 pozitívny?','smieš','Zostať doma.','Čítať.'),
('13911484',None,'Helping-hand idiom has no single-word body-part contrast licensed by its adjective.')]
rows=[]
def add(src,spec,mode,placement='Q'):
 r=dict(source=src,mode=mode,placement=placement)
 if spec[0] is None:r.update(status='abstain',reason=spec[1])
 else:r.update(status='candidate',s=spec[0],q=spec[1],alt=spec[2],a=spec[3],b=spec[4])
 rows.append(r)
for suffix,*spec in proposals:
 k,= [k for k in packet if k.endswith(suffix)];add(k,spec,'fixed')
# One bounded retrieval change per target, determined by the initial failure mode.
for id,query,s,q,alt,a,b in [
 ('9038292','seek published question containing a literal body part','Pri prechode cez cestu mi dovoľ zovrieť tvoju dlaň a pri výstupe mi dovoľ chytiť ťa pri ramene.','Môžem ťa držať za ruku?','rameno','Áno, pri prechode cez cestu.','Áno, pri výstupe.'),
 ('4739592','seek a verbatim question supporting obligation versus permission','Vedúca mi prikázala nechať balík v sklade, no dovolila mi nechať ho aj na recepcii.','Kam to mám položiť?','smiem','Do skladu.','Na recepciu.'),
 ('1044707','seek locative scene with exchangeable spatial relations','Most poskytoval úkryt rodine pri pilieroch aj chlapcom vysoko na kopci.','Kto sa skryl pod mostom?','nad','Rodina.','Chlapci.')]:
 r=next(r for r in inventory if r['source']=='Tatoeba' and r['id']==id);k='Tatoeba/'+id;packet[k]=r;add(k,[s,q,alt,a,b],'adaptive');rows[-1]['query']=query
add('Tatoeba/1044707',['Utečenci sa skryli pod mostom.','Kde ich hľadať vzhľadom na most?','nad','Nižšie než most.','Vyššie než most.'],'placement-control','S')
add('Tatoeba/1044707',['Rodina sa ukryla nižšie než vozovka na moste.','Ako opíšeš ich úkryt pomocou slova most?','nad','Utečenci sa skryli pod mostom.','Utečenci sa skryli nad mostom.'],'placement-control','answer')
save('responses',rows);save('sources-used',packet)
blind=[];key=[]
for i,r in enumerate(rows):
 if r['status']!='candidate':continue
 h=packet[r['source']];w=h['form'];p=r['placement'];s,q=r['s'],r['q'];x=q if p=='Q' else s if p=='S' else r['a']
 if x.count(w)!=1:raise ValueError(x)
 y=x.replace(w,r['alt'],1);sq=[(s,q),(s,y) if p=='Q' else (y,q) if p=='S' else (s,q)]
 ids=[]
 for j,(st,qu) in enumerate(sq):
    id=hashlib.sha256((st+qu).encode()).hexdigest()[:12];ids.append(id)
    if not any(a['id']==id for a in blind):blind.append(dict(id=id,s=st,q=qu))
 key.append(dict(family=i,ids=ids,source=h['text'],form=w,placement=p,keys=[r['a'],r['b']],alternative=y))
random.Random(261228).shuffle(blind);save('blind',blind);save('keys',key)
