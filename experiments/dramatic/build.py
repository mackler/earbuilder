from pathlib import Path
import json,random,hashlib
def load(n):return json.loads(Path(n+'.json').read_text())
def save(n,d):Path(n+'.json').write_text(json.dumps(d,ensure_ascii=False,indent=2))
C=load('candidates');families=[]
def family(anchor,p,kind,s,q,alt,a,b,control,why,look,pic=None,swap=None):
 c=C[anchor];x=s if p=='S' else q
 import re
 pat=r'(?<!\w)'+re.escape(c['form'])+r'(?!\w)';changed,n=re.subn(pat,alt,x,flags=re.I)
 assert n==1 and alt.isalpha()
 families.append(dict(id=len(families),anchor=anchor,placement=p,competency=kind,s=s,q=q,alt=alt,a=a,b=b,mutated=changed,control=control,reason=why,considered=look,image=pic,swap=swap))
family(21,'Q','lexical purpose versus physical limitation','Týmito šnúrkami upevníš stan aj pri silnom vetre, no okolo zväzku dreva ich neobtočíš, lebo nedočiahnu.','Na čo sú dobré?','prikrátke','Na upevnenie stanu.','Na obviazanie dreva.',
 ['Z výletu sme priniesli dve mokré bundy.','Kam ste ich zavesili, ak visia na vešiaku v chodbe?','Na vešiak v chodbe.'],'Kept the published elliptical question and supplied a plural referent, following the shoelace scene. Length limits one job; both jobs involve tying.',[20,21,7],swap=['Týmito šnúrkami obviažeš drevo, no ku kolíkom stanu nedočiahnu.','Na obviazanie dreva.','Na upevnenie stanu.'])
family(10,'S','morphological number','Haňka moja, idem sa rozlúčiť.','Oznamuje jej hovoriaci svoj vlastný plán iba za seba alebo aj za iných?','ideme','Iba za seba.','Aj za iných.',
 ['Po rozlúčke zostala v izbe len Haňka.','Koľko ľudí zostalo v izbe?','Jeden človek.'],'Subject is implicit; change only first-person number with same infinitive and addressee. This is a grammar claim.',[10,12])
family(10,'S','lexical commitment','Haňka moja, idem sa rozlúčiť.','Je hovoriaci ochotný povedať zbohom?','odmietam','Áno.','Nie.',
 ['Hosť nechal lístok na stole pri dverách.','Kde sa dá nájsť jeho odkaz?','Na stole pri dverách.'],'Contrast imminent action and explicit refusal with identical reflexive infinitive. Polarity is a diagnostic limitation.',[10,12])
family(30,'Q','lexical body part','Obaja hostia ma uistili o úplnej spokojnosti: starší mi pritom zovrel dlaň a mladší ma pevne chytil za vrchnú časť ramena pri krku.','Ktorý hosť mi ruku stískal a uisťoval ma, že je so mnou úplne spokojný?','plece','Starší hosť.','Mladší hosť.',
 ['Po návšteve zostali na stole dva poháre a jedna šálka.','Z čoho mohli dvaja hostia piť vodu naraz?','Z dvoch pohárov.'],'Preserve dative experiencer, imperfective squeeze and complement of assurance. The alternative anatomical term selects a different act. Abandoned octopus anatomy: background knowledge.',[8,9,22,27,30],swap=['Obaja hostia ma uistili o úplnej spokojnosti: mladší mi pritom zovrel dlaň a starší ma pevne chytil za vrchnú časť ramena pri krku.','Mladší hosť.','Starší hosť.'])
family(26,'Q','lexical destination','Obaja mi napísali, že sa tento týždeň vrátia: Ivan k rodine do svojho bytu v Košiciach a Oto z krátkej dovolenky opäť k nám do hotela na služobnú cestu.','Kto mi píše, že sa v týchto dňoch konečne domov navráti?','sem','Ivan.','Oto.',
 ['Dva kufre už čakajú pri výťahu.','Pri čom stojí batožina?','Pri výťahu.'],'Keep the embedded motion clause from the letter. Home and speaker location must be distinct. Domov here is a directional adverb and does not establish the nominal genitive plural of dom.',[26,27,28],swap=['Obaja mi napísali, že sa tento týždeň vrátia: Oto k rodine do svojho bytu v Košiciach a Ivan z krátkej dovolenky opäť k nám do hotela na služobnú cestu.','Oto.','Ivan.'])
family(24,'Q','lexical solitude versus barefoot','Moja dcéra má červené šaty.','Ha, moja dcéra sama tuná?','bosá','Áno.','Nie.',
 ['Pozri sa na postavu v červenom oblečení.','Má na sebe kabát?','Nie.'],'Father enters quietly in the play. Keep his exact question. Occupancy and footwear are unrelated visible properties. Change both between scenes. Historical tuná is a listening caveat.',[18,24],pic='scenes/room0.png',swap=['scenes/room1.png','Nie.','Áno.'])
family(1,'S','morphological number','Ak dobrú radu dáte, dám aj vlastné gate.','Koľko ľudí podľa použitého slovesa hovorí o sebe ako o darcovi?','dáme','Jeden.','Viacerí.',
 ['Hosť ponúkol susede košík jabĺk.','Aké ovocie jej ponúkol?','Jablká.'],'Conditional offer with hearer and giver separately marked. Singular referent of vlastné does not force either key.',[1,2,10])
family(15,'S','lexical time of arrival versus continued presence','Už som tu!','Oznamuje človek skôr svoj príchod alebo to, že zatiaľ neodišiel?','Ešte','Svoj príchod.','To, že zatiaľ neodišiel.',
 ['Pred divadlom sa stretli dvaja susedia.','Stretli sa v budove?','Nie, pred budovou.'],'Try courtroom entrance versus remaining. Verdict should consider that aspectual adverbs can require prior discourse.',[0,3,15,33,36,38])
family(36,'S','lexical temporal boundary','Jaj, už osem hodín, a ešte nejde.','Je už pri nej ten, na koho čaká?','teraz','Nie.','Nie.',
 ['V kuchyni odbilo osem hodín.','Koľkokrát udreli hodiny?','Osemkrát.'],'Deliberate failed search: time adverb mutation leaves the absent visitor absent; keep failure in denominator.',[36,37,38])
save('families',families)
items={};key=[];controls={}
def enter(s,q,img):
 i=hashlib.sha256(repr((s,q,img)).encode()).hexdigest()[:14];items[i]=dict(id=i,s=s,q=q,image=img);return i
for r in families:
 s,q,alt=r['s'],r['q'],r['mutated'];p=r['placement']
 pairs=[(s,q),(alt,q) if p=='S' else (s,alt)]
 ids=[enter(st,qu,r['image']) for st,qu in pairs]
 cs,cq,ca=r['control'];ci=enter(cs,cq,r['image'])
 kv=dict(id=r['id'],prompts=ids,keys=[r['a'],r['b']],source=C[r['anchor']],competency=r['competency'],control=[ci,ca])
 if r['swap']:
    st,sa,sb=r['swap'];im=st if r['image'] else None
    kv['swap']=[[enter(x if im else st,y,im) for x,y in pairs],[sa,sb]]
 key.append(kv)
vals=list(items.values());random.Random(613).shuffle(vals);save('blind',vals);save('key',key)
