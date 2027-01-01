import json
import unittest
from pathlib import Path

DEMO=Path(__file__).resolve().parents[1]/'demo'
def read(path):
    return json.loads(path.read_text())

class VoicePreview(unittest.TestCase):
    def test_audition_has_identical_text_and_paired_files(self):
        audition=read(DEMO/'speech-comparison/recordings.json')
        deck=DEMO/'listening-paths'
        audio=read(deck/'audio.json')
        samples=audition['samples']
        self.assertEqual(len(set(samples)),12)
        for text in samples:
            candidate=[r for r in audition['records'].values() if r['text']==text and r['config']['mode']=='normal']
            self.assertEqual(len(candidate),1)
            self.assertTrue((deck/'media/regulus'/candidate[0]['file']).is_file())
            self.assertTrue((deck/'media'/audio['assets'][text]).is_file())
            for mode in ('normal','slow','words'):
                variants=[r for r in audition['records'].values() if r['text']==text and r['config']['mode']==mode]
                self.assertEqual(len(variants),1,(text,mode))
                self.assertLess(abs(variants[0]['level_difference_db']),1.0)
                self.assertLess(variants[0]['peak'],.99)
        examples=[r for r in audition['records'].values() if r['text']=='čo si máš obliecť']
        seconds={r['config']['mode']:r['seconds'] for r in examples}
        self.assertLess(seconds['normal'],seconds['moderate'])
        self.assertLess(seconds['moderate'],seconds['slow'])
        self.assertLess(seconds['slow'],seconds['very slow'])

    def test_every_trial_uses_selected_voice(self):
        deck=DEMO/'listening-paths'
        data=json.loads((deck/'bundle.js').read_text().removeprefix('window.LESSONS=').rstrip(';\n'))
        preview=data['audio']['voices']['sk_a']
        self.assertEqual(set(preview['paths']), {p['name'] for p in data['plans']})
        self.assertEqual(set(preview['speeds']),{'normal','slow','careful'})
        missing_allowed={
            'Dvakrát sa mi pod vodou omotal okolo krku a prehodil sa na chrbát.',
            'Podľa odhadov sa nad železobetónovým obalom nachádza rádioaktívny prach.',
            'Podľa odhadov sa nad železobetónovým obalom nachádzajú 4 tony rádioaktívneho prachu.',
            'Podľa odhadov sa nad železobetónovým obalom nachádzajú tony rádioaktívneho prachu.',
            'Podľa odhadov sa pod železobetónovým obalom nachádza rádioaktívny prach.',
            'Podľa odhadov sa pod železobetónovým obalom nachádzajú tony rádioaktívneho prachu.',
            'Presťahovali sa do Mníchova, kde jeho otec a jeho strýko otvorili vlastnú továreň.',
            'Presťahovali sa do Mníchova, kde jeho otec a jeho strýko zatvorili vlastnú továreň.',
        }
        normal=set(preview['speeds']['normal']['assets'])
        self.assertFalse(normal-set(preview['speeds']['slow']['assets']))
        self.assertLessEqual(normal-set(preview['speeds']['careful']['assets']),missing_allowed)
        for plan in data['plans']:
            required={step[k] for step in plan['steps'] for k in ('text','contrast')}
            required.update(item['phrase'] for item in plan.get('matching',[]))
            required.update(src['text'] for src in plan.get('additionalListening',[]))
            for speed,profile in preview['speeds'].items():
                for text in required:
                    if speed=='careful' and text not in profile['assets']:
                        continue  # Partial word-separated coverage is reported at playback.
                    self.assertTrue((deck/'media'/profile['assets'][text]).is_file(),text)
            for group in plan['groups']:
                for trial in group['items']:
                    for field in ['statement','question','answer']:
                        for profile in preview['speeds'].values():
                            self.assertTrue((deck/'media'/profile['assets'][trial[field]]).is_file())
                    self.assertTrue((deck/'media'/preview['full'][trial['full']]).is_file())

class InstallKeepsOtherPaths(unittest.TestCase):
    def test_extra_plan_kept(self):
        import shutil,sys,tempfile
        sys.path.insert(0,str(DEMO.parent))
        from scaffold.install_voice import install
        with tempfile.TemporaryDirectory() as tmp:
            deck=Path(tmp)/'listening-paths';shutil.copytree(DEMO/'listening-paths',deck)
            audio=read(deck/'audio.json');voice=audio['voices']['sk_a']
            voice['paths'].append('Extra path')
            for speed in voice['speeds'].values():speed['assets']['Extra text.']='regulus/extra.mp3'
            voice['full']['extra-baseline.mp3']='extra-regulus.mp3'
            (deck/'audio.json').write_text(json.dumps(audio,ensure_ascii=False,indent=2))
            install(deck,DEMO/'speech-comparison/recordings.json')
            after=read(deck/'audio.json')['voices']['sk_a']
            self.assertIn('Extra path',after['paths'])
            for speed in after['speeds'].values():self.assertEqual(speed['assets'].get('Extra text.'),'regulus/extra.mp3')
            self.assertEqual(after['full'].get('extra-baseline.mp3'),'extra-regulus.mp3')

    def test_install_holds_lock(self):
        import shutil,sys,tempfile
        sys.path.insert(0,str(DEMO.parent));sys.path.insert(0,str(DEMO.parent/'tests/fixtures'))
        from scaffold.install_voice import install
        import probe_lock
        with tempfile.TemporaryDirectory() as tmp:
            deck=Path(tmp)/'listening-paths';shutil.copytree(DEMO/'listening-paths',deck)
            log=[]
            with probe_lock.recording(deck,log):install(deck,DEMO/'speech-comparison/recordings.json')
            for line in ('read audio.json','read sequences.json','read bundle.js','write bundle.js','write audio.json'):
                self.assertTrue(any(l.startswith(line+' ') for l in log),(line,log))
            self.assertTrue(all(l.endswith(' held') for l in log),log)

    def test_shared_text_keeps_retained_recording(self):
        import shutil,sys,tempfile
        sys.path.insert(0,str(DEMO.parent))
        from scaffold.install_voice import install,regulus_full
        from scaffold.synthesize import collect
        with tempfile.TemporaryDirectory() as tmp:
            deck=Path(tmp)/'listening-paths';shutil.copytree(DEMO/'listening-paths',deck)
            manifest=Path(tmp)/'recordings.json';shutil.copyfile(DEMO/'speech-comparison/recordings.json',manifest)
            before=read(deck/'audio.json')['voices']['sk_a'];plans={p['name']:p for p in read(deck/'sequences.json')}
            recordings=read(manifest)
            texts={name:set(collect([plans[name]])) for name in before['paths']}
            normal={r['text']:key for key,r in recordings['records'].items()
                    if r['config']['mode']=='normal' and r['config']['voice']=='sk_a'}
            choice=None
            for p in before['paths']:
                others=set().union(*(texts[q] for q in before['paths'] if q!=p))
                own=sorted(texts[p]-others)
                for q in before['paths']:
                    shared=sorted(t for t in texts[p]&texts[q] if t in normal) if q!=p else []
                    if own and shared:choice=(p,q,shared[0],own[0]);break
                if choice:break
            self.assertIsNotNone(choice,'no plan shares a text with a covered plan and has a text of its own')
            p,q,t,u=choice
            recordings['records']={k:r for k,r in recordings['records'].items() if r['text']!=u}
            record=recordings['records'][normal[t]]
            new='replaced-'+record['file']
            shutil.copyfile(deck/'media/regulus'/record['file'],deck/'media/regulus'/new)
            record['file']=new
            manifest.write_text(json.dumps(recordings,ensure_ascii=False,indent=2))
            install(deck,manifest)
            audio=read(deck/'audio.json');after=audio['voices']['sk_a']
            for speed,profile in before['speeds'].items():
                self.assertEqual(after['speeds'][speed]['assets'].get(t),profile['assets'].get(t),speed)
            assets=after['speeds']['normal']['assets']
            for name in (p,q):
                expected=regulus_full([plans[name]],deck/'media',audio,assets)
                self.assertEqual({k:after['full'][k] for k in expected},expected,name)
                if name==p:self.assertEqual({k:before['full'][k] for k in expected},expected,name)

    def test_effective_speeds_large(self):
        import sys
        sys.path.insert(0,str(DEMO.parent))
        from scaffold.install_voice import retained_plans,effective_speeds
        from scaffold.synthesize import collect
        def plan(k):
            return dict(name='plan %d'%k,steps=[dict(text='own %d'%k,contrast='Áno.')],
                        groups=[dict(pairs=[dict(statement='pair %d'%(k-k%2),variant='variant %d'%k,question='Áno.',answers=['Áno.'])],
                                     control=dict(statement='Áno.',question='Áno.',answer='Áno.'))])
        plans=[plan(k) for k in range(2000)]
        names=[p['name'] for p in plans]
        every=collect(plans)
        previous=dict(paths=names,speeds={s:dict(assets={t:'old/'+t for t in every}) for s in ('normal','slow','careful')})
        speeds={s:dict(assets={t:'new/'+t for t in every}) for s in ('normal','slow','careful')}
        retained=retained_plans(plans,names,names[::2])
        self.assertEqual([p['name'] for p in retained],names[1::2])
        effective=effective_speeds(previous,speeds,frozenset(collect(retained)))
        odd=set(collect(plans[1::2]))
        self.assertIn('Áno.',odd)
        for s in speeds:
            for t in every:
                self.assertEqual(effective[s]['assets'][t],('old/' if t in odd else 'new/')+t,(s,t))
