"""Draft reply shape, mechanical gates and plan completion. All sentences are synthetic test fixtures."""
import copy,dataclasses,json,re,sys,unicodedata,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import agents
import drafting as d
from paradigm import OutOfScope,Paradigm,Unit,paradigm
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
def nfd(text):return unicodedata.normalize('NFD',text)
P_NFD=Paradigm(P.lemma,tuple(Unit(nfd(u.spelling),u.tags,u.negated) for u in P.units),
               tuple(OutOfScope(nfd(o.form),o.tag,o.headword,o.reason) for o in P.out_of_scope),P.notes)
PISE_NFD=next(u for u in P_NFD.units if unicodedata.normalize('NFC',u.spelling)=='píše')

NEPISE=Unit('nepíše',('VKesc-',),True)
NEMAMA=sent('Mama nepíše list.','corpus','syn-nemama')
NECONTRAST=dict(CONTRAST,**{'nečíta':['VKesc-']})
def negated_sequence():
    seq=sequence('nepíše','nečíta','Mama nepíše list.')
    seq['groups'][1]['pairs'][0]['question']='Nepíše mama list?'
    return seq

def outcome_of(thunk):
    """The result of thunk, or the exception it raised, so an escape fails an assertion."""
    try:return thunk()
    except Exception as e:return e

def pipeline(text):
    """parse_reply, then the gates, to_plan and validated, as the authoring run applies them."""
    dr=d.parse_reply(text)
    if not isinstance(dr,d.Draft):return dr
    errors=d.gates(dr,PISE,POOL,P,CONTRAST)
    return errors or d.validated(d.to_plan(dr,P,PISE,SENSE,POOL))

def last_json(text):
    return json.loads(text.rsplit('```json\n',1)[1].split('\n```',1)[0])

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

    def contrast_errors(self,errors):return [e for e in errors if e.startswith('contrast form')]

    def test_nfd_contrast_form(self):
        self.assertNotEqual(nfd('číta'),'číta')
        errors=d.gates(draft(sequence(contrast=nfd('číta'))),PISE,POOL,P,CONTRAST)
        self.assertEqual(self.contrast_errors(errors),[])

    def test_nfd_contrast_keys(self):
        self.assertNotEqual(nfd('čítajú'),'čítajú')
        decomposed={nfd(k):v for k,v in CONTRAST.items()}
        self.assertEqual(self.contrast_errors(d.gates(draft(),PISE,POOL,P,decomposed)),[])

    def test_equivalent_keys_keep_all_tags(self):
        self.assertNotEqual(nfd('číta'),'číta')
        rows={'číta':['VKepc+'],nfd('číta'):['VKesc+']}
        self.assertEqual(self.contrast_errors(d.gates(draft(),PISE,POOL,P,rows)),[])

    def test_equivalent_lemma_rejected(self):
        self.assertNotEqual(nfd('písať'),'písať')
        errors=d.gates(draft(lemma=nfd('písať')),PISE,POOL,P,CONTRAST)
        self.assertIn('contrastLemma must be another word than '+P.lemma,errors)
        import dataclasses
        decomposed=dataclasses.replace(P,lemma=nfd('písať'))
        errors=d.gates(draft(lemma='písať'),PISE,POOL,decomposed,CONTRAST)
        self.assertIn('contrastLemma must be another word than '+decomposed.lemma,errors)

    def test_nfd_contrast_through_reply(self):
        dr=d.parse_reply(reply(sequence(contrast=nfd('číta'))))
        self.assertIsInstance(dr,d.Draft)
        self.assertEqual(self.contrast_errors(d.gates(dr,PISE,POOL,P,CONTRAST)),[])

    def test_pool_order(self):
        other=sent('Dnes prší.','corpus','syn-rain')
        wrong_sense=sent('Pero dobre píše.','dictionary','kssj4 písať 2/1','manual:písať:2')
        no_form=sent('Na liste je adresa.','dictionary','kssj4 písať 1/3','manual:písať:1')
        collocate=sent('Na stole leží list.','corpus','syn-table')
        got=d.candidate_pool(P,PISE,SENSE,(other,OTEC,wrong_sense,PISALA,PERO,MAMA,no_form,collocate))
        self.assertNotIn(wrong_sense.id,[c.sentence.id for c in got])
        closeness={c.sentence.id:c.closeness for c in got}
        self.assertEqual((closeness[no_form.id],closeness[collocate.id]),(2,2))
        order=[c.sentence.id for c in got]
        for two in (no_form.id,collocate.id):
            self.assertTrue(all(order.index(two)>order.index(c.sentence.id) for c in got if c.closeness==1))
            self.assertTrue(all(order.index(two)<order.index(c.sentence.id) for c in got if c.closeness==3))
        self.assertEqual([(c.sentence.text,c.closeness) for c in got if c.closeness!=2],
            [('Pero dobre píše.',0),('Mama píše list.',0),('Mama písala list.',1),('Otec písal list.',1),('Dnes prší.',3)])

    def test_unlabelled_dictionary_sentences(self):
        unlabelled=sent('Musím písať úhľadne.','dictionary','syn-dict',None)
        labelled=sent('Pero dobre píše.','dictionary','kssj4 písať 2/1','manual:písať:2')
        sense2=Sense('manual:písať:2','2','to work as a writer',('písať romány',),(labelled,))
        ids=lambda sense:{c.sentence.id for c in d.candidate_pool(P,PISE,sense,(unlabelled,labelled,PISALA))}
        self.assertEqual(ids(SENSE),{unlabelled.id,PISALA.id})
        self.assertEqual(ids(sense2),{unlabelled.id,labelled.id,PISALA.id})

    def test_set_aside_large(self):
        import author_form
        imports=tuple(sent('Dnes prší %d.'%i,'corpus','syn-%d'%i) for i in range(20000))
        got=author_form.set_aside(P,PISE,SENSE,imports)
        self.assertEqual(len(got),20000)
        self.assertEqual([g['sourceId'] for g in got],[s.id for s in imports])
        self.assertEqual(got[0],dict(sense='1',sourceId=imports[0].id,text='Dnes prší 0.'))

    def test_unpaired_alternative(self):
        only_alt=sequence();only_alt['steps'][1]['alternative']='číta'
        got=d.parse_reply(reply(only_alt))
        self.assertIsInstance(got,d.DraftError)
        self.assertIn('$.sequence.steps[1].contrastChange',got.reason)
        only_change=sequence();only_change['steps'][1]['contrastChange']='another verb'
        got=d.parse_reply(reply(only_change))
        self.assertIsInstance(got,d.DraftError)
        self.assertIn('$.sequence.steps[1].alternative',got.reason)

    def test_backslash_replacements(self):
        for alternative in ('\\','\\1','\\g<x>'):
            seq=sequence();seq['steps'][1].update(alternative=alternative,contrastChange='a different verb')
            got=outcome_of(lambda:pipeline(reply(seq)))
            self.assertIsInstance(got,d.DraftError,alternative)
            self.assertIn('$.sequence.steps[1].alternative',got.reason)
        seq=sequence();seq['contrast']='číta\\'
        got=outcome_of(lambda:pipeline(reply(seq)))
        self.assertIsInstance(got,d.DraftError)
        self.assertIn('$.sequence.contrast',got.reason)

    def test_validated_catches_regex_error(self):
        for alternative,prefix in (('\\g<x>','IndexError: '),('\\1',re.error.__name__+': ')):
            plan=d.to_plan(draft(),P,PISE,SENSE,POOL)
            plan['steps'][1].update(alternative=alternative,contrastChange='a different verb')
            got=outcome_of(lambda:d.validated(plan))
            self.assertIsInstance(got,tuple,alternative)
            self.assertIsNone(got[0])
            self.assertEqual(len(got[1]),1)
            self.assertTrue(got[1][0].startswith(prefix),got[1])

    def test_repair_after_parse_failure(self):
        got=outcome_of(lambda:d.draft_prompt(P,PISE,SENSE,POOL,'not json {',('$.sequence.steps[1].text: missing',)))
        self.assertIsInstance(got,str)
        self.assertEqual(agents.parse_header(got)['purpose'],'repair')
        self.assertIn('$.sequence.steps[1].text: missing',got)
        self.assertEqual(last_json(got)['previousReply'],'not json {')

    def test_repair_purpose_from_feedback(self):
        self.assertEqual(agents.parse_header(d.draft_prompt(P,PISE,SENSE,POOL,None,('gate error',)))['purpose'],'repair')
        self.assertEqual(agents.parse_header(d.draft_prompt(P,PISE,SENSE,POOL,None,()))['purpose'],'draft')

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

    def test_group_key_regressions(self):
        """The group shapes recorded from a real písať drafting run: no `level`, `name` instead, an extra `image`."""
        def without_level(seq,i,**first):
            rest={k:v for k,v in seq['groups'][i].items() if k!='level'}
            seq['groups'][i]={**first,**rest}
            return seq
        missing=sequence();del missing['groups'][0]['level']
        renamed=without_level(sequence(),0,name='short')
        image=sequence();image['groups'][1]['image']=''
        combined=without_level(sequence(),1,name='authentic',image='')
        cases=((missing,'$.sequence.groups[0].level: missing'),
               (renamed,'$.sequence.groups[0].name: unexpected key'),
               (image,'$.sequence.groups[1].image: unexpected key'),
               (combined,'$.sequence.groups[1].name: unexpected key'))
        for seq,prefix in cases:
            with self.subTest(prefix):
                got=d.parse_reply(reply(seq))
                self.assertIsInstance(got,d.DraftError)
                self.assertTrue(got.reason.startswith(prefix),got.reason)

    @staticmethod
    def recorded_present_tense_faults():
        """(sequence, recorded fault) for each last-draft fault of the 15 písať meanings that froze in a real
        present-tense run: 7 lacked a group `level`, 4 gave a group an `image`, 3 gave a control a `context`
        and 1 gave a step an `image`."""
        missing=sequence();del missing['groups'][0]['level']
        group_image=sequence();group_image['groups'][0]['image']=''
        control_context=sequence();control_context['groups'][0]['control']['context']='0'
        step_image=sequence();step_image['steps'][0]['image']=''
        return ((missing,'$.sequence.groups[0].level: missing'),
                (group_image,'$.sequence.groups[0].image: unexpected key'),
                (control_context,'$.sequence.groups[0].control.context: unexpected key'),
                (step_image,'$.sequence.steps[0].image: unexpected key'))

    def test_recorded_present_tense_regressions(self):
        """The last-draft faults of the 15 písať meanings that froze in a real run (7, 4, 3 and 1 of them)."""
        for seq,prefix in DraftGates.recorded_present_tense_faults():
            with self.subTest(prefix):
                got=d.parse_reply(reply(seq))
                self.assertIsInstance(got,d.DraftError)
                self.assertTrue(got.reason.startswith(prefix),got.reason)

    def test_unusable_text_in_reply(self):
        S=chr(0xD800)
        def ascii_reply(value):return 'Here is the draft.\n```json\n'+json.dumps(value)+'\n```\n'
        def as_draft(seq=None,basis=None):
            return dict(status='draft',sequence=seq or sequence(),contrastLemma='čítať',basis=basis or verbatim())
        steps_bad=sequence();steps_bad['steps'][1]['text']='píše '+S
        meanings_bad=sequence();meanings_bad['statementMeanings']={S:'x'}
        cases=(('$.basis.setAside[0].reason',as_draft(basis=modified(set_aside=((PERO,'x'+S),)))),
               ('$.sequence.steps[1].text',as_draft(seq=steps_bad)),
               ('$.basis.edits[0].to',as_draft(basis=modified(edits=(('písala','pí'+S,'r'),)))),
               ('$.reason',dict(status='abstain',reason='x'+S)),
               ('$.sequence.statementMeanings.'+ascii(S),as_draft(seq=meanings_bad)))
        for path,value in cases:
            with self.subTest(path=path):
                got=outcome_of(lambda:pipeline(ascii_reply(value)))
                self.assertIsInstance(got,d.DraftError)
                self.assertTrue(got.reason.startswith(path),got.reason)
                self.assertIn('must be valid UTF-8 text',got.reason)
                got.reason.encode('utf-8')

    def test_slovak_reply_round_trip(self):
        value=dict(status='draft',sequence=sequence(),contrastLemma='čítať',basis=verbatim())
        got=d.parse_reply('```json\n'+json.dumps(value)+'\n```')
        self.assertIsInstance(got,d.Draft)
        self.assertEqual([st['text'] for st in got.sequence['steps']],[st['text'] for st in sequence()['steps']])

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

    def test_modified_edits_reproduce_exactly(self):
        pool=(d.Candidate(PISALA,1),)
        for final in ('Mama píše list','“Mama píše list.”'):
            errors=d.gates(draft(sequence(final=final),modified()),PISE,pool,P,CONTRAST)
            self.assertTrue(any('edits' in e for e in errors),(final,errors))

    def test_dropped_stop_through_pipeline(self):
        pool=(d.Candidate(PISALA,1),)
        dr=d.parse_reply(reply(sequence(final='Mama píše list'),modified()))
        self.assertIsInstance(dr,d.Draft,dr)
        errors=d.gates(dr,PISE,pool,P,CONTRAST)
        self.assertTrue(any('edits' in e for e in errors),errors)

    def test_explicit_punctuation_edit(self):
        pool=(d.Candidate(PISALA,1),)
        basis=modified(edits=(('písala','píše','present tense of the same verb'),('list.','list','drop the full stop')))
        dr=draft(sequence(final='Mama píše list'),basis)
        self.assertEqual(d.gates(dr,PISE,pool,P,CONTRAST),())
        plan=d.to_plan(dr,P,PISE,SENSE,pool)
        self.assertEqual([(e['from'],e['to']) for e in plan['source']['basis']['edits']],[('písala','píše'),('list.','list')])
        self.assertEqual(plan['source']['text'],'Mama píše list')

    def test_prompt_requires_exact_edits(self):
        text=d.draft_prompt(P,PISE,SENSE,POOL,None,())
        self.assertIn('punctuation and quotation marks',text)

    def test_prompt_names_group_keys(self):
        text=d.draft_prompt(P,PISE,SENSE,POOL,None,())
        for phrase in ('{"level":"short", …}','{"level":"authentic", …}',
                       'exactly the keys `level`, `derivation`, `controlPurpose`, `pairs` and `control`',
                       'a group has no `name` and no `image`',
                       'Every pair and every control has `"image":""`',
                       '"groups":[{"level":"short",…},{"level":"authentic",…}]'):
            self.assertIn(phrase,text)

    def test_prompt_v2_names_recorded_fields(self):
        text=d.draft_prompt(P,PISE,SENSE,POOL,None,())
        for phrase in ('(prompt draft-v2)',
                       'Every group has a `level` key: `"short"` for the first group, `"authentic"` for the second',
                       'Only pairs and controls carry `image`; steps and groups do not',
                       'A control has exactly the keys `statement`, `question`, `answer` and `image`, and no `context`'):
            self.assertIn(phrase,text)

    def test_nfd_fixture(self):
        self.assertNotEqual(PISE_NFD.spelling,'píše')
        self.assertTrue(any(u.spelling==nfd('nepíše')!='nepíše' for u in P_NFD.units))

    def test_nfd_unit_exact(self):
        pool=d.candidate_pool(P_NFD,PISE_NFD,SENSE,(MAMA,PISALA))
        got={c.sentence.id:c for c in pool}[MAMA.id]
        self.assertEqual(got.closeness,0)
        self.assertEqual(got.sentence.text,MAMA.text)

    def test_nfd_exact_accounting(self):
        pool=d.candidate_pool(P_NFD,PISE_NFD,SENSE,(MAMA,PISALA))
        errors=d.gates(draft(basis=modified()),PISE_NFD,pool,P_NFD,CONTRAST)
        self.assertTrue(any('setAside' in e for e in errors),errors)

    def test_nfd_other_spelling(self):
        self.assertEqual(d.closeness(P_NFD,PISE_NFD,SENSE,OTEC),1)

    def test_nfd_control_excluded(self):
        def with_control(text):
            seq=sequence();seq['groups'][0]['control']['statement']=text
            return draft(seq)
        self.assertNotEqual(nfd('nepíše'),'nepíše')
        errors=d.gates(with_control('Otec nepíše list.'),PISE_NFD,POOL,P_NFD,CONTRAST)
        self.assertTrue(any('control' in e for e in errors),errors)
        errors=d.gates(with_control(nfd('Otec nepíše list.')),PISE,POOL,P,CONTRAST)
        self.assertTrue(any('control' in e for e in errors),errors)

    def test_nfd_sequence_form(self):
        errors=d.gates(draft(),PISE_NFD,POOL,P_NFD,CONTRAST)
        self.assertFalse(any(e.startswith('the sequence form must be') for e in errors),errors)

import os,tempfile
FIX=Path(__file__).resolve().parent/'fixtures'

class AttestedOnly(unittest.TestCase):
    def test_fixture(self):
        self.assertIn(NEPISE,P.units)
        self.assertTrue(d.attested_only(NEPISE))
        self.assertFalse(d.attested_only(PISE))
    def test_attested_pool_keeps_only_exact(self):
        pool=d.candidate_pool(P,NEPISE,SENSE,(NEMAMA,MAMA))
        self.assertEqual([c.sentence.id for c in pool],[NEMAMA.id])
    def test_attested_worst_case_pool(self):
        many=tuple(sent('Veta %d nepíše niečo.'%i if i%5==0 else 'Veta %d píše niečo.'%i,locator='syn-%d'%i) for i in range(20000))
        long=sent(' '.join(['slovo']*5000),locator='syn-long')
        pool=d.candidate_pool(P,NEPISE,SENSE,many+(long,))
        self.assertEqual([c.sentence.id for c in pool],sorted(s.id for s in many if 'nepíše' in s.text))
    def test_modified_basis_refused(self):
        pool=d.candidate_pool(P,NEPISE,SENSE,(NEMAMA,))
        seq=sequence('nepíše','nečíta','Otec nepíše list.')
        basis=modified(source=NEMAMA,closeness=0,edits=(('Mama','Otec','a male writer'),))
        errors=d.gates(d.Draft(seq,'čítať',basis),NEPISE,pool,P,NECONTRAST)
        self.assertIn('nepíše is a negated form, sourced attested-only: its source must carry it verbatim; '
                      'ADR-008 modification never applies',errors)
    def test_verbatim_with_derived_question_passes(self):
        pool=d.candidate_pool(P,NEPISE,SENSE,(NEMAMA,))
        self.assertEqual(d.gates(d.Draft(negated_sequence(),'čítať',verbatim(NEMAMA)),NEPISE,pool,P,NECONTRAST),())
    def test_attested_provenance(self):
        pool=d.candidate_pool(P,NEPISE,SENSE,(NEMAMA,))
        plan=d.to_plan(d.Draft(negated_sequence(),'čítať',verbatim(NEMAMA)),P,NEPISE,SENSE,pool)
        self.assertEqual((plan['source']['basis']['kind'],plan['source']['basis']['edits']),('attested',[]))
    def test_affirmative_closeness_ignores_negated_spellings(self):
        self.assertEqual(d.closeness(P,PISE,SENSE,sent('Mama nepíše.')),3)
        self.assertEqual(d.closeness(P,PISE,SENSE,sent('Mama nepíše list.')),2)
    def test_attested_prompt(self):
        pool=d.candidate_pool(P,NEPISE,SENSE,(NEMAMA,))
        text=d.draft_prompt(P,NEPISE,SENSE,pool,None,())
        self.assertIn('sourced attested-only',text)
        self.assertNotIn('{{',text)
    def test_affirmative_prompt_unchanged(self):
        text=d.draft_prompt(P,PISE,SENSE,POOL,None,())
        self.assertIn('- If nothing suitable exists, abstain.\n\nReply with exactly',text)
        self.assertNotIn('attested-only',text)
        self.assertNotIn('{{',text)

def broken_sequence(who='Otec'):
    seq=sequence();seq['groups'][0]['control']['statement']=who+' píše obed.'
    return seq

class DraftForSense(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();root=Path(self.tmp.name)
        self.cache=root/'cache';self.log=root/'agent.log';self.fixture=root/'fixture.json'
        self.env=dict(os.environ)
        os.environ.update(VOCAB_CODEX=str(FIX/'fake_codex.py'),FAKE_AGENT_LOG=str(self.log),FAKE_AGENT_FIXTURE=str(self.fixture))
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE','FAKE_AGENT_SLEEP'):os.environ.pop(k,None)
    def tearDown(self):
        os.environ.clear();os.environ.update(self.env);self.tmp.cleanup()
    def fix(self,table):self.fixture.write_text(json.dumps(table,ensure_ascii=False))
    def lines(self):
        return [json.loads(l) for l in self.log.read_text().splitlines()] if self.log.exists() else []
    def run_draft(self,sentences=(MAMA,),budget=agents.UNLIMITED,generation=0,sense=SENSE):
        return d.draft_for_sense(P,PISE,sense,sentences,lambda lemma:CONTRAST,self.cache,budget,generation=generation)

    def test_valid_draft(self):
        self.fix({'draft píše':reply()})
        got=self.run_draft()
        self.assertIsInstance(got,d.Drafted,got)
        self.assertEqual(got.plan,pipeline(reply())[0])
        self.assertEqual(len(self.lines()),1)
        self.assertEqual(agents.ledger(got.calls)['total'],1)

    def test_rerun_reuses(self):
        self.fix({'draft píše':reply()})
        self.run_draft()
        got=self.run_draft()
        self.assertIsInstance(got,d.Drafted,got)
        self.assertEqual(len(self.lines()),1)
        self.assertEqual((agents.ledger(got.calls)['reused'],agents.ledger(got.calls)['total']),(1,0))

    def test_gate_repair(self):
        self.fix({'draft píše':reply(broken_sequence()),'repair píše':reply()})
        got=self.run_draft()
        self.assertIsInstance(got,d.Drafted,got)
        log=self.lines()
        self.assertEqual([l['header']['purpose'] for l in log],['draft','repair'])
        self.assertIn('the short group control contains a form of písať',log[1]['stdin'])
        self.assertEqual(last_json(log[1]['stdin'])['previousDraft']['sequence'],broken_sequence())

    def test_parse_repair(self):
        self.fix({'draft píše':'```json\n{not json\n```','repair píše':reply()})
        got=self.run_draft()
        self.assertIsInstance(got,d.Drafted,got)
        log=self.lines()
        self.assertEqual(log[1]['header']['purpose'],'repair')
        self.assertIn('previousReply',last_json(log[1]['stdin']))

    def test_three_gate_failures(self):
        self.fix({'draft píše':reply(broken_sequence()),'repair píše':[reply(broken_sequence('Brat')),reply(broken_sequence('Teta'))]})
        got=self.run_draft()
        self.assertIsInstance(got,d.GateFailed,got)
        self.assertEqual(len(self.lines()),3)
        self.assertTrue(any('control' in e for e in got.errors),got.errors)

    def test_recorded_shape_faults_still_freeze(self):
        """A shape fault in the drafted content still uses up the three drafts and freezes (Q1)."""
        for seq,prefix in DraftGates.recorded_present_tense_faults():
            with self.subTest(prefix):
                import shutil
                shutil.rmtree(self.cache,ignore_errors=True)
                for path in (self.log,Path(str(self.log)+'.positions.json')):path.unlink(missing_ok=True)
                self.fix({'draft píše':reply(seq),'repair píše':reply(seq)})
                got=self.run_draft()
                self.assertIsInstance(got,d.GateFailed,got)
                self.assertTrue(any(e.startswith(prefix) for e in got.errors),got.errors)
                self.assertEqual(len(got.calls),3)
                ledger=agents.ledger(got.calls)
                self.assertEqual((ledger['total'],ledger['reused']),(2,1))
                self.assertEqual(len(self.lines()),2)

    def test_provider_error_reply_does_not_freeze(self):
        entry=agents.PROVIDER_ERRORS[0]
        self.fix({'draft píše':'ERROR: '+entry})
        got=self.run_draft()
        self.assertIsInstance(got,d.DraftIncomplete,got)
        self.assertIn(entry,got.reason)
        self.assertEqual(len(self.lines()),1)
        self.fix({'draft píše':reply()})
        again=self.run_draft()
        self.assertIsInstance(again,d.Drafted,again)
        self.assertEqual(len(self.lines()),2)

    def test_generation_requests_afresh(self):
        self.fix({'draft píše':[reply(),reply()]})
        self.run_draft()
        self.assertEqual(len(self.lines()),1)
        got=self.run_draft(generation=1)
        self.assertIsInstance(got,d.Drafted,got)
        self.assertEqual(len(self.lines()),2)
        self.assertEqual(agents.ledger(got.calls)['total'],1)
        self.run_draft(generation=2)
        self.assertEqual(len(self.lines()),3)
        again=self.run_draft(generation=1)
        self.assertEqual(agents.ledger(again.calls)['reused'],1)
        self.assertEqual(len(self.lines()),3)

    def test_generation_leaves_other_meanings_cached(self):
        other=Sense('manual:písať:2','2','to compose',('písať báseň',),())
        self.fix({'draft píše':'```json\n{"status":"abstain","reason":"none"}\n```'})
        def draft_other():return self.run_draft(sentences=(PERO,),sense=other)
        self.run_draft();draft_other()
        self.assertEqual(len(self.lines()),2)
        self.run_draft(generation=1)
        self.assertEqual(len(self.lines()),3)
        got=draft_other()
        self.assertIsInstance(got,d.Abstained,got)
        self.assertEqual(agents.ledger(got.calls)['reused'],1)
        self.assertEqual(len(self.lines()),3)

    def test_abstention(self):
        self.fix({'draft píše':'```json\n{"status":"abstain","reason":"no sentence carries this meaning"}\n```'})
        got=self.run_draft()
        self.assertIsInstance(got,d.Abstained,got)
        self.assertEqual(got.reason,'no sentence carries this meaning')

    def test_provider_unavailable(self):
        os.environ['VOCAB_CODEX']=str(FIX/'no-such-codex')
        got=self.run_draft()
        self.assertIsInstance(got,d.ProviderUnavailable,got)
        self.assertEqual(agents.ledger(got.calls)['total'],0)

    def test_provider_failure_incomplete(self):
        os.environ['FAKE_AGENT_EXIT']='1'
        got=self.run_draft()
        self.assertIsInstance(got,d.DraftIncomplete,got)
        self.assertIn('exit 1',got.reason)
        self.assertEqual(agents.ledger(got.calls)['total'],1)
        self.run_draft()
        self.assertEqual(len(self.lines()),2)

    def test_deferred_by_budget(self):
        spent=agents.RequestBudget(0,10,lambda:5)
        got=self.run_draft(budget=spent)
        self.assertEqual(got,d.DraftIncomplete('deferred: request budget',()))
        self.assertEqual(self.lines(),[])

    def test_prompt_carries_only_authoring_data(self):
        self.fix({'draft píše':reply()})
        self.run_draft()
        self.assertEqual(len(self.lines()),1)
        data=last_json(self.lines()[0]['stdin'])
        self.assertEqual(sorted(data),['candidates','forms','lemma','meaning','tags','target'])

    def test_worst_case_pool(self):
        many=tuple(sent('Veta %d píše niečo.'%i if i<500 else 'Veta %d bez slova.'%i,locator='syn-%d'%i) for i in range(20000))
        long=sent(' '.join(['slovo']*5000),locator='syn-long')
        pool=d.candidate_pool(P,PISE,SENSE,many+(long,))
        self.assertEqual(len(pool),20001)
        self.assertTrue(all(c.closeness==0 for c in pool[:500]))
        self.assertTrue(all(c.closeness>0 for c in pool[500:]))
        self.assertIn(long.id,{c.sentence.id for c in pool})

    def test_attested_no_pool_is_unattested(self):
        got=d.draft_for_sense(P,NEPISE,SENSE,(MAMA,),lambda lemma:NECONTRAST,self.cache)
        self.assertEqual(got,d.Unattested(d.UNATTESTED_REASON,()))
        self.assertEqual(self.lines(),[])

    def test_no_candidates(self):
        got=self.run_draft(sentences=())
        self.assertIsInstance(got,d.NotDrafted)
        self.assertEqual(self.lines(),[])

def counting(paradigm_,reads):
    """paradigm_ with units and out_of_scope that record each traversal in reads."""
    class Counted(tuple):
        def __iter__(self):
            reads.append(1)
            return tuple.__iter__(self)
    return dataclasses.replace(paradigm_,units=Counted(paradigm_.units),out_of_scope=Counted(paradigm_.out_of_scope))

def pool_reads(sense,sentences):
    reads=[]
    pool=d.candidate_pool(counting(P,reads),PISE,sense,sentences)
    return len(reads),pool

class ParadigmReads(unittest.TestCase):
    def test_pool_reads_paradigm_once_per_call(self):
        many=tuple(sent('Veta bez slova %d.'%i,locator='syn-%d'%i) for i in range(200))
        one,_=pool_reads(SENSE,many[:1])
        count,pool=pool_reads(SENSE,many)
        self.assertEqual(count,one)
        self.assertEqual(pool,d.candidate_pool(P,PISE,SENSE,many))

    def test_pool_reads_paradigm_once_with_long_phrases(self):
        sense=dataclasses.replace(SENSE,phrases=('písať '+' '.join('slovo%d'%(i%1000) for i in range(2000)),))
        many=tuple(sent('Veta bez slova %d.'%i,locator='syn-%d'%i) for i in range(200))
        near=sent('Veta slovo1.',locator='syn-near');far=sent('Veta slovo5.',locator='syn-far')
        one,_=pool_reads(sense,many[:1])
        count,pool=pool_reads(sense,many+(near,far))
        rank={c.sentence.id:c.closeness for c in pool}
        self.assertEqual(rank[near.id],2)
        self.assertEqual(rank[far.id],3)
        self.assertEqual(count,one)

if __name__=='__main__':unittest.main()
