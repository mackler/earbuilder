"""The whole-word report: forms in word order. Paradigm literals are synthetic fixtures."""
import random,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE))
import word_report as wr
from paradigm import Paradigm,Unit,OutOfScope,NEGATION_REASON

UNITS=(Unit('písať',('VIe+',)),Unit('píšu',('VKepc+',)),Unit('píšem',('VKesa+',)),Unit('písal',('VLesai+','VLescm+')),
       Unit('píš',('VMesb+',)),Unit('píšuc',('VHe+',)),Unit('iné',('Dx',)))
EXPECTED=[('infinitive','písať'),('present','píšem'),('present','píšu'),('past-imperative-transgressive','písal'),
          ('past-imperative-transgressive','píš'),('past-imperative-transgressive','píšuc'),('other','iné')]

def paradigm_of(units,out_of_scope=()):return Paradigm('písať',tuple(units),tuple(out_of_scope),())
def named(word_units):return [(w.slice,w.unit.spelling) for w in word_units]

class WordUnits(unittest.TestCase):
    def test_word_order(self):
        self.assertEqual(named(wr.word_units(paradigm_of(UNITS))),EXPECTED)
    def test_units_kept_whole(self):
        got=wr.word_units(paradigm_of(UNITS))
        self.assertEqual({w.unit for w in got},set(UNITS))
    def test_empty(self):
        self.assertEqual(wr.word_units(paradigm_of(())),())
    def test_no_infinitive(self):
        got=named(wr.word_units(paradigm_of(UNITS[1:])))
        self.assertNotIn('infinitive',[s for s,_ in got])
        self.assertEqual(got,EXPECTED[1:])
    def test_is_infinitive(self):
        for tag in ('VIe+','VId+','VIj+'):self.assertTrue(wr.is_infinitive(tag),tag)
        for tag in ('VIe-','VIx+','VKesa+','VI+','VIe+x'):self.assertFalse(wr.is_infinitive(tag),tag)
    def test_every_unit_once_in_any_order(self):
        rnd=random.Random(13)
        for _ in range(200):
            units=list(UNITS);rnd.shuffle(units)
            got=wr.word_units(paradigm_of(units))
            self.assertEqual(sorted(w.unit.spelling for w in got),sorted(u.spelling for u in UNITS))
            self.assertEqual(named(got),EXPECTED)

if __name__=='__main__':unittest.main()
