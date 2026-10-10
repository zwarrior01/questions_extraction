/* Practice-only delivery of reviewed supplied case sets. No physics calculations. */
document.addEventListener('DOMContentLoaded',async()=>{
 const C=QXLLMCaseFlow,V=QXSolveView,list=document.getElementById('families'),activity=document.getElementById('activity'),key='qxsolve.llm-case-pilot.v1';
 let records=[];try{const data=JSON.parse(localStorage.getItem(key)||'[]');if(Array.isArray(data))records=data;}catch{}
 const save=()=>{
  try{localStorage.setItem(key,JSON.stringify(records));}catch{}
  document.getElementById('attempts').innerHTML=records.length?records.map((r,k)=>'<p>'+C.esc(r.instance_id+' · '+r.mode+' · '+r.outcome+' · hints '+(r.hints||0)+' · close '+(r.close_count||0))+' <button class="sv-btn ghost" data-reopen="'+k+'">Reopen question</button></p>').join(''):'No attempts yet.';
 };save();
 try{
  const query=new URLSearchParams(location.search);let bank,instances,delivery='files';
  if(query.get('source')==='db'){
   const loaded=await QXPracticeStore.loadDatabase({chapterId:query.get('chapter')||document.body.dataset.chapterId,subtopicId:query.get('subtopic'),preview:query.get('preview')==='1'});
   ({bank,instances}=loaded);delivery='database';
   document.getElementById('delivery').textContent='Database · '+instances.length+' questions · '+(loaded.preview?'owner preview: in review and approved':'approved practice')+'.';
   const filter=document.getElementById('subtopic-filter');document.getElementById('skill-picker').hidden=false;
   filter.innerHTML='<option value="">All primary skills</option>'+loaded.subtopics.map(s=>'<option value="'+C.esc(s.id)+'">'+C.esc(s.name)+'</option>').join('');
   filter.value=query.get('subtopic')||'';
   filter.addEventListener('change',()=>{const url=new URL(location.href);if(filter.value)url.searchParams.set('subtopic',filter.value);else url.searchParams.delete('subtopic');location.assign(url);});
  }else{
   const r=await fetch('data/qb/case-pilot/bank.json');if(!r.ok)throw Error('Case bank did not load');bank=await r.json();
   const errors=C.validate(bank);if(errors.length)throw Error(errors.join('; '));
   try{const extra=await fetch('data/qb/case-pilot/core-bank.json');if(extra.ok){const core=await extra.json(),issues=C.validate(core);if(issues.length)throw Error(issues.join('; '));bank.families.push(...core.families);}}
   catch(error){list.insertAdjacentHTML('beforebegin','<p class="pilot-notice">Core extension unavailable: '+C.esc(error.message)+'. The earlier practice remains available.</p>');}
   instances=bank.families.flatMap(f=>f.kind==='decision'?f.items.map((c,k)=>({...C.compileDecision(f,c,k+1),family:f,case:c,seed:k+1})):f.cases.flatMap((c,k)=>f.variants.map(v=>({...C.compile(f,c,v.id,k+1),family:f,case:c,seed:k+1}))));
  }
  const renderFigure=i=>i.figures.map((f,k)=>'<div class="case-figure">'+QXFigures.render(f.tool,f.params,{id:'case-figure-'+k})+'</div>').join('');
  const record=(i,mode,result,override)=>{
   const responses=result.responses||[],close=responses.filter(x=>x.outcome==='close').length,hints=responses.reduce((s,x)=>s+(x.hints||0),0),shown=responses.filter(x=>x.outcome==='shown').length;
   records.push({instance_id:i.id,database_question_id:i.database_id||null,subtopic_id:i.subtopic_id||null,delivery_source:i.delivery_source||delivery,blueprint_id:i.family.id,template_version:i.family.version,case_id:i.case.id,variant:i.variant.id,seed:i.seed,mode,outcome:override||(shown?'completed_with_worked_steps':close?'completed_with_close':result.firstTry===result.nAsked?(mode==='guided'?'guided_correct_without_help':'independent_correct'):'completed_with_help_or_retries'),first_try:result.firstTry,asked:result.nAsked,close_count:close,hints,worked_steps:shown,responses,llm_calls:0,finished_at:new Date().toISOString(),snapshot:{family:{...i.family,[i.family.kind==='decision'?'items':'cases']:[i.case]},case:i.case,variant:i.variant.id,seed:i.seed}});save();
  };
  function openDecision(i,stage,index){
   stage.innerHTML=i.decisions.map((ask,k)=>'<fieldset data-decision="'+k+'"><legend>'+V.inl(ask.prompt)+'</legend><div class="sv-choices">'+ask.choices.map((text,j)=>'<button type="button" class="sv-choice" data-pick="'+j+'" aria-pressed="false">'+V.inl(text)+'</button>').join('')+'</div></fieldset>').join('')+'<button class="sv-btn" data-decisions-check>Check all answers</button><p class="sv-fb" aria-live="polite"></p><button class="sv-btn ghost" data-guided>Get guided help</button>';V.math(stage);
   const selected=i.decisions.map(()=>new Set()),history=i.decisions.map(()=>[]);let done=false,submissions=0;
   const summary=()=>({firstTry:history.filter(rows=>rows[0]?.outcome==='correct').length,nAsked:i.decisions.length,responses:history.map((rows,k)=>({type:i.decisions[k].multi?'multi_choice':'choice',target:i.decisions[k].target,outcome:rows.at(-1)?.outcome||'unanswered',misses:rows.filter(r=>r.outcome==='retry').length,hints:0,history:rows}))});
   pendingIndependent=outcome=>{if(submissions)record(i,'independent',summary(),outcome);};
   stage.addEventListener('click',e=>{
    if(done)return;
    if(e.target.closest('[data-guided]')){pendingIndependent=null;const result=summary();result.responses.push({type:'help',outcome:'requested',hints:1});record(i,'independent',result,'help_requested');openInstance(i,'guided',index);return;}
    const b=e.target.closest('[data-pick]');
    if(b){const row=b.closest('[data-decision]'),k=Number(row.dataset.decision),j=Number(b.dataset.pick);if(!i.decisions[k].multi)selected[k].clear();selected[k].has(j)?selected[k].delete(j):selected[k].add(j);row.querySelectorAll('[data-pick]').forEach(x=>x.setAttribute('aria-pressed',String(selected[k].has(Number(x.dataset.pick)))));return;}
    if(!e.target.closest('[data-decisions-check]'))return;submissions++;
    i.decisions.forEach((ask,k)=>{const entered=[...selected[k]].sort((a,b)=>a-b);history[k].push({entered,outcome:C.gradeDecision(entered,ask)});});
    const fb=stage.querySelector('.sv-fb');if(!history.every(rows=>rows.at(-1).outcome==='correct')){fb.textContent='Not yet. Reconsider all your selections, or ask for guided help.';return;}
    done=true;pendingIndependent=null;stage.querySelectorAll('button').forEach(b=>b.disabled=true);fb.innerHTML='Correct. '+i.flow.moves.slice(0,-1).map(m=>'<p>'+V.inl(m.text)+'</p>').join('');V.math(fb);record(i,'independent',summary());
   });
  }
  let pendingIndependent=null;
  function openInstance(i,mode,index=-1){
   const displayFlow=mode==='guided'?C.valueMatchingFlow(i):i.flow;
   if(pendingIndependent){pendingIndependent('abandoned');pendingIndependent=null;}
   activity.innerHTML='<article class="sv-card"><h2>'+C.esc(i.family.title)+'</h2><div class="sv-q-wrap">'+V.problemHTML(i)+'</div>'+renderFigure(i)+'<div class="sv-stage"></div></article>';V.math(activity);activity.scrollIntoView({block:'start'});
   if(mode==='guided'){
    V.walkFlow(activity.querySelector('.sv-stage'),i,displayFlow,'along',result=>{record(i,mode,result);activity.insertAdjacentHTML('beforeend','<p class="pilot-notice">Completed. Try a different supplied case on your own. Hints, worked steps and close answers are recorded separately.</p>');},{end:false});
   }else if(i.kind==='decision')openDecision(i,activity.querySelector('.sv-stage'),index);
   else{
    const shuffled=C.shuffle(i.case.options[i.variant.id],i.seed+77),answer=i.case.correct_option_index[i.variant.id];
    const q=id=>i.family.quantities.find(q=>q.id===id),final=i.variant.targets.at(-1),dp=i.numeric_settings[final].dp;
    const targetQuestions=i.variant.targets.slice(0,-1).map(id=>'<label>'+C.esc(q(id).name)+' <input class="sv-number" data-target="'+C.esc(id)+'" aria-label="'+C.esc(q(id).name)+'" inputmode="decimal"> '+C.esc(q(id).unit==='1'?'':q(id).unit)+'</label>').join('');
    const stage=activity.querySelector('.sv-stage');stage.innerHTML=targetQuestions+'<p>Choose the '+C.esc(q(final).name)+'.</p><div class="sv-choices">'+shuffled.map((o,k)=>'<button type="button" class="sv-choice" data-final="'+k+'" aria-pressed="false">'+o.value.value.toFixed(dp)+' '+C.esc(q(final).unit==='1'?'':q(final).unit)+'</button>').join('')+'</div><button type="button" class="sv-btn" data-independent-check>Check all answers</button><p class="sv-fb" aria-live="polite"></p><button type="button" class="sv-btn ghost" data-guided>Get guided help</button>';
    let selected=null,done=false,submissions=0;
    const history=Object.fromEntries(i.variant.targets.map(id=>[id,[]]));
    const responses=()=>i.variant.targets.map(id=>{const rows=history[id],last=rows.at(-1);return {type:id===final?'mcq':'numeric',target:id,outcome:last?.outcome||'unanswered',entered:last?.entered,expected:i.values[id],misses:rows.filter(x=>x.outcome==='retry').length,hints:0,history:rows};});
    const summary=()=>({firstTry:i.variant.targets.filter(id=>history[id][0]?.outcome==='correct').length,nAsked:i.variant.targets.length,responses:responses()});
    pendingIndependent=outcome=>{if(submissions)record(i,mode,summary(),outcome);};
    stage.addEventListener('click',e=>{
     if(e.target.closest('[data-guided]')&&!done){pendingIndependent=null;const result=summary();result.responses.push({type:'help',outcome:'requested',hints:1});record(i,mode,result,'help_requested');openInstance(i,'guided',index);return;}
     const option=e.target.closest('[data-final]');
     if(option&&!done){selected=Number(option.dataset.final);stage.querySelectorAll('[data-final]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.final)===selected)));return;}
     if(!e.target.closest('[data-independent-check]')||done)return;
     submissions++;
     for(const input of stage.querySelectorAll('[data-target]')){
      const id=input.dataset.target,result=V.gradeNumber(input.value,i.numeric_settings[id],'independent');
      history[id].push({entered:input.value,outcome:result.outcome,reason:result.reason,value:result.value,percentage_difference:result.percentage_difference});
     }
     history[final].push({entered:selected===null?null:shuffled[selected].value.value,outcome:selected!==null&&shuffled[selected].index===answer?'correct':'retry',reason:selected===null?'missing':'option'});
     const fb=stage.querySelector('.sv-fb');
     if(!i.variant.targets.every(id=>history[id].at(-1).outcome==='correct')){fb.className='sv-fb bad';fb.textContent='Not yet. Check your requested values and choice, or ask for guided help.';return;}
     done=true;pendingIndependent=null;stage.querySelectorAll('button,input').forEach(b=>b.disabled=true);stage.querySelector('[data-final="'+selected+'"]').classList.add('right');
     fb.className='sv-fb ok';fb.innerHTML='Correct. '+C.esc(i.answer)+'<p>$'+C.esc(C.fill(shuffled[selected].value.working,i.values))+'$</p>';V.math(fb);record(i,'independent',summary());
    });
   }
   window.QXCasePilot.current={index,mode,instance:i,display_flow:displayFlow};
  }
  const open=(index,mode)=>openInstance(instances[index],mode,index);
  list.innerHTML=bank.families.map(f=>'<article><h2>'+C.esc(f.title)+'</h2><p>Stage '+f.stage+' · '+C.esc(f.stage_reason)+'</p>'+instances.map((i,k)=>i.family.id===f.id&&i.family.version===f.version?'<div class="case-actions"><span>'+C.esc(i.case.id+' / '+i.variant.id)+(i.alignment==='syllabus_extension'?' · syllabus extension':'')+'</span><button class="sv-btn" data-open="'+k+'" data-mode="guided">Guided</button><button class="sv-btn ghost" data-open="'+k+'" data-mode="independent">On your own</button></div>':'').join('')+'</article>').join('');
  list.addEventListener('click',e=>{const b=e.target.closest('[data-open]');if(b)open(Number(b.dataset.open),b.dataset.mode);});
  window.QXCasePilot={bank,instances,open,records,current:null};
  document.getElementById('attempts').addEventListener('click',async e=>{
   const b=e.target.closest('[data-reopen]');if(!b)return;const row=records[Number(b.dataset.reopen)];
   try{
    let snap=row.snapshot;
    if(!snap){const r=await fetch('data/qb/case-pilot/bank.v1.json');if(!r.ok)throw Error('Original question bank is unavailable');const old=await r.json(),parts=row.instance_id.split(':'),f=old.families.find(f=>f.id===parts[0]),c=f?.cases.find(c=>c.id===parts[1]);if(!c)throw Error('Original question is unavailable');snap={family:f,case:c,variant:parts[2],seed:f.cases.indexOf(c)+1};}
    const i={...C.compile(snap.family,snap.case,snap.variant,snap.seed),family:snap.family,case:snap.case,seed:snap.seed,database_id:row.database_question_id||null,subtopic_id:row.subtopic_id||null,delivery_source:row.delivery_source||'files'};openInstance(i,row.mode);activity.insertAdjacentHTML('afterbegin','<p class="pilot-notice">Same saved question, new attempt. The original record is unchanged.</p>');
   }catch(error){activity.textContent=error.message;}
  });
  document.getElementById('export').addEventListener('click',()=>{const a=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(records,null,2)],{type:'application/json'}));a.href=url;a.download='case-pilot-attempts.json';a.click();URL.revokeObjectURL(url);});
 }catch(e){list.textContent=e.message;}
});
