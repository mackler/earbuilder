import io,json,sys,tempfile,unittest,urllib.error,urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import web_sources as w

HOST='https://example.test'
ALLOW='User-agent: *\nAllow: /\n'
DENY='User-agent: *\nDisallow: /\n'
PERMIT={'example.test':w.Permitted('https://example.test/terms','personal use permitted'),
        'other.test':w.Permitted('https://other.test/terms','personal use permitted')}

class FakeOpener:
    def __init__(self,pages,errors=()):
        self.pages=pages;self.errors=set(errors);self.calls=[]
    def __call__(self,request,timeout=None):
        url=request.full_url if hasattr(request,'full_url') else request
        self.calls.append(url)
        if url in self.errors:raise urllib.error.URLError('connection refused by fake')
        return io.BytesIO(self.pages[url].encode())

class Clock:
    def __init__(self):self.now=1000.0;self.slept=[]
    def __call__(self):return self.now
    def sleep(self,s):self.slept.append(s);self.now+=s

def manual():
    return {'url':'https://slovnik.juls.savba.sk/?w=p%C3%ADsa%C5%A5','edition':'Krátky slovník slovenského jazyka 4',
            'terms':'copied by hand for personal use','retrieved':'2026-12-28',
            'senses':[{'number':'1','gloss':'synthetic gloss one','phrases':['písať list'],
                       'examples':[{'text':'Mama píše list.','locator':'kssj4 písať 1/1'}]},
                      {'number':'2','gloss':'synthetic gloss two','phrases':['pero píše'],
                       'examples':[{'text':'Pero dobre píše.','locator':'kssj4 písať 2/1'}]}]}

class WebCacheTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.dir=Path(self.tmp.name)
        self.clock=Clock()
    def tearDown(self):self.tmp.cleanup()
    def cache(self,opener,automation=PERMIT):
        return w.WebCache(self.dir,opener,self.clock,self.clock.sleep,automation=automation)

    def test_fetch_then_cache(self):
        o=FakeOpener({HOST+'/robots.txt':ALLOW,HOST+'/a':'page á',HOST+'/b':'page b'})
        c=self.cache(o)
        got=c.get(HOST+'/a')
        self.assertIsInstance(got,w.Fetched)
        self.assertEqual(got.body,'page á')
        record=json.loads((self.dir/(w.fixture_name(HOST+'/a')+'.json')).read_text())
        for k in ('url','retrieved','terms','sha256','body'):self.assertIn(k,record)
        self.assertEqual(o.calls,[HOST+'/robots.txt',HOST+'/a'])
        self.assertEqual(c.get(HOST+'/a'),got)
        self.assertEqual(o.calls,[HOST+'/robots.txt',HOST+'/a'])
        c.get(HOST+'/b')
        self.assertEqual(o.calls,[HOST+'/robots.txt',HOST+'/a',HOST+'/b'])

    def test_robots_disallow(self):
        o=FakeOpener({HOST+'/robots.txt':DENY,HOST+'/a':'x'})
        got=self.cache(o).get(HOST+'/a')
        self.assertIsInstance(got,w.Unavailable)
        self.assertIn('robots.txt',got.reason)
        self.assertEqual(o.calls,[HOST+'/robots.txt'])

    def test_forbidden_terms_never_fetch(self):
        o=FakeOpener({})
        got=self.cache(o,{'example.test':w.Forbidden('https://example.test/terms','no automated queries')}).get(HOST+'/a')
        self.assertTrue(got.reason.startswith('terms forbid automated access'),got.reason)
        self.assertEqual(o.calls,[])
        unknown=self.cache(o,{}).get('https://unknown.test/a')
        self.assertIn('no recorded terms decision',unknown.reason)
        self.assertEqual(o.calls,[])

    def test_rate_limit(self):
        o=FakeOpener({HOST+'/robots.txt':ALLOW,HOST+'/a':'a',HOST+'/b':'b',
                      'https://other.test/robots.txt':ALLOW,'https://other.test/a':'a'})
        c=self.cache(o)
        c.get(HOST+'/a');c.get(HOST+'/b')
        self.assertTrue(self.clock.slept)
        self.assertAlmostEqual(sum(self.clock.slept[:1]),2.0)
        before=len(self.clock.slept)
        self.clock.now+=100
        c.get('https://other.test/a')
        self.assertEqual(len(self.clock.slept)-before,1)  # only between other.test's robots.txt and page

    def test_network_error(self):
        o=FakeOpener({HOST+'/robots.txt':ALLOW},errors=[HOST+'/a'])
        got=self.cache(o).get(HOST+'/a')
        self.assertIsInstance(got,w.Unavailable)
        self.assertIn('connection refused by fake',got.reason)
        self.assertFalse((self.dir/(w.fixture_name(HOST+'/a')+'.json')).exists())

    def test_fixture_opener(self):
        (self.dir/(w.fixture_name(HOST+'/a')+'.html')).write_text('served')
        o=w.fixture_opener(self.dir)
        try:served=o(urllib.request.Request(HOST+'/a')).read().decode()
        except urllib.error.URLError as e:served='refused: '+str(e)
        self.assertEqual(served,'served')
        with self.assertRaises(urllib.error.URLError):o(urllib.request.Request(HOST+'/missing'))

    def test_manual_senses_round_trip(self):
        got=w.parse_manual_senses('písať',manual())
        self.assertIsInstance(got,tuple)
        self.assertEqual([s.id for s in got],['manual:písať:1','manual:písať:2'])
        ex=got[0].examples[0]
        self.assertEqual((ex.text,ex.category,ex.acquisition,ex.edition,ex.terms,ex.retrieved,ex.locator,ex.sense_id),
            ('Mama píše list.','dictionary','manual','Krátky slovník slovenského jazyka 4','copied by hand for personal use',
             '2026-12-28','kssj4 písať 1/1','manual:písať:1'))
        self.assertEqual(got[1].examples[0].sense_id,'manual:písať:2')
        self.assertEqual(got[0].phrases,('písať list',))
        self.assertTrue(ex.id)

    def test_manual_senses_missing_provenance(self):
        for path,edit in (('$.retrieved',lambda v:v.pop('retrieved')),('$.terms',lambda v:v.pop('terms')),
                          ('$.senses[0].examples[0].locator',lambda v:v['senses'][0]['examples'][0].pop('locator'))):
            v=manual();edit(v)
            got=w.parse_manual_senses('písať',v)
            self.assertIsInstance(got,w.Unavailable)
            self.assertIn(path,got.reason)
        v=manual();v['retrieved']='yesterday'
        self.assertIn('$.retrieved',w.parse_manual_senses('písať',v).reason)

    def test_juls_senses_unavailable(self):
        # Case D-B: robots.txt of slovnik.juls.savba.sk disallows every query (Disallow: /*?*).
        o=FakeOpener({})
        c=w.WebCache(self.dir,o,self.clock,self.clock.sleep)
        got=w.juls_senses('písať',c)
        self.assertIsInstance(got,w.Unavailable)
        self.assertIn('robots.txt',got.reason)
        self.assertTrue(got.reason.startswith('terms forbid automated access'),got.reason)
        self.assertEqual(o.calls,[])

if __name__=='__main__':unittest.main()
