// Throwaway: which route did solve-build take for the friction-stopping record that gave -16.32 m?
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const M = globalThis.QXMath;
const r = M.route({ given: { 'u@1': '8 m/s', 'v@1': '0 m/s', 'mu@1': '0.2', 'g@1': '10 m/s^2' }, find: 's@1' });
console.log(JSON.stringify(r.stages, null, 0).slice(0, 900));
