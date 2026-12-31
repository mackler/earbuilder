import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from word_catalog import lookup, bundled
class WordCatalogue(unittest.TestCase):
    def test_bundled_extract_has_pisat_infinitive(self):
        import json
        inventory=json.loads((Path(__file__).resolve().parents[1]/'scaffold/word-inventory.json').read_text(encoding='utf-8'))
        self.assertIn('písať',inventory['words'],'the bundled extract lacks písať')
        self.assertIn('VIe+',inventory['words']['písať']['písať'])
        self.assertIn(('písať','VIe+'),lookup(bundled(),'písať'))
    def test_encountered_forms_keep_analyses(self):
        words=bundled()
        self.assertEqual(lookup(words,'otvoríme'),[('otvoriť','VKdpa+')])
        self.assertEqual(len(lookup(words,'otvorili')),7)
        self.assertEqual(lookup(words,'rukami'),[('ruka','SSfp7')])
        self.assertFalse(lookup(words,'rukamí'))
