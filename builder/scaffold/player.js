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
if (typeof module !== 'undefined') module.exports = {assessRound,seenCounterexamples,typedResult};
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
  const selectedVoice=()=>data.audio.voices?.[db.voice]||data.audio;
  function voiceAvailable(pi){
    const paths=selectedVoice().paths;
    if(!paths||paths.includes(plans[pi].name))return true;
    notice.textContent='This voice is available for '+paths.join(', ')+'. Choose Lili for the other paths.';
    return false;
  }
  function play(text,slow=false,next=null,complete=false){
    stop();const profile=selectedVoice().speeds[slow?'careful':db.speed];
    const name=complete?text:profile?.assets[text];
    if(!name){notice.textContent='This recording is unavailable for the selected voice and speed.';return;}
    sound=new Audio('media/'+name);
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
    if(!voiceAvailable(pi))return;
    for(const [id,attempt] of Object.entries(db.attempts||{})){
      if(id.split('/')[0]===String(pi) && attempt.heard && !attempt.locked){
        attempt.aids=[...(attempt.aids||[]),'returned to preparation'];
      }
    }
    db.active={pi,mode:'study',step};log('navigate',{reason});draw();
  }
  function openGroup(pi,gi,reason='manual',prepared=false){
    if(!voiceAvailable(pi))return;
    const g=plans[pi].groups[gi],key=pi+'/'+gi;
    if(!g.reviewed){notice.textContent='Independent group review is pending. Preparation is available.';return;}
    if(g.questionPreparation?.length && !prepared && !db.knownQuestions?.includes(g.questionPreparation.at(-1).text) && !db.rounds[key]?.remaining.length){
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
  function home(){
    db.active=null;save();clear();node('h2','Choose a listening path');
    plans.forEach((p,i)=>button(p.name,()=>study(i)));
    node('p','Start with the sound, or try a group without preparation.');
    const eligible=plans.map((p,i)=>i).filter(i=>plans[i].groups[0]?.reviewed && (!selectedVoice().paths||selectedVoice().paths.includes(plans[i].name)));
    if(eligible.length)button('Start a listening assessment without preparation',()=>openGroup(eligible[Math.floor(Math.random()*eligible.length)],0,'blind',true),view,true);
    button('Inspect progress',history);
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
    button('Back to paths',home);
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
    node('p',trial.question);
    if(p.visual==='coat')node('p','Each arrow joins the beginning and end of one action. Select a whole sequence.');
    button('Hear expression',()=>play(trial.phrase,false,()=>{a.heard=true;save();}),view,true);
    for(const i of a.options){
      const option=button('',()=>{
        if(!a.heard){notice.textContent='Listen to the expression before choosing.';return;}
        a.choice=i;log('picture-choice',{phrase:trial.phrase,correct:i===trial.key});draw();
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
    button('Return to preparation',()=>study(a.pi));button('Other paths',home);
  }
  function draw(){
    if(!db.active){home();return;}clear();
    const a=db.active,p=plans[a.pi];
    if(a.mode==='matching'){matching(a,p);return;}
    if(a.mode==='study'){
      const st=p.steps[a.step],last=a.step===p.steps.length-1;
      node('h2',p.name);node('p','Preparation · expression '+(a.step+1)+' of '+p.steps.length);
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
      button('Other paths',home);return;
    }
    if(a.mode==='task-study'){
      const g=p.groups[a.gi],task=g.tasks.find(t=>t.id===a.id)||g.tasks[0];
      node('h2','Practice the instructions');node('p',task.task);
      task.phrases.forEach((phrase,index)=>button(index===task.phrases.length-1?'Hear instruction':'Hear part '+(index+1),()=>play(phrase)));
      const help=node('details');node('summary','Slovak and English meaning',help);
      node('p',task.phrases.at(-1),help).lang='sk';node('p',task.meaning,help);
      if(task.id==='successive-states'||task.id==='property'||task.id==='simultaneous-scenes')picture(g.pairs[0].image,view);
      button('Return to listening',()=>openGroup(a.pi,a.gi,'after instructions',true));
      button('Other paths',home);return;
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
      button('Other paths',home);return;
    }
    if(a.mode==='decision'){
      node('h2','Answer feedback');
      const item=p.groups[a.gi].items.find(x=>x.id===a.item);
      node('p',item.statement);node('p',item.question);picture(item.image,view);
      node('p',a.feedback);node('p',a.reason);
      button(a.nextLabel,()=>{
        if(a.nextMode==='task'){taskStudy(a.pi,a.nextStep,a.taskId);return;}
        if(a.nextMode==='question'){db.active={pi:a.pi,gi:a.nextStep,mode:'question-study',part:0};save();draw();return;}
        if(a.nextMode==='study')study(a.pi,a.nextStep,'recommendation');else openGroup(a.pi,a.nextStep,'recommendation');
      },view,true);
      button('Choose another level',()=>study(a.pi));button('Inspect progress',history);return;
    }
    const g=p.groups[a.gi],e=g.items.find(x=>x.id===a.item);
    node('h2','Listening assessment');
    const card=node('section');picture(e.image,card);
    if(p.visual==='coat')node('p',e.id.startsWith('control')
      ? 'Look at the coat in either panel.'
      : g.direction,card);
    if(p.visual==='layers' && !e.id.startsWith('control'))node('p',g.direction,card);
    function listen(slow){
      if(a.heard || slow)aid(slow?'slower':'replay');
      if(!a.heard){
        const fresh=!a.item.startsWith('control') && markSource(g.source);
        checkpoint({heard:true,firstSource:fresh});
        log('presented',{voice:db.voice||'lili',rate:db.speed,interval:db.pause});
        if(db.speed!=='normal')aid('reduced rate');
      }
      play(e.statement,slow,()=>play(e.question,slow,()=>{
        checkpoint({completePrompt:true});log('prompt-complete');
        const token=playback;notice.textContent='Choose or enter your answer.';
        setTimeout(()=>{if(token===playback)notice.textContent='Choose or enter your answer.';},db.pause*1000);
      }));
    }
    if(!a.locked){
      button(a.heard?'Replay prompt':'Play prompt',()=>listen(false),card,true);
      const help=node('details',undefined,card);node('summary','Listening assistance',help);
      const reveal=(name,text)=>{aid(name);notice.textContent=text;};
      for(const task of g.tasks||[])button(task.task,()=>{aid('task practice');taskStudy(a.pi,a.gi,task.id);},help);
      if(selectedVoice().speeds.careful)button('Slower prompt',()=>listen(true),help);
      for(const [label,text] of [['Statement',e.statement],['Question',e.question],['Focus phrase',p.steps[1].text],['Isolated sound',p.form]]){
        button(label,()=>{aid(label);markSource(g.source);play(text);},help);
      }
      button('Written word',()=>reveal('word',p.form),help);button('Written phrase',()=>reveal('phrase',p.steps[1].text),help);
      button('Transcript',()=>{markSource(g.source);reveal('transcript',e.statement+' '+e.question);},help);
      if(p.statementMeanings?.[e.statement])button('Statement meaning',()=>reveal('meaning',p.statementMeanings[e.statement]),help);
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
        }else draw();
        play(e.answer);
      }
      if(['Áno.','Nie.'].includes(e.answer)){
        for(const choice of ['Áno.','Nie.'])button(choice,()=>submit(choice),card,true);
      }
      const submitButton=button('Hear the model answer',submit,card);
      response.oninput=()=>{submitButton.textContent=response.value.trim()?'Check typed answer':'Hear the model answer';};
      response.onkeydown=event=>{if(event.key==='Enter' && !event.isComposing){event.preventDefault();submit();}};
    }else{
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
    button('Return to preparation',()=>study(a.pi));button('Other paths',home);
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
    const [mode,step,reason]=moves[decision];log('decision',{decision,threshold:db.threshold,complete,enough,reason});
    db.active={pi:a.pi,gi:a.gi,item:a.item,mode:'decision',feedback:feedback||({Good:'Correct.',Miss:'Incorrect.',Uncertain:'Unsure.'}[result]+' Your answer: '+(a.answer||'(spoken)')+' · Model answer: '+g.items.find(e=>e.id===a.item).answer),nextMode:mode,nextStep:step,taskId:g.items.find(e=>e.id===a.item)?.grounding?.task||g.tasks?.[0]?.id,reason,nextLabel:mode==='study'?'Hear shorter material':'Continue practice'};save();draw();
  }
  const voiceSelect=$('voice');
  for(const [key,voice] of Object.entries(data.audio.voices||{})){
    const option=node('option',voice.label,voiceSelect);option.value=key;
  }
  $('voice-label').hidden=!Object.keys(data.audio.voices||{}).length;
  voiceSelect.value=db.voice||'lili';
  function refreshSpeeds(){
    for(const option of document.querySelectorAll('#speeds input')){
      option.disabled=!selectedVoice().speeds[option.value];
      option.checked=option.value===db.speed;
    }
  }
  voiceSelect.onchange=()=>{
    const candidate=data.audio.voices?.[voiceSelect.value];
    if(db.active && candidate && !candidate.paths.includes(plans[db.active.pi].name)){
      notice.textContent='This voice preview covers '+candidate.paths.join(', ')+'.';
      voiceSelect.value=db.voice||'lili';return;
    }
    db.voice=voiceSelect.value;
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
  draw();
}
