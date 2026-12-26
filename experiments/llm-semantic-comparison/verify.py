"""Check joins, placement, mutation spans, the blind packet and failure denominators."""
from pathlib import Path
import unittest,json,re
def load(n):return json.loads(Path(n+'.json').read_text())
class Experiment(unittest.TestCase):
    def test_paired_budget(self):
        rows=load('ledger')
        self.assertEqual(len(rows),96)
        self.assertEqual(len({(r['arm'],r['id'],r['placement']) for r in rows}),96)
        self.assertTrue(all(r['outcome']=='abstain' for r in rows if not r['has_source']))
    def test_source_and_edits(self):
        for row in load('ledger'):
            if 'mutated' not in row:continue
            p=row['submission'];src=row['source']
            self.assertTrue(any(h==src for h in load('basic')[row['id']]['anchors']))
            base=p['s' if row['placement']=='S' else 'q']
            pattern=r'(?<!\w)'+re.escape(src['form'])+r'(?!\w)'
            self.assertEqual(re.sub(pattern,p['alternative'],base,count=1),row['mutated'])
    def test_blind_and_key(self):
        items=load('blind'); ids={r['id'] for r in items}
        self.assertTrue(all(set(r)=={'id','statement','question'} for r in items))
        self.assertEqual(ids,{i for k in load('evaluation-key') for i in k['prompts']})
        self.assertEqual(ids,{r['id'] for r in load('elicited')})
        self.assertEqual(set(load('private-map')),{r['id'] for r in load('judgments')})
if __name__=='__main__':unittest.main()
