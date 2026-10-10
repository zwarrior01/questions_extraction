'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../../..'),qb=path.join(root,'frontend/notes/data/qb');
const QX=require(path.join(root,'frontend/notes/qb-core.js'));require(path.join(root,'frontend/notes/qb-generic.js'));
const read=(type,n,v)=>JSON.parse(fs.readFileSync(path.join(qb,type,`phys11.mip.${n}.v${v}.json`),'utf8'));
const versions={graph_vyt:2,proj_synthesis:2,vec_products:2,motion_statements:2,xy_const:3};
test('review-fix versions validate, regenerate exactly, and preserve retired pools',()=>{
 const index=JSON.parse(fs.readFileSync(path.join(qb,'instances/index.json')));
 for(const [n,v] of Object.entries(versions)){
  const t=read('templates',n,v);assert.deepEqual(QX.validateTemplate(t),[]);
  assert.ok(index.retired.some(p=>p.template===`phys11.mip.${n}@${v-1}`));
  for(const i of read('instances',n,v).instances){assert.deepEqual(QX.checkInstance(t,i).filter(c=>!c.ok),[],i.id);const{checks,fresh_check,...stored}=i;assert.deepEqual(JSON.parse(JSON.stringify(QX.generate(t,i.variant,i.context,i.seed))),stored);}
 }
});
test('optional explanation prompts do not supply statement answers',()=>{
 const t=read('templates','motion_statements',2);
 for(const v of ['speed','acceleration'])assert.match(t.variants[v].reflection.prompt,/reasoning|choices/);
 assert.doesNotMatch(t.variants.speed.reflection.prompt,/accelerate|constant|circular/);
 assert.doesNotMatch(t.variants.acceleration.reflection.prompt,/fail|endpoint|varies/);
});
test('numeric height option rank varies and option IDs do not identify correct answers',()=>{
 for(const n of ['graph_vyt','proj_synthesis']){
  const ranks=new Set();
  for(const i of read('instances',n,2).instances.filter(i=>i.variant==='height_mcq')){
   const p=i.steps.at(-1).parts.at(-1),opts=[...p.options].sort((a,b)=>a.value-b.value);ranks.add(opts.findIndex(o=>o.correct));
   assert.ok(p.options.every(o=>/^value_\d$/.test(o.id)));assert.equal(p.options.filter(o=>o.correct).length,1);
  }assert.ok(ranks.size>=3,n);
 }
});
test('angle matching uses plausible computed errors, not three round special angles',()=>{
 for(const i of read('instances','vec_products',2).instances.filter(i=>i.variant==='matching')){
  const p=i.steps[0].parts[2];assert.equal(p.options.length,4);
  assert.ok(p.options.filter(o=>![0,90,180].includes(o.value)).length>=3,i.id);
 }
});
test('signed product working is parenthesized and has no adjacent plus/minus signs',()=>{
 for(const i of read('instances','vec_products',2).instances){
  const text=JSON.stringify(i.steps);assert.doesNotMatch(text,/\+-|--/);
 }
});
test('assertion/reason includes eight cases, balanced four verdicts and contextual assumptions',()=>{
 const rows=read('instances','motion_statements',2).instances.filter(i=>i.variant==='assertion_reason');
 assert.equal(new Set(rows.map(i=>i.params.arcase)).size,8);
 for(const outcome of ['0','1','2','3'])assert.equal(rows.filter(i=>i.answer.options[0]===outcome).length,4);
 assert.ok(rows.filter(i=>i.params.arcase!=='top'&&i.params.arcase!=='unrelated').every(i=>!i.question.stem.includes('projectile statements')));
});
test('three-line errors cover every line, including the independent magnitude mistake',()=>{
 const rows=read('instances','xy_const',3).instances.filter(i=>i.variant==='spot_error');
 for(const line of [1,2,3])assert.equal(rows.filter(i=>i.fault.line===line).length,2);
});
