// Throwaway probe (Exp 3, Stage 1): what can the existing JS maths engine compute for Laws of Motion?
// Read-only: loads frontend/notes engines, writes nothing.  node probe_formulas.js
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const M = globalThis.QXMath, Q = M.qty, R = Q.R;
const v = x => Q.val(x);
const vals = o => Object.fromEntries(Object.entries(o).map(([k, x]) => [k, Q.num(String(x))]));

function show(id, find, given) {
    const F = Q.FORMULAS[id];
    if (!F) { console.log(`MISSING formula ${id}`); return; }
    if (!F.solve[find]) { console.log(`${id}: cannot solve for ${find} (solvable: ${Object.keys(F.solve).join(',')})`); return; }
    const ans = v(F.solve[find][2](vals(given)));
    const slips = Q.formulaSlips(F, find).map(([why, f]) => { try { return `${why} -> ${(+v(f(vals(given))).toPrecision(4))}`; } catch (e) { return `${why} -> ERR ${e.message}`; } });
    console.log(`${id} find ${find} given ${JSON.stringify(given)} = ${(+ans.toPrecision(6))}`);
    slips.forEach(s => console.log('    slip: ' + s));
}

console.log('--- LOM formulas registered:');
console.log(Object.values(Q.FORMULAS).filter(F => F.grade === 11 || ['newton2', 'momentum', 'weight', 'impulse'].includes(F.id)).map(F => F.id).join(' '));

console.log('\n--- single-formula solves and their slips (distractor candidates)');
show('newton2', 'a', { F: 12, m: 4 });
show('friction', 'fr', { mu: '0.3', Nr: 50 });
show('incline_acc_friction', 'a', { g: 10, th: 37, mu: '0.25' });
show('incline_acc_friction', 'mu', { g: 10, th: 37, a: 4 });
show('atwood_acc', 'a', { m1: 3, m2: 5, g: 10 });
show('atwood_tension', 'Tn', { m1: 3, m2: 5, g: 10 });
show('banking', 'v', { r: 90, g: 10, th: 30 });
show('banking_max', 'v', { r: 90, g: 10, th: 30, mu: '0.2' });
show('banking_min', 'v', { r: 90, g: 10, th: 30, mu: '0.2' });
show('centripetal', 'F', { m: 2, v: 6, r: 3 });
show('normal_pull', 'Nr', { m: 5, g: 10, Fa: 20, th: 30 });
show('impulse', 'F', { J: 6, t: '0.02' });
show('angle_of_repose', 'mu', { th: 30 });
show('body_up', 'Tn', { m: 60, g: 10, a: 2 });   // lift: apparent weight is the same equation with N for T
show('body_down', 'a', { m: 60, g: 10, Tn: 480 });
show('body_movable_up', 'Tn', { m: 4, g: 10, aM: 1 });
show('resultant', 'Fres', { F1: 3, F2: 4, th: 60 });

console.log('\n--- two bodies on one string (simultaneous): 3 kg on rough table (mu 0.2) pulled by 2 kg hanging');
try {
    const rec = M.run('simultaneous', {
        equations: [{ formula: 'body_table_rough', given: { m: '3 kg', mu: '0.2', g: '10 m/s^2' } },
                    { formula: 'body_down', given: { m: '2 kg', g: '10 m/s^2' } }], unknowns: ['a', 'Tn'] });
    console.log('  ', rec.summary);
    const a = 10 * (2 - 0.2 * 3) / 5, T = 2 * (10 - a);
    console.log(`   independent hand check: a = ${a}, T = ${T}`);
} catch (e) { console.log('   simultaneous ERROR', e.message); }

console.log('\n--- route-finder: Atwood with both bodies, find a and T');
try {
    const r = M.qty.route ? M.qty.route : M.route;
    const out = (M.route || Q.route)({ given: { 'm@1': '5 kg', 'g@1': '10 m/s^2', 'm@2': '3 kg', 'g@2': '10 m/s^2' }, same: [['a@2', 'a@1'], ['Tn@2', 'Tn@1']],
        find: ['a@1', 'Tn@1'], formulas: ['body_down@1', 'body_up@2'] });
    console.log('  ', JSON.stringify(out.answer || out).slice(0, 300));
} catch (e) { console.log('   route ERROR', e.message); }

console.log('\n--- three-body chain (3 unknowns a, T1, T2): is there a tool?');
console.log('   tools registered:', Object.keys(M.catalog ? Object.fromEntries((M.catalog({}) || []).map(t => [t.name || t.tool || t.id, 1])) : {}).join(' '));

console.log('\n--- formulas that do NOT exist (searching by id/name)');
const want = ['spring', 'hooke', 'conservation', 'recoil', 'apparent', 'lift', 'pseudo', 'vertical_circle', 'conical', 'rocket', 'thrust', 'static', 'lami', 'wedge', 'tension_string'];
want.forEach(w => { const hit = Object.values(Q.FORMULAS).filter(F => (F.id + ' ' + F.name).toLowerCase().includes(w)); console.log(`   ${w}: ${hit.map(F => F.id).join(', ') || 'none'}`); });
