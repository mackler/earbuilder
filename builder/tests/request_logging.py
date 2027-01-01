"""The request log of each authoring run: its format, parsing, reading and baseline. Synthetic values only."""
import json,random,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import agents
import author_form
import request_log as rl
from agents import Call

UNITS=('písať','píšem','píšeš','písal','píš','píšuc')
PURPOSES=('draft','repair','blind','judgment')

def random_calls(rnd,n):
    return tuple(Call(rnd.choice(('codex','claude')),rnd.choice(PURPOSES),rnd.choice(UNITS),rnd.random()<0.3,rnd.random()<0.9)
                 for _ in range(n))

def roundtrip(value):return json.loads(json.dumps(value,ensure_ascii=False))

class RequestLogFormat(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.home=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()

    def test_roundtrip(self):
        rnd=random.Random(7)
        for _ in range(300):
            calls=random_calls(rnd,rnd.randint(0,12))
            got=rl.parse(roundtrip(rl.entry('písať','author-slice','present',calls)))
            self.assertIsInstance(got,rl.RunLog)
            self.assertEqual((got.lemma,got.command,got.scope),('písať','author-slice','present'))
            self.assertEqual([(c.provider,c.purpose,c.unit,c.cached,c.started) for c in got.calls],
                             [(c.provider,c.purpose,c.unit,c.cached,c.started) for c in calls])
            self.assertEqual(agents.ledger(got.calls),agents.ledger(calls))

    def test_refusals(self):
        good=rl.entry('písať','author-form','písať VIe+',(Call('codex','draft','písať',False,True),))
        call=good['calls'][0]
        cases={'object':[],'format':dict(good,format='request-log-v0'),'lemma':dict(good,lemma=3),
               'command':dict(good,command='author-word'),'scope':dict(good,scope=None),'calls':dict(good,calls={}),
               'provider':dict(good,calls=[dict(call,provider='gemini')]),'purpose':dict(good,calls=[dict(call,purpose=1)]),
               'unit':dict(good,calls=[dict(call,unit=None)]),'cached':dict(good,calls=[dict(call,cached='no')]),
               'started':dict(good,calls=[dict(call,started=1)]),
               'lemma ':{k:v for k,v in good.items() if k!='lemma'},'command ':{k:v for k,v in good.items() if k!='command'},
               'command  ':dict(good,command=7),'scope ':{k:v for k,v in good.items() if k!='scope'}}
        for field,value in cases.items():
            got=rl.parse(value)
            self.assertIsInstance(got,rl.InvalidLog,field)
            self.assertIn(field.strip(),got.reason,field)
        missing={k:v for k,v in good.items() if k!='scope'}
        self.assertIsInstance(rl.parse(missing),rl.InvalidLog)
        self.assertIn('scope',rl.parse(missing).reason)
        base=rl.baseline_entry('písať',('píšem',))
        self.assertEqual(rl.parse_baseline(roundtrip(base)),rl.Baseline(('píšem',)))
        for field,value in {'format':dict(base,format='x'),'spellings':dict(base,spellings='píšem'),
                            'spellings ':dict(base,spellings=[3])}.items():
            got=rl.parse_baseline(value)
            self.assertIsInstance(got,rl.InvalidLog,field)
            self.assertIn(field.strip(),got.reason,field)

    def test_invalid_file_stops(self):
        rl.save(self.home,'písať','20270101T000000000000Z-1',rl.entry('písať','author-form','písať VIe+',()),())
        bad=self.home/'requests'/'písať'/'runs'/'20270101T000000000001Z-1.json'
        bad.write_text('{"format": "request-log-v1"}',encoding='utf-8')
        with self.assertRaises(author_form.Stop) as caught:rl.read(self.home,'písať')
        self.assertIn(str(bad),caught.exception.problem)
        bad.write_text('{',encoding='utf-8')
        with self.assertRaises(author_form.Stop) as caught:rl.read(self.home,'písať')
        self.assertIn(str(bad),caught.exception.problem)

    def test_nothing_logged(self):
        self.assertEqual(rl.read(self.home,'písať'),((),rl.Unlogged()))

    def test_many_logs(self):
        rnd=random.Random(11)
        ids=['20270101T%06d000000Z-%d'%(n,100+n) for n in range(500)]
        logs={i:random_calls(rnd,rnd.randint(0,6)) for i in ids}
        logs[ids[250]]+=(Call('claude','judgment','x'*10000,False,True),)
        order=list(ids);rnd.shuffle(order)
        for i in order:rl.save(self.home,'písať',i,rl.entry('písať','author-slice','present',logs[i]),('píšem',))
        runs,baseline=rl.read(self.home,'písať')
        self.assertEqual(len(runs),500)
        self.assertEqual(baseline,rl.Baseline(('píšem',)))
        flat=[c for i in ids for c in logs[i]]
        self.assertEqual(agents.ledger([c for r in runs for c in r.calls]),agents.ledger(flat))
        self.assertEqual([len(r.calls) for r in runs],[len(logs[i]) for i in ids])

    def test_baseline_written_once(self):
        value=rl.entry('písať','author-form','písať VIe+',())
        rl.save(self.home,'písať','a',value,('píšem',))
        rl.save(self.home,'písať','b',value,('píšem','píšeš'))
        self.assertEqual(rl.read(self.home,'písať')[1],rl.Baseline(('píšem',)))
        self.assertEqual(len(rl.read(self.home,'písať')[0]),2)

    def test_prior_spellings(self):
        self.assertEqual(rl.prior_spellings(self.home,'písať'),())
        for spelling in ('píšu','píšem'):
            path=self.home/'authoring'/'písať'/spelling/'sense-1.json';path.parent.mkdir(parents=True);path.write_text('{}')
        (self.home/'authoring'/'písať'/'písal').mkdir()
        self.assertEqual(rl.prior_spellings(self.home,'písať'),('píšem','píšu'))

if __name__=='__main__':unittest.main()
