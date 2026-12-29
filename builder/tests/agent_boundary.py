import json,os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import agents
from agents import Call,Reply,Failure

FIX=Path(__file__).resolve().parent/'fixtures'

class AgentBoundary(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.log=self.root/'agent.log';self.cache=self.root/'cache';self.work=self.root/'work';self.work.mkdir()
        self.env=dict(os.environ)
        os.environ.update(VOCAB_CODEX=str(FIX/'fake_codex.py'),VOCAB_CLAUDE=str(FIX/'fake_claude.py'),FAKE_AGENT_LOG=str(self.log))
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE','FAKE_AGENT_FIXTURE'):os.environ.pop(k,None)
    def tearDown(self):
        os.environ.clear();os.environ.update(self.env);self.tmp.cleanup()
    def lines(self):
        return [json.loads(l) for l in self.log.read_text().splitlines()] if self.log.exists() else []
    def prompt(self,purpose='draft'):
        return agents.header(purpose,'píše','short',None)+'\nWrite something.'

    def test_codex_reply(self):
        got=agents.codex(self.prompt(),'draft','píše',self.cache)
        self.assertIsInstance(got,Reply)
        self.assertIn('"purpose": "draft"',got.text)
        self.assertFalse(got.call.cached)

    def test_reply_cached(self):
        first=agents.codex(self.prompt(),'draft','píše',self.cache)
        second=agents.codex(self.prompt(),'draft','píše',self.cache)
        self.assertIsInstance(second,Reply)
        self.assertTrue(second.call.cached)
        self.assertEqual(second.text,first.text)
        self.assertEqual(len(self.lines()),1)

    def test_claude_resume(self):
        first=agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work)
        self.assertIsInstance(first,Reply)
        second=agents.claude(self.prompt('judgment'),'judgment','píše',self.cache,self.work,resume=first)
        self.assertIsInstance(second,Reply)
        log=self.lines()
        self.assertNotIn('--resume',log[0]['argv'])
        self.assertEqual(log[1]['argv'][log[1]['argv'].index('--resume')+1],first.session)
        self.assertEqual([Path(l['cwd']).resolve() for l in log],[self.work.resolve()]*2)
        self.assertEqual(second.session,first.session)

    def test_failure_not_cached(self):
        os.environ['FAKE_AGENT_EXIT']='1'
        got=agents.codex(self.prompt(),'draft','píše',self.cache)
        self.assertIsInstance(got,Failure)
        self.assertIn('fake agent failed on purpose',got.reason)
        self.assertEqual(len(self.lines()),1)
        del os.environ['FAKE_AGENT_EXIT']
        again=agents.codex(self.prompt(),'draft','píše',self.cache)
        self.assertIsInstance(again,Reply)
        self.assertFalse(again.call.cached)
        self.assertEqual(len(self.lines()),2)

    def test_ledger(self):
        calls=[Call('codex','draft','píše',False),Call('claude','blind','píše',False),
               Call('claude','judgment','písal',False),Call('claude','blind','písal',True)]
        got=agents.ledger(calls)
        self.assertEqual(tuple(got.get(k) for k in ('total','codex','claude','reused')),(3,1,2,1))
        self.assertEqual(got['per_form'],{'píše':{'codex':1,'claude':1,'reused':0},'písal':{'codex':0,'claude':1,'reused':1}})

    def test_header_round_trip(self):
        line=agents.header('judgment','písal','authentic',2)
        self.assertEqual(agents.parse_header(line),{'purpose':'judgment','unit':'písal','level':'authentic','assessor':'2'})
        self.assertEqual(agents.parse_header(agents.header('draft','píše')),{'purpose':'draft','unit':'píše','level':'-','assessor':'-'})

if __name__=='__main__':unittest.main()
