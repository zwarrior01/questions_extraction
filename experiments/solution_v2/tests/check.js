const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const root=path.resolve(__dirname,'../../..');
for(const f of ['notes/figures','notes/math-core','shared/eqmotion','shared/longdiv','notes/figures-math','notes/figures-math2','notes/figures-math3','notes/figures-math4','notes/figures-math5','notes/figures-geom','notes/figures-phys','notes/figures-sci'])require(path.join(root,'frontend',f+'.js'));
require('../tools/visuals.js');global.window=global;require('../../../frontend/solution_v2/math-text.js');vm.runInThisContext(fs.readFileSync(path.join(root,'frontend/solution_v2/data.js'),'utf8'));
let count=0;const ok=(v,msg)=>{assert.ok(v,msg);count++;};
for(const l of SOLUTION_V2.lessons){V2Text.rich(l.question.text);(l.question.options||[]).forEach(o=>V2Text.rich(o));ok(l.scenes[0].phase==='Given'&&l.scenes[1].phase==='Find',l.id+' starts Given / Find');
 for(const s of l.scenes){for(const p of [0,.5,1]){
 const svg=QXFigures.render('v2_diagram',{mode:l.diagram,quantities:l.quantities,pose:s.pose,at:p},{id:'test'});ok(!/NaN|undefined|Infinity/.test(svg),l.id+' diagram');
 if(s.math){const m=s.math,errors=QXFigures.validate(m.tool,m.params);ok(!errors.length,l.id+' '+s.title+' '+errors.join(';'));const end=QXFigures.families[m.tool].animate.end(m.params);const svg=QXFigures.render(m.tool,{...m.params,at:p*end},{id:'math'});ok(!/NaN|undefined|Infinity/.test(svg),l.id+' math finite');}}
 s.focus.forEach(q=>ok(l.quantities.some(x=>x.id===q),'focus exists'));
 }}
ok(SOLUTION_V2.coverage.length===63,'63 questions routed');ok(SOLUTION_V2.lessons.length===10,'10 samples');
console.log(`v2 content/tools: ${count} checks pass; 10 samples; 75 scenes; 63 routing entries.`);
