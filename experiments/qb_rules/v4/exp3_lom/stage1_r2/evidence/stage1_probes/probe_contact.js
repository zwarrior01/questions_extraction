// Throwaway probe: contact force between two pushed blocks by composing existing tools (combine + formula newton2).
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const M = globalThis.QXMath;
const plan = { steps: [
  { id: 'M', tool: 'combine', params: { a: '2 kg', b: '3 kg', op: '+' } },
  { id: 'acc', tool: 'formula', params: { formula: 'newton2', find: 'a', given: { F: '15 N', m: '$M' } } },
  { id: 'N', tool: 'formula', params: { formula: 'newton2', find: 'F', given: { m: '3 kg', a: '$acc' } } } ] };
try { const r = M.solve(plan); console.log(JSON.stringify(r.value || r.answer || Object.keys(r)).slice(0, 200)); console.log((r.records || r.steps || []).map ? (r.records || []).map(x => x.rec ? x.rec.summary : x.summary).join(' | ') : ''); }
catch (e) { console.log('ERR', e.message); }
console.log('hand: a = 3 m/s^2, contact force on the 3 kg block = 9 N');
