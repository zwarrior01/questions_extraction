/* LLM case bank -> existing stored-flow view. No physics solving or expression execution.
   Values, correct keys, workings and figure parameters come from reviewed JSON.
   Rendering geometry and comparing a student entry are presentation/grading, not answer generation. */
(function(root){
 'use strict';
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const format=n=>Number.isInteger(n)?String(n):String(Number(n.toFixed(4)));
 const fill=(s,values)=>String(s).replace(/\{\{([A-Za-z][\w]*)\}\}/g,(_,id)=>{
   if(!Object.hasOwn(values,id))throw Error('Unfilled value '+id);
   return values[id]<0?'('+format(values[id])+')':format(values[id]);
 });
 const noMarkup=s=>!/<(?:script|iframe|img)|javascript:|\\(?:href|url|htmlClass|htmlId|htmlData|includegraphics)/i.test(s);
 function validate(bank){
  const errors=[];
  if(bank.schema!=='qx-llm-cases/v1'||bank.status!=='in_review')errors.push('Wrong schema or review status');
  if(!Array.isArray(bank.families)||!bank.families.length)return [...errors,'Missing families'];
  const ids=new Set();
  for(const f of bank.families){
   if(ids.has(f.id))errors.push('Duplicate family '+f.id);ids.add(f.id);
   const quantities=new Map(f.quantities.map(q=>[q.id,q]));
   if(quantities.size!==f.quantities.length)errors.push(f.id+': duplicate quantity');
   for(const c of f.cases){
    if([...quantities.keys()].some(k=>!Number.isFinite(c.values[k])))errors.push(f.id+': non-finite/missing value');
    for(const variant of f.variants){
     const options=c.options[variant.id],key=c.correct_option_index[variant.id];
     if(!Array.isArray(options)||options.length!==4||!Number.isInteger(key)||key<0||key>=options.length){errors.push(f.id+': invalid option key');continue;}
     const target=variant.targets.at(-1);
     if(Math.abs(options[key].value-c.values[target])>.0051)errors.push(f.id+': option key disagrees with supplied answer');
     if(new Set(options.map(o=>o.value.toFixed(2))).size!==4)errors.push(f.id+': duplicate rounded options');
     if([...variant.givens,...variant.targets,...variant.steps.map(s=>s.target)].some(k=>!quantities.has(k)))errors.push(f.id+': unknown quantity reference');
     for(const s of variant.steps){
      for(const [list,idx]of[['formula_choices','correct_formula_index'],['substitution_choices','correct_substitution_index']]){
       if(!Array.isArray(s[list])||s[list].length!==3||new Set(s[list]).size!==3||!Number.isInteger(s[idx])||s[idx]<0||s[idx]>=3)errors.push(f.id+': invalid step choices');
      }
     }
    }
    for(const fig of c.figures||[]){
     if(!root.QXFigures)errors.push('Figure renderer missing');
     else errors.push(...root.QXFigures.validate(fig.tool,fig.params).map(e=>f.id+': '+e));
    }
    const strings=[];
    function collect(x){if(typeof x==='string')strings.push(x);else if(Array.isArray(x))x.forEach(collect);else if(x&&typeof x==='object')Object.values(x).forEach(collect);}
    collect(f);
    for(const s of strings){if(!noMarkup(s))errors.push(f.id+': untrusted markup');try{fill(s,c.values);}catch(e){errors.push(e.message);}}
   }
  }
  return [...new Set(errors)];
 }
 function shuffle(list,seed){
  const out=list.map((value,index)=>({value,index}));let x=seed>>>0;
  for(let i=out.length-1;i>0;i--){x=(Math.imul(x,1664525)+1013904223)>>>0;const j=x%(i+1);[out[i],out[j]]=[out[j],out[i]];}
  return out;
 }
 function choice(prompt,texts,answer,seed,hints=[]){
  const order=shuffle(texts,seed);
  return {prompt,choices:order.map(x=>x.value),answer:order.findIndex(x=>x.index===answer),why:order.map(()=> 'Check the quantities and the relationship.'),hints};
 }
 function paint(tex,f,known,targets){
  const labels=f.quantities.map(q=>q.label).sort((a,b)=>b.length-a.length);
  const escaped=labels.map(x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'));
  if(!labels.length)return tex;
  const rx=new RegExp('(?<![A-Za-z])('+escaped.join('|')+')(?![A-Za-z])','g');
  return tex.replace(rx,label=>{const q=f.quantities.find(q=>q.label===label),cls=known.has(q.id)?'sv-bk':targets.has(q.id)?'sv-bt':'sv-bu';return '\\htmlClass{'+cls+'}{'+label+'}';});
 }
 function compile(f,c,variantId,seed=1){
  const variant=f.variants.find(v=>v.id===variantId);if(!variant)throw Error('Unknown variant');
  const values=c.values,q=id=>f.quantities.find(q=>q.id===id),valueText=id=>format(values[id])+(q(id).unit==='1'?'':' '+q(id).unit);
  const targetSet=new Set(variant.targets),known=new Set(variant.givens),roles=id=>known.has(id)?'known':targetSet.has(id)?'target':'unknown';
  const names=f.quantities.map(q=>q.name),matchIds=[...variant.givens,...variant.targets.filter(x=>!variant.givens.includes(x))];
  const rows=matchIds.map((id,k)=>({label:q(id).label,value:valueText(id),target:targetSet.has(id),from:valueText(id),ask:choice(targetSet.has(id)?'Which quantity must you find: '+q(id).name+'?':'Match '+valueText(id)+' to its quantity.',names,f.quantities.findIndex(x=>x.id===id),seed+k)}));
  // Keep matching choices focused; the target row explicitly distinguishes "to find" from givens.
  for(const [k,row]of rows.entries()){
   const id=matchIds[k],others=f.quantities.filter(x=>x.id!==id).slice(0,2),items=[q(id),...others];
   row.ask=choice(targetSet.has(id)?'What quantity does the question ask you to find?':'What quantity does '+valueText(id)+' give?',items.map(x=>x.name),0,seed+k);
  }
  const moves=[{kind:'match',tag:'Identify the givens and what to find',rows,asked:true}];
  variant.steps.forEach((s,k)=>{
   const target=q(s.target), formulas=s.formula_choices.map(t=>paint(t,f,known,targetSet));
   moves.push({kind:'board',tag:'Choose a relationship',asked:true,rows:[],ask:choice('Choose the relationship for '+target.name+'.',formulas.map(t=>'$'+t+'$'),s.correct_formula_index,seed+10+k,[fill(s.hint,values)])});
   moves.push({kind:'work',tag:'Substitute the values',say:'',lines:[fill(s.substitution_choices[s.correct_substitution_index],values)],asked:true,ask:choice('Which substitution fits the given values?',s.substitution_choices.map(t=>'$'+fill(t,values)+'$'),s.correct_substitution_index,seed+30+k,[fill(s.hint,values)])});
   const final=variant.targets.includes(s.target),mistakes=s.target===variant.targets.at(-1)?c.options[variant.id].filter((_,i)=>i!==c.correct_option_index[variant.id]).map(o=>({value:o.value,working:fill(o.working,values)})):[];
   moves.push({kind:'work',tag:'Calculate '+target.name,lines:[fill(s.working,values)],asked:true,ask:{type:'numeric',prompt:'Enter '+target.name+' to two decimal places.',expected:values[s.target],unit:target.unit==='1'?'':target.unit,dp:2,practice_percent:final&&f.id!=='components'?5:0,hints:[fill(s.hint,values)],mistakes}});
   known.add(s.target);
  });
  const answer=variant.targets.map(id=>'$'+q(id).label+' = '+values[id].toFixed(2)+'$ '+(q(id).unit==='1'?'':q(id).unit)).join(' · ');
  moves.push({kind:'answer',tag:'Answer',text:answer});
  return {id:f.id+':'+c.id+':'+variant.id,kind:'numerical',problem:fill(variant.stem,values)+' '+fill(variant.ask,values),given:variant.givens.map(id=>({from:valueText(id)})),flow:{moves},answer,roles:Object.fromEntries(f.quantities.map(q=>[q.id,roles(q.id)])),figures:c.figures||[],variant,values};
 }
 root.QXLLMCaseFlow={validate,compile,fill,shuffle,esc};
})(typeof window!=='undefined'?window:globalThis);
