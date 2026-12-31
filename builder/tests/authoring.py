"""`vocab author-form` end to end through the fake agents. Every sentence is a synthetic test fixture."""
import json,os,random,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE/'fixtures'))
import agents
import authoring_scenario as sc
import author_report
from form_coverage import GroupStatus

STATUSES={'1':'exhausted','2':'uncovered','3':'admitted','4':'admitted','5':'admitted'}

class AuthorForm(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.store=self.root/'store';self.inputs=sc.write_inputs(self.root/'inputs')
        self.env=sc.environment(self.inputs)
    def tearDown(self):self.tmp.cleanup()
    def run_form(self,*extra,env=None,**kw):
        return sc.author_form(self.store,self.inputs,*extra,env=env or self.env,**kw)
    def report(self,*extra,env=None,**kw):
        done=self.run_form(*extra,env=env,**kw)
        self.assertEqual(done.returncode,0,done.stderr)
        report=json.loads(done.stdout)
        path=self.store/'reports'/'písať-písať-VIe+.json'
        self.assertTrue(path.is_file(),'author-form saved no report')
        saved=json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(saved,report)
        return report
    def lines(self):
        log=self.inputs['log']
        return [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
    def fix(self,table):self.inputs['fixture'].write_text(json.dumps(table,ensure_ascii=False))
    def record(self,n):
        return json.loads((self.store/'authoring'/'písať'/'písať'/('sense-%s.json'%n)).read_text(encoding='utf-8'))
    def statuses(self,report):return {m['number']:m['status'] for m in report['meanings']}
    def meaning(self,report,n):return next(m for m in report['meanings'] if m['number']==n)

    def test_missing_senses_file(self):
        done=self.run_form(senses_file=self.root/'missing.json')
        self.assertEqual(done.returncode,1)
        self.assertIn('problem',json.loads(done.stderr))
        self.assertEqual(self.lines(),[])

    def test_invalid_senses_file(self):
        bad=self.root/'bad.json';bad.write_text('{"senses": []}')
        done=self.run_form(senses_file=bad)
        self.assertEqual(done.returncode,1)
        self.assertIn('invalid senses file',json.loads(done.stderr)['problem'])
        self.assertEqual(self.lines(),[])

    def test_canned_scenario_and_replay(self):
        r=self.report()
        self.assertEqual(self.statuses(r),STATUSES)
        self.assertEqual({e['sense'] for e in r['exhausted']},{'1'})
        self.assertEqual(len(r['exhausted']),2)
        for e in r['exhausted']:
            self.assertEqual(len(e['reasons']),3)
            self.assertTrue(all(x.startswith('assessor %d: '%n) for n,x in enumerate(e['reasons'],1)),e['reasons'])
        self.assertEqual({x['sense'] for x in r['remaining']},{'1','2'})
        self.assertEqual(r['requests']['total'],len(self.lines()))
        rows=r['coverage']['rows']
        self.assertEqual(len(rows),5)
        self.assertEqual({(x['form'],x['tag']) for x in rows},{('písať','VIe+')})
        self.assertEqual(self.meaning(r,'2')['basis'],None)
        self.assertEqual(self.meaning(r,'3')['basis'],'verbatim')
        self.assertEqual(self.meaning(r,'5')['basis'],'modified')
        self.assertEqual(r['unfinished'],[])
        self.assertFalse(r['deferred'])
        self.assertEqual(r['produced'],['písať · písať · %s'%n for n in '1345'])
        self.assertEqual(len(r['admitted']),6)
        count=len(self.lines())
        again=self.report('--replay-only')
        for key in ('meanings','produced','admitted','exhausted','remaining','coverage'):
            self.assertEqual(again[key],r[key],key)
        self.assertEqual(again['requests']['total'],0)
        self.assertGreater(again['requests']['reused'],0)
        self.assertEqual(again['requestSeconds'],{'codex':None,'claude':None})
        self.assertEqual(len(self.lines()),count)
        self.check_frozen_records(r)

    def check_frozen_records(self,first):
        """Frozen records: a newly imported sentence carrying písať redrafts nothing."""
        before=(self.store/'authoring'/'písať'/'písať'/'sense-1.json').read_bytes()
        imported=subprocess.run([sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'import','corpus',
                                 'synthetic edition','syn-new','Treba písať pomaly.','synthetic test fixture'],
                                capture_output=True,text=True,env=self.env)
        self.assertEqual(imported.returncode,0,imported.stderr)
        count=len(self.lines())
        r=self.report()
        drafting=[l for l in self.lines()[count:] if l['header'].get('purpose') in ('draft','repair')]
        self.assertEqual(drafting,[])
        self.assertEqual((self.store/'authoring'/'písať'/'písať'/'sense-1.json').read_bytes(),before)
        self.assertEqual(self.meaning(r,'1')['status'],'exhausted')
        self.assertEqual(r['exhausted'],first['exhausted'])
        self.assertEqual(self.meaning(r,'2')['reason'],self.meaning(first,'2')['reason'])

    def test_same_proposed_names(self):
        table=sc.replies(same_name=True);table['draft písať']=[table['draft písať'][2],table['draft písať'][3]]
        self.fix(table)
        r=self.report('--sense','3','--sense','4')
        self.assertEqual(r['produced'],['písať · písať · 3','písať · písať · 4'])
        self.assertEqual(self.record('3')['plan']['name'],'písať · písať · 3')

    def test_provider_failure_persists_and_recovers(self):
        env=dict(self.env,FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='draft')
        r=self.report('--sense','2',env=env)
        self.assertFalse(r['deferred'])
        self.assertEqual([u['sense'] for u in r['unfinished']],['2'])
        self.assertIn('exit 1',r['unfinished'][0]['reason'])
        self.assertIn('lastFailure',self.record('2'))
        m=self.meaning(r,'2')
        self.assertEqual(m['status'],'uncovered')
        self.assertTrue(m['reason'].startswith('drafting incomplete: exit 1'),m['reason'])
        self.assertTrue(m['reason'].endswith('; a rerun retries'),m['reason'])
        replay=self.report('--sense','2','--replay-only')
        self.assertEqual(replay['unfinished'],r['unfinished'])
        self.assertEqual(self.meaning(replay,'2')['reason'],m['reason'])
        self.assertNotIn('deferred: request budget',self.meaning(replay,'2')['reason'])
        self.fix({'draft písať':sc.draft_reply('2')})
        recovered=self.report('--sense','2')
        self.assertEqual(recovered['unfinished'],[])
        self.assertIn('plan',self.record('2'))
        self.assertNotIn('lastFailure',self.record('2'))

    def test_assessment_failure_recovers(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        env=dict(self.env,FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='blind')
        r=self.report('--sense','3',env=env)
        self.assertEqual(len(r['unfinished']),2)
        self.assertTrue(all('reviewId' in u and 'exit 1' in u['reason'] for u in r['unfinished']),r['unfinished'])
        self.assertEqual(set(self.record('3')['groupFailures']),{u['reviewId'] for u in r['unfinished']})
        self.assertEqual(self.meaning(r,'3')['status'],'awaiting-review')
        recovered=self.report('--sense','3')
        self.assertEqual(recovered['unfinished'],[])
        self.assertEqual(self.record('3').get('groupFailures',{}),{})
        self.assertEqual(self.meaning(recovered,'3')['status'],'admitted')

    def test_zero_deadline(self):
        r=self.report('--deadline-seconds','0')
        self.assertTrue(r['deferred'])
        self.assertEqual(self.lines(),[])
        self.assertEqual(r['unfinished'],[])
        for m in r['meanings']:
            self.assertEqual((m['status'],m['reason']),('uncovered','drafting incomplete: deferred: request budget; a rerun retries'))

    def test_timeout_equal_to_deadline(self):
        r=self.report('--request-timeout','1140','--deadline-seconds','1140')
        self.assertTrue(r['deferred'])
        self.assertEqual(self.lines(),[])

    def test_request_seconds(self):
        self.fix({'draft písať':sc.ABSTAIN})
        r=self.report('--sense','2',env=dict(self.env,FAKE_AGENT_SLEEP='1'))
        self.assertGreaterEqual(r['requestSeconds']['codex'],1)
        self.assertIsNone(r['requestSeconds']['claude'])

    def test_missing_codex(self):
        done=self.run_form('--sense','3',env=dict(self.env,VOCAB_CODEX=str(self.root/'no-codex')))
        self.assertEqual(done.returncode,1)
        self.assertIn('could not start',json.loads(done.stderr)['problem'])

    def test_unrelated_records_not_disclosed(self):
        sentinel='SENTINEL-UNRELATED-7f3a'
        made=subprocess.run([sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'request',
                             'chodiť','chodí',sentinel,'VERB','VKesc+'],capture_output=True,text=True,env=self.env)
        self.assertEqual(made.returncode,0,made.stderr)
        self.fix({'draft písať':sc.draft_reply('3')})
        self.report('--sense','3')
        self.assertTrue(self.lines())
        for line in self.lines():self.assertNotIn(sentinel,line['stdin'])

    def test_unknown_unit(self):
        argv=[sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'author-form','písať','písať','VKesc+',
              '--senses',str(sc.SENSES),'--morphology',str(self.inputs['morphology']),'--treebank',str(self.inputs['treebank'])]
        bad=subprocess.run(argv,capture_output=True,text=True,env=self.env)
        self.assertEqual(bad.returncode,1)
        self.assertIn('VKesc+',json.loads(bad.stderr)['problem'])
        self.assertEqual(self.lines(),[])

import hashlib
import publish_deck as pd

def snapshot(deck):
    return {str(f.relative_to(deck)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(deck.rglob('*')) if f.is_file()}

def bundle(deck):
    return json.loads((deck/'bundle.js').read_text(encoding='utf-8').removeprefix('window.LESSONS=').rstrip(';\n'))

def strays(deck):
    return sorted(p.name for p in deck.parent.iterdir() if p.name.startswith('.publish-'))

class Publish(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.inputs=pd.prepare(Path(self.tmp.name)/'deck')
        self.deck=self.inputs['out']
    def tearDown(self):self.tmp.cleanup()
    def fix(self,table):self.inputs['fixture'].write_text(json.dumps(table,ensure_ascii=False))
    def agent_lines(self):
        log=self.inputs['log'];return log.read_text().splitlines() if log.exists() else []
    def run_pd(self,*extra,publish=True,**env):
        return pd.author(self.inputs,*extra,publish=publish,env=pd.environment(self.inputs,**env))
    def published(self,*extra,publish=True,**env):
        done=self.run_pd(*extra,publish=publish,**env)
        self.assertEqual(done.returncode,0,done.stderr)
        return json.loads(done.stdout)
    def read(self,name):return json.loads((self.deck/name).read_text(encoding='utf-8'))
    def pisat_plans(self):return [p for p in self.read('sequences.json') if p.get('vocabulary',{}).get('lemma')=='písať']

    def test_publication_and_idempotence(self):
        shipped_plans=json.loads((pd.SHIPPED/'sequences.json').read_text())
        shipped_reviews=json.loads((pd.SHIPPED/'reviews.json').read_text())
        shipped_audio=json.loads((pd.SHIPPED/'audio.json').read_text())
        r=self.published()
        self.assertFalse(r['renderDeferred'])
        plans=self.read('sequences.json')
        self.assertEqual([p['name'] for p in plans[:len(shipped_plans)]],[p['name'] for p in shipped_plans])
        self.assertEqual(sorted(p['name'] for p in self.pisat_plans()),sorted(r['produced']))
        reviews=self.read('reviews.json')
        self.assertEqual(set(reviews)-set(shipped_reviews),{a['reviewId'] for a in r['admitted']})
        audio=self.read('audio.json');media=self.deck/'media'
        from scaffold.synthesize import collect
        new_texts=collect(self.pisat_plans())
        voice=audio['voices']['sk_a']
        for text in new_texts:
            for speed in ('normal','slow','careful'):
                self.assertTrue((media/audio['speeds'][speed]['assets'][text]).is_file(),(text,speed))
                self.assertTrue((media/voice['speeds'][speed]['assets'][text]).is_file(),(text,speed))
            files={voice['speeds'][s]['assets'][text] for s in ('normal','slow','careful')}
            self.assertEqual(len(files),3 if len(text.split())>1 else 2,text)
            if len(text.split())==1:
                self.assertEqual(voice['speeds']['slow']['assets'][text],voice['speeds']['careful']['assets'][text])
        self.assertTrue(set(r['produced'])<=set(voice['paths']))
        data=bundle(self.deck)
        for plan in data['plans']:
            for g in plan['groups']:
                for e in g['items']:
                    self.assertTrue((media/e['full']).is_file(),e['full'])
                    self.assertTrue((media/voice['full'][e['full']]).is_file(),e['full'])
        for key,value in shipped_audio['voices']['sk_a']['full'].items():
            self.assertEqual(voice['full'][key],value)
        self.assertEqual(data['coverage']['písať'],r['coverage'])
        before=snapshot(self.deck)
        again=self.published()
        self.assertFalse(again['renderDeferred'])
        self.assertEqual(snapshot(self.deck),before)

    def test_replay_only_rendering(self):
        self.fix({'draft písať':[sc.draft_reply('3'),sc.draft_reply('4')]})
        self.published('--sense','3','--sense','4',publish=False)
        count=len(self.agent_lines())
        r=self.published('--sense','3','--sense','4','--replay-only','--deadline-seconds','1140')
        self.assertFalse(r['renderDeferred'])
        self.assertEqual(r['requests']['total'],0)
        self.assertEqual(len(self.agent_lines()),count)
        self.assertTrue(self.inputs['piper_log'].exists(),'no Lili batch was rendered')
        batches=[json.loads(l) for l in self.inputs['piper_log'].read_text().splitlines()]
        self.assertGreaterEqual(len({tuple(b['texts']) for b in batches if b['engine']=='piper_cpu.py'}),2)
        self.assertGreater(len(self.inputs['regulus_log'].read_text().splitlines()),3)
        self.assertEqual(len(self.pisat_plans()),2)

    def test_failure_atomicity(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        self.published('--sense','3',publish=False)
        before=snapshot(self.deck)
        failed=self.run_pd('--sense','3','--replay-only',FAKE_REGULUS_SILENT_AFTER='1')
        self.assertEqual(failed.returncode,1,failed.stdout)
        self.assertIn('Regulus could not render',json.loads(failed.stderr)['problem'])
        self.assertEqual(snapshot(self.deck),before)
        self.assertEqual(strays(self.deck),[])
        deferred=self.published('--sense','3','--replay-only','--deadline-seconds','0')
        self.assertTrue(deferred['renderDeferred'])
        self.assertEqual(snapshot(self.deck),before)
        self.assertEqual(strays(self.deck),[])
        done=self.published('--sense','3','--replay-only')
        self.assertFalse(done['renderDeferred'])
        self.assertEqual([p['name'] for p in self.pisat_plans()],['písať · písať · 3'])

    def test_failure_to_publication(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        self.published('--sense','3',publish=False)
        self.published('--sense','2',publish=False,FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='draft')
        r=self.published('--sense','2','--sense','3','--replay-only')
        self.assertFalse(r['renderDeferred'])
        self.assertEqual([p['name'] for p in self.pisat_plans()],['písať · písať · 3'])
        row=next(x for x in bundle(self.deck)['coverage']['písať']['rows'] if x['sense']=='manual:písať:2')
        self.assertEqual(row['status'],'uncovered')
        self.assertTrue(row['reason'].startswith('drafting incomplete: exit 1'),row['reason'])
        self.assertEqual([u['sense'] for u in r['unfinished']],['2'])
        self.fix({'draft písať':sc.draft_reply('2')})
        recovered=self.published('--sense','2',publish=False)
        self.assertEqual(recovered['unfinished'],[])
        record=json.loads((self.inputs['store']/'authoring'/'písať'/'písať'/'sense-2.json').read_text(encoding='utf-8'))
        self.assertNotIn('lastFailure',record)
        self.published('--sense','2','--sense','3','--replay-only')
        self.assertEqual(sorted(p['name'] for p in self.pisat_plans()),['písať · písať · 2','písať · písať · 3'])

class Treebank(unittest.TestCase):
    def test_large_treebank(self):
        import author_form,drafting,web_sources
        from paradigm import paradigm
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/sc.TREEBANK_NAME
            blocks=['# sent_id = n%d\n# text = Slovo%d.\n1\tSlovo%d\tslovo\tNOUN\tSSns1\t_\t0\troot\t_\t_'%(i,i,i) for i in range(50000)]
            blocks+=['# sent_id = p%d\n# text = Chcem písať %d.\n1\tChcem\tchcieť\tVERB\tVKesa+\t_\t0\troot\t_\t_\n2\tpísať\tpísať\tVERB\tVIe+\t_\t1\txcomp\t_\t_'%(i,i) for i in range(500)]
            path.write_text('\n\n'.join(blocks)+'\n',encoding='utf-8')
            sentences=author_form.treebank_sentences((path,),'písať')
        p=paradigm('písať',sc.ROWS[:4],())
        unit=next(u for u in p.units if u.spelling=='písať')
        pool=drafting.candidate_pool(p,unit,sc.senses()[0],sentences)
        self.assertEqual(sum(c.closeness==0 for c in pool),500)

class ReportProperty(unittest.TestCase):
    ORDER=('uncovered','exhausted','not-admitted','awaiting-review','admitted')
    def test_status_is_least_advanced_group(self):
        rng=random.Random(20261231)
        for _ in range(300):
            n=rng.randint(1,5)
            numbers=[str(i) for i in range(1,n+1)]
            drafted={k:rng.random()<.7 for k in numbers}
            statuses={k:tuple(GroupStatus('%s-%s'%(k,lv),lv,rng.choice(self.ORDER[1:]),('why %s'%lv,))
                              for lv in ('short','authentic')) for k in numbers if drafted[k]}
            plans={k:{'name':'p'+k,'source':{'basis':{'kind':'verbatim'}}} for k in numbers if drafted[k]}
            coverage=dict(senses=[dict(id='s'+k,number=k,gloss='g') for k in numbers],
                          rows=[dict(sense='s'+k,status='uncovered' if not drafted[k] else 'x',reason='r') for k in numbers])
            r=author_report.report('písať','písať','VIe+',dict(url='u',edition='e',retrieved='2026-12-31'),coverage,plans,
                                   statuses,(),False,[],False)
            for m in r['meanings']:
                groups=statuses.get(m['number'],())
                expected=min((g.status for g in groups),key=self.ORDER.index) if groups else 'uncovered'
                self.assertEqual(m['status'],expected)
            self.assertEqual({e['reviewId'] for e in r['exhausted']},
                             {g.review_id for gs in statuses.values() for g in gs if g.status=='exhausted'})

if __name__=='__main__':unittest.main()
