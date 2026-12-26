"""Regression checks on frozen, completed runs. No contextual gold labels."""
from pathlib import Path
import json
import unittest

def read(name):
    return json.loads(Path('evidence', name+'.json').read_text())

class Results(unittest.TestCase):
    def test_no_substring_edits(self):
        for row in read('candidates'):
            i=row['offset']
            s=row['sentence']
            source=row['source_form']
            self.assertEqual(s[i:i+len(source)],source)
            self.assertEqual(s[:i]+row['alternative_form']+s[i+len(source):],row['mutated'])

    def test_abstract_object_stays_unadjudicated(self):
        rows=[p for p in read('probes') if 'šancu' in p['original']]
        self.assertTrue(rows)
        self.assertTrue(all(p['contextual_answer_change']=='unknown' for p in rows))

    def test_blind_material(self):
        rows=read('review-pack')
        self.assertEqual(len(rows),len({(r['question'],r['statement']) for r in rows}))
        self.assertTrue(all(set(r)=={'id','question','statement'} for r in rows))
        self.assertEqual({r['id'] for r in rows},set(read('review-map')))

    def test_partial_answers(self):
        for grid in read('synthetic-composition'):
            cells=grid['cells']
            self.assertTrue(grid['commutes'])
            self.assertEqual(len({tuple(c['answer'].values()) for c in cells}),4)
            for c in cells:
                person='Hovoriaci.' if c['tag']=='VKdsa+' else 'Oslovený.'
                self.assertEqual(person,c['answer']['person'])
                self.assertEqual(len({x['answer']['lexical'] for x in cells if x['tag']==c['tag']}),2)
                self.assertEqual(len({x['answer']['person'] for x in cells if x['lemma']==c['lemma']}),2)

if __name__=='__main__':
    unittest.main()
