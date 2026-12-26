"""Versioned proposal boundary. Describe, validate, and translate the same contract."""
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
TEXT = {"type": "string", "minLength": 1}
OPTIONAL_TEXT = {"type": "string"}
def array(items):
    return {"type": "array", "items": items}
def obj(**fields):
    return {"type":"object","required":list(fields),"properties":fields,"additionalProperties":False}
def enum(*values):
    return {"type":"string","enum":values}

EXERCISE = obj(id=TEXT,statement=TEXT,question=TEXT,answer=TEXT,alternatives=array(TEXT),
               picture=OPTIONAL_TEXT,mentions=array(obj(mention=TEXT,answer=TEXT)))
PAIR = obj(original=EXERCISE,variant=EXERCISE,axes=array(obj(axis=TEXT,value=TEXT)))
FAMILY = obj(source=TEXT,placement=enum("Statement","Question"),alternative=TEXT,
             distinction=TEXT,derivation=TEXT,modality=enum("Audio","Picture","Complementary"),pairs=array(PAIR))
SCHEMA=obj(version=enum("1"),request=TEXT,generator=TEXT,strategy=enum(*[f"S{i}" for i in range(1,9)]),
           competence=enum("Lexical","Grammar","Joint"),justification=OPTIONAL_TEXT,
           families=array(FAMILY),controls=array(obj(exercise=EXERCISE,purpose=TEXT)))
def check(value,schema,path="$"):
    kind=schema["type"]
    if kind=="object":
        if not isinstance(value,dict) or set(value)!=set(schema["required"]):
            raise ValueError(f"{path} expects fields {', '.join(schema['required'])}")
        for k,child in schema["properties"].items():
            check(value[k],child,f"{path}.{k}")
    elif kind=="array":
        if not isinstance(value,list):
            raise ValueError(f"{path} must be an array")
        for i,x in enumerate(value):
            check(x,schema["items"],f"{path}[{i}]")
    elif not isinstance(value,str) or len(value.strip())<schema.get("minLength",0) or any(ord(c)<32 for c in value):
        raise ValueError(f"{path} must contain single-line text")
    elif "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path} must be one of {schema['enum']}")

def exercises(proposal):
    for family in proposal['families']:
        for pair in family['pairs']:
            yield pair['original']
            yield pair['variant']
    for control in proposal['controls']:
        yield control['exercise']

def run_core(value,*args):
    executable=os.environ.get("VOCAB_CORE")
    cmd=[executable] if executable else ['runghc',f'-i{ROOT}',f'-i{ROOT.parent}/experiments/slice',str(ROOT/'Main.hs')]
    result=subprocess.run(cmd+list(args),input=value,text=True,capture_output=True)
    if result.returncode:
        raise ValueError("Haskell validation failed: "+result.stderr.strip())
    return result.stdout

def assess(proposal,request,state):
    check(proposal,SCHEMA)
    def quote(s):return json.dumps(s,ensure_ascii=False)
    def seq(xs):return '['+','.join(xs)+']'
    def node(name,*fields):return '('+' '.join([name,*fields])+')'
    def strings(xs):return seq(map(quote,xs))
    def pairs(xs,a,b):return seq('('+quote(x[a])+','+quote(x[b])+')' for x in xs)
    def exercise(e):
        if e['picture'] and e['picture'] not in state['pictures']:
            raise ValueError("Unknown imported picture ID "+e['picture'])
        return node('Exercise',*[quote(e[k]) for k in ('id','statement','question','answer')],
                    strings(e['alternatives']),quote(e['picture']),pairs(e['mentions'],'mention','answer'))
    def family(f):
        if f['source'] not in state['sources']:raise ValueError("Unknown published source "+f['source'])
        s=state['sources'][f['source']]
        src=node('Source',*[quote(s[k]) for k in ('edition','locator','text','usage')])
        ps=seq(node('Pair',exercise(p['original']),exercise(p['variant']),pairs(p['axes'],'axis','value')) for p in f['pairs'])
        return node('Family',src,f['placement'],*[quote(f[k]) for k in ('alternative','distinction','derivation')],f['modality'],ps)
    target=node('Target',*[quote(request[k]) for k in ('lemma','form','sense','pos','features')],
                proposal['competence'],quote(proposal['justification']))
    group=node('Group',target,quote(proposal['strategy']),strings(request['inventory']),
               seq(map(family,proposal['families'])),seq(node('Control',exercise(c['exercise']),quote(c['purpose'])) for c in proposal['controls']))
    output=run_core(group)
    report={'errors':[],'review':[],'probes':{}}
    for line in output.splitlines():
        kind,*fields=line.split('\t')
        if kind=='probe':
            solver,item,outcome,prediction=fields
            report['probes'].setdefault(solver,{}).setdefault(outcome,[]).append(dict(item=item,prediction=prediction))
        else:report['errors' if kind=='error' else 'review'].append(fields)
    for solver,results in report['probes'].items():
        report.setdefault('shortcut_status',{})[solver]=('counterexample' if 'Wrong' in results else
               'consistent on group' if set(results)=={'Correct'} else 'partial or unresolved')
    from sources import check_agreement
    report['errors'].extend(check_agreement(proposal,request,state.get('inventories',{})))
    return report
