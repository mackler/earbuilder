"""The whole-word report: forms in word order. Paradigm literals are synthetic fixtures."""
import copy,json,random,sys,time,unicodedata,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'fixtures'))
import agents
import author_report
import request_log as rl
import word_report as wr
from agents import Call
from web_sources import Sense
from paradigm import Paradigm,Unit,OutOfScope

UNITS=(Unit('písať',('VIe+',)),Unit('píšu',('VKepc+',)),Unit('píšem',('VKesa+',)),Unit('písal',('VLesai+','VLescm+')),
       Unit('píš',('VMesb+',)),Unit('píšuc',('VHe+',)),Unit('iné',('Dx',)))
EXPECTED=[('infinitive','písať'),('present','píšem'),('present','píšu'),('past-imperative-transgressive','písal'),
          ('past-imperative-transgressive','píš'),('past-imperative-transgressive','píšuc'),('other','iné')]

def paradigm_of(units,out_of_scope=()):return Paradigm('písať',tuple(units),tuple(out_of_scope),())
def named(word_units):return [(w.slice,w.unit.spelling) for w in word_units]

class WordUnits(unittest.TestCase):
    def test_word_order(self):
        self.assertEqual(named(wr.word_units(paradigm_of(UNITS))),EXPECTED)
    def test_units_kept_whole(self):
        got=wr.word_units(paradigm_of(UNITS))
        self.assertEqual({w.unit for w in got},set(UNITS))
    def test_empty(self):
        self.assertEqual(wr.word_units(paradigm_of(())),())
    def test_no_infinitive(self):
        got=named(wr.word_units(paradigm_of(UNITS[1:])))
        self.assertNotIn('infinitive',[s for s,_ in got])
        self.assertEqual(got,EXPECTED[1:])
    def test_negated_unit_is_other(self):
        neg=Unit('nepísať',('VIe+',),True)
        self.assertIn(('other','nepísať'),named(wr.word_units(paradigm_of(UNITS+(neg,)))))
    def test_is_infinitive(self):
        for tag in ('VIe+','VId+','VIj+'):self.assertTrue(wr.is_infinitive(tag),tag)
        for tag in ('VIe-','VIx+','VKesa+','VI+','VIe+x'):self.assertFalse(wr.is_infinitive(tag),tag)
    def test_every_unit_once_in_any_order(self):
        rnd=random.Random(13)
        for _ in range(200):
            units=list(UNITS);rnd.shuffle(units)
            got=wr.word_units(paradigm_of(units))
            self.assertEqual(sorted(w.unit.spelling for w in got),sorted(u.spelling for u in UNITS))
            self.assertEqual(named(got),EXPECTED)
    def test_many_units(self):
        # Input: UNITS, then 12,000 single-tag units x00000…x11999 that no slice accepts. The quadratic
        # removal of repeats took 30.13 s on it; the bound is a tenth of that, rounded down to a tenth of a second.
        bound=3.0
        p=paradigm_of(UNITS+tuple(Unit('x%05d'%i,('X%05d'%i,)) for i in range(12000)))
        start=time.perf_counter();got=wr.word_units(p);took=time.perf_counter()-start
        self.assertEqual(named(got),EXPECTED+[('other','x%05d'%i) for i in range(12000)])
        self.assertEqual(len({w.unit for w in got}),len(got))
        self.assertLess(took,bound)

META=dict(url='https://example.test/synthetic/písať',edition='synthetic',retrieved='2026-12-31')
SENSES=(Sense('s1','1','to write',(),()),Sense('s2','2','to be a writer',(),()))
PART='participle filed under the separate headword písaný'
OUT=(OutOfScope('nepísať','VIe-','písať','negated form; outside the affirmative paradigm'),OutOfScope('písaný','GtesmS1+','písaný',PART))
LIMIT='assessment session limit reached; '

def form_report(form,tag,groups,calls=(),set_aside=(),unfinished=(),tags=None):
    """A per-form report as author_form.form_report gives it, over SENSES. groups: {number: (status, ...)}."""
    from form_coverage import GroupStatus
    tags=tags or (tag,)
    def levels(st):return [('short','authentic','extra')[i%3] for i,x in enumerate(st) if x=='admitted']
    def plan_fields(n,st):
        return (dict(plan='písať · %s · %s'%(form,n),basis='verbatim',category='dictionary',admittedLevels=levels(st)) if st else
                dict(plan=None,basis=None,category=None,admittedLevels=[]))
    senses=[dict(id='s'+n,number=n,gloss='gloss '+n) for n in groups]
    rows=[dict(sense='s'+n,form=form,tag=tag,status=st[0] if st else 'uncovered',reason='' if st else 'not attempted',
               sharedWith=[t for t in tags if t!=tag],**plan_fields(n,st)) for n,st in groups.items()]
    coverage=dict(edition='synthetic',senses=senses,notes=[],rows=rows,outOfScope=[])
    statuses={n:tuple(GroupStatus('%s-%s-%d'%(form,n,i),('short','authentic','extra')[i%3],x,(() if x=='admitted' else ('reason %d'%i,)))
                      for i,x in enumerate(st)) for n,st in groups.items()}
    drafts={n:dict(name='písať · %s · %s'%(form,n),source=dict(basis=dict(kind='verbatim'))) for n,st in groups.items() if st}
    return author_report.report('písať',form,tag,META,coverage,drafts,statuses,calls,False,list(unfinished),False,set_aside=set_aside)

def snapshots_of(report):return {(unicodedata.normalize('NFC',report['form']),x['sense']):x for x in author_report.meaning_snapshots(report)}

PISAL=('VLesai+','VLescm+')
def outcomes():
    found={}
    found.update(snapshots_of(form_report('písať','VIe+',{'1':('admitted','admitted'),'2':('exhausted',)})))
    found.update(snapshots_of(form_report('písal','VLescm+',{'1':('awaiting-review',)},tags=PISAL)))
    found.update(snapshots_of(form_report('písal','VLesai+',{'2':('admitted',)},tags=PISAL)))
    return found

RUNS=(rl.RunLog('písať','author-form','písať VIe+',(Call('codex','draft','písať',False,True),Call('claude','blind','písať',False,True))),
      rl.RunLog('písať','author-slice','past-imperative-transgressive',(Call('claude','judgment','písať',False,True),
                Call('claude','judgment','písal',True,True),Call('codex','draft','písal',False,False))))

def synthetic_report(found=None,attempted=frozenset(),runs=RUNS,baseline=rl.Baseline(())):
    return wr.report('písať',META,paradigm_of(UNITS,OUT),SENSES,outcomes() if found is None else found,attempted,runs,baseline)

class WordReport(unittest.TestCase):
    def test_forms_in_word_order(self):
        r=synthetic_report()
        self.assertEqual([(f['slice'],f['form']) for f in r['forms']],EXPECTED)
        self.assertEqual([f['tag'] for f in r['forms']],[u.tags[0] for u in (UNITS[0],UNITS[2],UNITS[1],*UNITS[3:])])
        self.assertEqual([x['name'] for x in r['slices']],['infinitive','present','past-imperative-transgressive','other'])
        self.assertEqual(r['slices'][2],dict(name='past-imperative-transgressive',forms=['písal','píš','píšuc'],reported=['písal']))
        self.assertEqual([f['reported'] for f in r['forms']],[True,False,False,True,False,False,False])
        self.assertEqual((r['lemma'],r['url'],r['edition'],r['retrieved']),('písať',META['url'],META['edition'],META['retrieved']))

    def test_statuses_and_remaining(self):
        r=synthetic_report(attempted=frozenset({('píšu','2')}))
        meanings={(f['form'],m['number']):m for f in r['forms'] for m in f['meanings']}
        self.assertEqual((meanings[('písal','1')]['status'],meanings[('písal','2')]['status']),('awaiting-review','admitted'))
        self.assertEqual((meanings[('písať','1')]['status'],meanings[('písať','2')]['status']),('admitted','exhausted'))
        remaining={(e['form'],e['sense'],e.get('reviewId')):e for e in r['remaining']}
        for n in ('1','2'):
            e=remaining[('píšem',n,None)]
            self.assertEqual((e['slice'],e['status'],e['reason']),('present','uncovered','not attempted'))
        self.assertEqual(remaining[('píšu','2',None)]['reason'],'authored, but no report holds its outcome; rerun its slice with --replay-only')
        self.assertEqual(meanings[('píšu','2')]['reason'],'authored, but no report holds its outcome; rerun its slice with --replay-only')
        exhausted=[e for e in r['remaining'] if e['status']=='exhausted']
        self.assertEqual(len(exhausted),1)
        self.assertTrue(exhausted[0]['reason'].startswith(LIMIT),exhausted[0]['reason'])
        self.assertEqual([(e['slice'],e['form'],e['tag'],e['sense']) for e in r['exhausted']],[('infinitive','písať','VIe+','2')])
        self.assertEqual([(e['slice'],e['form'],e['tag'],e['sense']) for e in r['admitted']],
                         [('infinitive','písať','VIe+','1'),('infinitive','písať','VIe+','1'),('past-imperative-transgressive','písal','VLesai+','2')])
        self.assertEqual([(p['slice'],p['form'],p['tag'],p['sense'],p['plan']) for p in r['produced']],
                         [('infinitive','písať','VIe+','1','písať · písať · 1'),('infinitive','písať','VIe+','2','písať · písať · 2'),
                          ('past-imperative-transgressive','písal','VLescm+','1','písať · písal · 1'),
                          ('past-imperative-transgressive','písal','VLesai+','2','písať · písal · 2')])
        self.assertEqual(r['outOfScope'],[dict(form=o.form,tag=o.tag,headword=o.headword,reason=o.reason) for o in OUT])

    def test_coverage_is_the_deck_completion(self):
        from scaffold import publish
        r=synthetic_report()
        keys=[(x['sense'],x['form'],x['tag']) for x in r['coverage']['rows']]
        grid=[(s.id,u.spelling,t) for s in SENSES for w in wr.word_units(paradigm_of(UNITS)) for u in (w.unit,) for t in u.tags]
        self.assertEqual(sorted(keys),sorted(grid))
        self.assertEqual(len(keys),len(set(keys)))
        rank={s.id:n for n,s in enumerate(SENSES)}
        snapshot_rows=sorted((x for snap in outcomes().values() for x in snap['rows']),key=lambda x:rank.get(x['sense'],len(rank)))
        entry=dict(r['coverage'],rows=snapshot_rows)
        self.assertEqual(publish.completed_coverage({'písať':entry},'písať')['písať']['rows'],r['coverage']['rows'])
        ranks=[rank[x['sense']] for x in r['coverage']['rows']]
        self.assertEqual(ranks,sorted(ranks))
        self.assertEqual({x['status'] for x in r['coverage']['rows'] if x['form']=='písal' and x['sense']=='s1'},{'awaiting-review'})

    def test_many_meanings(self):
        senses=tuple(Sense('s%d'%n,str(n),'gloss %d'%n,(),()) for n in range(1,2001))
        found={}
        found.update(snapshots_of(form_report('písať','VIe+',{'2000':('admitted',)})))
        found.update(snapshots_of(form_report('písal','VLesai+',{'1':('awaiting-review',)},tags=PISAL)))
        r=wr.report('písať',META,paradigm_of(UNITS),senses,found,frozenset(),(),rl.Baseline(()))
        rows=r['coverage']['rows']
        keys=[(x['sense'],x['form'],x['tag']) for x in rows]
        self.assertEqual(len(keys),len(set(keys)))
        self.assertEqual(set(keys),{(s.id,u.spelling,t) for s in senses for u in UNITS for t in u.tags})
        self.assertEqual(len(keys),16000)
        rank={s.id:n for n,s in enumerate(senses)}
        ranks=[rank[x['sense']] for x in rows]
        self.assertEqual(ranks,sorted(ranks))
        authored={('s2000','písať'):'admitted',('s1','písal'):'awaiting-review'}
        for x in rows:
            if (x['sense'],x['form']) in authored:self.assertEqual(x['status'],authored[(x['sense'],x['form'])],x)
            else:self.assertEqual((x['status'],x['reason'],x['plan']),('uncovered','not attempted',None),x)

    def test_requests(self):
        q=synthetic_report()['requests']
        self.assertEqual((q['total'],q['codex'],q['claude'],q['reused']),(3,1,2,1))
        self.assertEqual(q['per_form'],{'písať':dict(codex=1,claude=2,reused=0),'písal':dict(codex=0,claude=0,reused=1)})
        self.assertEqual(q['per_slice']['infinitive'],dict(codex=1,claude=2,reused=0))
        self.assertEqual(q['per_slice']['past-imperative-transgressive'],dict(codex=0,claude=0,reused=1))
        self.assertEqual(q['runs'],2)
        self.assertEqual((q['unrecorded'],q['complete']),([],True))

    def test_unrecorded(self):
        q=synthetic_report(baseline=rl.Baseline(('píšem',)))['requests']
        self.assertEqual((q['unrecorded'],q['complete']),([dict(slice='present',form='píšem')],False))
        q=synthetic_report(baseline=rl.Unlogged())['requests']
        self.assertEqual(q['unrecorded'],[dict(slice='infinitive',form='písať'),dict(slice='past-imperative-transgressive',form='písal')])
        self.assertIs(q['complete'],False)
        q=synthetic_report(found={},attempted=frozenset({('píšu','1')}),runs=(),baseline=rl.Unlogged())['requests']
        self.assertEqual((q['unrecorded'],q['complete']),([dict(slice='present',form='píšu')],False))

    def test_report_identity(self):
        for form in ('písať',unicodedata.normalize('NFD','písať')):
            r=form_report(form,'VIe+',{'1':('admitted',)})
            self.assertEqual(wr.report_identity(r),wr.ReportIdentity('písať',form,'VIe+'))
        one=form_report('píšem','VKesa+',{'1':('admitted',)})
        slice_report=author_report.slice_report('písať','present',META,[one],(),False,False)
        for value in (slice_report,[one],'text',{k:v for k,v in one.items() if k!='meanings'}):
            self.assertEqual(wr.report_identity(value),wr.NotAFormReport())
        for field,bad in (('form',None),('lemma',3),('tag',['VIe+']),('meanings','none')):
            got=wr.report_identity(dict(one,**{field:bad}))
            self.assertIsInstance(got,wr.InvalidSnapshot,field)
            self.assertIn(field,got.reason)

    def scenario_reports(self):
        return [form_report('písať','VIe+',{'1':('admitted','exhausted'),'2':()},set_aside=[dict(sense='1',sourceId='x',text='t')]),
                form_report('písal','VLescm+',{'1':('awaiting-review','not-admitted'),'2':('admitted',)},tags=PISAL,
                            unfinished=[dict(sense='1',reason='exit 1'),dict(sense='2',reviewId='r',level='short',reason='exit 1')])]

    def test_parse_snapshot(self):
        for r in self.scenario_reports():
            for snap in author_report.meaning_snapshots(r):
                self.assertEqual(wr.parse_snapshot(snap,'písať',r['form'],snap['sense']),snap)
        nfd=author_report.meaning_snapshots(form_report(unicodedata.normalize('NFD','písať'),'VIe+',{'1':('admitted',)}))[0]
        self.assertEqual(wr.parse_snapshot(nfd,'písať','písať','1'),nfd)
        snap=author_report.meaning_snapshots(self.scenario_reports()[0])[0]
        def changed(**kw):return dict(copy.deepcopy(snap),**kw)
        def entry_of(key,**kw):return changed(**{key:[dict(snap[key][0],**kw)] if snap[key] else [kw]})
        cases=[('object',[]),('format',changed(format='x')),('lemma',changed(lemma='čítať')),('form',changed(form='píše')),
               ('form',changed(form=None)),('sense',changed(sense='2')),('tag',changed(tag=3)),('senseId',changed(senseId=None)),
               ('meaning',changed(meaning=None)),('meaning',changed(meaning=dict(snap['meaning'],gloss=1))),
               ('rows',{k:v for k,v in snap.items() if k!='rows'}),('produced',changed(produced=[3])),
               ('admitted',changed(admitted=[None])),('admitted',entry_of('admitted',extra='x')),
               ('remaining',changed(remaining=[dict(sense='1',status='uncovered')])),
               ('exhausted',entry_of('exhausted',reasons='why')),('unfinished',changed(unfinished=[dict(sense='1',reason=3)])),
               ('setAside',changed(setAside=[dict(sense='1',sourceId='x')])),('admitted',entry_of('admitted',sense='2')),
               ('rows',changed(rows=[dict(snap['rows'][0],sharedWith='VIe+')])),('rows',changed(rows=[dict(snap['rows'][0],plan=3)]))]
        for key in ('produced','admitted','exhausted','remaining','unfinished','setAside','rows'):
            cases+=[(key,{k:v for k,v in snap.items() if k!=key}),(key,changed(**{key:'x'}))]
        cases.append(('rows[0]',changed(rows=[1])))
        row=snap['rows'][0]
        for f in ('sense','form','tag','status','reason'):
            cases+=[('rows[0].'+f,changed(rows=[{k:v for k,v in row.items() if k!=f}])),('rows[0].'+f,changed(rows=[dict(row,**{f:7})]))]
        for field,value in cases:
            got=wr.parse_snapshot(value,'písať','písať','1')
            self.assertIsInstance(got,wr.InvalidSnapshot,(field,str(value)[:100]))
            self.assertIn(field,got.reason,field)

    def test_parse_legacy_report(self):
        for r in self.scenario_reports():
            tags=PISAL if r['form']=='písal' else (r['tag'],)
            self.assertEqual(wr.parse_legacy_report(r,'písať',r['form'],tags),r)
        r=self.scenario_reports()[0]
        def changed(**kw):return dict(copy.deepcopy(r),**kw)
        cover=r['coverage']
        cases=[(('object',),'x'),(('lemma',),changed(lemma=1)),(('form',),changed(form='píše')),(('tag',),changed(tag='VKesa+')),
               (('meanings',),changed(meanings=[None])),(('coverage',),{k:v for k,v in r.items() if k!='coverage'}),
               (('senses',),changed(coverage={k:v for k,v in cover.items() if k!='senses'})),
               (('senses',),changed(coverage=dict(cover,senses=[dict(number='1',gloss='g')]))),
               (('rows',),changed(coverage=dict(cover,rows=[dict(sense='s1',plan=3)]))),
               (('admitted',),{k:v for k,v in r.items() if k!='admitted'}),(('setAside',),changed(setAside=[dict(sourceId='x',text='t')])),
               (('meanings',),changed(meanings='x')),(('coverage',),changed(coverage='x')),
               (('senses',),changed(coverage=dict(cover,senses='x'))),(('rows',),changed(coverage=dict(cover,rows='x'))),
               (('rows[0]','sense'),changed(coverage=dict(cover,rows=[{k:v for k,v in cover['rows'][0].items() if k!='sense'}]))),
               (('rows[0]','sense'),changed(coverage=dict(cover,rows=[dict(cover['rows'][0],sense=7)]))),
               (('rows[0].plan',),changed(coverage=dict(cover,rows=[dict(cover['rows'][0],plan=7)])))]
        for key in ('admitted','exhausted','remaining','unfinished','setAside'):cases.append(((key,),changed(**{key:'x'})))
        meaning=r['meanings'][0]
        for f in ('number','gloss','status','reason'):
            cases+=[(('meanings[0]',f),changed(meanings=[{k:v for k,v in meaning.items() if k!=f}])),
                    (('meanings[0]',f),changed(meanings=[dict(meaning,**{f:7})]))]
        sense=cover['senses'][0]
        for f in ('id','number'):
            cases+=[(('senses[0]',f),changed(coverage=dict(cover,senses=[{k:v for k,v in sense.items() if k!=f}]))),
                    (('senses[0]',f),changed(coverage=dict(cover,senses=[dict(sense,**{f:7})])))]
        for names,value in cases:
            got=wr.parse_legacy_report(value,'písať','písať',('VIe+',))
            self.assertIsInstance(got,wr.InvalidSnapshot,names)
            for name in names:self.assertIn(name,got.reason,(names,got.reason))

    def test_tally_equals_ledger(self):
        rnd=random.Random(3)
        for _ in range(300):
            calls=tuple(Call(rnd.choice(('codex','claude')),'draft',rnd.choice(('a','b','c','d')),rnd.random()<0.3,rnd.random()<0.8)
                        for _ in range(rnd.randint(0,30)))
            self.assertEqual(wr.tally(calls),agents.ledger(calls))

    def test_large(self):
        pad=lambda n,w:str(n).zfill(w)
        tags=tuple('VKe%s+'%pad(n,2) for n in range(20))
        units=tuple(Unit('f%03d'%i,tags) for i in range(200))
        senses=tuple(Sense('s%d'%n,str(n),'g%d'%n,(),()) for n in range(1,6))
        found={}
        for i,u in enumerate(units):
            if i%2==0:
                found.update(snapshots_of(form_report(u.spelling,tags[0],{str(n):('admitted',) for n in range(1,6)},tags=tags)))
        rnd=random.Random(1)
        runs=tuple(rl.RunLog('písať','author-slice','present',tuple(Call(rnd.choice(('codex','claude')),'draft',rnd.choice(units).spelling,
                   rnd.random()<0.3,rnd.random()<0.9) for _ in range(20))) for _ in range(1000))
        r=wr.report('písať',META,paradigm_of(units),senses,found,frozenset(),runs,rl.Baseline(()))
        keys=[(x['sense'],x['form'],x['tag']) for x in r['coverage']['rows']]
        self.assertEqual(len(keys),20000);self.assertEqual(len(set(keys)),20000)
        calls=[c for run in runs for c in run.calls]
        q=r['requests']
        self.assertEqual({k:q[k] for k in ('total','codex','claude','reused','per_form')},agents.ledger(calls))
        self.assertEqual(sum(v['codex']+v['claude'] for v in q['per_slice'].values()),q['total'])
        self.assertEqual(sum(v['reused'] for v in q['per_slice'].values()),q['reused'])

if __name__=='__main__':unittest.main()
