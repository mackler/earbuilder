"""A receipt admits a group only for the content its assessments judged. Synthetic fixtures, fake Claude Code."""
import copy,json,os,sys,tempfile,unittest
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
        import shutil,subprocess
        from scaffold.synthesize import collect
        out=self.root/'deck';media=out/'media';media.mkdir(parents=True)
        tone=self.root/'tone.mp3'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','lavfi','-i','sine=f=440:d=0.3',str(tone)],check=True)
        assets={}
        for i,text in enumerate(collect([self.plan])):
            assets[text]='t%d.mp3'%i;shutil.copyfile(tone,media/assets[text])
        audio=dict(assets=assets,speeds={s:dict(assets=assets) for s in ('normal','slow','careful')})
        plan=copy.deepcopy(self.plan)
        package.finish([plan],out,audio,3,{self.key:record})
        return plan['groups'][0]['reviewed']
    def test_stale_assessment_id_not_reviewed(self):
        self.assertFalse(self.finished(dict(self.record,assessmentId='0'*64)))
    def test_legacy_receipt_reviewed(self):
        self.assertTrue(self.finished({k:v for k,v in self.record.items() if k!='assessmentId'}))

if __name__=='__main__':unittest.main()
