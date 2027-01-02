'use strict';
// Pure scoring is shared by the file-based browser player and regression tests.
function assessRound(group, records, threshold) {
  const latest = new Map(records.map(e => [e.item,e]));
  const successful = group.items.filter(x => {
    const r = latest.get(x.id);
    return r && r.result === 'Good' && r.evidence === 'Unaided';
  });
  const main = successful.filter(x => !x.id.startsWith('control'));
  const successes=new Set(successful.map(x=>x.id));
  const challenged=Object.values(group.probes).filter(s=>s.Correct?.length && s.Wrong?.length);
  const defeated=challenged.every(s=>s.Wrong.some(counter=>successes.has(counter.item)));
  return {complete: group.items.every(x => latest.has(x.id)),
    enough: defeated && group.items.filter(x=>x.id.startsWith('control')).every(x=>successes.has(x.id)) && main.length >= threshold &&
      new Set(main.map(x => x.id.slice(0,-1))).size >= 2 &&
      new Set(main.map(x => x.id.slice(-1))).size >= 2};
}
function seenCounterexamples(group, records) {
  const seen = new Set(records.map(r=>r.item));
  return Object.fromEntries(Object.entries(group.probes).map(([name,p]) =>
    [name,(p.Wrong || []).filter(x=>seen.has(x.item)).map(x=>x.item)]));
}
const levels={short:'Practice with short sentences',authentic:'Practice the published sentence',transfer:'Try a new published sentence'};
function typedResult(value,item){
  const normalize=text=>text.normalize('NFC').toLocaleLowerCase('sk').trim().replace(/[.!?]+$/u,'').replace(/\s+/gu,' ');
  const answer=normalize(value);
  const accepted=[item.answer,...(item.alternatives||[]),...(item.counterexample?.alternatives||[])].map(normalize);
  if(accepted.includes(answer))return 'Good';
  const sides={'pravý obrázok':'pravý','ľavý obrázok':'ľavý'};
  const choice=sides[answer]||answer,key=normalize(item.answer);
  if(choice===key)return 'Good';
  const opposite={'áno':'nie','nie':'áno','pravý':'ľavý','ľavý':'pravý'};
  return opposite[key]===choice?'Miss':'Uncertain';
}
function coverage(group,events){
  const ids=new Set(group.items.map(item=>item.id));
  const relevant=events.filter(e=>ids.has(e.item));
  const results=relevant.filter(e=>e.type==='result');
  const distinct=rows=>new Set(rows.map(e=>e.item)).size;
  const seen=distinct(relevant.filter(e=>e.type==='presented'||e.type==='result'));
  const correct=results.filter(e=>e.result==='Good');
  return {total:ids.size,seen,correct:distinct(correct),unaided:distinct(correct.filter(e=>e.evidence==='Unaided')),
    remaining:ids.size-seen,attempts:results.length};
}
function cueFor(result){return {Good:'bell',Miss:'buzz'}[result];}
// What Continue learning opens for a bookmarked exercise. An answered exercise
// moves on to its next action, so an earlier result is never shown as new.
function resumption(saved){
  const pi=saved.pi;
  if(saved.mode==='decision'){
    const step=saved.nextStep;
    switch(saved.nextMode){
      case 'task':return {kind:'task',pi,gi:step,id:saved.taskId};
      case 'question':return {kind:'question',pi,gi:step};
      case 'study':return {kind:'study',pi,step};
      default:return {kind:'group',pi,gi:step};
    }
  }
  if(saved.mode==='matching' && Number.isInteger(saved.choice))
    return saved.index+1<saved.order.length?{kind:'matching',pi,order:saved.order,index:saved.index+1}:{kind:'study',pi,step:0};
  return {kind:'restore',active:saved};
}
// The bookmarked sequence among ids with the most recent event, as [] or [pi].
function latestBookmark(ids,bookmarks,events){
  const last=i=>events.findLastIndex(e=>e.pi===i);
  const marked=ids.filter(i=>Object.hasOwn(bookmarks,i));
  return marked.length?[marked.reduce((best,i)=>last(i)>last(best)?i:best)]:[];
}
// Slovak National Corpus (SNK) morphological tags in plain English, with the code
// secondary. Meanings follow the publisher's tag tables,
// https://korpus.sk/wp-content/uploads/uploaded/documents/databases/morfologicka_databaza/tagset-www.pdf,
// and the tagset specification,
// https://korpus.juls.savba.sk/attachments/publications/slovak_morpho_2012.pdf (sections 4.1, 5.3, 6.3, 6.5, 6.6).
const caseNames=['nominative','genitive','dative','accusative','vocative','locative','instrumental'];
const tagNames={
  person:{a:'first person',b:'second person',c:'third person'},
  number:{s:'singular',p:'plural'},
  gender:{m:'masculine animate',i:'masculine inanimate',f:'feminine',n:'neuter',h:'any gender',o:'gender not specified (may include mixed groups)'},
  case:Object.fromEntries(caseNames.map((name,i)=>[String(i+1),name+' case'])),
  governed:Object.fromEntries(caseNames.map((name,i)=>[String(i+1),'governs the '+name+' case'])),
  degree:{x:'positive degree',y:'comparative',z:'superlative'},
  aspect:{d:'perfective',e:'imperfective',j:'perfective or imperfective'},
  negation:{'+':'','-':'negative'},
  form:{I:'infinitive',K:'',M:'imperative',H:'adverbial participle',L:'past tense',B:'future tense'},
  variant:{u:'',v:'form with a final vowel'},
  conditional:{Y:'conditional form'},
  fused:{g:'fused with a preposition'},
};
// The indicative present form means present or future time depending on aspect.
const presentForms={d:'present form with future meaning',e:'present tense',j:'present or future meaning, depending on the verb'};
const wordClasses={S:'Noun',A:'Adjective',P:'Pronoun',N:'Numeral',V:'Verb',D:'Adverb',E:'Preposition',O:'Conjunction',T:'Particle',
  J:'Interjection',R:'Reflexive pronoun (sa, si)',Y:'Conditional particle (by)',W:'Abbreviation',Z:'Punctuation',Q:'Unidentified word',
  '#':'Non-word element','%':'Foreign-language citation','0':'Number written in digits'};
const participles={k:'Active participle',t:'Passive participle'};
const tagSuffixes={r:'proper name',q:'spelling or conversion error in the source'};
// Reads each optional position in turn; returns the letters found and what is left.
function readPositions(text,names){
  return names.reduce(({letters,rest},name)=>Object.hasOwn(tagNames[name],rest.charAt(0))?
    {letters:{...letters,[name]:rest.charAt(0)},rest:rest.slice(1)}:{letters,rest},{letters:{},rest:text});
}
const shown=(letters,names)=>names.map(name=>Object.hasOwn(letters,name)?tagNames[name][letters[name]]:'').filter(Boolean);
const nominalOrder=['number','gender','case','degree'];
// A reader for tags whose positions are shown in the order they are written.
const inOrder=names=>rest=>{const read=readPositions(rest,names);return {parts:shown(read.letters,names),rest:read.rest};};
const tagReaders={
  nominal(rest,pos){
    const paradigm=/^[A-Z]/.test(rest)?rest.charAt(0):'';
    const read=readPositions(rest.slice(paradigm.length),['gender','number','case','degree',...(pos==='P'?['fused']:[])]);
    return {parts:[...(paradigm==='D' && (pos==='P'||pos==='N')?['adverbial']:[]),...shown(read.letters,[...nominalOrder,'fused'])],rest:read.rest};
  },
  participle(rest){
    const read=readPositions(rest,['gender','number','case','degree']);
    return {parts:shown(read.letters,nominalOrder),rest:read.rest};
  },
  verb(rest){
    const read=readPositions(rest,['form','aspect','number','person','gender','negation']);
    const form=read.letters.form==='K'?[presentForms[read.letters.aspect]||'present form']:[];
    return {parts:[...shown(read.letters,['form']),...form,...shown(read.letters,['person','number','gender','aspect','negation'])],rest:read.rest};
  },
  adverb:inOrder(['degree']),
  preposition:inOrder(['variant','governed']),
  conditional:inOrder(['conditional']),
  none:inOrder([]),
};
const readerOf={S:'nominal',A:'nominal',P:'nominal',N:'nominal',G:'participle',V:'verb',D:'adverb',E:'preposition',O:'conditional',T:'conditional'};
function describeTag(tag){
  if(typeof tag!=='string' || !tag)return 'Analysis unverified';
  const colon=tag.indexOf(':'),body=colon<0?tag:tag.slice(0,colon),suffix=colon<0?'':tag.slice(colon+1);
  const pos=body.charAt(0),participle=pos==='G';
  const name=participle?participles[body.charAt(1)]:wordClasses[pos];
  if(!name)return 'Analysis not described ('+tag+')';
  const read=tagReaders[readerOf[pos]||'none'](body.slice(participle?2:1),pos);
  const parts=[name,...read.parts,...(read.rest?['other features not described']:[]),
    ...[...suffix].map(letter=>tagSuffixes[letter]||'other features not described')];
  return parts.join(' · ')+' ('+tag+')';
}
// One meaning's coverage row of a form, as the word overview shows it.
// An exhausted group is still waiting for review: its reason says the assessment session limit was reached.
const coverageLabels={admitted:'Admitted · ready to practise','awaiting-review':'Waiting for review',
  exhausted:'Waiting for review','not-admitted':'Not admitted by review',uncovered:'Not covered','out-of-scope':'Out of scope',
  unattested:'Excluded'};
const SESSION_LIMIT='assessment session limit reached';
const WAITING_LINE='Waiting for review · nothing can be played until two independent assessments pass.';
const basisLabels={verbatim:'published sentence',modified:'modified published sentence',
  attested:'published sentence carrying the negated form verbatim (attested only)'};
// Whether a plan's target stands for the form under the analysis tag: its own tag, or one its spelling shares.
function coversAnalysis(target,form,tag){return target.form===form && (target.tag===tag || (target.sharedTags||[]).includes(tag));}
// The [form, tag] keys, as JSON, of every analysis the targets with the given ids stand for.
function analysisKeys(targets,ids){
  return new Set(ids.flatMap(i=>[targets[i].tag,...(targets[i].sharedTags||[])].map(t=>JSON.stringify([targets[i].form,t]))));
}
function coverageLine(row){
  const reason=row.status==='admitted'?'':row.status==='exhausted'?[SESSION_LIMIT,row.reason].filter(Boolean).join('; '):row.reason||'';
  return {label:coverageLabels[row.status]||row.status,reason,basis:basisLabels[row.basis]||''};
}
// The coverage of every analysis of a word, per meaning, its out-of-scope forms and its excluded forms, from its
// deck entry. analyses: every (form, tag) of entry.units in order, or without units (a deck published before them)
// the distinct analyses of its rows in row order; each with one line per meaning that has a row and is not
// excluded, in senses order; an analysis all of whose rows are excluded is left out. unattested: one entry per
// excluded (unattested) row, a negated form in a meaning where no published sentence was found, in analysis then
// senses order. O(R + A·S + O) for R rows, A analyses, S meanings and O out-of-scope forms.
function wordCoverage(entry){
  const senses=entry.senses||[],rows=entry.rows||[],key=(sense,form,tag)=>JSON.stringify([sense,form,tag]);
  const byKey=new Map(rows.map(r=>[key(r.sense,r.form,r.tag),r]));
  const cells=entry.units?entry.units.flatMap(u=>u.tags.map(t=>[u.form,t])):
    [...new Map(rows.map(r=>[JSON.stringify([r.form,r.tag]),[r.form,r.tag]])).values()];
  const lines=cells.map(([form,tag])=>({form,tag,rows:senses.flatMap(s=>{
    const r=byKey.get(key(s.id,form,tag));if(!r)return [];
    const line=coverageLine(r);return [{sense:s.number,gloss:s.gloss,status:r.status,label:line.label,reason:line.reason}];
  })}));
  const excluded=x=>x.status==='unattested';
  const analyses=lines.filter(a=>!a.rows.length || !a.rows.every(excluded)).map(a=>({...a,rows:a.rows.filter(x=>!excluded(x))}));
  const unattested=lines.flatMap(a=>a.rows.filter(excluded).map(x=>({form:a.form,tag:a.tag,...x})));
  const outOfScope=(entry.outOfScope||[]).map(o=>({form:o.form,tag:o.tag,headword:o.headword,status:'out-of-scope',
    label:coverageLabels['out-of-scope'],reason:o.reason}));
  return {analyses,outOfScope,unattested};
}
// Learning history of an earlier deck revision, rewritten to this revision's plan and group indices.
// from: a lineage entry's plans; to: LESSONS.identity; both lists of {name, preparation, groups}.
// A plan maps by name and unchanged preparation, or, renamed, to the one unmapped plan with the same preparation
// and groups; a group maps by reviewId. An entry with any unmapped reference is dropped.
function migrateHistory(old,from,to){
  const byName=new Map(to.map((p,j)=>[p.name,j])),plans=new Map();
  from.forEach((p,i)=>{const j=byName.get(p.name);if(j!==undefined && to[j].preparation===p.preparation)plans.set(i,j);});
  const taken=new Set(plans.values()),content=p=>p.preparation+'\u0000'+p.groups.join('\u0000'),byContent=new Map();
  to.forEach((p,j)=>{if(!taken.has(j)){const k=content(p);byContent.set(k,byContent.has(k)?null:j);}});
  from.forEach((p,i)=>{
    if(plans.has(i))return;
    const k=content(p),j=byContent.get(k);
    if(Number.isInteger(j)){plans.set(i,j);byContent.delete(k);}
  });
  const groups=new Map([...plans].map(([i,j])=>[i,new Map(to[j].groups.map((rid,g)=>[rid,g]))]));
  const group=(pi,gi)=>groups.get(pi)?.get(from[pi].groups[gi]);
  const groupSteps=['group','question','task'];
  function state(s){
    if(!s || typeof s!=='object' || !Number.isInteger(s.pi))return s;
    if(!plans.has(s.pi))return null;
    const out={...s,pi:plans.get(s.pi)};
    if(Number.isInteger(s.gi)){const g=group(s.pi,s.gi);if(g===undefined)return null;out.gi=g;}
    if(s.mode==='decision' && groupSteps.includes(s.nextMode) && Number.isInteger(s.nextStep)){
      const g=group(s.pi,s.nextStep);if(g===undefined)return null;out.nextStep=g;
    }
    return out;
  }
  // 'pi/gi/...' keys: the rest (a round and an item) is kept as it is.
  function keyed(record){
    return Object.fromEntries(Object.entries(record||{}).flatMap(([key,value])=>{
      const [pi,gi,...rest]=key.split('/'),i=Number(pi),g=Number(gi);
      if(!Number.isInteger(i) || !Number.isInteger(g))return [[key,value]];
      const j=plans.get(i),h=j===undefined?undefined:group(i,g);
      return h===undefined?[]:[[[j,h,...rest].join('/'),value]];
    }));
  }
  const bookmarks=Object.fromEntries(Object.entries(old.bookmarks||{}).flatMap(([key,value])=>{
    const moved=state(value),i=Number(key);
    if(!Number.isInteger(i) || !plans.has(i) || moved===null)return [];
    return [[String(plans.get(i)),moved]];
  }));
  return {...old,events:(old.events||[]).map(state).filter(e=>e!==null),rounds:keyed(old.rounds),
    attempts:keyed(old.attempts),bookmarks,active:old.active?state(old.active):null};
}
// Authored material (a plan author-form or author-slice published, which records its ADR-008 source basis).
function authored(plan){return !!(plan && plan.source && plan.source.basis);}
// Whether anything of the plan may be played: authored material only once review admits one of its groups,
// because the assessors also judge every sentence of its preparation (requirements Q1).
function playable(plan){return !authored(plan) || (plan.groups||[]).some(g=>g.reviewed===true);}
// Whether review lets state be drawn: false for a state bound to the assessment of a group that review has not admitted.
const GROUP_MODES=['assessment','question-study','task-study','decision'];
function admits(plans,state){
  if(!state || typeof state!=='object' || !Number.isInteger(state.pi) || state.mode==='overview')return true;
  if(!playable(plans[state.pi]))return false;
  if(!GROUP_MODES.includes(state.mode))return true;
  return plans[state.pi]?.groups?.[state.gi]?.reviewed===true;
}
// What Continue learning opens, once review admission is checked: a saved state review no longer admits,
// or one whose recommendation leads into a group review does not admit, is refused.
function admittedResumption(plans,saved){
  if(!playable(plans[saved.pi]))return {kind:'waiting',pi:saved.pi};
  if(!admits(plans,saved))return {kind:'refused',pi:saved.pi};
  const next=resumption(saved);
  if(['group','question','task'].includes(next.kind) && plans[next.pi]?.groups?.[next.gi]?.reviewed!==true)return {kind:'refused',pi:next.pi};
  return next;
}
if (typeof module !== 'undefined') module.exports = {assessRound,seenCounterexamples,typedResult,coverage,coverageLine,cueFor,resumption,latestBookmark,describeTag,coversAnalysis,analysisKeys,migrateHistory,admits,admittedResumption,authored,playable,wordCoverage};
if (typeof window !== 'undefined') start(window.LESSONS);
function start(data) {
  const {plans,policy}=data, storage='slovak-paths-'+(data.progressVersion||data.version);
  const $=id=>document.getElementById(id), view=$('view'), notice=$('notice');
  const warning=$('history-warning');
  const init={events:[], rounds:{}, active:null, assisted:[], speed:'normal',pause:data.pause,threshold:2,seenSources:[]};
  let db, carried=null;
  // The current key, else the legacy priorVersion key, else the first earlier revision that holds history,
  // migrated by plan and group identity; else a first visit. Loading only reads: carried-over history is
  // saved under the current key at once below, and stays for the visit if storage cannot hold it.
  function earlier(){
    for(const entry of data.lineage||[]){
      let old=null;
      try{old=JSON.parse(localStorage.getItem('slovak-paths-'+entry.version));}catch{old=null;}
      if(old)return migrateHistory(old,entry.plans,data.identity||[]);
    }
    return null;
  }
  try { db=JSON.parse(localStorage.getItem(storage)) || (data.priorVersion && JSON.parse(localStorage.getItem('slovak-paths-'+data.priorVersion))) || (carried=earlier()) || init; }
  catch(e){notice.textContent='Browser history is unavailable. Export your history before closing.';db=init;}
  if(carried)save();
  const libraryKey='slovak-personal-words-v1';
  try{
    const library=JSON.parse(localStorage.getItem(libraryKey));
    if(library){db.entries=library.entries;db.requests=library.requests;db.extraWords=library.extraWords;}
  }catch{}
  function saveLibrary(){
    try{localStorage.setItem(libraryKey,JSON.stringify({entries:db.entries,requests:db.requests,extraWords:db.extraWords}));}
    catch{notice.textContent='Vocabulary could not be saved on this device.';}
    save();
  }
  const voiceKey='slovak-listening-voice';
  function preferredVoice(){
    try{
      const stored=localStorage.getItem(voiceKey);
      if(stored)return stored;
      // Earlier versions scoped explicit settings to one deck revision.
      const settings=Object.keys(localStorage).filter(k=>k.startsWith('slovak-paths-')).flatMap(k=>{
        try{return JSON.parse(localStorage.getItem(k)).events||[];}catch{return [];}
      }).filter(e=>e.type==='setting' && e.field==='voice').sort((a,b)=>b.time.localeCompare(a.time));
      if(settings.length){localStorage.setItem(voiceKey,settings[0].value);return settings[0].value;}
    }catch{}
    return db.voice||(data.audio.voices?.sk_a?'sk_a':'lili');
  }
  db.voice=preferredVoice();
  let tone=null,activeCue=null;
  function signal(result){
    stop();
    const cue=cueFor(result);
    if(!cue||db.feedbackSound===false||!window.AudioContext)return;
    tone ||= new AudioContext();
    const osc=tone.createOscillator(),gain=tone.createGain(),now=tone.currentTime;
    activeCue=osc;
    osc.type=cue==='bell'?'sine':'triangle';
    osc.frequency.setValueAtTime(cue==='bell'?880:160,now);
    osc.frequency.exponentialRampToValueAtTime(cue==='bell'?1100:100,now+.13);
    gain.gain.setValueAtTime(.00001,now);
    gain.gain.exponentialRampToValueAtTime(.00001+(.06*(db.cueVolume??.65)),now+.008);
    gain.gain.exponentialRampToValueAtTime(.00001,now+.16);
    osc.connect(gain);gain.connect(tone.destination);osc.start();osc.stop(now+.17);
    osc.onended=()=>{if(activeCue===osc)activeCue=null;osc.disconnect();gain.disconnect();};
  }
  function badge(result,parent){
    const el=parent.querySelector('.result')||node('strong',undefined,parent);
    el.textContent={Good:'✓ Correct',Miss:'✕ Incorrect',Uncertain:'? Unassessed'}[result]||'';
    el.className=result?'result '+result:'result';el.setAttribute('role','status');
  }
  function groupProgress(a,g,parent){
    const box=node('section',undefined,parent);box.className='coverage';
    const bar=node('progress',undefined,box);bar.setAttribute('aria-label','Distinct permutations heard');
    const summary=node('div',undefined,box);
    function refresh(){
      const c=coverage(g,db.events.filter(e=>e.pi===a.pi && e.gi===a.gi));
      bar.max=c.total;bar.value=c.seen;
      summary.textContent='Seen '+c.seen+'/'+c.total+' · Correct '+c.correct+'/'+c.total+' · Unaided '+c.unaided+'/'+c.total+
        ' · Remaining unseen '+c.remaining+' · Attempts '+c.attempts;
    }
    refresh();return refresh;
  }
  let sound=null, playback=0, replayStudy=null;
  function save(){try{localStorage.setItem(storage,JSON.stringify(db));warning.hidden=true;warning.textContent='';}catch(e){warning.textContent='History could not be saved. Use Export learning history.';warning.hidden=false;}}
  function log(type,extra={}){
    const p=plans[db.active?.pi],v=p?.vocabulary;
    db.events.push({type,time:new Date().toISOString(),...(v?{lemma:v.lemma,sense:v.sense,form:v.form,features:v.tag}:{}),...db.active,...extra});save();
  }
  function stop(){playback++;if(activeCue){activeCue.stop();activeCue=null;}if(sound){sound.pause();sound=null;}}
  const selectedVoice=()=>db.voice==='lili'?data.audio:(data.audio.voices?.[db.voice]||{paths:[],speeds:{}});
  function voiceAvailable(pi){
    const paths=selectedVoice().paths;
    if(!paths||paths.includes(plans[pi].name))return true;
    notice.textContent=paths.length?'This voice is available for '+paths.join(', ')+'. Choose another voice for this path.':'Your selected voice is unavailable in this deck. Choose a different voice.';
    return false;
  }
  function play(text,slow=false,next=null,complete=false){
    stop();const profile=selectedVoice().speeds[slow?'careful':db.speed];
    const name=complete?text:profile?.assets[text];
    if(!name){notice.textContent='This recording is unavailable for the selected voice and speed. Choose another speed or voice.';return;}
    sound=new Audio('media/'+name);
    sound.onerror=()=>{notice.textContent='The selected recording could not be loaded. Try another delivery or choose a different voice.';};
    if(next)sound.onended=next;
    sound.play().catch(()=>{notice.textContent='Playback could not start. Check the media files and press Play again.';});
  }
  function node(tag,text,parent=view){
    const el=document.createElement(tag);if(text!==undefined)el.textContent=text;parent.append(el);return el;
  }
  function button(label,action,parent=view,primary=false){
    const b=node('button',label,parent);b.type='button';b.onclick=action;if(primary)b.className='primary';return b;
  }
  function picture(name,parent){
    if(!name)return;
    const img=node('img',undefined,parent);img.src='media/'+name;img.alt='Listening scene';

  }
  function clear(){stop();replayStudy=null;view.replaceChildren();notice.textContent="";}
  function shuffled(ids){const result=ids.slice();for(let i=result.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[result[i],result[j]]=[result[j],result[i]];}return result;}
  function study(pi,step=0,reason=''){
    if(!playable(plans[pi])){waiting(pi);return;}
    if(!voiceAvailable(pi))return;
    for(const [id,attempt] of Object.entries(db.attempts||{})){
      if(id.split('/')[0]===String(pi) && attempt.heard && !attempt.locked){
        attempt.aids=[...(attempt.aids||[]),'returned to preparation'];
      }
    }
    db.active={pi,mode:'study',step};log('navigate',{reason});draw();
  }
  function openGroup(pi,gi,reason='manual',prepared=false){
    if(!playable(plans[pi])){waiting(pi);return;}
    if(!voiceAvailable(pi))return;
    const g=plans[pi].groups[gi],key=pi+'/'+gi;
    if(!g.reviewed){notice.textContent='Independent group review is pending. Preparation is available.';return;}
    if(g.questionPreparation?.length && !prepared && !db.knownQuestions?.includes(g.questionPreparation.at(-1).text) && !db.rounds[key]?.remaining.length){
      db.active={pi,gi,mode:'question-study',part:0};log('question-preparation');draw();return;
    }
    if(!db.rounds[key] || db.rounds[key].remaining.length===0){
      const successes=new Set(db.events.filter(e=>e.pi===pi && e.gi===gi && e.type==='result' &&
        e.result==='Good' && e.evidence==='Unaided').map(e=>e.item));
      const remaining=shuffled(g.items.map(x=>x.id)).sort((l,r)=>Number(successes.has(l))-Number(successes.has(r)));
      db.rounds[key]={number:(db.rounds[key]?.number||0)+1,remaining};
    }
    const round=db.rounds[key],item=round.remaining[0];
    // Keep assistance on interrupted attempts. Returning from guided study is
    // recorded as prior exposure, even if this particular trial is unaided.
    const previous=db.attempts?.[key+'/'+round.number+'/'+item];
    db.active={pi,gi,mode:'assessment',round:round.number,item,...previous};log('navigate',{reason});draw();
  }
  function taskStudy(pi,gi,id){
    db.active={pi,gi,mode:'task-study',id};log('task-preparation');draw();
  }
  function checkpoint(fields){
    Object.assign(db.active,fields);
    const a=db.active;db.attempts ||= {};db.attempts[[a.pi,a.gi,a.round,a.item].join('/')]=
      {aids:a.aids||[],heard:!!a.heard,completePrompt:!!a.completePrompt,firstSource:!!a.firstSource,answer:a.answer,locked:!!a.locked};
    save();
  }
  function aid(name){const a=db.active;checkpoint({aids:[...(a.aids||[]),name]});log('assistance',{action:name});}
  function markSource(src){
    const novel=!db.seenSources.includes(src.locator+' '+src.edition);
    if(novel)db.seenSources.push(src.locator+' '+src.edition);
    save();return novel;
  }
  const targets=plans.map(p=>p.vocabulary||{lemma:p.form,form:p.form,sense:p.meaning,pos:'Unverified',tag:'',grammar:'Unverified',contrastForm:p.contrast});
  const lexicon=()=>({...data.inventory?.words,...db.extraWords});
  const sequences=lemma=>targets.flatMap((t,i)=>t.lemma===lemma?[i]:[]);
  const savedWords=()=>[...new Set([...targets.map(t=>t.lemma),...(data.legacy||[]).map(t=>t.lemma),...(db.entries||[]).map(x=>x.lemma)])];
  function remember(){
    const a=db.active;
    if(a && Number.isInteger(a.pi) && a.mode!=='overview'){
      db.bookmarks={...db.bookmarks,[a.pi]:{...a}};
    }
  }
  function resume(i){
    const saved=db.bookmarks?.[i];
    if(!saved||!voiceAvailable(i))return;
    const next=admittedResumption(plans,saved);
    switch(next.kind){
      case 'waiting':waiting(next.pi);return;
      case 'refused':refuse(next.pi);return;
      case 'study':study(next.pi,next.step,'resumed');return;
      case 'group':openGroup(next.pi,next.gi,'resumed');return;
      case 'question':db.active={pi:next.pi,gi:next.gi,mode:'question-study',part:0};save();draw();return;
      case 'task':taskStudy(next.pi,next.gi,next.id);return;
      // Randomness stays here, outside the pure resumption.
      case 'matching':db.active={pi:next.pi,mode:'matching',order:next.order,index:next.index,options:shuffled([0,1])};save();draw();return;
      case 'restore':db.active={...next.active};save();draw();return;
    }
  }
  function wordState(lemma,ids=sequences(lemma)){
    const events=db.events.filter(e=>ids.includes(e.pi));
    if(events.some(e=>e.type==='decision' && e.decision==='Advance' && plans[e.pi].groups[e.gi]?.level==='transfer'))return 'Transfer assessment completed on available material';
    if(events.some(e=>e.type==='decision' && e.decision==='Advance'))return 'Unaided comprehension demonstrated on available material';
    if(events.some(e=>e.type==='presented'))return 'Comprehension assessment in progress';
    if(events.some(e=>['study-play','picture-choice'].includes(e.type)))return 'Preparation in progress';
    return ids.length||(data.legacy||[]).some(r=>r.lemma===lemma)?'Learning material available':'Awaiting learning material';
  }
  function home(){
    remember();db.active=null;save();clear();node('h2','Vocabulary');
    node('p',location.protocol==='file:'?'Offline lookup uses the bundled morphology sample. You can save any encountered spelling.':'Enter a headword or the form you heard.');
    const label=node('label','Enter a Slovak word or form');const input=node('input',undefined,label);
    input.autocomplete='off';input.lang='sk';input.placeholder='otvoriť, otvorili, ruku…';
    const open=button('Look up word',async()=>{
      const spelling=input.value.trim().normalize('NFC').toLocaleLowerCase('sk');
      if(!spelling)return;
      open.disabled=true;
      let words=lexicon();
      if(location.protocol!=='file:'){
        try{
          notice.textContent='Checking the local morphology database…';
          const response=await fetch('/api/analysis?word='+encodeURIComponent(spelling));
          if(response.ok){
            const found=await response.json();
            db.extraWords={...db.extraWords,...found};words=lexicon();saveLibrary();
          }
        }catch{/* A static web server may have no morphology endpoint. */}
      }
      if(!open.isConnected)return;
      open.disabled=false;notice.textContent='';choices.replaceChildren();
      const analyses=Object.entries(words).flatMap(([lemma,forms])=>
        (Object.hasOwn(forms,spelling)?forms[spelling]:[]).map(tag=>({lemma,tag})));
      function select(lemma,tag){
        const entry={lemma,form:spelling,tag};
        db.entries=[...(db.entries||[]).filter(e=>JSON.stringify(e)!==JSON.stringify(entry)),entry];
        saveLibrary();overview(lemma,spelling,tag);
      }
      if(analyses.length===1){select(analyses[0].lemma,analyses[0].tag);return;}
      if(!analyses.length){select(spelling,'');return;}
      node('p','Choose the intended analysis for '+spelling+'.',choices);
      for(const {lemma,tag} of analyses)button(lemma+' · '+describeTag(tag),()=>select(lemma,tag),choices);
    });
    input.onkeydown=e=>{if(e.key==='Enter')open.click();};
    const choices=node('div'),list=node('section');
    function filter(){
      list.replaceChildren();
      for(const lemma of savedWords().sort((a,b)=>a.localeCompare(b,'sk'))){
        const q=input.value.trim().normalize('NFC').toLocaleLowerCase('sk');
        if(!lemma.includes(q) && !Object.keys(lexicon()[lemma]||{}).some(f=>f.includes(q)))continue;
        const entry=(db.entries||[]).filter(e=>e.lemma===lemma).at(-1);
        button(lemma,()=>overview(lemma,entry?.form,entry?.tag),list);
        node('span',wordState(lemma),list);
        for(const i of latestBookmark(sequences(lemma).filter(i=>playable(plans[i])),db.bookmarks||{},db.events))
          button('Continue learning',()=>resume(i),list,true).setAttribute('aria-label','Continue learning: '+lemma);
        node('br',undefined,list);
      }
    }
    input.oninput=()=>{choices.replaceChildren();filter();};filter();button('Inspect progress',history);
  }
  function overview(lemma,form,tag){
    remember();db.active={mode:'overview',lemma,form:form||'',tag:tag||''};save();draw();
  }
  function wordPage(a){
    const lemma=a.lemma,ids=sequences(lemma),entry=ids.length?targets[ids[0]]:null;
    const decks=(data.legacy||[]).filter(t=>t.lemma===lemma);
    const forms=Object.hasOwn(lexicon(),lemma)?lexicon()[lemma]:{};
    const form=a.form||entry?.form||decks[0]?.form||lemma,raw=a.tag||'';
    const matching=ids.filter(i=>targets[i].form===form && (!raw||coversAnalysis(targets[i],form,raw)));
    node('h2',lemma);node('p',entry?entry.pos+' · '+entry.sense:
      decks.length?decks[0].pos+' · '+decks[0].sense:Object.keys(forms).length?'Morphological entry · lexical senses awaiting investigation':'Encountered spelling · lemma and senses awaiting analysis');
    for(const i of ids){
      const p=plans[i],t=targets[i];
      node('p',t.form+' · '+t.grammar+' · contrast: '+t.contrastForm+' ('+t.contrastLemma+')');
      const source=node('details');node('summary','Published examples for '+t.form,source);
      for(const s of [p.source,...(p.additionalListening||[])]){node('p',s.text,source);node('small',s.edition+' · '+s.locator,source);}
    }
    const deckMatches=decks.filter(d=>d.form===form && (!raw||d.features===raw));
    for(const d of deckMatches){
      node('p',d.source.text);node('small',d.source.edition+' · '+d.source.locator);
      node('p',d.form+' · '+describeTag(d.features)+' · contrast: '+d.contrast);
      const clips=node('details');node('summary','Practise this deck group · '+d.numbers.length+' clips',clips);
      for(const n of d.numbers){const link=node('a','Clip '+n,clips);link.href='../'+d.deck+'/index.html#clip-'+n;node('span',' ',clips);}
    }
    const label=node('label','Practise another form or grammatical analysis');const picker=node('select',undefined,label);
    const cells=Object.entries(forms).flatMap(([f,tags])=>tags.map(t=>[f,t]));
    if(!cells.some(([f,t])=>f===form && (!raw||t===raw)))cells.unshift([form,raw]);
    const covered=analysisKeys(targets,ids);
    for(const [f,t] of cells){
      const available=covered.has(JSON.stringify([f,t]))||decks.some(d=>d.form===f && d.features===t);
      const option=node('option',f+' · '+describeTag(t)+' · '+(available?'learning material':'identified · awaiting exercises'),picker);
      option.value=JSON.stringify([f,t]);
      if(f===form && (t===raw||(!raw && t===(entry?.tag||decks[0]?.features))))option.selected=true;
    }
    picker.onchange=()=>overview(lemma,...JSON.parse(picker.value));
    node('small',data.inventory?.edition||'Source not recorded');node('p','Selected form: '+form+' · '+describeTag(raw||matching.map(i=>targets[i].tag)[0]||deckMatches[0]?.features));
    const shownTag=raw||matching.map(i=>targets[i].tag)[0]||'';
    const meaningRows=(data.coverage?.[lemma]?.rows||[]).filter(r=>r.form===form && r.tag===shownTag);
    const senseOf=Object.fromEntries((data.coverage?.[lemma]?.senses||[]).map(x=>[x.id,x]));
    // The element holding a coverage entry's label, appended to parent, and the reason of its status where there is
    // one, in the markup of its list (names): inside the label element or after it.
    const ROW_NAMES={reasonTag:'p',reasonClass:'coverage-reason',reasonInLabel:false};
    const WORD_NAMES={reasonTag:'span',reasonClass:'word-coverage-reason',reasonInLabel:true};
    function labelled(parent,tag,text,reason,names){
      const el=node(tag,text,parent);
      if(reason)node(names.reasonTag,reason,names.reasonInLabel?el:parent).className=names.reasonClass;
      return el;
    }
    for(const r of meaningRows){
      const sense=senseOf[r.sense]||{number:'',gloss:''},line=coverageLine(r);
      const row=node('section');row.className='meaning-coverage';
      row.setAttribute('data-sense',sense.number);row.setAttribute('data-status',r.status);
      node('strong',sense.number+'. '+sense.gloss,row);
      labelled(row,'p',line.label,line.reason,ROW_NAMES);
      if(line.basis)node('small',line.basis,row);
    }
    if(data.coverage?.[lemma]){
      // Every analysis of the word per meaning, then its out-of-scope forms, collapsed below the selected form.
      const whole=wordCoverage(data.coverage[lemma]),box=node('details');box.className='word-coverage';
      node('summary','Coverage of every form · '+whole.analyses.length+' analyses · '+whole.outOfScope.length+' out of scope',box);
      for(const a of whole.analyses){
        const part=node('section',undefined,box);part.className='form-coverage';
        part.setAttribute('data-form',a.form);part.setAttribute('data-tag',a.tag);
        node('strong',a.form+' · '+describeTag(a.tag),part);
        for(const x of a.rows){
          const el=labelled(part,'p',x.sense+'. '+x.gloss+' · '+x.label,x.reason,WORD_NAMES);
          el.className='word-coverage-row';el.setAttribute('data-meaning',x.sense);el.setAttribute('data-status',x.status);
        }
      }
      const outside=node('details',undefined,box);outside.className='out-of-scope';
      node('summary','Out of scope · '+whole.outOfScope.length+' forms',outside);
      // A row of a form listed outside the main list, with its attributes.
      const formRow=(parent,text,x,attributes)=>{
        const el=labelled(parent,'p',text,x.reason,WORD_NAMES);el.className='word-coverage-row';
        for(const [name,value] of Object.entries({'data-form':x.form,'data-tag':x.tag,...attributes,'data-status':x.status}))
          el.setAttribute(name,value);
      };
      for(const o of whole.outOfScope)formRow(outside,o.form+' · '+describeTag(o.tag)+' · '+o.label,o,{});
      if(whole.unattested.length){
        // The negated forms for which no published sentence was found, per meaning: excluded, not pending work.
        const excluded=node('details',undefined,box);excluded.className='unattested';
        node('summary','Excluded · no published sentence found · '+whole.unattested.length+' forms',excluded);
        for(const x of whole.unattested)
          formRow(excluded,x.form+' · '+describeTag(x.tag)+' · '+x.sense+'. '+x.gloss+' · '+x.label,x,{'data-meaning':x.sense});
      }
    }
    for(const i of matching){
      const p=plans[i],saved=db.bookmarks?.[i];
      node('h3',p.name);
      if(!playable(p)){node('p',WAITING_LINE);continue;}
      node('p',wordState(lemma,[i]));
      if(saved)button('Continue learning',()=>resume(i),view,true);
      button('Start learning',()=>study(i),view,!saved);
      if(!p.groups.length)node('p','Picture practice is available. Reviewed comprehension assessment is awaiting material.');
      const completed=new Set(db.events.filter(e=>e.type==='decision' && e.pi===i && e.decision==='Advance').map(e=>e.gi));
      if(p.groups.length)node('p',completed.size===p.groups.length?'All available assessment levels completed. Additional form and transfer coverage is open.':
        completed.size+' of '+p.groups.length+' assessment levels completed.');
      p.groups.forEach((g,gi)=>{
        const c=coverage(g,db.events.filter(e=>e.pi===i && e.gi===gi));
        const passed=completed.has(gi);
        node('p',levels[g.level]+(passed?' · level completed':' · level open')+' · seen '+c.seen+'/'+c.total+' · correct '+c.correct+' · unaided '+c.unaided);
        button(levels[g.level],()=>openGroup(i,gi));
      });
      if(!p.groups.some(g=>g.level==='transfer'))node('p','Unfamiliar-sentence assessment awaiting material.');
    }
    if(!matching.length && !deckMatches.length)node('p','No exercise sequence or verified published example linked to this analysis.');
    node('p',ids.length+' progressive sequence(s); '+decks.length+' published deck group(s). Full coverage of this word is still open.');
    if(!matching.length && !deckMatches.length){
      for(const i of ids)button('Practise '+targets[i].form+' · '+targets[i].sense,()=>overview(lemma,targets[i].form,targets[i].tag));
      const senseLabel=node('label','Meaning to investigate');const sense=node('input',undefined,senseLabel);
      const pos={S:'NOUN',V:'VERB',E:'ADP',A:'ADJ',D:'ADV',P:'PRON'}[raw[0]]||'Unverified';
      if(entry?.pos===pos)sense.value=entry.sense;
      button('Request learning material',()=>{
        const request={format:'word-request-v1',requestId:crypto.randomUUID(),needsAnalysis:!raw||!sense.value.trim(),lemma,form,sense:sense.value.trim()||'Sense requires investigation',pos,features:raw||'Analysis requires investigation'};
        db.requests=[...(db.requests||[]),request];saveLibrary();
        const link=node('a','Download construction request');link.href=URL.createObjectURL(new Blob([JSON.stringify(request,null,2)],{type:'application/json'}));link.download='word-request.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),60000);
        notice.textContent='Request saved. Import the download with builder/vocab request-file word-request.json.';
      });
      if(db.requests?.some(r=>r.lemma===lemma && r.form===form))node('p','Construction requested · awaiting authoring.');
    }
    button('My vocabulary',home);
  }
  function history(){
    clear();node('h2','Listening history');

    for(const [pi,p] of plans.entries()){
      const section=node('section');node('h3',p.name,section);
      const events=db.events.filter(r=>r.pi===pi && r.type==='result');
      const guided=db.events.filter(r=>r.pi===pi && r.type==='study-play').length;
      node('p',guided+' preparatory plays · '+events.filter(e=>e.evidence==='Unaided').length+' unaided assessments · '+events.filter(e=>e.evidence==='Assisted').length+' assisted assessments',section);
      for(const [issue,label] of Object.entries({Sound:'Auditory recognition',Inflection:'Inflected form',Sense:'Lexical meaning',Syntax:'Construction',Vocabulary:'Surrounding vocabulary',Statement:'Statement',Question:'Question',Instruction:'Instructions',Visual:'Visual context',Production:'Spoken response',Memory:'Memory',Recording:'Speech clarity',Ambiguity:'Ambiguity',Time:'Time',NovelContext:'New contexts'})){
        const count=events.filter(r=>r.issue===issue).length;if(count)node('p',label+': '+count+' reported difficulties.',section);
      }
      for(const [gi,g] of p.groups.entries()){
        const rows=events.filter(e=>e.gi===gi);
        node('p',levels[g.level]+': '+new Set(rows.map(r=>r.item)).size+'/'+g.items.length+' distinct items encountered.',section);
        if(rows.length){const detail=node('details',undefined,section);node('summary','Shortcut counterexamples encountered',detail);node('pre',JSON.stringify(seenCounterexamples(g,rows),null,2),detail);}
      }
      const transfer=events.filter(e=>e.firstTransfer);
      node('p','First-exposure transfer observations: '+transfer.length+'.',section);
    }
    button('My vocabulary',home);
  }
  function startMatching(pi){
    const trials=plans[pi].matching;
    db.active={pi,mode:'matching',order:shuffled(trials.map((_,i)=>i)),index:0,options:shuffled([0,1])};
    save();draw();
  }
  function matching(a,p){
    const trial=p.matching[a.order[a.index]],answered=Number.isInteger(a.choice);
    node('h2',p.name+' · picture practice');
    node('p','Example '+(a.index+1)+' of '+a.order.length);
    badge(answered?(a.choice===trial.key?'Good':'Miss'):undefined,view);
    node('p',trial.question);
    if(p.visual==='coat')node('p','Each arrow joins the beginning and end of one action. Select a whole sequence.');
    button('Hear expression',()=>play(trial.phrase,false,()=>{a.heard=true;save();}),view,true);
    for(const i of a.options){
      const option=button('',()=>{
        if(!a.heard){notice.textContent='Listen to the expression before choosing.';return;}
        a.choice=i;log('picture-choice',{phrase:trial.phrase,correct:i===trial.key});draw();signal(i===trial.key?'Good':'Miss');
      });
      picture(trial.images[i],option);
      option.setAttribute('aria-label',trial.labels[i]);option.disabled=answered;
      if(answered){
        if(i===a.choice)node('span','Your choice',option);
        if(i===trial.key)node('span','Correct choice',option);
      }
    }
    if(answered){
      node('p',trial.phrase).lang='sk';
      node('p',(a.choice===trial.key?'Correct.':'Incorrect.')+' Your answer: '+trial.labels[a.choice]+'. Correct answer: '+trial.labels[trial.key]+'.');
      if(a.index+1<a.order.length)button('Next example',()=>{
        db.active={pi:a.pi,mode:'matching',order:a.order,index:a.index+1,options:shuffled([0,1])};save();draw();
      });
      else node('p','Picture practice complete.');
    }
    button('Return to preparation',()=>study(a.pi));button('Word overview',()=>overview(targets[a.pi].lemma,targets[a.pi].form,targets[a.pi].tag));button('My vocabulary',home);
  }
  function showDecision(a,p){
      badge(a.result,view);
      const item=p.groups[a.gi].items.find(x=>x.id===a.item);
      node('p',item.statement);node('p',item.question);picture(item.image,view);
      node('p','Your answer: '+(a.answer||'(spoken)'));node('p','Model answer: '+item.answer);
      const alternatives=[...(item.alternatives||[]),...(item.counterexample?.alternatives||[])];
      if(alternatives.length)node('p','Also accepted: '+alternatives.join(' / '));
      button('Play model answer',()=>play(item.answer));
      button('Replay this prompt',()=>play(item.statement,false,()=>play(item.question)));
      node('p',a.reason);if(a.roundSummary)node('p',a.roundSummary);
      if(a.nextLabel==='Repeat the current group' && a.gi+1<p.groups.length)button('Try the next level manually',()=>openGroup(a.pi,a.gi+1));
      button(a.nextLabel,()=>{
        if(a.nextMode==='task'){taskStudy(a.pi,a.nextStep,a.taskId);return;}
        if(a.nextMode==='question'){db.active={pi:a.pi,gi:a.nextStep,mode:'question-study',part:0};save();draw();return;}
        if(a.nextMode==='study')study(a.pi,a.nextStep,'recommendation');else openGroup(a.pi,a.nextStep,'recommendation');
      },view,true);
      button('Return to preparation',()=>study(a.pi));button('Word overview',()=>overview(targets[a.pi].lemma,targets[a.pi].form,targets[a.pi].tag));button('Inspect progress',history);return;
    }

  // Authored material no review has admitted: its word overview, with the notice that nothing can be played yet.
  function waiting(pi){
    overview(targets[pi].lemma,targets[pi].form,targets[pi].tag);
    notice.textContent='Waiting for review: nothing from this material can be played until two independent assessments pass.';
  }
  // A state review does not admit opens its plan's preparation at step 0, with the notice that review is pending.
  function refuse(pi){
    db.active={pi,mode:'study',step:0};save();draw();
    notice.textContent='Independent group review is pending. Preparation is available.';
  }
  function draw(){
    if(!db.active){home();return;}
    if(!admits(plans,db.active)){
      // Restored bookmarks, migrated histories and saved steps all arrive here: preparation stays available,
      // except in authored material that no review has admitted yet.
      if(!playable(plans[db.active.pi]))waiting(db.active.pi);else refuse(db.active.pi);
      return;
    }
    clear();
    const a=db.active,p=plans[a.pi];
    if(a.mode==='overview'){wordPage(a);return;}
    if(a.mode==='matching'){matching(a,p);return;}
    if(a.mode==='study'){
      const st=p.steps[a.step],last=a.step===p.steps.length-1;
      node('h2',targets[a.pi].lemma+' · '+p.form);node('p','Preparation · expression '+(a.step+1)+' of '+p.steps.length);
      const card=node('section');
      let contrastSelected=false;
      function hear(contrast){
        contrastSelected=contrast;
        if(last)markSource(p.source);
        log('study-play',{contrast,voice:db.voice||'lili',speed:db.speed});play(contrast?st.contrast:st.text);
        refreshDisclosures();
        const pic=(!p.matching || a.step===0) && p.prepPictures?.[Number(contrast)];scene.replaceChildren();picture(pic,scene);
      }
      replayStudy=()=>hear(contrastSelected);
      button('Hear expression',()=>hear(false),card,true);button('Hear contrast',()=>hear(true),card);
      const scene=node('div',undefined,card);
      if(p.visual==='layers'){node('p','Look at the dot’s position relative to the bar.',card);}
      // These disclosures belong to the study card. Assessment builds a fresh view.
      function disclosure(label,action,getText){
        const toggle=button('',()=>{
          db[action]=!db[action];
          if(db[action])log('study-help',{action});else save();
          update();
        },card);
        const panel=node('p',undefined,card);panel.id='study-'+action;
        if(action==='transcript')panel.lang='sk';
        toggle.setAttribute('aria-controls',panel.id);
        function update(){
          const open=Boolean(db[action]);
          if(open && last && action==='transcript')markSource(p.source);
          toggle.textContent=(open?'Hide ':'Show ')+label;
          toggle.setAttribute('aria-expanded',String(open));
          panel.hidden=!open;panel.textContent=open?getText():'';
        }
        update();return update;
      }
      const meaning=disclosure('meaning','meaning',()=>contrastSelected?st.contrastMeaning:st.meaning);
      const transcript=disclosure('Slovak','transcript',()=>contrastSelected?st.contrast:st.text);
      function refreshDisclosures(){meaning();transcript();}
      if(a.step>0)button('Shorter expression',()=>study(a.pi,a.step-1));
      if(!last)button('Expand expression',()=>study(a.pi,a.step+1));
      if(p.matching){
        button('Choose the matching picture',()=>startMatching(a.pi));
        if(!last)button('Practice the full published sentence',()=>study(a.pi,p.steps.length-1));
        for(const src of p.additionalListening)button('Hear another published sentence',()=>{markSource(src);play(src.text);});
      }
      p.groups.forEach((g,gi)=>button(levels[g.level],()=>openGroup(a.pi,gi)));
      button('Word overview',()=>overview(targets[a.pi].lemma,targets[a.pi].form,targets[a.pi].tag));button('My vocabulary',home);return;
    }
    if(a.mode==='task-study'){
      const g=p.groups[a.gi],task=g.tasks.find(t=>t.id===a.id)||g.tasks[0];
      node('h2','Practice the instructions');node('p',task.task);
      task.phrases.forEach((phrase,index)=>button(index===task.phrases.length-1?'Hear instruction':'Hear part '+(index+1),()=>play(phrase)));
      const help=node('details');node('summary','Slovak and English meaning',help);
      node('p',task.phrases.at(-1),help).lang='sk';node('p',task.meaning,help);
      if(task.id==='successive-states'||task.id==='property'||task.id==='simultaneous-scenes')picture(g.pairs[0].image,view);
      button('Return to listening',()=>openGroup(a.pi,a.gi,'after instructions',true));
      button('Word overview',()=>overview(targets[a.pi].lemma,targets[a.pi].form,targets[a.pi].tag));button('My vocabulary',home);return;
    }
    if(a.mode==='question-study'){
      const segments=p.groups[a.gi].questionPreparation,part=segments[a.part];
      node('h2','Prepare the assessment question');
      node('p','Practice the wording before hearing the statement.');
      const card=node('section');node('p',part.text,card).lang='sk';node('p',part.meaning,card);
      replayStudy=()=>play(part.text);button('Hear question phrase',replayStudy,card,true);
      function move(index){a.part=index;save();draw();play(segments[index].text);}
      if(a.part>0)button('Previous phrase',()=>move(a.part-1));
      if(a.part+1<segments.length)button('Next phrase',()=>move(a.part+1));
      else button('Start assessment',()=>{
        db.knownQuestions=[...new Set([...(db.knownQuestions||[]),part.text])];
        openGroup(a.pi,a.gi,'after question preparation',true);
      });
      button('Word overview',()=>overview(targets[a.pi].lemma,targets[a.pi].form,targets[a.pi].tag));button('My vocabulary',home);return;
    }
    if(a.mode==='decision'){groupProgress(a,p.groups[a.gi],view);showDecision(a,p);return;}
    const g=p.groups[a.gi],e=g.items.find(x=>x.id===a.item);
    node('h2','Listening assessment');
    const updateProgress=groupProgress(a,g,view);badge(undefined,view);
    const card=node('section');picture(e.image,card);
    if(p.visual==='coat')node('p',e.id.startsWith('control')
      ? 'Look at the coat in either panel.'
      : g.direction,card);
    if(p.visual==='layers' && !e.id.startsWith('control'))node('p',g.direction,card);
    function markPromptSource(){
      return e.statement===g.source.text.replace(/^[ “«]+|[ ”»]+$/gu,'') && markSource(g.source);
    }
    function listen(slow){
      if(a.heard || slow)aid(slow?'slower':'replay');
      if(!a.heard){
        const fresh=markPromptSource();
        checkpoint({heard:true,firstSource:fresh});
        log('presented',{voice:db.voice||'lili',rate:db.speed,interval:db.pause});
        updateProgress();if(db.speed!=='normal')aid('reduced rate');
      }
      play(e.statement,slow,()=>play(e.question,slow,()=>{
        checkpoint({completePrompt:true});log('prompt-complete');
        const token=playback;notice.textContent='Choose or enter your answer.';
        setTimeout(()=>{if(token===playback)notice.textContent='Choose or enter your answer.';},db.pause*1000);
      }));
    }
    {
      button(a.heard?'Replay prompt':'Play prompt',()=>listen(false),card,true);
      const transcript=button('Show prompt text',()=>{
        const open=panel.hidden;panel.hidden=!open;
        transcript.textContent=open?'Hide prompt text':'Show prompt text';
        transcript.setAttribute('aria-expanded',String(open));
        if(open){markPromptSource();aid('written prompt');}
      },card);
      transcript.setAttribute('aria-expanded','false');
      const panel=node('div',undefined,card);panel.hidden=true;
      node('p','Statement: '+e.statement,panel);node('p','Question: '+e.question,panel);
      const help=node('details',undefined,card);node('summary','Listening assistance',help);
      const reveal=(name,text)=>{aid(name);notice.textContent=text;};
      for(const task of g.tasks||[])button(task.task,()=>{aid('task practice');taskStudy(a.pi,a.gi,task.id);},help);
      if(selectedVoice().speeds.careful)button('Slower prompt',()=>listen(true),help);
      for(const [label,text] of [['Statement',e.statement],['Question',e.question],['Focus phrase',p.steps[1].text],['Isolated word',p.form]]){
        button('Play '+label.toLowerCase(),()=>{aid(label);if(text===e.statement)markPromptSource();play(text);},help);
      }
      button('Show written word',()=>reveal('word',p.form),help);button('Show written phrase',()=>reveal('phrase',p.steps[1].text),help);

      if(p.statementMeanings?.[e.statement])button('Show statement meaning',()=>reveal('meaning',p.statementMeanings[e.statement]),help);
      const response=node('input',undefined,card);response.type='text';response.autocomplete='off';
      response.placeholder='Type your answer and press Enter';response.setAttribute('aria-label','Your Slovak answer');
      function submit(choice){
        if(!a.completePrompt){notice.textContent='Hear the complete statement and question before answering.';return;}
        const typed=typeof choice==='string'?choice:response.value.trim();
        checkpoint({answer:typed,locked:true});log('response',{value:typed,method:typeof choice==='string'?'choice':typed?'typed':'spoken'});
        if(typed){
          const result=typedResult(typed,e);
          const feedback={Good:'Correct.',Miss:'Incorrect.',Uncertain:'I couldn’t verify that wording.'}[result];
          finish(result,'NoIssue',feedback+' Your answer: '+typed+' · Model answer: '+e.answer);
        }else {modelAnswer();play(e.answer);}
      }
      if(['Áno.','Nie.'].includes(e.answer)){
        for(const choice of ['Áno.','Nie.'])button(choice,()=>submit(choice),card,true);
      }
      const submitButton=button('Hear the model answer',submit,card);
      response.oninput=()=>{submitButton.textContent=response.value.trim()?'Check typed answer':'Hear the model answer';};
      response.onkeydown=event=>{if(event.key==='Enter' && !event.isComposing){event.preventDefault();submit();}};
    }
    function modelAnswer(){
      for(const el of card.querySelectorAll('button,input'))el.disabled=true;
      node('p','Model answer: '+e.answer,card);
      button('Replay answer',()=>play(e.answer),card);button('Replay full exercise',()=>play(e.statement,false,()=>play(e.question,false,()=>{
        const token=playback;setTimeout(()=>{if(token===playback)play(e.answer);},db.pause*1000);
      })),card);
      const download=selectedVoice()===data.audio?e.full:selectedVoice().full?.[e.full];
      if(download){
        const link=node('a','Download at Normal speed ('+data.pause+' s pause)',card);
        link.href='media/'+download;link.download='exercise.mp3';
      }
      const issue=node('select',undefined,card);issue.setAttribute('aria-label','What made this difficult?');
      for(const [v,t] of Object.entries({NoIssue:'Cause unknown or no specific difficulty',Question:'Understanding the question',Instruction:'Understanding the instructions',Visual:'Reading the picture',Statement:'Understanding the statement',Production:'Formulating a spoken answer',Sound:'Recognizing the sound',Sense:'Meaning',Inflection:'Word form',Vocabulary:'Surrounding vocabulary',Syntax:'Syntax',Memory:'Remembering details',Time:'Response time',Ambiguity:'Ambiguous exercise',Recording:'Audio quality',NovelContext:'Unfamiliar context'})){
        const opt=node('option',t,issue);opt.value=v;
      }
      for(const [result,label] of [['Good','Correct'],['Miss','Incorrect'],['Uncertain','Unsure']])button(label,()=>finish(result,issue.value),card);
    }
    if(a.locked)modelAnswer();
    button('Return to preparation',()=>study(a.pi));button('Word overview',()=>overview(targets[a.pi].lemma,targets[a.pi].form,targets[a.pi].tag));button('My vocabulary',home);
  }
  function finish(result,issue,feedback=''){
    const a=db.active,p=plans[a.pi],g=p.groups[a.gi],round=db.rounds[a.pi+'/'+a.gi];
    const evidence=a.aids?.length?'Assisted':'Unaided';
    log('result',{result,issue,evidence,reportedTargetDifficulty:!a.item.startsWith('control') && ['Sound','Sense','Inflection'].includes(issue),firstTransfer:g.level==='transfer' && a.item.endsWith('a') && a.firstSource && evidence==='Unaided'});
    round.remaining=round.remaining.filter(i=>i!==a.item);
    const records=db.events.filter(r=>r.type==='result' && r.pi===a.pi && r.gi===a.gi && r.round===a.round);
    const {complete,enough}=assessRound(g,records,db.threshold);
    const bool=x=>x?'True':'False';
    const control=a.item.startsWith('control');
    const addressedIssue=control && result!=='Good' && ['Sound','Sense','Inflection','Vocabulary','Syntax','Statement'].includes(issue)
      ? 'Instruction' : issue;
    const decision=policy[[evidence,result,bool(enough),bool(complete),addressedIssue].join(',')];
    const moves={PrepareQuestion:[g.questionPreparation?.length?'question':'group',a.gi,'Practice the question separately.'],
      PrepareTask:[g.tasks?.length?'task':'group',a.gi,'Practice interpreting the task separately.'],Focus:['study',0,'Hear the distinguishing sound and phrase again.'],
      Shorten:['study',1,'Return to a shorter expression. The surrounding sentence may be the difficulty.'],
      Flag:['group',a.gi,'Review the reported ambiguity or recording concern; no mastery inference.'],
      AdjustPause:['group',a.gi,'Increase the response interval in settings and continue.'],
      MoreContexts:['group',a.gi,'Continue with contextual variation.'],
      Advance:['group',Math.min(a.gi+1,p.groups.length-1),a.gi+1<p.groups.length?'The complete group was heard, with varied unaided successes. Try the next level.':'This group is complete. More independent sources are needed for stronger transfer evidence.'],
      ContinueGroup:['group',a.gi,'Continue the shuffled group, including its counterexamples.'],
      RepeatGroup:['group',a.gi,'Practice at this level again; sufficient varied unaided evidence is still missing.']};
    const [mode,step,recommendation]=moves[decision];
    const end=decision==='Advance' && a.gi===p.groups.length-1;
    const reason=end?'Final available level completed. This sequence has no further reviewed level. Coverage of the form and word remains open.':
      complete?(enough?'Level completed. ':'All permutations encountered. The unaided advancement criterion is still open. ')+recommendation:recommendation;log('decision',{decision,threshold:db.threshold,complete,enough,reason});
    db.active={pi:a.pi,gi:a.gi,item:a.item,mode:'decision',roundSummary:complete?('This round: '+records.filter(r=>r.result==='Good').length+'/'+g.items.length+' correct; '+records.filter(r=>r.result==='Good' && r.evidence==='Unaided').length+'/'+g.items.length+' correct unaided.'):undefined,answer:a.answer,result,feedback:feedback||({Good:'Correct.',Miss:'Incorrect.',Uncertain:'Unsure.'}[result]+' Your answer: '+(a.answer||'(spoken)')+' · Model answer: '+g.items.find(e=>e.id===a.item).answer),nextMode:mode,nextStep:step,taskId:g.items.find(e=>e.id===a.item)?.grounding?.task||g.tasks?.[0]?.id,reason,nextLabel:mode==='study'?'Hear shorter material' :mode==='group'?(step>a.gi?(p.groups[step].level==='transfer'?'Test with unfamiliar sentences':'Continue to a more difficult level'):complete?'Repeat the current group':'Attempt the next exercise'):'Practise the question or instructions'};save();
    signal(result);
    // Keep the submitted controls in place while appending feedback underneath.
    for(const el of view.querySelectorAll('button,input,select'))el.disabled=true;
    const oldProgress=view.querySelector('.coverage');
    if(oldProgress){const holder=document.createElement('div');groupProgress(a,g,holder);oldProgress.replaceWith(holder.firstChild);}
    showDecision(db.active,p);

  }
  $('cue-volume').value=String(db.cueVolume??.65);
  $('cue-volume').oninput=()=>{db.cueVolume=Number($('cue-volume').value);save();};
  $('feedback-sound').checked=db.feedbackSound!==false;
  $('feedback-sound').onchange=()=>{db.feedbackSound=$('feedback-sound').checked;save();};
  const voiceSelect=$('voice');
  for(const [key,voice] of Object.entries(data.audio.voices||{})){
    const option=node('option',voice.label,voiceSelect);option.value=key;
  }
  $('voice-label').hidden=!Object.keys(data.audio.voices||{}).length;
  if(db.voice!=='lili' && !data.audio.voices?.[db.voice]){const missing=node('option','Saved voice unavailable',voiceSelect);missing.value=db.voice;}
  voiceSelect.value=db.voice;
  function refreshSpeeds(){
    for(const option of document.querySelectorAll('#speeds input')){
      option.disabled=!selectedVoice().speeds[option.value];
      option.checked=option.value===db.speed;
    }
  }
  voiceSelect.onchange=()=>{
    const candidate=data.audio.voices?.[voiceSelect.value];
    if(Number.isInteger(db.active?.pi) && candidate && !candidate.paths.includes(plans[db.active.pi].name)){
      notice.textContent='This voice preview covers '+candidate.paths.join(', ')+'.';
      voiceSelect.value=db.voice||'lili';return;
    }
    db.voice=voiceSelect.value;try{localStorage.setItem(voiceKey,db.voice);}catch{}
    if(!selectedVoice().speeds[db.speed])db.speed='normal';
    log('setting',{field:'voice',value:db.voice});refreshSpeeds();draw();
  };
  refreshSpeeds();
  for(const option of document.querySelectorAll('#speeds input')){
    option.checked=option.value===db.speed;
    option.onchange=()=>{
      db.speed=option.value;log('setting',{field:'speed',value:db.speed});
      if(replayStudy)replayStudy();
    };
  }
  for(const [field,id,min,max] of [['pause','pause',.25,60],['threshold','threshold',2,4]]){
    $(id).value=db[field];$(id).onchange=()=>{const n=Number($(id).value);if(Number.isFinite(n)&&n>=min&&n<=max){db[field]=n;log('setting',{field,value:n});}else $(id).value=db[field];};
  }
  $('export').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({version:data.version,...db},null,2)],{type:'application/json'}));a.download='listening-history.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);};
  // Always open on My vocabulary; home() keeps any unfinished exercise as a bookmark.
  home();
}
