from collections import Counter
import json,unittest,subprocess,zipfile
from pathlib import Path
def load(n):return json.loads(Path(n+'.json').read_text())
class Study(unittest.TestCase):
 def test_population(self):
    p=load('targets');self.assertEqual(Counter(r['pop'] for r in p),{'primary':12,'diagnostic':9})
    self.assertEqual(len({r['lemma'] for r in p}),21)
 def test_join(self):
    self.assertEqual({x['family'] for x in load('keys')},{x['family'] for x in load('judged')})
    self.assertEqual({x['id'] for x in load('blind')},{x['id'] for x in load('elicited')})
    self.assertTrue(all(r['selected'] in load('generation-packet') for r in load('pool-outcomes')))
 def test_paradigms(self):
    p=load('paradigm-contexts');self.assertTrue(all(t.startswith('V') for v in p.values() if v['word']=='mať' for t in v['tags']))
    self.assertGreater(len(p['ruky']['tags']),1)
 def test_media(self):
    for r in load('audio-key'):
        f=Path('listening')/r['file'];out=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)])
        self.assertLess(abs(float(out)-r['seconds']),.16)
if __name__=='__main__':unittest.main()
