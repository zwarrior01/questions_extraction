// Throwaway probe: route-finder on a two-body Atwood case; run the plan it returns.
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const M = globalThis.QXMath;
const out = M.route({ given: { 'm@1': '5 kg', 'g@1': '10 m/s^2', 'm@2': '3 kg', 'g@2': '10 m/s^2' }, same: [['a@2', 'a@1'], ['Tn@2', 'Tn@1']], find: ['a@1', 'Tn@1'], formulas: ['body_down@1', 'body_up@2'] });
console.log(JSON.stringify(out.stages, null, 0).slice(0, 600));
const st = out.stages[0]; const res = M.run(st.tool, { equations: st.equations.map(e => ({ formula: e.formula, given: e.given })), unknowns: st.unknowns });

console.log(res.summary);
console.log('hand: a = 10*(5-3)/8 = 2.5, T = 2*5*3*10/8 = 37.5');
