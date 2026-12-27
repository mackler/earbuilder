"""Authored sequence proposals. Positions in a pair are independent of its key."""
import json
from pathlib import Path
from tasks import ACTION, COMPARE, CONFIRM, PROPERTY
from preparation import MEANINGS, OTHER_STATEMENTS
from scenes import scene,save_image
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'demo/listening-paths'
ED='UD Slovak-SNK r2.15, Gajdošová, Šimková et al., converted by Daniel Zeman; CC BY-SA 4.0'
def source(locator,text,edition=ED):return dict(locator=locator,text=text,edition=edition)
coat=source('train rozpravky:aladin46:aladin46-p12s2','“ Stále by ti hovorili, kam máš ísť a čo si máš obliecť.“')
dust=source('dev wikipedia:cernobyl009:cernobyl009-p6s3','Podľa triezvych odhadov sa pod železobetónovým obalom nachádzajú najmenej 4 tony rádioaktívneho prachu.')
plant=source('dev wikipedia:wiki1599:wiki1599-p1s3','Jeho rodina sa v roku 1880 presťahovala do Mníchova, kde jeho otec a jeho strýko otvorili vlastnú továreň.')
coat_new=source('6366542','Nemám ani poňatia, čo si mám obliecť.','Tatoeba, felvideki, Slovak detailed export, CC BY 2.0 FR')
water=source('train mojaprvalaska:laa078:laska078-p5s2','Dvakrát sa mi pod vodou omotal okolo krku a prehodil sa na chrbát.')
def create(name,form,other,meaning,contrast_meaning,anchor,short,steps,kind,transfer=None):
    pictures=[[save_image(scene(kind,k,p),OUT/'media') for k in range(2)] for p in range(2)] if kind else []
    prep=pictures[0] if pictures else []
    if kind=='layers':
        plate=scene(kind,0,0)
        prep=[save_image(plate.crop(box),OUT/'media') for box in [(266,4,465,176),(8,4,207,176)]]
    def swap(s):return s.replace(form,other)
    stages=[]
    for (text,note),(translation,foil_translation) in zip(steps,MEANINGS[kind],strict=True):
        stages.append(dict(text=text,contrast=swap(text),derivation=note,meaning=translation,contrastMeaning=foil_translation))
    def group(stage,s,src):
        if kind=='coat':
            q='Robí to človek na obrázku?'
            questions=[q,q]
        elif kind=='layers':
            q='Ktorý obrázok tomu zodpovedá?'
            questions=[q,q]
        else:questions=(['Je reč skôr o začiatku prevádzky?','Je reč skôr o ukončení prevádzky?'] if stage=='short' else ['Začala tým továreň fungovať?','Prestala tým továreň fungovať?'])
        pairs=[]
        for context in range(4 if kind=='coat' else 2):
            k=context%2
            pic=pictures[context//2 if kind=='coat' else int(stage!='short')][k] if pictures else ''
            if kind=='layers':answers=['Pravý.','Ľavý.'][::1-2*k]
            else:answers=['Áno.','Nie.'][::1-2*k]
            pairs.append(dict(statement=s,variant=swap(s),question=questions[k],answers=answers,image=pic,context=str(context)))
        control={'coat':['Pozri sa na kabát.','Je kabát červený?','Áno.'],
                 'layers':['Na obrázkoch vidíš dve dosky.','Majú rovnakú farbu?','Áno.'],
                 None:['Bratia pracovali spolu.','Pracoval každý sám?','Nie.']}[kind]
        chunks={'coat':[('človek','a person'),('na obrázku','in the picture'),(questions[0],'Is the person in the picture doing that?')],
                'layers':[('Ktorý obrázok?','Which picture?'),(questions[0],'Which picture matches that?')],
                None:[(questions[0],'Is this more about starting operations?' if stage=='short' else 'Did the factory start operating as a result?'),
                      (questions[1],'Is this more about ending operations?' if stage=='short' else 'Did the factory stop operating as a result?')]}[kind]
        direction={'coat':'Listen for what the person is supposed to do with clothing. Read the pictures from left to right. Does the change match that clothing action?',
                   'layers':'Match position only. The dot stands for the thing being located, and the board stands for the casing or water surface.',
                   None:''}[kind]
        control_purpose={'coat':'Target-free colour judgment across coat directions and colours.',
                         'layers':'Target-free board-property check; the constant colour is a shortcut.',
                         None:'Contextual work-participant contrast: spolu entails they did not work individually. Tests listening beyond opening/closing; both answers occur elsewhere. A separate situation, with no inference that the brothers are the published relatives.'}[kind]
        return dict(controlPurpose=control_purpose,direction=direction,questionPreparation=[dict(text=t,meaning=m) for t,m in chunks],
                    tasks={'coat':[ACTION,PROPERTY],'layers':[COMPARE],None:[CONFIRM]}[kind],
                    otherControls=[dict(statement=control[0],question=control[1],answer=('Nie.' if palette else 'Áno.'),image=pictures[palette][order])
                                   for palette,order in [(0,1),(1,0),(1,1)]] if kind=='coat' else [],
                    level=stage,source=src,derivation='Short teaching adaptation' if stage=='short' else 'Published wording; surrounding quotation marks normalized for speech.',
                    estimates=dict(clauseStructure='embedded or coordinated' if stage=='authentic' else 'short clause or immediate relation',
                        competingFacts=2,grammar='preserve source construction' if stage!='short' else 'simplified supporting language',
                        vocabularyFamiliarity='unknown until learner reports',memory='retain a clause while interpreting the question',
                        inference='institutional consequence' if not kind else 'map spoken distinction to scene'),
                    pairs=pairs,control=dict(statement=control[0],question=control[1],answer=control[2],image=pairs[0]['image']))
    groups=[group('short',short,anchor),group('authentic',steps[-1][0],anchor)]
    if transfer:groups.append(group('transfer',transfer['text'],transfer))
    meanings=dict(OTHER_STATEMENTS)
    for step in stages:
        meanings.update({step['text']:step['meaning'],step['contrast']:step['contrastMeaning']})
    statements={g['control']['statement'] for g in groups}
    statements.update(pair[k] for g in groups for pair in g['pairs'] for k in ('statement','variant'))
    return dict(statementMeanings={text:meanings[text] for text in sorted(statements)},version=1,name=name,form=form,contrast=other,meaning=meaning,contrastMeaning=contrast_meaning,source=anchor,
                visual=kind or 'none',pictures=pictures,prepPictures=prep,steps=stages,groups=groups)
plans=[
create('Getting dressed','obliecť','vyzliecť','put on (clothing)','take off (clothing)',coat,'Máš si obliecť kabát.',[
 ('obliecť','Isolated sound; garment understood.'),('obliecť si','Add the reflexive pronoun.'),('čo si obliecť','Introduce the choice of garment.'),
 ('čo si máš obliecť','Embedded question extracted from source.'),('Hovorili by ti, čo si máš obliecť.','Introduce reported advice.'),('Stále by ti hovorili, čo si máš obliecť.','Restore the frequency adverb.'),('Stále by ti hovorili, kam ísť a čo si máš obliecť.','Coordinate the two choices.'),('Stále by ti hovorili, kam máš ísť a čo si máš obliecť.','Complete published speech, quotation delimiters removed.')],'coat',coat_new),
create('Relative position','pod','nad','under (static position)','above (static position)',dust,'Bodka je pod doskou.',[
 ('pod','Isolated preposition; hear the following phrase for the case frame.'),('pod obalom','Shortened instrumental complement.'),
 ('pod železobetónovým obalom','Source phrase with adjective restored.'),('Prach je pod železobetónovým obalom.','Add the located material and copula.'),
 ('Rádioaktívny prach sa nachádza pod železobetónovým obalom.','Name the material precisely and use the published predicate.'),
 ('Podľa odhadov sa pod železobetónovým obalom nachádza rádioaktívny prach.','Introduce the estimate and restore source word order.'),
 ('Podľa odhadov sa pod železobetónovým obalom nachádzajú tony rádioaktívneho prachu.','Introduce the unit and its genitive complement.'),
 ('Podľa odhadov sa pod železobetónovým obalom nachádzajú 4 tony rádioaktívneho prachu.','Add the amount.'),
 (dust['text'],'Restore the two qualifications of estimate and amount.')],'layers',water),
create('Starting operations','otvorili','zatvorili','they opened (started operating a business)','they closed (stopped operating a business)',plant,'Muži otvorili vlastnú továreň.',[
 ('otvorili','Sound of the past form; institutional sense requires the next phrase.'),('otvorili vlastnú továreň','Published predicate and its object.'),
 ('Otec a strýko otvorili vlastnú továreň.','Introduce both agents.'),
 ('Jeho otec a jeho strýko otvorili vlastnú továreň.','Identify whose relatives are meant.'),
 ('V Mníchove jeho otec a jeho strýko otvorili vlastnú továreň.','Add the location.'),
 ('Presťahovali sa do Mníchova, kde jeho otec a jeho strýko otvorili vlastnú továreň.','Introduce the move and link its destination to the factory.'),
 ('Jeho rodina sa presťahovala do Mníchova, kde jeho otec a jeho strýko otvorili vlastnú továreň.','Identify the moving family explicitly.'),
 (plant['text'],'Restore the date of the move.')],None)]
# The legacy reviewed groups remain reproducible inputs for older audio exports.
# The playable paths replace them with the following unscored picture practice.
for plan in plans:
    if plan['visual']=='coat':
        step=plan['steps'][3]
        plan['picturePractice']=dict(phrases=[step['text'],step['contrast']], images=plan['pictures'],
            question='Which sequence shows the named clothing action?', labels=['Putting the coat on','Taking the coat off'])
    elif plan['visual']=='layers':
        pair=plan['groups'][0]['pairs'][0]
        plan['picturePractice']=dict(phrases=[pair['statement'],pair['variant']], images=[plan['prepPictures']],
            question='Which picture matches the sentence?', labels=['Dot below the board','Dot above the board'])
for plan,lemma,other,pos,tag,grammar in zip(plans,
        ('obliecť','pod','otvoriť'),('vyzliecť','nad','zatvoriť'),
        ('VERB','ADP','VERB'),('VId+','Eu7','VLdpcm+'),
        ('Perfective infinitive','Static location with instrumental','Perfective past, third person plural, masculine animate'),strict=True):
    plan['vocabulary']=dict(lemma=lemma,form=plan['form'],sense=plan['meaning'],pos=pos,tag=tag,
                            grammar=grammar,contrastLemma=other,contrastForm=plan['contrast'])
(OUT/'sequences.json').write_text(json.dumps(plans,ensure_ascii=False,indent=2))
