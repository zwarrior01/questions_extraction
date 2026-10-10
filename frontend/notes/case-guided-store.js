/* v2 database delivery. Legacy rows stay available through their earlier preview; no writes. */
(function(root){
 const D=root.QXCaseGuidedData;
 const UUID=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
 const same=(a,b)=>JSON.stringify(normal(a))===JSON.stringify(normal(b));
 function normal(v){return Array.isArray(v)?v.map(normal):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,normal(v[k])])):v;}
 function fromDatabase(data){
  if(data.schema!=='qx-interactive-practice/v1'||data.source!=='database'||!Array.isArray(data.questions)||data.count!==data.questions.length)throw Error('Invalid practice response');
  const ids=new Set(),instances=[];let legacy=0;
  for(const row of data.questions){
   if(!UUID.test(row.id)||!UUID.test(row.subtopic_id)||row.chapter_id!==data.chapter_id||ids.has(row.id)||!['approved','in_review'].includes(row.status)||!data.preview&&row.status!=='approved')throw Error('Invalid stored identity/status');ids.add(row.id);
   if(row.schema_version===1){legacy++;continue;}
   if(row.schema_version!==2)throw Error('Unknown stored schema');
   const snap=row.payload?.snapshot,plan=row.payload?.instance;
   if(!snap?.family||!snap.case||!Number.isInteger(snap.seed)||snap.seed<1||!plan)throw Error('Incomplete guided snapshot');
   const issues=D.validate({schema:'qx-guided-cases/v2',status:'in_review',families:[snap.family]});if(issues.length)throw Error(issues.join('; '));
   if(!same(D.compile(snap.family,snap.case,snap.variant,snap.seed),plan)||row.blueprint_id!==snap.family.id||row.blueprint_version!==snap.family.version||row.case_id!==snap.case.id||row.variant_id!==snap.variant||row.seed!==snap.seed)throw Error('Stored guided plan/version mismatch');
   instances.push({family:snap.family,case:snap.case,variant:snap.family.variants?.find(v=>v.id===snap.variant),plan,database_id:row.id,subtopic_id:row.subtopic_id});
  }
  return {instances,legacy};
 }
 async function load({chapter,preview=false}){
  const response=await root.fetch('/api/interactive-practice/chapters/'+encodeURIComponent(chapter)+'/questions'+(preview?'?preview=1':'')),data=await response.json();
  if(!response.ok)throw Error(data.detail||'Practice database unavailable');
  return fromDatabase(data);
 }
 root.QXCaseGuidedStore={fromDatabase,load};
})(typeof window!=='undefined'?window:globalThis);
