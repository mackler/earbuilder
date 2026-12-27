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
        for speed in ('slow','normal','fast'):
            profile=data['speeds'][speed]
            self.assertEqual(set(profile['assets']),set(data['assets']))
            self.assertTrue(all((media/'media'/f).is_file() for f in profile['assets'].values()))
        for text in data['assets']:
            self.assertEqual(len({v['assets'][text] for v in data['speeds'].values()}),3)
    def test_paths(self):
        for p in self.paths:
            validate(p)
            for g in p['groups']:
                self.assertTrue(all(len(x['answers'])==2 for x in g['pairs']))
                self.assertIn('control',{e['id'] for e in g['items']})
                self.assertTrue(any(v.get('Wrong') for v in g['probes'].values()))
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
