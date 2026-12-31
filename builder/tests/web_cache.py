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

    def test_malformed_record_is_miss(self):
        good={'url':HOST+'/a','body':'old','retrieved':'2026-12-28','terms':{'url':'u','summary':'s'}}
        contents={'undecodable':b'\xff\xfe','truncated':b'{"url": ','list':b'[]',
                  'body 1':json.dumps(dict(good,body=1)).encode(),
                  'no terms':json.dumps({k:v for k,v in good.items() if k!='terms'}).encode()}
        for case in ('robots','page'):
            for name,content in contents.items():
                with self.subTest(case=case,content=name), tempfile.TemporaryDirectory() as d:
                    o=FakeOpener({HOST+'/robots.txt':ALLOW,HOST+'/a':'served a',HOST+'/b':'served b'})
                    c=w.WebCache(Path(d),o,self.clock,self.clock.sleep,automation=PERMIT)
                    if case=='page':
                        self.assertIsInstance(c.get(HOST+'/b'),w.Fetched)
                        bad=HOST+'/a'
                    else:bad=HOST+'/robots.txt'
                    c.record_path(bad).write_bytes(content)
                    got=outcome_of(lambda:c.get(HOST+'/a'))
                    self.assertIsInstance(got,w.Fetched)
                    self.assertEqual(got.body,'served a')
                    self.assertIn(bad,o.calls)
                    record=json.loads(c.record_path(bad).read_text(encoding='utf-8'))
                    self.assertEqual(record['body'],ALLOW if case=='robots' else 'served a')

    def test_cached_unusable_text_is_miss(self):
        S=chr(0xD800)
        def record(url,body):
            return {'url':url,'retrieved':'2026-12-28','terms':{'url':HOST+'/terms','summary':'personal use permitted'},
                    'sha256':'0'*64,'body':body}
        cases={'robots.txt body':None,'page body':('body',),'url':('url',),'retrieved':('retrieved',),
               'terms.url':('terms','url'),'terms.summary':('terms','summary')}
        for name,field in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as d:
                o=FakeOpener({HOST+'/robots.txt':ALLOW,HOST+'/a':'served a',HOST+'/b':'served b'})
                c=w.WebCache(Path(d),o,self.clock,self.clock.sleep,automation=PERMIT)
                page=HOST+'/a'
                if field is None:
                    bad=HOST+'/robots.txt'
                    value=record(bad,'User-agent: *\nDisallow: /p'+S)
                    expected=[bad,page];kept=ALLOW
                else:
                    self.assertIsInstance(c.get(HOST+'/b'),w.Fetched)
                    bad=page;value=record(page,'old a')
                    target=value
                    for k in field[:-1]:target=target[k]
                    target[field[-1]]='pí'+S+'še'
                    expected=[HOST+'/robots.txt',HOST+'/b',page];kept='served a'
                c.record_path(bad).write_bytes(json.dumps(value).encode('ascii'))
                got=outcome_of(lambda:c.get(page))
                self.assertIsInstance(got,w.Fetched)
                self.assertEqual(got.body,'served a')
                self.assertEqual(o.calls,expected)
                stored=json.loads(c.record_path(bad).read_bytes().decode('utf-8',errors='strict'))
                self.assertEqual(stored['body'],kept)

    def test_cached_slovak_record_kept(self):
        o=FakeOpener({})
        c=self.cache(o)
        page=HOST+'/a'
        value={'url':page,'retrieved':'2026-12-28','terms':{'url':HOST+'/terms','summary':'osobné použitie povolené'},
               'sha256':'0'*64,'body':'Mama píše list. Čítať úlohu.'}
        c.record_path(page).write_bytes(json.dumps(value).encode('ascii'))
        got=c.get(page)
        self.assertIsInstance(got,w.Fetched)
        self.assertEqual(got.body,'Mama píše list. Čítať úlohu.')
        self.assertEqual(o.calls,[])

    def test_unwritable_cache_directory(self):
        blocked=self.dir/'blocked';blocked.write_text('a file')
        o=FakeOpener({HOST+'/robots.txt':ALLOW,HOST+'/a':'x'})
        c=w.WebCache(blocked,o,self.clock,self.clock.sleep,automation=PERMIT)
        got=outcome_of(lambda:c.get(HOST+'/a'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertTrue(got.reason.startswith('robots.txt could not be read: could not cache the record: '),got.reason)
        self.assertEqual(o.calls,[HOST+'/robots.txt'])

    def test_failed_replace_removes_partial_file(self):
        from unittest import mock
        for case in ('robots','page'):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as d:
                o=FakeOpener({HOST+'/robots.txt':ALLOW,HOST+'/a':'served a',HOST+'/b':'served b'})
                c=w.WebCache(Path(d),o,self.clock,self.clock.sleep,automation=PERMIT)
                if case=='page':self.assertIsInstance(c.get(HOST+'/b'),w.Fetched)
                with mock.patch.object(w.os,'replace',side_effect=PermissionError('replace denied')):
                    got=outcome_of(lambda:c.get(HOST+'/a'))
                self.assertIsInstance(got,w.Unavailable)
                self.assertIn('could not cache the record',got.reason)
                self.assertIn('replace denied',got.reason)
                self.assertEqual(list(Path(d).glob('*.part')),[])
                before=len(o.calls)
                again=c.get(HOST+'/a')
                self.assertIsInstance(again,w.Fetched)
                self.assertGreater(len(o.calls),before)

    def test_failed_temporary_file(self):
        from unittest import mock
        o=FakeOpener({HOST+'/robots.txt':ALLOW,HOST+'/a':'x'})
        c=self.cache(o)
        with mock.patch.object(w.tempfile,'NamedTemporaryFile',side_effect=OSError('no temporary space')):
            got=outcome_of(lambda:c.get(HOST+'/a'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertIn('no temporary space',got.reason)

    def test_failed_cleanup_reported(self):
        from unittest import mock
        o=FakeOpener({HOST+'/robots.txt':ALLOW,HOST+'/a':'x',HOST+'/b':'y'})
        c=self.cache(o)
        self.assertIsInstance(c.get(HOST+'/b'),w.Fetched)
        with mock.patch.object(w.os,'replace',side_effect=PermissionError('replace denied')), \
             mock.patch.object(w.Path,'unlink',side_effect=PermissionError('unlink denied')):
            got=outcome_of(lambda:c.get(HOST+'/a'))
        self.assertIsInstance(got,w.Unavailable)
        self.assertIn('replace denied',got.reason)
        self.assertIn('unlink denied',got.reason)
        self.assertLess(got.reason.index('replace denied'),got.reason.index('unlink denied'))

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

    def test_manual_senses_unusable_text(self):
        S=chr(0xD800)
        def at(path):
            def put(v):
                bad='pí'+S+'še'
                if path in ('$.url','$.edition','$.terms','$.retrieved'):v[path[2:]]=bad
                elif path=='$.senses[0].number':v['senses'][0]['number']=bad
                elif path=='$.senses[0].gloss':v['senses'][0]['gloss']=bad
                elif path=='$.senses[0].phrases[0]':v['senses'][0]['phrases'][0]=bad
                elif path=='$.senses[0].examples[0].text':v['senses'][0]['examples'][0]['text']=bad
                else:v['senses'][0]['examples'][0]['locator']=bad
                return v
            return put
        for path in ('$.url','$.edition','$.terms','$.retrieved','$.senses[0].number','$.senses[0].gloss',
                     '$.senses[0].phrases[0]','$.senses[0].examples[0].text','$.senses[0].examples[0].locator'):
            with self.subTest(path=path):
                v=at(path)(manual())
                got=outcome_of(lambda:w.parse_manual_senses('písať',v))
                self.assertIsInstance(got,w.Unavailable)
                self.assertEqual(got.reason,'invalid senses file: '+path+' must be valid UTF-8 text')
                got.reason.encode('utf-8');got.url.encode('utf-8')

    def test_manual_senses_unusable_lemma(self):
        S=chr(0xD800)
        got=outcome_of(lambda:w.parse_manual_senses('pí'+S+'sať',manual()))
        self.assertIsInstance(got,w.Unavailable)
        self.assertEqual(got.reason,'lemma must be valid UTF-8 text')

    def test_manual_senses_keep_slovak_text(self):
        v=manual()
        v['senses'][0].update(gloss='kto píše úlohu',phrases=['písať úlohu','čítať a písať'])
        v['senses'][0]['examples'][0]['text']='Píše úlohu, potom bude čítať.'
        v['senses'][1].update(gloss='čítať a písať',phrases=['úloha'])
        got=w.parse_manual_senses('písať',v)
        self.assertIsInstance(got,tuple)
        for sense,entry in zip(got,v['senses']):
            self.assertEqual(sense.gloss,entry['gloss'])
            self.assertEqual(sense.phrases,tuple(entry['phrases']))
            self.assertEqual([e.text for e in sense.examples],[e['text'] for e in entry['examples']])

    def test_synthetic_senses_fixture(self):
        v=json.loads((Path(__file__).parent/'fixtures'/'senses'/'pisat-synthetic.json').read_text(encoding='utf-8'))
        self.assertEqual(sorted(v),['edition','retrieved','senses','terms','url'])
        self.assertEqual(v['edition'],'synthetic test fixture, not a published source')
        got=w.parse_manual_senses('písať',v)
        self.assertIsInstance(got,tuple,got)
        self.assertEqual([s.number for s in got],['1','2','3','4','5'])
        self.assertEqual([s.id for s in got],['manual:písať:%d'%n for n in range(1,6)])
        for sense,entry in zip(got,v['senses']):
            self.assertEqual([e.text for e in sense.examples],[e['text'] for e in entry['examples']])
            self.assertEqual([e.locator for e in sense.examples],[e['locator'] for e in entry['examples']])
            self.assertEqual({e.edition for e in sense.examples},{v['edition']})

    def test_manual_senses_refusals(self):
        def no_senses(v):v['senses']=[];return v
        def no_gloss(v):v['senses'][0].pop('gloss');return v
        for name,v in (('empty senses',no_senses(manual())),('no gloss',no_gloss(manual())),
                       ('list',[manual()]),('text','písať'),('number',5)):
            with self.subTest(name):
                self.assertIsInstance(outcome_of(lambda:w.parse_manual_senses('písať',v)),w.Unavailable)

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
