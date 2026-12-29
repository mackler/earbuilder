"""Blind Claude Code assessments through the fake agent. Synthetic fixtures only."""
import copy,json,os,sys,tempfile,unittest
from unittest import mock
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE))
import assessment as a
import drafting as d
from scaffold.package import review_id
from draft_gates import P,PISE,SENSE,PERO,PISALA,sequence,modified

def synthetic_plan():
    pool=(d.Candidate(PERO,0),d.Candidate(PISALA,1))
    basis=modified(set_aside=((PERO,'different meaning: the pen writes well'),))
    plan,errors=d.validated(d.to_plan(d.Draft(sequence(),'čítať',basis),P,PISE,SENSE,pool))
    assert not errors,errors
    return plan

class Assessments(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.records=self.root/'records';self.cache=self.root/'cache';self.log=self.root/'agent.log'
        self.fixture=self.root/'fixture.json';self.fixture.write_text('{}')
        self.env=dict(os.environ)
        os.environ.update(VOCAB_CLAUDE=str(HERE/'fixtures/fake_claude.py'),FAKE_AGENT_LOG=str(self.log),FAKE_AGENT_FIXTURE=str(self.fixture))
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE','FAKE_AGENT_SESSION'):os.environ.pop(k,None)
        self.plan=synthetic_plan()
    def tearDown(self):
        os.environ.clear();os.environ.update(self.env);self.tmp.cleanup()
    def fix(self,table):self.fixture.write_text(json.dumps(table,ensure_ascii=False))
    def lines(self):
        return [json.loads(l) for l in self.log.read_text().splitlines()] if self.log.exists() else []
    def review(self,plan=None):return a.review_group(plan or self.plan,0,self.records,self.cache)
    def record_files(self):return sorted(self.records.glob('*.json'))
    def records_by_assessor(self):
        return {json.loads(f.read_text())['assessor']:json.loads(f.read_text()) for f in self.record_files()}
    def snapshot(self):return {f.name:f.read_bytes() for f in self.record_files()}
    def of(self,purpose,assessor=None):
        return [l for l in self.lines() if l['header'].get('purpose')==purpose and (assessor is None or l['header'].get('assessor')==str(assessor))]

    def test_two_passes(self):
        r=self.review()
        self.assertEqual(r.disposition,'reviewed')
        self.assertEqual(len(self.lines()),4)
        got=a.receipt(r)
        self.assertEqual(len(got),1)
        key,record=got[0]
        self.assertEqual(key,review_id(self.plan,self.plan['groups'][0]))
        self.assertEqual(record['verdict'],'pass')
        self.assertIn('Claude Code sessions',record['reviewer'])
        self.assertEqual(len(record['evidence']),2)
        for path in record['evidence']:self.assertTrue(Path(path).is_file())
        self.assertEqual(record['assessmentId'],a.assessment_id(self.plan,self.plan['groups'][0]))

    def test_blank_session_never_judged(self):
        os.environ['FAKE_AGENT_SESSION']=''
        r=self.review()
        self.assertEqual(r.disposition,'awaiting-review')
        self.assertEqual(a.receipt(r),())
        self.assertEqual([l['header'].get('purpose') for l in self.lines()],['blind'])
        self.assertNotIn('checkpoint',self.records_by_assessor()[1])

    def test_first_fail_stops(self):
        self.fix({'judgment píše short 1':{'fakeJudgment':{'items':'fail','reason':'the key is wrong'}}})
        r=self.review()
        self.assertEqual(r.disposition,'needs-repair')
        self.assertEqual(len(self.lines()),2)
        self.assertFalse([l for l in self.lines() if l['header'].get('assessor')=='2'])
        self.assertTrue(any('the key is wrong' in x for x in r.reasons),r.reasons)
        self.assertEqual(a.receipt(r),())

    def test_second_fail(self):
        self.fix({'judgment píše short 2':{'fakeJudgment':{'group':'fail','reason':'a shortcut answers the group'}}})
        r=self.review()
        self.assertEqual(r.disposition,'needs-repair')
        self.assertEqual(len(self.lines()),4)

    def test_malformed_blind_abandons(self):
        self.fix({'blind píše short 1':'I will not answer.'})
        r=self.review()
        self.assertEqual(r.disposition,'reviewed')
        self.assertEqual(len(self.lines()),5)
        self.assertFalse(self.of('judgment',1))
        self.assertIn('abandoned',self.records_by_assessor()[1])

    def test_checkpoint_before_key(self):
        self.review()
        records=self.records_by_assessor()
        self.assertEqual(sorted(records),[1,2])
        for n,rec in records.items():
            self.assertLess(rec['checkpoint'],rec['judged'])
            stdin=self.of('judgment',n)[0]['stdin']
            for alias,answer in rec['answers'].items():
                self.assertIn(json.dumps(answer,ensure_ascii=False),stdin)
                self.assertIn(alias,stdin)

    def test_blind_prompt_is_blind(self):
        self.review()
        group=self.plan['groups'][0]
        self.assertEqual(len(self.of('blind')),2)
        for line in self.of('blind'):
            stdin=line['stdin']
            block=json.loads(stdin.rsplit('```json\n',1)[1].split('\n```',1)[0])
            for row in block:self.assertEqual(set(row),{'id','statement','question'})
            self.assertEqual(sorted(r['statement'] for r in block),sorted(i['statement'] for i in group['items']))
            for item in group['items']:self.assertNotIn(item['answer'],stdin)
            for word in ('original','variant','control'):self.assertNotIn(word,stdin.lower())
            self.assertNotIn(group['controlPurpose'],stdin)
            src=self.plan['source']
            for value in (src['edition'],src['locator'],src['basis']['original'],src['basis']['terms']):
                self.assertNotIn(value,stdin)

    def test_judgment_shows_set_aside(self):
        self.review()
        self.assertTrue(self.of('judgment'),'no judgment turn was sent')
        stdin=self.of('judgment')[0]['stdin']
        self.assertIn('Pero dobre píše.',stdin)
        self.assertIn('different meaning: the pen writes well',stdin)

    def test_distinct_sessions(self):
        self.review()
        cwd={n:{l['cwd'] for l in self.lines() if l['header'].get('assessor')==str(n)} for n in (1,2)}
        self.assertEqual(len(cwd[1]),1);self.assertEqual(len(cwd[2]),1)
        self.assertNotEqual(cwd[1],cwd[2])

    def test_replay_reuses(self):
        first=self.review();before=self.snapshot();count=len(self.lines())
        second=self.review()
        self.assertEqual(second.disposition,first.disposition)
        self.assertEqual(len(self.lines()),count)
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(len(second.calls),4)
        self.assertTrue(all(c.cached for c in second.calls))

    def test_session_limit(self):
        os.environ.update(FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='judgment')
        r=self.review()
        self.assertEqual(r.disposition,'awaiting-review')
        self.assertTrue(any('assessment session limit reached' in x for x in r.reasons),r.reasons)
        self.assertEqual(len(self.lines()),6)
        records=self.records_by_assessor()
        self.assertEqual(sorted(records),[1,2,3])
        for rec in records.values():
            self.assertIn('abandoned',rec);self.assertIn('checkpoint',rec)
        before=self.snapshot()
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE'):os.environ.pop(k)
        again=self.review()
        self.assertEqual(len(self.lines()),6)
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(again.disposition,'awaiting-review')

    def test_resume_in_stored_session(self):
        a.blind_turn(self.plan,0,1,self.records,self.cache)
        rec=self.records_by_assessor().get(1,{})
        self.assertIn('checkpoint',rec);self.assertIn('session',rec)
        self.assertNotIn('judgment',rec);self.assertNotIn('abandoned',rec)
        count=len(self.lines())
        r=self.review()
        after=self.lines()[count:]
        mine=[l for l in after if l['header'].get('assessor')=='1']
        self.assertEqual(len(mine),1)
        self.assertEqual(mine[0]['header']['purpose'],'judgment')
        self.assertEqual(mine[0]['argv'][mine[0]['argv'].index('--resume')+1],rec['session'])
        self.assertEqual(Path(mine[0]['cwd']).resolve(),Path(rec['sessionDir']).resolve())
        self.assertEqual(r.disposition,'reviewed')

    def test_retry_after_failed_blind_turn(self):
        os.environ.update(FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='blind')
        r=self.review()
        self.assertEqual(r.disposition,'awaiting-review')
        rec=self.records_by_assessor().get(1,{})
        self.assertEqual(rec.get('attempts'),1)
        self.assertNotIn('checkpoint',rec)
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE'):os.environ.pop(k)
        r=self.review()
        blind=self.of('blind',1)
        self.assertEqual(len(blind),2)
        self.assertEqual(blind[0]['stdin'],blind[1]['stdin'])
        self.assertNotEqual(blind[0]['cwd'],blind[1]['cwd'])
        self.assertEqual(r.disposition,'reviewed')

    def test_assessment_identity(self):
        group=self.plan['groups'][0]
        base=(a.assessment_id(self.plan,group),review_id(self.plan,group))
        purpose=copy.deepcopy(self.plan);purpose['groups'][0]['controlPurpose']='Another stated role.'
        sense=copy.deepcopy(self.plan);sense['vocabulary']['sense']='writes (another gloss)'
        for changed in (purpose,sense):
            self.assertNotEqual(a.assessment_id(changed,changed['groups'][0]),base[0])
            self.assertEqual(review_id(changed,changed['groups'][0]),base[1])
        self.review();count=len(self.lines())
        self.review(purpose)
        self.assertGreater(len(self.lines()),count)

    def test_stop_between_cache_and_checkpoint(self):
        original=a.update_record
        def stop_at_checkpoint(path,record):
            if 'checkpoint' in record:raise RuntimeError('stopped')
            return original(path,record)
        with mock.patch.object(a,'update_record',stop_at_checkpoint):
            with self.assertRaises(RuntimeError):a.blind_turn(self.plan,0,1,self.records,self.cache)
        r=self.review()
        self.assertEqual(len(self.of('blind',1)),1)
        aid=a.assessment_id(self.plan,self.plan['groups'][0])
        first=(self.records/'sessions'/('%s-1-1'%aid)).resolve()
        self.assertEqual(Path(self.of('blind',1)[0]['cwd']).resolve(),first)
        self.assertEqual(Path(self.of('judgment',1)[0]['cwd']).resolve(),first)
        rec=self.records_by_assessor()[1]
        self.assertEqual(rec['attempts'],1)
        self.assertEqual(Path(rec['sessionDir']).resolve(),first)
        self.assertNotIn('pending',rec)
        self.assertEqual(r.disposition,'reviewed')

    def test_attempt_limit_after_stop(self):
        os.environ.update(FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='blind')
        a.blind_turn(self.plan,0,1,self.records,self.cache)
        self.assertEqual(self.records_by_assessor()[1]['attempts'],1)
        with mock.patch.object(a.agents,'claude',side_effect=RuntimeError('stopped')):
            with self.assertRaises(RuntimeError):a.blind_turn(self.plan,0,1,self.records,self.cache)
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE'):os.environ.pop(k)
        count=len(self.lines())
        got=a.blind_turn(self.plan,0,1,self.records,self.cache)
        self.assertEqual(got.status,'abandoned')
        self.assertIn('attempt limit',got.reason)
        self.assertEqual(len(self.lines()),count)

    def test_malformed_blind_keeps_call(self):
        self.fix({'blind píše short 1':'I will not answer.'})
        self.review()
        rec=self.records_by_assessor()[1]
        self.assertIn('abandoned',rec)
        self.assertEqual(rec['calls'],[{'provider':'claude','purpose':'blind','unit':'píše'}])

    def test_malformed_judgment_keeps_calls(self):
        self.fix({'judgment píše short 1':'not json'})
        self.review()
        rec=self.records_by_assessor()[1]
        self.assertIn('abandoned',rec)
        self.assertEqual([c['purpose'] for c in rec['calls']],['blind','judgment'])

    def test_abandoned_replay_reuses(self):
        self.fix({'blind píše short 1':'I will not answer.'})
        first=self.review();before=self.snapshot();count=len(self.lines())
        self.assertEqual(first.disposition,'reviewed')
        second=self.review()
        self.assertEqual(len(self.lines()),count)
        self.assertEqual(self.snapshot(),before)
        mine=[x for x in second.assessments if x.assessor==1][0]
        self.assertEqual(len(mine.calls),1)
        self.assertTrue(mine.calls[0].cached)

if __name__=='__main__':unittest.main()
