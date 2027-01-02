"""The per-form authoring interface of author_form, through the fake agents. Every sentence is a synthetic test fixture."""
import argparse,json,os,subprocess,sys,tempfile,unicodedata,unittest
from pathlib import Path
from unittest import mock
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE/'fixtures'))
import agents
import author_form
import authoring_scenario as sc
import drafting
import form_coverage
import types
from paradigm import Paradigm,Unit

SIX=('VLesai+','VLesam+','VLesbi+','VLesbm+','VLesci+','VLescm+')

def coverage_rows(unit,count):
    senses=[types.SimpleNamespace(id='s%d'%n,number=str(n),gloss='gloss %d'%n) for n in range(1,count+1)]
    return form_coverage.report(Paradigm('písať',(unit,),(),()),senses,{},'synthetic')['rows']

class KeptRows(unittest.TestCase):
    def test_keeps_given_tags(self):
        rows=coverage_rows(Unit('písal',SIX),1)
        kept=author_form.kept_rows(rows,SIX)
        self.assertEqual([r['tag'] for r in kept],list(SIX))
        for r in kept:self.assertEqual(r['sharedWith'],[t for t in SIX if t!=r['tag']])
        self.assertEqual([r['tag'] for r in author_form.kept_rows(rows,('VLesai+',))],['VLesai+'])
    def test_many_analyses(self):
        tags=tuple('T%03d'%i for i in range(300))
        rows=coverage_rows(Unit('x',tags),5)
        self.assertEqual(len(rows),1500)
        every=author_form.kept_rows(rows,tags)
        self.assertEqual(every,rows)
        for r in every:self.assertEqual(r['sharedWith'],[t for t in tags if t!=r['tag']])
        even=tags[::2]
        half=author_form.kept_rows(rows,even)
        self.assertEqual(len(half),750)
        self.assertEqual({r['tag'] for r in half},set(even))
        self.assertEqual(half,[r for r in rows if r['tag'] in set(even)])
        for r in half:self.assertEqual(len(r['sharedWith']),299)

class AttestedPartition(unittest.TestCase):
    def test_attested_partition_sets_aside_other_forms(self):
        from paradigm import paradigm
        from web_sources import Sense,source_sentence
        p=paradigm('písať',(('písať','píše','VKesc+'),('písať','nepíše','VKesc-')),())
        unit=next(u for u in p.units if u.negated)
        sense=Sense('manual:písať:1','1','to put words on paper',('písať list',),())
        s=source_sentence('Mama píše list.','corpus','automated','synthetic','syn-1','2027-01-02','synthetic terms',None)
        self.assertEqual(author_form.closeness_partition(p,unit,sense,(s,)),((),(s,)))

    def test_partition_reads_paradigm_once_per_call(self):
        import dataclasses
        from paradigm import paradigm
        from web_sources import Sense,source_sentence
        p=paradigm('písať',(('písať','píše','VKesc+'),('písať','nepíše','VKesc-')),())
        sense=Sense('manual:písať:1','1','to put words on paper',('písať list',),())
        many=tuple(source_sentence('Veta bez slova %d.'%i,'corpus','automated','synthetic','syn-%d'%i,'2027-01-02',
                                   'synthetic terms',None) for i in range(200))
        def reads(unit,sentences):
            seen=[]
            class Counted(tuple):
                def __iter__(self):
                    seen.append(1)
                    return tuple.__iter__(self)
            counted=dataclasses.replace(p,units=Counted(p.units),out_of_scope=Counted(p.out_of_scope))
            got=author_form.closeness_partition(counted,unit,sense,sentences)
            count=len(seen)
            self.assertEqual(got,author_form.closeness_partition(p,unit,sense,sentences))
            return count
        for unit in p.units:
            with self.subTest(unit=unit.spelling):
                self.assertEqual(reads(unit,many),reads(unit,many[:1]))

NEGATED=Unit('nepísať',('VIe-',),True);AFFIRMATIVE=Unit('písať',('VIe+',))
ABSTAINED={'result':{'kind':'abstained','reason':'r'}}

class MeaningOutcome(unittest.TestCase):
    def test_meaning_outcome_unattested_result(self):
        self.assertEqual(author_form.meaning_outcome(NEGATED,{},drafting.Unattested()),
                         form_coverage.Unattested(drafting.UNATTESTED_REASON))
    def test_meaning_outcome_negated_abstention_is_unattested(self):
        self.assertEqual(author_form.meaning_outcome(NEGATED,ABSTAINED,None),
                         form_coverage.Unattested(drafting.UNATTESTED_REASON))
    def test_meaning_outcome_guards(self):
        self.assertEqual(author_form.meaning_outcome(AFFIRMATIVE,ABSTAINED,None),form_coverage.Uncovered('abstained: r'))
        self.assertEqual(author_form.meaning_outcome(NEGATED,{'result':{'kind':'gate-failed','errors':['e']}},None),
                         form_coverage.Uncovered('drafts failed the gates: e'))
    def test_drafted_record_unattested_drops_stale_failure(self):
        self.assertEqual(author_form.drafted_record({'redraftGeneration':2,'lastFailure':{'reason':'could not start codex'}},
                                                    drafting.Unattested(),[]),{'redraftGeneration':2})

def unattested_report(numbers):
    import author_report
    coverage=dict(senses=[dict(id='s'+n,number=n,gloss='g') for n in numbers],
                  rows=[dict(sense='s'+n,status='unattested',reason=drafting.UNATTESTED_REASON) for n in numbers])
    return author_report.report('písať','nepísať','VIe-',dict(url='u',edition='e',retrieved='2027-01-02'),coverage,{},{},
                                (),False,[],False)

class UnattestedReport(unittest.TestCase):
    def test_unattested_meaning_not_remaining(self):
        r=unattested_report(['1'])
        self.assertEqual(r['meanings'][0]['status'],'unattested')
        self.assertEqual(r['remaining'],[])
    def test_many_unattested_meanings(self):
        r=unattested_report([str(i) for i in range(1,501)])
        self.assertEqual([m['status'] for m in r['meanings']],['unattested']*500)
        self.assertEqual(r['remaining'],[])

class AuthoringRecords(unittest.TestCase):
    def test_drafted_record_keeps_the_redraft_generation(self):
        record={'redraftGeneration':2}
        for result in (drafting.Drafted({'name':'x'},()),drafting.Abstained('r',()),drafting.GateFailed(('e',),()),
                       drafting.DraftIncomplete('exit 1: x',()),drafting.DraftIncomplete(agents.DEFERRED,()),
                       drafting.NotDrafted('none')):
            with self.subTest(result=result):
                self.assertEqual(author_form.drafted_record(record,result,['id-1'])['redraftGeneration'],2)

    def test_redraft_generation(self):
        self.assertEqual(author_form.redraft_generation({}),0)
        self.assertEqual(author_form.redraft_generation({'redraftGeneration':3}),3)
        for value in ('1',True,-1,1.0,None):
            with self.subTest(value=value):
                self.assertIsInstance(author_form.redraft_generation({'redraftGeneration':value}),author_form.UnusableRecord)
        for record in (None,[],[1],3,'x'):
            with self.subTest(record=record):
                self.assertIsInstance(author_form.redraft_generation(record),author_form.UnusableRecord)

    def test_redrafted_record(self):
        self.assertEqual(author_form.redrafted_record({}),{'redraftGeneration':1})
        frozen={'result':{'kind':'gate-failed','errors':['e']},'pool':['a'],'lastFailure':{'reason':'r'},
                'groupFailures':{'g':{}},'redraftGeneration':2}
        self.assertEqual(author_form.redrafted_record(frozen),{'redraftGeneration':3})
        large={'result':{'kind':'drafted'},'plan':{'name':'x'*10**6},'pool':['id-%d'%i for i in range(10000)]}
        self.assertEqual(author_form.redrafted_record(large),{'redraftGeneration':1})
        for record in ({'redraftGeneration':True},None,[1]):
            with self.subTest(record=record):
                self.assertIsInstance(author_form.redrafted_record(record),author_form.UnusableRecord)

class FormAuthoring(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.store=self.root/'store';self.inputs=sc.write_inputs(self.root/'inputs')
        self.env=sc.environment(self.inputs)
    def tearDown(self):self.tmp.cleanup()
    def fix(self,table):
        self.inputs['fixture'].write_text(json.dumps(table,ensure_ascii=False),encoding='utf-8')
    def lines(self):
        log=self.inputs['log']
        return [json.loads(l) for l in log.read_text(encoding='utf-8').splitlines()] if log.exists() else []
    def args(self,**kw):
        return argparse.Namespace(**dict(dict(lemma=sc.LEMMA,form=sc.FORM,tag=sc.TAG,sense=['3'],senses=sc.SENSES,
                                         morphology=self.inputs['morphology'],treebank=[self.inputs['treebank']],
                                         deadline_seconds=None,request_timeout=None,replay_only=False,publish=None,
                                         piper_python=None,lili=None),**kw))
    def author(self,env,prior_calls=()):
        a=self.args()
        with mock.patch.dict(os.environ,env):
            lexical=author_form.lexical_inputs(a)
            unit=author_form.select_unit(lexical.paradigm,a.form,a.tag)
            sentences=author_form.sentence_inputs(a,{},lexical)
            agent_budget,_=author_form.budgets(a,0.0,lambda:0.0)
            return author_form.author_unit(lexical,sentences,unit,a.tag,self.store,agent_budget,prior_calls)

    def test_author_unit_result(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        r=self.author(self.env)
        self.assertEqual((r.unit.spelling,r.tag),('písať','VIe+'))
        self.assertEqual(set(r.drafts),{'3'})
        self.assertEqual(len(r.calls),len(self.lines()))

    def test_provider_failure_keeps_prior_calls(self):
        prior=((agents.Call('codex','draft','píšem',False),),)
        with self.assertRaises(author_form.Stop) as caught:
            self.author(dict(self.env,VOCAB_CODEX=str(self.root/'no-codex')),prior)
        self.assertEqual(caught.exception.value()['requests']['per_form']['píšem']['codex'],1)

    def test_unknown_form_reported_before_treebank(self):
        unreadable=self.root/'dir'/sc.TREEBANK_NAME;unreadable.mkdir(parents=True)
        argv=[sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'author-form','písať','písať','VKesc+',
              '--senses',str(sc.SENSES),'--morphology',str(self.inputs['morphology']),'--treebank',str(unreadable)]
        done=subprocess.run(argv,capture_output=True,text=True,env=self.env)
        self.assertEqual(done.returncode,1,done.stderr)
        self.assertIn('the morphology has no form písať with the tag VKesc+',json.loads(done.stderr)['problem'])

    def test_malformed_morphology(self):
        bad=self.root/'bad.xz';bad.write_bytes(b'not an xz stream\n')
        argv=[sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'author-form','písať','písať','VIe+',
              '--senses',str(sc.SENSES),'--sense','3','--morphology',str(bad),'--treebank',str(self.inputs['treebank'])]
        done=subprocess.run(argv,capture_output=True,text=True,env=self.env)
        self.assertTrue(done.stderr.lstrip().startswith('{'),done.stderr[-600:])
        self.assertEqual(done.returncode,1,done.stdout[:300])
        problem=json.loads(done.stderr)['problem']
        for part in ('cannot read the morphology',str(bad)):self.assertIn(part,problem)
        self.assertEqual(self.lines(),[])

    def test_run_logged(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        argv=[sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'author-form','písať','písať','VIe+',
              '--senses',str(sc.SENSES),'--sense','3','--morphology',str(self.inputs['morphology']),
              '--treebank',str(self.inputs['treebank'])]
        done=subprocess.run(argv,capture_output=True,text=True,env=self.env)
        self.assertEqual(done.returncode,0,done.stderr)
        runs=self.store/'requests'/'písať'/'runs'
        logs=[json.loads(f.read_text(encoding='utf-8')) for f in sorted(runs.glob('*.json'))] if runs.is_dir() else []
        self.assertEqual(len(logs),1)
        self.assertEqual((logs[0]['command'],logs[0]['scope']),('author-form','písať VIe+'))
        calls=[agents.Call(c['provider'],c['purpose'],c['unit'],c['cached'],c['started']) for c in logs[0]['calls']]
        self.assertEqual(agents.ledger(calls),json.loads(done.stdout)['requests'])

    def test_form_as_given_in_report(self):
        nfd=unicodedata.normalize('NFD',sc.FORM)
        self.assertNotEqual(nfd,sc.FORM)
        argv=[sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'author-form','písať',nfd,'VIe+',
              '--senses',str(sc.SENSES),'--sense','3','--morphology',str(self.inputs['morphology']),
              '--treebank',str(self.inputs['treebank']),'--deadline-seconds','0']
        done=subprocess.run(argv,capture_output=True,text=True,env=self.env)
        self.assertEqual(done.returncode,0,done.stderr)
        self.assertEqual(json.loads(done.stdout)['form'],nfd)
        saved=self.store/'reports'/('písať-%s-VIe+.json'%nfd)
        self.assertTrue(saved.exists())
        self.assertEqual(json.loads(saved.read_text(encoding='utf-8'))['form'],nfd)
        self.assertEqual(self.lines(),[])

if __name__=='__main__':unittest.main()
