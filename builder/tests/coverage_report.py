"""Per-analysis coverage report. Paradigm literals are synthetic fixtures."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import form_coverage as fc
from paradigm import paradigm
from web_sources import Sense

ROWS=(('písať','píše','VKesc+'),('písať','písal','VLesam+'),('písať','písal','VLesai+'),
      ('písať','píšu','VKepc+'),('písať','nepíše','VKesc-'))
RELATED=(('písaný','písaný','GtmsS1x'),('píšuci','píšuci','GkmsS1x'))
P=paradigm('písať',ROWS,RELATED)
S1=Sense('manual:písať:1','1','to put words on paper',('písať list',),())
S2=Sense('manual:písať:2','2','to work as a writer',('písať romány',),())
EDITION='Slovník súčasného slovenského jazyka (synthetic)'
NOTE='Future tense is analytic (budem + infinitive) and has no one-word forms in the database.'

def rows(r,form=None,sense=None):
    return [x for x in r['rows'] if (form is None or x['form']==form) and (sense is None or x['sense']==sense)]

class CoverageReport(unittest.TestCase):
    def outcomes(self,extra=None):
        base={(S1.id,'píše'):fc.Admitted('písať · píše · 1','verbatim','dictionary',('short','authentic')),
              (S1.id,'písal'):fc.NotAdmitted('písať · písal · 1','modified','corpus',(),('assessor 1: the key is wrong',)),
              (S1.id,'píšu'):fc.Uncovered('no published or modifiable sentence')}
        base.update(extra or {});return base

    def test_admitted_row(self):
        got=rows(fc.report(P,(S1,),self.outcomes(),EDITION),'píše')
        self.assertEqual(len(got),1)
        self.assertEqual({k:got[0][k] for k in ('sense','tag','status','reason','plan','sharedWith','basis','category','admittedLevels')},
            dict(sense=S1.id,tag='VKesc+',status='admitted',reason='',plan='písať · píše · 1',sharedWith=[],
                 basis='verbatim',category='dictionary',admittedLevels=['short','authentic']))

    def test_shared_tags(self):
        got=rows(fc.report(P,(S1,),self.outcomes(),EDITION),'písal')
        self.assertEqual(sorted(x['tag'] for x in got),['VLesai+','VLesam+'])
        for x in got:
            self.assertEqual(x['sharedWith'],[t for t in ('VLesai+','VLesam+') if t!=x['tag']])
            self.assertEqual((x['status'],x['reason']),('not-admitted','assessor 1: the key is wrong'))

    def test_uncovered_reason(self):
        got=rows(fc.report(P,(S1,),self.outcomes(),EDITION),'píšu')
        self.assertEqual(len(got),1)
        self.assertEqual((got[0]['status'],got[0]['reason'],got[0]['basis'],got[0]['category'],got[0]['plan']),
                         ('uncovered','no published or modifiable sentence',None,None,None))

    def test_not_attempted(self):
        outcomes=self.outcomes();del outcomes[(S1.id,'píšu')]
        got=rows(fc.report(P,(S1,),outcomes,EDITION),'píšu')
        self.assertEqual([(x['status'],x['reason']) for x in got],[('uncovered','not attempted')])

    def test_two_meanings(self):
        r=fc.report(P,(S1,S2),self.outcomes(),EDITION)
        self.assertEqual(len(r['rows']),8)
        self.assertEqual(len(rows(r,sense=S2.id)),4)
        self.assertTrue(all(x['status']=='uncovered' for x in rows(r,sense=S2.id)))
        self.assertEqual(r['senses'],[dict(id=S1.id,number='1',gloss=S1.gloss),dict(id=S2.id,number='2',gloss=S2.gloss)])

    def test_out_of_scope(self):
        r=fc.report(P,(S1,S2),self.outcomes(),EDITION)
        self.assertEqual([o['form'] for o in r['outOfScope']],['nepíše','písaný','píšuci'])
        self.assertEqual(r['outOfScope'][0],dict(form='nepíše',tag='VKesc-',headword='písať',
                                                 reason='negated form; outside the affirmative paradigm'))
        self.assertFalse([x for x in r['rows'] if x['form'] in ('nepíše','písaný','píšuci')])

    def test_notes(self):
        r=fc.report(P,(S1,),self.outcomes(),EDITION)
        self.assertEqual(r['notes'],[NOTE])
        self.assertEqual(r['edition'],EDITION)

    def test_single_line_reasons(self):
        r=fc.report(P,(S1,),self.outcomes({(S1.id,'píšu'):fc.Uncovered('first line\nsecond line')}),EDITION)
        self.assertEqual(len(rows(r,'píšu')),1)
        self.assertEqual(rows(r,'píšu')[0]['reason'],'first line second line')

    def test_provenance_of_unadmitted(self):
        r=fc.report(P,(S1,),self.outcomes({
            (S1.id,'píše'):fc.AwaitingReview('písať · píše · 1','modified','corpus',(),'assessment session limit reached'),
            (S1.id,'písal'):fc.NotAdmitted('písať · písal · 1','modified','treebank',('short',),('a\nb','c'))}),EDITION)
        self.assertEqual((len(rows(r,'píše')),len(rows(r,'písal'))),(1,2))
        pise=rows(r,'píše')[0];pisal=rows(r,'písal')[0]
        self.assertEqual((pise['status'],pise['basis'],pise['category'],pise['admittedLevels'],pise['reason']),
                         ('awaiting-review','modified','corpus',[],'assessment session limit reached'))
        self.assertEqual((pisal['status'],pisal['basis'],pisal['category'],pisal['admittedLevels'],pisal['reason']),
                         ('not-admitted','modified','treebank',['short'],'a b; c'))

if __name__=='__main__':unittest.main()
