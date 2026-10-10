document.addEventListener('DOMContentLoaded',async()=>{
 const D=QXCaseGuidedData,C=QXLLMCaseFlow,app=document.getElementById('app'),picker=document.getElementById('question-picker'),key='qx.case-guided.v2';
 const query=new URLSearchParams(location.search);
 let records=[];try{records=JSON.parse(localStorage.getItem(key)||'[]');if(!Array.isArray(records))records=[];}catch{}
 const showRecords=()=>document.getElementById('attempts').innerHTML=records.map((r,k)=>'<p>'+C.esc(r.plan.title+' · '+r.summary.mode+' · '+r.summary.outcome)+' <button data-reopen="'+k+'">Reopen</button></p>').join('')||'No attempts yet.';
 try{
  let bank,instances;
  if(query.get('source')==='db'){
   const loaded=await QXCaseGuidedStore.load({chapter:query.get('chapter')||'0c443508-6b4d-40ed-9b39-957189f55164',preview:query.get('preview')==='1'});
   instances=loaded.instances;bank={families:[...new Map(instances.map(i=>[i.family.id,i.family])).values()]};
   document.querySelector('.cg-preview').prepend('Database: '+instances.length+' guided questions; '+loaded.legacy+' await Phase 2. ');
   if(!instances.length)throw Error('No Guided Solve questions loaded. Database loading remains paused.');
  }else{
   const response=await fetch('data/qb/case-pilot/redesign/phase1-bank.v3.json');if(!response.ok)throw Error('Guided case bank did not load');bank=await response.json();const errors=D.validate(bank);if(errors.length)throw Error(errors.join('; '));
   instances=bank.families.flatMap(f=>f.kind==='decision'?f.items.map((c,k)=>({family:f,case:c,plan:D.compile(f,c,'decision',k+1)})):f.cases.flatMap((c,k)=>f.variants.map(v=>({family:f,case:c,variant:v,plan:D.compile(f,c,v.id,k+1)}))));
  }
  picker.innerHTML=instances.map((i,k)=>'<option value="'+k+'">'+C.esc(i.family.title+' · '+i.case.id+' · '+(i.variant?.id||'decision'))+'</option>').join('');
  let recordIndex=null,mode='guided';
  function open(index,requestedMode='guided',saved=null){
   mode=requestedMode;const i=instances[index],plan=saved?.plan||i.plan;recordIndex=saved?records.indexOf(saved):null;picker.value=String(index);
   document.getElementById('mode').textContent=mode==='guided'?'On your own':'Guided';
   QXCaseGuided.mount(app,plan,{mode,state:saved?.state,onChange:(state,summary)=>{
    if(recordIndex===null){recordIndex=records.length;records.push({plan,state,summary,database_question_id:i.database_id||null,subtopic_id:i.subtopic_id||null,created_at:new Date().toISOString(),llm_calls:0});}else Object.assign(records[recordIndex],{state,summary});
    try{localStorage.setItem(key,JSON.stringify(records));}catch{}showRecords();
   }});
   window.QXGuidedPreview.current={index,plan,mode};
  }
  window.QXGuidedPreview={bank,instances,open,records,current:null};
  const index=instances.findIndex(i=>(!query.get('family')||i.family.id===query.get('family'))&&(!query.get('case')||i.case.id===query.get('case'))&&(!query.get('variant')||i.variant?.id===query.get('variant')));
  open(index<0?0:index,query.get('mode')==='independent'?'independent':'guided');showRecords();
  picker.addEventListener('change',()=>open(Number(picker.value),mode));
  document.getElementById('mode').addEventListener('click',()=>open(Number(picker.value),mode==='guided'?'independent':'guided'));
  document.getElementById('theme').addEventListener('click',()=>{const theme=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=theme;localStorage.setItem('qx_theme',theme);document.getElementById('theme').textContent=theme==='dark'?'Light theme':'Dark theme';});
  document.getElementById('attempts').addEventListener('click',e=>{const b=e.target.closest('[data-reopen]');if(!b)return;const saved=records[Number(b.dataset.reopen)],index=instances.findIndex(i=>i.plan.id===saved.plan.id);open(index<0?0:index,saved.state.mode,saved);});
 }catch(error){app.textContent=error.message;}
});
