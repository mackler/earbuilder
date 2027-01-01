"""Selecting a slice's forms from a paradigm."""
import random,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from paradigm import Paradigm,Unit
import slices

PRESENT=(('píšem','VKesa+'),('píšeš','VKesb+'),('píše','VKesc+'),
         ('píšeme','VKepa+'),('píšete','VKepb+'),('píšu','VKepc+'))
CATEGORIES=('sa','sb','sc','pa','pb','pc')

def units(pairs):return tuple(Unit(s,(t,)) for s,t in pairs)

def pisat(extra=(),order=None):
    rest=(('písať','VIe+'),('písal','VLesam+'),('písala','VLesaf+'),('píš','VMesb+'),('píšuc','VHe+'))
    pairs=PRESENT+rest+tuple(extra)
    if order is not None:pairs=tuple(pairs[i] for i in order)
    return Paradigm('písať',units(pairs),(),())

def expected():return tuple((Unit(s,(t,)),t) for s,t in PRESENT)

class SliceForms(unittest.TestCase):
    def test_present_forms_in_order(self):
        self.assertEqual(slices.slice_forms(pisat(),'present'),expected())
    def test_shuffled_units_keep_order(self):
        order=list(range(len(pisat().units)));random.Random(7).shuffle(order)
        self.assertEqual(len(pisat(order=order).units),11)
        self.assertEqual(slices.slice_forms(pisat(order=order),'present'),expected())
    def test_syncretic_unit_yields_its_present_tag(self):
        u=Unit('píše',('VKesc+','XX'))
        self.assertEqual(slices.slice_forms(Paradigm('písať',(u,),(),()),'present'),((u,'VKesc+'),))
    def test_no_present_forms(self):
        p=Paradigm('písať',units((('písať','VIe+'),('písal','VLesam+'))),(),())
        self.assertEqual(slices.slice_forms(p,'present'),slices.NoForms('písať','present'))
    def test_unknown_slice(self):
        self.assertEqual(slices.slice_forms(pisat(),'past'),slices.UnknownSlice('past'))
    def test_malformed_tags_are_skipped(self):
        p=pisat(extra=(('píšxx','VKexx+'),('píšqa','VKeqa+')))
        self.assertEqual(slices.slice_forms(p,'present'),expected())

class IsPresent(unittest.TestCase):
    def test_accepts(self):
        for tag in [t for _,t in PRESENT]+['VKdsa+']:
            self.assertTrue(slices.is_present(tag),tag)
    def test_refuses(self):
        for tag in ('VKesa-','VLesam+','VIe+','VMesb+','VHe+','','VKexx+','VKesd+','VKeqa+'):
            self.assertFalse(slices.is_present(tag),tag)

class LargeParadigm(unittest.TestCase):
    def test_many_units(self):
        rnd=random.Random(11)
        present=[Unit(f'p{i}',('VKe'+rnd.choice(CATEGORIES)+'+',)) for i in range(10000)]
        other=[Unit(f'o{i}',(rnd.choice(('VIe+','VLesam+','VMesb+','VKesa-','VHe+')),)) for i in range(10000)]
        allu=present+other;rnd.shuffle(allu)
        got=slices.slice_forms(Paradigm('x',tuple(allu),(),()),'present')
        self.assertEqual(len(got),10000)
        self.assertEqual({u for u,_ in got},set(present))
        keys=[CATEGORIES.index(t[3:5]) for _,t in got]
        self.assertEqual(keys,sorted(keys))

if __name__=='__main__':unittest.main()
