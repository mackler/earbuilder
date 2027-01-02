"""Per-analysis coverage report. Paradigm literals are synthetic fixtures."""
import json,os,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE))
import agents
import assessment as a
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

    def test_unattested_row(self):
        self.assertEqual(fc.STATUS.get(fc.Unattested),'unattested')
        reason='no published sentence found for this meaning'
        got=rows(fc.report(P,(S1,),self.outcomes({(S1.id,'nepíše'):fc.Unattested(reason)}),EDITION),'nepíše')
        self.assertEqual([{k:x[k] for k in ('status','reason','plan','basis','category','admittedLevels')} for x in got],
                         [dict(status='unattested',reason=reason,plan=None,basis=None,category=None,admittedLevels=[])])

    def test_two_meanings(self):
        r=fc.report(P,(S1,S2),self.outcomes(),EDITION)
        self.assertEqual(len(r['rows']),10)
        self.assertEqual(len(rows(r,sense=S2.id)),5)
        self.assertTrue(all(x['status']=='uncovered' for x in rows(r,sense=S2.id)))
        self.assertEqual(r['senses'],[dict(id=S1.id,number='1',gloss=S1.gloss),dict(id=S2.id,number='2',gloss=S2.gloss)])

    def test_out_of_scope(self):
        r=fc.report(P,(S1,S2),self.outcomes(),EDITION)
        self.assertEqual([o['form'] for o in r['outOfScope']],['písaný','píšuci'])
        self.assertTrue([x for x in r['rows'] if x['form']=='nepíše'])
        self.assertFalse([x for x in r['rows'] if x['form'] in ('písaný','píšuci')])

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

def judged(verdict,reason):
    return dict(group=dict(verdict=verdict,reason=reason),items={'x1':dict(verdict=verdict,reason=reason)})
def complete(n,verdict,reason='fine'):
    j=judged(verdict,reason)
    return a.Assessment('aid',n,'complete',a.evaluation(j),'; '.join(a.judgment_reasons(j)),())
def abandoned(n,reason=None):
    return a.Assessment('aid',n,'abandoned',None,reason or 'assessor %d: the judgment does not judge exactly every id and the group'%n,())
def incomplete(n):
    return a.Assessment('aid',n,'incomplete',None,'assessor %d blind turn failed: exit 1'%n,())
def review(disposition,*assessments):
    return a.GroupReview('rid','aid',disposition,tuple(x.reason for x in assessments if x.reason),assessments,())
def plan(name='písať · písať · 1'):
    return {'name':name,'source':{'basis':{'kind':'modified','category':'treebank'}}}

class GroupStatusTest(unittest.TestCase):
    def test_reviewed_is_admitted(self):
        got=fc.group_status('short',review('reviewed',complete(1,'pass'),complete(2,'pass')))
        self.assertEqual(got,fc.GroupStatus('rid','short','admitted',()))
    def test_one_failure_is_not_admitted(self):
        got=fc.group_status('short',review('needs-repair',complete(1,'fail','the key is wrong')))
        self.assertEqual(got.status,'not-admitted')
        self.assertEqual(got.reasons,('assessor 1: group fail: the key is wrong; item fail: the key is wrong',))
    def test_three_abandoned_is_exhausted(self):
        got=fc.group_status('authentic',review('awaiting-review',abandoned(1),abandoned(2),abandoned(3)))
        self.assertEqual(got.status,'exhausted')
        self.assertEqual(len(got.reasons),3)
    def test_pass_and_two_abandoned_is_exhausted(self):
        got=fc.group_status('authentic',review('awaiting-review',complete(1,'pass'),abandoned(2,'timed out'),abandoned(3,'unparsable')))
        self.assertEqual(got.status,'exhausted')
        self.assertEqual(got.reasons,('assessor 1: pass','assessor 2: timed out','assessor 3: unparsable'))
    def test_two_abandoned_then_failing_third_is_exhausted(self):
        got=fc.group_status('short',review('needs-repair',abandoned(1),abandoned(2),complete(3,'fail','wrong key')))
        self.assertEqual(got.status,'exhausted')
        self.assertTrue(got.reasons[2].startswith('assessor 3: group fail: wrong key'),got.reasons)
    def test_incomplete_awaits_review(self):
        got=fc.group_status('short',review('awaiting-review',incomplete(1)))
        self.assertEqual(got.status,'awaiting-review')

class OutcomeOfTest(unittest.TestCase):
    STATUSES=(fc.GroupStatus('r1','short','admitted',()),
              fc.GroupStatus('r2','authentic','exhausted',('assessor 1: x','assessor 2: y','assessor 3: z')))
    def test_exhausted_outcome(self):
        got=fc.outcome_of(plan(),self.STATUSES)
        self.assertEqual(got,fc.Exhausted('písať · písať · 1','modified','treebank',('short',),
                                          ('authentic: assessor 1: x','authentic: assessor 2: y','authentic: assessor 3: z')))
    def test_precedence(self):
        g=lambda level,status,*r:fc.GroupStatus(level,level,status,r)
        self.assertIsInstance(fc.outcome_of(plan(),(g('short','not-admitted','a'),g('authentic','awaiting-review','b'))),fc.NotAdmitted)
        self.assertEqual(fc.outcome_of(plan(),(g('short','admitted'),g('authentic','awaiting-review','b'))),
                         fc.AwaitingReview('písať · písať · 1','modified','treebank',('short',),'authentic: b'))
        self.assertEqual(fc.outcome_of(plan(),(g('short','admitted'),g('authentic','admitted'))),
                         fc.Admitted('písať · písať · 1','modified','treebank',('short','authentic')))
    def test_report_row_of_exhausted(self):
        PI=paradigm('písať',(('písať','písať','VIe+'),),())
        r=fc.report(PI,(S1,),{(S1.id,'písať'):fc.outcome_of(plan(),self.STATUSES)},EDITION)
        self.assertEqual(len(r['rows']),1)
        x=r['rows'][0]
        self.assertEqual((x['status'],x['reason'],x['admittedLevels']),
                         ('exhausted','authentic: assessor 1: x; authentic: assessor 2: y; authentic: assessor 3: z',['short']))

class ExhaustionSurvivesRerun(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();root=Path(self.tmp.name)
        self.records=root/'records';self.cache=root/'cache';fixture=root/'fixture.json'
        self.env=dict(os.environ)
        fixture.write_text(json.dumps({'judgment píše':'not json at all'}))
        os.environ.update(VOCAB_CLAUDE=str(HERE/'fixtures/fake_claude.py'),FAKE_AGENT_LOG=str(root/'agent.log'),
                          FAKE_AGENT_FIXTURE=str(fixture))
        for k in ('FAKE_AGENT_EXIT','FAKE_AGENT_EXIT_PURPOSE','FAKE_AGENT_SESSION'):os.environ.pop(k,None)
    def tearDown(self):
        os.environ.clear();os.environ.update(self.env);self.tmp.cleanup()
    def test_rerun_stays_exhausted_without_requests(self):
        from draft_gates import pipeline,reply
        plan,errors=pipeline(reply())
        self.assertEqual(errors,())
        first=a.review_group(plan,0,self.records,self.cache)
        self.assertEqual(fc.group_status('short',first).status,'exhausted')
        second=a.review_group(plan,0,self.records,self.cache)
        self.assertEqual(fc.group_status('short',second).status,'exhausted')
        self.assertEqual(agents.ledger(second.calls)['total'],0)

class PlaceholderRow(unittest.TestCase):
    def test_equals_not_attempted_row(self):
        from paradigm import Unit
        tags=('VLesai+','VLescm+')
        self.assertEqual(fc.placeholder_row(S1.id,'písal','VLescm+',tags),
                         fc.row(S1,Unit('písal',tags),'VLescm+',fc.NOT_ATTEMPTED))
    def test_single_analysis(self):
        from paradigm import Unit
        self.assertEqual(fc.placeholder_row(S2.id,'písať','VIe+',('VIe+',)),
                         fc.row(S2,Unit('písať',('VIe+',)),'VIe+',fc.NOT_ATTEMPTED))

if __name__=='__main__':unittest.main()
