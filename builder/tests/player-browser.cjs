'use strict';
// Loads the built listening page into a minimal simulated browser and drives it
// through its buttons, as a learner opening index.html would.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
// LISTENING_DECK names another built deck, such as a copy with published material; the shipped deck by default.
const page=process.env.LISTENING_DECK?path.resolve(process.env.LISTENING_DECK):path.join(__dirname,'../demo/listening-paths');
const pageSources=['bundle.js','player.js'].map(name=>fs.readFileSync(path.join(page,name),'utf8')),sources=pageSources;

function element(tag){
  const attributes=new Map();
  const el={tagName:tag.toUpperCase(),children:[],ownText:'',value:'',isConnected:true,className:'',hidden:false,disabled:false,
    append(...nodes){el.children.push(...nodes);},
    replaceChildren(...nodes){el.children=[...nodes];el.ownText='';},
    setAttribute(name,value){attributes.set(name,String(value));},
    getAttribute(name){return attributes.has(name)?attributes.get(name):null;},
    querySelector(selector){return descendants(el).find(matcher(selector))||null;},
    querySelectorAll(selector){return descendants(el).filter(matcher(selector));},
    replaceWith(){},
    click(){}};
  Object.defineProperty(el,'textContent',{
    get(){return el.ownText+el.children.map(child=>child.textContent).join('');},
    set(text){el.ownText=String(text);el.children=[];}});
  return el;
}
function descendants(el){return el.children.flatMap(child=>[child,...descendants(child)]);}
function matcher(selector){
  const alternatives=selector.split(',').map(s=>s.trim());
  return el=>alternatives.some(s=>s.startsWith('.')?el.className.split(' ').includes(s.slice(1)):el.tagName===s.toUpperCase());
}
// limit: the longest value a write may store; a longer one throws QuotaExceededError and stores nothing.
function storage(items,limit=Infinity){
  const store={};
  Object.defineProperties(store,{
    limit:{value:limit,writable:true},
    getItem:{value:key=>Object.hasOwn(store,key)?store[key]:null},
    setItem:{value:(key,value)=>{
      if(String(value).length>store.limit){const e=new Error('full');e.name='QuotaExceededError';throw e;}
      store[key]=String(value);}},
    removeItem:{value:key=>{delete store[key];}},
    clear:{value:()=>{for(const key of Object.keys(store))delete store[key];}}});
  Object.assign(store,items);
  return store;
}
// Opens the page with the given progress already stored, as on a later visit.
// Audio that records each source and ends at once, so chained prompts complete.
const played=[];
class Audio{constructor(src){this.src=src;played.push(src);}
  play(){setTimeout(()=>this.onended&&this.onended(),0);return Promise.resolve();}pause(){}}
// key: the storage key the progress is put under (the current one by default);
// lessons: a function applied to LESSONS before player.js runs.
// deck: the deck directory to load, the module's deck by default.
// limit: the storage's write limit; store: an existing storage object, for a reload (progress is then not written).
function open({progress,protocol='file:',fetch,key:given,lessons,deck=page,limit,store}={}){
  const sources=deck===page?pageSources:['bundle.js','player.js'].map(name=>fs.readFileSync(path.join(deck,name),'utf8'));
  const elements=new Map();
  const document={
    getElementById(id){
      if(!elements.has(id)){const el=element('div');el.hidden=id==='history-warning';elements.set(id,el);}
      return elements.get(id);},
    createElement:element,
    querySelectorAll(){return [];}};
  const blobs=[];
  const PageURL=class extends URL{
    static createObjectURL(blob){blobs.push(blob);return URL.createObjectURL(blob);}
    static revokeObjectURL(url){return URL.revokeObjectURL(url);}};
  const env={document,location:{protocol},window:{},setTimeout,console,URL:PageURL,Blob,fetch,Audio};
  vm.runInNewContext(sources[0],env);
  if(lessons)env.window.LESSONS=lessons(env.window.LESSONS);
  const data=env.window.LESSONS,key='slovak-paths-'+data.progressVersion;
  env.localStorage=store||storage(progress?{[given||key]:JSON.stringify(progress)}:{},limit);
  vm.runInNewContext(sources[1],env);
  const view=document.getElementById('view');
  const buttons=()=>descendants(view).filter(el=>el.tagName==='BUTTON');
  return {data,view,storage:env.localStorage,
    warning:()=>{const w=document.getElementById('history-warning');return {text:w.textContent,hidden:w.hidden};},
    exported:async()=>{document.getElementById('export').onclick();return JSON.parse(await blobs.at(-1).text());},
    text:()=>view.textContent,
    notice:()=>document.getElementById('notice').textContent,
    heading:()=>descendants(view).find(el=>el.tagName==='H2')?.textContent,
    stored:()=>JSON.parse(env.localStorage.getItem(key)),
    find:label=>buttons().find(b=>b.getAttribute('aria-label')===label||b.textContent===label),
    click(label){const b=this.find(label);assert.ok(b,'button '+label);return b.onclick();},
    input:()=>descendants(view).find(el=>el.tagName==='INPUT'),
    buttons};
}
const env0={window:{}};vm.runInNewContext(sources[0],env0);
const {plans}=env0.window.LESSONS;
const indexOf=lemma=>plans.findIndex(p=>p.vocabulary?.lemma===lemma);
const otvorit=indexOf('otvoriť'),obliect=indexOf('obliecť');
// The present-tense forms of the coverage scenario, and the helpers of the coverage scenarios.
const PRESENT=[['píšem','VKesa+','admitted',''],['píšeš','VKesb+','admitted',''],
  ['píše','VKesc+','awaiting-review','assessor 2: not yet assessed'],['píšeme','VKepa+','admitted',''],
  ['píšete','VKepb+','admitted',''],['píšu','VKepc+','uncovered','not attempted']];
const coverageRow=(sense,form,tag,status,reason)=>({sense,form,tag,status,reason,sharedWith:[],
  plan:status==='uncovered'?null:'písať · '+form+' · 1',basis:status==='uncovered'?null:'verbatim',
  category:status==='uncovered'?null:'dictionary',admittedLevels:status==='admitted'?['short','authentic']:[]});
const coverageShown=p=>descendants(p.view).filter(el=>el.className.split(' ').includes('meaning-coverage'));
const PISAL=['VLesai+','VLesam+','VLesbi+','VLesbm+','VLesci+','VLescm+'];
// A clone of a shipped plan with assessment groups, standing for the given vocabulary.
const clonePlan=(data,name,vocabulary)=>{
  const plan=JSON.parse(JSON.stringify(data.plans.find(p=>p.groups?.length)));
  return {...plan,name,vocabulary:{...plan.vocabulary,...vocabulary}};
};
const options=p=>descendants(p.view).find(el=>el.tagName==='SELECT').children;
const optionText=(p,form,tag)=>options(p).find(o=>o.value===JSON.stringify([form,tag]))?.textContent||'';
const headings=p=>descendants(p.view).filter(el=>el.tagName==='H3').map(el=>el.textContent);
const LEVEL_LABELS=['Practice with short sentences','Practice the published sentence'];
// PLAYER_BROWSER_ONLY: a comma-separated list of the named scenarios below to run alone; every case runs without it.
const SCENARIOS={presentCoverage,sharedAnalysisUnits,sharedAnalyses,manySharedAnalyses,publishedMaterial,publishedCoverage,sharedCoverage,waitingMaterial,wordCoverageShown,wordCoverageExcluded,receiptCoverage};
const ONLY=process.env.PLAYER_BROWSER_ONLY;
if(ONLY){
  (async()=>{for(const name of ONLY.split(',')){
    assert.ok(Object.hasOwn(SCENARIOS,name),'unknown scenario '+name+'; known: '+Object.keys(SCENARIOS).join(', '));
    await SCENARIOS[name]();}})().catch(error=>{console.error(error);process.exitCode=1;});
  return;
}
assert.ok(otvorit>=0 && obliect>=0);
const base={events:[],rounds:{},assisted:[],speed:'normal',pause:3,threshold:2,seenSources:[]};

// (a) A decision answered in an earlier session.
const items=plans[otvorit].groups[0].items.map(x=>x.id);
const stale={...base,rounds:{[otvorit+'/0']:{number:1,remaining:items.slice(1)}},
  active:{pi:otvorit,gi:0,item:items[0],mode:'decision',answer:'Áno.',result:'Good',feedback:'Correct. Your answer: Áno. · Model answer: Áno.',
    nextMode:'group',nextStep:0,reason:'Continue the shuffled group.',nextLabel:'Attempt the next exercise'}};
{
  const p=open({progress:stale});
  assert.equal(p.heading(),'Vocabulary');
  assert.ok(!p.text().includes('✓ Correct') && !p.text().includes('Your answer:'));
  assert.ok(p.find('Continue learning: otvoriť'));
  assert.equal(p.stored().active,null);
  assert.ok(p.stored().bookmarks[otvorit]);
  p.click('Continue learning: otvoriť');
  assert.match(p.text(),/Listening assessment|Prepare the assessment question/);
  assert.ok(!p.text().includes('✓ Correct') && !p.text().includes('Your answer:'));
  assert.notEqual(p.stored().active.mode,'decision');
}
// (b) A preparation step.
{
  const p=open({progress:{...base,active:{pi:obliect,mode:'study',step:1}}});
  assert.equal(p.heading(),'Vocabulary');
  p.click('Continue learning: obliecť');
  assert.ok(p.text().includes('Preparation · expression 2 of'));
}
// (c) An answered picture-practice example.
{
  const order=plans[obliect].matching.map((_,i)=>i);
  const answered=index=>({...base,active:{pi:obliect,mode:'matching',order,index,options:[0,1],heard:true,choice:0}});
  const first=open({progress:answered(0)});
  assert.equal(first.heading(),'Vocabulary');
  first.click('Continue learning: obliecť');
  assert.ok(first.text().includes('Example 2 of'));
  assert.ok(!first.text().includes('Your choice'));
  const last=open({progress:answered(order.length-1)});
  assert.equal(last.heading(),'Vocabulary');
  last.click('Continue learning: obliecť');
  assert.ok(last.text().includes('Preparation · expression 1 of'));
}
// (d) Continue learning on the word page.
{
  const p=open({progress:stale});
  p.click('otvoriť');
  p.click('Continue learning');
  assert.ok(!p.text().includes('✓ Correct'));
}
// (e) A first visit.
{
  const p=open();
  assert.equal(p.heading(),'Vocabulary');
  assert.ok(!p.buttons().some(b=>b.textContent==='Continue learning'));
}
console.log('Opening on My vocabulary and continuing cases passed.');

// (f) History stored under an earlier revision, whose plans were in reverse order, is carried over.
{
  const identity=env0.window.LESSONS.identity||[];
  const reversed=[...identity].reverse(),old=identity.length-1-otvorit;
  const history={...base,rounds:{[old+'/0']:{number:1,remaining:items.slice(1)}},active:{pi:old,mode:'study',step:1}};
  const inject=change=>data=>({...data,lineage:[{version:'feedc0defeedc0de',plans:change(reversed)}]});
  const p=open({progress:history,key:'slovak-paths-feedc0defeedc0de',lessons:inject(x=>x)});
  assert.equal(p.heading(),'Vocabulary');
  assert.deepEqual(p.stored()?.bookmarks?.[otvorit],{pi:otvorit,mode:'study',step:1});
  assert.ok(p.stored().rounds[otvorit+'/0']);
  p.click('Continue learning: otvoriť');
  assert.match(p.text(),/expression 2 of/);
  const altered=x=>x.map((e,i)=>i===old?{...e,groups:e.groups.map((g,gi)=>gi===0?g+'-changed':g)}:e);
  const q=open({progress:history,key:'slovak-paths-feedc0defeedc0de',lessons:inject(altered)});
  assert.equal(q.stored()?.rounds?.[otvorit+'/0'],undefined);
  assert.deepEqual(q.stored().bookmarks[otvorit],{pi:otvorit,mode:'study',step:1});
  q.click('Continue learning: otvoriť');
  assert.match(q.text(),/expression 2 of/);
  console.log('Learning history carried over from an earlier deck revision passed.');
}

// (g) A saved assessment of a group that review no longer admits opens the plan's preparation instead.
if(page===path.join(__dirname,'../demo/listening-paths')){
  const os=require('node:os'),{execFileSync}=require('node:child_process');
  const name='Starting operations';
  const shipped=env0.window.LESSONS,i=shipped.plans.findIndex(p=>p.name===name);
  const reviewId=shipped.plans[i].groups[0].reviewId;
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'stale-receipt-')),deck=path.join(tmp,'listening-paths');
  fs.cpSync(page,deck,{recursive:true});
  const reviews=JSON.parse(fs.readFileSync(path.join(deck,'reviews.json'),'utf8'));
  reviews[reviewId]={...reviews[reviewId],assessmentId:'stale'};
  fs.writeFileSync(path.join(deck,'reviews.json'),JSON.stringify(reviews,null,2));
  execFileSync(path.join(__dirname,'../vocab'),['--home',path.join(tmp,'store'),'sequence-refresh',deck],
    {env:{...process.env,VOCAB_CORE:process.env.VOCAB_CORE||''},stdio:'ignore'});
  const envS={window:{}};vm.runInNewContext(fs.readFileSync(path.join(deck,'bundle.js'),'utf8'),envS);
  const stale=envS.window.LESSONS,group=stale.plans[i].groups[0];
  assert.equal(stale.progressVersion,shipped.progressVersion);
  assert.equal(group.reviewed,false);assert.equal(group.reviewId,reviewId);
  const ids=shipped.plans[i].groups[0].items.map(x=>x.id);
  const at=pi=>{const a={pi,gi:0,mode:'assessment',round:1,item:ids[0]};
    return {...base,rounds:{[pi+'/0']:{number:1,remaining:ids}},active:a,bookmarks:{[pi]:a}};};
  const refused=(p,label)=>{
    assert.equal(p.heading(),'Vocabulary',label);
    p.click('Continue learning: otvoriť');
    assert.ok(p.text().includes('Preparation · expression 1 of'),label+': '+p.text().slice(0,200));
    assert.equal(p.notice(),'Independent group review is pending. Preparation is available.',label);
    for(const shown of ['Listening assessment','Play prompt','Prepare the assessment question'])
      assert.ok(!p.text().includes(shown),label+' shows '+shown);
  };
  refused(open({deck,progress:at(i)}),'loaded directly');
  const reversed=[...stale.identity].reverse(),old=stale.identity.length-1-i;
  refused(open({deck,progress:at(old),key:'slovak-paths-feedc0defeedc0de',
    lessons:data=>({...data,lineage:[{version:'feedc0defeedc0de',plans:reversed}]})}),'migrated');
  const question={pi:i,gi:0,mode:'question-study',part:0};
  refused(open({deck,progress:{...base,active:question,bookmarks:{[i]:question}}}),'question preparation');
  const decision={pi:i,gi:0,item:ids[0],mode:'decision',answer:'Áno.',result:'Good',feedback:'Correct.',reason:'',
    nextMode:'question',nextStep:0,nextLabel:'Practise the question or instructions'};
  refused(open({deck,progress:{...base,active:decision,bookmarks:{[i]:decision}}}),'decision');
  // A saved decision's own group, and the group it recommends, are checked before it is followed.
  assert.equal(stale.plans[i].groups[1]?.reviewed,true,'the stale-receipt deck has no admitted group 1');
  const decisionAt=(pi,gi,nextMode,nextStep)=>{const d={...decision,pi,gi,nextMode,nextStep};
    return {...base,active:d,bookmarks:{[pi]:d}};};
  for(const [gi,mode,step] of [[0,'group',0],[0,'group',1],[0,'study',1],[1,'group',0]])
    refused(open({deck,progress:decisionAt(i,gi,mode,step)}),'decision of group '+gi+' recommending '+mode+' '+step);
  const lineage=data=>({...data,lineage:[{version:'feedc0defeedc0de',plans:reversed}]});
  for(const [mode,step] of [['group',0],['study',1]])
    refused(open({deck,progress:decisionAt(old,0,mode,step),key:'slovak-paths-feedc0defeedc0de',lessons:lineage}),
      'migrated decision recommending '+mode+' '+step);
  // The migrated history does not fit in storage: the refusal and the save-failure warning are both shown.
  {
    const unsaved=at(old);
    unsaved.events=Array.from({length:100},(_,k)=>({type:'presented',time:'2026-12-01T00:00:00.000Z',pi:old,gi:0,item:ids[k%ids.length]}));
    const p=open({deck,progress:unsaved,key:'slovak-paths-feedc0defeedc0de',lessons:lineage,limit:1000});
    refused(p,'migrated, unsaved');
    assert.deepEqual(p.warning(),{text:'History could not be saved. Use Export learning history.',hidden:false});
  }
  const refusedFromWordPage=(p,label)=>{
    p.click('otvoriť');
    p.click('Continue learning');
    assert.ok(p.text().includes('Preparation · expression 1 of'),label+': '+p.text().slice(0,200));
    assert.equal(p.notice(),'Independent group review is pending. Preparation is available.',label);
    for(const shown of ['Listening assessment','Play prompt','Prepare the assessment question'])
      assert.ok(!p.text().includes(shown),label+' shows '+shown);
  };
  refusedFromWordPage(open({deck,progress:decisionAt(i,0,'group',0)}),'word overview');
  {
    const p=open({progress:decisionAt(i,0,'group',1)});
    p.click('Continue learning: otvoriť');
    assert.match(p.text(),/Listening assessment|Prepare the assessment question/);
  }
  const control=open({progress:at(i)});
  control.click('Continue learning: otvoriť');
  assert.ok(control.text().includes('Listening assessment'),control.text().slice(0,200));
  fs.rmSync(tmp,{recursive:true,force:true});
  console.log('Saved assessments of a group review no longer admits refused passed.');
}

// Analyses are described in plain English, from the bundled sample and the full database.
const lookup=async(p,word)=>{p.input().value=word;await p.click('Look up word');};
(async()=>{
  {
    const p=open();
    await lookup(p,'otvorili');
    assert.ok(p.text().includes('Choose the intended analysis for otvorili.'));
    const choices=p.buttons().filter(b=>b.textContent.startsWith('otvoriť · '));
    assert.equal(choices.length,7);
    for(const b of choices)assert.match(b.textContent,/^otvoriť · Verb · past tense · .+ \(VLdp[a-z]{2}\+\)$/);
    const third='otvoriť · Verb · past tense · third person · plural · masculine animate · perfective (VLdpcm+)';
    assert.ok(choices.some(b=>b.textContent===third));
    p.click(third);
    assert.ok(p.text().includes('Selected form: otvorili · Verb · past tense · third person · plural · masculine animate · perfective (VLdpcm+)'));
  }
  {
    const found={aby:{aby:['OY']},by:{by:['TY']},on:{naň:['PFms4g']},Nitra:{nitre:['SSfs3:rq']}};
    const fetch=async url=>{assert.ok(url.startsWith('/api/analysis?word='));return {ok:true,json:async()=>found};};
    const p=open({protocol:'http:',fetch});
    await lookup(p,'naň');
    assert.ok(p.text().includes('Selected form: naň · Pronoun · singular · masculine animate · accusative case · fused with a preposition (PFms4g)'),p.text());
    assert.ok(!p.text().includes('not described'));
    p.click('My vocabulary');
    await lookup(p,'Nitre');
    assert.ok(p.text().includes('Selected form: nitre · Noun · singular · feminine · dative case · proper name · spelling or conversion error in the source (SSfs3:rq)'),p.text());
    assert.ok(!p.text().includes('not described'));
  }
  console.log('Plain-English analyses from the bundled sample and the database passed.');
  // (h) History carried over when browser storage cannot hold it.
  {
    const identity=env0.window.LESSONS.identity||[];
    const reversed=[...identity].reverse(),old=identity.length-1-otvorit,lineage='slovak-paths-feedc0defeedc0de';
    const inject=change=>data=>({...data,lineage:[{version:'feedc0defeedc0de',plans:change(reversed)}]});
    const presented=Array.from({length:100},(_,k)=>({type:'presented',time:'2026-12-01T00:00:00.000Z',pi:old,gi:0,item:items[k%items.length]}));
    const big={...base,rounds:{[old+'/0']:{number:1,remaining:items.slice(1)}},active:{pi:old,mode:'study',step:1},events:presented};
    assert.ok(JSON.stringify(big).length>1000);assert.ok(JSON.stringify(base).length<500);
    const failure={text:'History could not be saved. Use Export learning history.',hidden:false};
    const current='slovak-paths-'+env0.window.LESSONS.progressVersion;
    for(const limit of [1000,0]){
      const label='limit '+limit;
      const p=open({progress:big,key:lineage,lessons:inject(x=>x),limit});
      assert.equal(p.heading(),'Vocabulary',label);
      assert.ok(p.find('Continue learning: otvoriť'),label+': no Continue learning: otvoriť');
      assert.deepEqual(p.warning(),failure,label);
      assert.equal(p.storage.getItem(current),null,label);
      assert.equal(p.storage.getItem(lineage),JSON.stringify(big),label);
      const exported=await p.exported();
      assert.equal(exported.events.length,100,label);
      assert.ok(exported.events.every(e=>e.pi===otvorit),label);
      p.click('Continue learning: otvoriť');
      assert.match(p.text(),/expression 2 of/,label);
      assert.equal(p.notice(),'',label);
      assert.deepEqual(p.warning(),failure,label);
      p.click('My vocabulary');
      assert.ok(p.input(),label);
      await lookup(p,'otvorili');
      assert.deepEqual(p.warning(),failure,label);
      const r=open({store:p.storage,lessons:inject(x=>x)});
      assert.ok(r.find('Continue learning: otvoriť'),label+': reload');
      assert.equal((await r.exported()).events.length,100,label);
      assert.deepEqual(r.warning(),failure,label);
      if(limit===0)continue;
      p.storage.limit=Infinity;
      r.click('Continue learning: otvoriť');
      assert.deepEqual(r.warning(),{text:'',hidden:true},label+': recovered');
      const saved=JSON.parse(p.storage.getItem(current));
      assert.ok(saved.events.filter(e=>e.type==='presented' && e.pi===otvorit).length>=100,label);
    }
    const c=open({progress:big,key:lineage,lessons:inject(x=>x)});
    assert.equal(JSON.parse(c.storage.getItem(current)).events.length,100);
    assert.equal(c.warning().text,'');
    console.log('History carried over when browser storage cannot hold it passed.');
  }
  await presentCoverage();
  await sharedAnalysisUnits();
  await sharedAnalyses();
  await manySharedAnalyses();
  await publishedMaterial();
  await publishedCoverage();
  await sharedCoverage();
  await waitingMaterial();
  await wordCoverageShown();
  await wordCoverageExcluded();
})().catch(error=>{console.error(error);process.exitCode=1;});

// The word overview shows the coverage of the selected present-tense form, per meaning, and no other form's.
// Selects form and tag in the word page's form picker, as a learner choosing an option does.
function pick(p,form,tag){
  const picker=descendants(p.view).find(el=>el.tagName==='SELECT');
  assert.ok(picker,'no form picker');
  const value=JSON.stringify([form,tag]);
  assert.ok(picker.children.some(o=>o.value===value),'no option '+value);
  picker.value=value;picker.onchange();
}
async function presentCoverage(){
  const rows=[coverageRow('syn-1','písať','VIe+','admitted',''),
    ...PRESENT.flatMap(([f,t,status,reason],i)=>[coverageRow('syn-1',f,t,status,reason),coverageRow('syn-f'+i,f,t,'admitted','')])];
  const lessons=data=>({...data,coverage:{...data.coverage,'písať':{edition:'synthetic',notes:[],outOfScope:[],
    senses:[{id:'syn-1',number:'1',gloss:'shared meaning'},...PRESENT.map(([f],i)=>({id:'syn-f'+i,number:String(i+2),gloss:'meaning of '+f}))],rows}}});
  const p=open({lessons});
  p.input().value='píšem';await p.click('Look up word');
  assert.match(p.text(),/Practise another form or grammatical analysis/);
  // Each form's second row has a meaning of its own, so the meanings shown identify the form.
  for(const [i,[form,tag,status,reason]] of PRESENT.entries()){
    pick(p,form,tag);
    const shown=coverageShown(p);
    assert.deepEqual(shown.map(el=>[el.getAttribute('data-sense'),el.getAttribute('data-status')]),[['1',status],[String(i+2),'admitted']],form);
    const reasons=shown.map(el=>el.querySelector('.coverage-reason')?.textContent??null);
    assert.deepEqual(reasons,[status==='admitted'?null:reason,null],form);
    assert.ok(p.text().includes('Selected form: '+form+' · '),form);
  }
  pick(p,'písať','VIe+');
  assert.deepEqual(coverageShown(p).map(el=>el.getAttribute('data-status')),['admitted']);
  console.log('Per-form coverage of the present tense in the word overview passed.');
}

// A plan stands for every analysis its spelling shares (vocabulary.sharedTags), as well as its own tag.
async function sharedAnalysisUnits(){
  const {coversAnalysis,analysisKeys}=require('../scaffold/player.js');
  const shared={form:'písal',tag:'VLesai+',sharedTags:['VLescm+']};
  assert.equal(coversAnalysis(shared,'písal','VLescm+'),true);
  assert.equal(coversAnalysis(shared,'písal','VLesai+'),true);
  assert.equal(coversAnalysis(shared,'písal','VLesaf+'),false);
  assert.equal(coversAnalysis(shared,'písala','VLescm+'),false);
  const own={form:'písal',tag:'VLesai+'};
  assert.equal(coversAnalysis(own,'písal','VLesai+'),true);
  assert.equal(coversAnalysis(own,'písal','VLescm+'),false);
  assert.equal(coversAnalysis({form:'x',tag:''},'x',''),true);
  const key=(f,t)=>JSON.stringify([f,t]);
  const targets=[{form:'a',tag:'T1',sharedTags:['T2']},{form:'b',tag:'T3'}];
  assert.deepEqual([...analysisKeys(targets,[0,1])].sort(),[key('a','T1'),key('a','T2'),key('b','T3')].sort());
  assert.deepEqual([...analysisKeys(targets,[1])],[key('b','T3')]);
  console.log('Shared analyses of a plan passed.');
}
// The word overview links every analysis of a shared spelling to the plan's material.
async function sharedAnalyses(){
  const name='písať · písal · synthetic';
  const lessons=data=>({...data,plans:[...data.plans,clonePlan(data,name,{lemma:'písať',form:'písal',tag:'VLesai+',sharedTags:PISAL.slice(1)})],
    coverage:{...data.coverage,'písať':{edition:'synthetic',notes:[],outOfScope:[],senses:[{id:'syn-1',number:'1',gloss:'synthetic meaning'}],
      rows:PISAL.map(t=>coverageRow('syn-1','písal',t,'admitted',''))}}});
  const p=open({lessons});
  p.input().value='písal';await p.click('Look up word');
  const choice=p.buttons().find(b=>b.textContent.endsWith('(VLescm+)'));
  assert.ok(choice,'no analysis VLescm+ of písal');
  choice.onclick();
  const check=tag=>{
    assert.ok(headings(p).includes(name),'no heading '+name+' for '+tag);
    assert.ok(p.find('Start learning'),'no Start learning for '+tag);
    assert.deepEqual(coverageShown(p).map(el=>el.getAttribute('data-status')),['admitted'],tag);
    assert.ok(optionText(p,'písal',tag).endsWith('learning material'),optionText(p,'písal',tag));
  };
  check('VLescm+');
  pick(p,'písal','VLesai+');
  check('VLesai+');
  // Legacy deck material keeps its label: a synthetic lemma that no plan carries.
  const legacy=data=>({...data,inventory:{...data.inventory,words:{...data.inventory?.words,'syn-legacy':{'syn-form':['VLesaf+']}}},
    legacy:[...(data.legacy||[]),{lemma:'syn-legacy',form:'syn-form',features:'VLesaf+',deck:'clinical-deck',numbers:[1],
      source:{text:'Synthetic.',edition:'synthetic',locator:'syn'},pos:'VERB',sense:'synthetic',contrast:'syn-contrast'}]});
  const q=open({lessons:legacy});
  q.click('syn-legacy');
  assert.ok(optionText(q,'syn-form','VLesaf+').endsWith('learning material'),optionText(q,'syn-form','VLesaf+'));
  console.log('Every analysis of a shared spelling leads to its material passed.');
}
// 200 plans of 19 analyses each, 4,000 picker cells: each form's last analysis has no plan.
async function manySharedAnalyses(){
  const pad=(n,w)=>String(n).padStart(w,'0'),forms=Array.from({length:200},(_,i)=>'f'+pad(i,3));
  const tags=Array.from({length:20},(_,i)=>'T'+pad(i,2));
  const lessons=data=>({...data,inventory:{...data.inventory,words:{...data.inventory?.words,'syn-lemma':Object.fromEntries(forms.map(f=>[f,tags]))}},
    plans:[...data.plans,...forms.map(f=>clonePlan(data,'syn-lemma · '+f+' · 1',{lemma:'syn-lemma',form:f,tag:'T00',sharedTags:tags.slice(1,19)}))]});
  const p=open({lessons});
  p.click('syn-lemma');
  const all=options(p);
  assert.equal(all.length,4000);
  const material=all.filter(o=>o.textContent.endsWith('learning material'));
  assert.equal(material.length,3800);
  const missing=all.filter(o=>JSON.parse(o.value)[1]==='T19');
  assert.equal(missing.length,200);
  assert.ok(missing.every(o=>o.textContent.endsWith('identified · awaiting exercises')));
  pick(p,'f199','T18');
  assert.ok(headings(p).includes('syn-lemma · f199 · 1'),'no heading for f199 T18');
  pick(p,'f199','T19');
  assert.ok(!headings(p).some(h=>h.startsWith('syn-lemma · ')),headings(p).join(' | '));
  console.log('Many shared analyses in the word overview passed.');
}

// The nodes of a plan's section of the word page: from the H3 whose text is name up to, not including, the next H3.
function section(p,name){
  const all=p.view.children,at=all.findIndex(el=>el.tagName==='H3' && el.textContent===name);
  assert.ok(at>=0,'no heading '+name);
  const end=all.findIndex((el,i)=>i>at && el.tagName==='H3');
  return all.slice(at,end<0?all.length:end);
}
function sectionButton(p,name,label){return section(p,name).find(el=>el.tagName==='BUTTON' && el.textContent===label);}
// Authored material offers nothing playable until review admits one of its groups (requirements Q1).
async function waitingMaterial(){
  const basis={kind:'verbatim',category:'dictionary'};
  const authoredPlan=(data,name,vocabulary,reviewed)=>{
    const plan=clonePlan(data,name,vocabulary);
    return {...plan,source:{...plan.source,basis},groups:plan.groups.map((g,gi)=>({...g,reviewed:reviewed(gi)}))};
  };
  const infinitive={lemma:'písať',form:'písať',tag:'VIe+',sharedTags:[]};
  const added=data=>[authoredPlan(data,'písať · písať · waiting',infinitive,()=>false),
    authoredPlan(data,'písať · písať · admitted',infinitive,()=>true),
    authoredPlan(data,'písať · píše · partly',{lemma:'písať',form:'píše',tag:'VKesc+',sharedTags:[]},gi=>gi===0)];
  // The clones play the recordings of the plan they copy, in every voice that has that plan's path.
  const withPaths=(audio,names)=>({...audio,voices:Object.fromEntries(Object.entries(audio.voices||{}).map(([k,v])=>
    [k,v.paths?{...v,paths:[...v.paths,...names]}:v]))});
  const lessons=data=>{const extra=added(data);
    return {...data,plans:[...data.plans,...extra],audio:withPaths(data.audio,extra.map(x=>x.name))};};
  const w=plans.length,mark={pi:w,mode:'study',step:1};
  const progress={rounds:{},assisted:[],speed:'normal',pause:3,threshold:2,seenSources:[],events:[{type:'study-play',time:'2026-12-01T00:00:00.000Z',pi:w,mode:'study',step:1}],
    active:mark,bookmarks:{[w]:mark}};
  const p=open({lessons,progress});
  // (a) The vocabulary home, with no Continue learning for písať: only the waiting plan has a bookmark.
  assert.equal(p.heading(),'Vocabulary');
  assert.ok(!p.find('Continue learning: písať'),'Continue learning offered for material waiting for review');
  // (b) The waiting plan's section offers nothing to play; the admitted plan's does.
  p.click('písať');
  const waiting=section(p,'písať · písať · waiting');
  for(const label of ['Start learning','Continue learning',...LEVEL_LABELS])
    assert.ok(!waiting.some(el=>el.tagName==='BUTTON' && el.textContent===label),'the waiting plan offers '+label);
  assert.ok(waiting.some(el=>el.textContent==='Waiting for review · nothing can be played until two independent assessments pass.'),
    waiting.map(el=>el.textContent).join(' | '));
  assert.ok(sectionButton(p,'písať · písať · admitted','Start learning'),'no Start learning for the admitted plan');
  for(const label of LEVEL_LABELS)assert.ok(sectionButton(p,'písať · písať · admitted',label),'no '+label+' for the admitted plan');
  // (c) The admitted plan opens its preparation.
  sectionButton(p,'písať · písať · admitted','Start learning').onclick();
  assert.ok(p.text().includes('Preparation · expression 1 of'),p.text().slice(0,200));
  // (d) A partly admitted plan keeps its preparation and refuses its unreviewed level.
  {
    const q=open({lessons});q.click('písať');pick(q,'píše','VKesc+');
    const name='písať · píše · partly';
    sectionButton(q,name,'Start learning').onclick();
    assert.ok(q.text().includes('Preparation · expression 1 of'),q.text().slice(0,200));
    q.click('Word overview');
    sectionButton(q,name,LEVEL_LABELS[1]).onclick();
    assert.equal(q.notice(),'Independent group review is pending. Preparation is available.');
  }
  console.log('Authored material waiting for review offers nothing to play passed.');
}

// The word overview's coverage of every form: each analysis per meaning, and the out-of-scope forms with reasons.
function hasClass(el,name){return el.className.split(' ').includes(name);}
async function wordCoverageShown(){
  const {wordCoverage}=require('../scaffold/player.js');
  const r=(sense,form,tag,status,reason='')=>({sense,form,tag,status,reason,sharedWith:[],plan:null,basis:null,category:null,admittedLevels:[]});
  const entry={edition:'synthetic',notes:[],senses:[{id:'s1',number:'1',gloss:'to write'},{id:'s2',number:'2',gloss:'to be a writer'}],
    units:[{form:'písať',tags:['VIe+'],slice:'infinitive'},{form:'písal',tags:['VLesai+','VLescm+'],slice:'past-imperative-transgressive'},
      {form:'píšu',tags:['VKepc+'],slice:'present'}],
    rows:[r('s2','píšu','VKepc+','uncovered','not attempted'),r('s1','písal','VLescm+','exhausted','short: assessor 1: x'),
      r('s2','písať','VIe+','awaiting-review','assessor 2: not yet assessed'),r('s1','písať','VIe+','admitted'),
      r('s2','písal','VLesai+','not-admitted','assessor 1: the key is wrong'),r('s1','píšu','VKepc+','uncovered','not attempted'),
      r('s1','písal','VLesai+','exhausted','short: assessor 1: x'),r('s2','písal','VLescm+','not-admitted','assessor 1: the key is wrong')],
    outOfScope:[{form:'nepísať',tag:'VIe-',headword:'písať',reason:'negated form; outside the affirmative paradigm'},
      {form:'písaný',tag:'GtesmS1+',headword:'písaný',reason:'participle filed under the separate headword písaný'}]};
  const p=open({lessons:data=>({...data,coverage:{...data.coverage,'písať':entry}})});
  p.input().value='písať';await p.click('Look up word');
  const box=descendants(p.view).find(el=>hasClass(el,'word-coverage'));
  assert.ok(box,'no coverage of every form');
  const expected=wordCoverage(entry);
  const shown=descendants(box).filter(el=>hasClass(el,'form-coverage')).flatMap(sec=>
    descendants(sec).filter(el=>hasClass(el,'word-coverage-row')).map(el=>({el,key:[sec.getAttribute('data-form'),sec.getAttribute('data-tag'),
      el.getAttribute('data-meaning'),el.getAttribute('data-status')]})));
  const order=[['písať','VIe+','1','admitted'],['písať','VIe+','2','awaiting-review'],['písal','VLesai+','1','exhausted'],
    ['písal','VLesai+','2','not-admitted'],['písal','VLescm+','1','exhausted'],['písal','VLescm+','2','not-admitted'],
    ['píšu','VKepc+','1','uncovered'],['píšu','VKepc+','2','uncovered']];
  assert.deepEqual(shown.map(x=>x.key),order);
  assert.deepEqual(expected.analyses.flatMap(a=>a.rows.map(x=>[a.form,a.tag,x.sense,x.status])),order);
  const lines=expected.analyses.flatMap(a=>a.rows);
  shown.forEach(({el},i)=>{
    assert.ok(el.textContent.includes(lines[i].label),el.textContent);
    if(lines[i].status!=='admitted')assert.ok(el.textContent.includes(lines[i].reason),el.textContent);
  });
  const outside=descendants(box).find(el=>hasClass(el,'out-of-scope'));
  const outRows=descendants(outside).filter(el=>hasClass(el,'word-coverage-row'));
  assert.deepEqual(outRows.map(el=>[el.getAttribute('data-form'),el.getAttribute('data-tag'),el.getAttribute('data-status')]),
    [['nepísať','VIe-','out-of-scope'],['písaný','GtesmS1+','out-of-scope']]);
  outRows.forEach((el,i)=>{assert.ok(el.textContent.includes('Out of scope'));assert.ok(el.textContent.includes(entry.outOfScope[i].reason));});
  // The per-form rows still show only the selected form's meanings.
  assert.deepEqual(coverageShown(p).map(el=>[el.getAttribute('data-sense'),el.getAttribute('data-status')]).sort(),[['1','admitted'],['2','awaiting-review']]);
  // A word without excluded forms shows no excluded section, as before the section existed.
  assert.ok(!descendants(box).some(el=>hasClass(el,'unattested')),'an excluded section without excluded forms');
  console.log('Coverage of every form in the word overview passed.');
}

// The negated forms for which no published sentence was found, per meaning, in their own collapsed section.
async function wordCoverageExcluded(){
  const {wordCoverage,coverageLine}=require('../scaffold/player.js');
  const REASON='no published sentence found for this meaning';
  const r=(sense,form,tag,status,reason='')=>({sense,form,tag,status,reason,sharedWith:[],plan:null,basis:null,category:null,admittedLevels:[]});
  const senses=[{id:'s1',number:'1',gloss:'to write'},{id:'s2',number:'2',gloss:'to be a writer'}];
  const entry={edition:'synthetic',notes:[],senses,outOfScope:[],
    units:[{form:'písať',tags:['VIe+'],slice:'infinitive'},{form:'nepísať',tags:['VIe-'],slice:'other'},
      {form:'nepíše',tags:['VKesc-'],slice:'other'}],
    rows:[r('s1','písať','VIe+','uncovered','not attempted'),r('s2','písať','VIe+','uncovered','not attempted'),
      r('s1','nepísať','VIe-','unattested',REASON),r('s2','nepísať','VIe-','uncovered','not attempted'),
      r('s1','nepíše','VKesc-','unattested',REASON),r('s2','nepíše','VKesc-','unattested',REASON)]};
  // (a) the excluded entries, in analysis then meaning order, leave the main list.
  const whole=wordCoverage(entry);
  assert.deepEqual((whole.unattested||[]).map(x=>[x.form,x.tag,x.sense]),
    [['nepísať','VIe-','1'],['nepíše','VKesc-','1'],['nepíše','VKesc-','2']]);
  assert.deepEqual(whole.analyses.map(a=>[a.form,a.rows.map(x=>x.sense)]),[['písať',['1','2']],['nepísať',['2']]]);
  // (b) the page.
  const page=entry=>{
    const p=open({lessons:data=>({...data,coverage:{...data.coverage,'písať':entry}})});
    p.input().value='písať';p.click('Look up word');
    return descendants(p.view).find(el=>hasClass(el,'word-coverage'));
  };
  const box=page(entry);
  assert.ok(box,'no coverage of every form');
  assert.deepEqual(descendants(box).filter(el=>hasClass(el,'form-coverage')).map(el=>[el.getAttribute('data-form'),el.getAttribute('data-tag')]),
    [['písať','VIe+'],['nepísať','VIe-']]);
  const excluded=descendants(box).find(el=>hasClass(el,'unattested'));
  assert.ok(excluded,'no excluded section');
  const summary=excluded.children.find(el=>el.tagName==='SUMMARY');
  assert.equal(summary.textContent,'Excluded · no published sentence found · 3 forms');
  const rows=descendants(excluded).filter(el=>hasClass(el,'word-coverage-row'));
  assert.deepEqual(rows.map(el=>['data-form','data-tag','data-meaning','data-status'].map(a=>el.getAttribute(a))),
    [['nepísať','VIe-','1','unattested'],['nepíše','VKesc-','1','unattested'],['nepíše','VKesc-','2','unattested']]);
  for(const el of rows){assert.ok(el.textContent.includes('Excluded'),el.textContent);assert.ok(el.textContent.includes(REASON),el.textContent);}
  // (c) the provenance of an attested-only sentence.
  assert.equal(coverageLine({status:'admitted',basis:'attested',reason:''}).basis,
    'published sentence carrying the negated form verbatim (attested only)');
  // (e) the worst input: 300 analyses x 5 meanings, all excluded, one reason 2,000 characters without a space.
  const many=Array.from({length:5},(_,i)=>({id:'m'+i,number:String(i+1),gloss:'gloss '+i}));
  const units=Array.from({length:300},(_,i)=>({form:'forma'+String(i).padStart(3,'0'),tags:['VIe-'],slice:'other'}));
  const big={edition:'synthetic',notes:[],senses:many,outOfScope:[],units,
    rows:units.flatMap(u=>many.map(s=>r(s.id,u.form,'VIe-','unattested',REASON)))};
  big.rows[0].reason='x'.repeat(2000);
  const got=wordCoverage(big);
  assert.equal((got.unattested||[]).length,1500);
  assert.deepEqual(got.unattested.slice(0,6).map(x=>[x.form,x.sense]),
    [['forma000','1'],['forma000','2'],['forma000','3'],['forma000','4'],['forma000','5'],['forma001','1']]);
  assert.equal(got.analyses.length,0);
  const bigBox=page(big);
  const bigExcluded=descendants(bigBox).find(el=>hasClass(el,'unattested'));
  assert.ok(bigExcluded,'no excluded section');
  assert.ok(bigExcluded.children.find(el=>el.tagName==='SUMMARY').textContent.endsWith('· 1500 forms'));
  assert.equal(descendants(bigExcluded).filter(el=>hasClass(el,'word-coverage-row')).length,1500);
  console.log('Excluded forms of the word overview, with their reasons, passed.');
}

// Against a deck with published písať material (LISTENING_DECK): the producer's output is accepted by the player.
async function publishedMaterial(){
  if(!process.env.LISTENING_DECK)return;
  const ticks=()=>new Promise(resolve=>setTimeout(resolve,5));
  const pisat=plans.map((p,i)=>[p,i]).filter(([p])=>p.vocabulary?.lemma==='písať');
  assert.ok(pisat.length,'the deck has no published písať material');
  // Every plan is fully reviewed or has a group awaiting or exhausting review, so at least one check runs.
  const admitted=pisat.find(([p])=>p.groups.length && p.groups.every(g=>g.reviewed));
  const pending=pisat.find(([p])=>p.groups.some(g=>!g.reviewed));
  assert.ok(admitted||pending,'no písať plan with assessment groups');
  const levelButton=sectionButton;
  // The word page of písať with the plan's own form and tag selected in the form picker.
  const planPage=plan=>{const p=open();p.click('písať');pick(p,plan.vocabulary.form,plan.vocabulary.tag);return p;};
  for(const [plan] of pisat){
    const p=planPage(plan);
    assert.ok(descendants(p.view).some(el=>el.tagName==='H3' && el.textContent===plan.name),'no heading '+plan.name);
    // Every analysis the plan's spelling shares leads to the plan as well.
    for(const tag of [plan.vocabulary.tag,...(plan.vocabulary.sharedTags||[])]){
      pick(p,plan.vocabulary.form,tag);
      assert.ok(descendants(p.view).some(el=>el.tagName==='H3' && el.textContent===plan.name),'no heading '+plan.name+' for '+tag);
    }
  }
  if(pending){
    const p=planPage(pending[0]);
    const g=pending[0].groups.findIndex(x=>!x.reviewed);
    if(!pending[0].groups.some(x=>x.reviewed)){
      // Authored material no review has admitted offers nothing to play (requirements Q1).
      for(const label of ['Start learning',...LEVEL_LABELS])
        assert.ok(!levelButton(p,pending[0].name,label),pending[0].name+' offers '+label);
    }else{
      levelButton(p,pending[0].name,'Practice with '+(pending[0].groups[g].level==='short'?'short sentences':'the published sentence')).onclick();
      assert.match(p.notice(),/Independent group review is pending/);
    }
  }
  if(admitted){
    const p=planPage(admitted[0]);
    levelButton(p,admitted[0].name,'Practice with short sentences').onclick();
    assert.equal(p.heading(),'Listening assessment');
    played.length=0;p.click('Play prompt');
    for(let i=0;i<4;i++)await ticks();
    assert.ok(played.length>=2 && played.every(src=>src.startsWith('media/regulus/')),played.join(' '));
    for(const src of played)assert.ok(fs.existsSync(path.join(page,src)),src);
    p.click('Hear the model answer');
    const link=descendants(p.view).find(el=>el.tagName==='A' && el.textContent.startsWith('Download at Normal speed'));
    assert.ok(link,'no complete-exercise download');
    assert.ok(fs.existsSync(path.join(page,link.href)),link.href);
  }
  {
    const p=open();p.click('otvoriť');p.click('Start learning');
    played.length=0;p.click('Hear expression');
    assert.equal(played.length,1);assert.ok(fs.existsSync(path.join(page,played[0])),played[0]);
  }
  console.log('Published písať material in '+page+' passed.');
}

// Against a deck published by author-form or author-slice (LISTENING_DECK), even one holding only coverage rows.
async function publishedCoverage(){
  if(!process.env.LISTENING_DECK)return;
  {
    // Each form's overview lists every meaning of its report, or of the deck's rows for it, with status and reason.
    // The deck's rows are copied out of the page's context, whose arrays deepStrictEqual does not take for this one's.
    const coverage=open().data.coverage['písať'],senses=coverage.senses;
    const cells=[...new Map(coverage.rows.map(r=>[JSON.stringify([r.form,r.tag]),[r.form,r.tag]])).values()];
    assert.ok(cells.length,'no coverage rows of písať');
    // Publication stores the word's forms in word order and completes a row for every analysis and meaning.
    assert.ok(Array.isArray(coverage.units),'the deck stores no units of písať');
    const unitForms=new Set(coverage.units.map(u=>u.form));
    for(const r of coverage.rows)assert.ok(unitForms.has(r.form),'no unit for '+r.form);
    const count=new Map();
    for(const r of coverage.rows){const k=JSON.stringify([r.sense,r.form,r.tag]);count.set(k,(count.get(k)||0)+1);}
    for(const u of coverage.units)for(const t of u.tags)for(const s of senses)
      assert.equal(count.get(JSON.stringify([s.id,u.form,t])),1,'rows of '+[s.id,u.form,t].join(' '));
    for(const [form,tag] of cells){
      const rows=Array.from(coverage.rows.filter(r=>r.form===form && r.tag===tag));
      // A saved form report agrees with the deck for every meaning it holds.
      const reportFile=page+'.store/reports/písať-'+form+'-'+tag+'.json';
      if(fs.existsSync(reportFile))for(const own of JSON.parse(fs.readFileSync(reportFile,'utf8')).coverage.rows.filter(r=>r.tag===tag))
        assert.equal(rows.find(r=>r.sense===own.sense)?.status,own.status,form+' '+tag+' '+own.sense+': the report and the deck');
      const p=open();p.click('písať');pick(p,form,tag);
      const shown=coverageShown(p);
      assert.equal(shown.length,rows.length,form+' '+tag);
      assert.deepEqual(shown.map(el=>el.getAttribute('data-status')),rows.map(r=>r.status),form+' '+tag);
      assert.deepEqual(shown.map(el=>el.getAttribute('data-sense')),rows.map(r=>senses.find(s=>s.id===r.sense).number),form+' '+tag);
      rows.forEach((r,i)=>{
        if(r.status!=='admitted')assert.ok(shown[i].textContent.includes(r.reason),form+': reason of meaning '+(i+1));
        if(r.status==='uncovered')assert.ok(!/published sentence/.test(shown[i].textContent),shown[i].textContent);
      });
    }
  }
  {
    // Every analysis a published plan stands for has coverage rows, so the overview shows it whichever is selected.
    const data=open().data,coverage=data.coverage['písať'];
    for(const plan of data.plans.filter(p=>p.vocabulary?.lemma==='písať')){
      const form=plan.vocabulary.form;
      for(const t of [plan.vocabulary.tag,...(plan.vocabulary.sharedTags||[])])
        assert.ok(coverage.rows.some(r=>r.form===form && r.tag===t),'no coverage row of '+form+' '+t);
    }
  }
  console.log('Published písať coverage in '+page+' passed.');
}

// Against a published deck (LISTENING_DECK): every analysis of a plan's spelling shows the deck's rows, one outcome per meaning.
async function sharedCoverage(){
  if(!process.env.LISTENING_DECK)return;
  const data=open().data,coverage=data.coverage['písať'],senses=coverage.senses;
  const plans=data.plans.filter(p=>p.vocabulary?.lemma==='písať' && (p.vocabulary.sharedTags||[]).length);
  for(const plan of plans){
    const form=plan.vocabulary.form,tags=[plan.vocabulary.tag,...plan.vocabulary.sharedTags];
    const shownAs=tag=>{const p=open();p.click('písať');pick(p,form,tag);
      return coverageShown(p).map(el=>[el.getAttribute('data-sense'),el.getAttribute('data-status')]);};
    const expected=shownAs(tags[0]);
    assert.ok(expected.length,'no coverage shown for '+form+' '+tags[0]);
    for(const tag of tags){
      const rows=Array.from(coverage.rows.filter(r=>r.form===form && r.tag===tag),r=>[senses.find(s=>s.id===r.sense).number,r.status]);
      assert.deepEqual(shownAs(tag),rows,form+' '+tag+': the overview and the deck');
      assert.deepEqual(rows,expected,form+' '+tag+': one outcome per meaning for every analysis');
    }
  }
  console.log('Shared písať coverage of '+plans.length+' plans in '+page+' passed.');
}

// Against a deck of tests/receipt_identity.py only (selected by PLAYER_BROWSER_ONLY, never by the full run): every
// coverage row of an authored plan shows the status the plan's receipts give it. The expectation comes from the
// bundle's plans, whose reviewed flags finish derives from reviews.json, never from the bundle's coverage.
async function receiptCoverage(){
  if(!process.env.LISTENING_DECK)return;
  const STALE='the review receipt no longer matches the material; two new assessments are needed';
  let checked=0;
  for(const plan of plans.filter(x=>x.source?.basis && typeof x.source.basis==='object')){
    const lemma=plan.vocabulary.lemma,entry=(open().data.coverage||{})[lemma];
    const rows=(entry?.rows||[]).filter(r=>r.plan===plan.name);
    if(!rows.length)continue;
    const number=Object.fromEntries(entry.senses.map(s=>[s.id,s.number]));
    const admitted=plan.groups.length>0 && plan.groups.every(g=>g.reviewed);
    const p=open();p.input().value=lemma;await p.click('Look up word');
    pick(p,plan.vocabulary.form,plan.vocabulary.tag);
    const expect=(el,what)=>{
      assert.ok(el,'no '+what);
      if(admitted){
        assert.equal(el.getAttribute('data-status'),'admitted',what+': '+el.textContent);
        assert.ok(el.textContent.includes('Admitted · ready to practise'),what+': '+el.textContent);
      }else{
        assert.equal(el.getAttribute('data-status'),'awaiting-review',what+': '+el.textContent);
        assert.ok(el.textContent.includes('Waiting for review') && el.textContent.includes(STALE),what+': '+el.textContent);
      }
    };
    const box=descendants(p.view).find(el=>hasClass(el,'word-coverage'));
    assert.ok(box,'no coverage of every form');
    for(const r of rows){
      if(r.form===plan.vocabulary.form && r.tag===plan.vocabulary.tag)
        expect(coverageShown(p).find(el=>el.getAttribute('data-sense')===number[r.sense]),'per-form row '+r.sense);
      const sec=descendants(box).find(el=>hasClass(el,'form-coverage') && el.getAttribute('data-form')===r.form && el.getAttribute('data-tag')===r.tag);
      assert.ok(sec,'no whole-word section '+r.form+' '+r.tag);
      expect(descendants(sec).find(el=>hasClass(el,'word-coverage-row') && el.getAttribute('data-meaning')===number[r.sense]),
        'whole-word row '+r.form+' '+r.tag+' '+r.sense);
      checked++;
    }
    if(!plan.groups.some(g=>g.reviewed))
      for(const label of ['Start learning',...LEVEL_LABELS])
        assert.ok(!sectionButton(p,plan.name,label),plan.name+' offers '+label);
  }
  assert.ok(checked>0,'no coverage row of an authored plan');
  console.log('Coverage follows the receipts passed.');
}
