// FM1: solve-build accepts a physically inapplicable formula chain and returns a wrong answer as a success.
// Case: a puck sliding at 8 m/s on a level floor, mu_k = 0.2, g = 10 m/s^2, stops. Hand: a = -mu g = -2 m/s^2, s = u^2/(2|a|) = 16 m.
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const S = require(path.join(NOTES, 'solve-build.js'));
const rec = { id: 'fm1', kind: 'numerical', problem: 'A puck sliding at 8 m/s on a level rough floor (kinetic friction coefficient 0.2) comes to rest. g = 10 m/s². How far does it slide?',
  given: [{ sym: 'u', value: '8 m/s', from: '8 m/s' }, { sym: 'v', value: '0 m/s', from: 'comes to rest' }, { sym: 'mu', value: '0.2', from: '0.2' }, { sym: 'g', value: '10 m/s^2', from: 'g = 10 m/s²' }], find: 's' };
const b = S.build(rec);
const used = JSON.stringify(b).match(/angle_of_repose|incline_acc[a-z_]*|eq3|friction[a-z_]*/g) || [];
console.log('expected: 16 m (level floor, a = -mu g)');
console.log('actual  : ok =', b.ok, '| answer =', b.ok ? b.answer : b.errors, '| formulas in the built flow:', [...new Set(used)].join(', '));
console.log(b.ok && !/^16(\.0+)? m$/.test(String(b.answer)) ? 'REPRODUCED: a wrong answer is returned with ok = true' : 'NOT REPRODUCED');
