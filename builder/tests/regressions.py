"""Run historical and group-level regression cases against the real typed boundary."""
import sys,json,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from interchange import assess
HISTORY=json.loads((ROOT.parent/'examples/invalid/known-failures.json').read_text())
def item(i,s,q,a):
    return dict(id=i,statement=s,question=q,answer=a,alternatives=[],picture='',mentions=[])
def fixture():
    a=item('first','Boris ukázal dlaň, kým Milan ukázal plece.','Kto ukázal ruku?','Boris.')
    b=dict(a,id='second',question='Kto ukázal rameno?',answer='Milan.')
    mentions=[dict(mention=x,answer=x+'.') for x in ['Boris','Milan']]
    a['mentions']=b['mentions']=mentions
    return (dict(version='1',request='request',generator='g',strategy='S1',competence='Lexical',justification='',
            families=[dict(source='src',placement='Question',alternative='rameno',distinction='hand vs shoulder',derivation='verbatim',modality='Audio',pairs=[dict(original=a,variant=b,axes=[])])],
            controls=[dict(exercise=item('ctrl','V chodbe niekto čaká.','Je chodba prázdna?','Nie.'),purpose='defeat yes')]),
            dict(lemma='ruka',form='ruku',pos='NOUN',features='SSfs4',sense='hand',inventory=['ruka','ruku']),
            dict(pictures={},sources={'src':dict(edition='Synthetic test fixture',locator='regression',text=a['question'],usage='test only')}))
class Gates(unittest.TestCase):
    def test_group_predictions(self):
        p,r,s=fixture();v=assess(p,r,s)
        self.assertFalse(v['errors'])
        self.assertEqual(v['shortcut_status']['first-mention'],'counterexample')
        self.assertEqual(v['probes']['first-mention']['Wrong'][0]['item'],'second')
        self.assertIn('Abstained',v['probes']['first-mention'])
        self.assertEqual(v['shortcut_status']['fixed-question'],'consistent on group')
    def test_historical_invariant(self):
        p,r,s=fixture()
        historic=next(x for x in HISTORY if x['id']=='I-03')
        pair=p['families'][0]['pairs'][0]
        for target,x in zip(('original','variant'),historic['variants']):
            pair[target]['answer']=x['answer']
        self.assertIn('AC-08',[k for k,_ in assess(p,r,s)['errors']])
    def test_derivation_and_competence(self):
        p,r,s=fixture();p['strategy']='S6'
        p['families'][0]['pairs'][0]['variant']['question']='Kto ukázal nové rameno?'
        s['sources']['src']['text']='Ktorá kniha?'
        errors={k for k,_ in assess(p,r,s)['errors']}
        self.assertTrue({'source','competence','AC-07'}<=errors)
    def test_missing_cells_echo_and_visual_contract(self):
        p,r,s=fixture();f=p['families'][0];a=f['pairs'][0]
        a['axes']=[dict(axis='order',value='0'),dict(axis='name',value='0')]
        b=copy.deepcopy(a);b['axes']=[dict(axis='order',value='1'),dict(axis='name',value='1')]
        for k in ('original','variant'):b[k]['id']+='2'
        b['original']['statement']+=' Ukázal ruku.'
        f['pairs'].append(b);f['modality']='Complementary'
        v=assess(p,r,s);self.assertIn('modality',[k for k,_ in v['errors']])
        self.assertTrue({'F03','F01'}<={k for k,_ in v['review']})
    def test_known_adjective_disagreement(self):
        from sources import check_agreement
        p,r,_=fixture();r.update(pos='ADJ',features='AAfp1x');p['families'][0]['alternative']='dobrú'
        inventories={'dobrý':{'forms':{'dobrú':['AAfs4x']}}}
        self.assertTrue(check_agreement(p,r,inventories))
        self.assertEqual(check_agreement(p,r,{}),[])
    def test_picture_side_channel(self):
        p,r,s=fixture();p['controls'][0]['exercise']['picture']='v001.png'
        with self.assertRaisesRegex(ValueError,'Unknown imported picture'):assess(p,r,s)
if __name__=='__main__':unittest.main()
