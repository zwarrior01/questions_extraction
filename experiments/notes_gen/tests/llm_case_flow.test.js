const assert=require('node:assert/strict');
require('../../../frontend/notes/figures.js');require('../../../frontend/notes/llm-case-flow.js');
const bank=require('../../qb/case_authoring/bank.reviewed.json'),C=QXLLMCaseFlow;
let count=0;function test(name,fn){fn();count++;console.log('ok '+name);}
test('valid supplied bank',()=>assert.deepEqual(C.validate(bank),[]));
test('all 27 supplied instances compile with no placeholders',()=>{let n=0;for(const f of bank.families)for(const c of f.cases)for(const v of f.variants){const i=C.compile(f,c,v.id);assert(!JSON.stringify(i.flow).includes('{{'));assert.equal(i.values,c.values);assert(!i.chain);n++;}assert.equal(n,27);});
test('formula colours follow known and target roles',()=>{const f=bank.families.find(f=>f.id==='components'),i=C.compile(f,f.cases[0],'x');const a=i.flow.moves.find(m=>m.kind==='board').ask.choices.join('');assert(a.includes('sv-bk'));assert(a.includes('sv-bt'));});
test('intermediate unknown is yellow',()=>{const f=bank.families.find(f=>f.id==='projectile'),i=C.compile(f,f.cases[0],'range');assert(i.flow.moves.find(m=>m.kind==='board').ask.choices.join('').includes('sv-bu'));});
test('no numerical answer is inserted in question',()=>{const f=bank.families[0],i=C.compile(f,f.cases[0],'x');assert(!i.problem.includes('17.3205'));});
test('duplicate MCQs rejected',()=>{const b=structuredClone(bank);const c=b.families[0].cases[0];c.options.x[0].value=c.options.x[1].value;assert(C.validate(b).some(e=>e.includes('duplicate')));});
test('untrusted generated markup rejected',()=>{const b=structuredClone(bank);b.families[0].variants[0].stem='<script>alert(1)</script>';assert(C.validate(b).some(e=>e.includes('untrusted')));});
test('display substitution never executes expressions',()=>assert.equal(C.fill('{{x}} + 3',{x:5}),'5 + 3'));
test('negative values are bracketed',()=>assert.equal(C.fill('2 * {{x}}',{x:-5}),'2 * (-5)'));
test('shuffling is deterministic and preserves authored option identity',()=>{assert.deepEqual(C.shuffle(['a','b','c'],3),C.shuffle(['a','b','c'],3));assert.deepEqual(C.shuffle(['a','b','c'],3).map(x=>x.index).sort(),[0,1,2]);});
console.log(count+' tests passed');
