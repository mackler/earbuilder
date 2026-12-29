import sys,unittest,tempfile,unicodedata
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sources,source_data,json
import web_sources as w
from paradigm import paradigm

ROWS=(('písať','píše','VKesc+'),('písať','písal','VLesam+'),('písať','písal','VLesai+'),
      ('písať','píšu','VKepc+'),('písať','nepíše','VKesc-'))
RELATED=(('písaný','písaný','GtmsS1x'),('píšuci','píšuci','GkmsS1x'))
P=paradigm('písať',ROWS,RELATED)
def sense(*phrases):
    return w.Sense('manual:písať:1','1','synthetic gloss',phrases,())

# Synthetic CoNLL-U test fixture, not treebank content.
CONLLU='''# sent_id = syn-1
# text = Mama píše list.
1\tMama\tmama\tNOUN\tSSfs1\t_\t2\tnsubj\t_\t_
2\tpíše\tpísať\tVERB\tVKesc+\t_\t0\troot\t_\t_
3\tlist\tlist\tNOUN\tSSis4\t_\t2\tobj\t_\t_
4\t.\t.\tPUNCT\tZ\t_\t2\tpunct\t_\t_

# sent_id = syn-2
# text = Otec číta.
1\tOtec\totec\tNOUN\tSSms1\t_\t2\tnsubj\t_\t_
2\tčíta\tčítať\tVERB\tVKesc+\t_\t0\troot\t_\t_
3\t.\t.\tPUNCT\tZ\t_\t2\tpunct\t_\t_

# sent_id = syn-3
# text = Deti písali a mama píše.
1\tDeti\tdieťa\tNOUN\tSSnp1\t_\t2\tnsubj\t_\t_
2\tpísali\tpísať\tVERB\tVLepcm+\t_\t0\troot\t_\t_
3\ta\ta\tCCONJ\tO\t_\t5\tcc\t_\t_
4\tmama\tmama\tNOUN\tSSfs1\t_\t5\tnsubj\t_\t_
5\tpíše\tpísať\tVERB\tVKesc+\t_\t2\tconj\t_\t_
'''

class CorpusSearch(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'syn.conllu'
        self.path.write_text(CONLLU,encoding='utf-8')
    def tearDown(self):self.tmp.cleanup()

    def test_retrieve_unchanged(self):
        state={'sources':{}}
        hits=sources.retrieve(state,self.path,'UD synthetic','research use','písať','píše')
        self.assertEqual(len(hits),2)
        self.assertEqual([state['sources'][h]['locator'] for h in hits],['syn-1','syn-3'])
        for h in hits:self.assertEqual(state['sources'][h]['kind'],'corpus')
        self.assertEqual([state['sources'][h]['text'] for h in hits],['Mama píše list.','Deti písali a mama píše.'])
        self.assertEqual(state['sources'][hits[0]]['tokens'],[['2','píše','písať','VERB','VKesc+','_']])
        self.assertEqual(state['sources'][hits[1]]['tokens'],[['5','píše','písať','VERB','VKesc+','_']])
        self.assertEqual(hits[0],sources.key(dict(kind='corpus',edition='UD synthetic',locator='syn-1',text='Mama píše list.',usage='research use')))

    def test_search_patterns(self):
        got=w.search_patterns(sense('písať list','písať perom'),'píše',P)
        self.assertEqual(got,(w.CorpusQuery('píše','list'),w.CorpusQuery('píše','perom'),w.CorpusQuery('píše',None)))
        self.assertEqual(got[1].cql,'[word="píše"] []{0,3} [word="perom"]')
        self.assertEqual(got[2].cql,'[word="píše"]')

    def test_target_forms_excluded(self):
        self.assertEqual(w.search_patterns(sense('píšu list'),'píše',P),(w.CorpusQuery('píše','list'),w.CorpusQuery('píše',None)))

    def manifest_entry(self):
        entries=source_data.parse_manifest(json.loads(source_data.MANIFEST.read_text()))
        return next(e for e in entries if e.id=='ud-snk-dev')

    def test_treebank_provenance_from_manifest(self):
        entry=self.manifest_entry()
        got=w.treebank_provenance(entry,'2026-12-20')
        self.assertEqual(got.edition,'UD Slovak-SNK '+entry.version+' dev')
        self.assertIn(entry.licence,got.terms);self.assertIn(entry.provenance,got.terms)
        self.assertEqual(got.retrieved,'2026-12-20')

    def test_treebank_sentences(self):
        src=w.treebank_provenance(self.manifest_entry(),'2026-12-20')
        got=w.treebank_sentences(CONLLU,src,'písať')
        self.assertEqual([s.locator for s in got],['syn-1','syn-3'])
        self.assertEqual([s.text for s in got],['Mama píše list.','Deti písali a mama píše.'])
        for s in got:
            self.assertEqual((s.category,s.acquisition,s.edition,s.terms,s.retrieved,s.sense_id),
                             ('treebank','automated',src.edition,src.terms,'2026-12-20',None))

    def test_corpus_unavailable(self):
        # Case B: bonito.korpus.sk's robots.txt disallows the public query interface.
        calls=[]
        cache=w.WebCache(Path(self.tmp.name)/'web',lambda r,timeout=None:calls.append(r),lambda:0.0,lambda s:None)
        got=w.corpus_sentences(w.search_patterns(sense('písať list'),'píše',P),cache)
        self.assertIsInstance(got,w.Unavailable)
        self.assertIn('robots.txt',got.reason)
        self.assertEqual(calls,[])

    def test_collocates_nfd_excluded(self):
        word=unicodedata.normalize('NFD','písal');self.assertNotEqual(word,'písal')
        got=w.search_patterns(sense(word+' list'),'píše',P)
        self.assertEqual(tuple((q.spelling,q.collocate) for q in got),(('píše','list'),('píše',None)))

    def test_collocates_nfd_kept_whole(self):
        word=unicodedata.normalize('NFD','úlohu');self.assertNotEqual(word,'úlohu')
        first=w.search_patterns(sense('písať '+word),'píše',P)[0]
        self.assertEqual(first.collocate,word)
        self.assertIn('[word="'+word,first.cql)

if __name__=='__main__':unittest.main()
