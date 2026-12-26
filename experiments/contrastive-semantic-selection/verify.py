import unittest,json,re,subprocess
from pathlib import Path
def read(n):return json.loads(Path(n+'.json').read_text())
class Evidence(unittest.TestCase):
 def test_fixed_budgets(self):
    p=read('packet');s=read('selection')
    self.assertEqual(len([x for x in s if x['budget']==1]),96)
    self.assertEqual(len([x for x in p if x['nested']]),8)
    for arm in 'ABCDE':
        for r in read('arm-'+arm):
            t=p[r['id']];limit=5 if arm in 'ABC' and r['placement']=='Q' and t['nested'] else 1
            self.assertTrue(1<=r['attempt']<=limit)
            if not t['anchors']:self.assertEqual(r['status'],'abstain')
 def test_blind_joins(self):
    for i in range(3):
        keys=read('keys-'+str(i));ids={id for k in keys for id in k['ids']}
        self.assertEqual(ids,{r['id'] for r in read('elicited-'+str(i))})
        self.assertEqual({r['key'] for r in keys},{r['key'] for r in read('judged-'+str(i))})
        for r in read('blind-'+str(i)):
            self.assertEqual(set(r),{'id','s','q','image'})
            if r['image']:self.assertTrue(Path(r['image']).is_file())
 def test_swapped_text(self):
    for r in read('screen'):
        if r.get('fail')!=[]:continue
        original=r['q' if r['placement']=='Q' else 's']
        self.assertEqual(re.sub(r'(?<!\w)'+re.escape(r['form'])+r'(?!\w)',r['alt'],original),r['mutated'])
 def test_media(self):
    rows=read('audio-key')
    self.assertGreater(len(rows),0);self.assertLessEqual(len(rows),18)
    for r in rows:
        f=Path('listening',r['file'])
        sec=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)],text=True))
        self.assertLess(abs(sec-r['seconds']),.2);self.assertGreater(sec,r['pause'])
if __name__=='__main__':unittest.main()
