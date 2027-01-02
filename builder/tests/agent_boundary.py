import json,os,sys,tempfile,unittest
from hashlib import sha256
from unittest import mock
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

    def fix(self,table):
        fixture=self.root/'fixture.json'
        fixture.write_text(json.dumps(table,ensure_ascii=False))
        os.environ['FAKE_AGENT_FIXTURE']=str(fixture)

    def test_provider_error_reply_is_a_failure(self):
        for n,entry in enumerate(agents.PROVIDER_ERRORS):
            with self.subTest(entry):
                cache=self.root/('cache-%d'%n);self.log.unlink(missing_ok=True)
                self.fix({'draft píše':'ERROR: '+entry})
                got=agents.codex(self.prompt(),'draft','píše',cache)
                self.assertIsInstance(got,Failure)
                self.assertEqual(got.reason,'provider error in reply: '+entry)
                self.assertTrue(got.call.started)
                self.assertEqual(list(cache.glob('*.json')) if cache.exists() else [],[])
                agents.codex(self.prompt(),'draft','píše',cache)
                self.assertEqual(len(self.lines()),2)

    def test_near_provider_error_is_a_reply(self):
        for n,text in enumerate(('Exceeded retry limit, last status: 429 Too Many Requests',
                                 'exceeded retry limit, last status: 429 too many requests',
                                 'exceeded retry limit','429 Too Many Requests')):
            with self.subTest(text):
                cache=self.root/('near-%d'%n)
                self.fix({'draft píše':text})
                got=agents.codex(self.prompt(),'draft','píše',cache)
                self.assertIsInstance(got,Reply)
                self.assertEqual(got.text,text)
                self.assertTrue(agents.codex(self.prompt(),'draft','píše',cache).call.cached)

    def test_cached_provider_error_not_reused(self):
        entry=agents.PROVIDER_ERRORS[0]
        self.cache.mkdir()
        path=self.cache/(agents.cache_key('codex',self.prompt(),None)+'.json')
        path.write_text(json.dumps({'text':'ERROR: '+entry,'session':None}),encoding='utf-8')
        got=agents.codex(self.prompt(),'draft','píše',self.cache)
        self.assertIsInstance(got,Reply)
        self.assertFalse(got.call.cached)
        self.assertEqual(len(self.lines()),1)
        self.assertEqual(json.loads(path.read_text(encoding='utf-8'))['text'],got.text)
        self.assertIn('"purpose": "draft"',got.text)

    def test_provider_error_scan_is_linear(self):
        self.assertIsNone(agents.provider_error('exceeded retry limit, last status: 42'*30000))
        self.assertEqual(agents.provider_error('x'*10**6+agents.PROVIDER_ERRORS[0]),agents.PROVIDER_ERRORS[0])

    def test_cache_key_generation(self):
        old=sha256(json.dumps(['codex','p',None],ensure_ascii=False).encode()).hexdigest()
        self.assertEqual(agents.cache_key('codex','p',None),old)
        self.assertEqual(agents.cache_key('codex','p',None,generation=0),old)
        one=agents.cache_key('codex','p',None,generation=1)
        self.assertNotEqual(one,old)
        self.assertNotEqual(one,agents.cache_key('codex','p',None,generation=2))

    def test_codex_generation_separates_cache(self):
        agents.codex(self.prompt(),'draft','píše',self.cache)
        second=agents.codex(self.prompt(),'draft','píše',self.cache,generation=1)
        self.assertEqual(len(self.lines()),2)
        self.assertFalse(second.call.cached)
        self.assertTrue(agents.codex(self.prompt(),'draft','píše',self.cache,generation=1).call.cached)
        self.assertTrue(agents.codex(self.prompt(),'draft','píše',self.cache).call.cached)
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

    def test_budget_allows(self):
        self.assertFalse(agents.RequestBudget(deadline=100,request_timeout=30,clock=lambda:80).allows())
        self.assertTrue(agents.RequestBudget(deadline=100,request_timeout=30,clock=lambda:70).allows())
        self.assertTrue(agents.RequestBudget(None,30,lambda:10**9).allows())
        self.assertFalse(agents.REPLAY_ONLY.allows())
        self.assertTrue(agents.UNLIMITED.allows())

    def test_timeout_equal_to_deadline_starts_nothing(self):
        now=[0.0]
        budget=agents.RequestBudget(deadline=1140,request_timeout=1140,clock=lambda:now[0])
        self.assertTrue(budget.allows())
        now[0]=2.0
        self.assertFalse(budget.allows())

    def test_request_timeout(self):
        os.environ['FAKE_AGENT_SLEEP']='3'
        got=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache,timeout=1))
        self.assertIsInstance(got,Failure)
        self.assertIn('timed out after 1 s',got.reason)

    def test_request_seconds(self):
        ticks=iter([100.0,105.0])
        with mock.patch.object(agents,'clock',lambda:next(ticks)):
            got=agents.codex(self.prompt(),'draft','píše',self.cache)
        self.assertIsInstance(got,Reply)
        self.assertEqual(got.call.seconds,5)
        again=agents.codex(self.prompt(),'draft','píše',self.cache)
        self.assertEqual(again.call.seconds,0)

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

    def test_cache_entry_without_session(self):
        prompt=self.prompt();self.cache.mkdir()
        entry=self.cache/(agents.cache_key('codex',prompt,None)+'.json')
        entry.write_text(json.dumps({'text':'cached draft'}))
        self.assertIsNone(outcome_of(lambda:agents.lookup('codex',prompt,'draft','píše',self.cache)))
        got=outcome_of(lambda:agents.codex(prompt,'draft','píše',self.cache))
        self.assertIsInstance(got,Reply)
        self.assertFalse(got.call.cached)
        self.assertEqual(len(self.lines()),1)
        self.assertEqual(json.loads(entry.read_text()),{'text':got.text,'session':None})
        claude_prompt=self.prompt('blind')
        (self.cache/(agents.cache_key('claude',claude_prompt,None)+'.json')).write_text(json.dumps({'text':'x'}))
        self.assertIsNone(outcome_of(lambda:agents.lookup('claude',claude_prompt,'blind','píše',self.cache)))

    def test_workdir_setup_failure(self):
        with mock.patch('tempfile.mkdtemp',side_effect=OSError('no temporary space')):
            got=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache))
        self.assertIsInstance(got,Failure)
        self.assertIn('no temporary space',got.reason)
        self.assertFalse(got.call.started)
        tally=agents.ledger([got.call])
        self.assertEqual((tally['total'],tally['codex']),(0,0))
        self.assertEqual(self.lines(),[])

    def test_workdir_cleanup_failure(self):
        with mock.patch('shutil.rmtree',side_effect=OSError('directory busy')):
            got=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache))
        self.assertIsInstance(got,Failure)
        for part in ('could not remove the working directory','directory busy','discarded'):
            self.assertIn(part,got.reason)
        self.assertEqual(len(self.lines()),1)
        self.assertEqual(agents.ledger([got.call])['codex'],1)
        self.assertIsNone(agents.lookup('codex',self.prompt(),'draft','píše',self.cache))
        os.environ['FAKE_AGENT_EXIT']='1'
        with mock.patch('shutil.rmtree',side_effect=OSError('directory busy')):
            failed=outcome_of(lambda:agents.codex(self.prompt(),'draft','píše',self.cache))
        self.assertIsInstance(failed,Failure)
        self.assertIn('exit 1',failed.reason);self.assertIn('directory busy',failed.reason)
        self.assertTrue(failed.call.started)

    def test_cache_cleanup_failure_both_providers(self):
        calls=(('codex',lambda:agents.codex(self.prompt(),'draft','píše',self.cache)),
               ('claude',lambda:agents.claude(self.prompt('blind'),'blind','píše',self.cache,self.work)))
        for provider,call in calls:
            with mock.patch.object(agents.os,'replace',side_effect=PermissionError('replace denied')), \
                 mock.patch.object(agents.Path,'unlink',side_effect=PermissionError('unlink denied')):
                got=outcome_of(call)
            self.assertIsInstance(got,Failure,(provider,got))
            self.assertTrue(got.reason.startswith('could not cache reply: '),got.reason)
            self.assertLess(got.reason.index('replace denied'),got.reason.index('unlink denied'))
            tally=agents.ledger([got.call])
            self.assertEqual((tally[provider],tally['total']),(1,1))

    def parts(self):return list(self.cache.glob('*.part')) if self.cache.is_dir() else []

    def test_fresh_envelope_unusable_strings(self):
        S=chr(0xD800)
        for field,value in (('result',S),('session_id','s'+S),('session_id','a'+chr(0)+'b')):
            with self.subTest(field=field,value=ascii(value)):
                envelope={'type':'result','result':'ok','session_id':'s1'};envelope[field]=value
                os.environ['FAKE_AGENT_STDOUT']=json.dumps(envelope)
                prompt=self.prompt('blind')+' '+field+ascii(value)
                before=len(self.lines())
                got=outcome_of(lambda:agents.claude(prompt,'blind','píše',self.cache,self.work))
                self.assertIsInstance(got,Failure)
                self.assertEqual(self.counts(got.call),(1,0,1,0))
                self.assertEqual(len(self.lines()),before+1)
                self.assertIsNone(agents.lookup('claude',prompt,'blind','píše',self.cache))
                self.assertEqual(self.parts(),[])

    def test_cached_unusable_entry_is_miss(self):
        S=chr(0xD800);self.cache.mkdir()
        cases=(('codex',self.prompt(),{'text':S,'session':None},lambda p:agents.codex(p,'draft','píše',self.cache)),
               ('claude',self.prompt('blind'),{'text':'x','session':'a'+chr(0)+'b'},
                lambda p:agents.claude(p,'blind','píše',self.cache,self.work)))
        for provider,prompt,entry,call in cases:
            with self.subTest(provider=provider):
                path=self.cache/(agents.cache_key(provider,prompt,None)+'.json')
                path.write_text(json.dumps(entry))
                self.assertIsNone(outcome_of(lambda:agents.lookup(provider,prompt,'x','píše',self.cache)))
                before=len(self.lines())
                got=outcome_of(lambda:call(prompt))
                self.assertIsInstance(got,Reply)
                self.assertFalse(got.call.cached)
                self.assertEqual(len(self.lines()),before+1)
                self.assertEqual(json.loads(path.read_text(encoding='utf-8'))['text'],got.text)

    def test_store_unusable_text(self):
        got=outcome_of(lambda:agents._store(self.cache,'k',chr(0xD800),None))
        self.assertIsInstance(got,str)
        self.assertTrue(got.startswith('could not cache reply: '),got)
        self.assertEqual(self.parts(),[])

    def test_unusable_prompt_not_started(self):
        prompt=self.prompt()+'pí'+chr(0xD800)
        for call in (lambda:agents.codex(prompt,'draft','píše',self.cache),
                     lambda:agents.claude(prompt,'blind','píše',self.cache,self.work)):
            got=outcome_of(call)
            self.assertIsInstance(got,Failure)
            self.assertFalse(got.call.started)
            self.assertEqual(agents.ledger([got.call])['total'],0)
            self.assertIsNone(outcome_of(lambda:agents.lookup('codex',prompt,'draft','píše',self.cache)))
        self.assertEqual(self.lines(),[])

    def test_unusable_resume_not_started(self):
        for session in ('a'+chr(0)+'b','s'+chr(0xD800)):
            with self.subTest(session=ascii(session)):
                got=outcome_of(lambda:agents.claude(self.prompt('judgment'),'judgment','píše',self.cache,self.work,resume=session))
                self.assertIsInstance(got,Failure)
                self.assertFalse(got.call.started)
                self.assertIsNone(outcome_of(lambda:agents.lookup('claude',self.prompt('judgment'),'judgment','píše',self.cache,session)))
        self.assertEqual(self.lines(),[])

if __name__=='__main__':unittest.main()
