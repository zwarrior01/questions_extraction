// FM2: an assertion-reason record whose verdicts sit under field names the builder does not read is built with
// ok = true and a key computed from defaults. Correct key: A true, R false.
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const S = require(path.join(NOTES, 'solve-build.js'));
const base = { kind: 'assertion_reason', problem: 'Assertion and reason', options: S.AR_OPTIONS,
  assertion: { text: 'A passenger lurches forward when a bus brakes.', verdict: true }, reason: { text: 'A forward force acts on the passenger when the bus brakes.', verdict: false }, link: false };
const bad = S.build({ id: 'fm2a', ...base });
const good = S.build({ id: 'fm2b', ...base, a_true: true, r_true: false, explains: false });
console.log('expected key: "A is true, but R is false."');
console.log('verdicts under assertion.verdict / reason.verdict: ok =', bad.ok, '| key =', S.AR_OPTIONS[bad.answer]);
console.log('verdicts under a_true / r_true / explains        : ok =', good.ok, '| key =', S.AR_OPTIONS[good.answer]);
console.log(bad.ok && S.AR_OPTIONS[bad.answer] !== S.AR_OPTIONS[good.answer] ? 'REPRODUCED: malformed record accepted with a wrong key' : 'NOT REPRODUCED');
