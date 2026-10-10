const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
require('../../../frontend/notes/figures.js');require('../../../frontend/notes/llm-case-flow.js');require('../../../frontend/notes/case-guided-data.js');require('../../../frontend/notes/case-guided-store.js');global.window=globalThis;require('../../../frontend/notes/solve-view.js');
const D=QXCaseGuidedData,bank=require('../../../frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v3.json');
const plans=()=>bank.families.flatMap(f=>(f.items||f.cases).flatMap((c,k)=>(f.kind==='decision'?[{id:'decision'}]:f.variants).map(v=>({f,c,v,p:D.compile(f,c,v.id,k+1)}))));
test('five new versions: all 22 plans are deterministic, bounded and supplied, without a physics engine',()=>{
 assert.deepEqual(D.validate(bank),[]);const before=JSON.stringify(bank);assert.equal(plans().length,22);
 for(const {f,c,v,p}of plans()){
  assert.deepEqual(p,D.compile(f,c,v.id,p.seed));assert(p.steps.length+(p.kind==='numerical'?1:0)<=4);assert(p.givens.length+p.asked.length<=6);assert.equal(p.schema,'qx-guided-plan/v2');assert(!p.chain);assert(!p.problem.includes('{{'));
  for(const s of p.steps){assert(s.hints.length);assert(s.worked.length);if(s.type==='numeric'){assert.equal(s.expected,c.values[s.target]);if(s.formula)assert.equal(s.formula.choices.length,3);}else assert(s.choices.length>=3&&s.choices.length<=4&&s.reasons.every(Boolean));}
 }
 assert.equal(JSON.stringify(bank),before);assert.equal(typeof QXMath,'undefined');
});
test('obstacle only asks for clearance, with stored t and y as intermediate steps and six slots',()=>{
 const {p}=plans().find(x=>x.f.id==='core_obstacle');assert.deepEqual(p.asked.map(q=>q.id),['margin']);assert.equal(p.givens.length,5);assert.deepEqual(p.steps.map(s=>s.title),['Time to the wall','Height there','Clearance']);assert.equal(p.asked[0].label,String.raw`\Delta h`);
});
test('every numerical worked line starts with its symbolic relation, then substitution and result',()=>{
 assert.equal(D.unit('1'),'');
 for(const {f,v,p} of plans().filter(x=>x.p.kind==='numerical')){
  assert.equal(f.version,4);
  assert(p.givens.filter(g=>g.unit==='1').every(g=>!g.display.includes('mathrm{1}')));
  v.presentation.steps.forEach((s,k)=>s.worked.forEach((w,j)=>{
   assert(w.formula && !w.formula.includes('{{'));
   assert(w.tex.startsWith(w.formula+'='));
   assert(p.steps[k].worked[j].startsWith('$'+w.formula+'='));
   assert(w.tex.split('=').length>=4);
  }));
 }
});
test('coloured formula choices distinguish known, current target and other unknown',()=>{
 const {p}=plans().find(x=>x.f.id==='projectile'&&x.v.id==='flight_time'),text=p.steps[0].formula.choices.join('');assert(text.includes('cg-known'));assert(text.includes('cg-target'));
 const f=structuredClone(bank.families.find(x=>x.id==='projectile'));f.variants[0].presentation.steps[0].formula.choices[1]=String.raw`u_y=u_x`;
 assert(D.compile(f,f.cases[0],'flight_time').steps[0].formula.choices.join('').includes('cg-unknown'));
});
test('solution review colours each target red and earlier results green without changing the supplied plan',()=>{
 const {p}=plans().find(x=>x.f.id==='projectile'&&x.v.id==='range'),before=JSON.stringify(p),review=D.solutionReview(p);
 assert.deepEqual(new Set(review.unknowns),new Set(['u_y','T','u_x']));
 assert(review.steps[0].lines[0].includes(String.raw`\htmlClass{cg-target}{u_y}`));
 assert(review.steps[0].lines[0].includes(String.raw`\htmlClass{cg-known}{u}`));
 assert(review.steps[0].lines[1].includes(String.raw`\htmlClass{cg-known}{u_y}`));
 assert(review.steps[1].lines[1].includes(String.raw`\htmlClass{cg-target}{R}`));
 assert(review.steps[1].lines[1].includes(String.raw`\htmlClass{cg-known}{u_x}`));
 assert(review.steps[1].lines[1].includes(String.raw`\htmlClass{cg-known}{T}`));
 assert.equal(JSON.stringify(p),before);
 const sample={kind:'numerical',givens:[{label:'b'}],asked:[{label:'a'}],steps:[{label:'a',title:'First',worked:['$a=b+c=1+2=3$']},{label:'c',title:'Later',worked:['$c=b+1=1+1=2$']}]};
 assert(D.solutionReview(sample).steps[0].lines[0].includes(String.raw`\htmlClass{cg-unknown}{c}`));
});
test('known mistake near 35 precedes close; units, signs, near zero and independent exclusions',()=>{
 const {p}=plans().find(x=>x.f.id==='projectile'&&x.c.id==='c3'&&x.v.id==='range'),s=p.steps[1],a={expected:s.expected,unit:s.unit,...s.grading,mistakes:s.mistakes};
 for(const raw of ['35.01 m','34.99 m'])assert.equal(QXSolveView.gradeNumber(raw,a).reason,'mistake');
 assert.equal(QXSolveView.gradeNumber('34 m',a).outcome,'close');assert.equal(QXSolveView.gradeNumber('34 m',a,'independent').outcome,'retry');assert.equal(QXSolveView.gradeNumber('-33.6 m',a).reason,'sign');
 assert.equal(QXSolveView.gradeNumber('100 ms',{expected:.1,unit:'s',dp:2,practice_percent:0}).outcome,'correct');assert.equal(QXSolveView.gradeNumber('.02',{expected:0,unit:'m',dp:2,practice_percent:5}).outcome,'retry');
});
test('malformed presentation and dangerous author markup are rejected',()=>{
 const b=structuredClone(bank);b.families[0].variants[0].presentation.steps[0].formula.reasons=[];assert(D.validate(b).some(x=>x.includes('formula')));
 const bad=structuredClone(bank);bad.families[0].variants[0].stem='<script>alert(1)</script>';assert(D.validate(bad).some(x=>x.includes('markup')));
});
test('mixed database rows preserve all identities, guided plans, and reject tampered snapshots',()=>{
 const rows=JSON.parse(fs.readFileSync(path.join(process.env.QB_GUIDED_READY||'/workspace/work/guided-phase1-ready','questions.json'))),chapter=rows[0].chapter_id;
 const envelope={schema:'qx-interactive-practice/v1',source:'database',chapter_id:chapter,count:rows.length,preview:true,questions:rows};
 const result=QXCaseGuidedStore.fromDatabase(envelope);assert.equal(result.instances.length,22);assert.equal(result.legacy,102);assert.equal(result.instances[0].database_id,rows.find(r=>r.schema_version===2).id);
 const altered=structuredClone(envelope);altered.questions.find(r=>r.schema_version===2).payload.instance.answer='wrong';assert.throws(()=>QXCaseGuidedStore.fromDatabase(altered),/mismatch/);
 assert.throws(()=>QXCaseGuidedStore.fromDatabase({...envelope,preview:false}),/status/);
});
