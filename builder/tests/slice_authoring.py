"""`vocab author-slice` end to end through the fake agents. Every sentence is a synthetic test fixture."""
import argparse,json,os,random,sys,tempfile,unittest
from pathlib import Path
from unittest import mock
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE/'fixtures'))
import agents
import author_report
import authoring_scenario as sc
import slice_scenario as ss
from form_coverage import GroupStatus

META=dict(url='https://example.test/synthetic/písať',edition='synthetic',retrieved='2026-12-31')
DEFERRED_REASON='drafting incomplete: deferred: request budget; a rerun retries'

def form_report(form,tag,groups,calls=(),set_aside=()):
    """A per-form report as author_form.form_report gives it. groups: {number: (status, ...)}."""
    senses=[dict(id='s'+n,number=n,gloss='gloss '+n) for n in groups]
    rows=[dict(sense='s'+n,form=form,tag=tag,status=st[0] if st else 'uncovered',reason='' if st else 'not attempted')
          for n,st in groups.items()]
    coverage=dict(edition='synthetic',senses=senses,notes=[],rows=rows,outOfScope=[])
    statuses={n:tuple(GroupStatus('%s-%s-%d'%(form,n,i),('short','authentic','extra')[i%3],s,(() if s=='admitted' else ('reason %d'%i,)))
                      for i,s in enumerate(st)) for n,st in groups.items()}
    drafts={n:dict(name='%s · %s · %s'%('písať',form,n),source=dict(basis=dict(kind='verbatim'))) for n,st in groups.items() if st}
    return author_report.report('písať',form,tag,META,coverage,drafts,statuses,calls,False,[],False,set_aside=set_aside)

class SliceAuthoring(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.store=self.root/'store';self.inputs=ss.write_inputs(self.root/'inputs')
        self.env=ss.environment(self.inputs)
    def tearDown(self):self.tmp.cleanup()
    def lines(self):
        log=self.inputs['log']
        return [json.loads(l) for l in log.read_text(encoding='utf-8').splitlines()] if log.exists() else []
    def run_slice(self,*extra,env=None,**kw):
        return ss.author_slice(self.store,self.inputs,*extra,env=env or self.env,**kw)
    def report(self,*extra,env=None,**kw):
        done=self.run_slice(*extra,env=env,**kw)
        self.assertEqual(done.returncode,0,done.stderr)
        return json.loads(done.stdout)
    def statuses(self,report):
        return {(f['form'],m['number']):m['status'] for f in report['forms'] for m in f['meanings']}
    def in_process(self,clock,**kw):
        import author_slice
        a=argparse.Namespace(**dict(dict(lemma=ss.LEMMA,slice=ss.SLICE,sense=['1'],senses=sc.SENSES,
                                         morphology=self.inputs['morphology'],treebank=[self.inputs['treebank']],
                                         deadline_seconds=1140.0,request_timeout=600,replay_only=False),**kw))
        with mock.patch.dict(os.environ,self.env):
            return author_slice.run(a,{},self.store,clock=clock)
    def shared_deadline_run(self):
        return self.in_process(lambda:0.0 if not self.lines() else 10_000.0)

    def test_slice_report_fields(self):
        one=form_report('píšem','VKesa+',{'1':('admitted','exhausted'),'2':()},set_aside=[dict(sense='1',sourceId='x',text='t')])
        two=form_report('píšeš','VKesb+',{'1':('admitted','awaiting-review'),'2':('admitted',)})
        r=author_report.slice_report('písať','present',META,[one,two],(),False,False)
        self.assertEqual(r.get('produced'),one['produced']+two['produced'])
        self.assertEqual(r['produced'],['písať · píšem · 1','písať · píšeš · 1','písať · píšeš · 2'])
        for key in ('admitted','exhausted','remaining','setAside'):
            self.assertTrue(r[key],key)
            for entry in r[key]:self.assertIn((entry['form'],entry['tag']),{('píšem','VKesa+'),('píšeš','VKesb+')},key)
        self.assertEqual([(a['form'],a['sense']) for a in r['admitted']],[('píšem','1'),('píšeš','1'),('píšeš','2')])
        self.assertEqual([f['form'] for f in r['forms']],['píšem','píšeš'])
        self.assertEqual(len(r['coverage']['rows']),4)
        self.assertEqual(r['coverage']['senses'],one['coverage']['senses'])
        self.assertEqual((r['lemma'],r['slice'],r['url'],r['edition']),('písať','present',META['url'],META['edition']))
        self.assertIs(r['renderDeferred'],False)

    def test_cli_six_forms(self):
        r=self.report('--sense','1','--sense','2')
        self.assertEqual([f['form'] for f in r['forms']],list(ss.SPELLINGS))
        for f in r['forms']:self.assertEqual([m['number'] for m in f['meanings']],['1','2'])
        self.assertTrue((self.store/'reports'/'písať-present.json').is_file())
        for spelling,tag,_,_ in ss.PRESENT:
            self.assertTrue((self.store/'reports'/('písať-%s-%s.json'%(spelling,tag))).is_file(),spelling)
        lines=self.lines()
        drafted={l['header'].get('unit') for l in lines if l['header'].get('purpose')=='draft'}
        self.assertEqual(drafted,set(ss.SPELLINGS))
        self.assertEqual(r['requests']['total'],len(lines))
        for spelling,tag,_,_ in ss.PRESENT:
            count=sum(l['header'].get('unit')==spelling for l in lines)
            own=json.loads((self.store/'reports'/('písať-%s-%s.json'%(spelling,tag))).read_text(encoding='utf-8'))
            for rep in (r,own):
                used=rep['requests']['per_form'][spelling]
                self.assertEqual(used['codex']+used['claude'],count,spelling)
        self.assertEqual(set(self.statuses(r).values()),{'admitted'})

    def test_replay(self):
        first=self.report('--sense','1','--sense','2')
        count=len(self.lines())
        second=self.report('--sense','1','--sense','2','--replay-only')
        self.assertEqual(len(self.statuses(first)),12)
        self.assertEqual(len(self.lines()),count)
        self.assertEqual(self.statuses(second),self.statuses(first))
        self.assertEqual(second['requests']['total'],0)

    def test_zero_deadline(self):
        r=self.report('--sense','1','--sense','2','--deadline-seconds','0')
        self.assertIs(r.get('deferred'),True)
        self.assertEqual(self.lines(),[])
        self.assertEqual(len(r['forms']),6)

    def test_shared_deadline(self):
        r=self.shared_deadline_run()
        lines=self.lines()
        self.assertEqual([(l['header'].get('purpose'),l['header'].get('unit')) for l in lines],[('draft','píšem')])
        self.assertTrue(r['deferred'])
        self.assertEqual([f['form'] for f in r['forms']],list(ss.SPELLINGS))
        for f in r['forms'][1:]:
            self.assertEqual([(m['number'],m['status'],m['reason']) for m in f['meanings']],[('1','uncovered',DEFERRED_REASON)])

    def test_later_form_provider_failure(self):
        self.shared_deadline_run()
        drafts=sum(l['header'].get('purpose')=='draft' for l in self.lines())
        done=self.run_slice('--sense','1',env=dict(self.env,VOCAB_CODEX=str(self.root/'no-codex')))
        self.assertEqual(done.returncode,1,done.stdout)
        stop=json.loads(done.stderr)
        self.assertIn('could not start',stop['problem'])
        self.assertEqual(sum(l['header'].get('purpose')=='draft' for l in self.lines()),drafts)
        judged=sum(l['header'].get('unit')=='píšem' and l['header'].get('purpose')!='draft' for l in self.lines())
        self.assertGreater(judged,0)
        used=stop['requests']['per_form']['píšem']
        self.assertEqual(used['claude'],judged)

    def test_senses_file(self):
        bad=self.root/'bad.json';bad.write_text('{"senses": 3}',encoding='utf-8')
        for path in (self.root/'missing.json',bad):
            done=self.run_slice('--sense','1',senses_file=path)
            self.assertEqual(done.returncode,1,path)
            self.assertTrue(json.loads(done.stderr)['problem'],path)
            self.assertFalse((self.store/'reports').exists(),path)

    def test_no_present_forms(self):
        self.inputs=ss.write_inputs(self.root/'none',rows=ss.NO_PRESENT_ROWS)
        done=self.run_slice('--sense','1',env=ss.environment(self.inputs))
        self.assertEqual(done.returncode,1,done.stdout)
        self.assertIn('the morphology has no present-tense forms of písať',json.loads(done.stderr)['problem'])

    def test_large_slice_report(self):
        rnd=random.Random(5)
        statuses=('admitted','exhausted','awaiting-review','not-admitted')
        forms=[('f%03d'%i,'VKesa+') for i in range(200)]
        calls=tuple(agents.Call(rnd.choice(('codex','claude')),'draft',forms[i%200][0],rnd.random()<0.2) for i in range(20000))
        reports=[form_report(f,t,{str(n):tuple(rnd.choice(statuses) for _ in range(3)) for n in range(1,6)},
                             tuple(c for c in calls if c.unit==f),
                             [dict(sense='1',sourceId='%s-%d'%(f,k),text='t') for k in range(10)])
                 for f,t in forms]
        r=author_report.slice_report('písať','present',META,reports,calls,False,False)
        self.assertEqual(r.get('requests',{}).get('total'),sum(c.started and not c.cached for c in calls))
        for f,_ in forms:
            mine=[c for c in calls if c.unit==f and not c.cached]
            self.assertEqual(r['requests']['per_form'][f]['codex']+r['requests']['per_form'][f]['claude'],len(mine))
        self.assertEqual(len(r['admitted']),sum(len(rep['admitted']) for rep in reports))
        self.assertEqual(len(r['setAside']),2000)

if __name__=='__main__':unittest.main()
