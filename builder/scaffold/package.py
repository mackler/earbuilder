"""Build a standalone progressive player from an agent-authored proposal."""
import hashlib,json,os,re,shutil,subprocess,tempfile,types
from pathlib import Path
from interchange import run_core,assess
from .synthesize import render
from .tasks import VISUAL_TASKS
HERE=Path(__file__).resolve().parent
def require(condition,msg):
    if not condition:raise ValueError(msg)
def texts(value):
    if isinstance(value,str):yield value
    elif isinstance(value,list):
        for part in value:yield from texts(part)
    elif isinstance(value,dict):
        for part in value.values():yield from texts(part)
def refs(p):
    return {f for row in p.get('visualSequences',{}).values() for f in row} | set(p.get('prepPictures',[])) | {f for row in p['pictures'] for f in row} | {x['image'] for g in p['groups'] for x in [*g['pairs'],g['control'],*g.get('otherControls',[])] if x['image']}
def item(i,s,q,a,image):
    return dict(id=i,statement=s,question=q,answer=a,image=image)
def validate(p):
    require(p['version']==1 and all(isinstance(s,str) and s.strip() and '\n' not in s for s in texts(p) if s!=''),'Invalid sequence version or text')
    for k in ('name','form','contrast','meaning','contrastMeaning'):
        require(isinstance(p[k],str) and p[k].strip(),f'Missing {k}')
    if 'vocabulary' in p:
        v=p['vocabulary']
        require(all(isinstance(v.get(k),str) and v[k].strip() for k in
                    ('lemma','sense','pos','form','tag','grammar','contrastLemma','contrastForm')), 'Incomplete vocabulary association')
        require((v['form'],v['contrastForm'],v['sense'])==(p['form'],p['contrast'],p['meaning']), 'Vocabulary association differs from trial')
    form=p['form'];pattern=r'(?<!\w)'+re.escape(form)+r'(?!\w)'
    steps=p['steps'];require(len(steps)>=2 and steps[0]['text']==form,'Start with the exact isolated form')
    require(steps[-1]['text']==p['source']['text'].strip(' “”.«»') or
            steps[-1]['text'].strip(' “”.«»')==p['source']['text'].strip(' “”.«»'),'Final expression must preserve published wording')
    for st in steps:
        require(all(isinstance(st.get(k),str) and st[k].strip() for k in ('meaning','contrastMeaning')),
                'Each expression and contrast needs a complete translation')
        require(st['derivation'].strip() and re.search(pattern,st['text']),'Missing exact form or derivation')
        require((st.get('alternative',p['contrast'])==p['contrast'] or bool(st.get('contrastChange'))) and re.sub(pattern,st.get('alternative',p['contrast']),st['text'],count=1)==st['contrast'],'Incorrect preparatory contrast')
    for number,(before,after) in enumerate(zip(steps,steps[1:]),start=2):
        for side in ('text','contrast'):
            growth=len(after[side].split())-len(before[side].split())
            require(0<=growth<=3,f'Step {number} ({side}) must be incremental: add at most three words in length')
    levels=[g['level'] for g in p['groups']]
    require(levels in (['short','authentic'],['short','authentic','transfer']),'Expected short, authentic, then optional transfer')
    def occurrence(source):return 'PublishedOccurrence '+json.dumps(source['edition']+' '+source['locator'],ensure_ascii=False)
    stages=['Preparation (Isolated '+json.dumps(steps[0]['text'],ensure_ascii=False)+')']
    stages.extend('Preparation (Expression '+json.dumps(step['text'],ensure_ascii=False)+')' for step in steps[1:-1])
    stages.append('Preparation (PublishedSpeech ('+occurrence(p['source'])+'))')
    visuals=['Still '+json.dumps(f) for f in sorted(refs(p))]
    visuals.extend('OrderedFrames '+json.dumps(frames) for frames in p.get('visualSequences',{}).values())
    run_core('['+','.join(visuals)+']','check-visuals')
    for g in p['groups']:
        src=g['source'];require(all(src[k].strip() for k in ('edition','locator','text')),'Missing source')
        require(g['level']=='transfer' or src==p['source'],'Unexpected training source')
        if g['level']=='transfer':
            require(src['text']!=p['source']['text'],'Transfer cannot repeat the prepared sentence')
            stages.append('TransferGroup ('+occurrence(src)+') "transfer"')
        else:stages.append('AssessmentGroup '+json.dumps(g['level']))
        require(len({x['context'] for x in g['pairs']})>=2,'Two different contexts required')
        require(len({(x['statement'],x['question'],x['image']) for x in g['pairs']})==len(g['pairs']),'Duplicated context')
        rows=[];pairs=[]
        for i,x in enumerate(g['pairs']):
            require(len(x['answers'])==2,'Expected both model answers')
            original=item(f'{i}a',x['statement'],x['question'],x['answers'][0],x['image'])
            variant=item(f'{i}b',x['variant'],x['question'],x['answers'][1],x['image'])
            rows.extend([original,variant])
            def exercise(e):
                return dict(id=e['id'],statement=e['statement'],question=e['question'],answer=e['answer'],
                            picture=e['image'],alternatives=[],mentions=[])
            pairs.append(dict(original=exercise(original),variant=exercise(variant),axes=[dict(axis='context',value=x['context'])]))
        c=g['control'];control=item('control',c['statement'],c['question'],c['answer'],c['image'])
        controls=[control]+[item('control'+str(i),x['statement'],x['question'],x['answer'],x['image'])
                            for i,x in enumerate(g.get('otherControls',[]),start=2)]
        modality='Picture' if any(x['image'] for x in rows) else 'Audio'
        family=dict(source='src',placement='Statement',alternative=p['contrast'],distinction=p['meaning'],
                    derivation=g['derivation'],modality=modality,pairs=pairs)
        proposal=dict(version='1',request='sequence',generator='sequence author',strategy='S2' if modality=='Picture' else 'S3',
            competence='Lexical',justification='',families=[family],controls=[dict(exercise=exercise(c),purpose='Test a fixed colour answer' if p['visual']=='coat' else g.get('controlPurpose','General unrelated control')) for c in controls])
        diagnostics=assess(proposal,dict(lemma=form,form=form,sense=p['meaning'],pos='lexical',features='as published',inventory=[form]),
            dict(pictures={f:True for f in refs(p)},sources={'src':dict(edition=src['edition'],locator=src['locator'],text=src['text'],usage=src['edition'])}))
        require(not diagnostics['errors'],str(diagnostics['errors']))
        for r in rows+controls:
            r['difficulty']=dict(statementWords=len(r['statement'].split()),questionWords=len(r['question'].split()),answerWords=len(r['answer'].split()),
                targetExpressionWords=len(p['steps'][-1]['text'].split()) if g['level']=='authentic' else None,
                estimated=g.get('estimates',{}), targetOffset=next((i for i,w in enumerate(re.findall(r'\w+',r['statement'])) if w in (form,p['contrast'])),None),visual=bool(r['image']))
        for r in rows+controls:
            filler=r in controls
            if p['visual']=='coat':
                r['grounding']=dict(task='property' if filler else 'successive-states',referent='coat colour' if filler else 'person and coat',
                                    panels='both',time='either endpoint' if filler else 'left before right',
                                    evidence='same garment colour across panels' if filler else 'change in who wears the coat')
            elif p['visual']=='layers':
                r['grounding']=dict(task='property' if filler else 'simultaneous-scenes',referent='two boards' if filler else 'dot relative to board',
                                    panels='both',time='simultaneous',evidence='board colour' if filler else 'dot above or below board')
            if 'grounding' in r:
                require(r['grounding']['task'] in VISUAL_TASKS and bool(r['image']),'Visual task requires a referenced scene')
            if filler:r['role']='targeted colour counterexample' if p['visual']=='coat' else g.get('controlPurpose','general filler')
        if p['visual']=='coat':
            require(len({c['answer'] for c in controls})==2,'Colour controls need both answers')
            expected_scenes={f for row in p['pictures'] for f in row}
            require({r['image'] for r in controls}==expected_scenes,'Cross coat colour with both actions')
            require({x['image'] for x in g['pairs']}==expected_scenes,'Cross lexical trials with both colours and actions')
            for c in controls:
                c['counterexample']=dict(strategy='Answer from direction alone',needed='Inspect the coat colour in either state',
                    evidence='Same movement occurs with opposite answers',alternatives=['Áno, je.'] if c['answer']=='Áno.' else ['Nie, nie je.'])
            for pair in g['pairs']:
                require(pair['image'] in {f for row in p['pictures'] for f in row},'Unknown dressing scene')
        g['items']=rows+controls;g['probes']=diagnostics['probes']
    run_core('LearningSequence ['+','.join(stages)+']','check-sequence')
def full_audio(plans,media,audio,pause):
    """Each item's complete exercise (statement, question, pause, answer), assembled once per distinct key."""
    from concurrent.futures import ThreadPoolExecutor
    assets=audio['assets'];names={}
    for plan in plans:
        for g in plan['groups']:
            for e in g['items']:
                key=tuple([assets[e[k]] for k in ('statement','question','answer')]+[pause])
                names.setdefault(key,hashlib.sha256(repr(key).encode()).hexdigest()[:24]+'.mp3');e['full']=names[key]
    def assemble(job):
        key,name=job;parts=key[:3]
        args=['ffmpeg','-nostdin','-v','error']
        for f in parts:args+=['-i',str(media/f)]
        filt=f'[0:a]apad=pad_dur=0.25[s];[1:a]apad=pad_dur={pause}[q];[s][q][2:a]concat=n=3:v=0:a=1[out]'
        subprocess.run(args+['-filter_complex',filt,'-map','[out]','-codec:a','libmp3lame','-q:a','4',str(media/name)],check=True)
    missing=[(key,name) for key,name in names.items() if not (media/name).exists()]
    with ThreadPoolExecutor(max_workers=min(8,os.cpu_count() or 1)) as workers:
        list(workers.map(assemble,missing))
def review_id(plan,group):
    material=[plan['form'],plan['contrast'],plan['meaning'],plan['contrastMeaning'],
              {k:group[k] for k in ('level','source','derivation','pairs','control')}]
    if group.get('direction'):material.append(group['direction'])
    if group.get('otherControls'):material.append(group['otherControls'])
    return hashlib.sha256(json.dumps(material,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def audible_steps(plan):
    """Every preparation sentence the learner hears: each step's text and, under Hear contrast, its contrast."""
    return [dict(text=st['text'],contrast=st['contrast']) for st in plan['steps']]
def assessment_id(plan,group):
    """Identity of what an assessor judges: more than the receipt key review_id covers."""
    material=[review_id(plan,group),group['controlPurpose'],plan['vocabulary'],plan['source'].get('basis'),
              [[st['text'],st['contrast']] for st in audible_steps(plan)]]
    return hashlib.sha256(json.dumps(material,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def receipt_admits(plan,group,record):
    """Whether a reviews.json receipt admits the group as it now stands; a legacy receipt has no assessmentId."""
    passed=bool(record.get('verdict')=='pass' and record.get('reviewer') and record.get('evidence'))
    return passed and ('assessmentId' not in record or record['assessmentId']==assessment_id(plan,group))
def published_player_plan(plan):
    """Retire the pilot's visually ungrounded groups; retain their source listening."""
    practice=plan.get('picturePractice')
    if practice is None:
        return plan
    require(len(practice['phrases'])==len(practice['labels'])==2, 'Picture practice needs two named alternatives')
    require(all(len(set(row))==len(row)==2 and set(row)<=refs(plan) for row in practice['images']),
            'Picture practice requires two distinct registered images per choice')
    trials = [dict(phrase=text, question=practice['question'], images=row, labels=practice['labels'], key=key)
              for row in practice['images'] for key,text in enumerate(practice['phrases'])]
    additional = [g['source'] for g in plan['groups'] if g['level']=='transfer']
    return dict(plan, groups=[], matching=trials, additionalListening=additional)

STALE_RECEIPT_REASON='the review receipt no longer matches the material; two new assessments are needed'
def reconciled_row(row,plan):
    """row as the receipts behind plan's reviewed flags now admit it, as form_coverage.outcome_of would write it:
    admitted only when the plan has groups and all are reviewed; an admitted row otherwise awaits review with
    STALE_RECEIPT_REASON; any other row keeps its status and reason. admittedLevels are the reviewed levels."""
    levels=[g['level'] for g in plan['groups'] if g['reviewed']]
    if plan['groups'] and len(levels)==len(plan['groups']):
        return dict(row,status='admitted',reason='',admittedLevels=levels)
    if row['status']=='admitted':
        return dict(row,status='awaiting-review',reason=STALE_RECEIPT_REASON,admittedLevels=levels)
    return dict(row,admittedLevels=levels)
def reconciled_coverage(coverage,plans):
    """coverage.json's value with each authored plan's rows in line with its groups' reviewed flags. Pure.

    plans have their reviewed flags set by finish. A row of no plan, of an unknown plan or of a hand-made one (no
    source.basis object, as player.js's authored) is kept, as is every other key of an entry.
    """
    authored={p['name']:p for p in plans if isinstance(p.get('source',{}).get('basis'),dict)}
    def entry_of(entry):
        if not isinstance(entry,dict) or 'rows' not in entry:return entry
        return dict(entry,rows=[reconciled_row(r,authored[r['plan']]) if r.get('plan') in authored else r for r in entry['rows']])
    return {lemma:entry_of(entry) for lemma,entry in coverage.items()}
NO_PREVIOUS=types.MappingProxyType({})
def plan_identity(plans):
    """Each player plan's {name, preparation, groups}: what the player's learning history refers to.

    preparation hashes the fields the migration signature uses for preparation; groups are the reviewIds in order.
    """
    def preparation(p):
        return hashlib.sha256(json.dumps([p['form'],p['source'],p['steps'],p.get('matching')],sort_keys=True,
                                         ensure_ascii=False).encode()).hexdigest()
    return [dict(name=p['name'],preparation=preparation(p),groups=[g['reviewId'] for g in p['groups']]) for p in plans]
def lineage_of(previous,version,prior_version=None):
    """The plan identities of the deck's earlier revisions, newest first, without version, prior_version or a repeat.

    The first entry is the previous bundle's own, computed from its plans, so a bundle built before lineage
    existed still yields one. Next comes the previous bundle's legacy key (priorVersion), whose history the player
    loaded unmigrated, so its plans are the previous bundle's. prior_version is the new bundle's own legacy key,
    which the player reads directly. Not capped: history stored under an older revision stays recoverable.
    """
    if not previous:return []
    own=dict(version=previous.get('progressVersion') or previous['version'],plans=plan_identity(previous['plans']))
    legacy=[dict(version=previous['priorVersion'],plans=own['plans'])] if previous.get('priorVersion') else []
    seen={version,prior_version};kept=[]
    for entry in [own,*legacy,*previous.get('lineage',[])]:
        if entry['version'] not in seen:
            seen.add(entry['version']);kept.append(entry)
    return kept
def lessons_of(path):
    """The window.LESSONS value of a bundle.js, or {} when there is none; ValueError when it is malformed."""
    path=Path(path)
    if not path.is_file():return {}
    text=path.read_text(encoding='utf-8').strip()
    prefix='window.LESSONS='
    if not text.startswith(prefix) or not text.endswith(';'):raise ValueError('malformed bundle %s'%path)
    return json.loads(text[len(prefix):-1])
def finish(plans,out,audio,pause,reviews=None,previous=NO_PREVIOUS):
    require(0.25<=pause<=60,'Pause must be between 0.25 and 60 seconds')
    pause=int(pause) if float(pause).is_integer() else pause
    require(bool(plans) and len({p['name'] for p in plans})==len(plans),'Expected distinct named sequences')
    for p in plans:
        validate(p)
        for group in p['groups']:
            record=(reviews or {}).get(review_id(p,group),{})
            group['reviewed']=receipt_admits(p,group,record)
            group['reviewId']=review_id(p,group)
    coverage_file=out/'coverage.json'
    read_coverage=json.loads(coverage_file.read_text(encoding='utf-8')) if coverage_file.is_file() else {}
    coverage=reconciled_coverage(read_coverage,plans)
    if coverage!=read_coverage:
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=out,suffix='.json',delete=False) as f:
            f.write(json.dumps(coverage,ensure_ascii=False,indent=2))
        os.replace(f.name,coverage_file)
    full_audio(plans,out/'media',audio,pause)
    plans=[published_player_plan(plan) for plan in plans]
    policies={','.join(parts[:-1]):parts[-1] for line in run_core('','policy').splitlines() if (parts:=line.split('\t'))}
    version=hashlib.sha256(json.dumps([plans,audio,pause,policies,hashlib.sha256((HERE/'player.js').read_bytes()).hexdigest()],sort_keys=True).encode()).hexdigest()[:16]
    inventory=json.loads((HERE/'word-inventory.json').read_text())
    from word_catalog import deck_groups
    # Migrate only histories with the same ordered trial identities and preparation.
    signature=hashlib.sha256(json.dumps([[p['form'],p['source'],p['steps'],p.get('matching'),
        [g['reviewId'] for g in p['groups']]] for p in plans],sort_keys=True).encode()).hexdigest()
    prior_version='3bde05af7eeb964a' if signature=='955f01fadf41ec9b5aeb9a5b6da91926d1bce26851ab104380b3632ec4449baa' else None
    data=dict(progressVersion=signature,priorVersion=prior_version,identity=plan_identity(plans),lineage=lineage_of(previous,signature,prior_version),legacy=deck_groups(out.parent),inventory=inventory,version=version,plans=plans,audio=audio,pause=pause,policy=policies,coverage=coverage)
    (out/'bundle.js').write_text('window.LESSONS='+json.dumps(data,ensure_ascii=False)+';\n')
    for f in ('index.html','player.js'):shutil.copyfile(HERE/f,out/f)
    return version
def build(args):
    src=Path(args.proposal);out=Path(args.directory).resolve()
    require(not out.exists(),'Choose a new export directory');out.parent.mkdir(exist_ok=True,parents=True)
    plans=json.loads(src.read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        dest=Path(tmp)/'deck';media=dest/'media';media.mkdir(parents=True)
        for p in plans:
            validate(p)
            for f in refs(p):
                require(bool(re.fullmatch(r'[a-f0-9]{20}\.png',f)),'Expected content-addressed PNG')
                image=(src.parent/'media'/f).read_bytes()
                require(hashlib.sha256(image).hexdigest()[:20]==Path(f).stem,'Image digest mismatch')
                (media/f).write_bytes(image)
        cache=args.home.resolve()/'scaffold-audio'
        audio=render(plans,cache,args.piper_python,args.voice)
        for profile in audio['speeds'].values():
            for name in profile['assets'].values():shutil.copyfile(cache/name,media/name)
        review_file=src.with_name('reviews.json')
        reviews=json.loads(review_file.read_text()) if review_file.exists() else {}
        ver=finish(plans,dest,audio,args.pause,reviews)
        dest.rename(out)
    return dict(directory=str(out),version=ver,sequences=len(plans))

def import_history(value,state):
    """Keep adaptive self-report separate from reviewed-deck judgments."""
    version=value['version']
    require(isinstance(version,str) and re.fullmatch('[a-f0-9]{16}',version),'Invalid bundle version')
    require(isinstance(value['events'],list),'Expected an event list')
    sums={}
    for event in value['events']:
        require(isinstance(event,dict) and isinstance(event.get('type'),str),'Malformed history event')
        if event['type']!='result':continue
        require(event.get('evidence') in ('Assisted','Unaided') and event.get('result') in ('Good','Miss','Uncertain'),'Invalid assessment evidence')
        row=sums.setdefault(str(event['pi']),{'Assisted':0,'Unaided':0,'first_exposure_observations':0})
        row[event['evidence']]+=1
        row['first_exposure_observations']+=int(event.get('firstTransfer') is True)
    # Content-addressed snapshots are idempotent; do not add cumulative counts across exports.
    digest=hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
    state.setdefault('sequence_histories',{})[digest]=value
    return dict(version=version,snapshot=digest,by_sequence=sums,kind='learner-reported observations')
