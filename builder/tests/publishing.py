"""Staged publication: the deck lock, stale staging directories and an interrupted commit. No agents."""
import copy,errno,json,os,shutil,subprocess,sys,tempfile,time,unittest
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
            got=publish.publish(deck,self.root/'store','písať',[],[],{'senses':[],'rows':[]},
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
            publish.publish(deck,self.root/'store','písať',[],[],{'senses':[],'rows':[]},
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

import random
import later_slice_scenario as ls
STATUSES=('admitted','awaiting-review','not-admitted','exhausted','uncovered')
PISAL=next(t for f,t,_,_ in ls.FORMS if f=='písal')
PISALA=next(t for f,t,_,_ in ls.FORMS if f=='písala')

def row(sense,form,tag,tags,status,plan=None,reason=''):
    """A coverage row as form_coverage.row builds it, for the analysis tag of the unit with tags."""
    return dict(sense=sense,form=form,tag=tag,status=status,reason=reason,sharedWith=[t for t in tags if t!=tag],
                plan=plan,basis=None,category=None,admittedLevels=[])

def coverage(sense_ids,rows):
    return dict(edition='synthetic',senses=[dict(id=s,number=s[1:],gloss='g') for s in sense_ids],notes=[],rows=rows,outOfScope=[])

def key(r):return (r['sense'],r['form'],r['tag'])

DECK_ROWS=([row(s,'písal',t,PISAL,'awaiting-review',plan='písať · písal · '+s[1:],reason='deferred') for s in ('s1','s2') for t in PISAL]+
           [row('s1','písala',t,PISALA,'awaiting-review',plan='písať · písala · 1',reason='deferred') for t in PISALA]+
           [row('s1','písať','VIe+',('VIe+',),'uncovered',reason='not attempted')])
DECK={'písať':coverage(('s1','s2'),DECK_ROWS),'other':coverage(('s1',),[row('s1','x','X+',('X+',),'admitted',plan='other · x · 1')])}

class MergedCoverage(unittest.TestCase):
    """merged_coverage: a fresh row refreshes the deck rows of the analyses it shares its outcome with. Pure."""
    def merged(self,deck,fresh):return publish.merged_coverage(deck,'písať',fresh)

    def check_refreshed(self,tag,sense):
        fresh=row(sense,'písal',tag,PISAL,'admitted',plan='písať · písal · '+sense[1:])
        got=self.merged(DECK,coverage((sense,),[fresh]))
        rows=got['písať']['rows']
        self.assertEqual(len(rows),16)
        self.assertEqual(len({key(r) for r in rows}),16)
        by={key(r):r for r in rows}
        for old in DECK_ROWS:
            r=by[key(old)]
            if old['sense']==sense and old['form']=='písal':
                self.assertEqual((r['status'],r['plan'],r['reason']),('admitted',fresh['plan'],''),key(old))
                self.assertEqual((r['tag'],r['sharedWith']),(old['tag'],old['sharedWith']),key(old))
            else:self.assertEqual(r,old,key(old))
        self.assertEqual(got['other'],DECK['other'])

    def test_alternate_tag_refreshes_shared_analyses(self):self.check_refreshed('VLescm+','s1')
    def test_representative_tag_refreshes_shared_analyses(self):self.check_refreshed('VLesai+','s2')

    def test_row_without_shared_analyses_replaces_only_itself(self):
        fresh=row('s1','písať','VIe+',('VIe+',),'admitted',plan='písať · písať · 1')
        by={key(r):r for r in self.merged(DECK,coverage(('s1',),[fresh]))['písať']['rows']}
        for old in DECK_ROWS:self.assertEqual(by[key(old)],fresh if key(old)==key(fresh) else old)

    def test_property_against_oracle(self):
        refreshed=0
        for seed in range(300):
            rnd=random.Random(seed)
            units={'f%d'%i:tuple(sorted(rnd.sample(['T%d'%n for n in range(10)],rnd.randint(1,5)))) for i in range(rnd.randint(1,4))}
            senses=['s%d'%n for n in range(1,rnd.randint(1,3)+1)]
            def outcome():
                st=rnd.choice(STATUSES)
                return dict(status=st,reason=rnd.choice(['','r1','r2']),plan=None if st=='uncovered' else rnd.choice(['p1','p2']))
            deck_rows=[row(s,f,t,tags,**outcome()) for s in senses for f,tags in units.items() for t in tags if rnd.random()<0.6]
            deck={'písať':coverage(senses,deck_rows),'other':coverage(('s1',),[row('s1','x','X+',('X+',),'admitted')])}
            fresh_rows,outcomes=[],{}
            for s in senses:
                for f,tags in units.items():
                    if rnd.random()<0.5:continue
                    o=outcome();outcomes[(s,f)]=o
                    chosen=[rnd.choice(tags)] if rnd.random()<0.5 else list(tags)
                    fresh_rows+=[row(s,f,t,tags,**o) for t in chosen]
            fresh=coverage(senses,fresh_rows)
            oracle={key(r):r for r in fresh_rows}
            for r in deck_rows:
                if key(r) in oracle:continue
                o=outcomes.get((r['sense'],r['form']))
                if o is not None and r['tag'] in units[r['form']]:
                    model=next(x for x in fresh_rows if (x['sense'],x['form'])==(r['sense'],r['form']))
                    oracle[key(r)]=dict(model,tag=r['tag'],sharedWith=r['sharedWith']);refreshed+=oracle[key(r)]!=r
                else:oracle[key(r)]=r
            got=self.merged(deck,fresh)
            rows=got['písať']['rows']
            self.assertEqual(len(rows),len(oracle),seed)
            self.assertEqual({key(r):r for r in rows},oracle,seed)
            rank={s['id']:n for n,s in enumerate(got['písať']['senses'])}
            ranks=[rank[r['sense']] for r in rows]
            self.assertEqual(ranks,sorted(ranks),seed)
            self.assertEqual(got['other'],deck['other'],seed)
        self.assertGreater(refreshed,0)

    def test_fresh_row_replaced_in_place(self):
        a=row('s1','písať','VIe+',('VIe+',),'uncovered',reason='not attempted')
        b=row('s1','píše','VKesc+',('VKesc+',),'uncovered',reason='not attempted')
        a2=row('s1','písať','VIe+',('VIe+',),'admitted',plan='písať · písať · 1')
        got=self.merged({'písať':coverage(('s1',),[a,b])},coverage(('s1',),[a2]))
        self.assertEqual(got['písať']['rows'],[a2,b])

    def test_many_meanings(self):
        # Input: a deck entry with meanings s1…s5000 and no rows, a fresh coverage with s2501…s7500 and one row. The
        # merge that rebuilt the fresh id set for every meaning took 30.31 s on it; the bound is a tenth of that,
        # rounded down to a hundredth of a second.
        bound=3.03
        deck={'písať':coverage(['s%d'%n for n in range(1,5001)],[])}
        only=row('s2501','písať','VIe+',('VIe+',),'uncovered',reason='not attempted')
        fresh=coverage(['s%d'%n for n in range(2501,7501)],[only])
        start=time.perf_counter();got=self.merged(deck,fresh)['písať'];took=time.perf_counter()-start
        self.assertEqual([x['id'] for x in got['senses']],['s%d'%n for n in range(2501,7501)]+['s%d'%n for n in range(1,2501)])
        self.assertEqual(got['rows'],[only])
        self.assertLess(took,bound)

    def test_large_unit(self):
        tags=tuple('T%03d'%n for n in range(300));senses=tuple('s%d'%n for n in range(1,6))
        others=[row('s1','g%03d'%n,'G+',('G+',),'awaiting-review',plan='g') for n in range(1000)]
        deck={'písať':coverage(senses,[row(s,'x',t,tags,'awaiting-review',plan='p') for s in senses for t in tags]+others)}
        unchanged=[r for r in deck['písať']['rows'] if (r['sense'],r['form'])!=('s1','x')]
        before=copy.deepcopy(unchanged)
        self.assertEqual(len(before),2200)
        rows=self.merged(deck,coverage(('s1',),[row('s1','x','T150',tags,'admitted',plan='p')]))['písať']['rows']
        self.assertEqual(len(rows),2500)
        merged={(r['sense'],r['form'],r['tag']):r for r in rows}
        self.assertEqual(len(merged),2500)
        self.assertEqual([merged[(u['sense'],u['form'],u['tag'])] for u in before],before)
        self.assertEqual(sum((r['sense'],r['form'])!=('s1','x') for r in rows),2200)
        admitted=[r for r in rows if r['status']=='admitted']
        self.assertEqual(len(admitted),300)
        self.assertEqual({(r['sense'],r['tag']) for r in admitted},{('s1',t) for t in tags})
        self.assertTrue(all(r['sharedWith']==[t for t in tags if t!=r['tag']] for r in admitted))
        self.assertEqual([r for r in rows if r['form']!='x'],others)
        self.assertEqual(sum(r['status']=='awaiting-review' and r['form']=='x' for r in rows),1200)
        rows=self.merged(deck,coverage(senses,[row(s,'x',t,tags,'admitted',plan='p') for s in senses for t in tags]))['písať']['rows']
        self.assertEqual(sum(r['status']=='admitted' for r in rows),1500)
        self.assertEqual([r for r in rows if r['form']!='x'],others)

def placeholder(sense,form,tag,tags):return row(sense,form,tag,tags,'uncovered',reason='not attempted')

def with_units(entry,units):
    """entry with the units list publication stores: [{form, tags, slice}] in word order."""
    return dict(entry,units=[dict(form=f,tags=list(tags),slice='s') for f,tags in units])

class CompletedCoverage(unittest.TestCase):
    """completed_coverage: a row for every unit, tag and meaning of the lemma's entry, existing rows kept. Pure."""
    UNITS=(('písať',('VIe+',)),('písal',('VLesai+','VLescm+')))
    def entry(self,rows):return {'písať':with_units(coverage(('s1','s2'),rows),self.UNITS),'other':DECK['other']}
    def keys(self,rows):return [key(r) for r in rows]

    def test_placeholders_added(self):
        admitted=row('s1','písať','VIe+',('VIe+',),'admitted',plan='písať · písať · 1')
        got=publish.completed_coverage(self.entry([admitted]),'písať')['písať']['rows']
        self.assertEqual(got[0],admitted)
        expected=[placeholder(s,f,t,tags) for s in ('s1','s2') for f,tags in self.UNITS for t in tags if (s,f,t)!=key(admitted)]
        self.assertEqual(got[1:],expected)
        self.assertEqual(len(got),6)

    def test_idempotent(self):
        once=publish.completed_coverage(self.entry([row('s2','písal','VLesai+',self.UNITS[1][1],'admitted',plan='p')]),'písať')
        self.assertEqual(publish.completed_coverage(once,'písať'),once)

    def test_existing_rows_keep_their_order(self):
        p=row('s1','písal','VLescm+',('VLesai+','VLescm+'),'admitted',plan='p')
        q=row('s1','písať','VIe+',('VIe+',),'admitted',plan='q')
        got=publish.completed_coverage(self.entry([p,q]),'písať')['písať']['rows']
        self.assertEqual(self.keys(got),[('s1','písal','VLescm+'),('s1','písať','VIe+'),('s1','písal','VLesai+'),
                                         ('s2','písať','VIe+'),('s2','písal','VLesai+'),('s2','písal','VLescm+')])
        self.assertEqual(got[:2],[p,q])
        own=('tag','sharedWith')
        self.assertEqual({k:v for k,v in got[2].items() if k not in own},{k:v for k,v in p.items() if k not in own})
        self.assertEqual(got[3:],[placeholder('s2',f,t,tags) for f,tags in self.UNITS for t in tags])

    def test_rows_outside_the_units_kept_in_place(self):
        stale=row('s1','písala','VLesaf+',('VLesaf+',),'admitted',plan='p')
        got=publish.completed_coverage(self.entry([stale]),'písať')['písať']['rows']
        self.assertEqual(len(got),7)
        self.assertEqual(got[0],stale)
        self.assertEqual(got[1:],[placeholder(s,f,t,tags) for s in ('s1','s2') for f,tags in self.UNITS for t in tags])

    def test_other_entries_unchanged(self):
        plain={'písať':coverage(('s1',),[row('s1','písať','VIe+',('VIe+',),'admitted',plan='p')]),'other':DECK['other']}
        self.assertEqual(publish.completed_coverage(plain,'písať'),plain)
        entries=self.entry([])
        got=publish.completed_coverage(entries,'písať')
        self.assertEqual(got['other'],DECK['other'])
        self.assertEqual(len(got['písať']['rows']),6)

    def test_property(self):
        for seed in range(200):
            rnd=random.Random(seed)
            units=[('f%d'%i,tuple(sorted(rnd.sample(['T%d'%n for n in range(8)],rnd.randint(1,4))))) for i in range(rnd.randint(0,5))]
            senses=['s%d'%n for n in range(1,rnd.randint(1,4)+1)]
            blocks=[[row(s,f,t,tags,rnd.choice(STATUSES),plan=rnd.choice([None,'p1'])) for f,tags in units
                     for t in tags if rnd.random()<0.4] for s in senses]
            for block in blocks:rnd.shuffle(block)
            rows=[r for block in blocks for r in block]
            entries={'písať':with_units(coverage(senses,rows),units)}
            got=publish.completed_coverage(entries,'písať')['písať']['rows']
            keys=self.keys(got)
            self.assertEqual(len(keys),len(set(keys)),seed)
            self.assertEqual(set(keys),{key(r) for r in rows}|{(s,f,t) for s in senses for f,tags in units for t in tags},seed)
            for r in rows:self.assertIn(r,got,seed)
            kept=iter(got)
            self.assertTrue(all(any(r is x or r==x for x in kept) for r in rows),seed)
            rank={s:n for n,s in enumerate(senses)}
            ranks=[rank[r['sense']] for r in got]
            self.assertEqual(ranks,sorted(ranks),seed)
            for s,block in zip(senses,blocks):
                existing={key(r) for r in block}
                missing=[(s,f,t) for f,tags in units for t in tags if (s,f,t) not in existing]
                self.assertEqual([key(r) for r in got if r['sense']==s],[key(r) for r in block]+missing,seed)
            again=publish.completed_coverage({'písať':with_units(coverage(senses,got),units)},'písať')['písať']['rows']
            self.assertEqual(again,got,seed)

    def test_shared_analyses_take_the_outcome(self):
        tags=PISAL
        only=row('s1','písal','VLescm+',tags,'admitted',plan='písať · písal · 1')
        entries={'písať':with_units(coverage(('s1','s2'),[only]),[('písal',tags)])}
        got={key(r):r for r in publish.completed_coverage(entries,'písať')['písať']['rows']}
        self.assertEqual(len(got),12)
        for t in tags:
            r=got[('s1','písal',t)]
            self.assertEqual({k:v for k,v in r.items() if k not in ('tag','sharedWith')},
                             {k:v for k,v in only.items() if k not in ('tag','sharedWith')},t)
            self.assertEqual((r['tag'],r['sharedWith']),(t,[x for x in tags if x!=t]),t)
            self.assertEqual(got[('s2','písal',t)],placeholder('s2','písal',t,tags),t)

    def test_large(self):
        tags=tuple('T%02d'%n for n in range(20));senses=tuple('s%d'%n for n in range(1,6))
        units=[('f%03d'%i,tags) for i in range(200)]
        rows=[row('s1',f,tags[0],tags,'admitted',plan='p'+f) for i,(f,_) in enumerate(units) if i%2==0]
        got=publish.completed_coverage({'písať':with_units(coverage(senses,rows),units)},'písať')['písať']['rows']
        self.assertEqual(len(got),20000)
        self.assertEqual(len(set(self.keys(got))),20000)
        even={f for i,(f,_) in enumerate(units) if i%2==0}
        for r in got:
            if r['sense']=='s1' and r['form'] in even:
                self.assertEqual((r['status'],r['plan']),('admitted','p'+r['form']))
            else:
                self.assertEqual(r,placeholder(r['sense'],r['form'],r['tag'],tags))
                self.assertEqual(len(r['sharedWith']),19)

PRESENT=(('píšem',('VKesa+',)),('píšeš',('VKesb+',)),('píše',('VKesc+',)),('píšeme',('VKepa+',)),('píšete',('VKepb+',)),
         ('píšu',('VKepc+',)))
SLICE_UNITS=(('písať',('VIe+',)),)+PRESENT+(('písal',PISAL),)

class PublishedCoverage(unittest.TestCase):
    """published_coverage, as publication writes coverage.json: a repeated identical publication writes the same file. Pure."""
    def publish(self,deck,fresh):return publish.published_coverage(deck,'písať',fresh)
    def dumped(self,entries):return json.dumps(entries,ensure_ascii=False)
    def twice(self,deck,fresh):
        """The first and second publication of fresh, with the byte equality and the authored rows' positions asserted."""
        once=self.publish(deck,fresh);again=self.publish(once,fresh)
        self.assertEqual(self.dumped(again),self.dumped(once))
        for entries in (once,again):
            positions=[self.keys(entries).index(key(r)) for r in fresh['rows']]
            self.assertEqual(positions,[self.keys(once).index(key(r)) for r in fresh['rows']])
        return once,again
    def keys(self,entries):return [key(r) for r in entries['písať']['rows']]

    def check_one_form(self,other):
        fresh=with_units(coverage(('s1',),[row('s1','písať','VIe+',('VIe+',),'admitted',plan='písať · písať · 1')]),
                         [('písať',('VIe+',)),other])
        once,_=self.twice({},fresh)
        self.assertEqual(self.keys(once),[('s1','písať','VIe+'),('s1',other[0],other[1][0])])

    def test_one_form_before_a_present_form(self):self.check_one_form(('píše',('VKesc+',)))
    def test_one_form_before_the_first_person(self):self.check_one_form(('píšem',('VKesa+',)))

    def present_slice(self):
        seeded=row('s1','písať','VIe+',('VIe+',),'uncovered',reason='not attempted')
        fresh=with_units(coverage(('s1',),[row('s1',f,tags[0],tags,'awaiting-review',plan='písať · %s · 1'%f,reason='deferred')
                                           for f,tags in PRESENT]),SLICE_UNITS)
        return self.twice({'písať':coverage(('s1',),[seeded])},fresh)[0]

    def test_present_slice(self):
        once=self.present_slice()
        self.assertEqual(len(once['písať']['rows']),13)

    def test_shared_analysis_refresh(self):
        deck=self.present_slice()
        fresh=with_units(coverage(('s1',),[row('s1','písal','VLescm+',PISAL,'admitted',plan='písať · písal · 1')]),SLICE_UNITS)
        once,_=self.twice(deck,fresh)
        self.assertEqual(self.keys(once),self.keys(deck))
        for r in once['písať']['rows']:
            if r['form']=='písal':
                self.assertEqual((r['status'],r['plan'],r['sharedWith']),('admitted','písať · písal · 1',[t for t in PISAL if t!=r['tag']]))

    def test_property(self):
        for seed in range(300):
            rnd=random.Random(seed)
            units=[('f%d'%i,tuple(sorted(rnd.sample(['T%d'%n for n in range(10)],rnd.randint(1,5))))) for i in range(rnd.randint(1,4))]
            senses=['s%d'%n for n in range(1,rnd.randint(1,3)+1)]
            def fresh():
                rows=[]
                for s in senses:
                    for f,tags in units:
                        if rnd.random()<0.5:continue
                        st=rnd.choice(STATUSES)
                        o=dict(status=st,reason=rnd.choice(['','r1']),plan=None if st=='uncovered' else rnd.choice(['p1','p2']))
                        rows+=[row(s,f,t,tags,**o) for t in ([rnd.choice(tags)] if rnd.random()<0.5 else tags)]
                rnd.shuffle(rows)
                return with_units(coverage(senses,rows),units)
            f0,f1=fresh(),fresh()
            d0=self.publish({},f0);d1=self.publish(d0,f1);d2=self.publish(d1,f1)
            self.assertEqual(self.dumped(d2),self.dumped(d1),seed)
            keys=self.keys(d1)
            self.assertEqual(len(keys),len(set(keys)),seed)
            self.assertEqual(set(keys),{(s,f,t) for s in senses for f,tags in units for t in tags},seed)
            rank={s:n for n,s in enumerate(senses)}
            ranks=[rank[s] for s,_,_ in keys]
            self.assertEqual(ranks,sorted(ranks),seed)
            kept=iter(keys)
            self.assertTrue(all(k in kept for k in self.keys(d0)),seed)

from scaffold import package
AUTHORED=dict(basis=dict(kind='verbatim',category='dictionary'))
def plan(name,reviewed,levels=('short','authentic'),authored=True):
    """A player plan with one group per level, whose reviewed flags are reviewed; hand-made without a basis."""
    return dict(name=name,source=AUTHORED if authored else dict(text='t'),
                groups=[dict(level=l,reviewed=r) for l,r in zip(levels,reviewed)])
PISAL_PLAN='písať · písal · 1'
def admitted_rows():
    return [dict(row('s1','písal',t,PISAL,'admitted',plan=PISAL_PLAN),basis='verbatim',category='dictionary',
                 admittedLevels=['short','authentic']) for t in PISAL]

class ReconciledCoverage(unittest.TestCase):
    """reconciled_coverage: an authored plan's rows follow the receipts that still admit its groups. Pure."""
    def reconciled(self,rows,plans,other=None):
        deck={'písať':coverage(('s1',),rows),**(other or {})}
        before=copy.deepcopy((deck,plans))
        got=package.reconciled_coverage(deck,plans)
        self.assertEqual((deck,plans),before)
        return got
    def rows_of(self,got):return got['písať']['rows']
    def assert_stale(self,got,levels):
        for r,t in zip(self.rows_of(got),PISAL):
            self.assertEqual((r['status'],r['reason'],r['admittedLevels']),('awaiting-review',package.STALE_RECEIPT_REASON,levels))
            self.assertEqual((r['tag'],r['sharedWith']),(t,[x for x in PISAL if x!=t]))
        self.assertEqual(len(self.rows_of(got)),len(PISAL))

    def test_invalidated_receipts(self):
        self.assert_stale(self.reconciled(admitted_rows(),[plan(PISAL_PLAN,(False,False))]),[])

    def test_partly_admitted(self):
        self.assert_stale(self.reconciled(admitted_rows(),[plan(PISAL_PLAN,(True,False))]),['short'])

    def test_reassessment_restores(self):
        stale=self.reconciled(admitted_rows(),[plan(PISAL_PLAN,(False,False))])
        self.assert_stale(stale,[])
        restored=package.reconciled_coverage(stale,[plan(PISAL_PLAN,(True,True))])
        self.assertEqual(self.rows_of(restored),admitted_rows())

    def test_rows_kept(self):
        waiting=dict(row('s1','píše','VKesc+',('VKesc+',),'awaiting-review',plan='p-waiting',reason='assessor 2: not yet assessed'),
                     admittedLevels=['short'])
        exhausted=row('s1','píšu','VKepc+',('VKepc+',),'exhausted',plan='p-none',reason='short: assessor 1: x')
        refused=row('s1','píšeš','VKesb+',('VKesb+',),'not-admitted',plan='p-none',reason='assessor 1: the key is wrong')
        empty=row('s1','písať','VIe+',('VIe+',),'uncovered',reason='not attempted')
        hand=dict(row('s1','píšem','VKesa+',('VKesa+',),'admitted',plan='p-hand'),admittedLevels=['short','authentic'])
        unknown=dict(row('s1','píšeme','VKepa+',('VKepa+',),'admitted',plan='p-unknown'),admittedLevels=['short'])
        plans=[plan('p-waiting',(True,False)),plan('p-none',(False,False)),plan('p-hand',(False,False),authored=False)]
        rows=[waiting,exhausted,refused,empty,hand,unknown]
        entry=dict(coverage(('s1',),copy.deepcopy(rows)),units=[dict(form='píše',tags=['VKesc+'])],
                   outOfScope=[dict(form='nepísať',tag='VIe-',headword='písať',reason='negated')])
        other={'other':coverage(('s1',),[row('s1','x','X+',('X+',),'admitted',plan='other · x · 1')]),'bare':dict(edition='e',senses=[])}
        deck={'písať':entry,**other}
        got=package.reconciled_coverage(copy.deepcopy(deck),plans)
        self.assertEqual(got,deck)
        empty_plan=dict(row('s1','píše','VKesc+',('VKesc+',),'admitted',plan='p-empty'),admittedLevels=['short'])
        got=self.reconciled([empty_plan],[plan('p-empty',())])
        self.assertEqual(self.rows_of(got)[0]['status'],'awaiting-review')
        self.assertEqual(self.rows_of(got)[0]['reason'],package.STALE_RECEIPT_REASON)

    def test_property(self):
        fields=('status','reason','admittedLevels')
        for seed in range(200):
            rnd=random.Random(seed)
            levels=('short','authentic','transfer')
            plans=[plan('p%d'%i,tuple(rnd.random()<0.5 for _ in range(n)),levels[:n],authored=rnd.random()<0.7)
                   for i in range(rnd.randint(0,4)) for n in [rnd.randint(0,3)]]
            by={p['name']:p for p in plans}
            rows=[]
            for i in range(rnd.randint(0,12)):
                st=rnd.choice(STATUSES)
                name=rnd.choice([None,'unknown',*by])
                rows.append(dict(row('s1','f%d'%i,'T%d'%i,('T%d'%i,'U'),st,plan=name,reason=rnd.choice(['','r1'])),
                                 admittedLevels=rnd.sample(list(levels),rnd.randint(0,2))))
            deck={'písať':coverage(('s1',),rows)}
            before=copy.deepcopy((deck,plans))
            got=package.reconciled_coverage(deck,plans)
            self.assertEqual((deck,plans),before,seed)
            out=got['písať']['rows']
            self.assertEqual(len(out),len(rows),seed)
            for old,new in zip(rows,out):
                self.assertEqual(list(new),list(old),seed)
                self.assertEqual({k:v for k,v in new.items() if k not in fields},{k:v for k,v in old.items() if k not in fields},seed)
                p=by.get(old['plan'])
                if p is None or not isinstance(p['source'].get('basis'),dict):
                    self.assertEqual(new,old,seed);continue
                self.assertEqual(new['admittedLevels'],[g['level'] for g in p['groups'] if g['reviewed']],seed)
                full=bool(p['groups']) and all(g['reviewed'] for g in p['groups'])
                self.assertEqual(new['status']=='admitted',full,seed)
                if full:self.assertEqual(new['reason'],'',seed)
                elif old['status']=='admitted':self.assertEqual((new['status'],new['reason']),('awaiting-review',package.STALE_RECEIPT_REASON),seed)
                else:self.assertEqual((new['status'],new['reason']),(old['status'],old['reason']),seed)
            self.assertEqual(package.reconciled_coverage(got,plans),got,seed)

    def test_large(self):
        levels=('short','authentic','transfer')
        plans=[plan('p%d'%i,(i%2==0,)*3,levels) for i in range(2000)]
        rows=[dict(row('s1','f%d'%i,'T%d'%n,('T%d'%n,),'admitted',plan='p%d'%i),admittedLevels=list(levels))
              for i in range(2000) for n in range(10)]
        got=package.reconciled_coverage({'písať':coverage(('s1',),rows)},plans)
        out=got['písať']['rows']
        self.assertEqual(len(out),20000)
        self.assertEqual([(r['form'],r['tag']) for r in out],[(r['form'],r['tag']) for r in rows])
        for i,(old,new) in enumerate(zip(rows,out)):
            if (i//10)%2==0:self.assertEqual(new,old)
            else:self.assertEqual((new['status'],new['reason'],new['admittedLevels']),('awaiting-review',package.STALE_RECEIPT_REASON,[]))

if __name__=='__main__':unittest.main()
