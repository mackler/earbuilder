"""Submit a new revision that explicitly establishes both arrests."""
import json,subprocess,sys
from pathlib import Path
home,work=map(Path,sys.argv[1:])
app=[str(Path(__file__).resolve().parents[1]/'vocab'),'--home',str(home)]
def run(*args):return json.loads(subprocess.check_output([*app,*map(str,args)],text=True))
old=(work/'driver.revision').read_text()
assert run('status')['revisions'][old]=='needs-repair'
proposal=json.loads((work/'driver.json').read_text())
for pair in proposal['families'][0]['pairs']:
    for role in ('original','variant'):
        pair[role]['statement']='Policajti oboch mužov zatkli, pretože ich prichytili opitých za volantom.'
path=work/'driver-repaired.json';path.write_text(json.dumps(proposal,ensure_ascii=False,indent=2))
rev=run('submit',path);assert rev['status']=='draft'
run('freeze',rev['id']);run('blind',rev['id'],work/'driver-repaired-blind')
(work/'driver-repaired.revision').write_text(rev['id']);print(rev['id'])
