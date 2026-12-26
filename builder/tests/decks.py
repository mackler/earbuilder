"""Verify shipped media, anonymity, fresh-store initialization and progress round trip."""
import json,re,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Playback(unittest.TestCase):
    def test_shipped_decks(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(*args):
                return json.loads(subprocess.check_output([str(ROOT/'vocab'),'--home',tmp,*args],text=True))
            deck_ids=run('init-demo')['decks']
            state=json.loads((Path(tmp)/'state.json').read_text())
            for deck_id in deck_ids:
                mapping=state['decks'][deck_id]
                directory=ROOT/'demo'/('clinical-deck' if len(mapping)==9 else 'mixed-deck')
                page=(directory/'index.html').read_text()
                assets=re.findall(r'src="([^"]+)"',page)
                for asset in assets:
                    self.assertRegex(asset,r'^[0-9a-f]{20}\.(mp3|png)$')
                    self.assertTrue((directory/asset).is_file())
                clips={a[:-4] for a in assets if a.endswith('.mp3')}
                self.assertEqual(clips,set(mapping))
                self.assertEqual(len(run('progress',deck_id)['pending']),len(mapping))
                clip=next(iter(mapping))
                run('learn',deck_id,clip,'unassessed','--notes','Technical smoke test only.')
                result=run('progress',deck_id)
                self.assertEqual(result['encountered'],[clip])
                self.assertEqual(result['responses'][0]['assessment'],'unassessed')
            self.assertEqual(len(deck_ids),2)
if __name__=='__main__':unittest.main()
