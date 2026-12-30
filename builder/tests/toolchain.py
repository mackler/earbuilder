import importlib.metadata,io,sys,tempfile,types,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scaffold'))
import check_toolchain as ct
from check_toolchain import EXECUTABLES,MODULES,Observation,Deps

REQUIREMENTS=Path(__file__).resolve().parents[2]/'container/python-requirements.txt'
PINS={'piper-tts':'1.9.2','onnxruntime':'1.32.0'}
SOUNDFILE=types.SimpleNamespace(available_formats=lambda:{'MP3':'MPEG-1/2 Audio','WAV':'WAV'})

def environment(missing_exe=(),broken=(),versions=None):
    versions={**PINS,**(versions or {})}
    def which(name):return None if name in missing_exe else '/usr/bin/'+name.rsplit('/',1)[-1]
    def import_module(name):
        if name in broken:raise ImportError(name)
        return SOUNDFILE if name=='soundfile' else types.SimpleNamespace()
    def version(dist):
        if versions.get(dist) is None:raise importlib.metadata.PackageNotFoundError(dist)
        return versions[dist]
    return which,import_module,version

def complete(**over):
    base=dict(executables={e:True for e in EXECUTABLES},modules={m:True for m in MODULES},versions=dict(PINS),mp3=True)
    return Observation(**{**base,**over})

class Pins(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(ct.parse_pins('# c\npiper-tts==1.9.2\n\nonnxruntime==1.32.0\n'),PINS)
    def test_real_requirements(self):
        pins=ct.parse_pins(REQUIREMENTS.read_text(encoding='utf-8'))
        self.assertIn('piper-tts',pins);self.assertIn('onnxruntime',pins)

class Observe(unittest.TestCase):
    def test_complete(self):
        obs=ct.observe(PINS,*environment())
        self.assertEqual(obs.executables,{e:True for e in EXECUTABLES})
        self.assertEqual(obs.modules,{m:True for m in MODULES})
        self.assertEqual(obs.versions,PINS)
        self.assertIs(obs.mp3,True)
    def test_soundfile_missing(self):
        obs=ct.observe(PINS,*environment(broken=('soundfile',)))
        self.assertIs(obs.modules.get('soundfile'),False)
        self.assertIs(obs.mp3,False)
    def test_missing_executable_and_distribution(self):
        obs=ct.observe(PINS,*environment(missing_exe=('ffmpeg',),versions={'onnxruntime':None}))
        self.assertIs(obs.executables.get('ffmpeg'),False)
        self.assertIn('onnxruntime',obs.versions)
        self.assertIsNone(obs.versions['onnxruntime'])
    def test_codex_required(self):
        obs=ct.observe(PINS,*environment(missing_exe=('codex',)))
        self.assertIs(obs.executables.get('codex'),False)
        self.assertIn('executable not found: codex',ct.problems(PINS,obs))

class Problems(unittest.TestCase):
    def named(self,obs,*words):
        text='\n'.join(ct.problems(PINS,obs))
        for w in words:self.assertIn(w,text)
    def test_each_problem_is_named(self):
        self.named(complete(executables={**complete().executables,'ffmpeg':False}),'ffmpeg')
        self.named(complete(executables={**complete().executables,'piper':False}),'piper')
        self.named(complete(modules={**complete().modules,'piper_tts.voice':False}),'piper_tts.voice')
        self.named(complete(versions={**PINS,'onnxruntime':'1.31.0'}),'1.31.0','1.32.0')
        self.named(complete(versions={**PINS,'onnxruntime':None}),'onnxruntime')
        self.named(complete(mp3=False),'MP3')
    def test_complete_has_none(self):
        self.assertEqual(ct.problems(PINS,complete()),())

class Main(unittest.TestCase):
    def run_main(self,env):
        with tempfile.TemporaryDirectory() as d:
            req=Path(d)/'r.txt';req.write_text('piper-tts==1.9.2\nonnxruntime==1.32.0\n')
            out,err=io.StringIO(),io.StringIO()
            code=ct.main([],Deps(*env,req),out,err)
        return code,out.getvalue(),err.getvalue()
    def test_complete(self):
        self.assertEqual(self.run_main(environment()),(0,'toolchain ok\n',''))
    def test_incomplete(self):
        code,out,err=self.run_main(environment(missing_exe=('ffmpeg',),broken=('soundfile',),versions={'onnxruntime':None}))
        self.assertEqual(code,1);self.assertEqual(out,'')
        for w in ('ffmpeg','soundfile','onnxruntime','MP3'):self.assertIn(w,err)

if __name__=='__main__':unittest.main()
