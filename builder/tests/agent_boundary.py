import json,os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import agents
from agents import Call,Reply,Failure

FIX=Path(__file__).resolve().parent/'fixtures'
ENV_KNOBS=('FAKE_AGENT_STDERR','FAKE_AGENT_STDERR_BYTES','FAKE_AGENT_SLEEP','FAKE_AGENT_STDOUT',
           'FAKE_AGENT_STDOUT_BYTES','FAKE_AGENT_SESSION','FAKE_AGENT_INVALID_UTF8')

def outcome_of(thunk):
    """The result of thunk, or the exception it raised, so an escape fails an assertion."""
    try:return thunk()
    except Exception as e:return e

class AgentBoundary(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.log=self.root/'agent.log';self.cache=self.root/'cache';self.work=self.root/'work';self.work.mkdir()
        self.env=dict(os.environ)
        os.environ.update(VOCAB_CODEX=str(FIX/'fake_codex.py'),VOCAB_CLAUDE=str(FIX/'fake_claude.py'),FAKE_AGENT_LOG=str(self.log))
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE','FAKE_AGENT_FIXTURE')+ENV_KNOBS:os.environ.pop(k,None)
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

    def counts(self,*calls):
        got=agents.ledger(calls);return got['total'],got['codex'],got['claude'],got['reused']

    def test_startup_failure_not_counted(self):
        os.environ['VOCAB_CODEX']=str(self.root/'missing')
        got=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache))
        self.assertIsInstance(got,Failure)
        self.assertEqual(self.counts(got.call),(0,0,0,0))
        os.environ['VOCAB_CLAUDE']=str(self.root/'missing')
        got=outcome_of(lambda:agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work))
        self.assertIsInstance(got,Failure)
        self.assertEqual(self.counts(got.call),(0,0,0,0))
        os.environ['VOCAB_CLAUDE']=str(FIX/'fake_claude.py')
        got=outcome_of(lambda:agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.root/'nowhere'))
        self.assertIsInstance(got,Failure)
        self.assertEqual(self.counts(got.call),(0,0,0,0))

    def test_corrupt_cache_is_miss(self):
        cases=(('codex',lambda:agents.codex(self.prompt(),'draft','píše',self.cache),[b'\xff\xfe',b'not json',b'{"session": null}']),
               ('claude',lambda:agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work),
                [b'\xff\xfe',b'not json',b'{"session": null}',b'{"text": "x", "session": ""}']))
        for provider,call,entries in cases:
            entry=self.cache/(agents.cache_key(provider,self.prompt('draft' if provider=='codex' else 'blind'),None)+'.json')
            for content in entries:
                self.cache.mkdir(exist_ok=True);entry.write_bytes(content)
                before=len(self.lines())
                got=outcome_of(call)
                self.assertIsInstance(got,Reply,(provider,content))
                self.assertFalse(got.call.cached)
                self.assertEqual(len(self.lines()),before+1)
                self.assertEqual(json.loads(entry.read_text(encoding='utf-8'))['text'],got.text)

    def test_cache_write_failure(self):
        self.cache.write_text('a file, not a directory')
        got=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache))
        self.assertIsInstance(got,Failure)
        self.assertTrue(got.reason.startswith('could not cache reply'),got.reason)
        self.assertEqual(self.counts(got.call),(1,1,0,0))

    def test_undecodable_last_message(self):
        os.environ['FAKE_AGENT_INVALID_UTF8']='1'
        got=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache))
        self.assertIsInstance(got,Failure)
        self.assertTrue(got.reason.startswith('could not read last message'),got.reason)
        del os.environ['FAKE_AGENT_INVALID_UTF8']
        self.assertIsInstance(agents.codex(self.prompt(),'draft','píše',self.cache),Reply)
        self.assertEqual(len(self.lines()),2)

    def test_blank_session_refused(self):
        for blank in ('','  '):
            os.environ['FAKE_AGENT_SESSION']=blank
            got=outcome_of(lambda:agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work))
            self.assertIsInstance(got,Failure,repr(blank))
            self.assertIn('session_id',got.reason)
        del os.environ['FAKE_AGENT_SESSION']
        self.assertIsInstance(agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work),Reply)
        self.assertEqual(len(self.lines()),3)

    def test_timeout_keeps_stderr(self):
        os.environ.update(FAKE_AGENT_STDERR='important diagnostic',FAKE_AGENT_SLEEP='5')
        saved=agents.TIMEOUT;agents.TIMEOUT=1
        try:got=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache))
        finally:agents.TIMEOUT=saved
        self.assertIsInstance(got,Failure)
        self.assertIn('timed out',got.reason)
        self.assertIn('important diagnostic',got.reason)

    def test_malformed_output_keeps_stderr(self):
        os.environ['FAKE_AGENT_STDERR']='important diagnostic'
        for out in ('not json','{"result": "x"}'):
            os.environ['FAKE_AGENT_STDOUT']=out
            got=outcome_of(lambda:agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work))
            self.assertIsInstance(got,Failure,out)
            self.assertIn('important diagnostic',got.reason)

    def test_lookup(self):
        self.assertIsNone(agents.lookup('codex',self.prompt(),'draft','píše',self.cache))
        agents.codex(self.prompt(),'draft','píše',self.cache)
        got=agents.lookup('codex',self.prompt(),'draft','píše',self.cache)
        self.assertIsInstance(got,Reply)
        self.assertTrue(got.call.cached)
        self.assertFalse(got.call.started)
        self.assertEqual(len(self.lines()),1)

    def test_undecodable_stdout(self):
        os.environ['FAKE_AGENT_STDOUT_BYTES']='1'
        got=outcome_of(lambda:agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work))
        self.assertIsInstance(got,Failure)
        self.assertTrue(got.reason.startswith('undecodable output'),got.reason)
        self.assertEqual(self.counts(got.call),(1,0,1,0))
        del os.environ['FAKE_AGENT_STDOUT_BYTES']
        self.assertIsInstance(agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work),Reply)
        self.assertEqual(len(self.lines()),2)

    def test_undecodable_stderr_on_failure(self):
        os.environ.update(FAKE_AGENT_STDERR_BYTES='1',FAKE_AGENT_EXIT='1')
        got=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache))
        self.assertIsInstance(got,Failure)
        self.assertIn('\ufffd',got.reason)
        self.assertIn('diagnostic',got.reason)

    def test_undecodable_stderr_on_success(self):
        os.environ['FAKE_AGENT_STDERR_BYTES']='1'
        got=outcome_of(lambda:agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work))
        self.assertIsInstance(got,Reply)
        self.assertIn('"answers"',got.text)

if __name__=='__main__':unittest.main()
