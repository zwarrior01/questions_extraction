// Throwaway probe: (a) stopping distance under kinetic friction through the route-finder / solve-build;
// (b) movable pulley: 4 kg block on a movable pulley, 3 kg block on the free end hanging (my numbers).
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const M = globalThis.QXMath, S = require(path.join(NOTES, 'solve-build.js'));
const a = { id: 's1', kind: 'numerical', problem: 'A puck sliding at 8 m/s on a rough floor (coefficient of kinetic friction 0.2) stops. Take g = 10 m/s². How far does it slide?',
  given: [{ sym: 'u', value: '8 m/s', from: '8 m/s' }, { sym: 'v', value: '0 m/s', from: 'stops' }, { sym: 'mu', value: '0.2', from: '0.2' }, { sym: 'g', value: '10 m/s^2', from: 'g = 10 m/s²' }], find: 's' };
const b = S.build(a);
console.log('(a) solve-build:', b.ok ? b.answer : b.errors, '| hand: a = -2, s = 64/4 = 16 m');
// with the deceleration given only through mu*g: try the route with incline_acc_friction at 0 degrees as a stand-in
const a2 = { ...a, id: 's2', given: [...a.given, { sym: 'th', value: '0 °', from: 'floor', hidden: true }], formulas: ['incline_acc_friction', 'eq3'] };
const b2 = S.build(a2); console.log('(a2) with incline_acc_friction at 0°:', b2.ok ? b2.answer : b2.errors);
try {
  const r = M.run('simultaneous', { equations: [{ formula: 'body_movable_down', given: { m: '4 kg', g: '10 m/s^2' } }, { formula: 'body_free_up', given: { m: '3 kg', g: '10 m/s^2' } }], unknowns: ['Tn', 'aM'] });
  console.log('(b) movable pulley:', r.summary);
} catch (e) { console.log('(b) ERR', e.message); }
// hand: 4 kg: 4g - 2T = 4 aM ; 3 kg free end goes up with 2aM: T - 3g = 3*2aM -> T = 30 + 6aM ; 40 - 60 - 12 aM = 4 aM -> aM = -1.25 (so it actually moves the other way)
console.log('    hand: aM = -1.25 m/s^2 (the assumed direction is wrong: the 4 kg block rises), T = 22.5 N');
