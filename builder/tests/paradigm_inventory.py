import lzma,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paradigm import Unit,OutOfScope,Paradigm,paradigm,read_paradigm,related_headwords

ROWS=(('písať','píše','VKesc+'),('písať','písal','VLesam+'),('písať','písal','VLesai+'),
      ('písať','píšu','VKepc+'),('písať','nepíše','VKesc-'))
RELATED=(('písaný','písaný','GtmsS1x'),('píšuci','píšuci','GkmsS1x'))
UNITS=(Unit('píšu',('VKepc+',)),Unit('píše',('VKesc+',)),Unit('nepíše',('VKesc-',),True),
       Unit('písal',('VLesai+','VLesam+')))
OUT=(OutOfScope('písaný','GtmsS1x','písaný','participle filed under the separate headword písaný'),
     OutOfScope('píšuci','GkmsS1x','píšuci','participle filed under the separate headword píšuci'))
NOTE='Future tense is analytic (budem + infinitive) and has no one-word forms in the database.'

class ParadigmInventory(unittest.TestCase):
    def setUp(self):
        self.p=paradigm('písať',ROWS,RELATED)
    def test_units_in_order(self):
        self.assertEqual(self.p.units,UNITS)
    def test_negated_form_is_negated_unit(self):
        self.assertIn(Unit('nepíše',('VKesc-',),True),self.p.units)
        self.assertNotIn('nepíše',[o.form for o in self.p.out_of_scope])
    def test_separate_headword_verb_is_negated_unit(self):
        p=paradigm('písať',ROWS[:4],(('nepísať','nepíše','VKesc+'),)+RELATED)
        self.assertIn(Unit('nepíše',('VKesc+',),True),p.units)
        self.assertFalse([o for o in p.out_of_scope if o.headword=='nepísať'])
    def test_separate_headword_adjective_from_database_rows(self):
        # rows copied verbatim from data/morphology/ma-2015-02-05.txt.xz
        own=(('pekný','pekný','AAms1x'),('pekný','pekného','AAms2x'))
        neg=(('nepekný','nepekný','AAms1x'),('nepekný','nepekného','AAms2x'),('nepekný','najnepeknejší','AAms1z'))
        p=paradigm('pekný',own,neg)
        self.assertEqual({(u.spelling,u.negated) for u in p.units},
                         {('pekný',False),('pekného',False),('nepekný',True),('nepekného',True),('najnepeknejší',True)})
        self.assertEqual(p.out_of_scope,())
    def test_no_reason_mentions_negation(self):
        self.assertFalse([o for o in self.p.out_of_scope if 'negated' in o.reason])
        self.assertEqual(self.p.out_of_scope[0].reason,'participle filed under the separate headword písaný')
    def test_many_tags_for_one_spelling(self):
        tags=['T%04d'%i for i in range(3000)]
        order=[(i*1237)%3000 for i in range(3000)]
        p=paradigm('x',tuple(('x','x',tags[i]) for i in order),())
        self.assertEqual(p.units,(Unit('x',tuple(tags)),))
    def test_separate_headwords_exactly(self):
        self.assertEqual(self.p.out_of_scope,OUT)
        self.assertIn('nepísať',related_headwords('písať',ROWS))
    def test_analytic_future_note(self):
        self.assertIn(NOTE,self.p.notes)
    def test_reads_xz(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'morph.xz'
            with lzma.open(path,'wt',encoding='utf-8') as out:
                for row in (('čítať','číta','VKesc+'),)+ROWS+RELATED+(('nepísaný','nepísaný','GtmsS1x'),):
                    out.write('\t'.join(row)+'\n')
            self.assertEqual(read_paradigm('písať',path),Paradigm('písať',UNITS,OUT,(NOTE,)))
    def test_reads_infinitive_unit(self):
        rows=(('písať','písať','VIe+'),('písať','nepísať','VIe-'))+ROWS
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'morph.xz'
            with lzma.open(path,'wt',encoding='utf-8') as out:
                for row in rows+RELATED:out.write('\t'.join(row)+'\n')
            got=read_paradigm('písať',path)
        infinitive=[u for u in got.units if u.spelling=='písať']
        self.assertEqual(len(infinitive),1,got.units)
        self.assertIn('VIe+',infinitive[0].tags)
        self.assertIn(Unit('nepísať',('VIe-',),True),got.units)
    def test_diacritics_preserved(self):
        spellings={u.spelling for u in self.p.units}
        self.assertIn('písal',spellings)
        self.assertNotIn('pisal',spellings)

if __name__=='__main__':unittest.main()
