"""A receipt admits a group only for the content its assessments judged. Synthetic fixtures, fake Claude Code."""
import copy,json,os,re,subprocess,sys,tempfile,unittest
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE))
import assessment as a
import drafting as d
import scaffold.package as package
from scaffold.package import review_id,receipt_admits
from draft_gates import P,PISE,SENSE,PERO,PISALA,sequence,modified,step

def plan_of(seq):
    pool=(d.Candidate(PERO,0),d.Candidate(PISALA,1))
    basis=modified(set_aside=((PERO,'different meaning: the pen writes well'),))
    return d.validated(d.to_plan(d.Draft(seq,'čítať',basis),P,PISE,SENSE,pool))

def preparation_change():
    """The synthetic plan with its middle step changed from 'píše list' to 'Mama píše'."""
    seq=sequence()
    seq['steps'][1]=step('Mama píše','Mama číta','Add the writer.','Mum writes.','Mum reads.')
    return plan_of(seq)

def new_formula(plan,group):
    material=[review_id(plan,group),group['controlPurpose'],plan['vocabulary'],plan['source'].get('basis'),
              [[st['text'],st['contrast']] for st in plan['steps']]]
    return sha256(json.dumps(material,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def media_for(plan,media):
    """A short tone in media for every text of plan, and the audio description that names them."""
    import shutil,subprocess
    from scaffold.synthesize import collect
    media.mkdir(parents=True,exist_ok=True)
    tone=media.parent/'tone.mp3'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','lavfi','-i','sine=f=440:d=0.3',str(tone)],check=True)
    assets={}
    for i,text in enumerate(collect([plan])):
        assets[text]='t%d.mp3'%i;shutil.copyfile(tone,media/assets[text])
    tone.unlink()
    return dict(assets=assets,speeds={s:dict(assets=assets) for s in ('normal','slow','careful')})

class Fake(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.env=dict(os.environ)
        fixture=self.root/'fixture.json';fixture.write_text('{}')
        os.environ.update(VOCAB_CLAUDE=str(HERE/'fixtures/fake_claude.py'),FAKE_AGENT_LOG=str(self.root/'agent.log'),
                          FAKE_AGENT_FIXTURE=str(fixture))
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE','FAKE_AGENT_SESSION'):os.environ.pop(k,None)
        self.plan,errors=plan_of(sequence())
        self.assertEqual(errors,())
        review=a.review_group(self.plan,0,self.root/'records',self.root/'cache')
        self.assertEqual(review.disposition,'reviewed')
        got=a.receipt(review)
        self.assertEqual(len(got),1)
        self.key,self.record=got[0]
    def tearDown(self):
        os.environ.clear();os.environ.update(self.env);self.tmp.cleanup()

class ReceiptIdentity(Fake):
    def test_current_receipt_admits(self):
        self.assertTrue(receipt_admits(self.plan,self.plan['groups'][0],self.record))
    def test_stale_control_purpose(self):
        changed=copy.deepcopy(self.plan);changed['groups'][0]['controlPurpose']='A different stated role for the control.'
        self.assertFalse(receipt_admits(changed,changed['groups'][0],self.record))
    def test_stale_sense_gloss(self):
        changed=copy.deepcopy(self.plan);changed['vocabulary']['senseGloss']='a different meaning'
        self.assertFalse(receipt_admits(changed,changed['groups'][0],self.record))
    def test_legacy_receipt(self):
        legacy={k:v for k,v in self.record.items() if k!='assessmentId'}
        self.assertTrue(receipt_admits(self.plan,self.plan['groups'][0],legacy))
    def test_identity_covers_preparation(self):
        group=self.plan['groups'][0]
        self.assertEqual(a.assessment_id(self.plan,group),package.assessment_id(self.plan,group))
        self.assertEqual(package.assessment_id(self.plan,group),new_formula(self.plan,group))
        changed,errors=preparation_change()
        self.assertEqual(errors,())
        self.assertEqual(review_id(changed,changed['groups'][0]),review_id(self.plan,group))
        self.assertNotEqual(a.assessment_id(changed,changed['groups'][0]),a.assessment_id(self.plan,group))
    def test_identity_covers_preparation_contrast(self):
        changed=copy.deepcopy(self.plan);changed['steps'][1]['contrast']='Mama číta list'
        group,cgroup=self.plan['groups'][0],changed['groups'][0]
        self.assertEqual(review_id(changed,cgroup),review_id(self.plan,group))
        self.assertNotEqual(a.assessment_id(changed,cgroup),a.assessment_id(self.plan,group))
        self.assertNotEqual(package.assessment_id(changed,cgroup),package.assessment_id(self.plan,group))
        self.assertFalse(receipt_admits(changed,cgroup,self.record))
    def test_stale_preparation_receipt(self):
        changed,errors=preparation_change()
        self.assertEqual(errors,())
        self.assertFalse(receipt_admits(changed,changed['groups'][0],self.record))

class FinishHonoursIdentity(Fake):
    """finish marks a group reviewed only when its receipt admits the group as it now stands."""
    def finished(self,record):
        out=self.root/'deck';media=out/'media'
        audio=media_for(self.plan,media)
        plan=copy.deepcopy(self.plan)
        package.finish([plan],out,audio,3,{self.key:record})
        return plan['groups'][0]['reviewed']
    def test_stale_assessment_id_not_reviewed(self):
        self.assertFalse(self.finished(dict(self.record,assessmentId='0'*64)))
    def test_legacy_receipt_reviewed(self):
        self.assertTrue(self.finished({k:v for k,v in self.record.items() if k!='assessmentId'}))

import agents
import form_coverage
from scaffold import publish

def contrast_edited(plan):
    """A copy of plan whose step 1 contrasts with kreslí: a valid edit that changes no review_id and no item."""
    edited=copy.deepcopy(plan);st=edited['steps'][1]
    st.update(alternative='kreslí',contrastChange='The contrast verb is now kreslí.',
              contrast=re.sub(r'(?<!\w)'+re.escape(plan['form'])+r'(?!\w)','kreslí',st['text'],count=1))
    return edited

class CoverageFollowsReceipts(Fake):
    """sequence-refresh and publication bring the deck's coverage in line with the receipts that still admit its groups."""
    def setUp(self):
        super().setUp()
        review=a.review_group(self.plan,1,self.root/'records',self.root/'cache')
        self.assertEqual(review.disposition,'reviewed')
        self.receipts=dict([(self.key,self.record),*a.receipt(review)])
        self.assertEqual(len(self.receipts),2)
        self.lemma=self.plan['vocabulary']['lemma']
        self.deck_dir=self.root/'deck'
    def entry(self):
        v=self.plan['vocabulary'];levels=tuple(g['level'] for g in self.plan['groups']);basis=self.plan['source']['basis']
        senses=[dict(id='s1',number='1',gloss='to put words on paper'),dict(id='s2',number='2',gloss='to be a writer')]
        admitted=form_coverage.Admitted(self.plan['name'],basis['kind'],basis['category'],levels)
        return dict(edition='synthetic',senses=senses,units=[dict(form=v['form'],tags=[v['tag']])],notes=[],outOfScope=[],
                    rows=[form_coverage.analysis_row(s['id'],v['form'],v['tag'],(v['tag'],),admitted) for s in senses])
    def deck(self,receipts):
        deck=self.deck_dir
        audio=media_for(self.plan,deck/'media')
        publish.write(deck/'audio.json',audio)
        publish.write(deck/'sequences.json',[publish.stored_plan(self.plan)])
        publish.write(deck/'reviews.json',receipts)
        publish.write(deck/'coverage.json',{self.lemma:self.entry()})
        return deck
    def refresh(self):
        deck=self.deck_dir
        got=subprocess.run([sys.executable,str(HERE.parent/'vocab'),'--home',str(self.root/'home'),'sequence-refresh',str(deck)],
                           capture_output=True,text=True)
        self.assertEqual(got.returncode,0,got.stdout+got.stderr)
        raw=(deck/'coverage.json').read_bytes()
        return json.loads(raw),raw,package.lessons_of(deck/'bundle.js')
    def run_page(self):
        got=subprocess.run(['node',str(HERE/'player-browser.cjs')],capture_output=True,text=True,
                           env=dict(os.environ,LISTENING_DECK=str(self.deck_dir),PLAYER_BROWSER_ONLY='receiptCoverage'))
        self.assertEqual(got.returncode,0,got.stdout+got.stderr)
    def rows(self,coverage):return coverage[self.lemma]['rows']
    def assert_stale(self,coverage,levels):
        for r in self.rows(coverage):
            self.assertEqual((r['status'],r['reason'],r['admittedLevels']),('awaiting-review',package.STALE_RECEIPT_REASON,levels))
    def edit(self):
        (stored,)=json.loads((self.deck_dir/'sequences.json').read_text(encoding='utf-8'))
        publish.write(self.deck_dir/'sequences.json',[contrast_edited(stored)])
    def edit_and_refresh(self):
        self.deck(self.receipts)
        coverage,raw,_=self.refresh()
        self.run_page()
        self.assertEqual(raw,json.dumps({self.lemma:self.entry()},ensure_ascii=False,indent=2).encode())
        self.assertTrue(all(r['status']=='admitted' for r in self.rows(coverage)))
        self.edit()
        coverage,raw,bundle=self.refresh()
        self.run_page()
        self.assert_stale(coverage,[])
        self.assertEqual(bundle['coverage'],coverage)
        self.assertFalse(any(g['reviewed'] for p in bundle['plans'] for g in p['groups']))
        return raw,bundle

    def test_contrast_edit_then_refresh(self):
        raw,_=self.edit_and_refresh()
        bundle_bytes=(self.deck_dir/'bundle.js').read_bytes()
        _,again,_=self.refresh()
        self.assertEqual(again,raw)
        self.assertEqual((self.deck_dir/'bundle.js').read_bytes(),bundle_bytes)

    def test_partly_admitted_refresh(self):
        self.deck({self.key:self.record})
        coverage,_,bundle=self.refresh()
        self.run_page()
        self.assert_stale(coverage,[self.plan['groups'][0]['level']])
        (plan,)=bundle['plans']
        self.assertEqual([g['reviewed'] for g in plan['groups']],[True,False])

    def test_reassessment_restores(self):
        self.edit_and_refresh()
        (edited,)=json.loads((self.deck_dir/'sequences.json').read_text(encoding='utf-8'))
        edited=copy.deepcopy(edited);package.validate(edited)
        fresh=[a.review_group(edited,i,self.root/'records2',self.root/'cache2') for i in range(len(edited['groups']))]
        self.assertEqual([r.disposition for r in fresh],['reviewed']*len(fresh))
        publish.write(self.deck_dir/'reviews.json',dict(kv for r in fresh for kv in a.receipt(r)))
        coverage,_,bundle=self.refresh()
        self.run_page()
        self.assertEqual(self.rows(coverage),self.entry()['rows'])
        self.assertTrue(all(g['reviewed'] for p in bundle['plans'] for g in p['groups']))

    def test_publication_reconciles(self):
        deck=self.deck(self.receipts)
        self.edit()
        def published():
            publish.publish(deck,self.root/'store',self.lemma,[],[],dict(senses=self.entry()['senses'],rows=[]),
                            sys.executable,self.root/'voice',agents.UNLIMITED)
            self.run_page()
            return (deck/'coverage.json').read_bytes()
        raw=published()
        coverage=json.loads(raw)
        self.assert_stale(coverage,[])
        self.assertEqual(package.lessons_of(deck/'bundle.js')['coverage'],coverage)
        self.assertEqual(published(),raw)

if __name__=='__main__':unittest.main()
