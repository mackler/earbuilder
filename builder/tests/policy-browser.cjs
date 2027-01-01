'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const {assessRound,seenCounterexamples}=require('../scaffold/player.js');
const env={window:{}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../demo/listening-paths/bundle.js'),'utf8'),env);
const data=env.window.LESSONS,group=data.plans.find(plan=>plan.groups.length).groups[0];
const correct=item=>({item,result:'Good',evidence:'Unaided'});
const all=group.items.map(x=>correct(x.id));
assert.equal(assessRound(group,Array(10).fill(correct('0a')),2).enough,false);
assert.equal(assessRound(group,all.slice(0,-1),2).complete,false);
assert.equal(assessRound(group,all,4).enough,true);
for(const control of group.items.filter(x=>x.id.startsWith('control'))){
  const missed=all.map(record=>record.item===control.id?{...record,result:'Miss'}:record);
  assert.equal(assessRound(group,missed,2).enough,false);
}
const assisted=all.map(e=>({...e,evidence:'Assisted'}));
assert.equal(assessRound(group,assisted,2).enough,false);
assert.equal(data.policy['Assisted,Good,False,True,NoIssue'],'RepeatGroup');
assert.equal(data.policy['Unaided,Good,True,True,NoIssue'],'Advance');
assert.equal(data.policy['Unaided,Miss,False,False,Memory'],'Shorten');
assert.equal(data.policy['Unaided,Miss,False,False,Sound'],'Focus');
assert.equal(data.policy['Guided,Good,True,True,NoIssue'],'Study');
assert.equal(seenCounterexamples(group,[])['always-yes'].length,0);
const yesOnly=all.map(e=>({...e,result:group.items.find(x=>x.id===e.item).answer==='Áno.'?'Good':'Miss'}));
assert.equal(assessRound(group,yesOnly,2).enough,false);
assert.ok(seenCounterexamples(group,all)['always-yes'].length>0);
console.log('Simulated repeated, assisted, missing-control, complete, memory and acoustic cases passed.');
const {typedResult}=require('../scaffold/player.js');
assert.equal(typedResult('  ÁNO! ',{answer:'Áno.'}),'Good');
assert.equal(typedResult('Nie',{answer:'Áno.'}),'Miss');
assert.equal(typedResult('Pravý obrázok.',{answer:'Pravý.'}),'Good');
assert.equal(typedResult('nie je červený',{answer:'Áno.'}),'Uncertain');
assert.equal(typedResult('Áno, je.',{answer:'Áno.',counterexample:{alternatives:['Áno, je.']}}),'Good');
const {coverage, cueFor}=require('../scaffold/player.js');
const history=[
  {type:'presented',item:'0a'}, {type:'result',item:'0a',result:'Good',evidence:'Assisted'},
  {type:'presented',item:'0a'}, {type:'result',item:'0a',result:'Good',evidence:'Unaided'},
  {type:'presented',item:'0b'}, {type:'result',item:'0b',result:'Miss',evidence:'Unaided'}];
assert.deepEqual(coverage(group,history),{total:group.items.length,seen:2,correct:1,unaided:1,remaining:group.items.length-2,attempts:3});
assert.deepEqual(['Good','Miss','Uncertain'].map(cueFor),['bell','buzz',undefined]);
const {resumption,latestBookmark}=require('../scaffold/player.js');
const decided=(nextMode,nextStep,extra={})=>({pi:3,gi:1,mode:'decision',item:'0a',result:'Good',nextMode,nextStep,...extra});
assert.deepEqual(resumption(decided('group',0)),{kind:'group',pi:3,gi:0});
assert.deepEqual(resumption(decided('study',1)),{kind:'study',pi:3,step:1});
assert.deepEqual(resumption(decided('question',1)),{kind:'question',pi:3,gi:1});
assert.deepEqual(resumption(decided('task',1,{taskId:'property'})),{kind:'task',pi:3,gi:1,id:'property'});
const answeredMatching=index=>({pi:2,mode:'matching',order:[3,1,0,2],index,options:[0,1],heard:true,choice:0});
assert.deepEqual(resumption(answeredMatching(0)),{kind:'matching',pi:2,order:[3,1,0,2],index:1});
assert.deepEqual(resumption(answeredMatching(3)),{kind:'study',pi:2,step:0});
for(const saved of [{pi:2,mode:'matching',order:[0,1],index:0,options:[1,0]},{pi:2,mode:'study',step:1},
  {pi:3,gi:0,mode:'assessment',round:1,item:'0a',heard:true,completePrompt:true,answer:'',locked:true}])
  assert.deepEqual(resumption(saved),{kind:'restore',active:saved});
assert.deepEqual(latestBookmark([0,2],{0:{},2:{}},[{pi:2},{pi:0}]),[0]);
assert.deepEqual(latestBookmark([1],{0:{}},[]),[]);
assert.deepEqual(latestBookmark([1],{1:{}},[]),[1]);
console.log('Resumption and bookmark cases passed.');
const {describeTag}=require('../scaffold/player.js');
for(const [tag,text] of Object.entries({
  'VLdpcm+':'Verb · past tense · third person · plural · masculine animate · perfective (VLdpcm+)',
  'VLdpco+':'Verb · past tense · third person · plural · gender not specified (may include mixed groups) · perfective (VLdpco+)',
  'VKdpa+':'Verb · present form with future meaning · first person · plural · perfective (VKdpa+)',
  'VKepc-':'Verb · present tense · third person · plural · imperfective · negative (VKepc-)',
  'VKjsc+':'Verb · present or future meaning, depending on the verb · third person · singular · perfective or imperfective (VKjsc+)',
  'VId+':'Verb · infinitive · perfective (VId+)',
  'VMdsb+':'Verb · imperative · second person · singular · perfective (VMdsb+)',
  'VHd+':'Verb · adverbial participle · perfective (VHd+)',
  'Gkfs1x':'Active participle · singular · feminine · nominative case · positive degree (Gkfs1x)',
  'Gtfs1x':'Passive participle · singular · feminine · nominative case · positive degree (Gtfs1x)',
  'SSfp7':'Noun · plural · feminine · instrumental case (SSfp7)',
  'Eu7':'Preposition · governs the instrumental case (Eu7)',
  'Ev4':'Preposition · form with a final vowel · governs the accusative case (Ev4)',
  'W':'Abbreviation (W)',
  'OY':'Conjunction · conditional form (OY)',
  'TY':'Particle · conditional form (TY)',
  'PFms4g':'Pronoun · singular · masculine animate · accusative case · fused with a preposition (PFms4g)',
  'AAfs1x':'Adjective · singular · feminine · nominative case · positive degree (AAfs1x)',
  'SSms1:r':'Noun · singular · masculine animate · nominative case · proper name (SSms1:r)',
  'SSms1:q':'Noun · singular · masculine animate · nominative case · spelling or conversion error in the source (SSms1:q)',
  'SSms1:rq':'Noun · singular · masculine animate · nominative case · proper name · spelling or conversion error in the source (SSms1:rq)',
  'Xq':'Analysis not described (Xq)'}))assert.equal(describeTag(tag),text);
assert.equal(describeTag(''),'Analysis unverified');
assert.equal(describeTag(undefined),'Analysis unverified');
const described=(tag,text=describeTag(tag))=>{
  assert.ok(text.endsWith(' ('+tag+')'),text);
  const words=text.slice(0,-(tag.length+3));
  assert.ok(words.trim() && !words.includes(tag) && !/not described|unverified|undefined/.test(words),text);
  return words;
};
const inventory=JSON.parse(fs.readFileSync(path.join(__dirname,'../scaffold/word-inventory.json'),'utf8'));
for(const tag of new Set(Object.values(inventory.words).flatMap(forms=>Object.values(forms).flat())))described(tag);
const each=(...lists)=>lists.reduce((rows,list)=>rows.flatMap(row=>list.map(x=>row+x)),['']);
const genders=['','m','i','f','n','h','o'],numbers=['','s','p'],cases=['','1','2','3','4','5','6','7'],degrees=['','x','y','z'];
const verbs=each(['V'],[...'IKMHLB'],[...'dej'],numbers,['','a','b','c'],genders,['+','-']);
for(const tag of verbs){
  const words=described(tag);
  if(tag.startsWith('VKj'))assert.ok(words.includes('present or future meaning, depending on the verb') && !words.split(' · ').includes('present tense'),tag);
}
const nominal=each([...'SAPN'],[...'SAFU'],genders,numbers,cases,degrees);
const suffixed=nominal.filter(t=>t.startsWith('S')).flatMap(t=>[':r',':q',':rq'].map(s=>t+s));
for(const tag of [...nominal,...each(['G'],['k','t'],genders,numbers,cases,degrees),
  ...each(['P'],[...'SAFU'],genders,numbers,cases.slice(1),['g']),'O','OY','T','TY',
  ...suffixed])described(tag);
console.log('Tag descriptions passed for '+verbs.length+' verbal and '+nominal.length+' nominal tags, and '+suffixed.length+' suffixed noun tags.');

// The word overview's line for one meaning of a form, from its coverage row.
{
  const {coverageLine}=require('../scaffold/player.js');
  const line=(status,basis,reason='why')=>coverageLine({status,basis,reason});
  assert.deepEqual(line('admitted','verbatim'),{label:'Admitted · ready to practise',reason:'',basis:'published sentence'});
  assert.deepEqual(line('awaiting-review','modified'),{label:'Waiting for review',reason:'why',basis:'modified published sentence'});
  assert.deepEqual(line('exhausted','verbatim'),{label:'Waiting for review',reason:'assessment session limit reached; why',basis:'published sentence'});
  assert.deepEqual(line('exhausted','verbatim',''),{label:'Waiting for review',reason:'assessment session limit reached',basis:'published sentence'});
  assert.deepEqual(line('not-admitted','modified'),{label:'Not admitted by review',reason:'why',basis:'modified published sentence'});
  assert.deepEqual(line('uncovered',null),{label:'Not covered',reason:'why',basis:''});
  assert.deepEqual(line('out-of-scope',null,'negated form; outside the affirmative paradigm'),
    {label:'Out of scope',reason:'negated form; outside the affirmative paradigm',basis:''});
  console.log('Coverage lines of the word overview passed.');
}

// Coverage of every form of a word: each analysis per meaning in word order, and the out-of-scope forms.
{
  const {wordCoverage}=require('../scaffold/player.js');
  const r=(sense,form,tag,status,reason='')=>({sense,form,tag,status,reason,sharedWith:[],plan:null});
  const NEG='negated form; outside the affirmative paradigm',PART='participle filed under the separate headword písaný';
  const entry={senses:[{id:'s1',number:'1',gloss:'to write'},{id:'s2',number:'2',gloss:'to be a writer'}],
    units:[{form:'písať',tags:['VIe+'],slice:'infinitive'},{form:'písal',tags:['VLesai+','VLescm+'],slice:'past-imperative-transgressive'},
      {form:'píšu',tags:['VKepc+'],slice:'present'}],
    rows:[r('s2','píšu','VKepc+','uncovered','not attempted'),r('s1','písal','VLescm+','exhausted','short: assessor 1: x'),
      r('s2','písať','VIe+','awaiting-review','assessor 2: not yet assessed'),r('s1','písať','VIe+','admitted'),
      r('s2','písal','VLesai+','not-admitted','assessor 1: the key is wrong'),r('s1','píšu','VKepc+','uncovered','not attempted'),
      r('s1','písal','VLesai+','exhausted','short: assessor 1: x'),r('s2','písal','VLescm+','not-admitted','assessor 1: the key is wrong')],
    outOfScope:[{form:'nepísať',tag:'VIe-',headword:'písať',reason:NEG},{form:'písaný',tag:'GtesmS1+',headword:'písaný',reason:PART}]};
  const got=wordCoverage(entry);
  assert.deepEqual(got.analyses.map(a=>[a.form,a.tag]),[['písať','VIe+'],['písal','VLesai+'],['písal','VLescm+'],['píšu','VKepc+']]);
  const line=(sense,gloss,status,label,reason)=>({sense,gloss,status,label,reason});
  const exhausted='assessment session limit reached; short: assessor 1: x';
  assert.deepEqual(got.analyses.map(a=>a.rows),[
    [line('1','to write','admitted','Admitted · ready to practise',''),line('2','to be a writer','awaiting-review','Waiting for review','assessor 2: not yet assessed')],
    [line('1','to write','exhausted','Waiting for review',exhausted),line('2','to be a writer','not-admitted','Not admitted by review','assessor 1: the key is wrong')],
    [line('1','to write','exhausted','Waiting for review',exhausted),line('2','to be a writer','not-admitted','Not admitted by review','assessor 1: the key is wrong')],
    [line('1','to write','uncovered','Not covered','not attempted'),line('2','to be a writer','uncovered','Not covered','not attempted')]]);
  assert.deepEqual(got.outOfScope,[
    {form:'nepísať',tag:'VIe-',headword:'písať',status:'out-of-scope',label:'Out of scope',reason:NEG},
    {form:'písaný',tag:'GtesmS1+',headword:'písaný',status:'out-of-scope',label:'Out of scope',reason:PART}]);
  // A deck published before units were stored: the analyses of its rows, in row order.
  const legacy=wordCoverage({...entry,units:undefined,outOfScope:undefined});
  assert.deepEqual(legacy.analyses.map(a=>[a.form,a.tag]),[['píšu','VKepc+'],['písal','VLescm+'],['písať','VIe+'],['písal','VLesai+']]);
  assert.deepEqual(legacy.outOfScope,[]);
  // The worst case: 200 units of 20 tags, 5 meanings (20,000 rows in reversed order), 500 out-of-scope forms, a long reason.
  const pad=(n,w)=>String(n).padStart(w,'0');
  const tags=Array.from({length:20},(_,i)=>'T'+pad(i,2)),senses=Array.from({length:5},(_,i)=>({id:'s'+i,number:String(i+1),gloss:'g'+i}));
  const units=Array.from({length:200},(_,i)=>({form:'f'+pad(i,3),tags,slice:'other'}));
  const long='x'.repeat(5000);
  const rows=units.flatMap(u=>u.tags.flatMap(t=>senses.map(sn=>r(sn.id,u.form,t,'uncovered',u.form==='f007' && t==='T03' && sn.id==='s2'?long:'not attempted')))).reverse();
  const outside=Array.from({length:500},(_,i)=>({form:'o'+pad(i,3),tag:'X',headword:'h',reason:'r'+i}));
  const big=wordCoverage({senses,units,rows,outOfScope:outside});
  assert.equal(big.analyses.length,4000);
  assert.ok(big.analyses.every(a=>a.rows.length===5 && a.rows.map(x=>x.sense).join()==='1,2,3,4,5'));
  assert.deepEqual(big.analyses.map(a=>a.form+' '+a.tag),units.flatMap(u=>u.tags.map(t=>u.form+' '+t)));
  assert.deepEqual(big.outOfScope.map(o=>o.form),outside.map(o=>o.form));
  assert.equal(big.analyses.find(a=>a.form==='f007' && a.tag==='T03').rows[2].reason,long);
  console.log('Coverage of every form of a word passed.');
}

// Learning history carried over to a new deck revision by plan and group identity.
{
  const {migrateHistory}=require('../scaffold/player.js');
  const plan=(name,preparation,groups)=>({name,preparation,groups});
  const A=plan('a','pa',['ga0','ga1']),B=plan('b','pb',['gb0']),C=plan('c','pc',['gc0']);
  const history=()=>({events:[{type:'result',pi:0,gi:1,result:'Good'},{type:'navigate',pi:0},{type:'result',pi:1,gi:0},
      {type:'setting',field:'pause',value:3}],
    rounds:{'0/1':{number:1,remaining:['x']},'1/0':{number:2,remaining:[]}},
    attempts:{'0/1/1/x':{answer:'Áno.'},'1/0/2/y':{answer:'Nie.'}},
    bookmarks:{0:{pi:0,mode:'study',step:1},1:{pi:1,gi:0,mode:'assessment'}},
    active:{pi:1,gi:0,mode:'assessment',round:2,item:'y'},
    seenSources:['s'],knownQuestions:['q'],speed:'slow',voice:'sk_a',pause:3,threshold:2});
  const keep=['seenSources','knownQuestions','speed','voice','pause','threshold'];
  // An appended plan keeps everything as it was.
  assert.deepEqual(migrateHistory(history(),[A,B],[A,B,C]),history());
  // Two swapped plans swap pi everywhere, in keys and in values.
  {
    const got=migrateHistory(history(),[A,B],[B,A]);
    assert.deepEqual(got.events.map(e=>e.pi),[1,1,0,undefined]);
    assert.deepEqual(Object.keys(got.rounds).sort(),['0/0','1/1']);
    assert.deepEqual(Object.keys(got.attempts).sort(),['0/0/2/y','1/1/1/x']);
    assert.deepEqual(got.bookmarks,{1:{pi:1,mode:'study',step:1},0:{pi:0,gi:0,mode:'assessment'}});
    assert.deepEqual(got.active,{pi:0,gi:0,mode:'assessment',round:2,item:'y'});
    for(const k of keep)assert.deepEqual(got[k],history()[k],k);
  }
  // A plan whose preparation changed loses its history; an active state at it becomes null.
  {
    const got=migrateHistory(history(),[A,B],[A,plan('b','pb2',['gb0'])]);
    assert.deepEqual(got.events.map(e=>e.pi),[0,0,undefined]);
    assert.deepEqual(Object.keys(got.rounds),['0/1']);
    assert.deepEqual(Object.keys(got.attempts),['0/1/1/x']);
    assert.deepEqual(Object.keys(got.bookmarks),['0']);
    assert.equal(got.active,null);
  }
  // A group whose reviewId changed loses its events, rounds, attempts and a bookmark at it.
  {
    const h=history();h.bookmarks[0]={pi:0,gi:1,mode:'assessment'};
    const got=migrateHistory(h,[A,B],[plan('a','pa',['ga0','ga1-new']),B]);
    assert.deepEqual(got.events.map(e=>[e.pi,e.gi]),[[0,undefined],[1,0],[undefined,undefined]]);
    assert.deepEqual(Object.keys(got.rounds),['1/0']);
    assert.deepEqual(Object.keys(got.attempts),['1/0/2/y']);
    assert.deepEqual(Object.keys(got.bookmarks),['1']);
  }
  // A renamed plan with unchanged preparation and groups keeps its history at its new index.
  {
    const got=migrateHistory(history(),[A,B],[C,plan('b2','pb',['gb0']),A]);
    assert.deepEqual(got.events.map(e=>e.pi),[2,2,1,undefined]);
    assert.deepEqual(Object.keys(got.rounds).sort(),['1/0','2/1']);
    assert.deepEqual(got.bookmarks,{2:{pi:2,mode:'study',step:1},1:{pi:1,gi:0,mode:'assessment'}});
    const changed=migrateHistory(history(),[A,B],[A,plan('b2','pb-new',['gb0'])]);
    assert.deepEqual(Object.keys(changed.bookmarks),['0']);
    assert.equal(changed.active,null);
  }
  // Two unmapped new plans that share the renamed plan's content leave it unmatched.
  {
    const got=migrateHistory(history(),[A,B],[A,plan('b2','pb',['gb0']),plan('b3','pb',['gb0'])]);
    assert.deepEqual(Object.keys(got.bookmarks),['0']);
    assert.equal(got.active,null);
    assert.deepEqual(got.events.map(e=>e.pi),[0,0,undefined]);
  }
  // A decision bookmark whose destination group moved from index 1 to index 0.
  for(const nextMode of ['group','question','task']){
    const h={...history(),bookmarks:{0:{pi:0,gi:0,mode:'decision',nextMode,nextStep:1}},active:{pi:0,gi:0,mode:'decision',nextMode,nextStep:1}};
    const got=migrateHistory(h,[A,B],[plan('a','pa',['ga1','ga0']),B]);
    assert.equal(got.bookmarks[0].nextStep,0,nextMode);
    assert.equal(got.bookmarks[0].gi,1,nextMode);
    assert.equal(got.active.nextStep,0,nextMode);
  }
  // A decision whose destination group's reviewId changed is dropped.
  {
    const h={...history(),bookmarks:{0:{pi:0,gi:0,mode:'decision',nextMode:'group',nextStep:1}},active:{pi:0,gi:0,mode:'decision',nextMode:'group',nextStep:1}};
    const got=migrateHistory(h,[A,B],[plan('a','pa',['ga0','ga1-new']),B]);
    assert.deepEqual(got.bookmarks,{});
    assert.equal(got.active,null);
  }
  // A study decision keeps its preparation step when its plan moves.
  {
    const h={...history(),bookmarks:{0:{pi:0,gi:0,mode:'decision',nextMode:'study',nextStep:2}}};
    const got=migrateHistory(h,[A,B],[B,A]);
    assert.deepEqual(got.bookmarks[1],{pi:1,gi:0,mode:'decision',nextMode:'study',nextStep:2});
  }
  // A generated history of 10,000 events over 500 plans with 3 groups each, every other plan moved.
  {
    const from=Array.from({length:500},(_,i)=>plan('p'+i,'prep'+i,[0,1,2].map(g=>'r'+i+'-'+g)));
    const to=[...from.filter((_,i)=>i%2===0),...from.filter((_,i)=>i%2===1)];
    const where=new Map(to.map((p,j)=>[p.name,j]));
    const events=Array.from({length:10000},(_,k)=>({type:'result',pi:k%500,gi:k%3}));
    const got=migrateHistory({events,rounds:{},attempts:{},bookmarks:{},active:null},from,to);
    assert.equal(got.events.length,10000);
    got.events.forEach((e,k)=>{assert.equal(e.pi,where.get('p'+(k%500)));assert.equal(e.gi,k%3);});
  }
  console.log('Learning history migration by plan and group identity passed.');
}

// Review admission of a state: a state bound to an unadmitted group's assessment is refused.
{
  const {admits}=require('../scaffold/player.js');
  const plans=[{groups:[{reviewed:false}]},{groups:[{reviewed:true}]}];
  for(const mode of ['assessment','question-study','task-study','decision'])
    assert.equal(admits(plans,{pi:0,gi:0,mode}),false,mode);
  assert.equal(admits(plans,{pi:1,gi:5,mode:'assessment'}),false,'a group that does not exist');
  assert.equal(admits(plans,{pi:1,gi:0,mode:'assessment'}),true);
  assert.equal(admits(plans,{pi:0,mode:'study',step:0}),true);
  assert.equal(admits(plans,{pi:0,mode:'matching',order:[],index:0}),true);
  assert.equal(admits(plans,null),true);
  console.log('Review admission of saved states passed.');
}

// Authored material is playable only once review admits a group (requirements Q1); hand-made plans always are.
{
  const {authored,playable,admits,admittedResumption}=require('../scaffold/player.js');
  const plan=(basis,reviewed)=>({source:{text:'x',...(basis?{basis}:{})},steps:[{text:'a'},{text:'b'}],
    groups:reviewed.map(r=>({reviewed:r,items:[]}))});
  const basis={kind:'verbatim',category:'dictionary'};
  assert.equal(authored(plan(basis,[])),true);
  assert.equal(authored(plan(null,[])),false);
  assert.equal(authored({groups:[]}),false);
  const waiting=plan(basis,[false,false]);
  assert.equal(playable(waiting),false);
  assert.equal(playable(plan(basis,[])),false);
  assert.equal(playable(plan(basis,[false,true])),true);
  assert.equal(playable(plan(null,[false,false])),true);
  assert.equal(playable(plan(null,[])),true);
  for(const mode of ['study','matching','assessment','decision'])
    assert.equal(admits([waiting],{pi:0,mode,step:0,gi:0}),false,mode);
  assert.equal(admits([waiting],{mode:'overview',lemma:'písať'}),true);
  assert.equal(admittedResumption([waiting],{pi:0,mode:'study',step:1}).kind,'waiting');
  const partly=plan(basis,[true,false]);
  assert.equal(admittedResumption([partly],{pi:0,gi:1,mode:'assessment',round:1,item:'a'}).kind,'refused');
  assert.notEqual(admittedResumption([partly],{pi:0,mode:'study',step:1}).kind,'waiting');
  console.log('Authored material playable only once review admits a group passed.');
}

// Continue learning checks a saved decision's own group, and the group it recommends, before following it.
{
  const {admittedResumption,resumption}=require('../scaffold/player.js');
  const plans=[{groups:[{reviewed:false},{reviewed:true}]}];
  const decision=(gi,nextMode,nextStep,extra={})=>({pi:0,gi,item:'a',mode:'decision',answer:'Áno.',result:'Good',
    feedback:'Correct.',reason:'',nextMode,nextStep,nextLabel:'Next',...extra});
  const refused={kind:'refused',pi:0};
  for(const [gi,mode,step,extra] of [[0,'group',0],[0,'group',1],[0,'study',1],
    [1,'group',0],[1,'question',0],[1,'task',0,{taskId:'property'}]])
    assert.deepEqual(admittedResumption(plans,decision(gi,mode,step,extra)),refused,[gi,mode,step].join(' '));
  assert.deepEqual(admittedResumption(plans,{pi:0,gi:0,mode:'assessment',round:1,item:'a'}),refused,'assessment');
  const controls=[decision(1,'group',1),decision(1,'study',2),{pi:0,mode:'study',step:1},
    {pi:0,mode:'matching',order:[3,1,0,2],index:0,options:[0,1],heard:true,choice:0}];
  for(const saved of controls)assert.deepEqual(admittedResumption(plans,saved),resumption(saved),JSON.stringify(saved));
  assert.deepEqual(admittedResumption(plans,decision(1,'group',1)),{kind:'group',pi:0,gi:1});
  assert.deepEqual(admittedResumption(plans,decision(1,'study',2)),{kind:'study',pi:0,step:2});
  console.log('Resumption checked against review admission passed.');
}

// The player writes the save-failure warning only through save(): every line naming it has one of two allowed forms.
{
  const allowed=[
    "const warning=$('history-warning');",
    "function save(){try{localStorage.setItem(storage,JSON.stringify(db));warning.hidden=true;warning.textContent='';}catch(e){warning.textContent='History could not be saved. Use Export learning history.';warning.hidden=false;}}"];
  const scope=fs.readFileSync(path.join(__dirname,'../scaffold/player.js'),'utf8').split('\n').filter(line=>/warn/i.test(line)).map(line=>line.trim());
  assert.equal(scope.length,2,'lines naming the warning: '+JSON.stringify(scope));
  for(const line of scope)assert.ok(allowed.includes(line),'a line naming the warning outside its allowed forms: '+line);
  assert.deepEqual([...new Set(scope)].sort(),[...allowed].sort());
  console.log('The save-failure warning written only by save() passed.');
}
