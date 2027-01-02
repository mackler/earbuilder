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

    def test_frozen_records(self):
        """Frozen records: a newly imported sentence carrying písať redrafts nothing."""
        first=self.report()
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

    def test_provider_error_reply_is_unfinished_and_retried(self):
        entry=agents.PROVIDER_ERRORS[0]
        def codex_lines():return [l for l in self.lines() if l['header'].get('purpose') in ('draft','repair')]
        self.fix({'draft písať':'ERROR: '+entry})
        r=self.report('--sense','2')
        self.assertEqual([u['sense'] for u in r['unfinished']],['2'])
        self.assertIn(entry,r['unfinished'][0]['reason'])
        self.assertIn('lastFailure',self.record('2'))
        self.assertNotIn('result',self.record('2'))
        m=self.meaning(r,'2')
        self.assertTrue(m['reason'].startswith('drafting incomplete: provider error in reply: '),m['reason'])
        self.assertTrue(m['reason'].endswith('; a rerun retries'),m['reason'])
        self.assertEqual(len(codex_lines()),1)
        self.fix({'draft písať':sc.draft_reply('2')})
        recovered=self.report('--sense','2')
        self.assertEqual(recovered['unfinished'],[])
        self.assertIn('plan',self.record('2'))
        self.assertNotIn('lastFailure',self.record('2'))

    def sense_path(self,n='2'):return self.store/'authoring'/'písať'/'písať'/('sense-%s.json'%n)

    def test_generation_in_record_requests_afresh(self):
        self.fix({'draft písať':sc.ABSTAIN})
        self.report('--sense','2')
        count=len(self.lines())
        self.sense_path().write_text('{"redraftGeneration": 1}',encoding='utf-8')
        self.report('--sense','2')
        new=self.lines()[count:]
        self.assertEqual([l['header']['purpose'] for l in new],['draft'])
        self.assertEqual(self.record('2')['redraftGeneration'],1)
        self.assertEqual(self.record('2')['result']['kind'],'abstained')

    def test_unusable_generation_stops(self):
        for text in ('{"redraftGeneration": "1"}','null','[1]'):
            with self.subTest(text):
                self.sense_path().parent.mkdir(parents=True,exist_ok=True)
                self.sense_path().write_text(text,encoding='utf-8')
                done=self.run_form('--sense','2')
                self.assertEqual(done.returncode,1,done.stderr)
                self.assertIn('unusable authoring record',json.loads(done.stderr)['problem'])
                self.assertEqual(self.lines(),[])

    def redraft(self,*args):return sc.redraft(self.store,*args,env=self.env)

    def test_redraft_unfreezes_and_requests_afresh(self):
        self.report()
        count=len(self.lines())
        done=self.redraft('písať','písať','2')
        self.assertEqual(done.returncode,0,done.stderr)
        out=json.loads(done.stdout)
        self.assertIn('redraftGeneration',out)
        self.assertEqual(out['redraftGeneration'],1)
        self.assertEqual(self.record('2'),{'redraftGeneration':1})
        self.fix(dict(sc.replies(),**{'draft písať':sc.ABSTAIN}))
        again=self.report()
        self.assertEqual([l['header']['purpose'] for l in self.lines()[count:]],['draft'])
        self.assertEqual(self.statuses(again),STATUSES)
        self.assertEqual(self.record('2')['redraftGeneration'],1)
        self.assertEqual(self.record('2')['result']['kind'],'abstained')

    def test_redraft_twice_raises_the_generation(self):
        self.report('--sense','2')
        self.assertEqual(self.redraft('písať','písať','2').returncode,0)
        done=self.redraft('písať','písať','2')
        out=json.loads(done.stdout)
        self.assertIn('redraftGeneration',out)
        self.assertEqual(out['redraftGeneration'],2)
        self.assertEqual(self.record('2'),{'redraftGeneration':2})
        count=len(self.lines())
        self.report('--sense','2')
        self.assertEqual([l['header']['purpose'] for l in self.lines()[count:]],['draft'])

    def test_redraft_refuses_missing_record(self):
        done=self.redraft('písať','písať','9')
        self.assertEqual(done.returncode,1,done.stderr)
        self.assertIn('no authoring record',json.loads(done.stderr)['problem'])
        self.assertFalse((self.store/'authoring').exists())

    def test_redraft_refuses_path_components(self):
        for form in ('..','a/b',''):
            with self.subTest(form=form):
                done=self.redraft('písať',form,'2')
                self.assertEqual(done.returncode,1,done.stderr)
                self.assertIn('problem',json.loads(done.stderr))
                self.assertFalse((self.store/'authoring').exists())

    def test_redraft_refuses_unusable_record(self):
        for text in ('null','[1]','{"redraftGeneration": "1"}'):
            with self.subTest(text):
                self.sense_path().parent.mkdir(parents=True,exist_ok=True)
                self.sense_path().write_text(text,encoding='utf-8')
                done=self.redraft('písať','písať','2')
                self.assertEqual(done.returncode,1,done.stderr)
                self.assertIn('unusable authoring record',json.loads(done.stderr)['problem'])
                self.assertEqual(self.sense_path().read_text(encoding='utf-8'),text)

    def test_redraft_large_record(self):
        self.sense_path().parent.mkdir(parents=True,exist_ok=True)
        record={'result':{'kind':'drafted'},'plan':{'name':'x'*10**6},'pool':['id-%d'%i for i in range(10000)]}
        self.sense_path().write_text(json.dumps(record),encoding='utf-8')
        done=self.redraft('písať','písať','2')
        self.assertEqual(done.returncode,0,done.stderr)
        self.assertEqual(self.record('2'),{'redraftGeneration':1})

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

    def test_assessment_failure_survives_deferral(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        failed=self.report('--sense','3',env=dict(self.env,FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='blind'))
        kept=failed['unfinished']
        self.assertTrue(kept)
        def check(r,needle,absent):
            m=self.meaning(r,'3')
            texts=[m['reason']]+[g['reasons'][-1] for g in m['groups']]+[x['reason'] for x in r['remaining'] if x['sense']=='3']
            texts+=[x['reason'] for x in r['coverage']['rows'] if x['sense']=='manual:písať:3']
            self.assertTrue(len(texts)>=5,texts)
            for t in texts:
                self.assertIn(needle,t)
                for a in absent:self.assertNotIn(a,t)
        replay=self.report('--sense','3','--replay-only')
        self.assertEqual(replay['unfinished'],kept)
        check(replay,'exit 1',('deferred: request budget',))
        timed=self.report('--sense','3','--request-timeout','1',env=dict(self.env,FAKE_AGENT_SLEEP='3'))
        self.assertTrue(all('timed out after 1 s' in u['reason'] for u in timed['unfinished']),timed['unfinished'])
        check(self.report('--sense','3','--replay-only'),'timed out after 1 s',('deferred: request budget','exit 1'))
        done=self.report('--sense','3')
        self.assertEqual(self.meaning(done,'3')['status'],'admitted')
        self.assertEqual(done['unfinished'],[])
        reasons=[self.meaning(done,'3')['reason']]+[x['reason'] for x in done['coverage']['rows']]
        for t in reasons:
            self.assertNotIn('exit 1',t);self.assertNotIn('timed out',t)

    def test_imports_reach_drafting_or_are_set_aside(self):
        import drafting
        from paradigm import paradigm
        def imported(*args):
            done=subprocess.run([sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'import',*args],
                                capture_output=True,text=True,env=self.env)
            self.assertEqual(done.returncode,0,done.stderr)
        other='Vonku sneží celý deň.'
        imported('dictionary','synthetic edition','syn-dict','Musím písať úhľadne.','synthetic test fixture')
        imported('corpus','synthetic edition','syn-other',other,'synthetic test fixture')
        sense3=next(s for s in sc.senses() if s.number=='3')
        p=paradigm('písať',sc.ROWS[:4],())
        unit=next(u for u in p.units if u.spelling=='písať')
        import author_form
        state=json.loads((self.store/'state.json').read_text(encoding='utf-8'))
        probe=next(x for x in author_form.imported_sentences(state) if x.text==other)
        self.assertEqual(drafting.closeness(p,unit,sense3,probe),3)
        self.fix({'draft písať':sc.draft_reply('3')})
        r=self.report('--sense','3')
        drafts=[l for l in self.lines() if l['header'].get('purpose')=='draft']
        self.assertTrue(drafts)
        self.assertIn('Musím písať úhľadne.',drafts[0]['stdin'])
        self.assertNotIn(other,drafts[0]['stdin'])
        self.assertEqual(len(r['setAside']),1,r['setAside'])
        entry=r['setAside'][0]
        self.assertEqual((entry['sense'],entry['text']),('3',other))
        self.assertTrue(entry['sourceId'])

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

    def clocked_run(self,advance):
        import argparse,author_form
        from unittest import mock
        self.fix({'draft písať':sc.draft_reply('3')})
        now=[0.0]
        original=author_form.paradigms.read_paradigm
        def reading(*args,**kw):
            value=original(*args,**kw);now[0]+=advance;return value
        a=argparse.Namespace(lemma=sc.LEMMA,form=sc.FORM,tag=sc.TAG,sense=['3'],senses=sc.SENSES,
                             morphology=self.inputs['morphology'],treebank=[self.inputs['treebank']],
                             deadline_seconds=1140.0,request_timeout=1139,replay_only=False,publish=None,
                             piper_python=None,lili=None)
        with mock.patch.dict(os.environ,self.env),mock.patch.object(author_form.paradigms,'read_paradigm',side_effect=reading):
            return author_form.run(a,{},self.store,clock=lambda:now[0])

    def test_injected_clock_counts_source_loading(self):
        r=self.clocked_run(2)
        self.assertTrue(r['deferred'])
        self.assertEqual(r['requests']['total'],0)
        self.assertEqual(self.lines(),[])

    def test_injected_clock_allows_within_deadline(self):
        self.clocked_run(0.5)
        self.assertEqual([l['header'].get('purpose') for l in self.lines()][:1],['draft'])
        self.assertEqual(sum(l['header'].get('purpose')=='draft' for l in self.lines()),1)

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
        self.report()
        count=len(self.lines())
        argv=[sys.executable,str(HERE.parent/'vocab'),'--home',str(self.store),'author-form','písať','písať','VKesc+',
              '--senses',str(sc.SENSES),'--morphology',str(self.inputs['morphology']),'--treebank',str(self.inputs['treebank'])]
        bad=subprocess.run(argv,capture_output=True,text=True,env=self.env)
        self.assertEqual(bad.returncode,1)
        self.assertIn('VKesc+',json.loads(bad.stderr)['problem'])
        self.assertEqual(len(self.lines()),count)

import hashlib
import publish_deck as pd

def snapshot(deck):
    return {str(f.relative_to(deck)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(deck.rglob('*')) if f.is_file()}

def bundle(deck):
    return json.loads((deck/'bundle.js').read_text(encoding='utf-8').removeprefix('window.LESSONS=').rstrip(';\n'))

def strays(deck):
    return sorted(p.name for p in deck.parent.iterdir() if p.name.startswith('.publish-'))

class UnattestedNegatedForm(unittest.TestCase):
    """nepísať, a negated form no sentence of the treebank or the senses carries, through the real author-form."""
    def test_unattested_negated_form_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);store=root/'store';inputs=sc.write_inputs(root/'inputs')
            record=store/'authoring'/'písať'/'nepísať'/'sense-1.json'
            record.parent.mkdir(parents=True)
            record.write_text(json.dumps({'lastFailure':{'reason':'could not start codex'}}),encoding='utf-8')
            argv=[sys.executable,str(sc.BUILDER/'vocab'),'--home',str(store),'author-form',sc.LEMMA,'nepísať','VIe-',
                  '--senses',str(sc.SENSES),'--morphology',str(inputs['morphology']),'--treebank',str(inputs['treebank'])]
            done=subprocess.run(argv,capture_output=True,text=True,env=sc.environment(inputs))
            self.assertEqual(done.returncode,0,done.stderr)
            r=json.loads(done.stdout)
            self.assertEqual(r,json.loads((store/'reports'/'písať-nepísať-VIe-.json').read_text(encoding='utf-8')))
            self.assertTrue(r['meanings'])
            self.assertEqual({m['status'] for m in r['meanings']},{'unattested'})
            self.assertEqual((r['remaining'],r['unfinished']),([],[]))
            self.assertEqual({(x['status'],x['reason']) for x in r['coverage']['rows']},
                             {('unattested','no published sentence found for this meaning')})
            self.assertNotIn('lastFailure',json.loads(record.read_text(encoding='utf-8')))
            log=inputs['log']
            lines=[json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
            self.assertFalse([l for l in lines if 'draft' in json.dumps(l)],lines)

class Publish(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.inputs=pd.prepare(Path(self.tmp.name)/'deck')
        self.deck=self.inputs['out']
        self.base={name:self.read(name) for name in ('sequences.json','reviews.json','audio.json')}
        self.base_bundle=bundle(self.deck)
        self.base_media={str(f.relative_to(self.deck/'media')):hashlib.sha256(f.read_bytes()).hexdigest()
                         for f in sorted((self.deck/'media').rglob('*')) if f.is_file()}
    def tearDown(self):self.tmp.cleanup()
    def fix(self,table):self.inputs['fixture'].write_text(json.dumps(table,ensure_ascii=False))
    def agent_lines(self):
        log=self.inputs['log'];return log.read_text().splitlines() if log.exists() else []
    def run_pd(self,*extra,publish=True,prefix=(),**env):
        return pd.author(self.inputs,*extra,publish=publish,env=pd.environment(self.inputs,**env),prefix=prefix)
    def published(self,*extra,publish=True,**env):
        done=self.run_pd(*extra,publish=publish,**env)
        self.assertEqual(done.returncode,0,done.stderr)
        return json.loads(done.stdout)
    def read(self,name):return json.loads((self.deck/name).read_text(encoding='utf-8'))
    def pisat_plans(self):return [p for p in self.read('sequences.json') if p.get('vocabulary',{}).get('lemma')=='písať']

    def test_publication_and_idempotence(self):
        shipped_plans=self.base['sequences.json']
        shipped_reviews=self.base['reviews.json']
        shipped_audio=self.base['audio.json']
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
        # The baseline's own files and maps are retained, whatever was published into the shipped deck.
        for name,digest in self.base_media.items():
            self.assertEqual(hashlib.sha256((media/name).read_bytes()).hexdigest(),digest,name)
        base_audio,base_voice=shipped_audio,shipped_audio['voices']['sk_a']
        for text in collect(shipped_plans):
            self.assertEqual(audio['assets'][text],base_audio['assets'][text],text)
            for speed in ('normal','slow','careful'):
                self.assertEqual(audio['speeds'][speed]['assets'][text],base_audio['speeds'][speed]['assets'][text],(text,speed))
        for speed,profile in base_voice['speeds'].items():
            for text,file in profile['assets'].items():
                self.assertEqual(voice['speeds'][speed]['assets'][text],file,(text,speed))
        for key,value in base_voice['full'].items():
            self.assertTrue((media/key).is_file(),key);self.assertTrue((media/value).is_file(),value)
        # The deck holds every row of the report, and completes the word's other analyses and meanings.
        deck_coverage=data['coverage']['písať']
        for row in r['coverage']['rows']:self.assertIn(row,deck_coverage['rows'])
        self.assertEqual([u['form'] for u in deck_coverage['units']],['písať','píše','píšu','nepísať'])
        self.assertEqual(len(deck_coverage['rows']),len(deck_coverage['senses'])*4)
        before=snapshot(self.deck)
        again=self.published()
        self.assertFalse(again['renderDeferred'])
        self.assertEqual(snapshot(self.deck),before)

    def test_subset_republication_keeps_progress(self):
        self.published()
        first=bundle(self.deck)
        self.assertEqual([e['version'] for e in first['lineage']][:1],[self.base_bundle['progressVersion']])
        names=[p['name'] for p in self.read('sequences.json')]
        self.published('--sense','3','--replay-only')
        self.assertEqual([p['name'] for p in self.read('sequences.json')],names)
        self.assertEqual(bundle(self.deck)['progressVersion'],first['progressVersion'])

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
        from scaffold.synthesize import collect
        audio=self.read('audio.json');voice=audio['voices']['sk_a'];media=self.deck/'media'
        for text in collect(self.pisat_plans()):
            for speed in ('normal','slow','careful'):
                self.assertTrue((media/audio['speeds'][speed]['assets'][text]).is_file(),(text,speed))
                self.assertTrue((media/voice['speeds'][speed]['assets'][text]).is_file(),(text,speed))
        names={p['name'] for p in self.pisat_plans()}
        for plan in bundle(self.deck)['plans']:
            if plan['name'] not in names:continue
            for g in plan['groups']:
                for e in g['items']:
                    self.assertTrue((media/e['full']).is_file(),e['full'])
                    self.assertTrue((media/voice['full'][e['full']]).is_file(),e['full'])
        self.assertTrue(names<=set(voice['paths']),voice['paths'])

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

    def test_assessment_failure_to_publication(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        self.published('--sense','3',publish=False,FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='blind')
        r=self.published('--sense','3','--replay-only')
        self.assertFalse(r['renderDeferred'])
        def row():
            return next(x for x in bundle(self.deck)['coverage']['písať']['rows'] if (x['sense'],x['form'],x['tag'])==('manual:písať:3','písať','VIe+'))
        self.assertEqual(row()['status'],'awaiting-review')
        self.assertIn('exit 1',row()['reason'])
        self.assertNotIn('deferred: request budget',row()['reason'])
        self.published('--sense','3',publish=False)
        self.published('--sense','3','--replay-only')
        self.assertEqual(row()['status'],'admitted')

    def test_resolved_failure_not_inherited_by_later_deferral(self):
        import argparse,author_form
        from unittest import mock
        self.fix({'draft písať':sc.draft_reply('3')})
        self.published('--sense','3',publish=False,FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='blind')
        count=len(self.agent_lines())
        now=[0.0];original=agents._run
        def timed(*args,**kw):
            value=original(*args,**kw);now[0]+=100;return value
        a=argparse.Namespace(lemma=sc.LEMMA,form=sc.FORM,tag=sc.TAG,sense=['3'],senses=sc.SENSES,
                             morphology=self.inputs['morphology'],treebank=[self.inputs['treebank']],
                             deadline_seconds=250.0,request_timeout=100,replay_only=False,publish=None,
                             piper_python=None,lili=None)
        with mock.patch.dict(os.environ,pd.environment(self.inputs)),mock.patch.object(agents,'_run',side_effect=timed):
            second=author_form.run(a,{},self.inputs['store'],clock=lambda:now[0])
        self.assertEqual(len(self.agent_lines()),count+2)
        def strings(value):
            if isinstance(value,str):return [value]
            if isinstance(value,dict):return [x for v in value.values() for x in strings(v)]
            if isinstance(value,list):return [x for v in value for x in strings(v)]
            return []
        def check(r):
            m=next(x for x in r['meanings'] if x['number']=='3')
            first,other=m['groups'][0],m['groups'][1]
            self.assertEqual(first['status'],'awaiting-review')
            self.assertEqual(list(first['reasons']),['assessor 1: pass','assessor 2: deferred: request budget'])
            texts=strings(m)+strings([x for x in r['remaining'] if x['sense']=='3'])
            self.assertFalse([t for t in texts if 'assessor 2: assessor 1' in t],texts)
            self.assertEqual([u['reviewId'] for u in r['unfinished']],[other['reviewId']])
            self.assertIn('exit 1',r['unfinished'][0]['reason'])
        check(second)
        record=json.loads((self.inputs['store']/'authoring'/'písať'/'písať'/'sense-3.json').read_text(encoding='utf-8'))
        self.assertEqual(list(record['groupFailures']),[second['unfinished'][0]['reviewId']])
        self.assertEqual(record['groupFailures'][second['unfinished'][0]['reviewId']]['assessor'],1)
        third=self.published('--sense','3','--replay-only')
        self.assertFalse(third['renderDeferred'])
        check(third)
        row=next(x for x in bundle(self.deck)['coverage']['písať']['rows'] if (x['sense'],x['form'],x['tag'])==('manual:písať:3','písať','VIe+'))
        self.assertEqual(row['status'],'awaiting-review')
        self.assertIn('assessor 2: deferred: request budget',row['reason'])
        self.assertNotIn('assessor 2: assessor 1',row['reason'])

    def test_sibling_publication_staging_survives(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        running=subprocess.Popen(['sleep','60'])
        try:
            ended=subprocess.Popen(['true']);ended.wait()
            other=self.deck.parent/('.publish-%d'%running.pid)
            (other/'media').mkdir(parents=True);(other/'media'/'marker').write_text('another publication')
            leftover=self.deck.parent/('.publish-%d'%ended.pid);leftover.mkdir()
            self.published('--sense','3')
            self.assertTrue((other/'media'/'marker').is_file())
            self.assertFalse(leftover.exists())
            self.assertEqual([p['name'] for p in self.pisat_plans()],['písať · písať · 3'])
        finally:
            running.kill();running.wait()

    def test_interrupted_commit_is_reported_and_repaired(self):
        from scaffold.synthesize import collect
        self.fix({'draft písať':sc.draft_reply('3')})
        self.published('--sense','3',publish=False)
        fixture=str(HERE/'fixtures'/'interrupt_replace.py')
        for name in ('media','reviews.json','bundle.js'):
            failed=self.run_pd('--sense','3','--replay-only',prefix=(fixture,str(self.deck),name))
            self.assertEqual(failed.returncode,1,(name,failed.stdout))
            problem=json.loads(failed.stderr)['problem']
            self.assertIn('interrupted during its commit',problem)
            self.assertNotIn('the deck is unchanged',problem)
            done=self.published('--sense','3','--replay-only')
            self.assertFalse(done['renderDeferred'])
            plans=self.pisat_plans()
            self.assertEqual([p['name'] for p in plans],['písať · písať · 3'])
            self.assertIn('písať · písať · 3',[p['name'] for p in bundle(self.deck)['plans']])
            audio=self.read('audio.json');voice=audio['voices']['sk_a'];media=self.deck/'media'
            for text in collect(plans):
                for speed in ('normal','slow','careful'):
                    self.assertTrue((media/audio['speeds'][speed]['assets'][text]).is_file(),(name,text,speed))
                    self.assertTrue((media/voice['speeds'][speed]['assets'][text]).is_file(),(name,text,speed))
            self.assertEqual(strays(self.deck),[])

    def test_failure_to_publication(self):
        self.fix({'draft písať':sc.draft_reply('3')})
        self.published('--sense','3',publish=False)
        self.published('--sense','2',publish=False,FAKE_AGENT_EXIT='1',FAKE_AGENT_EXIT_PURPOSE='draft')
        r=self.published('--sense','2','--sense','3','--replay-only')
        self.assertFalse(r['renderDeferred'])
        self.assertEqual([p['name'] for p in self.pisat_plans()],['písať · písať · 3'])
        row=next(x for x in bundle(self.deck)['coverage']['písať']['rows'] if (x['sense'],x['form'],x['tag'])==('manual:písať:2','písať','VIe+'))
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

class ReportedStatus(unittest.TestCase):
    def review(self,*assessments,disposition='pending'):
        import assessment as a
        return a.GroupReview('rid','aid',disposition,tuple(x.reason for x in assessments if x.reason),assessments,())
    def one(self,status,reason,n=1):
        import assessment as a
        return a.Assessment('aid',n,status,None,reason,())
    def status(self,review):
        import form_coverage as fc
        return fc.group_status('short',review)
    def test_stored_failure_replaces_deferral(self):
        import author_form
        r=self.review(self.one('incomplete',agents.DEFERRED))
        got=author_form.reported_status(self.status(r),r,{'rid':{'reason':'exit 1'}})
        self.assertEqual(got.status,'awaiting-review')
        self.assertEqual(got.reasons[-1],'assessor 1: exit 1')
    def test_deferral_without_stored_failure(self):
        import author_form
        r=self.review(self.one('incomplete',agents.DEFERRED))
        self.assertEqual(author_form.reported_status(self.status(r),r,{}),self.status(r))
    def test_admitted_group_unchanged(self):
        import author_form
        r=self.review(self.one('complete',''),self.one('complete','',2),disposition='reviewed')
        self.assertEqual(author_form.reported_status(self.status(r),r,{'rid':{'reason':'exit 1'}}),self.status(r))
    def test_own_failure_unchanged(self):
        import author_form
        r=self.review(self.one('incomplete','assessor 1 blind turn failed: exit 2'))
        self.assertEqual(author_form.reported_status(self.status(r),r,{'rid':{'reason':'exit 1'}}),self.status(r))

    def test_resolved_failure_not_given_to_later_assessor(self):
        import author_form
        r=self.review(self.one('complete',''),self.one('incomplete',agents.DEFERRED,2))
        got=author_form.reported_status(self.status(r),r,{'rid':{'assessor':1,'reason':'exit 1'}})
        self.assertEqual(got,self.status(r))
        self.assertEqual(got.reasons[-1],'assessor 2: deferred: request budget')
    def test_failure_given_to_its_assessor(self):
        import author_form
        r=self.review(self.one('complete',''),self.one('incomplete',agents.DEFERRED,2))
        got=author_form.reported_status(self.status(r),r,{'rid':{'assessor':2,'reason':'exit 1'}})
        self.assertEqual(got.reasons[-1],'assessor 2: exit 1')

class GroupFailures(unittest.TestCase):
    def failures(self,stored,*assessments):
        import assessment as a,author_form
        review=a.GroupReview('rid','aid','pending',(),tuple(a.Assessment('aid',n,status,None,reason,())
                                                            for n,(status,reason) in enumerate(assessments,1)),())
        record={'groupFailures':{'rid':stored}} if stored is not None else {}
        return author_form.group_failures(record,[review]).get('groupFailures',{})
    def test_failure_stored_with_its_assessor(self):
        reason='assessor 1 blind turn failed: exit 1'
        self.assertEqual(self.failures(None,('incomplete',reason)),{'rid':{'assessor':1,'reason':reason}})
    def test_resolved_failure_removed(self):
        got=self.failures({'assessor':1,'reason':'exit 1'},('complete',''),('incomplete',agents.DEFERRED))
        self.assertEqual(got,{})
    def test_resolved_failure_without_number_removed(self):
        got=self.failures({'reason':'assessor 1 blind turn failed: exit 1'},('complete',''),('incomplete',agents.DEFERRED))
        self.assertEqual(got,{})
    def test_own_deferral_keeps_failure(self):
        stored={'assessor':2,'reason':'exit 1'}
        self.assertEqual(self.failures(stored,('complete',''),('incomplete',agents.DEFERRED)),{'rid':stored})
    def test_nothing_incomplete_removes_failure(self):
        self.assertEqual(self.failures({'assessor':1,'reason':'exit 1'},('complete',''),('complete','')),{})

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
