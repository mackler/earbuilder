"""Staged publication: the deck lock, stale staging directories and an interrupted commit. No agents."""
import errno,json,os,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest import mock
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE/'fixtures'))
import agents
from scaffold import publish
import publish_deck as pd

PROBE=('import fcntl,os,sys\n'
       'fd=os.open(sys.argv[1],os.O_RDONLY)\n'
       'try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)\n'
       'except BlockingIOError:sys.exit(1)\n')

def probe(deck):
    return subprocess.run([sys.executable,'-c',PROBE,str(deck)]).returncode

class StaleStagings(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()

    def test_only_ended_processes(self):
        for name in ('.publish-11','.publish-12','.publish-x','deck'):(self.root/name).mkdir()
        (self.root/'.publish-13').write_text('a plain file')
        got=publish.stale_stagings(self.root,alive=lambda pid:pid==11)
        self.assertEqual(got,(self.root/'.publish-12',))

    def test_generated_directory(self):
        live={1000+i for i in range(500)};stale=[5000+i for i in range(500)]
        for pid in live|set(stale):(self.root/('.publish-%d'%pid)).mkdir()
        for i in range(500):
            (self.root/('.publish-x%d'%i)).mkdir();(self.root/('other-%d'%i)).mkdir()
        got=publish.stale_stagings(self.root,alive=lambda pid:pid in live)
        self.assertEqual(got,tuple(sorted(self.root/('.publish-%d'%pid) for pid in stale)))

    def test_default_alive(self):
        running=subprocess.Popen(['sleep','30'])
        try:
            self.assertTrue(publish.alive(running.pid))
        finally:
            running.kill();running.wait()
        ended=subprocess.Popen(['true']);ended.wait()
        self.assertFalse(publish.alive(ended.pid))

class Lock(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()

    def test_lock_held_through_staging_and_commit(self):
        deck=self.root/'deck';shutil.copytree(pd.SHIPPED,deck)
        seen={}
        def wrapped(name,original):
            def call(*args,**kw):
                seen[name]=probe(deck);return original(*args,**kw)
            return call
        with mock.patch.object(publish,'stage_media',side_effect=wrapped('stage',publish.stage_media)),\
             mock.patch.object(publish,'commit',side_effect=wrapped('commit',publish.commit)):
            got=publish.publish(deck,self.root/'store','písať','písať','VIe+',[],[],{'senses':[],'rows':[]},
                                sys.executable,self.root/'voice',agents.UNLIMITED)
        self.assertFalse(got.render_deferred)
        self.assertEqual(seen,{'stage':1,'commit':1})
        self.assertEqual(probe(deck),0)

class Commit(unittest.TestCase):
    NAMES=('sequences.json','reviews.json','audio.json','coverage.json','index.html','player.js','bundle.js')
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def build(self):
        staging=self.root/'staging';deck=self.root/'deck'
        for d in (staging,deck):shutil.rmtree(d,ignore_errors=True)
        (staging/'media').mkdir(parents=True);(deck/'media').mkdir(parents=True)
        (staging/'media'/'a.mp3').write_bytes(b'mp3')
        for name in self.NAMES:(staging/name).write_text('{}')
        return staging,deck

    def test_interrupted_commit(self):
        real=os.replace
        for name in ('a.mp3','reviews.json','bundle.js'):
            staging,deck=self.build()
            def failing(src,dst,name=name):
                if Path(dst).name==name:raise OSError(errno.EIO,'injected',str(dst))
                return real(src,dst)
            with mock.patch('os.replace',side_effect=failing):
                with self.assertRaises(OSError) as caught:
                    publish.commit(staging,deck)
            self.assertIsInstance(caught.exception,publish.CommitInterrupted)
            self.assertIn(name,str(caught.exception))

    def test_failure_before_commit(self):
        deck=self.root/'deck';(deck/'media').mkdir(parents=True)
        (deck/'audio.json').write_text('{}')
        before=sorted(str(p) for p in deck.rglob('*'))
        with self.assertRaises(OSError) as caught:
            publish.publish(deck,self.root/'store','písať','písať','VIe+',[],[],{'senses':[],'rows':[]},
                            sys.executable,self.root/'voice',agents.UNLIMITED)
        self.assertNotIsInstance(caught.exception,publish.CommitInterrupted)
        self.assertEqual(sorted(str(p) for p in deck.rglob('*')),before)

class DeckWriterLocks(unittest.TestCase):
    """Every read and write of a deck writer happens under the deck lock."""
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()

    def assertAllHeld(self,log,*expected):
        for line in expected:self.assertTrue(any(l.startswith(line+' ') for l in log),(line,log))
        self.assertTrue(log and all(l.endswith(' held') for l in log),log)

    def test_sequence_refresh_holds_lock(self):
        deck=pd.baseline(self.root/'deck');log=self.root/'log'
        done=subprocess.run([sys.executable,str(HERE/'fixtures/probe_lock.py'),str(deck),str(log),
                             str(HERE.parent/'vocab'),'--home',str(self.root/'store'),'sequence-refresh',str(deck)],
                            capture_output=True,text=True)
        self.assertEqual(done.returncode,0,done.stderr)
        self.assertAllHeld(log.read_text(encoding='utf-8').splitlines(),
                           'read sequences.json','read audio.json','read bundle.js','write bundle.js')

    def test_synthesize_main_holds_lock(self):
        from scaffold import synthesize
        import probe_lock
        deck=self.root/'deck';shutil.copytree(pd.SHIPPED,deck)
        log=[]
        with mock.patch.object(synthesize,'render',return_value={'voice':'v','assets':{},'speeds':{}}), \
             probe_lock.recording(deck,log):
            synthesize.main([str(deck),'py','voice'])
        self.assertAllHeld(log,'read sequences.json','write audio.json')

def player_plan(i,groups=3):
    return dict(name='p%d'%i,form='f%d'%i,source=dict(id=i),steps=[dict(text='t%d'%i)],
                groups=[dict(reviewId='r%d-%d'%(i,g)) for g in range(groups)])

class Lineage(unittest.TestCase):
    def test_merged_plans_in_place(self):
        plan=lambda name,content='':dict(name=name,content=content,groups=[])
        got=publish.merged_plans([plan('A'),plan('B'),plan('C')],[plan('B','two'),plan('D')])
        self.assertEqual([p['name'] for p in got],['A','B','C','D'])
        self.assertEqual(got[1]['content'],'two')

    def test_lineage_of_large_previous(self):
        from scaffold.package import plan_identity,lineage_of
        plans=[player_plan(i) for i in range(500)]
        identity=plan_identity(plans)
        revisions=[dict(version='v%02d'%n,plans=identity) for n in range(48)]
        lineage=revisions[:10]+[dict(version='v05',plans=[])]+revisions[10:]+[dict(version='new',plans=identity)]
        previous=dict(progressVersion='own',plans=plans,lineage=lineage)
        got=lineage_of(previous,'new')
        self.assertEqual([e['version'] for e in got],['own']+['v%02d'%n for n in range(48)])
        self.assertEqual(got[0]['plans'],identity)
        for entry in got:
            self.assertEqual(len(entry['plans']),500)
            self.assertTrue(all(len(x['groups'])==3 for x in entry['plans']))
        self.assertEqual(lineage_of({},'new'),[])

    def legacy_previous(self,prior='l1'):
        plans=[player_plan(i) for i in range(2)]
        return dict(progressVersion='p1',priorVersion=prior,plans=plans,lineage=[dict(version='p0',plans=[])])

    def test_lineage_keeps_legacy_alias(self):
        from scaffold.package import plan_identity,lineage_of
        previous=self.legacy_previous()
        got=lineage_of(previous,'p2')
        self.assertEqual([e['version'] for e in got],['p1','l1','p0'])
        self.assertEqual(got[1]['plans'],plan_identity(previous['plans']))

    def test_lineage_omits_alias_kept_as_prior(self):
        from scaffold.package import lineage_of
        self.assertEqual([e['version'] for e in lineage_of(self.legacy_previous(),'p2','l1')],['p1','p0'])

    def test_lineage_without_legacy_alias(self):
        from scaffold.package import lineage_of
        self.assertEqual([e['version'] for e in lineage_of(self.legacy_previous(None),'p2')],['p1','p0'])

if __name__=='__main__':unittest.main()
