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
  assert.deepEqual(line('awaiting-review','modified'),{label:'Awaiting review',reason:'why',basis:'modified published sentence'});
  assert.deepEqual(line('exhausted','verbatim'),{label:'Review exhausted: three assessors without two passes',reason:'why',basis:'published sentence'});
  assert.deepEqual(line('not-admitted','modified'),{label:'Not admitted by review',reason:'why',basis:'modified published sentence'});
  assert.deepEqual(line('uncovered',null),{label:'Not produced',reason:'why',basis:''});
  console.log('Coverage lines of the word overview passed.');
}
