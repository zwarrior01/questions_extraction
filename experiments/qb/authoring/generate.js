/* Compile an independently authored, Muse-worded template into checked practice instances.
   node experiments/qb/authoring/generate.js [--count 12]
   Output is separate from served chapter pools and never touches a database. */
'use strict';
const fs=require('fs'),path=require('path'),cp=require('child_process');
const HERE=__dirname,ROOT=path.resolve(HERE,'../../..'),NOTES=path.join(ROOT,'frontend/notes');
const Q=require(NOTES+'/qb-core.js');require(NOTES+'/qb-generic.js');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const write=(p,x)=>fs.writeFileSync(p,JSON.stringify(x,null,2)+'\n');
function generate(t,variant,count){
 const errors=Q.validateTemplate(t);if(errors.length)throw Error(errors.join('; '));
 if(!Number.isInteger(count)||count<1||count>200)throw Error('count must be 1..200; produce finite pools for review');
 const rows=[],seen=new Set(),contexts=Object.keys(t.contexts);let rejected=0;
 for(let seed=1;seed<=count*200 && rows.length<count;seed++){
  const context=contexts[rows.length%contexts.length],i=Q.generate(t,variant,context,seed);
  const checks=Q.checkInstance(t,i),signature=JSON.stringify(i.params);
  if(checks.some(c=>!c.ok)||seen.has(signature)){rejected++;continue;}
  i.checks=checks;rows.push(i);seen.add(signature);
 }
 if(rows.length!==count)throw Error(`Only ${rows.length}/${count} unique valid instances; revise the parameter space rather than silently duplicating`);
 rows.forEach(i=>{i.fresh_check=Q.freshFor(i,rows,[])?.id||null;});return{rows,rejected};
}
function main(){
 const args=process.argv.slice(2),count=args.includes('--count')?Number(args[args.indexOf('--count')+1]):12;
 const t=read(HERE+'/pilot/template.draft.json'),b=read(HERE+'/trajectory-eliminate-time.blueprint.json');
 const {rows,rejected}=generate(t,b.generation.variant,count);
 const py=cp.spawnSync(process.env.PYTHON||'python',['-c',`
import json,sys,copy
from pathlib import Path
sys.path.insert(0,'experiments/qb')
import reference
x=json.load(sys.stdin);t=copy.deepcopy(x['template']);t['id']=x['reference_template_id']
fails=[(i['id'],reference.check_generic(t,i)) for i in x['instances']]
print(json.dumps({'instances':len(fails),'failures':[(id,errs) for id,errs in fails if errs]}))
`],{timeout:15000,cwd:ROOT,input:JSON.stringify({template:t,instances:rows,reference_template_id:t.provenance.base_template.split('@')[0]}),encoding:'utf8'});
 if(py.status!==0)throw Error('Independent reference failed: '+py.stderr);const ref=JSON.parse(py.stdout);
 if(ref.failures.length)throw Error(JSON.stringify(ref.failures));
 write(HERE+'/pilot/instances.draft.json',{schema:'qx-qb-pool/v1',template_id:t.id,template_version:t.version,template_status:'in_review',engine:Q.ENGINE,counts:{[b.generation.variant]:rows.length},instances:rows});
 write(HERE+'/pilot/validation.json',{instance_checks:'pass',independent_reference:ref,instances:rows.length,rejected_candidates:rejected,contexts:[...new Set(rows.map(i=>i.context))],physics_fields_unchanged:true,human_subject_approval:false,source_similarity_check:'Not performed against a full source bank; no originality or permission guarantee.',publishable:false});
 // DB-ready records are proposals only; a reviewed import and the actual server integration remain separate.
 write(HERE+'/pilot/database-export.json',{status:'in_review',migration_applied:false,qb_templates:[{id:t.id,version:t.version,status:t.status,kind:t.kind,skill_key:t.skill.key,spec:t,provenance:t.provenance}],qb_instances:rows.map(i=>({template_id:t.id,template_version:t.version,variant:i.variant,context:i.context,seed:i.seed,params:i.params,plan:i,answer:i.answer,checks:i.checks,status:'in_review'}))});
 const previewDir=path.join(NOTES,'data/qb/authoring-pilot');fs.mkdirSync(previewDir,{recursive:true});
 for(const file of ['template.draft.json','instances.draft.json','validation.json'])fs.copyFileSync(path.join(HERE,'pilot',file),path.join(previewDir,file));
 console.log(JSON.stringify({instances:rows.length,independent_check:'pass',rejected,status:'in_review',database_writes:0}));
}
if(require.main===module)main();module.exports={generate};
