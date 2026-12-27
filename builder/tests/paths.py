import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scaffold.package import validate,import_history
class LearningPaths(unittest.TestCase):
    def setUp(self):
        self.paths=json.loads((ROOT/'demo/listening-paths/sequences.json').read_text())
    def test_small_auditory_steps_in_shipped_paths(self):
        for plan in self.paths:
            lengths=[len(st['text'].split()) for st in plan['steps']]
            for before,after in zip(lengths,lengths[1:]):
                self.assertLessEqual(after-before,3,plan['name'])
                self.assertGreaterEqual(after,before,plan['name'])
    def test_reject_oversized_expansion(self):
        plan=self.paths[0]
        plan['steps']=[*plan['steps'][:3],plan['steps'][-1]]
        with self.assertRaisesRegex(ValueError,'increment'):validate(plan)
    def test_recordings_for_each_speed(self):
        media=ROOT/'demo/listening-paths'
        data=json.loads((media/'audio.json').read_text())
        for speed in ('careful','slow','normal'):
            profile=data['speeds'][speed]
            self.assertEqual(set(profile['assets']),set(data['assets']))
            self.assertTrue(all((media/'media'/f).is_file() for f in profile['assets'].values()))
        for text in data['assets']:
            self.assertEqual(len({v['assets'][text] for v in data['speeds'].values()}),
                             2 if len(text.split())==1 else 3)
    def test_word_breaks_preserve_slow_duration(self):
        from mutagen.mp3 import MP3
        media=ROOT/'demo/listening-paths'
        profiles=json.loads((media/'audio.json').read_text())['speeds']
        for text,slow in profiles['slow']['assets'].items():
            careful=profiles['careful']['assets'][text]
            if len(text.split())==1:self.assertEqual(careful,slow)
            else:
                duration=lambda f:MP3(media/'media'/f).info.length
                self.assertAlmostEqual(duration(careful)-duration(slow),.09*(len(text.split())-1),delta=.028,msg=text)
    def test_colour_counterexamples_are_independent(self):
        coat=self.paths[0]
        validate(coat)
        group=coat['groups'][0]
        self.assertEqual(len(group['items']),12)
        for side in range(2):
            images={row[side] for row in coat['pictures']}
            controls=[x for x in group['items'] if x['id'].startswith('control') and x['image'] in images]
            self.assertEqual({x['answer'] for x in controls},{'Áno.','Nie.'})
            self.assertTrue(all(x['grounding']['time']=='either endpoint' for x in controls))
    def test_paths(self):
        for p in self.paths:
            validate(p)
            for g in p['groups']:
                self.assertTrue(all(len(x['answers'])==2 for x in g['pairs']))
                self.assertIn('control',{e['id'] for e in g['items']})
                self.assertTrue(any(v.get('Wrong') for v in g['probes'].values()))
    def test_question_preparation_and_meanings(self):
        coat=self.paths[0]
        for group in coat['groups'][1:]:
            segments=group['questionPreparation']
            self.assertEqual({pair['question'] for pair in group['pairs']},{segments[-1]['text']})
            self.assertGreater(len(segments),2)
            audio=json.loads((ROOT/'demo/listening-paths/audio.json').read_text())
            for segment in segments:
                self.assertTrue(segment['meaning'].strip())
                self.assertIn(segment['text'],audio['assets'])
        for plan in self.paths:
            for group in plan['groups']:
                for pair in group['pairs']:
                    for side in ('statement','variant'):
                        self.assertTrue(plan['statementMeanings'][pair[side]].strip())
        del coat['steps'][2]['contrastMeaning']
        with self.assertRaisesRegex(ValueError,'translation'):validate(coat)
    def test_exact_form_and_transfer_identity(self):
        p=self.paths[0]
        changed=copy.deepcopy(p);changed['steps'][1]['text']='obliekať si kabát'
        with self.assertRaisesRegex(ValueError,'exact form'):validate(changed)
        p['groups'][-1]['source']=p['source']
        with self.assertRaisesRegex(ValueError,'Transfer'):validate(p)
    def test_history_is_idempotent(self):
        record=dict(version='0'*16,events=[dict(type='result',pi=0,evidence='Assisted',result='Good',firstTransfer=False)])
        state={};r=import_history(record,state);import_history(record,state)
        self.assertEqual(len(state['sequence_histories']),1)
        self.assertEqual(r['by_sequence']['0']['Unaided'],0)
