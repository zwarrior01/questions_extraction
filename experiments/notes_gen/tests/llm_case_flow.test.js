const assert=require('node:assert/strict');
require('../../../frontend/notes/figures.js');require('../../../frontend/notes/llm-case-flow.js');
global.window=global;require('../../../frontend/notes/solve-view.js');
const bank=require('../../qb/case_authoring/bank.reviewed.json'),C=QXLLMCaseFlow;
let count=0;function test(name,fn){fn();count++;console.log('ok '+name);}
test('valid supplied bank',()=>assert.deepEqual(C.validate(bank),[]));
test('all 27 supplied instances compile with no placeholders',()=>{let n=0;for(const f of bank.families)for(const c of f.cases)for(const v of f.variants){const i=C.compile(f,c,v.id);assert(!JSON.stringify(i.flow).includes('{{'));assert.equal(i.values,c.values);assert(!i.chain);n++;}assert.equal(n,27);});
test('formula colours follow known and target roles',()=>{const f=bank.families.find(f=>f.id==='components'),i=C.compile(f,f.cases[0],'x');const a=i.flow.moves.find(m=>m.kind==='board').ask.choices.join('');assert(a.includes('sv-bk'));assert(a.includes('sv-bt'));});
test('current intermediate is red, another unknown yellow, solved intermediate green',()=>{const f=bank.families.find(f=>f.id==='projectile'),i=C.compile(f,f.cases[0],'range'),boards=i.flow.moves.filter(m=>m.kind==='board');assert(boards[0].ask.choices.join('').includes('\\htmlClass{sv-bt}{u_x}'));assert(boards[2].ask.choices.join('').includes('\\htmlClass{sv-bk}{u_y}'));assert(boards[2].ask.choices.join('').includes('\\htmlClass{sv-bt}{T}'));});
test('no numerical answer is inserted in question',()=>{const f=bank.families[0],i=C.compile(f,f.cases[0],'x');assert(!i.problem.includes('17.3205'));});
test('duplicate MCQs rejected',()=>{const b=structuredClone(bank);const c=b.families[0].cases[0];c.options.x[0].value=c.options.x[1].value;assert(C.validate(b).some(e=>e.includes('duplicate')));});
test('untrusted generated markup rejected',()=>{const b=structuredClone(bank);b.families[0].variants[0].stem='<script>alert(1)</script>';assert(C.validate(b).some(e=>e.includes('untrusted')));});
test('display substitution never executes expressions',()=>assert.equal(C.fill('{{x}} + 3',{x:5}),'5 + 3'));
test('negative values are bracketed',()=>assert.equal(C.fill('2 * {{x}}',{x:-5}),'2 * (-5)'));
test('shuffling is deterministic and preserves authored option identity',()=>{assert.deepEqual(C.shuffle(['a','b','c'],3),C.shuffle(['a','b','c'],3));assert.deepEqual(C.shuffle(['a','b','c'],3).map(x=>x.index).sort(),[0,1,2]);});
const V=QXSolveView,ask=(expected,unit='m',extra={})=>({expected,unit,dp:2,practice_percent:5,...extra});
test('100-value examples and independent mode',()=>{assert.equal(V.gradeNumber('100.0',ask(100)).outcome,'correct');for(const x of ['96','104']){assert.equal(V.gradeNumber(x,ask(100)).outcome,'close');assert.equal(V.gradeNumber(x,ask(100),'independent').outcome,'retry');}assert.equal(V.gradeNumber('90',ask(100)).outcome,'retry');});
test('known mistake within 5 percent is rejected despite rounding',()=>{for(const x of ['35','35.01','34.99'])assert.equal(V.gradeNumber(x,ask(33.6,'m',{mistakes:[{value:35,working:'25 * 1.4 = 35'}]})).reason,'mistake');assert.equal(V.gradeNumber('33.61',ask(33.6,'m',{mistakes:[{value:35}]})).outcome,'close');});
test('sign feedback has priority over mistake feedback',()=>assert.equal(V.gradeNumber('12.5',ask(-12.5,'N',{mistakes:[{value:12.5}]})).reason,'sign'));
test('fraction, Unicode minus and equivalent units',()=>{for(const [input,expected,unit]of [['1/2',.5,'s'],['−12.5 N',-12.5,'N'],['1/10 km',100,'m'],['36 km/h',10,'m/s'],['5 m/s²',5,'m/s^2'],['1,00,000 cm',1000,'m'],['+100 m',100,'m']])assert.equal(V.gradeNumber(input,ask(expected,unit)).outcome,'correct',input);});
test('malformed numbers, ambiguous commas and wrong units do not silently parse',()=>{for(const input of ['2,45','1/0','1/2/3','10 trailing junk','NaN','1e999'])assert.equal(V.gradeNumber(input,ask(100)).outcome,'retry');assert.equal(V.gradeNumber('100 s',ask(100)).reason,'unit');});
test('fewer typed zeros do not change a correct value',()=>{assert.equal(V.gradeNumber('8.3',ask(8.3)).outcome,'correct');assert.equal(V.gradeNumber('8.3',ask(8.3333)).outcome,'close');});
test('near zero uses only an explicit absolute practice tolerance',()=>{assert.equal(V.gradeNumber('.01',ask(0,'m/s')).outcome,'retry');assert.equal(V.gradeNumber('.01',ask(0,'m/s',{near_zero_below:.1,absolute_tolerance:.02})).outcome,'close');assert.equal(V.gradeNumber('.01',ask(0,'m/s',{near_zero_below:.1,absolute_tolerance:.02}),'independent').outcome,'retry');});
test('missing precision setting fails without throwing',()=>assert.equal(V.gradeNumber('100',{expected:100,unit:'m'}).reason,'setting'));
test('step grading comes from data rather than a family name',()=>{const f=structuredClone(bank.families[0]);f.id='other_chapter_force';f.variants[0].steps[0].grading.practice_percent=2;f.variants[0].steps[0].grading.dp=3;const i=C.compile(f,f.cases[0],'x');assert.equal(i.numeric_settings.Fx.practice_percent,2);assert.equal(i.numeric_settings.Fx.dp,3);assert(i.id.includes('@2:'));});
test('other unknowns stay yellow when shown in a relationship',()=>{const f=structuredClone(bank.families.find(f=>f.id==='projectile'));f.variants[1].steps[0].formula_choices[0]='u_x=u_y';const i=C.compile(f,f.cases[0],'range');assert(i.flow.moves.find(m=>m.kind==='board').ask.choices.join('').includes('\\htmlClass{sv-bu}{u_y}'));});
test('same supplied question has reproducible choices',()=>{const f=bank.families[0];assert.deepEqual(C.compile(f,f.cases[0],'x',2),C.compile(f,f.cases[0],'x',2));});
test('simple matching offers supplied values and an unknown, never calculated answers',()=>{
 const f=bank.families.find(f=>f.id==='projectile'),c=f.cases[0],i={...C.compile(f,c,'range',2),family:f,case:c,seed:2};
 const saved=JSON.stringify(i),flow=C.valueMatchingFlow(i),m=flow.moves[0];
 assert.equal(m.tag,'Match the values');assert(m.valueMatching);
 const allowed=new Set(f.variants.find(v=>v.id==='range').givens.map(id=>String(c.values[id])+(f.quantities.find(q=>q.id===id).unit==='1'?'':' '+f.quantities.find(q=>q.id===id).unit)));
 allowed.add('To find (?)');
 for(const row of m.rows){assert(row.ask.prompt.includes('=$'));assert(row.ask.choices.every(text=>allowed.has(text)));assert.equal(row.ask.choices[row.ask.answer],row.target?'To find (?)':row.value);}
 assert.deepEqual(flow.moves.slice(1),i.flow.moves.slice(1));assert.equal(JSON.stringify(i),saved);assert.deepEqual(C.valueMatchingFlow(i),flow);
});
test('matching reuses equal given values and keeps conceptual decisions intact',()=>{
 const f=structuredClone(bank.families.find(f=>f.id==='projectile'));f.cases[0].values.sine=f.cases[0].values.cosine;
 const i={...C.compile(f,f.cases[0],'range'),family:f,seed:1},m=C.valueMatchingFlow(i).moves[0];
 for(const row of m.rows)assert.equal(new Set(row.ask.choices).size,row.ask.choices.length);
 const decision={kind:'decision',flow:{moves:[]}};assert.equal(C.valueMatchingFlow(decision),decision.flow);
});
console.log(count+' total tests passed');
