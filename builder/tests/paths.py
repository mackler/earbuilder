import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scaffold.package import validate,import_history
class LearningPaths(unittest.TestCase):
    def setUp(self):
        self.paths=json.loads((ROOT/'demo/listening-paths/sequences.json').read_text())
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
