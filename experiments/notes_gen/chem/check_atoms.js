// The atom engine (frontend/notes/figures-chem.js, QXFigures.chem.atom) checked on every element.
//   node experiments/notes_gen/chem/check_atoms.js        → prints a summary and every failure; exits 1 on failure
// The engine never reads the expected answers below: they are NCERT's printed ion configurations, so a pass means the
// rules (aufbau from the data, Hund, Pauli, the removal order) reproduce the book.
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
const F = require(path.join(NOTES, 'figures.js'));
require(path.join(NOTES, 'figures-chem.js'));
const A = F.chem.atom, D = F.chem.data();

let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const outer = s => s.replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]/g, c => '0123456789'['⁰¹²³⁴⁵⁶⁷⁸⁹'.indexOf(c)]);   // 3d⁶ → 3d6
// configuration outside a noble-gas core, e.g. "3d6" for Fe2+, "[Ar]" when nothing is left outside it
function beyondCore(atom, coreSym) {
    const core = A.occupancy(A.make(coreSym)), o = A.occupancy(atom);
    const rest = Object.keys(o).filter(k => o[k] !== core[k]).sort((a, b) => (+a[0] - +b[0]) || ('spdf'.indexOf(a[1]) - 'spdf'.indexOf(b[1])));
    if (Object.keys(core).some(k => (o[k] || 0) < core[k])) return 'core broken';
    return rest.length ? rest.map(k => `${k}${o[k]}`).join(' ') : `[${coreSym}]`;
}

// 1. every element: the neutral atom is the data's configuration, obeys the rules, and keeps obeying them as
//    electrons are taken away or added
for (const e of D.elements) {
    const a = A.make(e.symbol), d = A.derive(a);
    const want = Object.fromEntries(e.configuration.subshells);
    ok(`${e.symbol}: neutral atom = data configuration`, JSON.stringify(Object.keys(want).sort().map(k => [k, want[k]])) === JSON.stringify(Object.keys(d.occupancy).sort().map(k => [k, d.occupancy[k]])));
    ok(`${e.symbol}: Z electrons`, d.electrons === e.z && d.charge === 0);
    ok(`${e.symbol}: rules hold in the neutral atom`, !A.rules(a).length, A.rules(a).join('; '));
    let x = a;
    for (let q = 1; q <= Math.min(4, e.z - 1); q++) {
        x = A.remove(x).atom;
        const r = A.rules(x);
        ok(`${e.symbol}${q}+: rules hold`, !r.length, r.join('; '));
    }
    x = a;
    for (let q = 1; q <= 3; q++) {
        x = A.add(x).atom;
        const r = A.rules(x);
        ok(`${e.symbol}${q}-: rules hold`, !r.length, r.join('; '));
    }
    // taking an electron away and giving it back returns the same atom
    const back = A.add(A.remove(a).atom).atom;
    ok(`${e.symbol}: remove then add gives the neutral atom back`, F.chem.configText(A.occupancy(back)) === F.chem.configText(A.occupancy(a)) || e.configuration.exception,
        `${F.chem.configText(A.occupancy(back))} vs ${F.chem.configText(A.occupancy(a))}`);
}

// 2. main-group ions: the engine finds the noble-gas ion by doing it (not from the group number)
for (const e of D.elements) {
    const g = e.group && e.group.value, p = e.period.value, blk = e.block.value;
    if (blk === 's' && e.z > 2 && (g === 1 || g === 2)) ok(`${e.symbol}: loses ${g} to match a noble gas`, A.toNobleGas(e.symbol, +1) === g, String(A.toNobleGas(e.symbol, +1)));
    if (blk === 'p' && g >= 15 && g <= 17 && p <= 6) ok(`${e.symbol}: gains ${18 - g} to match a noble gas`, A.toNobleGas(e.symbol, -1) === 18 - g, String(A.toNobleGas(e.symbol, -1)));
}
ok('Al loses 3 (Al³⁺ like Ne)', A.toNobleGas('Al', +1) === 3);
ok('Ga³⁺ is not a noble-gas ion ([Ar] 3d¹⁰)', A.toNobleGas('Ga', +1) === null);

// 3. NCERT Class 12 Table 4.2 (first transition series): M⁺, M²⁺, M³⁺ outside [Ar]
const T42 = {
    Sc: ['3d1 4s1', '3d1', '[Ar]'], Ti: ['3d2 4s1', '3d2', '3d1'], V: ['3d3 4s1', '3d3', '3d2'], Cr: ['3d5', '3d4', '3d3'],
    Mn: ['3d5 4s1', '3d5', '3d4'], Fe: ['3d6 4s1', '3d6', '3d5'], Co: ['3d7 4s1', '3d7', '3d6'], Ni: ['3d8 4s1', '3d8', '3d7'],
    Cu: ['3d10', '3d9', null], Zn: ['3d10 4s1', '3d10', null]
};
for (const [sym, list] of Object.entries(T42)) list.forEach((want, i) => {
    if (!want) return;
    const got = beyondCore(A.make(sym, { charge: i + 1 }), 'Ar');
    ok(`Table 4.2 ${sym}${i ? i + 1 : ''}+ = ${want}`, got === want, got);
});
// 4. Table 4.7: unpaired electrons and spin-only moments of M²⁺ (and Sc³⁺, Ti³⁺)
const T47 = { 'Sc3+': 0, 'Ti3+': 1, 'Ti2+': 2, 'V2+': 3, 'Cr2+': 4, 'Mn2+': 5, 'Fe2+': 4, 'Co2+': 3, 'Ni2+': 2, 'Cu2+': 1, 'Zn2+': 0 };
for (const [ion, n] of Object.entries(T47)) {
    const sp = F.chem.parseSpecies(ion), d = A.derive(A.make(sp.sym, { charge: sp.charge }));
    ok(`Table 4.7 ${ion}: ${n} unpaired`, d.unpaired === n, String(d.unpaired));
}
// 5. Table 4.9 (lanthanoids): Ln³⁺ = 4fⁿ outside [Xe]; Table 4.10 (actinoids): M³⁺ = 5fⁿ outside [Rn]
'La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu'.split(' ').forEach((sym, i) => {
    const want = `4f${i}`, got = beyondCore(A.make(sym, { charge: 3 }), 'Xe');
    ok(`Table 4.9 ${sym}³⁺ = 4f${i}`, got === want || (i === 0 && got === '[Xe]'), got);
});
'Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr'.split(' ').forEach((sym, i) => {
    const want = `5f${i}`, got = beyondCore(A.make(sym, { charge: 3 }), 'Rn');
    ok(`Table 4.10 ${sym}³⁺ = 5f${i}`, got === want || (i === 0 && got === '[Rn]'), got);
});
// 5b. the removal rule alone does the work: only Th³⁺ and Ce²⁺ need the book's settling step
const settled = [];
for (const e of D.elements) Object.keys(e.ion_configurations || {}).forEach(q => {
    const a = A.make(e.symbol, { charge: +q });
    if (a.settled) settled.push(`${e.symbol}${q}+`);
});
ok('only Th3+ and Ce2+ settle differently from the removal rule', settled.sort().join(',') === 'Ce2+,Th3+', settled.join(', '));

// 6. the electron transfer: rules hold at every step, both atoms end like noble gases, and charge is conserved
for (const [m, x] of [['Na', 'Cl'], ['Mg', 'Cl'], ['Al', 'O'], ['Ca', 'O'], ['K', 'F'], ['Na', 'O'], ['Mg', 'O'], ['Li', 'F'], ['Ba', 'Cl'], ['K', 'Br']]) {
    const errs = F.validate('electron_transfer', { metal: m, nonmetal: x });
    if (errs.length) { ok(`${m} + ${x}: drawable`, false, errs.join('; ')); continue; }
    const sc = F.chem.transferScene({ metal: m, nonmetal: x });
    const fin = sc.final.map(a => A.derive(a));
    ok(`${m} + ${x} → ${sc.plan.formula}: every final ion matches a noble gas`, fin.every(d => d.noble_gas_like), fin.map(d => d.species).join(' '));
    ok(`${m} + ${x}: total charge stays zero`, fin.reduce((s, d) => s + d.charge, 0) === 0);
    ok(`${m} + ${x}: rules hold after every step`, sc.states.every(list => list.every(z => !A.rules(z.atom).length)));
    ok(`${m} + ${x}: every moved electron left the giver's outer shell`, sc.transfers.every(tr => tr.electron_before.n === A.derive(tr.donor_before).outer_shell));
}
ok('Al + Cl is refused as covalent (ΔEN 1.5)', F.validate('electron_transfer', { metal: 'Al', nonmetal: 'Cl' }).some(s => /share electrons/.test(s)));

// 7. covalent sharing: formula, bond order and lone pairs as in NCERT Class 11 Ch 4 (Lewis structures)
const SHARE = [['H', 'H', 'H2', 1, 0, 0], ['Cl', 'Cl', 'Cl2', 1, 3, 3], ['O', 'O', 'O2', 2, 2, 2], ['N', 'N', 'N2', 3, 1, 1],
    ['H', 'Cl', 'HCl', 1, 0, 3], ['O', 'H', 'H2O', 1, 2, 0], ['N', 'H', 'NH3', 1, 1, 0], ['C', 'H', 'CH4', 1, 0, 0],
    ['P', 'Cl', 'PCl3', 1, 1, 3], ['C', 'Cl', 'CCl4', 1, 0, 3], ['O', 'F', 'OF2', 1, 2, 3]];
for (const [a, b, f, order, lpc, lpp] of SHARE) {
    const v = F.validate('electron_sharing', { a, b });
    if (v.length) { ok(`${f}: drawable`, false, v.join('; ')); continue; }
    const c = F.compute('electron_sharing', { a, b });
    ok(`${f}: formula, bond order ${order}, lone pairs ${lpc}/${lpp}`, c.formula === f && c.bond_order === order && c.lone_pairs_central === lpc && c.lone_pairs_partner === lpp,
        `${c.formula} order ${c.bond_order} lp ${c.lone_pairs_central}/${c.lone_pairs_partner}`);
}
ok('CH4 needs promotion 2s → 2p', F.compute('electron_sharing', { a: 'C', b: 'H' }).promoted === '2s → 2p');
ok('Na + Cl is refused for sharing (ionic)', F.validate('electron_sharing', { a: 'Na', b: 'Cl' }).length > 0);

console.log(`atom engine: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  ✗', f));
process.exit(fails.length ? 1 : 0);
