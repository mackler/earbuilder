import email.message,http.client,io,json,sys,tempfile,unittest,urllib.error,urllib.request,urllib.response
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
        hosts={'a.test':w.Permitted('http://a.test/terms','ok'),'b.test':w.Permitted('http://b.test/terms','ok')}
        o=FakeOpener({'http://a.test/robots.txt':ALLOW,'http://a.test/p1':'1','http://a.test/p2':'2',
                      'http://b.test/robots.txt':ALLOW,'http://b.test/p1':'1'})
        self.clock.now=0.0
        c=w.WebCache(self.dir,o,self.clock,self.clock.sleep,automation=hosts,min_interval=2.0)
        slept=lambda:[round(x,3) for x in self.clock.slept]
        c.get('http://a.test/p1')
        self.assertEqual(slept(),[2.0])
        self.clock.now+=0.5
        c.get('http://a.test/p2')
        self.assertEqual(slept(),[2.0,1.5])
        c.get('http://b.test/p1')
        self.assertEqual(slept(),[2.0,1.5,2.0])
        self.assertEqual(o.calls,['http://a.test/robots.txt','http://a.test/p1','http://a.test/p2',
                                  'http://b.test/robots.txt','http://b.test/p1'])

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

def outcome_of(thunk):
    """The result of thunk, or the exception it raised, so an escape fails an assertion."""
    try:return thunk()
    except Exception as e:return e

class Routes(urllib.request.BaseHandler):
    """A protocol handler ahead of urllib's own, serving {url: (code, headers, body)}."""
    handler_order=100
    def __init__(self,table):self.table=table;self.opened=[]
    def http_open(self,req):
        self.opened.append(req.full_url)
        code,headers,body=self.table[req.full_url]
        message=email.message.Message()
        for k,v in headers.items():message[k]=v
        response=urllib.response.addinfourl(io.BytesIO(body.encode()),message,req.full_url,code)
        response.msg={200:'OK',301:'Moved Permanently',302:'Found'}.get(code,'Status')
        return response

class Broken:
    def read(self):raise http.client.IncompleteRead(b'Disal')
    def __enter__(self):return self
    def __exit__(self,*exc):return False

class Scripted:
    """An opener answering each URL with a page, an exception to raise, or a Broken body."""
    def __init__(self,answers):self.answers=answers;self.calls=[]
    def __call__(self,request,timeout=None):
        url=request.full_url;self.calls.append(url)
        answer=self.answers[url]
        if isinstance(answer,Exception):raise answer
        return answer if isinstance(answer,Broken) else io.BytesIO(answer.encode())

TEST_HOSTS={'allowed.test':w.Permitted('http://allowed.test/terms','personal use permitted'),
            'forbidden.test':w.Forbidden('http://forbidden.test/terms','no automated access')}
A='http://allowed.test'

class WebCacheFaultsTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.dir=Path(self.tmp.name)
        self.clock=Clock()
    def tearDown(self):self.tmp.cleanup()
    def cache(self,opener):
        return w.WebCache(self.dir,opener,self.clock,self.clock.sleep,automation=TEST_HOSTS)
    def recorded(self,url):return (self.dir/(w.fixture_name(url)+'.json')).exists()

    def test_manual_senses_calendar_dates(self):
        for bad in ('2026-02-30','0000-00-00','2026-13-40'):
            v=manual();v['retrieved']=bad
            got=w.parse_manual_senses('písať',v)
            self.assertIsInstance(got,w.Unavailable,bad)
            self.assertEqual(got.reason,'invalid senses file: $.retrieved must be an ISO date (YYYY-MM-DD)')
        v=manual();v['retrieved']='2028-02-29'
        self.assertIsInstance(w.parse_manual_senses('písať',v),tuple)

    def test_robots_server_error(self):
        robots=A+'/robots.txt'
        o=Scripted({robots:urllib.error.HTTPError(robots,503,'Service Unavailable',{},None)})
        got=outcome_of(lambda:self.cache(o).get(A+'/page'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertTrue(got.reason.startswith('robots.txt could not be read: '),got.reason)
        self.assertIn('503',got.reason)
        self.assertEqual(o.calls,[robots])
        self.assertFalse(self.recorded(robots))
        later=Scripted({robots:ALLOW,A+'/page':'page'})
        self.assertIsInstance(self.cache(later).get(A+'/page'),w.Fetched)
        self.assertEqual(later.calls,[robots,A+'/page'])

    def test_robots_not_found_allows(self):
        robots=A+'/robots.txt'
        o=Scripted({robots:urllib.error.HTTPError(robots,404,'Not Found',{},None),A+'/page':'page'})
        self.assertIsInstance(self.cache(o).get(A+'/page'),w.Fetched)

    def test_redirect_to_forbidden_host(self):
        routes=Routes({A+'/robots.txt':(200,{},ALLOW),A+'/page':(302,{'Location':'http://forbidden.test/secret'},''),
                       'http://forbidden.test/secret':(200,{},'secret')})
        got=outcome_of(lambda:self.cache(w.default_opener(routes)).get(A+'/page'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertIn('redirect',got.reason)
        self.assertIn('http://forbidden.test/secret',got.reason)
        self.assertEqual(routes.opened,[A+'/robots.txt',A+'/page'])
        self.assertFalse(self.recorded(A+'/page'))

    def test_redirect_to_disallowed_path(self):
        routes=Routes({A+'/robots.txt':(200,{},'User-agent: *\nDisallow: /private\n'),
                       A+'/open':(301,{'Location':A+'/private'},''),A+'/private':(200,{},'private')})
        got=outcome_of(lambda:self.cache(w.default_opener(routes)).get(A+'/open'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertIn('redirect',got.reason)
        self.assertNotIn(A+'/private',routes.opened)

    def test_robots_redirect(self):
        routes=Routes({A+'/robots.txt':(302,{'Location':A+'/elsewhere'},''),A+'/elsewhere':(200,{},ALLOW),
                       A+'/page':(200,{},'page')})
        got=outcome_of(lambda:self.cache(w.default_opener(routes)).get(A+'/page'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertTrue(got.reason.startswith('robots.txt could not be read: '),got.reason)
        self.assertIn('redirect',got.reason)
        self.assertNotIn(A+'/page',routes.opened)

    def test_interrupted_robots_download(self):
        robots=A+'/robots.txt'
        o=Scripted({robots:Broken()})
        got=outcome_of(lambda:self.cache(o).get(A+'/page'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertTrue(got.reason.startswith('robots.txt could not be read: network error: '),got.reason)
        self.assertIn('IncompleteRead',got.reason)
        self.assertEqual(o.calls,[robots])
        self.assertEqual(list(self.dir.iterdir()),[])
        self.assertIsInstance(self.cache(Scripted({robots:ALLOW,A+'/page':'page'})).get(A+'/page'),w.Fetched)

    def test_interrupted_page_download(self):
        o=Scripted({A+'/robots.txt':ALLOW,A+'/page':Broken()})
        got=outcome_of(lambda:self.cache(o).get(A+'/page'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertTrue(got.reason.startswith('network error: '),got.reason)
        self.assertIn('IncompleteRead',got.reason)
        self.assertFalse(self.recorded(A+'/page'))
        self.assertIsInstance(self.cache(Scripted({A+'/page':'page'})).get(A+'/page'),w.Fetched)

if __name__=='__main__':unittest.main()
