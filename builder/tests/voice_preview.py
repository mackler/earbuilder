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
        self.assertEqual(set(preview['speeds']),{'normal','slow','careful'})
        for plan in data['plans']:
            if plan['name'] not in preview['paths']:continue
            for group in plan['groups']:
                for trial in group['items']:
                    for field in ['statement','question','answer']:
                        for profile in preview['speeds'].values():
                            self.assertTrue((deck/'media'/profile['assets'][trial[field]]).is_file())
                    self.assertTrue((deck/'media'/preview['full'][trial['full']]).is_file())
