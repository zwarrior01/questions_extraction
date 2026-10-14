// Throwaway probe: solve-build theory kinds with my own LOM statements (verdicts supplied by me = a proposition bank stand-in).
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const S = require(path.join(NOTES, 'solve-build.js'));
const st = { id: 't1', kind: 'statements', problem: 'How many of these statements about friction are correct?',
  statements: [
    { text: 'Limiting friction is proportional to the normal force.', verdict: true, why: 'law of friction' },
    { text: 'Static friction on a resting block always equals mu_s N.', verdict: false, why: 'it adjusts up to mu_s N', fix: 'Static friction adjusts to the applied force, up to mu_s N.' },
    { text: 'Rolling friction is usually much smaller than sliding friction.', verdict: true, why: 'rolling' }],
  options: ['One', 'Two', 'Three', 'None'] };
const b = S.build(st); console.log('statements:', b.ok, b.errors || '', 'answer index', b.answer, '->', st.options[b.answer]);
const ar = { id: 't2', kind: 'assertion_reason', problem: 'Assertion and reason', assertion: { text: 'A passenger lurches forward when a bus brakes.', verdict: true, why: 'inertia of motion' },
  reason: { text: 'A forward force acts on the passenger when the bus brakes.', verdict: false, why: 'no forward force; the passenger keeps moving' }, link: false, options: S.AR_OPTIONS };
const b2 = S.build(ar); console.log('assertion_reason:', b2.ok, b2.errors || '', 'answer', b2.answer, '->', (b2.options || S.AR_OPTIONS)[b2.answer]);
// the builder reads a_true / r_true / explains; with the field names it expects:
const ar2 = { ...ar, id: 't3', a_true: true, r_true: false, explains: false };
const b3 = S.build(ar2); console.log('assertion_reason (a_true/r_true):', b3.ok, 'answer', b3.answer, '->', (b3.options || S.AR_OPTIONS)[b3.answer]);
