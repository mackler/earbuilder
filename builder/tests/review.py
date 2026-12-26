"""Exercise checkpoint order, review identity, rejected revision and immutable repairs."""
import json,subprocess,tempfile,unittest
from pathlib import Path
from regressions import fixture,ROOT
class Review(unittest.TestCase):
    def test_revision_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            def run(*args,ok=True):
                p=subprocess.run([str(ROOT/'vocab'),'--home',tmp,*map(str,args)],capture_output=True,text=True)
                self.assertEqual(p.returncode==0,ok,(args,p.stderr))
                return json.loads(p.stdout) if ok else None
            def file(name,x):
                dest=path/name;dest.write_text(json.dumps(x,ensure_ascii=False));return dest
            p,r,s=fixture()
            req=run('request',r['lemma'],r['form'],r['sense'],r['pos'],r['features']);p['request']=req['id']
            src=s['sources']['src']
            p['families'][0]['source']=run('import','dictionary',src['edition'],src['locator'],src['text'],src['usage'])
            ctrl=p['controls'][0]['exercise'];ctrl['answer']='ruku'
            bad=run('submit',file('bad.json',p));self.assertEqual(bad['status'],'invalid')
            run('freeze',bad['id'],ok=False)
            ctrl['answer']='Nie.';rev=run('submit',file('good.json',p));self.assertEqual(rev['previous'],bad['id'])
            ids=run('freeze',rev['id'])
            run('reveal',rev['id'],'reviewer',ok=False)
            replies=file('answers.json',{i:'uncertain' for i in ids})
            run('answers',rev['id'],'g',replies,ok=False)
            run('answers',rev['id'],'reviewer',replies)
            run('reveal',rev['id'],'reviewer')
            good={'verdict':'pass','reason':'Synthetic gate exercise'}
            j={'items':{i:good for i in ids},'group':good}
            self.assertEqual(run('judge',rev['id'],'reviewer','model',file('judge.json',j)),'reviewed')
            run('judge',rev['id'],'reviewer','model',path/'judge.json',ok=False)
            self.assertEqual(run('status')['revisions'][bad['id']],'invalid')
if __name__=='__main__':unittest.main()
