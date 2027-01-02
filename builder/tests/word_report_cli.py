"""`vocab word-report` over the records of fake-agent runs. Every sentence is a synthetic test fixture."""
import json,os,shutil,subprocess,sys,tempfile,unicodedata,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE/'fixtures'))
import authoring_scenario as sc
import slice_scenario as ss

def table():
    """Drafts for meanings 3 and 4 of the infinitive, in that order; every judgment passes."""
    replies={'draft písať':[sc.draft_reply('3','write 3'),sc.draft_reply('4','write 4')]}
    for level in ('short','authentic'):
        for assessor in ('1','2','3'):replies['judgment písať %s %s'%(level,assessor)]=sc.PASS
    return replies

def word_report(store,morphology,senses=sc.SENSES,env=None,lemma='písať'):
    argv=[sys.executable,str(sc.BUILDER/'vocab'),'--home',str(store),'word-report',lemma,'--senses',str(senses),
          '--morphology',str(morphology)]
    return subprocess.run(argv,capture_output=True,text=True,env=env or dict(os.environ))

def assert_problem(case,done,*parts):
    """The command stopped with exit 1 and a JSON problem holding every part."""
    case.assertTrue(done.stderr.lstrip().startswith('{'),done.stderr[-600:])
    case.assertEqual(done.returncode,1,done.stdout[:300])
    problem=json.loads(done.stderr)['problem']
    for part in parts:case.assertIn(part,problem)

class WordReportCommand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name);cls.store=cls.root/'store'
        cls.sc_inputs=sc.write_inputs(cls.root/'infinitive',table=table())
        cls.ss_inputs=ss.write_inputs(cls.root/'present')
        cls.runs=[sc.author_form(cls.store,cls.sc_inputs,'--sense','3'),sc.author_form(cls.store,cls.sc_inputs,'--sense','4'),
                  ss.author_slice(cls.store,cls.ss_inputs,'--sense','1')]
        cls.done=word_report(cls.store,cls.ss_inputs['morphology'])
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def setUp(self):
        for run in self.runs:self.assertEqual(run.returncode,0,run.stderr)
    def report(self):
        self.assertEqual(self.done.returncode,0,self.done.stderr)
        return json.loads(self.done.stdout)
    def meanings(self,r):return {(f['form'],m['number']):m for f in r['forms'] for m in f['meanings']}
    def copy(self,name):
        store=self.root/name;shutil.rmtree(store,ignore_errors=True);shutil.copytree(self.store,store);return store
    def assertProblem(self,done,*parts):assert_problem(self,done,*parts)

    def test_saved(self):
        self.assertEqual(self.report(),json.loads((self.store/'reports'/'písať.json').read_text(encoding='utf-8')))

    def test_forms_and_outcomes(self):
        r=self.report()
        self.assertEqual([f['form'] for f in r['forms']],['písať',*ss.SPELLINGS,'písal','nepísať'])
        m=self.meanings(r)
        self.assertEqual((m[('písať','3')]['status'],m[('písať','4')]['status']),('admitted','admitted'))
        plans={p['plan'] for p in r['produced'] if p['form']=='písať'}
        printed={name for run in self.runs[:2] for name in json.loads(run.stdout)['produced']}
        self.assertEqual(len(printed),2)
        self.assertEqual(plans,printed)
        slice_report=json.loads(self.runs[2].stdout)
        for f in slice_report['forms']:
            self.assertEqual(m[(f['form'],'1')]['status'],f['meanings'][0]['status'],f['form'])
        for n in ('1','2','3','4','5'):
            self.assertEqual((m[('písal',n)]['status'],m[('písal',n)]['reason']),('uncovered','not attempted'),n)
        self.assertNotIn('nepísať',[o['form'] for o in r['outOfScope']])

    def test_requests(self):
        q=self.report()['requests']
        printed=[json.loads(run.stdout)['requests'] for run in self.runs]
        for key in ('total','codex','claude','reused'):self.assertEqual(q[key],sum(p[key] for p in printed),key)
        self.assertEqual(q['runs'],3)
        self.assertEqual((q['unrecorded'],q['complete']),([],True))

    def test_starts_no_request(self):
        log=self.sc_inputs['log']
        before=log.read_text(encoding='utf-8') if log.exists() else ''
        missing=str(self.root/'no-such-agent')
        again=word_report(self.store,self.ss_inputs['morphology'],env=dict(os.environ,VOCAB_CODEX=missing,VOCAB_CLAUDE=missing))
        self.assertEqual(again.returncode,0,again.stderr)
        self.assertEqual(json.loads(again.stdout),self.report())
        self.assertEqual(log.read_text(encoding='utf-8') if log.exists() else '',before)

    def test_senses_file(self):
        empty=self.root/'empty-senses.json';empty.write_text('{}',encoding='utf-8')
        for path in (self.root/'missing-senses.json',empty):
            self.assertProblem(word_report(self.store,self.ss_inputs['morphology'],senses=path),str(path))

    def test_unusable_snapshot(self):
        store=self.copy('unusable-snapshot')
        path=store/'outcomes'/'písať'/'písať'/'sense-3.json'
        valid=json.loads(path.read_text(encoding='utf-8'))
        for text in ('{',json.dumps({k:v for k,v in valid.items() if k!='rows'}),json.dumps(dict(valid,sense='4')),
                     json.dumps(dict(valid,admitted=[None]))):
            path.write_text(text,encoding='utf-8')
            self.assertProblem(word_report(store,self.ss_inputs['morphology']),'unusable outcome snapshot',str(path))

    def legacy_store(self,name,change):
        store=self.copy(name);shutil.rmtree(store/'outcomes')
        path=store/'reports'/'písať-písať-VIe+.json'
        value=json.loads(path.read_text(encoding='utf-8'));change(value)
        path.write_text(json.dumps(value,ensure_ascii=False),encoding='utf-8')
        return store,path

    def test_unusable_legacy_report(self):
        store,path=self.legacy_store('legacy-no-coverage',lambda v:v.pop('coverage'))
        self.assertProblem(word_report(store,self.ss_inputs['morphology']),'unusable report',str(path))

    def test_report_identity_not_text(self):
        store,path=self.legacy_store('legacy-null-form',lambda v:v.update(form=None))
        self.assertProblem(word_report(store,self.ss_inputs['morphology']),'unusable report',str(path))

    def test_legacy_report_without_snapshots(self):
        store,_=self.legacy_store('legacy-kept',lambda v:None)
        r=json.loads(word_report(store,self.ss_inputs['morphology']).stdout)
        self.assertEqual(self.meanings(r)[('písať','4')]['status'],'admitted')

class OwnStore(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.store=self.root/'store'
        self.inputs=sc.write_inputs(self.root/'inputs',table=table())
    def tearDown(self):self.tmp.cleanup()
    def author(self,form):
        """author-form of meaning 3; the printed report."""
        argv=[sys.executable,str(sc.BUILDER/'vocab'),'--home',str(self.store),'author-form','písať',form,'VIe+',
              '--senses',str(sc.SENSES),'--sense','3','--morphology',str(self.inputs['morphology']),
              '--treebank',str(self.inputs['treebank'])]
        done=subprocess.run(argv,capture_output=True,text=True,env=sc.environment(self.inputs))
        self.assertEqual(done.returncode,0,done.stderr)
        return json.loads(done.stdout)
    def report(self):
        done=word_report(self.store,self.inputs['morphology'])
        self.assertEqual(done.returncode,0,done.stderr)
        return json.loads(done.stdout)
    def meaning(self,r,n):return next(m for f in r['forms'] if f['form']=='písať' for m in f['meanings'] if m['number']==n)

    def test_nfd_legacy_report(self):
        printed=self.author(unicodedata.normalize('NFD','písať'))
        shutil.rmtree(self.store/'outcomes')
        r=self.report()
        self.assertEqual(self.meaning(r,'3')['status'],'admitted')
        self.assertEqual([p['plan'] for p in r['produced']],printed['produced'])

    def test_nfd_lemma(self):
        self.author('písať')
        nfd=unicodedata.normalize('NFD','písať')
        runs=[word_report(self.store,self.inputs['morphology']),word_report(self.store,self.inputs['morphology'],lemma=nfd)]
        for done in runs:self.assertEqual(done.returncode,0,done.stderr)
        nfc_report,nfd_report=(json.loads(done.stdout) for done in runs)
        self.assertEqual(nfd_report,nfc_report)
        self.assertTrue(nfc_report['forms'])
        self.assertEqual(self.meaning(nfc_report,'3')['status'],'admitted')
        self.assertEqual(json.loads((self.store/'reports'/'písať.json').read_text(encoding='utf-8')),nfd_report)
        self.assertFalse((self.store/'reports'/('%s.json'%nfd)).exists())

    def test_malformed_morphology(self):
        bad=self.root/'bad.xz';bad.write_bytes(b'not an xz stream\n')
        assert_problem(self,word_report(self.store,bad),'cannot read the morphology',str(bad))

    def test_unlogged_interrupted_work(self):
        self.author('písať')
        for d in ('reports','outcomes','requests'):shutil.rmtree(self.store/d)
        r=self.report()
        self.assertEqual(self.meaning(r,'3')['reason'],'authored, but no report holds its outcome; rerun its slice with --replay-only')
        self.assertEqual((r['requests']['unrecorded'],r['requests']['complete']),([dict(slice='infinitive',form='písať')],False))

if __name__=='__main__':unittest.main()
