import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from word_catalog import lookup, bundled
class WordCatalogue(unittest.TestCase):
    def test_encountered_forms_keep_analyses(self):
        words=bundled()
        self.assertEqual(lookup(words,'otvoríme'),[('otvoriť','VKdpa+')])
        self.assertEqual(len(lookup(words,'otvorili')),7)
        self.assertEqual(lookup(words,'rukami'),[('ruka','SSfp7')])
        self.assertFalse(lookup(words,'rukamí'))
