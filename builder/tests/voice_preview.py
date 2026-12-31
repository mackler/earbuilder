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
