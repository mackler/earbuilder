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
import later_slice_scenario as ls
from form_coverage import GroupStatus

META=dict(url='https://example.test/synthetic/písať',edition='synthetic',retrieved='2026-12-31')
DEFERRED_REASON='drafting incomplete: deferred: request budget; a rerun retries'

def form_report(form,tag,groups,calls=(),set_aside=()):
    """A per-form report as author_form.form_report gives it. groups: {number: (status, ...)}."""
    senses=[dict(id='s'+n,number=n,gloss='gloss '+n) for n in groups]
    def levels(st):return [('short','authentic','extra')[i%3] for i,x in enumerate(st) if x=='admitted']
    def plan_fields(n,st):
        return (dict(plan='%s · %s · %s'%('písať',form,n),basis='verbatim',category='dictionary',admittedLevels=levels(st)) if st else
                dict(plan=None,basis=None,category=None,admittedLevels=[]))
    rows=[dict(sense='s'+n,form=form,tag=tag,status=st[0] if st else 'uncovered',reason='' if st else 'not attempted',
               sharedWith=[],**plan_fields(n,st))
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
    def test_malformed_morphology(self):
        bad=self.root/'bad.xz';bad.write_bytes(b'not an xz stream\n')
        done=ss.author_slice(self.store,dict(self.inputs,morphology=bad),env=self.env)
        self.assertTrue(done.stderr.lstrip().startswith('{'),done.stderr[-600:])
        self.assertEqual(done.returncode,1,done.stdout[:300])
        problem=json.loads(done.stderr)['problem']
        for part in ('cannot read the morphology',str(bad)):self.assertIn(part,problem)
        self.assertEqual(self.lines(),[])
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
                                         deadline_seconds=1140.0,request_timeout=600,replay_only=False,publish=None,
                                         piper_python=None,lili=None),**kw))
        with mock.patch.dict(os.environ,self.env):
            return author_slice.run(a,{},self.store,clock=clock)
    def shared_deadline_run(self):
        return self.in_process(lambda:0.0 if not self.lines() else 10_000.0)

    def logs(self):
        runs=self.store/'requests'/'písať'/'runs'
        return [json.loads(f.read_text(encoding='utf-8')) for f in sorted(runs.glob('*.json'))] if runs.is_dir() else []
    def baseline(self):
        path=self.store/'requests'/'písať'/'baseline.json'
        return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else None
    @staticmethod
    def ledger_of(log):
        return agents.ledger([agents.Call(c['provider'],c['purpose'],c['unit'],c['cached'],c['started']) for c in log['calls']])

    def test_each_run_logged(self):
        first=self.report('--sense','1')
        second=self.report('--sense','1','--replay-only')
        logs=self.logs()
        self.assertEqual(len(logs),2)
        self.assertEqual([self.ledger_of(l) for l in logs],[first['requests'],second['requests']])
        self.assertEqual(second['requests']['total'],0);self.assertGreater(second['requests']['reused'],0)
        self.assertEqual({(l['command'],l['scope']) for l in logs},{('author-slice','present')})
        self.assertEqual(self.baseline()['spellings'],[])

    def test_pre_logging_store_stays_unrecorded(self):
        import shutil
        self.report('--sense','1')
        shutil.rmtree(self.store/'requests',ignore_errors=True)
        self.report('--sense','1','--replay-only')
        self.assertEqual(sorted((self.baseline() or {}).get('spellings',[])),sorted(ss.SPELLINGS))
        self.report('--sense','1','--replay-only')
        self.assertEqual(sorted(self.baseline()['spellings']),sorted(ss.SPELLINGS))

    def test_stop_logs_its_calls(self):
        import author_form
        call=agents.Call('codex','draft','píšem',False,True)
        stop=author_form.Stop('provider gone',calls=(call,))
        with mock.patch.object(author_form,'author_unit',side_effect=stop):
            with self.assertRaises(author_form.Stop) as caught:self.in_process(lambda:0.0)
        self.assertIs(caught.exception,stop)
        logs=self.logs()
        self.assertEqual(len(logs),1)
        self.assertEqual(logs[0]['calls'],[dict(provider='codex',purpose='draft',unit='píšem',cached=False,started=True)])

    def test_snapshots_saved(self):
        self.report('--sense','1','--sense','2')
        root=self.store/'outcomes'/'písať'
        def snapshot(spelling,number):return json.loads((root/spelling/('sense-%s.json'%number)).read_text(encoding='utf-8'))
        def expected(spelling,tag,number):
            own=json.loads((self.store/'reports'/('písať-%s-%s.json'%(spelling,tag))).read_text(encoding='utf-8'))
            return next(x for x in author_report.meaning_snapshots(own) if x['sense']==number)
        files=sorted(root.rglob('*.json')) if root.is_dir() else []
        self.assertEqual(len(files),12)
        for spelling,tag,_,_ in ss.PRESENT:
            for n in ('1','2'):self.assertEqual(snapshot(spelling,n),expected(spelling,tag,n),(spelling,n))
        before={s_:snapshot(s_,'2') for s_ in ss.SPELLINGS}
        self.report('--sense','1','--replay-only')
        for spelling,tag,_,_ in ss.PRESENT:
            self.assertEqual(snapshot(spelling,'2'),before[spelling],spelling)
            self.assertEqual(snapshot(spelling,'1'),expected(spelling,tag,'1'),spelling)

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

LISTS=('admitted','exhausted','remaining','unfinished','setAside')

class MeaningSnapshots(unittest.TestCase):
    """author_report.meaning_snapshots: one outcome per meaning of a form report. Pure."""
    def test_two_meanings(self):
        r=form_report('píšem','VKesa+',{'1':('admitted','exhausted'),'2':()},
                      set_aside=[dict(sense='1',sourceId='x',text='t'),dict(sense='2',sourceId='y',text='u')])
        got=author_report.meaning_snapshots(r)
        self.assertEqual(len(got),2)
        one,two=got
        self.assertEqual((one['format'],one['lemma'],one['form'],one['tag'],one['sense'],one['senseId']),
                         ('meaning-outcome-v1','písať','píšem','VKesa+','1','s1'))
        self.assertEqual(one['meaning'],r['meanings'][0])
        for key in LISTS:self.assertEqual(one[key],[e for e in r[key] if e['sense']=='1'],key)
        self.assertEqual([e['level'] for e in one['admitted']],['short'])
        self.assertEqual(len(one['exhausted']),1)
        self.assertEqual({x['sense'] for x in one['rows']},{'s1'})
        self.assertEqual(one['produced'],['písať · píšem · 1'])
        self.assertEqual(two['produced'],[])
        self.assertEqual(two['remaining'],[dict(sense='2',status='uncovered',reason='not attempted')])
        self.assertEqual(two['setAside'],[dict(sense='2',sourceId='y',text='u')])

    def test_large(self):
        import form_coverage as fc
        from paradigm import Paradigm,Unit
        from web_sources import Sense
        unit=Unit('x',tuple('T%03d'%n for n in range(300)))
        senses=tuple(Sense('s%d'%n,str(n),'gloss %d'%n,(),()) for n in range(1,6))
        outcomes={('s%d'%n,'x'):fc.Admitted('plan %d'%n,'verbatim','dictionary',('short',)) for n in range(1,5)}
        coverage=fc.report(Paradigm('písať',(unit,),(),()),senses,outcomes,'synthetic')
        self.assertEqual(len(coverage['rows']),1500)
        statuses={str(n):(GroupStatus('r%d-0'%n,'short','admitted',()),GroupStatus('r%d-1'%n,'authentic',('exhausted','awaiting-review')[n%2],('why',)))
                  for n in range(1,5)}
        drafts={str(n):dict(name='plan %d'%n,source=dict(basis=dict(kind='verbatim'))) for n in range(1,5)}
        set_aside=[dict(sense=str(1+k%5),sourceId='src%d'%k,text='t%d'%k) for k in range(1000)]
        r=author_report.report('písať','x','T000',META,coverage,drafts,statuses,(),False,
                               [dict(sense='3',reason='interrupted')],False,set_aside=set_aside)
        got=author_report.meaning_snapshots(r)
        self.assertEqual([x['sense'] for x in got],['1','2','3','4','5'])
        for key in LISTS:
            for x in got:self.assertTrue(all(e['sense']==x['sense'] for e in x[key]),key)
            self.assertEqual(sorted(json.dumps(e,sort_keys=True) for x in got for e in x[key]),
                             sorted(json.dumps(e,sort_keys=True) for e in r[key]),key)
        for x in got:self.assertTrue(all(row['sense']==x['senseId'] for row in x['rows']))
        self.assertEqual(sum(len(x['rows']) for x in got),1500)
        self.assertEqual(sorted(json.dumps(row,sort_keys=True,ensure_ascii=False) for x in got for row in x['rows']),
                         sorted(json.dumps(row,sort_keys=True,ensure_ascii=False) for row in r['coverage']['rows']))
        self.assertEqual([x['produced'] for x in got],[['plan 1'],['plan 2'],['plan 3'],['plan 4'],[]])

class LaterSliceAuthoring(unittest.TestCase):
    """One author-slice run of the past-tense, imperative and transgressive forms for the class: the tests read it."""
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name)
        cls.store=cls.root/'store';cls.inputs=ls.write_inputs(cls.root/'inputs')
        cls.done=ls.author_slice(cls.store,cls.inputs,'--sense','1')
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def report(self):
        self.assertEqual(self.done.returncode,0,self.done.stderr)
        return json.loads(self.done.stdout)
    def lines(self):
        log=self.inputs['log']
        return [json.loads(l) for l in log.read_text(encoding='utf-8').splitlines()] if log.exists() else []
    def other_run(self,name,*args,rows=ls.ROWS):
        inputs=ls.write_inputs(self.root/name,rows=rows)
        done=ls.author_slice(self.root/(name+'-store'),inputs,*args,env=ls.environment(inputs))
        self.assertEqual(done.returncode,1,done.stdout)
        return json.loads(done.stderr)['problem']

    def test_eight_forms_in_order(self):
        r=self.report()
        self.assertEqual([(f['form'],f['tag']) for f in r['forms']],[(s,ls.REPRESENTATIVE[s]) for s in ls.SPELLINGS])

    def test_reports_saved(self):
        self.report()
        for s in ls.SPELLINGS:
            self.assertTrue((self.store/'reports'/('písať-%s-%s.json'%(s,ls.REPRESENTATIVE[s]))).is_file(),s)
        self.assertTrue((self.store/'reports'/'písať-past-imperative-transgressive.json').is_file())

    def test_each_spelling_drafted_once(self):
        r=self.report()
        lines=self.lines()
        drafted=[l['header'].get('unit') for l in lines if l['header'].get('purpose')=='draft']
        self.assertEqual(sorted(drafted),sorted(ls.SPELLINGS))
        self.assertEqual(len(drafted),8)
        self.assertEqual(r['requests']['total'],len(lines))

    def test_all_admitted(self):
        r=self.report()
        self.assertEqual({m['status'] for f in r['forms'] for m in f['meanings']},{'admitted'})

    def test_rows_cover_every_analysis(self):
        r=self.report()
        for spelling,tags,_,_ in ls.FORMS:
            rows=[x for x in r['coverage']['rows'] if x['form']==spelling]
            self.assertEqual(sorted(x['tag'] for x in rows),sorted(tags),spelling)
            self.assertEqual(len({x['sense'] for x in rows}),1,spelling)
            self.assertEqual(len({x['status'] for x in rows}),1,spelling)
            self.assertEqual(len({x['plan'] for x in rows}),1,spelling)
            for x in rows:self.assertEqual(sorted(x['sharedWith']),sorted(t for t in tags if t!=x['tag']),spelling)
            own=json.loads((self.store/'reports'/('písať-%s-%s.json'%(spelling,ls.REPRESENTATIVE[spelling]))).read_text(encoding='utf-8'))
            self.assertEqual(own['coverage']['rows'],rows,spelling)

    def test_no_forms(self):
        problem=self.other_run('none','--sense','1',rows=ls.NO_FORMS_ROWS)
        self.assertIn('the morphology has no past-tense, imperative or transgressive forms of písať',problem)

    def test_unknown_slice_lists_both(self):
        inputs=ls.write_inputs(self.root/'unknown')
        argv=[sys.executable,str(sc.BUILDER/'vocab'),'--home',str(self.root/'unknown-store'),'author-slice',ls.LEMMA,'past',
              '--senses',str(sc.SENSES),'--morphology',str(inputs['morphology']),'--treebank',str(inputs['treebank']),'--sense','1']
        import subprocess
        done=subprocess.run(argv,capture_output=True,text=True,env=ls.environment(inputs))
        self.assertEqual(done.returncode,1,done.stdout)
        self.assertEqual(json.loads(done.stderr)['problem'],'unknown slice past; known: present, past-imperative-transgressive')

import hashlib,shutil,subprocess
import publish_deck as pd

def word_report(store,morphology):
    argv=[sys.executable,str(sc.BUILDER/'vocab'),'--home',str(store),'word-report','písať','--senses',str(sc.SENSES),
          '--morphology',str(morphology)]
    return subprocess.run(argv,capture_output=True,text=True)

def snapshot(deck):
    return {str(f.relative_to(deck)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(deck.rglob('*')) if f.is_file()}

def slice_deck(root):
    """A písať-free copy of the shipped deck with the slice scenario's inputs beside it, as publish_deck prepares."""
    inputs=pd.prepare(Path(root)/'deck')
    return dict(inputs,**ss.write_inputs(inputs['inputs']))

def publish_options(inputs):
    return ('--publish',str(inputs['out']),'--piper-python',str(HERE/'fixtures'/'fake_piper_python.py'),
            '--lili',str(inputs['voice']))

class SlicePublish(unittest.TestCase):
    """One publication of the slice for the whole class: the tests only read the deck."""
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.inputs=slice_deck(cls.tmp.name);cls.deck=cls.inputs['out']
        sense=sc.senses()[0]
        cls.seeded=dict(sense=sense.id,form='písať',tag='VIe+',status='uncovered',reason='not attempted',sharedWith=[],
                        plan=None,basis=None,category=None,admittedLevels=[])
        existing=json.loads((cls.deck/'coverage.json').read_text(encoding='utf-8')) if (cls.deck/'coverage.json').is_file() else {}
        seeded=dict(existing,**{'písať':dict(edition='synthetic',senses=[dict(id=sense.id,number=sense.number,gloss=sense.gloss)],
                                             notes=[],rows=[cls.seeded],outOfScope=[])})
        (cls.deck/'coverage.json').write_text(json.dumps(seeded,ensure_ascii=False),encoding='utf-8')
        cls.done=ss.author_slice(cls.inputs['store'],cls.inputs,'--sense','1',*publish_options(cls.inputs),
                                 env=pd.environment(cls.inputs))
        cls.first=(cls.deck/'coverage.json').read_bytes()
        cls.again=ss.author_slice(cls.inputs['store'],cls.inputs,'--sense','1','--replay-only',*publish_options(cls.inputs),
                                  env=pd.environment(cls.inputs))
        cls.second=(cls.deck/'coverage.json').read_bytes()
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def setUp(self):self.assertEqual(self.done.returncode,0,self.done.stderr)

    def test_republication_identical(self):
        self.assertEqual(self.again.returncode,0,self.again.stderr)
        self.assertEqual(self.second,self.first)
    def read(self,name):return json.loads((self.deck/name).read_text(encoding='utf-8'))
    def rows(self):return self.read('coverage.json').get('písať',{}).get('rows',[])

    def test_present_rows_published(self):
        self.assertEqual({r['form'] for r in self.rows() if r['tag'].startswith('VK')},set(ss.SPELLINGS))
        self.assertFalse(json.loads(self.done.stdout)['renderDeferred'])

    def test_infinitive_row_kept(self):
        self.assertIn(self.seeded,self.rows())
        self.assertEqual({r['form'] for r in self.rows()},{'písať','písal'}|set(ss.SPELLINGS))

    def coverage(self):return self.read('coverage.json')['písať']

    def test_units_in_word_order(self):
        self.assertEqual([u['form'] for u in self.coverage().get('units',[])],['písať',*ss.SPELLINGS,'písal'])

    def test_out_of_scope_published(self):
        import paradigm
        self.assertEqual(self.coverage()['outOfScope'],
                         [dict(form='nepísať',tag='VIe-',headword='písať',reason=paradigm.NEGATION_REASON)])

    def test_every_analysis_and_meaning_has_a_row(self):
        keys={(r['sense'],r['form'],r['tag']) for r in self.rows()}
        wanted={(sense.id,u['form'],t) for sense in sc.senses() for u in self.coverage().get('units',[]) for t in u['tags']}
        self.assertTrue(wanted,'no units published')
        self.assertLessEqual(wanted,keys)

    def test_word_report_matches_deck(self):
        done=word_report(self.inputs['store'],self.inputs['morphology'])
        self.assertEqual(done.returncode,0,done.stderr)
        rows=json.loads(done.stdout)['coverage'].get('rows',[])
        self.assertTrue(rows,'the word report has no coverage rows')
        deck={(r['sense'],r['form'],r['tag']):r for r in self.rows()}
        for r in rows:self.assertEqual(deck[(r['sense'],r['form'],r['tag'])]['status'],r['status'],(r['sense'],r['form'],r['tag']))
        first=sc.senses()[0].id
        for r in rows:
            if r['sense']==first and r['form'] in ss.SPELLINGS:self.assertEqual(r,deck[(r['sense'],r['form'],r['tag'])])

    def test_plans_and_receipts(self):
        names=[p['name'] for p in self.read('sequences.json') if p.get('vocabulary',{}).get('lemma')=='písať']
        self.assertEqual(sorted(names),sorted('písať · %s · 1'%s for s in ss.SPELLINGS))
        admitted={a['reviewId'] for a in json.loads(self.done.stdout)['admitted']}
        self.assertEqual(len(admitted),12)
        self.assertLessEqual(admitted,set(self.read('reviews.json')))

class SharedCoverageRefresh(unittest.TestCase):
    """author-form completes a spelling author-slice published; every analysis of it then shows the new outcome."""
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        inputs=cls.inputs=pd.prepare(Path(cls.tmp.name)/'deck',write_inputs=lambda d:ls.write_inputs(d,rows=ls.PISAL_ROWS))
        cls.deck,store=inputs['out'],inputs['store']
        sense=sc.senses()[0]
        cls.seeded=dict(sense=sense.id,form='písať',tag='VIe+',status='uncovered',reason='not attempted',sharedWith=[],
                        plan=None,basis=None,category=None,admittedLevels=[])
        existing=json.loads((cls.deck/'coverage.json').read_text(encoding='utf-8')) if (cls.deck/'coverage.json').is_file() else {}
        seeded=dict(existing,**{'písať':dict(edition='synthetic',senses=[dict(id=sense.id,number=sense.number,gloss=sense.gloss)],
                                             notes=[],rows=[cls.seeded],outOfScope=[])})
        (cls.deck/'coverage.json').write_text(json.dumps(seeded,ensure_ascii=False),encoding='utf-8')
        cls.slice=ls.author_slice(store,inputs,'--sense','1','--sense','2',*publish_options(inputs),
                                  env=pd.environment(inputs,FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='blind'))
        cls.after_slice=cls.rows()
        cls.after_slice_plans=cls.plans()
        def complete(tag,sense):
            done=ls.author_form(store,inputs,'písal',tag,'--sense',sense,*publish_options(inputs),env=pd.environment(inputs))
            rows=cls.rows()
            browser=subprocess.run(['node',str(HERE/'player-browser.cjs')],capture_output=True,text=True,
                                   env=dict(os.environ,PLAYER_BROWSER_ONLY='sharedCoverage',LISTENING_DECK=str(cls.deck)))
            return done,rows,browser
        cls.alternate,cls.after_alternate,cls.alternate_browser=complete('VLescm+','1')
        cls.representative,cls.after_representative,cls.representative_browser=complete('VLesai+','2')
        cls.first=(cls.deck/'coverage.json').read_bytes()
        cls.again=ls.author_form(store,inputs,'písal','VLesai+','--sense','2','--replay-only',*publish_options(inputs),
                                 env=pd.environment(inputs))
        cls.second=(cls.deck/'coverage.json').read_bytes()
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()

    def test_republication_identical(self):
        self.assertEqual(self.again.returncode,0,self.again.stderr)
        self.assertEqual(self.second,self.first)
    @classmethod
    def rows(cls):return json.loads((cls.deck/'coverage.json').read_text(encoding='utf-8')).get('písať',{}).get('rows',[])
    @classmethod
    def plans(cls):
        path=cls.deck/'sequences.json'
        return frozenset(p['name'] for p in json.loads(path.read_text(encoding='utf-8'))) if path.is_file() else frozenset()
    @staticmethod
    def by_key(rows):return {(r['sense'],r['form'],r['tag']):r for r in rows}
    def sense_id(self,number):return next(s.id for s in sc.senses() if s.number==number)

    def test_slice_published_awaiting(self):
        self.assertEqual(self.slice.returncode,0,self.slice.stderr)
        self.assertFalse(json.loads(self.slice.stdout)['renderDeferred'])
        import form_coverage
        authored={self.sense_id('1'),self.sense_id('2')}
        pisal=[r for r in self.after_slice if r['form']=='písal' and r['sense'] in authored]
        self.assertEqual(len(pisal),12)
        self.assertEqual({r['status'] for r in pisal},{'awaiting-review'})
        tags=ls.FORMS[0][1]
        others=[r for r in self.after_slice if r['form']=='písal' and r['sense'] not in authored]
        self.assertEqual(len(others),18)
        for r in others:
            self.assertEqual(r,form_coverage.placeholder_row(r['sense'],'písal',r['tag'],tags))
        self.assertIn(self.seeded,self.after_slice)
        units={u['form']:u['tags'] for u in json.loads((self.deck/'coverage.json').read_text(encoding='utf-8'))['písať']['units']}
        for r in self.after_slice:
            if r in pisal or r==self.seeded:continue
            self.assertEqual(r,form_coverage.placeholder_row(r['sense'],r['form'],r['tag'],tuple(units[r['form']])))
        self.assertEqual(len(self.after_slice),len(sc.senses())*sum(len(t) for t in units.values()))
        self.assertLessEqual({'písať · písal · 1','písať · písal · 2'},self.after_slice_plans)

    def check_completion(self,done,number,before,after,tag):
        self.assertEqual(done.returncode,0,done.stderr)
        sid=self.sense_id(number)
        printed=json.loads(done.stdout)['coverage']['rows']
        self.assertEqual({r['status'] for r in printed if r['sense']==sid},{'admitted'})
        old,new=self.by_key(before),self.by_key(after)
        self.assertEqual(set(old),set(new))
        for k,r in old.items():
            if k[0]==sid and k[1]=='písal':
                self.assertEqual(new[k]['status'],'admitted',k)
                self.assertEqual((new[k]['tag'],new[k]['sharedWith']),(r['tag'],r['sharedWith']),k)
            else:self.assertEqual(new[k],r,k)

    def test_alternate_completion_refreshes_shared_analyses(self):
        self.check_completion(self.alternate,'1',self.after_slice,self.after_alternate,'VLescm+')
        self.assertEqual({k:v for k,v in self.by_key(self.after_alternate).items() if k[0]==self.sense_id('1') and k[1]=='písal'}.keys(),
                         {(self.sense_id('1'),'písal',t) for t in ls.FORMS[0][1]})

    def test_representative_completion_refreshes_shared_analyses(self):
        self.check_completion(self.representative,'2',self.after_alternate,self.after_representative,'VLesai+')

    def test_reports_keep_the_requested_tag(self):
        for done,tag in ((self.alternate,'VLescm+'),(self.representative,'VLesai+')):
            self.assertEqual(done.returncode,0,done.stderr)
            self.assertEqual({r['tag'] for r in json.loads(done.stdout)['coverage']['rows']},{tag})

    def test_word_report_keeps_both_meanings(self):
        done=word_report(self.inputs['store'],self.inputs['morphology'])
        self.assertEqual(done.returncode,0,done.stderr)
        r=json.loads(done.stdout)
        statuses={(f['form'],m['number']):m['status'] for f in r['forms'] for m in f['meanings']}
        self.assertEqual((statuses.get(('písal','1')),statuses.get(('písal','2'))),('admitted','admitted'))
        self.assertLessEqual({'písať · písal · 1','písať · písal · 2'},{p['plan'] for p in r['produced']})
        deck=self.by_key(self.after_representative)
        mine={(x['sense'],x['form'],x['tag']):x for x in r['coverage']['rows']}
        for n in ('1','2'):
            for t in ls.FORMS[0][1]:
                k=(self.sense_id(n),'písal',t)
                self.assertEqual(mine[k]['status'],deck[k]['status'],k)

    def test_overview_after_each_completion(self):
        for browser in (self.alternate_browser,self.representative_browser):
            self.assertEqual(browser.returncode,0,browser.stdout+browser.stderr)
            self.assertIn('Shared písať coverage of 2 plans in',browser.stdout)

class FirstFormPublication(unittest.TestCase):
    """A first publication of one analysis of písal: its other analyses take its outcome."""
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        inputs=pd.prepare(Path(cls.tmp.name)/'deck',write_inputs=lambda d:ls.write_inputs(d,rows=ls.PISAL_ROWS))
        cls.deck=inputs['out']
        cls.done=ls.author_form(inputs['store'],inputs,'písal','VLescm+','--sense','1',*publish_options(inputs),
                                env=pd.environment(inputs))
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()

    def test_shared_analyses_take_the_outcome(self):
        self.assertEqual(self.done.returncode,0,self.done.stderr)
        printed=next(r for r in json.loads(self.done.stdout)['coverage']['rows'] if r['tag']=='VLescm+')
        sid=printed['sense']
        rows=[r for r in json.loads((self.deck/'coverage.json').read_text(encoding='utf-8'))['písať']['rows']
              if r['form']=='písal' and r['sense']==sid]
        tags=ls.FORMS[0][1]
        self.assertEqual(sorted(r['tag'] for r in rows),sorted(tags))
        for r in rows:
            self.assertEqual((r['status'],r['plan']),(printed['status'],printed['plan']),r['tag'])
            self.assertEqual(r['sharedWith'],[t for t in tags if t!=r['tag']],r['tag'])

class SliceDeferredRender(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.inputs=slice_deck(self.tmp.name);self.deck=self.inputs['out']
        self.store=self.inputs['store']
    def tearDown(self):self.tmp.cleanup()

    def test_deferred_render_leaves_deck(self):
        import author_slice
        authored=ss.author_slice(self.store,self.inputs,'--sense','1',env=pd.environment(self.inputs))
        self.assertEqual(authored.returncode,0,authored.stderr)
        for d in ('scaffold-audio','regulus-cache'):shutil.rmtree(self.store/d,ignore_errors=True)
        before=snapshot(self.deck)
        audio=self.store/'scaffold-audio'
        a=argparse.Namespace(lemma=ss.LEMMA,slice=ss.SLICE,sense=['1'],senses=sc.SENSES,
                             morphology=self.inputs['morphology'],treebank=[self.inputs['treebank']],
                             deadline_seconds=1140.0,request_timeout=None,replay_only=True,publish=self.deck,
                             piper_python=str(HERE/'fixtures'/'fake_piper_python.py'),lili=str(self.inputs['voice']))
        with mock.patch.dict(os.environ,pd.environment(self.inputs)):
            r=author_slice.run(a,{},self.store,clock=lambda:0.0 if not any(audio.glob('*')) else 10_000.0)
        self.assertIs(r['renderDeferred'],True)
        self.assertEqual(snapshot(self.deck),before)
        self.assertTrue(any(audio.glob('*')),'no Lili batch was rendered')

if __name__=='__main__':unittest.main()
