"""Draft reply shape, mechanical gates and plan completion. All sentences are synthetic test fixtures."""
import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import drafting as d
from paradigm import Unit,paradigm
from web_sources import Sense,source_sentence

ROWS=(('písať','píše','VKesc+'),('písať','písal','VLesam+'),('písať','písal','VLesai+'),('písať','písala','VLesaf+'),
      ('písať','píšu','VKepc+'),('písať','nepíše','VKesc-'))
P=paradigm('písať',ROWS,())
PISE=Unit('píše',('VKesc+',));PISAL=Unit('písal',('VLesai+','VLesam+'))
TERMS='synthetic terms'
def sent(text,category='corpus',locator='syn',sense_id=None):
    return source_sentence(text,category,'manual' if category=='dictionary' else 'automated','synthetic edition '+category,locator,'2026-12-28',TERMS,sense_id)
MAMA=sent('Mama píše list.','dictionary','kssj4 písať 1/1','manual:písať:1')
PERO=sent('Pero dobre píše.','corpus','syn-pero')
PISALA=sent('Mama písala list.','corpus','syn-pisala')
OTEC=sent('Otec písal list.','dictionary','kssj4 písať 1/2','manual:písať:1')
SENSE=Sense('manual:písať:1','1','to put words on paper',('písať list',),(MAMA,OTEC))
CONTRAST={'číta':['VKesc+'],'čítal':['VLesai+','VLesam+'],'čítajú':['VKepc+']}

def step(text,contrast,derivation,meaning,contrast_meaning):
    return dict(text=text,contrast=contrast,derivation=derivation,meaning=meaning,contrastMeaning=contrast_meaning)
def pair(statement,variant,question,answers,context):
    return dict(statement=statement,variant=variant,question=question,answers=answers,image='',context=context)
def group(level,statement,variant):
    return dict(level=level,derivation='Short teaching adaptation' if level=='short' else 'Published wording',
                controlPurpose='General unrelated control: a different activity, answered by listening.',
                pairs=[pair(statement,variant,'Vzniká nový text?',['Áno.','Nie.'],'0'),
                       pair(statement,variant,'Je text už hotový?',['Nie.','Áno.'],'1')],
                control=dict(statement='Otec varí obed.',question='Varí otec obed?',answer='Áno.',image=''))
def sequence(form='píše',contrast='číta',final='Mama píše list.'):
    final_contrast=final.replace(form,contrast)
    return dict(name='write a letter',form=form,contrast=contrast,meaning='writes (puts words on paper)',
                contrastMeaning='reads',
                steps=[step(form,contrast,'The isolated form.','writes','reads'),
                       step(form+' list',contrast+' list','Add the object.','writes a letter','reads a letter'),
                       step(final,final_contrast,'Add the writer.','Mum writes a letter.','Mum reads a letter.')],
                groups=[group('short','Mama '+form+'.','Mama '+contrast+'.'),group('authentic',final,final_contrast)])
def verbatim(source=MAMA,set_aside=()):
    return dict(kind='verbatim',source_id=source.id,setAside=[dict(source_id=s.id,reason=r) for s,r in set_aside])
def modified(source=PISALA,closeness=1,edits=(('písala','píše','present tense of the same verb'),),set_aside=()):
    return dict(kind='modified',source_id=source.id,closeness=closeness,edits=[dict(zip(('from','to','reason'),e)) for e in edits],
                setAside=[dict(source_id=s.id,reason=r) for s,r in set_aside])
def draft(seq=None,basis=None,lemma='čítať'):
    return d.Draft(seq or sequence(),lemma,basis or verbatim())
def reply(seq=None,basis=None,**extra):
    value=dict(status='draft',sequence=seq or sequence(),contrastLemma='čítať',basis=basis or verbatim(),**extra)
    return 'Here is the draft.\n```json\n'+json.dumps(value,ensure_ascii=False)+'\n```\n'
POOL=(d.Candidate(MAMA,0),)

class DraftGates(unittest.TestCase):
    def test_valid_verbatim(self):
        dr=draft()
        self.assertEqual(d.gates(dr,PISE,POOL,P,CONTRAST),())
        plan,errors=d.validated(d.to_plan(dr,P,PISE,SENSE,POOL))
        self.assertEqual(errors,())
        for g in plan['groups']:
            self.assertTrue(g['items'])
            self.assertIn('control',[i['id'] for i in g['items']])

    def test_reply_to_validator_round_trip(self):
        with_version=sequence();with_version['version']=1
        for text in (reply(),reply(with_version)):
            dr=d.parse_reply(text)
            self.assertIsInstance(dr,d.Draft,dr)
            self.assertEqual(d.gates(dr,PISE,POOL,P,CONTRAST),())
            plan,errors=d.validated(d.to_plan(dr,P,PISE,SENSE,POOL))
            self.assertEqual(errors,())
            self.assertEqual(plan['version'],1)
        wrong=sequence();wrong['version']=2
        got=d.parse_reply(reply(wrong))
        self.assertIsInstance(got,d.DraftError);self.assertIn('$.sequence.version',got.reason)

    def test_unaccounted_exact_spelling_blocks_modification(self):
        pool=(d.Candidate(MAMA,0),d.Candidate(PISALA,1))
        errors=d.gates(draft(basis=modified()),PISE,pool,P,CONTRAST)
        self.assertTrue(any('setAside' in e for e in errors),errors)

    def test_wrong_sense_exact_set_aside(self):
        pool=(d.Candidate(PERO,0),d.Candidate(PISALA,1))
        basis=modified(set_aside=((PERO,'different meaning: the pen writes well'),))
        self.assertEqual(d.gates(draft(basis=basis),PISE,pool,P,CONTRAST),())

    def test_unknown_set_aside_rejected(self):
        basis=verbatim(set_aside=((PERO,'different meaning'),))
        errors=d.gates(draft(basis=basis),PISE,POOL,P,CONTRAST)
        self.assertTrue(any('setAside' in e for e in errors),errors)

    def test_edits_must_reproduce_text(self):
        pool=(d.Candidate(PISALA,1),)
        basis=modified(edits=(('písala','píšu','wrong person'),))
        errors=d.gates(draft(basis=basis),PISE,pool,P,CONTRAST)
        self.assertTrue(any('edits' in e for e in errors),errors)

    def test_control_free_of_lemma(self):
        for word in ('píše','nepíše'):
            seq=sequence();seq['groups'][0]['control']['statement']='Otec '+word+' obed.'
            errors=d.gates(draft(seq),PISE,POOL,P,CONTRAST)
            self.assertTrue(any('control' in e for e in errors),errors)

    def test_contrast_tag(self):
        errors=d.gates(draft(sequence(contrast='čítajú')),PISE,POOL,P,CONTRAST)
        self.assertTrue(any('contrast' in e for e in errors),errors)

    def test_pool_order(self):
        other=sent('Dnes prší.','corpus','syn-rain')
        wrong_sense=sent('Pero dobre píše.','dictionary','kssj4 písať 2/1','manual:písať:2')
        got=d.candidate_pool(P,PISE,SENSE,(other,OTEC,wrong_sense,PISALA,PERO,MAMA))
        self.assertEqual([(c.sentence.text,c.closeness) for c in got],
            [('Pero dobre píše.',0),('Mama píše list.',0),('Mama písala list.',1),('Otec písal list.',1),('Dnes prší.',3)])
        self.assertNotIn(wrong_sense.id,[c.sentence.id for c in got])

    def test_abstention_and_fence(self):
        got=d.parse_reply('```json\n{"status":"abstain","reason":"no sentence carries the meaning"}\n```')
        self.assertEqual(got,d.Abstention('no sentence carries the meaning'))
        bad=d.parse_reply('I could not do it.')
        self.assertIsInstance(bad,d.DraftError);self.assertIn('json',bad.reason.lower())

    def test_malformed_replies(self):
        no_text=sequence();del no_text['steps'][1]['text']
        string_answers=sequence();string_answers['groups'][0]['pairs'][0]['answers']='Áno.'
        other=sequence();other['groups'][0]['otherControls']=[]
        cases=(('```json\n{"status": "draft", \n```','json'),
               (reply(no_text),'$.sequence.steps[1].text'),
               (reply(string_answers),'$.sequence.groups[0].pairs[0].answers'),
               (reply(basis=dict(modified(),edits=[{'from':'písala','reason':'x'}])),'$.basis.edits[0].to'),
               (reply(other),'$.sequence.groups[0].otherControls'))
        for text,path in cases:
            got=d.parse_reply(text)
            self.assertIsInstance(got,d.DraftError,path)
            self.assertIn(path,got.reason)

    def test_too_few_steps(self):
        for steps in ([],sequence()['steps'][:1]):
            seq=sequence();seq['steps']=steps
            got=d.parse_reply(reply(seq))
            self.assertIsInstance(got,d.DraftError)
            self.assertIn('$.sequence.steps',got.reason)

    def test_incremental_steps(self):
        seq=sequence(final='Mama píše dlhý list starej mame.')
        seq['steps'][2]['text']='Mama píše dlhý list starej mame.';seq['steps'][2]['contrast']='Mama číta dlhý list starej mame.'
        src=sent('Mama píše dlhý list starej mame.','corpus','syn-long')
        dr=draft(seq,verbatim(src))
        plan,errors=d.validated(d.to_plan(dr,P,PISE,SENSE,(d.Candidate(src,0),)))
        self.assertIsNone(plan)
        self.assertTrue(any('incremental' in e for e in errors),errors)

    def test_validated_catches_key_error(self):
        plan=d.to_plan(draft(),P,PISE,SENSE,POOL)
        broken=copy.deepcopy(plan)
        if broken.get('groups'):del broken['groups'][0]['control']
        got=d.validated(broken)
        self.assertIsNone(got[0])
        self.assertTrue(got[1] and got[1][0].startswith('KeyError: '),got[1])

    def test_to_plan_tags_and_basis(self):
        seq=sequence('písal','čítal','Otec písal list.')
        pool=(d.Candidate(PERO,0),d.Candidate(PISALA,1))
        basis=modified(edits=(('Mama','Otec','a male writer'),('písala','písal','masculine past')),
                       set_aside=((PERO,'different meaning: the pen writes well'),))
        plan=d.to_plan(d.Draft(seq,'čítať',basis),P,PISAL,SENSE,pool)
        v=plan.get('vocabulary',{})
        self.assertEqual((v.get('tag'),v.get('sharedTags')),('VLesai+',['VLesam+']))
        b=plan['source']['basis']
        self.assertEqual(b['original'],'Mama písala list.')
        self.assertEqual(b['edits'][1],{'from':'písala','to':'písal','reason':'masculine past'})
        self.assertEqual(b['setAside'],[dict(source_id=PERO.id,reason='different meaning: the pen writes well',text='Pero dobre píše.',
                                             edition=PERO.edition,locator='syn-pero',category='corpus')])
        self.assertEqual(plan['name'],'písať · písal · 1')

if __name__=='__main__':unittest.main()
