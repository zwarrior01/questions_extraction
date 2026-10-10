'use strict';
const test=require('node:test'),a=require('node:assert/strict'),fs=require('fs'),path=require('path');
const N=path.resolve(__dirname,'../../../frontend/notes'),Q=require(N+'/qb-core.js');require(N+'/qb-generic.js');
const names=['position_function','trajectory_equation','graphical_addition'];
for(const name of names)test(name+' is deterministic and validates all generated plans',()=>{
 const t=JSON.parse(fs.readFileSync(N+'/data/qb/templates/phys11.mip.'+name+'.v1.json'));
 const pool=JSON.parse(fs.readFileSync(N+'/data/qb/instances/phys11.mip.'+name+'.v1.json'));
 a.deepEqual(Q.validateTemplate(t),[]);a.equal(t.status,'in_review');
 for(const i of pool.instances){a.deepEqual(Q.checkInstance(t,i).filter(x=>!x.ok),[]);const r=Q.generate(t,i.variant,i.context,i.seed);a.deepEqual(r.question,i.question);a.deepEqual(r.steps,i.steps);}
});
test('vector figure reuses existing library, hides the answer and detects tampered geometry',()=>{
 const t=JSON.parse(fs.readFileSync(N+'/data/qb/templates/phys11.mip.graphical_addition.v1.json'));
 const pool=JSON.parse(fs.readFileSync(N+'/data/qb/instances/phys11.mip.graphical_addition.v1.json'));
 for(const i of pool.instances){a.ok(i.check_parts.includes('arrow'));a.equal(i.check_parts.length,3);const svg=Q.renderFigure(i.figure);a.ok(svg.includes('<svg'));a.ok(!svg.includes('data-figpart="qb-vector-construction:resultant"'));for(const v of i.figure.params.vertices)a.ok(svg.includes('>'+v.label+'</text>'));}
 const bad=structuredClone(pool.instances[0]);bad.figure.params.vertices[2].x+=1;a.ok(Q.checkInstance(t,bad).some(c=>c.id==='construction_endpoint'&&!c.ok));
});
test('trajectory accepts equivalent inverse-length units and rejects the gravity sign error',()=>{
 const i=JSON.parse(fs.readFileSync(N+'/data/qb/instances/phys11.mip.trajectory_equation.v1.json')).instances[0];const part=i.steps.at(-1).parts.at(-1);
 a.equal(Q.judgeNumber(part,`${part.value} m^-1`,{}).kind,'right');a.notEqual(Q.judgeNumber(part,`${-part.value} m^-1`,{}).kind,'right');
});

test('graph vertex names do not make the sum endpoint always the alphabetically last point',()=>{
 const t=JSON.parse(fs.readFileSync(N+'/data/qb/templates/phys11.mip.graphical_addition.v1.json'));const ranks=t.params.labels.options.map(l=>[l.start,l.corner,l.end].sort().indexOf(l.end));a.equal(new Set(ranks).size,3);
});
