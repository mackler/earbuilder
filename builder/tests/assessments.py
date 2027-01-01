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

def outcome_of(thunk):
    """The result of thunk, or the exception it raised, so an escape fails an assertion."""
    try:return thunk()
    except Exception as e:return e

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
        return [l for l in self.lines() if (purpose is None or l['header'].get('purpose')==purpose) and (assessor is None or l['header'].get('assessor')==str(assessor))]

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

    def test_review_after_preparation_change(self):
        from receipt_identity import preparation_change
        self.assertEqual(self.review().disposition,'reviewed')
        before=len(self.lines())
        originals={f:f.read_bytes() for f in self.record_files()}
        ids={json.loads(b)['assessment_id'] for b in originals.values()}
        changed,errors=preparation_change()
        self.assertEqual(errors,())
        second=self.review(changed)
        self.assertEqual(second.disposition,'reviewed')
        added=self.lines()[before:]
        self.assertEqual(sorted((l['header'].get('purpose'),l['header'].get('assessor')) for l in added),
                         [('blind','1'),('blind','2'),('judgment','1'),('judgment','2')])
        new_aid=a.assessment_id(changed,changed['groups'][0])
        self.assertNotIn(new_aid,ids)
        for n in (1,2):
            path=a.record_path(self.records,new_aid,n)
            self.assertTrue(path.is_file(),path)
            record=json.loads(path.read_text())
            self.assertEqual(record['assessment_id'],new_aid)
            self.assertEqual(record['assessor'],n)
            self.assertIn('judgment',record)
            self.assertIn('checkpoint',record)
        for f,b in originals.items():
            self.assertTrue(f.is_file(),f)
            self.assertEqual(f.read_bytes(),b,f)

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

    def judged_steps(self,plan):
        import agents
        group=plan['groups'][0]
        mapping={'x%d'%i:item['id'] for i,item in enumerate(group['items'])}
        prompt=a.judgment_prompt(agents.header('judgment','písať','short',1),plan,group,mapping,{k:'?' for k in mapping})
        return prompt,a.reply_value(prompt)['steps']

    def test_judgment_prompt_carries_contrasts(self):
        prompt,steps=self.judged_steps(self.plan)
        self.assertEqual(steps,[{'text':st['text'],'contrast':st['contrast']} for st in self.plan['steps']])
        self.assertIn('The learner hears both the text and the contrast of every preparation step',prompt)

    def test_many_steps(self):
        plan=copy.deepcopy(self.plan)
        plan['steps']=[dict(plan['steps'][0],text='krok %d'%n,contrast='kontrast %d'%n) for n in range(200)]
        plan['steps'][-1]['contrast']='k'*10000
        _,steps=self.judged_steps(plan)
        self.assertEqual(len(steps),200)
        self.assertEqual(steps,[{'text':st['text'],'contrast':st['contrast']} for st in plan['steps']])
        self.assertEqual(len(steps[-1]['contrast']),10000)
        changed=copy.deepcopy(plan);changed['steps'][-1]['contrast']='l'*10000
        group,cgroup=plan['groups'][0],changed['groups'][0]
        self.assertNotEqual(a.assessment_id(changed,cgroup),a.assessment_id(plan,group))
        self.assertEqual(review_id(changed,cgroup),review_id(plan,group))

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

    def test_exhausted_budget_defers_without_attempts(self):
        import agents,form_coverage as fc
        spent=agents.RequestBudget(deadline=0,request_timeout=10,clock=lambda:5)
        r=a.review_group(self.plan,0,self.records,self.cache,spent)
        self.assertEqual(self.lines(),[])
        for rec in self.records_by_assessor().values():self.assertEqual(rec['attempts'],0)
        self.assertEqual(fc.group_status('short',r).status,'awaiting-review')
        self.assertTrue(any('deferred: request budget' in x for x in r.reasons),r.reasons)
        again=a.review_group(self.plan,0,self.records,self.cache,agents.UNLIMITED)
        self.assertEqual(again.disposition,'reviewed')
        self.assertEqual(sum(x.status=='complete' for x in again.assessments),2)

    def test_budget_for_one_turn_defers_judgment(self):
        import agents
        allowed=iter([True])
        class One:
            request_timeout=agents.TIMEOUT
            def allows(self):return next(allowed,False)
        r=a.review_group(self.plan,0,self.records,self.cache,One())
        self.assertEqual([l['header']['purpose'] for l in self.lines()],['blind'])
        rec=self.records_by_assessor()[1]
        self.assertIn('checkpoint',rec);self.assertNotIn('judgment',rec);self.assertNotIn('abandoned',rec)
        self.assertEqual(r.disposition,'awaiting-review')
        count=len(self.lines())
        a.review_group(self.plan,0,self.records,self.cache,agents.UNLIMITED)
        judgment=[l for l in self.lines()[count:] if l['header'].get('assessor')=='1']
        self.assertEqual([l['header']['purpose'] for l in judgment],['judgment'])
        self.assertEqual(judgment[0]['argv'][judgment[0]['argv'].index('--resume')+1],rec['session'])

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

    def test_unresumable_stored_session(self):
        a.blind_turn(self.plan,0,1,self.records,self.cache)
        path=a.record_path(self.records,a.assessment_id(self.plan,self.plan['groups'][0]),1)
        rec=json.loads(path.read_text(encoding='utf-8'));rec['session']='a'+chr(0)+'b'
        path.write_text(json.dumps(rec))
        r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        mine=[x for x in r.assessments if x.assessor==1][0]
        self.assertEqual(mine.status,'abandoned')
        self.assertIn('judgment turn failed',mine.reason)
        self.assertFalse(self.of('judgment',1))
        self.assertFalse([c for c in mine.calls if c.purpose=='judgment' and c.started and not c.cached])
        self.assertEqual([x.status for x in r.assessments if x.assessor>1],['complete','complete'])
        self.assertEqual(r.disposition,'reviewed')

    def test_unusable_blind_answer_abandons(self):
        self.fixture.write_text(json.dumps({'blind píše short':{'fakeAnswers':'Áno'+chr(0xD800)}}))
        r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        self.assertEqual(r.disposition,'awaiting-review')
        self.assertIn('assessment session limit reached',r.reasons)
        self.assertEqual([x.status for x in r.assessments],['abandoned']*3)
        for x in r.assessments:self.assertIn('unusable text at',x.reason)
        for rec in self.records_by_assessor().values():
            self.assertEqual([c['purpose'] for c in rec['calls']],['blind'])
        self.assertEqual(len(self.of('blind')),3);self.assertFalse(self.of('judgment'))
        before=self.snapshot();count=len(self.lines())
        self.review()
        self.assertEqual(len(self.lines()),count);self.assertEqual(self.snapshot(),before)

    def test_unusable_judgment_reason_abandons(self):
        self.fixture.write_text(json.dumps({'judgment píše short':{'fakeJudgment':{'reason':'ok'+chr(0xD800)}}}))
        r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        self.assertEqual(r.disposition,'awaiting-review')
        self.assertEqual([x.status for x in r.assessments],['abandoned']*3)
        for x in r.assessments:self.assertIn('unusable text at',x.reason)
        for rec in self.records_by_assessor().values():
            self.assertIn('checkpoint',rec)
            self.assertEqual([c['purpose'] for c in rec['calls']],['blind','judgment'])
        self.assertEqual(len(self.lines()),6)
        before=self.snapshot()
        self.review()
        self.assertEqual(len(self.lines()),6);self.assertEqual(self.snapshot(),before)

    # Storage failures and malformed records (S33) ------------------------------
    def aid(self):return a.assessment_id(self.plan,self.plan['groups'][0])
    def main_path(self):return a.record_path(self.records,self.aid(),1)
    def elsewhere(self,name,run):
        """Run run(records, cache) in a separate store and return assessor 1's record from it."""
        records,cache=self.root/(name+'-records'),self.root/(name+'-cache')
        run(records,cache)
        return json.loads(a.record_path(records,self.aid(),1).read_text(encoding='utf-8'))
    def only_on(self,key):
        """An os.replace that refuses a temporary file whose text holds key, and otherwise replaces."""
        real=os.replace
        def replace(src,dst):
            if key in Path(src).read_text(encoding='utf-8'):raise PermissionError('replace denied')
            return real(src,dst)
        return replace
    def assessor(self,review,n):return [x for x in review.assessments if x.assessor==n][0]

    def test_unusable_record_kept(self):
        judged=self.elsewhere('judged',lambda r,c:a.review_group(self.plan,0,r,c))
        os.environ['FAKE_AGENT_EXIT']='1'
        unchecked=self.elsewhere('failed',lambda r,c:a.blind_turn(self.plan,0,1,r,c))
        os.environ.pop('FAKE_AGENT_EXIT')
        checkpointed=self.elsewhere('checkpointed',lambda r,c:a.blind_turn(self.plan,0,1,r,c))
        self.fix({'blind píše short 1':'not json'})
        abandoned=self.elsewhere('abandoned',lambda r,c:a.review_group(self.plan,0,r,c))
        self.fix({})
        def altered(record,change):
            value=copy.deepcopy(record);change(value);return json.dumps(value).encode()
        def swap_mapping(v):
            keys=sorted(v['mapping']);v['mapping'][keys[0]]=v['mapping'][keys[1]]
        def drop_answer(v):v['answers'].pop(sorted(v['answers'])[0])
        def unknown_item(v):v['mapping'][sorted(v['mapping'])[0]]='no-such-item'
        def empty_aliases(v):v['aliases']={};v['mapping']={}
        def unusable_reason(v):v['abandoned']='x'+chr(0xD800)
        aid=self.aid()
        def other_session_dir(v):v['sessionDir']=str(Path(v['sessionDir']).with_name('%s-2-1'%aid))
        def no_checkpoint(v):
            for k in ('checkpoint','session','sessionDir','answers'):v.pop(k)
        def alias_of_unknown_item(v):
            item=sorted(v['aliases'])[0];alias=v['aliases'].pop(item)
            v['aliases']['no-such-item']=alias;v['mapping'][alias]='no-such-item'
        contents={'undecodable':b'\xff\xfe','truncated':b'{"assessment_id": ','list':b'[]',
                  'wrong shape':b'{"assessment_id": "x"}',
                  'judgment empty':altered(judged,lambda v:v.update(judgment={})),
                  'calls empty object':altered(judged,lambda v:v.update(calls=[{}])),
                  'mapping not inverse':altered(judged,swap_mapping),
                  'pending empty':altered(unchecked,lambda v:v.update(pending={})),
                  'answers lack an alias':altered(judged,drop_answer),
                  'aliases empty':altered(checkpointed,empty_aliases),
                  'mapping to unknown item':altered(checkpointed,unknown_item),
                  'unusable abandoned reason':altered(abandoned,unusable_reason),
                  'alias of an unknown item':altered(checkpointed,alias_of_unknown_item),
                  'assessment_id of another assessment':altered(judged,lambda v:v.update(assessment_id='0'*64)),
                  'review_id of another group':altered(judged,lambda v:v.update(review_id='other')),
                  'record of another assessor':altered(judged,lambda v:v.update(assessor=2)),
                  'session directory of another assessor':altered(judged,other_session_dir),
                  'judgment without checkpoint':altered(judged,no_checkpoint),
                  'judgment without its turns':altered(judged,lambda v:v.update(calls=[])),
                  'blank session':altered(judged,lambda v:v.update(session='  ')),
                  'attempts above the limit':altered(checkpointed,lambda v:v.update(attempts=a.MAX_BLIND_ATTEMPTS+1)),
                  'negative attempts':altered(unchecked,lambda v:v.update(attempts=-1)),
                  'pending attempt above the limit':altered(unchecked,lambda v:v.update(pending={'attempt':a.MAX_BLIND_ATTEMPTS+1,
                      'sessionDir':str(self.records/'sessions'/('%s-1-%d'%(aid,a.MAX_BLIND_ATTEMPTS+1)))})),
                  'pending attempt zero':altered(unchecked,lambda v:v.update(pending={'attempt':0,
                      'sessionDir':str(self.records/'sessions'/('%s-1-0'%aid))}))}
        for name,content in contents.items():
            with self.subTest(content=name):
                self.records.mkdir(parents=True,exist_ok=True)
                path=self.main_path();path.write_bytes(content)
                count=len(self.lines())
                r=outcome_of(lambda:self.review())
                self.assertIsInstance(r,a.GroupReview)
                self.assertEqual(r.disposition,'awaiting-review')
                mine=self.assessor(r,1)
                self.assertEqual(mine.status,'incomplete')
                self.assertIn(str(path),mine.reason)
                mine.reason.encode('utf-8')
                json.dumps(r.reasons,ensure_ascii=False).encode('utf-8')
                self.assertEqual(path.read_bytes(),content)
                self.assertEqual(len(self.lines()),count)
                if name=='alias of an unknown item':
                    self.assertIn('aliases do not fit the items of the assessed group',mine.reason)
                if name=='attempts above the limit':
                    self.assertIn('attempts must be from 0 to',mine.reason)

    def test_session_dir_check_is_bounded(self):
        child='''
import json,resource,sys,tempfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(256*2**20,256*2**20))
sys.path.insert(0,%r)
import assessment
aid='a'*64
record={'assessment_id':aid,'review_id':'r','assessor':1,'attempts':10**12,'aliases':{'i':'x'},
        'mapping':{'x':'i'},'calls':[],'checkpoint':'t','session':'s','sessionDir':'/s/'+aid+'-1-1'}
expected=assessment.Expected(aid,'r',1,('i',))
fits=assessment.record_fits(record,expected)
with tempfile.TemporaryDirectory() as t:
    path=Path(t)/'r.json';path.write_text(json.dumps(record))
    loaded=assessment.load_record(path,expected)
print(json.dumps([fits,getattr(loaded,'reason',repr(loaded))]))
'''%str(HERE.parent)
        import subprocess
        try:
            done=subprocess.run([sys.executable,'-c',child],capture_output=True,text=True,timeout=60)
        except subprocess.TimeoutExpired:
            self.fail('the session-directory check did not finish within 60 seconds')
        self.assertEqual(done.returncode,0,done.stderr)
        fits,reason=json.loads(done.stdout.splitlines()[-1])
        self.assertIsNone(fits)
        self.assertIn('attempts must be from 0 to 2',reason)

    def test_session_dir_names_as_before(self):
        aid='b'*64;other='c'*64
        suffixes=[str(n) for n in range(0,5)]+['01','+1',' 1','\u0661','1x','','9'*5000]
        names=['%s-1-%s'%(aid,x) for x in suffixes]+['%s-2-1'%aid,'%s-1-1'%other]
        expected=a.Expected(aid,'r',1,('i',))
        wrong=[]
        for attempts in (0,1,2):
            old={'%s-%d-%d'%(aid,1,n) for n in range(1,attempts+1)}
            for name in names:
                record={'assessment_id':aid,'review_id':'r','assessor':1,'attempts':attempts,'aliases':{'i':'x'},
                        'mapping':{'x':'i'},'calls':[],'checkpoint':'t','session':'s','sessionDir':'/s/'+name}
                want=None if name in old else 'sessionDir does not belong to this assessor'
                got=a.record_fits(record,expected)
                if got!=want:wrong.append((attempts,name[64:80],got,want))
        self.assertEqual(wrong,[])

    def test_duplicated_evidence_refused(self):
        judged=self.elsewhere('judged',lambda r,c:a.review_group(self.plan,0,r,c))
        content=json.dumps(judged).encode()
        one,two=a.record_path(self.records,self.aid(),1),a.record_path(self.records,self.aid(),2)
        self.records.mkdir(parents=True,exist_ok=True)
        one.write_bytes(content);two.write_bytes(content)
        count=len(self.lines())
        r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        self.assertEqual(r.disposition,'awaiting-review')
        first,second=self.assessor(r,1),self.assessor(r,2)
        self.assertEqual(first.status,'complete')
        self.assertFalse([c for c in first.calls if c.started])
        self.assertEqual(second.status,'incomplete')
        self.assertIn(str(two),second.reason);self.assertIn('assessor does not match',second.reason)
        self.assertEqual(a.receipt(r),())
        self.assertEqual(len(self.lines()),count)
        self.assertEqual((one.read_bytes(),two.read_bytes()),(content,content))

    def test_record_directory_unusable(self):
        self.records.write_text('a file, not a directory')
        r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        mine=self.assessor(r,1)
        self.assertEqual(mine.status,'incomplete')
        self.assertEqual(mine.calls,())
        self.assertEqual(self.lines(),[])

    def test_creation_leaves_no_record(self):
        with mock.patch.object(a.os,'link',side_effect=OSError('link denied')):
            r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        mine=self.assessor(r,1)
        self.assertEqual(mine.status,'incomplete')
        self.assertIn('link denied',mine.reason)
        self.assertFalse(self.main_path().exists())
        self.assertEqual(list(self.records.glob('*.part')),[])
        self.assertEqual(self.lines(),[])

    def test_creation_cleanup_failure_after_link(self):
        with mock.patch.object(a.Path,'unlink',side_effect=PermissionError('unlink denied')):
            r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        self.assertEqual(r.disposition,'awaiting-review')
        mine=self.assessor(r,1)
        self.assertEqual(mine.status,'incomplete')
        self.assertEqual(mine.calls,())
        self.assertIn(str(self.main_path()),mine.reason);self.assertIn('unlink denied',mine.reason)
        self.assertTrue(self.main_path().exists())
        rec=json.loads(self.main_path().read_text(encoding='utf-8'))
        self.assertEqual((rec['assessor'],rec['attempts']),(1,0))
        self.assertEqual(len(list(self.records.glob('*.part'))),1)
        self.assertEqual(self.lines(),[])
        again=self.review()
        self.assertEqual(again.disposition,'reviewed')
        self.assertEqual(self.records_by_assessor()[1]['aliases'],rec['aliases'])

    def test_creation_link_and_cleanup_failure(self):
        with mock.patch.object(a.os,'link',side_effect=OSError('link denied')), \
             mock.patch.object(a.Path,'unlink',side_effect=PermissionError('unlink denied')):
            r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        mine=self.assessor(r,1)
        self.assertEqual(mine.status,'incomplete')
        self.assertIn('link denied',mine.reason);self.assertIn('unlink denied',mine.reason)
        self.assertLess(mine.reason.index('link denied'),mine.reason.index('unlink denied'))
        self.assertFalse(self.main_path().exists())
        self.assertEqual(self.lines(),[])

    def test_pending_write_failure(self):
        os.environ.update(FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='blind')
        self.review()
        self.assertEqual(self.records_by_assessor()[1]['attempts'],1)
        before=self.main_path().read_bytes();count=len(self.lines())
        with mock.patch.object(a.os,'replace',side_effect=PermissionError('replace denied')), \
             mock.patch.object(a.Path,'unlink',side_effect=PermissionError('unlink denied')):
            r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        mine=self.assessor(r,1)
        self.assertEqual(mine.status,'incomplete')
        self.assertIn('replace denied',mine.reason);self.assertIn('unlink denied',mine.reason)
        self.assertLess(mine.reason.index('replace denied'),mine.reason.index('unlink denied'))
        self.assertEqual(len(self.lines()),count)
        self.assertEqual(self.main_path().read_bytes(),before)

    def test_checkpoint_write_failure_recovers(self):
        with mock.patch.object(a.os,'replace',self.only_on('"checkpoint"')):
            got=outcome_of(lambda:a.blind_turn(self.plan,0,1,self.records,self.cache))
        self.assertIsInstance(got,a.Assessment)
        self.assertEqual(got.status,'incomplete')
        self.assertEqual([(c.purpose,c.started,c.cached) for c in got.calls],[('blind',True,False)])
        self.assertEqual(len(self.of('blind',1)),1)
        rec=self.records_by_assessor()[1]
        self.assertIn('pending',rec);self.assertNotIn('checkpoint',rec)
        r=self.review()
        self.assertEqual(len(self.of('blind',1)),1)
        first=(self.records/'sessions'/('%s-1-1'%self.aid())).resolve()
        self.assertEqual(Path(self.of('judgment',1)[0]['cwd']).resolve(),first)
        self.assertEqual(r.disposition,'reviewed')

    def test_judgment_write_failure_keeps_calls(self):
        with mock.patch.object(a.os,'replace',self.only_on('"judgment"')):
            r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        self.assertEqual(r.disposition,'awaiting-review')
        mine=self.assessor(r,1)
        self.assertEqual(mine.status,'incomplete')
        self.assertEqual([(c.purpose,c.started,c.cached) for c in mine.calls],[('blind',True,False),('judgment',True,False)])
        rec=self.records_by_assessor()[1]
        self.assertIn('checkpoint',rec);self.assertNotIn('judgment',rec)
        self.assertEqual([l['header']['purpose'] for l in self.of(None,1)],['blind','judgment'])
        again=self.review()
        self.assertEqual([l['header']['purpose'] for l in self.of(None,1)],['blind','judgment'])
        self.assertEqual([(c.purpose,c.started,c.cached) for c in self.assessor(again,1).calls],[('blind',False,True),('judgment',False,True)])
        self.assertEqual(again.disposition,'reviewed')

    def test_abandon_write_failure_keeps_call(self):
        self.fix({'blind píše short 1':'not json'})
        with mock.patch.object(a.os,'replace',self.only_on('"abandoned"')):
            r=outcome_of(lambda:self.review())
        self.assertIsInstance(r,a.GroupReview)
        self.assertEqual(r.disposition,'awaiting-review')
        mine=self.assessor(r,1)
        self.assertEqual(mine.status,'incomplete')
        self.assertEqual([(c.purpose,c.started) for c in mine.calls],[('blind',True)])
        self.assertIn('could not record it',mine.reason);self.assertIn('replace denied',mine.reason)

if __name__=='__main__':unittest.main()
