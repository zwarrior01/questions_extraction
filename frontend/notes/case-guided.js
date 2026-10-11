/* Guided Solve shell for supplied plans. Deliberately no chains, formulas or physics calculations. */
(function(root){
 'use strict';
 const V=root.QXSolveView,D=root.QXCaseGuidedData,esc=V.esc,math=V.math,T=V.inl;
 function mount(el,plan,{mode='guided',state,onChange=()=>{}}={}){
  if(plan.schema!=='qx-guided-plan/v2')throw Error('Unknown guided plan');
  el._cgAbort?.abort();const controller=new AbortController();el._cgAbort=controller;
  const hasMatch=plan.kind==='numerical',offset=hasMatch?1:0;
  const slots=hasMatch?[...plan.givens,...plan.asked.map(q=>({...q,card:'?',asked:true}))]:[];
  const cards=hasMatch?root.QXLLMCaseFlow.shuffle([...new Set(slots.map(q=>q.card))],plan.seed+5).map(x=>x.value):[];
  const st=state||{mode,index:0,selectedCard:null,selectedSlot:null,match:{assigned:{},done:false,misses:0,hints:0,shown:false},steps:plan.steps.map(()=>({done:false,outcome:null,history:[],formula_history:[],selection:[],hints:0,shown:false,formula_done:false,entered:''})),independent:{history:[],selection:plan.kind==='decision'?plan.steps.map(()=>[]):[],complete:false},complete:false};
  const allTitles=(hasMatch?['Givens']:[]).concat(plan.steps.map(s=>s.title));
  const review=D.solutionReview(plan);
  const notify=()=>onChange(structuredClone(st),summary());
  function summary(){
   const responses=(hasMatch?[{type:'match',outcome:st.match.shown?'shown':st.match.done?'correct':'unanswered',misses:st.match.misses,hints:st.match.hints}]:[]).concat(st.steps.map((r,k)=>({target:plan.steps[k].target||plan.steps[k].id,outcome:r.outcome||'unanswered',misses:r.history.filter(x=>x.outcome==='retry').length,hints:r.hints,worked:r.shown,history:r.history,formula_history:r.formula_history})));
   return {mode:st.mode,outcome:st.mode==='independent'?(st.independent.complete?'independent_correct':'in_progress'):(st.complete?(responses.some(r=>r.outcome==='shown'||r.worked)?'completed_with_worked_steps':responses.some(r=>r.outcome==='close')?'completed_with_close':responses.some(r=>r.misses||r.hints||r.formula_history?.some(x=>x.outcome==='retry'))?'completed_with_help_or_retries':'guided_correct_without_help'):'in_progress'),responses,independent_first_try:st.independent.history.length?st.independent.history[0].outcome==='correct':null,independent_history:st.independent.history};
  }
  function markedQuestion(){
   let text=plan.question.stem;
   const tokens=[];
   for(const h of plan.question.highlights){const i=text.indexOf(h.phrase);if(i<0)continue;const token='CGMARK'+tokens.length+'END';tokens.push('<mark class="gd-g">'+T(h.phrase)+'</mark>');text=text.slice(0,i)+token+text.slice(i+h.phrase.length);}
   let html=T(text);tokens.forEach((x,k)=>html=html.replace('CGMARK'+k+'END',x));
   const ask=plan.question.ask||'',phrase=plan.question.asked_phrase||'',at=ask.indexOf(phrase);
   return html+(ask?' '+(phrase&&at>=0?T(ask.slice(0,at))+'<mark class="gd-find">'+T(phrase)+'</mark>'+T(ask.slice(at+phrase.length)):T(ask)):'');
  }
  function figures(specs){return (specs||[]).map((f,k)=>'<div class="gd-fig">'+root.QXFigures.render(f.tool,f.params,{id:'cg-'+plan.id.replace(/[^a-z0-9]/gi,'-')+'-'+k})+'</div>').join('');}
  function chips(){
   if(!hasMatch||st.mode!=='guided'||!st.match.done)return '';
   return '<div class="gd-strip" aria-label="Values so far">'+plan.givens.map(g=>'<span class="gd-chip">$'+g.label+'=$ '+g.display+'</span>').join('')+st.steps.flatMap((r,k)=>r.done?['<span class="gd-chip found">$'+plan.steps[k].label+'='+plan.steps[k].expected.toFixed(plan.steps[k].grading.dp)+'\\,'+D.unit(plan.steps[k].unit)+'$</span>']:[]).join('')+'</div>';
  }
  function help(r){return '<div class="gd-help"><button class="gd-btn quiet" data-act="hint">Hint</button><button class="gd-btn quiet" data-act="show"'+(r.hints||r.misses>=2||r.history?.filter(x=>x.outcome==='retry').length>=2?'':' disabled')+'>Show this step</button></div>';}
  function matchHTML(){
   const r=st.match;
   return '<h2 class="gd-task-title">Givens</h2><p class="gd-intro">Tap a value card, then its quantity. Use ? for the answer asked for.</p><div class="gd-tray">'+cards.map((card,k)=>'<button class="gd-card'+(st.selectedCard===card?' sel':'')+'" data-card="'+k+'" aria-pressed="'+(st.selectedCard===card)+'">'+esc(card)+'</button>').join('')+'</div><div class="gd-slots">'+slots.map(q=>'<button class="gd-slot'+(st.selectedSlot===q.id?' sel':'')+(r.done?' ok':'')+'" data-slot="'+esc(q.id)+'"'+(r.done?' disabled':'')+'><span class="gd-slot-sym">$'+q.label+'$</span><span class="gd-slot-val">'+esc(r.assigned[q.id]??'…')+'</span><span class="gd-slot-name">'+esc(q.name)+'</span></button>').join('')+'</div><p class="gd-fb" aria-live="polite">'+T(r.feedback||'')+'</p>'+(r.done?'<button class="gd-btn" data-act="next">Next step →</button>':'<div class="gd-row"><button class="gd-btn" data-act="match-check">Check givens</button></div>'+help(r)+(r.hints?'<p class="gd-hint">Use only the values stated in the question; keep calculated values for later.</p>':'')+(r.shown?'<div class="gd-worked">'+slots.map(q=>'<p>$'+q.label+'=$ '+(q.asked?'?':q.display)+'</p>').join('')+'<button class="gd-btn" data-act="use">Use the worked values and go on</button></div>':''));
  }
  function formulaHTML(s,r){
   if(!s.formula)return '';
   return '<fieldset class="cg-formula"><legend>Choose the relation</legend>'+s.formula.choices.map((text,k)=>'<button class="gd-btn ghost cg-choice'+(r.formula_done&&k===s.formula.answer?' correct':'')+'" data-formula="'+k+'"'+(r.formula_done?' disabled':'')+'>'+T(text)+'</button>').join('')+'</fieldset>';
  }
  function equationHTML(text){
   // One expression per line, each side braced so a phone wraps only after "=", never inside a term; no scroll boxes.
   if(text.startsWith('$')&&text.endsWith('$')){
    const sides=[];let d=0,start=0;const tex=text.slice(1,-1);
    for(let k=0;k<tex.length;k++){if(tex[k]==='{')d++;else if(tex[k]==='}')d--;else if(!d&&tex[k]==='='){sides.push(tex.slice(start,k));start=k+1;}}
    sides.push(tex.slice(start));
    return '<p class="cg-equation">'+T('$\\displaystyle '+sides.map(s=>'{'+s+'}').join('=')+'$')+'</p>';
   }
   return '<p class="cg-equation">'+T(text)+'</p>';
  }
  function stepHTML(k){
   const s=plan.steps[k],r=st.steps[k];
   const header='<h2 class="gd-task-title">'+esc(s.title)+'</h2><p class="gd-intro">'+T(s.prompt)+'</p>'+figures(s.figures);
   let body;
   if(s.type==='numeric')body=formulaHTML(s,r)+'<div class="gd-num"><label class="gd-numlab" for="cg-answer">$'+s.label+'=$</label><input class="gd-in" id="cg-answer" data-number inputmode="decimal" aria-label="'+esc(s.title)+'" value="'+esc(r.entered)+'"'+(r.done||s.formula&&!r.formula_done?' disabled':'')+'><span class="gd-unit">$'+D.unit(s.unit)+'$</span>'+(!r.done?'<button class="gd-btn" data-act="number-check"'+(s.formula&&!r.formula_done?' disabled':'')+'>Check</button>':'<span class="gd-tick">✓</span>')+'</div>';
   else body='<div class="cg-choices">'+s.choices.map((text,j)=>'<button class="gd-btn ghost cg-choice'+(r.selection.includes(j)?' selected':'')+'" data-choice="'+j+'" aria-pressed="'+r.selection.includes(j)+'"'+(r.done?' disabled':'')+'>'+T(text)+'</button>').join('')+'</div>'+(s.multi&&!r.done?'<button class="gd-btn" data-act="decision-check">Check selection</button>':'');
   return header+body+'<div class="gd-fb '+(r.feedbackKind||'')+'" aria-live="polite">'+T(r.feedback||'')+'</div>'+(r.done?'<button class="gd-btn cg-next" data-act="next">'+(st.index===allTitles.length-1?'Finish':'Next step →')+'</button>':help(r))+(r.hints?'<div class="gd-hint">'+T(s.hints[Math.min(r.hints,s.hints.length)-1])+'</div>':'')+(r.shown?'<div class="gd-worked"><b>Worked step</b>'+review.steps[k].lines.map(equationHTML).join('')+(s.type==='decision'?'<p>'+s.correct_indices.map(j=>T(s.choices[j])).join(' · ')+'</p>':'')+(r.done?'':'<button class="gd-btn" data-act="use">Use the worked value and go on</button>')+'</div>':'');
  }
  function ownHTML(){
   const r=st.independent;
   return '<h2 class="gd-task-title">On your own</h2>'+(plan.kind==='numerical'?'<p>Choose the '+esc(plan.asked.at(-1).name)+'.</p><div class="cg-choices">'+plan.independent.choices.map((text,k)=>'<button class="gd-btn ghost cg-choice'+(r.selection.includes(k)?' selected':'')+'" data-own="'+k+'" aria-pressed="'+r.selection.includes(k)+'">'+T(text)+'</button>').join('')+'</div>':plan.steps.map((s,k)=>'<fieldset class="cg-own-decision"><legend>'+T(s.prompt)+'</legend>'+s.choices.map((text,j)=>'<button class="gd-btn ghost cg-choice'+(r.selection[k].includes(j)?' selected':'')+'" data-own-step="'+k+'" data-own="'+j+'" aria-pressed="'+r.selection[k].includes(j)+'">'+T(text)+'</button>').join('')+'</fieldset>').join(''))+'<button class="gd-btn cg-next" data-act="own-check">Submit answer</button><p class="gd-fb '+(r.feedbackKind||'')+'" aria-live="polite">'+T(r.feedback||'')+'</p>'+(r.history.length?'<button class="gd-btn quiet" data-act="guided">Solve with guidance</button>':'');
  }
  function solutionHTML(){
   const legend='<p class="cg-colour-key"><span class="cg-known">Green: known</span><span class="cg-unknown">Yellow: other unknown</span><span class="cg-target">Red: find in this step</span></p>';
   const givens=hasMatch?'<div class="cg-solution-givens"><h4>Given</h4><div class="gd-strip">'+plan.givens.map(g=>'<span class="gd-chip">$\\htmlClass{cg-known}{'+g.label+'}=$ '+g.display+'</span>').join('')+'</div><h4>Find</h4><div class="gd-strip">'+plan.asked.map(q=>'<span class="gd-chip">$\\htmlClass{cg-target}{'+q.label+'}=\\mathord{?}$</span>').join('')+'</div>'+(review.unknowns.length?'<p class="gd-sub cg-along">Found along the way: '+review.unknowns.map(label=>'$\\htmlClass{cg-unknown}{'+label+'}$').join(', ')+'</p>':'')+'</div>':'';
   return '<section class="cg-solution" aria-label="Complete solution"><h3>Solution</h3>'+(hasMatch?legend:'')+givens+'<ol class="cg-solution-steps">'+review.steps.map((s,k)=>'<li><h4>'+esc(s.title)+'</h4>'+s.lines.map(equationHTML).join('')+(hasMatch?'':'<p>'+plan.steps[k].correct_indices.map(j=>T(plan.steps[k].choices[j])).join(' · ')+'</p>')+'</li>').join('')+'</ol></section>';
  }
  function render(){
   const completed=st.complete||st.independent.complete;
   el.innerHTML='<header class="gd-head"><p class="gd-crumbs">'+esc(plan.chapter_title||'Motion in a Plane')+' · Practice</p><h1 class="gd-title">'+esc(plan.title)+'</h1></header><article class="gd-q"><p class="gd-h">Question</p><div class="gd-qtext">'+markedQuestion()+'</div>'+(plan.question.precision_note?'<p class="gd-sub">'+esc(plan.question.precision_note)+'</p>':'')+chips()+'</article>'+(st.mode==='guided'&&!completed?'<ol class="gd-progress" style="grid-template-columns:repeat('+allTitles.length+',minmax(0,1fr))">'+allTitles.map((t,k)=>'<li class="'+(st.index===k?'now':(hasMatch&&k===0?st.match.done:st.steps[k-offset]?.done)?'done':'')+'"><button data-tab="'+k+'"'+(k>st.index?' disabled':'')+'><span class="gd-pn">'+(k+1)+'</span> '+esc(t)+'</button></li>').join('')+'</ol>':'')+'<section class="gd-task" aria-label="Current solve step">'+(completed?'<h2 class="gd-task-title">Answer</h2><div class="gd-answer">'+T(plan.answer)+'</div><p class="gd-sub">'+(summary().outcome.includes('worked')?'Completed with worked steps.':summary().outcome.includes('close')?'Completed with a close answer.':'Completed. Try another case to check your understanding.')+'</p>':st.mode==='independent'?ownHTML():hasMatch&&st.index===0?matchHTML():stepHTML(st.index-offset))+'</section>';
   if(completed)el.querySelector('.gd-task').insertAdjacentHTML('beforeend',solutionHTML());
   math(el);root.QXCaseGuided.current={plan,state:st,summary:summary()};
  }
  function next(){if(st.index>=allTitles.length-1)st.complete=true;else st.index++;}
  function finishStep(outcome){const k=st.index-offset,r=st.steps[k];r.done=true;r.outcome=outcome;}
  function decide(k){const s=plan.steps[k],r=st.steps[k],ok=r.selection.length===s.correct_indices.length&&r.selection.every(x=>s.correct_indices.includes(x));r.history.push({entered:[...r.selection],outcome:ok?'correct':'retry'});r.feedbackKind=ok?'ok':'bad';r.feedback=ok?'Correct. '+s.reasons[s.correct_indices[0]]:s.multi?'Check every selected statement.':s.reasons[r.selection[0]];if(ok)finishStep('correct');}
  el.addEventListener('input',e=>{if(e.target.matches('[data-number]')){st.steps[st.index-offset].entered=e.target.value;notify();}},{signal:controller.signal});
  el.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('[data-number]')){e.preventDefault();el.querySelector('[data-act="number-check"]')?.click();}},{signal:controller.signal});
  el.addEventListener('click',e=>{
   const b=e.target.closest('button');if(!b||b.disabled)return;
   if(b.dataset.tab!==undefined){st.index=Number(b.dataset.tab);render();notify();return;}
   const card=b.dataset.card,slot=b.dataset.slot;
   if(card!==undefined||slot!==undefined){
    if(card!==undefined)st.selectedCard=cards[Number(card)];else st.selectedSlot=slot;
    if(st.selectedCard!==null&&st.selectedSlot!==null){st.match.assigned[st.selectedSlot]=st.selectedCard;st.selectedCard=null;st.selectedSlot=null;}
   }else if(b.dataset.formula!==undefined){
    const r=st.steps[st.index-offset],s=plan.steps[st.index-offset],j=Number(b.dataset.formula),ok=j===s.formula.answer;
    r.formula_history.push({entered:j,outcome:ok?'correct':'retry'});r.formula_done=ok;r.feedback=s.formula.reasons[j];r.feedbackKind=ok?'ok':'bad';
   }else if(b.dataset.choice!==undefined){
    const k=st.index-offset,r=st.steps[k],j=Number(b.dataset.choice);if(plan.steps[k].multi)r.selection=r.selection.includes(j)?r.selection.filter(x=>x!==j):[...r.selection,j];else{r.selection=[j];decide(k);}
   }else if(b.dataset.own!==undefined){
    const j=Number(b.dataset.own),r=st.independent;
    if(plan.kind==='numerical')r.selection=[j];else{const k=Number(b.dataset.ownStep),s=plan.steps[k];r.selection[k]=s.multi?(r.selection[k].includes(j)?r.selection[k].filter(x=>x!==j):[...r.selection[k],j]):[j];}
   }else{
    const action=b.dataset.act;
    if(action==='next')next();
    else if(action==='match-check'){
     const r=st.match,bad=slots.filter(q=>r.assigned[q.id]!==q.card);
     r.done=!bad.length;if(bad.length){r.misses++;r.feedback='Check '+bad.map(q=>q.name).join(', ')+'.';}else r.feedback='Matched. Keep these values for the next steps.';
    }else if(action==='number-check'){
     const k=st.index-offset,s=plan.steps[k],r=st.steps[k];
     const ask={expected:s.expected,unit:s.unit,dp:s.grading.dp,practice_percent:s.grading.practice_percent,near_zero_below:s.grading.near_zero_below,absolute_tolerance:s.grading.absolute_tolerance,mistakes:s.mistakes};
     const result=V.gradeNumber(r.entered,ask,'guided');r.history.push({entered:r.entered,outcome:result.outcome,reason:result.reason,percentage_difference:result.percentage_difference});
     r.feedbackKind=result.outcome==='retry'?'bad':'ok';
     r.feedback=result.outcome==='correct'?'Correct.':result.outcome==='close'?'Close enough to continue. Use '+s.expected.toFixed(s.grading.dp)+' '+s.unit+' from here.':result.reason==='mistake'?result.mistake.reason:result.reason==='unit'?'Use a compatible unit for this quantity.':result.reason==='sign'?'Check the sign as well as the size.':'Not yet. Check your calculation or ask for a hint.';
     if(result.outcome!=='retry')finishStep(result.outcome);
    }else if(action==='decision-check')decide(st.index-offset);
    else if(action==='hint'){const r=hasMatch&&st.index===0?st.match:st.steps[st.index-offset];r.hints++;}
    else if(action==='show'){const r=hasMatch&&st.index===0?st.match:st.steps[st.index-offset];r.shown=true;}
    else if(action==='use'){
     if(hasMatch&&st.index===0){slots.forEach(q=>st.match.assigned[q.id]=q.card);st.match.done=true;}
     else{const k=st.index-offset,s=plan.steps[k],r=st.steps[k];if(s.type==='numeric')r.entered=s.expected.toFixed(s.grading.dp);else r.selection=[...s.correct_indices];r.formula_done=true;finishStep('shown');}next();
    }else if(action==='own-check'){
     const r=st.independent,eq=(a,b)=>a.length===b.length&&a.every(x=>b.includes(x));
     const ok=plan.kind==='numerical'?eq(r.selection,plan.independent.correct_indices):plan.steps.every((s,k)=>eq(r.selection[k],s.correct_indices));
     r.history.push({entered:structuredClone(r.selection),outcome:ok?'correct':'retry'});r.feedbackKind=ok?'ok':'bad';r.feedback=ok?'Correct.':'Not yet. Try again or solve with guidance.';r.complete=ok;
    }else if(action==='guided'){st.independent.help_requested=true;st.mode='guided';st.index=0;}
   }
   render();notify();
  },{signal:controller.signal});
  render();return {state:st,summary,render};
 }
 root.QXCaseGuided={mount,current:null};
})(typeof window!=='undefined'?window:globalThis);
