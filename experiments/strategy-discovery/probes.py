"""Controlled corruptions; labels name the introduced defect, not human acceptance."""
import copy,itertools,json,re,hashlib
from pathlib import Path
def read(name):return json.loads(Path(name+'.json').read_text())
def write(name,value):Path(name+'.json').write_text(json.dumps(value,ensure_ascii=False,indent=2))
families=read('keys')
leg=[r for r in families if r['family']=='leg' and r['variant']!='control']
driver=[r for r in families if r['family']=='driver' and r['variant']!='control']
def inspect(rows):
    flags=set()
    for i,r in enumerate(rows):
        for t in rows[i+1:]:
            if r['axes']!=t['axes'] or r['variant']==t['variant']:continue
            a=(r['s']+' '+r['q']).split(); b=(t['s']+' '+t['q']).split()
            if len(a)!=len(b) or sum(x!=y for x,y in zip(a,b))!=1:flags.add('edit')
            if r['a']==t['a']:flags.add('invariant key')
    if rows[0]['family']=='leg':
        for v in ['source','contrast']:
            indices=[]
            for r in rows:
                if r['variant']!=v:continue
                names=re.findall('Boris|Milan',r['s'])
                target='Boris' if 'Borisa' in r['a'] else 'Milan'
                indices.append(names.index(target))
            if len(set(indices))==1:flags.add('order')
    if any(re.search(r'/v[01]{3}\.png$',r['image'] or '') for r in rows):flags.add('metadata')
    return flags
fixtures=[]
def record(name,rows,defect):
    actual=sorted(inspect(rows))
    fixtures.append(dict(name=name,introduced=defect,detected=actual,rows=[r['id'] for r in rows],
                         snapshot=[(r['s'],r['q'],r['a'],r['image']) for r in rows]))
record('fully crossed anatomy',leg,None)
record('repeated fact order',[r for r in leg if r['axes']['order']==0],'order')
bad=copy.deepcopy(leg)
for r in bad:
    if r['variant']=='contrast':r['a']=next(t['a'] for t in leg if t['axes']==r['axes'] and t['variant']=='source')
record('copied answer',bad,'invariant key')
bad=copy.deepcopy(leg)
for r in bad:
    if r['variant']=='contrast':r['q']=r['q'].replace('urgentnú ','')
record('second changed token',bad,'edit')
record('filename leaks mapping',driver,'metadata')
opaque=copy.deepcopy(driver)
for r in opaque:r['image']=hashlib.sha256(Path(r['image']).read_bytes()).hexdigest()[:12]+'.png'
record('opaque filename',opaque,None)
bad=copy.deepcopy(leg)
for r in bad:r['s']=r['s'].replace('okamžite operovať','okamžite prepustiť')
record('operation no longer supported',bad,'unsupported premise')
write('defect-probes',fixtures)
assert len(leg)==8 and len(driver)==16
for rows in [leg,driver]:
    for a,b in itertools.combinations(rows,2):
        differing={k for k in a['axes'] if a['axes'][k]!=b['axes'][k]}
        if a['variant']!=b['variant']:differing.add('selector')
        if len(differing)==1:
            assert (a['a']!=b['a']) == bool(differing & {'selector','association'})
for r in fixtures:print(r['name'],r['detected'])
