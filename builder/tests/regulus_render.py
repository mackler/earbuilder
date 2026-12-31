"""Regulus rendering of new plans through a fake synthesiser. Texts are synthetic."""
import json,os,subprocess,sys,tempfile,unittest
from math import log10
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE.parent/'scaffold'))
import agents
import scaffold.regulus_render as rr
from voice_levels import decode,speech_level

FAKE=HERE/'fixtures'/'fake_regulus.py'
MULTI='Chcem písať list.'
ONE='písať'

def plan(name,*texts):
    return dict(name=name,steps=[dict(text=t,contrast=t) for t in texts],groups=[])

class RegulusRender(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();root=Path(self.tmp.name)
        self.out=root/'staging';self.cache=root/'cache';self.log=root/'regulus.log'
        (self.out/'media').mkdir(parents=True)
        self.env=dict(os.environ)
        os.environ.update(VOCAB_REGULUS_SYNTH=str(FAKE),FAKE_REGULUS_LOG=str(self.log))
        for k in ('FAKE_REGULUS_SILENT','FAKE_REGULUS_SILENT_AFTER'):os.environ.pop(k,None)
    def tearDown(self):
        os.environ.clear();os.environ.update(self.env);self.tmp.cleanup()
    def lili(self,*texts):
        speeds={s:dict(assets={}) for s in ('normal','slow','careful')}
        for i,text in enumerate(texts):
            for speed in speeds:
                name='lili-%d-%s.mp3'%(i,speed)
                subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','lavfi','-i','sine=f=440:d=1',
                                '-ar','24000','-ac','1',str(self.out/'media'/name)],check=True)
                speeds[speed]['assets'][text]=name
        return dict(assets=speeds['normal']['assets'],speeds=speeds)
    def lines(self):
        return [json.loads(l) for l in self.log.read_text().splitlines()] if self.log.exists() else []
    def render(self,plans,lili,budget=agents.UNLIMITED):
        return rr.render(plans,self.out,lili,self.cache,budget=budget)

    def test_independent_speeds(self):
        lili=self.lili(MULTI,ONE)
        got=self.render([plan('p1',ONE,MULTI)],lili)
        self.assertEqual(got['paths'],['p1'])
        self.assertEqual(sorted(l['mode'] for l in self.lines() if l['text']==MULTI),['normal','slow','words'])
        self.assertEqual(sorted(l['mode'] for l in self.lines() if l['text']==ONE),['normal','slow'])
        speeds=got['speeds']
        self.assertEqual(len({speeds[s]['assets'][MULTI] for s in ('normal','slow','careful')}),3)
        self.assertEqual(speeds['careful']['assets'][ONE],speeds['slow']['assets'][ONE])
        for speed in ('normal','slow','careful'):
            for text in (ONE,MULTI):
                file=speeds[speed]['assets'][text]
                self.assertTrue(file.startswith('regulus/'),file)
                path=self.out/'media'/file
                self.assertTrue(path.is_file(),path)
                ref=self.out/'media'/lili['speeds'][speed]['assets'][text]
                self.assertLess(abs(20*log10(speech_level(decode(path))/speech_level(decode(ref)))),1.0)

    def test_rerun_synthesises_nothing(self):
        lili=self.lili(MULTI)
        first=self.render([plan('p1',MULTI)],lili);count=len(self.lines())
        self.assertEqual(count,3)
        second=self.render([plan('p1',MULTI)],lili)
        self.assertEqual(len(self.lines()),count)
        self.assertEqual(second,first)

    def test_repeated_texts(self):
        lili=self.lili(MULTI)
        self.render([plan('p%d'%i,MULTI) for i in range(200)],lili)
        self.assertEqual(len(self.lines()),3)

    def test_long_text(self):
        text=('Chcem písať dlhý list mame. '*15)[:400]
        lili=self.lili(text)
        got=self.render([plan('p1',text)],lili)
        self.assertIn(text,got['speeds']['careful']['assets'])

    def test_silent_synthesis(self):
        os.environ['FAKE_REGULUS_SILENT']='1'
        lili=self.lili(MULTI)
        try:
            got=self.render([plan('p1',MULTI)],lili)
        except rr.RenderError as error:
            got=error
        self.assertIsInstance(got,rr.RenderError)
        self.assertEqual((got.text,got.mode),(MULTI,'normal'))

    def test_budget_defers(self):
        texts=('Chcem písať list.','Chcem písať báseň.','Chcem písať román.')
        lili=self.lili(*texts)
        ticks=iter(range(1000))
        budget=agents.RequestBudget(3,0,lambda:next(ticks))
        got=self.render([plan('p1',*texts)],lili,budget)
        self.assertIsInstance(got,rr.Deferred,got)
        self.assertEqual(len(got.done),1)
        self.assertEqual(len(got.remaining),2)
        rest=self.render([plan('p1',*texts)],lili)
        self.assertEqual(set(rest['speeds']['normal']['assets']),set(texts))
        self.assertEqual(len(self.lines()),9)

    def test_default_model_directory(self):
        with tempfile.TemporaryDirectory() as data:
            self.assertEqual(rr.model_dir({'EARBUILDER_DATA':data}),Path(data)/'regulus')

if __name__=='__main__':unittest.main()
