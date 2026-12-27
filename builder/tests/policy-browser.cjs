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
