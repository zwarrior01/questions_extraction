/* Loads complete stored practice plans; no physics solving and no privileged browser key. */
(function(root){
 'use strict';
 const C = root.QXLLMCaseFlow;
 const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
 function fromDatabase(data){
  if(data?.schema !== 'qx-interactive-practice/v1' || data.source !== 'database' || !Array.isArray(data.questions))throw Error('Invalid practice database response');
  const instances=[],families=new Map(),ids=new Set();
  for(const row of data.questions){
   if(!UUID.test(row.id)||!UUID.test(row.subtopic_id)||row.chapter_id!==data.chapter_id||ids.has(row.id)||!['approved','in_review'].includes(row.status)||(!data.preview&&row.status!=='approved'))throw Error('Invalid stored question identity or status');
   ids.add(row.id);
   const snap=row.payload?.snapshot,stored=row.payload?.instance;
   if(!snap?.family||!snap.case||!Number.isInteger(snap.seed)||snap.seed<1||!stored)throw Error('Incomplete stored question');
   const family=snap.family,bank={schema:'qx-llm-cases/v1',status:'in_review',chapter:'Stored practice',families:[family]};
   const issues=C.validate(bank);if(issues.length)throw Error('Invalid stored plan: '+issues.join('; '));
   // Compilation only substitutes supplied values and builds presentation/choices. No answer calculation.
   // Compare with the persisted plan to reject a stale/different renderer rather than silently regenerate it.
   const display=C.compile(family,snap.case,snap.variant,snap.seed);
   const same=(a,b)=>{if(a===null||b===null||typeof a!=='object'||typeof b!=='object')return a===b;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,j)=>k===bk[j]&&same(a[k],b[k]));};
   if(!same(display,stored)||row.blueprint_id!==family.id||row.blueprint_version!==family.version||row.case_id!==snap.case.id||row.variant_id!==snap.variant||row.seed!==snap.seed)throw Error('Stored plan/version mismatch; reopen the saved snapshot or update the preview renderer');
   const instance={...stored,family,case:snap.case,seed:snap.seed,database_id:row.id,subtopic_id:row.subtopic_id,alignment:row.alignment,delivery_source:'database'};
   instances.push(instance);
   families.set(family.id+'@'+family.version,family);
  }
  if(data.count!==instances.length)throw Error('Incomplete practice database response');
  return {bank:{schema:'qx-llm-cases/v1',status:'in_review',chapter:'Stored practice',families:[...families.values()]},instances,source:'database',preview:!!data.preview,subtopics:data.subtopics||[]};
 }
 async function loadDatabase({chapterId,subtopicId,preview=false,fetcher=root.fetch.bind(root)}){
  if(!UUID.test(chapterId)||subtopicId&&!UUID.test(subtopicId))throw Error('Choose a valid chapter/subtopic');
  const query=new URLSearchParams();if(preview)query.set('preview','1');if(subtopicId)query.set('subtopic_id',subtopicId);
  const response=await fetcher('/api/interactive-practice/chapters/'+encodeURIComponent(chapterId)+'/questions?'+query);
  const data=await response.json();
  if(!response.ok)throw Error(data.detail||'Practice database unavailable');
  if(data.questions?.length===0)throw Error(preview?'No review questions have been imported for this chapter/subtopic.':'No approved practice questions here yet. Use the local owner preview to test in-review questions.');
  return fromDatabase(data);
 }
 root.QXPracticeStore={fromDatabase,loadDatabase};
})(typeof window!=='undefined'?window:globalThis);
