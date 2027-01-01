"""The per-form authoring interface of author_form, through the fake agents. Every sentence is a synthetic test fixture."""
import argparse,json,os,subprocess,sys,tempfile,unicodedata,unittest
from pathlib import Path
from unittest import mock
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE/'fixtures'))
import agents
import author_form
import authoring_scenario as sc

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
