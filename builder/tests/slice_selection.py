"""Selecting a slice's forms from a paradigm."""
import random,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE/'fixtures'))
from paradigm import Paradigm,Unit
import slices
import later_slice_scenario as ls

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
    def test_negated_unit_not_in_slice(self):
        neg=Unit('nepíše',('VKesc+',),True);pise=Unit('píše',('VKesc+',))
        p=Paradigm('písať',(neg,pise),(),())
        self.assertEqual(slices.slice_forms(p,'present'),((pise,'VKesc+'),))
        self.assertEqual(slices.slice_tags(neg,'present'),())
    def test_unknown_slice(self):
        self.assertEqual(slices.slice_forms(pisat(),'past'),slices.UnknownSlice('past'))
    def test_malformed_tags_are_skipped(self):
        p=pisat(extra=(('píšxx','VKexx+'),('píšqa','VKeqa+')))
        self.assertEqual(slices.slice_forms(p,'present'),expected())

LATER='past-imperative-transgressive'
MALFORMED=('VLesxm+','VLesaq+','VLesam','VLqsam+','VMesd+','VHe-','VHex+')

def later(extra=(),order=None):
    """písať's infinitive, present and slice units, each slice unit with its full tag tuple."""
    us=units((('písať','VIe+'),)+PRESENT)+tuple(Unit(s,tags) for s,tags,_,_ in ls.FORMS)+tuple(extra)
    if order is not None:us=tuple(us[i] for i in order)
    return Paradigm('písať',us,(),())

def later_expected():return tuple((Unit(s,tags),ls.REPRESENTATIVE[s]) for s,tags,_,_ in ls.FORMS)

class LaterSliceForms(unittest.TestCase):
    def test_later_forms_in_order(self):
        self.assertEqual(slices.slice_forms(later(),LATER),later_expected())
    def test_later_shuffled_units_keep_order(self):
        order=list(range(len(later().units)));random.Random(7).shuffle(order)
        self.assertEqual(slices.slice_forms(later(order=order),LATER),later_expected())
    def test_later_no_forms(self):
        p=Paradigm('písať',units((('písať','VIe+'),)+PRESENT),(),())
        self.assertEqual(slices.slice_forms(p,LATER),slices.NoForms('písať',LATER))
    def test_later_malformed_tags_are_skipped(self):
        p=later(extra=tuple(Unit('bad%d'%i,(t,)) for i,t in enumerate(MALFORMED)))
        self.assertEqual(slices.slice_forms(p,LATER),later_expected())
    def test_one_pair_per_present_spelling(self):
        u=Unit('x',('VKdsa+','VKesa+'))
        self.assertEqual(slices.slice_forms(Paradigm('x',(u,),(),()),'present'),((u,'VKdsa+'),))
    def test_mixed_unit_takes_earliest_part(self):
        u=Unit('y',('VHe+','VMesb+'))
        got=slices.slice_forms(later(extra=(u,)),LATER)
        self.assertIsInstance(got,tuple)
        self.assertIn((u,'VMesb+'),got)
        self.assertEqual([x.spelling for x,_ in got],['písal','písala','písalo','písali','píš','y','píšme','píšte','píšuc'])

class IsLater(unittest.TestCase):
    REFUSED=MALFORMED+tuple(t for _,t in PRESENT)+('VIe+','')
    def check(self,predicate,accepted):
        for tag in accepted:self.assertTrue(predicate(tag),tag)
        for tag in self.REFUSED:self.assertFalse(predicate(tag),tag)
    def category(self,prefix):return [t for _,tags,_,_ in ls.FORMS for t in tags if t.startswith(prefix)]
    def test_is_past(self):
        self.check(slices.is_past,self.category('VL')+['VLdsam+','VLjpcf+'])
        for tag in self.category('VM')+self.category('VH'):self.assertFalse(slices.is_past(tag),tag)
    def test_is_imperative(self):
        self.check(slices.is_imperative,self.category('VM')+['VMdsb+','VMjpa+'])
        for tag in self.category('VL')+self.category('VH'):self.assertFalse(slices.is_imperative(tag),tag)
    def test_is_transgressive(self):
        self.check(slices.is_transgressive,self.category('VH')+['VHd+','VHj+'])
        for tag in self.category('VL')+self.category('VM'):self.assertFalse(slices.is_transgressive(tag),tag)

class SliceTags(unittest.TestCase):
    def test_pisal_all_six(self):
        tags=next(t for s,t,_,_ in ls.FORMS if s=='písal')
        self.assertEqual(slices.slice_tags(Unit('písal',tags),LATER),tags)
    def test_present_syncretic(self):
        self.assertEqual(slices.slice_tags(Unit('píše',('VKesc+','XX')),'present'),('VKesc+',))
    def test_other_slices_and_negated_refused(self):
        self.assertEqual(slices.slice_tags(Unit('z',('VKesc+','VLesam+','VLesam-')),LATER),('VLesam+',))
    def test_unknown_slice(self):
        self.assertEqual(slices.slice_tags(Unit('z',('VLesam+',)),'past'),())
    def test_many_tags(self):
        tags=tuple(sorted('VL'+a+n+p+g+'+' for a in 'dej' for n in 'sp' for p in 'abc' for g in 'mifnho'))
        self.assertEqual(len(tags),108)
        self.assertEqual(slices.slice_tags(Unit('x',tags),LATER),tags)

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

    def test_many_later_units(self):
        rnd=random.Random(13)
        def tag():
            part=rnd.randrange(3)
            if part==0:return 'VL'+rnd.choice('dej')+rnd.choice('sp')+rnd.choice('abc')+rnd.choice('mifnho')+'+'
            if part==1:return 'VM'+rnd.choice('dej')+rnd.choice('sp')+rnd.choice('abc')+'+'
            return 'VH'+rnd.choice('dej')+'+'
        chosen=[Unit(f'l{i}',(tag(),)) for i in range(10000)]
        other=[Unit(f'o{i}',(rnd.choice(('VIe+','VKesa+','VLesam-','VMesb-','VHe-')),)) for i in range(10000)]
        allu=chosen+other;rnd.shuffle(allu)
        got=slices.slice_forms(Paradigm('x',tuple(allu),(),()),LATER)
        self.assertIsInstance(got,tuple)
        self.assertEqual(len(got),10000)
        self.assertEqual({u for u,_ in got},set(chosen))
        def key(t):
            if t.startswith('VL'):return (0,'sp'.index(t[3]),'mifnho'.index(t[5]))
            if t.startswith('VM'):return (1,'sp'.index(t[3]),'abc'.index(t[4]))
            return (2,)
        keys=[key(t) for _,t in got]
        self.assertEqual(keys,sorted(keys))

if __name__=='__main__':unittest.main()
