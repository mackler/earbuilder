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

    def test_each_new_text_admitted_by_its_own_check(self):
        import math,struct,threading,wave
        from unittest import mock
        texts=('Chcem písať list.','Chcem písať báseň.','Chcem písať román.','Chcem písať pieseň.')
        lili=self.lili(*texts)
        now=[0.0];lock=threading.Lock();work=Path(self.tmp.name)/'synth';work.mkdir()
        made=iter(range(10**6))
        def synth(text,mode):
            with lock:out=work/('%d.wav'%next(made))
            rate=24000
            samples=[int(0.3*32767*math.sin(2*math.pi*220*i/rate)) for i in range(rate*3//10)]
            with wave.open(str(out),'wb') as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
                w.writeframes(struct.pack('<%dh'%len(samples),*samples))
            with lock:now[0]+=1
            return out
        synth.parallel=True
        budget=agents.RequestBudget(10,0,lambda:now[0])
        with mock.patch.object(rr.os,'cpu_count',return_value=8):
            got=rr.render([plan('p1',*texts)],self.out,lili,self.cache,synth=synth,budget=budget)
        self.assertIsInstance(got,rr.Deferred,got)
        self.assertEqual(set(got.done),set(texts[:2]))
        self.assertEqual(set(got.remaining),set(texts[2:]))

    def open_descriptors(self):return len(os.listdir('/proc/self/fd'))

    def test_temporary_wav_descriptors_closed(self):
        from unittest import mock
        import regulus_preview
        work=Path(self.tmp.name)/'work';work.mkdir()
        before=self.open_descriptors()
        synth=rr.process_synth(str(FAKE),work)
        for i in range(20):synth('Chcem písať %d.'%i,'normal')
        self.assertEqual(self.open_descriptors(),before)
        def write(path,pcm,rate):Path(path).write_bytes(b'RIFF')
        with mock.patch.object(rr,'_engine',return_value=(object(),24000)),\
             mock.patch.object(regulus_preview,'synthesize_pcm',return_value=b'\0\0'*240),\
             mock.patch.object(regulus_preview,'write_wav',side_effect=write):
            model=rr.model_synth(Path(self.tmp.name),work)
            for i in range(20):model('Chcem písať %d.'%i,'normal')
        self.assertEqual(self.open_descriptors(),before)
        failing=Path(self.tmp.name)/'fail.sh';failing.write_text('#!/bin/sh\nexit 1\n');failing.chmod(0o755)
        bad=rr.process_synth(str(failing),work)
        for i in range(5):
            with self.assertRaises(subprocess.CalledProcessError):bad('Chcem.','normal')
        self.assertEqual(self.open_descriptors(),before)

    def test_large_input_bookkeeping(self):
        from unittest import mock
        texts=['Text číslo %d.'%i for i in range(20000)]
        cached=set(texts[::2])
        def placed(text,out,speeds,cache,synth):
            return {s:'regulus/%s.mp3'%s for s in ('normal','slow','careful')}
        lili=dict(assets={},speeds={s:dict(assets={}) for s in ('normal','slow','careful')})
        with mock.patch.object(rr,'collect',return_value=texts),\
             mock.patch.object(rr,'is_cached',side_effect=lambda t,speeds,cache:t in cached),\
             mock.patch.object(rr,'render_text',side_effect=placed):
            got=rr.render([plan('p1'),plan('p2')],self.out,lili,self.cache,synth=lambda t,m:None,budget=agents.UNLIMITED)
        for speed in ('normal','slow','careful'):
            self.assertEqual(set(got['speeds'][speed]['assets']),set(texts))
        self.assertEqual(got['paths'],['p1','p2'])

    def test_default_model_directory(self):
        with tempfile.TemporaryDirectory() as data:
            self.assertEqual(rr.model_dir({'EARBUILDER_DATA':data}),Path(data)/'regulus')

if __name__=='__main__':unittest.main()
