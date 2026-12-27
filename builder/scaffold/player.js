'use strict';
// Pure scoring is shared by the file-based browser player and regression tests.
function assessRound(group, records, threshold) {
  const latest = new Map(records.map(e => [e.item,e]));
  const successful = group.items.filter(x => {
    const r = latest.get(x.id);
    return r && r.result === 'Good' && r.evidence === 'Unaided';
  });
  const main = successful.filter(x => x.id !== 'control');
  const successes=new Set(successful.map(x=>x.id));
  const challenged=Object.values(group.probes).filter(s=>s.Correct?.length && s.Wrong?.length);
  const defeated=challenged.every(s=>s.Wrong.some(counter=>successes.has(counter.item)));
  return {complete: group.items.every(x => latest.has(x.id)),
    enough: defeated && successful.some(x => x.id === 'control') && main.length >= threshold &&
      new Set(main.map(x => x.id.slice(0,-1))).size >= 2 &&
      new Set(main.map(x => x.id.slice(-1))).size >= 2};
}
function seenCounterexamples(group, records) {
  const seen = new Set(records.map(r=>r.item));
  return Object.fromEntries(Object.entries(group.probes).map(([name,p]) =>
    [name,(p.Wrong || []).filter(x=>seen.has(x.item)).map(x=>x.item)]));
}
if (typeof module !== 'undefined') module.exports = {assessRound,seenCounterexamples};
if (typeof window !== 'undefined') start(window.LESSONS);
function start(data) {
  const {plans,policy}=data, storage='slovak-paths-'+data.version;
  const $=id=>document.getElementById(id), view=$('view'), notice=$('notice');
  const init={events:[], rounds:{}, active:null, assisted:[], speed:'normal',pause:data.pause,threshold:2,seenSources:[]};
  let db;
  try { db=JSON.parse(localStorage.getItem(storage)) || init; }
  catch(e){notice.textContent='Browser history is unavailable. Export your history before closing.';db=init;}
  let sound=null, playback=0, replayStudy=null;
  function save(){try{localStorage.setItem(storage,JSON.stringify(db));}catch(e){notice.textContent='History could not be saved. Use Export learning history.';}}
  function log(type,extra={}){db.events.push({type,time:new Date().toISOString(),...db.active,...extra});save();}
  function stop(){playback++;if(sound){sound.pause();sound=null;}}
  function play(text,slow=false,next=null,complete=false){
    stop();const profile=data.audio.speeds[slow?'careful':db.speed];
    const name=complete?text:profile.assets[text];sound=new Audio('media/'+name);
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
    for(const [id,attempt] of Object.entries(db.attempts||{})){
      if(id.split('/')[0]===String(pi) && attempt.heard && !attempt.locked){
        attempt.aids=[...(attempt.aids||[]),'returned to preparation'];
      }
    }
    db.active={pi,mode:'study',step};log('navigate',{reason});draw();
  }
  function openGroup(pi,gi,reason='manual',prepared=false){
    const g=plans[pi].groups[gi],key=pi+'/'+gi;
    if(!g.reviewed){notice.textContent='Independent group review is pending. Preparation is available.';return;}
    if(g.questionPreparation?.length && !prepared && !db.rounds[key]?.remaining.length){
      db.active={pi,gi,mode:'question-study',part:0};log('question-preparation');draw();return;
    }
    if(!db.rounds[key] || db.rounds[key].remaining.length===0){
      db.rounds[key]={number:(db.rounds[key]?.number||0)+1,remaining:shuffled(g.items.map(x=>x.id))};
    }
    const round=db.rounds[key],item=round.remaining[0];
    // Keep assistance on interrupted attempts. Returning from guided study is
    // recorded as prior exposure, even if this particular trial is unaided.
    const previous=db.attempts?.[key+'/'+round.number+'/'+item];
    db.active={pi,gi,mode:'assessment',round:round.number,item,...previous};log('navigate',{reason});draw();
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
  function home(){
    db.active=null;save();clear();node('h2','Choose a listening path');
    plans.forEach((p,i)=>button(p.name,()=>study(i)));
    node('p','Start with the sound, or try a group without preparation.');
    const eligible=plans.map((p,i)=>i).filter(i=>plans[i].groups[0].reviewed);
    if(eligible.length)button('Try a blind group',()=>openGroup(eligible[Math.floor(Math.random()*eligible.length)],0),view,true);
    button('Inspect progress',history);
  }
  function history(){
    clear();node('h2','Listening history');
    for(const [pi,p] of plans.entries()){
      const section=node('section');node('h3',p.name,section);
      const events=db.events.filter(r=>r.pi===pi && r.type==='result');
      const guided=db.events.filter(r=>r.pi===pi && r.type==='study-play').length;
      node('p',guided+' preparatory plays · '+events.filter(e=>e.evidence==='Unaided').length+' unaided assessments · '+events.filter(e=>e.evidence==='Assisted').length+' assisted assessments',section);
      for(const [issue,label] of Object.entries({Sound:'Auditory recognition',Inflection:'Inflected form',Sense:'Lexical meaning',Syntax:'Sentence comprehension',NovelContext:'New contexts'})){
        const count=events.filter(r=>r.issue===issue).length;if(count)node('p',label+': '+count+' reported difficulties.',section);
      }
      for(const [gi,g] of p.groups.entries()){
        const rows=events.filter(e=>e.gi===gi);
        node('p',g.level+': '+new Set(rows.map(r=>r.item)).size+'/'+g.items.length+' distinct items encountered.',section);
        if(rows.length){const detail=node('details',undefined,section);node('summary','Shortcut counterexamples encountered',detail);node('pre',JSON.stringify(seenCounterexamples(g,rows),null,2),detail);}
      }
      const transfer=events.filter(e=>e.firstTransfer);
      node('p','First-exposure transfer observations: '+transfer.length+'.',section);
    }
    button('Back to paths',home);
  }
  function draw(){
    if(!db.active){home();return;}clear();
    const a=db.active,p=plans[a.pi];
    if(a.mode==='study'){
      const st=p.steps[a.step],last=a.step===p.steps.length-1;
      node('h2',p.name);node('p','Preparation · expression '+(a.step+1)+' of '+p.steps.length);
      const card=node('section');
      let contrastSelected=false;
      function hear(contrast){
        contrastSelected=contrast;
        if(last)markSource(p.source);
        log('study-play',{contrast,speed:db.speed});play(contrast?st.contrast:st.text);
        refreshDisclosures();
        const pic=p.prepPictures?.[Number(contrast)];scene.replaceChildren();picture(pic,scene);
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
      p.groups.forEach((g,gi)=>button('Try '+g.level+' group',()=>openGroup(a.pi,gi)));
      button('Other paths',home);return;
    }
    if(a.mode==='question-study'){
      const segments=p.groups[a.gi].questionPreparation,part=segments[a.part];
      node('h2','Prepare the assessment question');
      node('p','Read the coat pictures from left to right as one action. You will hear a statement and decide whether the pictured action matches.');
      const card=node('section');node('p',part.text,card).lang='sk';node('p',part.meaning,card);
      replayStudy=()=>play(part.text);button('Hear question phrase',replayStudy,card,true);
      function move(index){a.part=index;save();draw();play(segments[index].text);}
      if(a.part>0)button('Previous phrase',()=>move(a.part-1));
      if(a.part+1<segments.length)button('Next phrase',()=>move(a.part+1));
      else button('Start assessment',()=>openGroup(a.pi,a.gi,'after question preparation',true));
      button('Other paths',home);return;
    }
    if(a.mode==='decision'){
      node('h2','Next listening step');node('p',a.reason);
      button(a.nextLabel,()=>a.nextMode==='study'?study(a.pi,a.nextStep,'recommendation'):openGroup(a.pi,a.nextStep,'recommendation'),view,true);
      button('Choose another level',()=>study(a.pi));button('Inspect progress',history);return;
    }
    const g=p.groups[a.gi],e=g.items.find(x=>x.id===a.item);
    node('h2','Listening assessment');
    const card=node('section');picture(e.image,card);
    if(p.visual==='coat')node('p',e.id==='control'
      ? 'Look at the hook itself in either panel. The same hook appears in both.'
      : 'Read left to right. The two panels show the beginning and end of one action.',card);
    function listen(slow){
      if(a.heard || slow)aid(slow?'slower':'replay');
      if(!a.heard){
        const fresh=a.item!=='control' && markSource(g.source);
        checkpoint({heard:true,firstSource:fresh});
        log('presented',{rate:db.speed,interval:db.pause});
        if(db.speed!=='normal')aid('reduced rate');
      }
      play(e.statement,slow,()=>play(e.question,slow,()=>{
        checkpoint({completePrompt:true});log('prompt-complete');
        const token=playback;notice.textContent='Answer aloud now.';
        setTimeout(()=>{if(token===playback)notice.textContent='Record your answer before hearing the model.';},db.pause*1000);
      }));
    }
    if(!a.locked){
      button(a.heard?'Replay prompt':'Play prompt',()=>listen(false),card,true);
      const help=node('details',undefined,card);node('summary','Listening assistance',help);
      const reveal=(name,text)=>{aid(name);notice.textContent=text;};
      button('Slower prompt',()=>listen(true),help);
      for(const [label,text] of [['Statement',e.statement],['Question',e.question],['Focus phrase',p.steps[1].text],['Isolated sound',p.form]]){
        button(label,()=>{aid(label);markSource(g.source);play(text);},help);
      }
      button('Written word',()=>reveal('word',p.form),help);button('Written phrase',()=>reveal('phrase',p.steps[1].text),help);
      button('Transcript',()=>{markSource(g.source);reveal('transcript',e.statement+' '+e.question);},help);
      if(p.statementMeanings?.[e.statement])button('Statement meaning',()=>reveal('meaning',p.statementMeanings[e.statement]),help);
      const response=node('textarea',undefined,card);response.placeholder='Optional transcription of your spoken answer';response.setAttribute('aria-label','Your answer');
      button('Save response and hear answer',()=>{
        if(!a.completePrompt){notice.textContent='Hear the complete statement and question before recording a response. Replay the prompt if interrupted.';return;}
        checkpoint({answer:response.value,locked:true});log('response',{value:response.value});draw();play(e.answer);
      },card);
    }else{
      node('p','Model answer: '+e.answer,card);
      button('Replay answer',()=>play(e.answer),card);button('Replay full exercise',()=>play(e.statement,false,()=>play(e.question,false,()=>{
        const token=playback;setTimeout(()=>{if(token===playback)play(e.answer);},db.pause*1000);
      })),card);
      const link=node('a','Complete MP3 ('+data.pause+' s pause)',card);link.href='media/'+e.full;link.download='exercise.mp3';
      const issue=node('select',undefined,card);issue.setAttribute('aria-label','What made this difficult?');
      for(const [v,t] of Object.entries({NoIssue:'No specific difficulty',Sound:'Recognizing the sound',Sense:'Meaning',Inflection:'Word form',Vocabulary:'Surrounding vocabulary',Syntax:'Syntax',Memory:'Remembering details',Time:'Response time',Ambiguity:'Ambiguous exercise',Recording:'Audio quality',NovelContext:'Unfamiliar context'})){
        const opt=node('option',t,issue);opt.value=v;
      }
      for(const [result,label] of [['Good','Correct'],['Miss','Incorrect'],['Uncertain','Unsure']])button(label,()=>finish(result,issue.value),card);
    }
    button('Return to preparation',()=>study(a.pi));button('Other paths',home);
  }
  function finish(result,issue){
    const a=db.active,p=plans[a.pi],g=p.groups[a.gi],round=db.rounds[a.pi+'/'+a.gi];
    const evidence=a.aids?.length?'Assisted':'Unaided';
    log('result',{result,issue,evidence,firstTransfer:g.level==='transfer' && a.item.endsWith('a') && a.firstSource && evidence==='Unaided'});
    round.remaining=round.remaining.filter(i=>i!==a.item);
    const records=db.events.filter(r=>r.type==='result' && r.pi===a.pi && r.gi===a.gi && r.round===a.round);
    const {complete,enough}=assessRound(g,records,db.threshold);
    const bool=x=>x?'True':'False';
    const decision=policy[[evidence,result,bool(enough),bool(complete),issue].join(',')];
    const moves={Focus:['study',0,'Hear the distinguishing sound and phrase again.'],
      Shorten:['study',1,'Return to a shorter expression. The surrounding sentence may be the difficulty.'],
      Flag:['group',a.gi,'Review the reported ambiguity or recording concern; no mastery inference.'],
      AdjustPause:['group',a.gi,'Increase the response interval in settings and continue.'],
      MoreContexts:['group',a.gi,'Continue with contextual variation.'],
      Advance:['group',Math.min(a.gi+1,p.groups.length-1),a.gi+1<p.groups.length?'The complete group was heard, with varied unaided successes. Try the next level.':'This group is complete. More independent sources are needed for stronger transfer evidence.'],
      ContinueGroup:['group',a.gi,'Continue the shuffled group, including its counterexamples.'],
      RepeatGroup:['group',a.gi,'Practice at this level again; sufficient varied unaided evidence is still missing.']};
    const [mode,step,reason]=moves[decision];log('decision',{decision,threshold:db.threshold,complete,enough,reason});
    db.active={pi:a.pi,mode:'decision',nextMode:mode,nextStep:step,reason,nextLabel:mode==='study'?'Hear shorter material':'Continue practice'};save();draw();
  }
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
  draw();
}
