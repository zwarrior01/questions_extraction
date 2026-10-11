/* Review loader only. QXCaseGuided displays supplied values and derives no physics. */
document.addEventListener('DOMContentLoaded',async()=>{
 const app=document.getElementById('app'),picker=document.getElementById('question-picker'),key='qx.original-generation.review.v1',esc=QXSolveView.esc;
 let records=[];try{records=JSON.parse(localStorage.getItem(key)||'[]');if(!Array.isArray(records))records=[];}catch{}
 const list=()=>document.getElementById('attempts').innerHTML=records.map((r,k)=>'<p>'+esc(r.plan.title+' · '+r.summary.outcome)+' <button data-reopen="'+k+'">Reopen</button></p>').join('')||'No attempts yet.';
 try{
  const response=await fetch('data/original-generation/review.v1.json');if(!response.ok)throw Error('Review plans did not load');
  const bank=await response.json();if(bank.schema!=='qx-original-review-preview/v1'||bank.status!=='in_review'||bank.plans.length!==5)throw Error('Invalid review fixture');
  const plans=bank.plans;let current=0,mode='guided',record=null;
  picker.innerHTML=plans.map((p,k)=>'<option value="'+k+'">'+esc(p.title)+'</option>').join('');
  function open(index,newMode='guided',saved=null){
   current=index;mode=newMode;record=saved?records.indexOf(saved):null;picker.value=String(index);const plan=saved?.plan||plans[index];
   document.getElementById('mode').textContent=mode==='guided'?'On your own':'Guided';
   QXCaseGuided.mount(app,plan,{mode,state:saved?.state,onChange:(state,summary)=>{const value={plan,state,summary,llm_calls:0,status:'in_review'};if(record===null){record=records.length;records.push(value);}else records[record]=value;try{localStorage.setItem(key,JSON.stringify(records));}catch{}list();}});
  }
  window.QXOriginalGeneration={plans,open,records};open(0);list();
  picker.addEventListener('change',()=>open(Number(picker.value),mode));document.getElementById('mode').addEventListener('click',()=>open(current,mode==='guided'?'independent':'guided'));
  document.getElementById('theme').addEventListener('click',()=>{const theme=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=theme;try{localStorage.setItem('qx_theme',theme);}catch{}});
  document.getElementById('attempts').addEventListener('click',event=>{const button=event.target.closest('[data-reopen]');if(!button)return;const saved=records[Number(button.dataset.reopen)];open(Math.max(0,plans.findIndex(p=>p.id===saved.plan.id)),saved.state.mode,saved);});
 }catch(error){app.textContent=error.message;}
});
