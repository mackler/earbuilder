"""Local data adapters and bounded evaluator. Run from experiments/lexical."""
from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
import json, gzip, lzma, re, subprocess, time
START=time.monotonic()
OUT=Path("evidence")
OUT.mkdir(exist_ok=True)
def save(name,x):
    (OUT/(name+".json")).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def rank(s): return sha256(("4178/"+s).encode()).hexdigest()
def corpus(path):
    for b in Path(path).read_text().strip().split("\n\n"):
        meta=dict(l[2:].split(" = ",1) for l in b.splitlines() if l.startswith("# ") and " = " in l)
        yield meta["sent_id"],meta["text"],[l.split("\t") for l in b.splitlines() if not l.startswith("#")]
def doc(id): return ":".join(id.split(":")[:-1])
paths={s:Path("/tmp/vocab-ud215"+("-"+s if s!="dev" else "")+".conllu") for s in ("dev","test","train")}
old=json.loads(Path("../unseen/run/train/scope.json").read_text())["prior_targets"]
earlier=json.loads(Path("../unseen/run/train/attempts.json").read_text())
excluded=set(old)|{r["lemma"] for r in earlier if "mutation" in r}|{"požičať","darovať"}
# More-specific strata take priority when headwords have multiple POS.
upos={"quantifier":{"DET","NUM","PRON"},"pron":{"PRON","DET"},"prep":{"ADP"},"adv":{"ADV"},
      "adj":{"ADJ"},"noun":{"NOUN"},"verb":{"VERB"}}
def topical(s):
    return set(s.get("topics",[]))|set(s.get("tags",[]))
def quant(s):
    return "quantifier" in topical(s) or any("quantifier" in str(c.get("name","") if isinstance(c,dict) else c).lower() for c in s.get("categories",[]))
def semantics(pos,gloss,topics):
    g=re.sub(r"^to ","",gloss.lower()).split(";")[0].split(",")[0].strip()
    if pos=="noun":
        if topics & {"zoology","mammals","ornithology","entomology","birds","fish"}: return "Kind","First"
        if topics & {"botany","plants","trees"}: return "Kind","Second"
    if pos in ("prep","adv","adj"):
        for dim,a,b in [("Direction",{"up","upward","upwards"},{"down","downward","downwards"}),
                        ("Temporal",{"before","earlier","beforehand"},{"after","later","afterwards"})]:
            if g in a|b: return dim,("First" if g in a else "Second")
    if pos=="verb":
        if g in {"buy","purchase","acquire","receive as a gift"}: return "Possession","First"
        if g in {"sell","donate","give away"}: return "Possession","Second"
    return None
senses=defaultdict(list); evidence=defaultdict(list)
for line in open("/tmp/vocab-kaikki.jsonl"):
    r=json.loads(line); w=r["word"]; pos=r["pos"]
    if r.get("lang_code")!="sk" or not w.isalpha() or w in excluded: continue
    for s in r.get("senses",[]):
        if s.get("form_of") or "form-of" in s.get("tags",[]) or not s.get("glosses"): continue
        group="quantifier" if pos in ("det","num","pron") and quant(s) else pos
        if group not in upos: continue
        ident=s.get("id",s["glosses"][0])
        senses[group,w].append(ident)
        for gloss in s["glosses"]:
            sem=semantics(group,gloss,topical(s))
            if sem: evidence[group,w].append((*sem,ident))
frame={}; used=set()
for g in upos:
    words={w for group,w in senses if group==g}-used
    used.update(words); frame[g]=sorted(words,key=lambda w:rank(g+"/"+w))
primary=[(g,w) for g in upos for w in frame[g][:6]]
save("sample",dict(seed=4178,frame_sizes={g:len(v) for g,v in frame.items()},draw=primary))
# Princeton noun lexical file identifiers: 05 animal, 20 plant.
wn_count=Counter()
for l in gzip.open("/tmp/vocab-skwn.gz","rt"):
    left,sep,right=l.partition("␞")
    f=left.strip().split("\t"); syn=right.split("|")[0].split()
    if not sep or len(f)<3 or len(syn)<3 or f[1]!="n" or syn[1] not in ("05","20"): continue
    for literal in f[2].split(";"):
        word=literal.strip().strip("+").strip()
        if not word.isalpha(): continue
        evidence["noun",word].append(("Kind","First" if syn[1]=="05" else "Second","skwn:"+syn[0]))
        wn_count[syn[1]]+=1

audit={}; hits=defaultdict(list); devfreq=Counter(); devpairs=Counter()
blocked={doc(i) for i,_,_ in corpus(paths["dev"])}|{doc(a["locator"]) for a in earlier}
for split,path in paths.items():
    by_prefix=defaultdict(Counter); totals=Counter()
    for id,s,rows in corpus(path):
        tokens=[r for r in rows if r[0].isdigit()]
        finite=[r for r in rows if "VerbForm=Fin" in r[5]]
        root=[r for r in finite if r[3]=="VERB" and r[7]=="root"]
        filters={"sentences":True,"finite lexical root":bool(root),"single finite":bool(root) and len(finite)==1}
        eligible=root and len(finite)==1 and root[0][2] not in old
        for label,needle in [("prior exclusions",None),("indicative","Mood=Ind"),("singular","Number=Sing"),("person 1/2","P12")]:
            if eligible and needle:
                eligible=any(x in root[0][5] for x in ("Person=1","Person=2")) if needle=="P12" else needle in root[0][5]
            filters[label]=bool(eligible)
        for k,b in filters.items():
            totals[k]+=int(b); by_prefix[id.split(":")[0]][k]+=int(b)
        if split=="dev":
            devfreq.update(r[2] for r in tokens)
            devpairs.update((a[2],b[2]) for a,b in zip(tokens,tokens[1:]))
        elif doc(id) not in blocked:
            totals["retained sentences"]+=1
            for n,r in enumerate(tokens):
                hits[r[2],r[3]].append((id,s,tokens,n))
    audit[split]=dict(total=totals,source_prefix=by_prefix)
save("partition-audit",audit)
def contexts(g,w): return [h for pos in sorted(upos[g]) for h in hits.get((w,pos),[])]
def poles(g,w):
    return {(d,p) for d,p,_ in evidence[g,w]}
eligible_by=defaultdict(set)
for g,w in list(evidence):
    for dim,pol in poles(g,w): eligible_by[g,dim,pol].add(w)
def options(g,w):
    return [(d,p,v) for d,p in sorted(poles(g,w)) for v in sorted(eligible_by[g,d,"Second" if p=="First" else "First"],key=rank) if v!=w]
def opportunity(g,w): return contexts(g,w) and options(g,w)
diagnostic=[]
for dim in ("Kind","Direction","Temporal","Possession"):
    pilot="ordered" if dim in ("Direction","Temporal") else dim
    if any(d==pilot for d,_,_ in diagnostic): continue
    dims={"Direction","Temporal"} if pilot=="ordered" else {dim}
    if any(any(t in dims for t,_ in poles(g,w)) and opportunity(g,w) for g,w in primary): continue
    pool=[]
    for g in upos:
        for w in frame[g]:
            if (g,w) not in primary and any(t in dims for t,_ in poles(g,w)) and opportunity(g,w):
                pool.append((g,w))
    diagnostic.extend((pilot,g,w) for g,w in sorted(pool,key=lambda pair:rank("/".join(pair)))[:2])
save("diagnostic-draw",diagnostic)
targets=[("primary",g,w) for g,w in primary]+[("enriched",g,w) for _,g,w in diagnostic]
needed={w for _,g,w in targets}|{v for _,g,w in targets for _,_,v in options(g,w)}
encoded={w.encode() for w in needed}
forms=defaultdict(lambda:defaultdict(set))
with lzma.open("/tmp/vocab-ma.xz","rb") as data:
    for line in data:
        if line.partition(b"\t")[0] in encoded:
            w,f,t=line.decode().rstrip().split("\t"); forms[w][t].add(f)
save("target-spellings",{w:sorted(set().union(*forms[w].values())) for _,g,w in targets})
def offset(s,rows,n):
    end=0
    for r in rows[:n+1]:
        i=s.find(r[1],end)
        if i<0 or s[end:i].strip(): return None
        end=i+len(r[1])
    return i
def safe_verb(rows,r):
    return r[3]=="VERB" and r[7]=="root" and "VerbForm=Fin" in r[5] and "Number=Sing" in r[5] and any(x in r[5] for x in ("Person=1","Person=2")) and not any(v[7].startswith("nsubj") or (v!=r and any(x in v[5] for x in ("Person=1","Person=2","VerbForm=Fin"))) for v in rows)
def apply(dim,p,s,i,src,dst):
    return subprocess.check_output(["/tmp/lexical-apply",dim,p,s,str(i),src,dst],text=True).splitlines()
ledger=[]; trials=[]; families=[]; squares=[]
for population,g,w in targets:
    candidates=options(g,w)
    pool=contexts(g,w)
    for arm in ("source-first","contrast-first"):
        ordered=pool if arm=="source-first" else sorted(pool,key=lambda h:(
            not safe_verb(h[2],h[2][h[3]]),not h[1].endswith("."),len(h[2])))
        row=dict(population=population,pos=g,word=w,arm=arm,senses=senses[g,w],relations=evidence[g,w],
                 discovered_alternatives=len(set(v for _,_,v in candidates)),retrieved=len(pool), retrieved_sentences=sorted({h[0] for h in pool}),
                 selected=[h[0] for h in ordered[:2]] if candidates or arm=="source-first" else [])
        ledger.append(row)
        for id,s,rs,n in ordered[:2]:
            r=rs[n]; src=r[1]; tag=r[4]; i=offset(s,rs,n)
            if not candidates: break
            opts=sorted(candidates,key=lambda c:(not bool(forms[c[2]].get(tag)),rank(c[2])))
            for dim,pol,v in opts[:2]:
                a=dict(arm=arm,population=population,word=w,pos=g,dimension=dim,pole=pol,alternative=v,locator=id,
                       token=r[0],sentence=s,source_form=src,tag=tag,features=r[5],offset=i,
                       senses=evidence[g,w],alternative_evidence=evidence[g,v])
                trials.append(a)
                acceptable=forms[v].get(tag,set())
                if src.lower() not in forms[w].get(tag,set()) or len(acceptable)!=1 or i is None:
                    a["status"]="unsupported surface/tag mapping"; continue
                alt=next(iter(acceptable))
                if src[0].isupper(): alt=alt.capitalize()
                if alt.casefold()==src.casefold() or not alt.isalpha():
                    a["status"]="syncretic or multiword"; continue
                m,q,a0,a1=apply(dim,pol,s,i,src,alt)
                a.update(status="compatible tag and literal substitution",mutated=m,alternative_form=alt)
                lemmas={t[2] for k,t in enumerate(rs) if k!=n}
                if w in lemmas or not s.endswith(".") or len(poles(g,w))!=1 or len(poles(g,v))!=1:
                    a["status"]="placement, sentence type or inconsistent sense class"; continue
                family=dict(a,question=q,answers=[a0,a1],independent="pending")
                families.append(family)
                if dim!="Possession" or not safe_verb(rs,r) or len(squares)>=4: continue
                swap=subprocess.run(["/tmp/lexical-apply","person",tag],capture_output=True,text=True)
                if swap.returncode: continue
                other=swap.stdout.strip()
                if any(len(forms[l].get(other,set()))!=1 for l in (w,v)): continue
                cells=[]
                for l,f,lexical_answer in [(w,src,a0),(v,alt,a1)]:
                    f2=next(iter(forms[l][other]))
                    if src[0].isupper(): f2=f2.capitalize()
                    for form,person in [(f,r[5].split("Person=")[1][0]),(f2,"2" if "Person=1" in r[5] else "1")]:
                        cells.append(dict(statement=s[:i]+form+s[i+len(src):],lexical=lexical_answer,person=person,form=form))
                if len({c["statement"] for c in cells})==4 and not any(b["locator"]==id and b["alternative"]==v for b in squares):
                    squares.append(dict(locator=id,word=w,alternative=v,question="Kto koná a ako sa mení vlastníctvo predmetu?",cells=cells))
save("targets",ledger); save("attempts",trials); save("candidates",families); save("combined",squares)
save("run",dict(elapsed_seconds=time.monotonic()-START,wordnet_literals=wn_count,source_hashes={str(p):sha256(p.read_bytes()).hexdigest() for p in [*paths.values(),Path("/tmp/vocab-kaikki.jsonl"),Path("/tmp/vocab-skwn.gz"),Path("/tmp/vocab-ma.xz")]}))
