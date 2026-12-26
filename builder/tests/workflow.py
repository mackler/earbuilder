import subprocess,tempfile,json,unittest,sys
from pathlib import Path
APP=Path(__file__).resolve().parents[1]/'vocab'
class Workflow(unittest.TestCase):
    def test_unknown_inventory_and_abstention(self):
        with tempfile.TemporaryDirectory() as d:
            def run(*args):
                return json.loads(subprocess.check_output([str(APP),'--home',d,*args],text=True))
            req=run('request','neznámy','neznáme','unknown','ADJ','unknown')
            self.assertEqual(req['inventory'],{})
            run('stop',req['id'],'No suitable published construction')
            self.assertEqual(run('status')['requests'][req['id']]['stopped'],'No suitable published construction')
if __name__=='__main__':unittest.main()
