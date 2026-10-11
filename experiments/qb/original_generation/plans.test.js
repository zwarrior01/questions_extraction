const test=require('node:test'),assert=require('node:assert/strict'),path=require('node:path');
require('../../../frontend/notes/figures.js');require('../../../frontend/notes/figures-phys.js');require('../../../frontend/notes/llm-case-flow.js');require('../../../frontend/notes/case-guided-data.js');global.window=globalThis;require('../../../frontend/notes/solve-view.js');
const bank=require('./generated-items.json'),review=require('../../../frontend/notes/data/original-generation/review.v1.json');
test('29 original plans stay within the supplied Guided Solve contract',()=>{
 assert.equal(bank.items.length,29);assert.equal(review.plans.length,5);
 for(const {plan}of bank.items){
  assert.equal(plan.schema,'qx-guided-plan/v2');assert(!plan.chain);assert(plan.steps.length+(plan.kind==='numerical'?1:0)<=4);assert(plan.givens.length+plan.asked.length<=6);
  for(const step of plan.steps){assert(step.hints.length);assert(step.worked.length);for(const figure of step.figures)assert.deepEqual(QXFigures.validate(figure.tool,figure.params),[]);}
  const before=JSON.stringify(plan),solution=QXCaseGuidedData.solutionReview(plan);assert(solution.steps.length);assert.equal(JSON.stringify(plan),before);
 }
});
test('known mistakes precede guided tolerance and independent work is strict',()=>{
 const ask={expected:100,unit:'m',dp:2,practice_percent:5,mistakes:[{value:96,reason:'Known wrong relation',working:'wrong'}]};
 assert.equal(QXSolveView.gradeNumber('96 m',ask,'guided').reason,'mistake');
 assert.equal(QXSolveView.gradeNumber('96 m',ask,'independent').outcome,'retry');
 assert.equal(QXSolveView.gradeNumber('104 m',ask,'guided').outcome,'close');
});
test('numerical answer and formula positions are mixed',()=>{
 const numerical=bank.items.map(x=>x.plan).filter(x=>x.kind==='numerical');
 assert(new Set(numerical.map(x=>x.independent.correct_indices[0])).size>=3);
 const formulas=numerical.flatMap(x=>x.steps.filter(s=>s.formula).map(s=>s.formula.answer));assert(new Set(formulas).size>=3);
});
