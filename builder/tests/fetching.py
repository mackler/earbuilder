import contextlib,hashlib,io,json,os,subprocess,sys,tempfile,threading,unittest,unittest.mock
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import source_data as sd
from source_data import Source,InvalidRoot,ManifestError,data_root,parse_manifest,decide,regulus_dir,fetch

SCRIPT=Path(__file__).resolve().parents[1]/'source_data.py'
REPO=Path(__file__).resolve().parents[2]

A='a'*64
B='b'*64
def entry(**over):
    base={'id':'a','path':'x/a.txt','url':'https://e/a','version':'1','sha256':A,'licence':'CC0','provenance':'https://e'}
    return {**base,**over}
def manifest(*sources,version='1'):
    return {'version':version,'sources':list(sources)}

class DataRoot(unittest.TestCase):
    repo=Path('/repo')
    def test_default(self):
        self.assertEqual(data_root({},self.repo),self.repo/'data')
        self.assertEqual(data_root({'EARBUILDER_DATA':''},self.repo),self.repo/'data')
    def test_absolute_override(self):
        self.assertEqual(data_root({'EARBUILDER_DATA':'/srv/d'},self.repo),Path('/srv/d'))
    def test_relative_override_is_invalid(self):
        self.assertIsInstance(data_root({'EARBUILDER_DATA':'rel'},self.repo),InvalidRoot)
    def test_regulus_dir(self):
        self.assertEqual(regulus_dir(Path('/d')),Path('/d/regulus'))

class Manifest(unittest.TestCase):
    def test_valid(self):
        parsed=parse_manifest(manifest(entry(),entry(id='b',path='y/b.txt',sha256=B)))
        self.assertEqual(parsed,(Source('a','x/a.txt','https://e/a','1',A,'CC0','https://e'),
                                 Source('b','y/b.txt','https://e/a','1',B,'CC0','https://e')))
    def test_invalid(self):
        missing=entry();del missing['licence']
        cases={
            'version':manifest(entry(),version='2'),
            'missing licence':manifest(missing),
            'non-string version':manifest(entry(version=5)),
            'empty path':manifest(entry(path='')),
            'duplicate id':manifest(entry(),entry(path='y')),
            'short sha':manifest(entry(sha256='a'*63)),
            'uppercase sha':manifest(entry(sha256='A'*64)),
            'absolute path':manifest(entry(path='/a')),
            'dotdot path':manifest(entry(path='a/../b')),
            'duplicate path':manifest(entry(),entry(id='b')),
        }
        for name,value in cases.items():
            with self.subTest(name):
                self.assertIsInstance(parse_manifest(value),ManifestError)

class Decide(unittest.TestCase):
    s=Source('a','x','https://e','1',A,'CC0','p')
    def test_matching_digest_is_present(self):
        self.assertEqual(decide(self.s,A),'present')
    def test_missing_downloads(self):
        self.assertEqual(decide(self.s,None),'download')
    def test_different_downloads(self):
        self.assertEqual(decide(self.s,'f'*64),'download')

def sha(data):return hashlib.sha256(data).hexdigest()

class Fetch(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.dir=Path(self.tmp.name);self.root=self.dir/'data'
        self.origin=self.dir/'origin.bin';self.origin.write_bytes(b'payload')
    def source(self,digest,url=None):
        return Source('s','sub/s.bin',url or self.origin.as_uri(),'1',digest,'CC0','p')
    def parts(self):return list(self.root.rglob('*.part')) if self.root.exists() else []
    def test_fetched(self):
        out=fetch(self.source(sha(b'payload')),self.root)
        self.assertEqual(out.status,'fetched')
        self.assertEqual((self.root/'sub/s.bin').read_bytes(),b'payload')
        self.assertEqual(self.parts(),[])
    def test_mismatch_keeps_target(self):
        target=self.root/'sub/s.bin';target.parent.mkdir(parents=True);target.write_bytes(b'old')
        out=fetch(self.source('f'*64),self.root)
        self.assertEqual(out.status,'mismatch')
        self.assertEqual(target.read_bytes(),b'old')
        self.assertEqual(self.parts(),[])
    def test_missing_origin_fails(self):
        out=fetch(self.source(sha(b'payload'),(self.dir/'absent').as_uri()),self.root)
        self.assertEqual(out.status,'failed')
        self.assertEqual(self.parts(),[])
    def test_partial_transfer_fails(self):
        target=self.root/'sub/s.bin';target.parent.mkdir(parents=True);target.write_bytes(b'old')
        class Broken:
            calls=0
            def read(self,n=-1):
                Broken.calls+=1
                if Broken.calls==1:return b'abc'
                raise OSError('connection reset')
            def __enter__(self):return self
            def __exit__(self,*a):return False
        out=fetch(self.source(sha(b'payload')),self.root,opener=lambda url:Broken())
        self.assertEqual(out.status,'failed')
        self.assertEqual(target.read_bytes(),b'old')
        self.assertEqual(self.parts(),[])

class Cli(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.dir=Path(self.tmp.name);self.data=self.dir/'data'
    def origin(self,name,data):
        path=self.dir/name;path.write_bytes(data);return path
    def write_manifest(self,sources,version='1'):
        path=self.dir/'manifest.json'
        path.write_text(json.dumps({'version':version,'sources':sources}));return path
    def src(self,id,origin,digest):
        return entry(id=id,path=f'{id}/{id}.bin',url=origin.as_uri(),sha256=digest,version=f'v-{id}',licence=f'L-{id}')
    def run_cli(self,manifest,*args,data=None):
        env={**os.environ,'EARBUILDER_DATA':str(data or self.data)}
        result=subprocess.run([sys.executable,str(SCRIPT),'--manifest',str(manifest),*args],
                              cwd=self.dir,env=env,capture_output=True,text=True)
        lines=[json.loads(l) for l in result.stdout.splitlines() if l.startswith('{')]
        return result,lines
    def two(self):
        oa,ob=self.origin('a',b'A'),self.origin('b',b'B')
        return oa,ob,self.write_manifest([self.src('a',oa,sha(b'A')),self.src('b',ob,sha(b'B'))])
    def test_fetch_then_skip(self):
        oa,ob,m=self.two()
        result,lines=self.run_cli(m,'fetch')
        self.assertEqual(result.returncode,0)
        self.assertEqual([(l['id'],l['status']) for l in lines],[('a','fetched'),('b','fetched')])
        oa.unlink();ob.unlink()
        result,lines=self.run_cli(m,'fetch')
        self.assertEqual(result.returncode,0)
        self.assertEqual([(l['id'],l['status']) for l in lines],[('a','present'),('b','present')])
    def test_selected_ids(self):
        _,_,m=self.two()
        result,lines=self.run_cli(m,'fetch','b')
        self.assertEqual([(l['id'],l['status']) for l in lines],[('b','fetched')])
        self.assertFalse((self.data/'a/a.bin').exists())
    def test_continues_after_failure(self):
        ob=self.origin('b',b'B')
        m=self.write_manifest([self.src('a',self.dir/'absent',sha(b'A')),self.src('b',ob,sha(b'B'))])
        result,lines=self.run_cli(m,'fetch')
        self.assertEqual(result.returncode,1)
        self.assertEqual([l['status'] for l in lines],['failed','fetched'])
        self.assertTrue((self.data/'b/b.bin').exists())
    def test_mismatch_exits_1(self):
        oa=self.origin('a',b'A')
        result,lines=self.run_cli(self.write_manifest([self.src('a',oa,'f'*64)]),'fetch')
        self.assertEqual(result.returncode,1)
        self.assertEqual([l['status'] for l in lines],['mismatch'])
    def test_list(self):
        oa,ob,oc=self.origin('a',b'A'),self.origin('b',b'B'),self.origin('c',b'C')
        m=self.write_manifest([self.src('a',oa,sha(b'A')),self.src('b',ob,sha(b'B')),self.src('c',oc,sha(b'C'))])
        (self.data/'b').mkdir(parents=True);(self.data/'b/b.bin').write_bytes(b'B')
        (self.data/'c').mkdir(parents=True);(self.data/'c/c.bin').write_bytes(b'wrong')
        for o in (oa,ob,oc):o.unlink()
        result,lines=self.run_cli(m,'list')
        self.assertEqual(result.returncode,0)
        self.assertEqual([(l['id'],l['status'],l['version'],l['licence']) for l in lines],
                         [('a','missing','v-a','L-a'),('b','present','v-b','L-b'),('c','mismatch','v-c','L-c')])
    def test_exit_2(self):
        _,_,m=self.two()
        bad=self.dir/'bad.json';bad.write_text('{"version":"2","sources":[]}')
        result,_=self.run_cli(bad,'fetch')
        self.assertEqual(result.returncode,2);self.assertTrue(result.stderr.strip())
        result,_=self.run_cli(m,'fetch',data='rel')
        self.assertEqual(result.returncode,2)
        result,_=self.run_cli(m,'fetch','nope')
        self.assertEqual(result.returncode,2)
        self.assertFalse(self.data.exists())
    def test_path(self):
        real=SCRIPT.parent/'source-data.json'
        result,_=self.run_cli(real,'path','ud-snk-dev')
        self.assertEqual(result.stdout.strip(),str(self.data/'ud-slovak-snk-r2.15/sk_snk-ud-dev.conllu'))
        result,_=self.run_cli(real,'path','regulus')
        self.assertEqual(result.stdout.strip(),str(self.data/'regulus'))
        result,_=self.run_cli(real,'path','nope')
        self.assertEqual(result.returncode,2)

def no_raise(test,fn,*args):
    try:return fn(*args)
    except Exception as e:test.fail(f'raised {e!r}')

def unreadable(test,path):
    """Make path mode 0o000 for the test; restored in cleanup so removal still works."""
    path.chmod(0o000);test.addCleanup(lambda:path.exists() and path.chmod(0o600))
    test.assertFalse(os.access(path,os.R_OK),'the test must not run as root')

def unsearchable(test,directory,inside):
    """Make directory mode 0o600 (readable, not searchable) for the test; restored to 0o700 in cleanup."""
    directory.chmod(0o600);test.addCleanup(lambda:directory.exists() and directory.chmod(0o700))
    test.assertFalse(os.access(inside,os.R_OK),'the test must not run as root')

class Failures(unittest.TestCase):
    """Filesystem failures are per-source outcomes, never tracebacks (W1-R1-1-2)."""
    setUp=Cli.setUp;origin=Cli.origin;write_manifest=Cli.write_manifest;run_cli=Cli.run_cli
    def manifest_with(self,a_path):
        oa,ob=self.origin('a',b'A'),self.origin('b',b'B')
        return self.write_manifest([entry(id='a',path=a_path,url=oa.as_uri(),sha256=sha(b'A')),
                                    entry(id='b',path='b/b.bin',url=ob.as_uri(),sha256=sha(b'B'))])
    def check(self,result,lines,code,statuses):
        self.assertNotIn('Traceback',result.stderr)
        self.assertEqual(result.returncode,code)
        self.assertEqual([(l['id'],l['status']) for l in lines],statuses)
    def test_unreadable_cached_file(self):
        m=self.manifest_with('a/a.bin')
        target=self.data/'a/a.bin';target.parent.mkdir(parents=True);target.write_bytes(b'old')
        unreadable(self,target)
        result,lines=self.run_cli(m,'fetch')
        target.chmod(0o600)
        self.check(result,lines,1,[('a','failed'),('b','fetched')])
        self.assertTrue(lines[0]['detail'])
        self.assertEqual(target.read_bytes(),b'old')
    def test_list_unreadable(self):
        m=self.manifest_with('a/a.bin')
        target=self.data/'a/a.bin';target.parent.mkdir(parents=True);target.write_bytes(b'old')
        unreadable(self,target)
        result,lines=self.run_cli(m,'list')
        self.check(result,lines,0,[('a','unreadable'),('b','missing')])
        self.assertTrue(lines[0]['detail'])
    def test_parent_is_a_file(self):
        m=self.manifest_with('blocker/a.bin')
        self.data.mkdir();blocker=self.data/'blocker';blocker.write_bytes(b'keep')
        result,lines=self.run_cli(m,'fetch')
        self.check(result,lines,1,[('a','failed'),('b','fetched')])
        self.assertTrue(lines[0]['detail'])
        self.assertEqual(blocker.read_bytes(),b'keep')
    def test_failed_replacement(self):
        m=self.manifest_with('a/a.bin')
        target=self.data/'a/a.bin';target.mkdir(parents=True);(target/'keep').write_bytes(b'keep')
        result,lines=self.run_cli(m,'fetch')
        self.check(result,lines,1,[('a','failed'),('b','fetched')])
        self.assertFalse((self.data/'a/a.bin.part').exists())
        self.assertEqual(sorted(p.name for p in target.iterdir()),['keep'])
        self.assertEqual((target/'keep').read_bytes(),b'keep')
    def test_file_sha256_unreadable(self):
        path=self.dir/'locked';path.write_bytes(b'x');unreadable(self,path)
        self.assertIsInstance(no_raise(self,sd.file_sha256,path),sd.Unreadable)
    def test_file_sha256_missing(self):
        self.assertIsNone(sd.file_sha256(self.dir/'absent'))
    def test_file_sha256_unsearchable_directory(self):
        path=self.dir/'locked/a.bin';path.parent.mkdir();path.write_bytes(b'A')
        unsearchable(self,path.parent,path)
        self.assertIsInstance(no_raise(self,sd.file_sha256,path),sd.Unreadable)
    def test_file_sha256_link_loop(self):
        path=self.dir/'loop.bin';os.symlink('loop.bin',path)
        self.assertIsInstance(no_raise(self,sd.file_sha256,path),sd.Unreadable)
    def test_file_sha256_under_a_file(self):
        (self.dir/'blocker').write_bytes(b'x')
        self.assertIsNone(sd.file_sha256(self.dir/'blocker/x'))
    def test_file_sha256_directory(self):
        self.assertIsNone(sd.file_sha256(self.dir))
    def locked(self):
        m=self.manifest_with('locked/a.bin')
        target=self.data/'locked/a.bin';target.parent.mkdir(parents=True);target.write_bytes(b'A')
        unsearchable(self,target.parent,target)
        return m,target
    def test_fetch_unsearchable_directory(self):
        m,target=self.locked()
        result,lines=self.run_cli(m,'fetch')
        target.parent.chmod(0o700)
        self.check(result,lines,1,[('a','failed'),('b','fetched')])
        self.assertTrue(lines[0]['detail'])
        self.assertTrue((self.data/'b/b.bin').exists())
        self.assertEqual(target.read_bytes(),b'A')
    def test_list_unsearchable_directory(self):
        m,_=self.locked()
        result,lines=self.run_cli(m,'list')
        self.check(result,lines,0,[('a','unreadable'),('b','missing')])
        self.assertTrue(lines[0]['detail'])
    def loop(self):
        m=self.manifest_with('loop.bin')
        self.data.mkdir();target=self.data/'loop.bin';os.symlink('loop.bin',target)
        return m,target
    def test_fetch_link_loop(self):
        m,target=self.loop()
        result,lines=self.run_cli(m,'fetch')
        self.check(result,lines,1,[('a','failed'),('b','fetched')])
        self.assertTrue(lines[0]['detail'])
        self.assertTrue(target.is_symlink());self.assertEqual(os.readlink(target),'loop.bin')
    def test_list_link_loop(self):
        m,_=self.loop()
        result,lines=self.run_cli(m,'list')
        self.check(result,lines,0,[('a','unreadable'),('b','missing')])
        self.assertTrue(lines[0]['detail'])

def failing_open(test,target,make_error,on='open'):
    """Patch Path.open so that opening (on='open') or reading (on='read') target raises make_error(); other paths are real."""
    real=Path.open
    class Failing(io.BytesIO):
        def read(self,*a):raise make_error()
    def fake(self,*a,**k):
        if self!=target:return real(self,*a,**k)
        if on=='open':raise make_error()
        return Failing(b'')
    patcher=unittest.mock.patch.object(Path,'open',fake)
    patcher.start();test.addCleanup(patcher.stop)
    return patcher

class OpeningRace(unittest.TestCase):
    """Only a failed stat means absent; opening or reading after a successful stat is Unreadable (W3-R1-5-1)."""
    setUp=Cli.setUp;origin=Cli.origin;write_manifest=Cli.write_manifest;manifest_with=Failures.manifest_with
    def file(self):
        p=self.dir/'p.bin';p.write_bytes(b'P');return p
    def check_unreadable(self,p):
        got=no_raise(self,sd.file_sha256,p)
        self.assertIsInstance(got,sd.Unreadable);self.assertTrue(got.reason)
    def test_open_file_not_found(self):
        p=self.file();failing_open(self,p,lambda:FileNotFoundError(2,'vanished',str(p)))
        self.check_unreadable(p)
    def test_open_not_a_directory(self):
        p=self.file();failing_open(self,p,lambda:NotADirectoryError(20,'not a directory',str(p)))
        self.check_unreadable(p)
    def test_read_file_not_found(self):
        p=self.file();failing_open(self,p,lambda:FileNotFoundError(2,'vanished',str(p)),on='read')
        self.check_unreadable(p)
    def race(self):
        m=self.manifest_with('a/a.bin')
        target=self.data/'a/a.bin';target.parent.mkdir(parents=True);target.write_bytes(b'OLD')
        return m,target,failing_open(self,target,lambda:FileNotFoundError(2,'vanished',str(target)))
    def run_main(self,m,command):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):
            code=no_raise(self,sd.main,['--manifest',str(m),command],{'EARBUILDER_DATA':str(self.data)})
        return code,[json.loads(l) for l in out.getvalue().splitlines() if l.startswith('{')]
    def test_main_fetch(self):
        m,target,patcher=self.race()
        code,lines=self.run_main(m,'fetch')
        patcher.stop()
        self.assertEqual(code,1)
        self.assertEqual([(l['id'],l['status']) for l in lines],[('a','failed'),('b','fetched')])
        self.assertIn('cannot read existing file',lines[0]['detail'])
        self.assertTrue((self.data/'b/b.bin').exists())
        self.assertEqual(target.read_bytes(),b'OLD')
        self.assertFalse((self.data/'a/a.bin.part').exists())
    def test_main_list(self):
        m,_,_=self.race()
        code,lines=self.run_main(m,'list')
        self.assertEqual(code,0)
        self.assertEqual([(l['id'],l['status']) for l in lines],[('a','unreadable'),('b','missing')])
        self.assertTrue(lines[0].get('detail'))

class RealManifest(unittest.TestCase):
    def test_real_manifest(self):
        parsed=parse_manifest(json.loads((SCRIPT.parent/'source-data.json').read_text(encoding='utf-8')))
        self.assertNotIsInstance(parsed,ManifestError)
        by={s.id:s for s in parsed}
        self.assertEqual(set(by),{'morphology','kaikki','ud-snk-dev','ud-snk-test','ud-snk-train','lili-model','lili-config'})
        self.assertEqual(by['lili-config'].path,by['lili-model'].path+'.json')
        for s in parsed:
            self.assertTrue(s.url.startswith('https://'),s.id)
            self.assertTrue(s.version and s.licence and s.provenance,s.id)
    def test_data_is_ignored(self):
        self.assertEqual(subprocess.run(['git','-C',str(REPO),'check-ignore','-q','data/morphology/x']).returncode,0)

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scaffold'))
import fetch_regulus as fr

LOADER=b'class X:\n    def load(self):\n        opts = ort.SessionOptions()\n        return opts\n'
FAKE={'web/text.onnx':b'text','web/decoder.onnx':b'decoder','web/regulus5.onnx':b'vocoder','web/voices.json':b'{}',
      'README.md':b'readme','tts_slovak/__init__.py':LOADER,'tts_slovak/frontend.py':b'frontend'}
FAKE_PRINTS={n.split('/',1)[1]:sha(FAKE[n]) for n in FAKE if n.startswith('web/')}
FAKE_INVENTORY=tuple(sorted(FAKE))
def fake_list():return [*FAKE,'other/unrelated.bin']
def refuse(*args):raise AssertionError('no network access expected')

class Regulus(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'regulus';self.downloaded=[]
    def download(self,name,path,override=None):
        self.downloaded.append(name)
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes((override or {}).get(name,FAKE[name]))
    def first(self):
        return fr.fetch_into(self.root,fake_list,self.download,FAKE_PRINTS,FAKE_INVENTORY)
    def test_default_root(self):
        self.assertEqual(fr.default_root({'EARBUILDER_DATA':'/d'}),Path('/d/regulus'))
        self.assertEqual(fr.default_root({}),sd.REPO/'data/regulus')
        self.assertIsInstance(fr.default_root({'EARBUILDER_DATA':'rel'}),InvalidRoot)
    def test_cli_default_directory(self):
        calls=[];err=io.StringIO()
        self.assertEqual(fr.cli([],{'EARBUILDER_DATA':'/d'},lambda r:calls.append(r) or 'fetched',err),0)
        self.assertEqual(calls,[Path('/d/regulus')])
    def test_cli_explicit_directory(self):
        calls=[]
        fr.cli(['/x'],{'EARBUILDER_DATA':'/d'},lambda r:calls.append(r) or 'fetched',io.StringIO())
        self.assertEqual(calls,[Path('/x')])
    def test_cli_invalid_root(self):
        calls=[];err=io.StringIO()
        self.assertEqual(fr.cli([],{'EARBUILDER_DATA':'rel'},lambda r:calls.append(r) or 'fetched',err),2)
        self.assertEqual(calls,[]);self.assertTrue(err.getvalue().strip())
    def test_cli_mismatch(self):
        self.assertEqual(fr.cli([],{'EARBUILDER_DATA':'/d'},lambda r:'mismatch',io.StringIO()),1)
    def test_first_fetch(self):
        self.assertEqual(self.first(),'fetched')
        self.assertEqual(sorted(self.downloaded),sorted(FAKE))
        loader=self.root/'tts_slovak/__init__.py'
        self.assertIn('opts.intra_op_num_threads = 2',loader.read_text())
        marker=json.loads((self.root/'.fetched.json').read_text())
        self.assertEqual(marker['revision'],fr.REVISION)
        self.assertEqual(set(marker['files']),set(FAKE))
        self.assertEqual(marker['files']['tts_slovak/__init__.py'],sha(loader.read_bytes()))
    def test_repeat_is_skipped(self):
        self.first()
        self.assertEqual(fr.fetch_into(self.root,refuse,refuse,FAKE_PRINTS,FAKE_INVENTORY),'present')
    def test_tampered_graph_downloads_again(self):
        self.assertEqual(self.first(),'fetched');(self.root/'web/text.onnx').write_bytes(b'tampered')
        self.assertEqual(self.first(),'fetched')
    def test_missing_frontend_downloads_again(self):
        self.assertEqual(self.first(),'fetched');(self.root/'tts_slovak/frontend.py').unlink()
        self.assertEqual(self.first(),'fetched')
        self.assertTrue((self.root/'tts_slovak/frontend.py').exists())
    def test_altered_loader_downloads_again(self):
        self.assertEqual(self.first(),'fetched')
        with (self.root/'tts_slovak/__init__.py').open('a') as f:f.write('# edited\n')
        self.assertEqual(self.first(),'fetched')
    def test_wrong_upstream_bytes(self):
        out=fr.fetch_into(self.root,fake_list,lambda n,p:self.download(n,p,{'web/decoder.onnx':b'other'}),FAKE_PRINTS,FAKE_INVENTORY)
        self.assertEqual(out,'mismatch')
        self.assertEqual(sorted(self.downloaded),sorted(FAKE))
        self.assertFalse((self.root/'.fetched.json').exists())
    # W1-R1-1-1: the marker is validated against the pinned inventory; an incomplete fetch is never recorded.
    def fetch(self,list_files=fake_list,download=None):
        return no_raise(self,fr.fetch_into,self.root,list_files,download or self.download,FAKE_PRINTS,FAKE_INVENTORY)
    def marker(self):return self.root/'.fetched.json'
    def rewrite_marker(self,change):
        value=json.loads(self.marker().read_text());self.marker().write_text(json.dumps(change(value)))
    def no_marker(self):self.assertFalse(self.marker().exists())
    def test_real_inventory(self):
        self.assertEqual(list(fr.INVENTORY),sorted(fr.INVENTORY))
        self.assertEqual(fr.INVENTORY,tuple(sorted(fr.required(list(fr.INVENTORY)))))
        self.assertTrue({*fr.GRAPHS,'README.md','tts_slovak/__init__.py'}<=set(fr.INVENTORY))
    def test_marker_omitting_an_entry(self):
        self.assertEqual(self.first(),'fetched')
        self.rewrite_marker(lambda m:{**m,'files':{k:v for k,v in m['files'].items() if k!='tts_slovak/frontend.py'}})
        self.assertEqual(self.fetch(),'fetched')
    def test_null_digest_with_file_absent(self):
        self.assertEqual(self.first(),'fetched')
        self.rewrite_marker(lambda m:{**m,'files':{**m['files'],'tts_slovak/frontend.py':None}})
        (self.root/'tts_slovak/frontend.py').unlink()
        self.assertEqual(self.fetch(),'fetched')
        self.assertTrue((self.root/'tts_slovak/frontend.py').exists())
    def test_marker_not_an_object(self):
        for value in ([],None):
            with self.subTest(value):
                self.marker().unlink(missing_ok=True)
                self.assertEqual(self.fetch(),'fetched')
                self.marker().write_text(json.dumps(value))
                self.assertEqual(self.fetch(),'fetched')
    def test_files_not_a_mapping(self):
        self.assertEqual(self.first(),'fetched')
        self.marker().write_text(json.dumps({'revision':fr.REVISION,'files':[]}))
        self.assertEqual(self.fetch(),'fetched')
    def test_unreadable_installed_file(self):
        self.assertEqual(self.first(),'fetched')
        unreadable(self,self.root/'tts_slovak/frontend.py')
        self.assertFalse(no_raise(self,fr.is_complete,self.root,FAKE_PRINTS,FAKE_INVENTORY))
    def test_unreadable_loader(self):
        self.assertEqual(self.first(),'fetched')
        unreadable(self,self.root/'tts_slovak/__init__.py')
        self.assertFalse(no_raise(self,fr.is_complete,self.root,FAKE_PRINTS,FAKE_INVENTORY))
    def test_unsearchable_web(self):
        self.assertEqual(self.first(),'fetched')
        unsearchable(self,self.root/'web',self.root/'web/text.onnx')
        self.assertFalse(no_raise(self,fr.is_complete,self.root,FAKE_PRINTS,FAKE_INVENTORY))
    def test_unsearchable_loader_directory(self):
        self.assertEqual(self.first(),'fetched')
        unsearchable(self,self.root/'tts_slovak',self.root/'tts_slovak/__init__.py')
        self.assertFalse(no_raise(self,fr.is_complete,self.root,FAKE_PRINTS,FAKE_INVENTORY))
    def test_fetch_leaves_a_file_in_an_unsearchable_directory(self):
        lock=threading.Lock();count=[0];loader_dir=self.root/'tts_slovak'
        def download(name,path):
            self.download(name,path)
            with lock:
                count[0]+=1
                if count[0]==len(FAKE_INVENTORY):
                    loader_dir.chmod(0o600);self.addCleanup(lambda:loader_dir.exists() and loader_dir.chmod(0o700))
        out=self.fetch(download=download)
        self.assertFalse(os.access(loader_dir/'__init__.py',os.R_OK),'the test must not run as root')
        loader_dir.chmod(0o700)
        self.assertEqual(out,'failed');self.no_marker()
    def test_listing_differs_from_inventory(self):
        out=self.fetch(lambda:[n for n in fake_list() if n!='tts_slovak/frontend.py'])
        self.assertEqual(out,'mismatch');self.assertEqual(self.downloaded,[]);self.no_marker()
    def skipping(self,skipped):
        def download(name,path):
            if name!=skipped:self.download(name,path)
        return download
    def test_download_leaves_a_file_missing(self):
        self.assertEqual(self.fetch(download=self.skipping('tts_slovak/frontend.py')),'failed');self.no_marker()
    def test_download_leaves_the_loader_missing(self):
        self.assertEqual(self.fetch(download=self.skipping('tts_slovak/__init__.py')),'failed');self.no_marker()
    def test_read_only_loader(self):
        loader=self.root/'tts_slovak/__init__.py'
        def download(name,path):
            self.download(name,path)
            if name=='tts_slovak/__init__.py':
                path.chmod(0o444);self.addCleanup(lambda:path.exists() and path.chmod(0o600))
        out=self.fetch(download=download)
        self.assertFalse(os.access(loader,os.W_OK),'the test must not run as root')
        self.assertEqual(out,'failed');self.no_marker()
    def test_loader_not_utf8(self):
        def download(name,path):
            self.download(name,path,{'tts_slovak/__init__.py':b'\xff\xfe opts = ort.SessionOptions()\n'})
        self.assertEqual(self.fetch(download=download),'failed');self.no_marker()
    def test_cli_failed(self):
        err=io.StringIO()
        self.assertEqual(fr.cli([],{'EARBUILDER_DATA':'/d'},lambda r:'failed',err),1)
        self.assertTrue(err.getvalue().strip())

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'demo'))
import prepare

class _Stop(Exception):pass
MORPH='/d/morphology/ma-2015-02-05.txt.xz';DEV='/d/ud-slovak-snk-r2.15/sk_snk-ud-dev.conllu'

class PrepareInputs(unittest.TestCase):
    sources=parse_manifest(json.loads((SCRIPT.parent/'source-data.json').read_text(encoding='utf-8')))
    def test_defaults(self):
        self.assertEqual(prepare.inputs({'EARBUILDER_DATA':'/d'},self.sources),(Path(MORPH),Path(DEV)))
    def test_both_overrides(self):
        env={'EARBUILDER_DATA':'/d','VOCAB_MORPH':'/m.xz','VOCAB_UD':'/u.conllu'}
        self.assertEqual(prepare.inputs(env,self.sources),(Path('/m.xz'),Path('/u.conllu')))
    def test_each_override_alone(self):
        self.assertEqual(prepare.inputs({'EARBUILDER_DATA':'/d','VOCAB_MORPH':'/m.xz'},self.sources),(Path('/m.xz'),Path(DEV)))
        self.assertEqual(prepare.inputs({'EARBUILDER_DATA':'/d','VOCAB_UD':'/u.conllu'},self.sources),(Path(MORPH),Path('/u.conllu')))
    def test_invalid(self):
        self.assertIsInstance(prepare.inputs({'EARBUILDER_DATA':'rel'},self.sources),InvalidRoot)
        self.assertIsInstance(prepare.inputs({'EARBUILDER_DATA':'/d'},()),prepare.MissingSource)

class PrepareMain(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.dir=Path(self.tmp.name);self.calls=[]
        self.argv=[str(self.dir/'store'),str(self.dir/'work')]
    def fake(self,*args):
        self.calls.append(args)
        if args[0]=='retrieve':raise _Stop
        return {}
    def paths(self,env,**kw):
        with self.assertRaises(_Stop):prepare.main(self.argv,env,run=self.fake,**kw)
        return [str(c[2]) for c in self.calls if c[0]=='inventory'][0],[str(c[1]) for c in self.calls if c[0]=='retrieve'][0]
    def test_defaults_from_data_directory(self):
        d=self.dir/'data'
        self.assertEqual(self.paths({'EARBUILDER_DATA':str(d)}),
                         (str(d/'morphology/ma-2015-02-05.txt.xz'),str(d/'ud-slovak-snk-r2.15/sk_snk-ud-dev.conllu')))
    def test_morphology_override_only(self):
        d=self.dir/'data'
        self.assertEqual(self.paths({'EARBUILDER_DATA':str(d),'VOCAB_MORPH':'/m.xz'}),
                         ('/m.xz',str(d/'ud-slovak-snk-r2.15/sk_snk-ud-dev.conllu')))
    def test_both_overrides(self):
        self.assertEqual(self.paths({'VOCAB_MORPH':'/m.xz','VOCAB_UD':'/u.conllu'}),('/m.xz','/u.conllu'))
    def status(self,env,**kw):
        try:return prepare.main(self.argv,env,run=self.fake,**kw)
        except _Stop:return 'ran the application'
    def test_invalid_root_exits_2(self):
        self.assertEqual(self.status({'EARBUILDER_DATA':'rel'}),2)
        self.assertEqual(self.calls,[])
    def test_invalid_manifest_exits_2(self):
        bad=self.dir/'bad.json';bad.write_text('{"version":"9","sources":[]}')
        self.assertEqual(self.status({'EARBUILDER_DATA':str(self.dir)},manifest=bad),2)
        self.assertEqual(self.calls,[])

if __name__=='__main__':unittest.main()
