// Self-test of the formula library: every formula, every unknown. Pick random values for the other symbols,
// solve for the unknown, then put it back and check the formula's own subject comes out the same.
//   node experiments/notes_gen/formula_check.js
const path = require('path');
const NOTES = path.join(__dirname, '../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const Q = globalThis.QXMath.qty, R = Q.R;
let bad = 0, n = 0;
for (const F of Object.values(Q.FORMULAS)) {
    const syms = Object.keys(F.vars), subj = F.subject;
    for (let trial = 0; trial < 3; trial++) {
        const vals = Object.fromEntries(syms.map(s => [s, Q.rat(2 + Math.floor(Math.random() * 9), 1 + Math.floor(Math.random() * 3))]));
        if (!F.solve[subj]) continue;
        let lhs;
        try { lhs = F.solve[subj][2](vals); } catch (e) { continue; }
        for (const x of syms) {
            if (x === subj || !F.solve[x]) continue;
            const given = { ...vals, [subj]: lhs };
            delete given[x];
            let got;
            try { got = F.solve[x][2](given); } catch (e) { continue; }   // e.g. a root of a negative for these values
            n++;
            // eq2 for t keeps the first positive root, which can differ from the value we started with
            const back = F.solve[subj][2]({ ...vals, [x]: got });
            if (Math.abs(Q.val(back) - Q.val(lhs)) > 1e-6 * Math.max(1, Math.abs(Q.val(lhs)))) { bad++; console.log(`BAD ${F.id}: solving for ${x} does not give back ${subj}`); }
        }
    }
    // every confusion differs from the true form, every slip runs
    if (new Set([F.latex, ...F.confusions]).size !== F.confusions.length + 1) { bad++; console.log(`BAD ${F.id}: a confusion equals the formula`, F.confusions); }
    if (F.slips) syms.forEach(x => F.slips(x).forEach(([why, f]) => { try { f(Object.fromEntries(syms.map(s => [s, Q.rat(3)]))); } catch (e) { if (!/division by zero|negative|does not exist|not defined/.test(e.message)) { bad++; console.log(`BAD ${F.id} slip "${why}": ${e.message}`); } } }));
}
console.log(`${Object.keys(Q.FORMULAS).length} formulas, ${n} rearrangements checked, ${bad ? bad + ' problems' : 'all consistent'}`);
console.log(['kinetic_energy', 'gravitation', 'lens', 'simple_interest', 'amount', 'proj_range', 'proj_height', 'resultant', 'incline_acc_friction', 'banking', 'height_distance', 'banking_max', 'bohr_transition', 'body_incline_up_rough', 'atwood_acc'].map(id => { const F = Q.FORMULAS[id]; return `${id}: ${F.latex} | ${Object.values(F.solve).map(s => s[0]).join(' | ')} | confusions: ${F.confusions.join(' ; ')}`; }).join('\n'));
process.exit(bad ? 1 : 0);
