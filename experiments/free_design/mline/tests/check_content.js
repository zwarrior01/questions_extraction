'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm');
const base=path.resolve(__dirname,'..'), repo=path.resolve(base,'../../..');
global.window=global;
require(path.join(repo,'frontend/notes/figures.js'));
require(path.join(repo,'frontend/shared/eqmotion.js'));
require(path.join(base,'tools/motion-lab.js'));
require(path.join(base,'tools/math-text.js'));
vm.runInThisContext(fs.readFileSync(path.join(base,'pages/content.js'),'utf8'));
let checks=0;
function check(ok,msg){assert.ok(ok,msg);checks++;}
assert.deepEqual(MLINE_DATA.source,JSON.parse(fs.readFileSync(path.join(base,'questions.json'))));checks++;
check(MLINE_DATA.lessons.length===26,'26 authored entries');
let strings=0;
function audit(v){if(typeof v==='string'){const html=MLineText.rich(v);check(!/NaN|undefined/.test(html),'finite text');strings++;}else if(Array.isArray(v))v.forEach(audit);else if(v&&typeof v==='object')Object.values(v).forEach(audit);}
audit(MLINE_DATA);
for(const l of MLINE_DATA.lessons){
  const q=MLINE_DATA.source.questions.find(q=>q.number===l.number);
  check(l.steps.length>1&&!!l.takeaway,`${l.number}: reasoning and transfer`);
  if(l.status!=='solved')check(!!l.hold,`${l.number}: visible source condition`);
  if(l.status==='held')check(l.key.length===0,`${l.number}: no guessed option`);
  if(l.key.length){check(q.type.startsWith('mcq'),`${l.number}: correct type`);l.key.forEach(k=>check(k>=0&&k<q.options.length,`${l.number}: option index`));check(l.why.length>0,`${l.number}: distractor explanations`);}
  if(l.check)check(l.check.correct>=0&&l.check.correct<l.check.options.length,`${l.number}: valid retrieval prompt`);
}
for(const [mode,spec] of Object.entries(MLineLab.modes)){
  for(let i=0;i<=40;i++){
    const at=spec.end*i/40, params={mode,at};
    check(QXFigures.validate('mline_lab',params).length===0,`${mode}: valid frame`);
    const svg=QXFigures.render('mline_lab',params,{id:'test'});
    check(!/NaN|Infinity|undefined/.test(svg),`${mode}: finite SVG`);
    check(svg.includes('data-figpart="test:curves"')&&svg.includes('data-figpart="test:axes"'),`${mode}: exposed parts`);
    const st=MLineLab.state(mode,at);check(st.read.length===2&&!!st.say,`${mode}: accessible readout`);
  }
}
for(const p of [{mode:'unknown'},{mode:'turn',at:NaN},{mode:'turn',at:-1},{mode:'turn',at:5}])check(QXFigures.validate('mline_lab',p).length>0,'invalid parameter rejected');
const near=(a,b)=>Math.abs(a-b)<1e-8;
const turn=MLineLab.state('turn',4);check(turn.read[0][1]==='8 m'&&turn.read[1][1]==='0 m','round trip end');
const brake=MLineLab.state('brake',1.25);check(near(brake.plots[0].f(1.25),0),'braking closest gap');check(near(brake.plots[1].f(1.25),brake.plots[1].also[0].f(1.25)),'speeds equal at closest approach');
const monkey=MLineLab.state('monkey',MLineLab.arrival);check(near(monkey.plots[0].f(MLineLab.arrival),20),'monkey stops at first arrival');check(near(monkey.plots[0].f(18),13.5),'net height after three cycles');
for(const [exp,value] of [['4+4',8],['72/3.6',20]]){const p=QXEqMotion.plan(exp);check(QXEqMotion.value(p.states.at(-1),{})[0]===value,'shared exact arithmetic '+exp);}
console.log(`Content and figure checks: ${checks} passed; ${strings} strings typeset; 574 sampled SVG frames; 26 questions covered.`);
// TeX's unbraced arguments are single tokens, not a greedy multi-digit number.
assert.match(MLineText.math('\\frac23t^3'), /<mfrac><mn>2<\/mn><mn>3<\/mn><\/mfrac><msup><mi>t<\/mi><mn>3<\/mn><\/msup>/);
console.log('Native MathML fraction-token regression: passed.');
