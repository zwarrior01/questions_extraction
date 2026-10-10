/* Versioned Guided Solve presentation. Substitution and grading only; no physics solver. */
(function(root){
 'use strict';
 const C=root.QXLLMCaseFlow;
 const num=n=>Number.isInteger(n)?String(n):String(Number(n.toFixed(8)));
 const unit=u=>({'m/s^2':String.raw`\mathrm{m/s^2}`,'m/s':String.raw`\mathrm{m/s}`,'deg':String.raw`{}^\circ`,'1':''}[u]??String.raw`\mathrm{${u}}`);
 function validate(bank){
  const errors=[];
  if(bank?.schema!=='qx-guided-cases/v2'||bank.status!=='in_review')errors.push('Invalid guided schema/status');
  if(!Array.isArray(bank?.families)||!bank.families.length)return [...errors,'No families'];
  errors.push(...C.validate({...bank,schema:'qx-llm-cases/v1'}));
  for(const f of bank.families){
   if(f.schema_version!==2)errors.push(f.id+': missing schema version');
   if(f.kind==='decision'){
    for(const c of f.items){
     const plan=c.presentation?.steps;
     if(!plan||plan.length<1||plan.length>4||plan.length!==c.steps.length)errors.push(f.id+': invalid decision plan');
     for(const s of c.steps)if(s.choices.length<3||s.choices.length>4||s.reasons?.length!==s.choices.length||s.reasons.some(x=>!x?.trim()))errors.push(f.id+': missing plausible options/reasons');
    }
   }else for(const v of f.variants){
    const p=v.presentation,ids=[...v.givens,...v.targets];
    if(!p||p.givens?.length!==v.givens.length||ids.length>6||v.targets.length>3||p.steps?.length<1||p.steps?.length>3||!p.asked_phrase||!v.ask.includes(p.asked_phrase))errors.push(f.id+': invalid numerical plan');
    if(!p)continue;
    if(p.givens.some(x=>!v.givens.includes(x.quantity)||!x.phrase||!v.stem.includes(x.phrase)))errors.push(f.id+': unknown given/highlight');
    for(const s of p.steps){
     if(!s.title||!s.prompt||!s.hints?.length||!s.worked?.length||!f.quantities.some(q=>q.id===s.target))errors.push(f.id+': incomplete teaching step');
     if(s.formula&&(s.formula.choices.length!==3||s.formula.reasons.length!==3||!s.formula.reasons.every(x=>x.trim())||!Number.isInteger(s.formula.answer)||s.formula.answer<0||s.formula.answer>=3))errors.push(f.id+': incomplete formula options');
     for(const c of f.cases){
      const entry=c.presentation?.steps?.[v.id+'/'+s.id];
      if(!entry||!Array.isArray(entry.mistakes))errors.push(f.id+': missing checked step values');
      for(const fig of entry?.figures||[])errors.push(...root.QXFigures.validate(fig.tool,fig.params));
      for(const m of entry?.mistakes||[])if(!Number.isFinite(m.value)||!m.reason||!m.trace)errors.push(f.id+': missing mistake evidence');
     }
    }
   }
  }
  return [...new Set(errors)];
 }
 function ordered(texts,key,reasons,seed){const order=C.shuffle(texts,seed);return {choices:order.map(x=>x.value),answer:order.findIndex(x=>x.index===key),reasons:order.map(x=>reasons[x.index])};}
 function paint(tex,f,known,target){
  const qs=[...f.quantities].sort((a,b)=>b.label.length-a.label.length),labels=qs.map(q=>q.label.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'));
  return tex.replace(new RegExp('(?<![A-Za-z])('+labels.join('|')+')(?![A-Za-z0-9_])','g'),label=>{const q=qs.find(q=>q.label===label);return '\\htmlClass{'+(q.id===target?'cg-target':known.has(q.id)?'cg-known':'cg-unknown')+'}{'+label+'}';});
 }
 function compile(f,c,variantId,seed=1){
  const id=f.id+'@'+f.version+':'+c.id+':'+variantId,values=c.values||{};
  const base={schema:'qx-guided-plan/v2',id,template_version:f.version,kind:f.kind==='decision'?'decision':'numerical',title:f.title,seed};
  if(f.kind==='decision'){
   const steps=c.steps.map((s,k)=>{const order=C.shuffle(s.choices,seed+20+k);return {id:s.id,title:c.presentation.steps[k].title,type:'decision',prompt:s.prompt,multi:!!s.multi,choices:order.map(x=>x.value),correct_indices:order.flatMap((x,j)=>s.answer.includes(x.index)?[j]:[]),reasons:order.map(x=>s.reasons[x.index]),hints:[s.hint],worked:[s.working],figures:c.presentation.steps[k].figure_from_case?c.figures||[]:[]};});
   return {...base,problem:c.problem,question:{stem:c.problem,ask:'',highlights:[],precision_note:''},givens:[],asked:[],steps,answer:steps.map(s=>s.correct_indices.map(k=>s.choices[k]).join(' · ')).join(' / ')};
  }
  const v=f.variants.find(v=>v.id===variantId);if(!v)throw Error('Unknown variant');
  const p=v.presentation,q=id=>f.quantities.find(q=>q.id===id),known=new Set(v.givens);
  // Older saved snapshots retain their original dimensionless display; corrected versions omit the unit marker.
  const givenUnit=u=>u==='1'&&!f.provenance?.worked_formula_revision?String.raw`\mathrm{1}`:unit(u);
  const givens=p.givens.map(g=>({id:g.quantity,label:q(g.quantity).label,name:q(g.quantity).name,unit:q(g.quantity).unit,value:values[g.quantity],card:num(values[g.quantity]),phrase:C.fill(g.phrase,values),display:'$'+num(values[g.quantity])+'\\,'+givenUnit(q(g.quantity).unit)+'$'}));
  const steps=p.steps.map((s,k)=>{
   const old=v.steps.find(x=>x.target===s.target),entry=c.presentation.steps[v.id+'/'+s.id];
   const formula=s.formula?ordered(s.formula.choices.map(tex=>'$'+paint(tex,f,known,s.target)+'$'),s.formula.answer,s.formula.reasons,seed+30+k):null;
   const result={id:s.id,title:s.title,type:'numeric',prompt:s.prompt,target:s.target,label:q(s.target).label,unit:q(s.target).unit==='1'?'':q(s.target).unit,expected:values[s.target],grading:{...old.grading},formula,hints:s.hints.map(h=>C.fill(h,values)),worked:s.worked.map(w=>'$'+C.fill(w.tex,values)+'$'),figures:entry.figures,mistakes:entry.mistakes.map(m=>({value:m.value,reason:m.reason,working:C.fill(m.trace,values)}))};
   for(const w of s.worked)known.add(w.target);
   return result;
  });
  const asked=v.targets.map(id=>({id,label:q(id).label,name:q(id).name,unit:q(id).unit,expected:values[id],grading:steps.find(s=>s.target===id).grading}));
  const final=v.targets.at(-1),options=c.options[v.id],optionOrder=C.shuffle(options,seed+70),key=c.correct_option_index[v.id];
  const independent={choices:optionOrder.map(x=>'$'+num(x.value.value)+'\\,'+unit(q(final).unit)+'$'),correct_indices:optionOrder.flatMap((x,j)=>x.index===key?[j]:[]),reasons:optionOrder.map(x=>x.value.reason)};
  const stem=C.fill(v.stem,values),ask=C.fill(v.ask,values),answer=asked.map(a=>'$'+a.label+'='+a.expected.toFixed(a.grading.dp)+'\\,'+unit(a.unit)+'$').join(' · ');
  return {...base,problem:stem+' '+ask,question:{stem,ask,precision_note:p.precision_note,highlights:givens.map(g=>({id:g.id,phrase:g.phrase})),asked_phrase:p.asked_phrase},givens,asked,steps,answer,independent};
 }
 // Presentation only: a top-level a/b inside a sum becomes \dfrac{a}{b}. The supplied numbers are unchanged.
 function fractions(tex){
  const split=(s,test)=>{const out=[];let d=0,start=0;for(let k=0;k<s.length;k++){const ch=s[k];if(ch==='{'||ch==='(')d++;else if(ch==='}'||ch===')')d--;else if(!d&&test(s,k)){out.push(s.slice(start,k),ch);start=k+1;}}out.push(s.slice(start));return out;};
  const sign=(s,k)=>(s[k]==='+'||s[k]==='-')&&/[\w})]\s*$/.test(s.slice(0,k));
  const term=t=>{const p=split(t,(s,k)=>s[k]==='/');return p.length===3?'\\dfrac{'+p[0].trim()+'}{'+p[2].trim()+'}':t;};
  return split(tex,(s,k)=>s[k]==='=').map((seg,k)=>k%2?seg:split(seg,sign).map((t,j)=>j%2?t:term(t)).join('')).join('');
 }
 // Presentation only: annotate supplied equations in their teaching order. No value is calculated here.
 function solutionReview(plan){
  if(plan.kind!=='numerical')return {steps:plan.steps.map(s=>({title:s.title,lines:s.worked}))};
  const labels=new Set([...plan.givens,...plan.asked,...plan.steps].map(q=>q.label));
  const strip=t=>t.replace(/^\$/,'').replace(/\$$/,'');
  const lhs=t=>{const text=strip(t).split('=')[0].trim();return /^(?:[A-Za-z](?:_[A-Za-z0-9]+|_\{[A-Za-z0-9]+\})?|\\Delta\s*[A-Za-z])$/.test(text)?text:null;};
  plan.steps.forEach(s=>s.worked.forEach(t=>{const label=lhs(t);if(label)labels.add(label);}));
  const registry={quantities:[...labels].map(label=>({id:label,label}))};
  const known=new Set(plan.givens.map(q=>q.label));
  const asked=new Set(plan.asked.map(q=>q.label));
  const unknowns=[...labels].filter(label=>!known.has(label)&&!asked.has(label));
  const steps=plan.steps.map(s=>({title:s.title,lines:s.worked.map(t=>{
   const target=lhs(t)||s.label;
   const line='$'+paint(fractions(strip(t)),registry,known,target)+(target===s.label&&s.unit?'\\,'+unit(s.unit):'')+'$';
   known.add(target);return line;
  })}));
  return {unknowns,steps};
 }
 root.QXCaseGuidedData={validate,compile,unit,solutionReview};
})(typeof window!=='undefined'?window:globalThis);
