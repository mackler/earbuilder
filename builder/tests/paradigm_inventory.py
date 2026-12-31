import lzma,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paradigm import Unit,OutOfScope,Paradigm,paradigm,read_paradigm,related_headwords

ROWS=(('písať','píše','VKesc+'),('písať','písal','VLesam+'),('písať','písal','VLesai+'),
      ('písať','píšu','VKepc+'),('písať','nepíše','VKesc-'))
RELATED=(('písaný','písaný','GtmsS1x'),('píšuci','píšuci','GkmsS1x'))
UNITS=(Unit('píšu',('VKepc+',)),Unit('píše',('VKesc+',)),Unit('písal',('VLesai+','VLesam+')))
OUT=(OutOfScope('nepíše','VKesc-','písať','negated form; outside the affirmative paradigm'),
     OutOfScope('písaný','GtmsS1x','písaný','participle filed under the separate headword písaný'),
     OutOfScope('píšuci','GkmsS1x','píšuci','participle filed under the separate headword píšuci'))
NOTE='Future tense is analytic (budem + infinitive) and has no one-word forms in the database.'

class ParadigmInventory(unittest.TestCase):
    def setUp(self):
        self.p=paradigm('písať',ROWS,RELATED)
    def test_units_in_order(self):
        self.assertEqual(self.p.units,UNITS)
    def test_negated_form_out_of_scope(self):
        self.assertIn(OutOfScope('nepíše','VKesc-','písať','negated form; outside the affirmative paradigm'),self.p.out_of_scope)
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
        self.assertNotIn('nepísať',{u.spelling for u in got.units})
    def test_diacritics_preserved(self):
        spellings={u.spelling for u in self.p.units}
        self.assertIn('písal',spellings)
        self.assertNotIn('pisal',spellings)

if __name__=='__main__':unittest.main()
