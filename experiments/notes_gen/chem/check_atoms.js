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

// orbital_boxes: every element up to Kr draws; the boxes hold what the engine says; exchange counts are n(n−1)/2 per spin
const OB = p => F.compute('orbital_boxes', p);
for (const e of D.elements.filter(x => x.z <= 36)) {
    const p = { rows: [{ element: e.symbol }] }, errs = F.validate('orbital_boxes', p);
    let drew = !errs.length;
    if (drew) { try { F.render('orbital_boxes', p, { id: 'chk' }); } catch (x) { drew = false; } }
    ok(`orbital_boxes draws ${e.symbol}`, drew, errs.join('; '));
    if (drew) ok(`orbital_boxes ${e.symbol} unpaired = engine`, OB(p).rows[0].unpaired === A.derive(A.make(e.symbol)).unpaired);
}
const book35 = ['Li', 'Be', 'B', 'C', 'N', 'O', 'F', 'Ne'], unpaired35 = [1, 0, 1, 2, 3, 2, 1, 0];   // NCERT p 35 table
OB({ rows: book35.map(s => ({ element: s })), subshells: ['1s', '2s', '2p'] }).rows.forEach((r, i) => ok(`p35 ${book35[i]} has ${unpaired35[i]} unpaired`, r.unpaired === unpaired35[i]));
ok('d⁵ has 10 exchanges (Fig 2.18: 4 + 3 + 2 + 1)', OB({ rows: [{ config: '3d5' }], exchange: 'stacked' }).rows[0].exchange_pairs === 10);
ok('Cr 3d⁵4s¹ (10) beats 3d⁴4s² (6)', (([a, b]) => a.exchange_pairs === 10 && b.exchange_pairs === 6)(OB({ rows: [{ element: 'Cr' }, { config: '3d4 4s2' }], subshells: ['3d', '4s'], exchange: 'all' }).rows));
ok('Cu 3d¹⁰: 20 exchanges (10 per spin)', OB({ rows: [{ element: 'Cu' }], subshells: ['3d'] }).rows[0].exchange_pairs === 20);
ok('Fe³⁺ is 3d⁵ (5 unpaired)', OB({ rows: [{ element: 'Fe', charge: 3 }], subshells: ['3d'] }).rows[0].unpaired === 5);
['2d1', '1s3', '2p7', '3d', 'xyz', '2p3 2p1'].forEach(c => ok(`orbital_boxes refuses config "${c}"`, F.validate('orbital_boxes', { rows: [{ config: c }] }).length > 0));
ok('orbital_boxes refuses rows + blank together', F.validate('orbital_boxes', { rows: [{ element: 'H' }], blank: ['s'] }).length > 0);
ok('stacked exchange needs two same-spin electrons', F.validate('orbital_boxes', { rows: [{ config: '2s2' }], exchange: 'stacked' }).length > 0);
// builder: every Z from 1 to 54 draws and explains itself; the rules named are the book's
const why = Z => F.compute('orbital_boxes', { electrons: Z });
for (let Z = 1; Z <= 54; Z++) {
    let c = null;
    try { F.render('orbital_boxes', { electrons: Z }, { id: 'chk' }); c = why(Z); } catch (x) { ok(`builder Z=${Z} draws`, false, x.message); continue; }
    ok(`builder Z=${Z} explains its last electron`, !!c.why && !/undefined|NaN|⟦/.test(c.why), c.why);
}
[[1, 'aufbau'], [2, 'pauli'], [3, 'aufbau'], [6, 'hund'], [7, 'hund'], [8, 'pauli'], [19, 'aufbau'], [21, 'aufbau'], [24, 'exception'], [25, 'hund'], [26, 'pauli'], [29, 'exception'], [31, 'aufbau']]
    .forEach(([Z, r]) => ok(`builder Z=${Z} rule is ${r}`, why(Z).rule === r, why(Z).rule));
ok('Cr exception: exchanges 6 → 10', JSON.stringify(why(24).exception.exchanges) === '{"guess":6,"real":10}');
ok('K: 4s before 3d (n + l)', /4s/.test(why(19).why) && /3d comes later/.test(why(19).why));
ok('N electron 7: n=2, l=1, ml=+1, ms=+1/2', JSON.stringify(why(7).last_electron) === '{"subshell":"2p","n":2,"l":1,"ml":1,"ms":"+1/2"}');
// puzzle: each mistake is found, the right answer is recognised, exceptions are accepted
const pz = place => F.compute('orbital_boxes', { target: 'N', place });
ok('puzzle: N solved', pz({ '1s': ['ud'], '2s': ['ud'], '2p': ['u', 'u', 'u'] }).done);
ok('puzzle: pair while an orbital is empty breaks Hund', !pz({ '1s': ['ud'], '2s': ['ud'], '2p': ['ud', 'u', ''] }).hund_ok);
ok('puzzle: opposite single spins break Hund', !pz({ '1s': ['ud'], '2s': ['ud'], '2p': ['u', 'd', 'u'] }).hund_ok);
ok('puzzle: ↑↑ in one orbital breaks Pauli', !pz({ '1s': ['uu'], '2s': ['ud'], '2p': ['u', 'u', ''] }).pauli_ok);
ok('puzzle: 2p before 2s is full breaks aufbau', !pz({ '1s': ['ud'], '2s': ['u'], '2p': ['u', 'u', 'u'] }).aufbau_ok);
ok('puzzle: real Cr is accepted though 4s has room', F.compute('orbital_boxes', { target: 'Cr', place: { '1s': ['ud'], '2s': ['ud'], '2p': ['ud', 'ud', 'ud'], '3s': ['ud'], '3p': ['ud', 'ud', 'ud'], '4s': ['u'], '3d': ['u', 'u', 'u', 'u', 'u'] } }).done);
ok('puzzle: a tap cycles empty → ↑ → ↑↓ → ↓ → ↑↑ → empty', (() => {
    let p = { place: { '2p': ['', '', ''] } }; const seen = [];
    for (let i = 0; i < 5; i++) { p = F.families.orbital_boxes.act(p, 'cycle:2p:0'); seen.push(p.place['2p'][0]); }
    return seen.join(',') === 'u,ud,d,uu,';
})());
ok('puzzle refuses a 2p with 2 orbitals', F.validate('orbital_boxes', { place: { '2p': ['u', 'u'] } }).length > 0);
// exchange explorer: the chart's numbers are n(n−1)/2 per spin
ok('chart draws for 3d with 0 … 10 electrons', [...Array(11).keys()].every(k => !F.validate('orbital_boxes', { rows: [{ subshell: '3d', electrons: k }], chart: true, exchange: 'all' }).length));
ok('3d⁶ has 10 exchanges, 3d⁷ 11', F.compute('orbital_boxes', { rows: [{ subshell: '3d', electrons: 6 }, { subshell: '3d', electrons: 7 }] }).rows.map(r => r.exchange_pairs).join() === '10,11');
ok('aufbau guess row for Cr is 3d⁴4s²', /3d⁴ 4s²/.test(F.compute('orbital_boxes', { rows: [{ element: 'Cr', aufbau: 1 }], subshells: ['3d', '4s'] }).rows[0].configuration));
// filling_order: the diagram's order is the book's list (NCERT p 34) and every mode draws
const BOOK_ORDER = '1s 2s 2p 3s 3p 4s 3d 4p 5s 4d 5p 6s 4f 5d 6p 7s 5f 6d 7p';
ok('filling order = NCERT list', F.compute('filling_order', {}).order === BOOK_ORDER, F.compute('filling_order', {}).order);
for (let k = 0; k <= 19; k++) ok(`filling_order step ${k} draws`, !F.validate('filling_order', { step: k }).length && /<svg/.test(F.render('filling_order', { step: k }, { id: 'chk' })));
for (let z = 1; z <= 118; z++) { let okz = true; try { F.render('filling_order', { electrons: z }, { id: 'chk' }); } catch (x) { okz = false; } ok(`filling_order electrons ${z} draws`, okz); }
ok('step 6 is 4s with 20 electrons (Ca)', (c => c.current === '4s' && c.electrons_so_far === 20 && c.element_ending_here === 'Ca')(F.compute('filling_order', { step: 6 })));
ok('Cr marked as an exception in the order', JSON.stringify(F.compute('filling_order', { electrons: 24 }).exception) === '["3d","4s"]');
ok('Fe follows the order', F.compute('filling_order', { electrons: 26 }).exception === null);
ok('quiz: right tap advances, wrong tap gives an n + l hint', (() => {
    const A = F.families.filling_order.act;
    let p = { quiz: true, picked: ['1s', '2s', '2p', '3s', '3p'] };
    const w = A(p, 'pick:3d'), r = A(p, 'pick:4s');
    return w.wrong === '3d' && /n \+ l = 4/.test(F.compute('filling_order', w).hint) && r.picked.slice(-1)[0] === '4s' && r.wrong === null;
})());
ok('quiz: a tie says lower n first', /lower n \(3d\)/.test(F.compute('filling_order', { quiz: true, picked: '1s 2s 2p 3s 3p 4s'.split(' '), wrong: '4p' }).hint));
ok('quiz refuses picks out of order', F.validate('filling_order', { quiz: true, picked: ['1s', '2p'] }).length > 0);
// Thomson view: the arrangement is the true energy minimum where it can be checked exactly
const TH = (el, q) => F.compute('atom', { element: el, view: 'thomson', charge: q || 0 }).thomson;
ok('Thomson H: the electron sits at the centre', TH('H').shells[0].radius === 0);
ok('Thomson He: two electrons at R/2 (Z r = 1/(2r)²)', Math.abs(TH('He').shells[0].radius - 0.5) < 0.002);
ok('Thomson Li: a triangle at r = (1/(3√3))^(1/3) R', Math.abs(TH('Li').shells[0].radius - Math.cbrt(1 / (3 * Math.sqrt(3)))) < 0.002);
ok('Thomson Al: 1 + 12 (centre + icosahedron)', TH('Al').shell_text === '1 + 12');
ok('Thomson Na: neutral; Na+ carries +1', TH('Na').net_charge === 0 && TH('Na', 1).net_charge === 1 && TH('Na', 1).electrons === 10);
for (let z = 1; z <= 30; z++) { const el = D.elements.find(e => e.z === z).symbol; let okz = true; try { F.render('atom', { element: el, view: 'thomson' }, { id: 'chk' }); F.render('atom', { element: el, view: 'thomson', at: 1.3, turn: 90 }, { id: 'chk' }); } catch (x) { okz = false; } ok(`Thomson ${el} draws (still and playing)`, okz); }
ok('Thomson draws 60 electrons (Nd) and refuses 61 (Pm)', !F.validate('atom', { element: 'Nd', view: 'thomson' }).length && F.validate('atom', { element: 'Pm', view: 'thomson' }).length > 0);
// energy_levels: Bohr's numbers (NCERT Problems 2.10, 2.11 and eq 2.13, 2.15) and every view draws
const EL = p => F.compute('energy_levels', p);
{ const j = EL({ n_i: 5, n_f: 2 }).jump;
  ok('5 → 2: emission, Balmer, ΔE ≈ −4.58 × 10⁻¹⁹ J', j.kind === 'emission' && j.series === 'Balmer' && Math.abs(j.dE_J + 4.58e-19) < 0.01e-19, String(j.dE_J));
  ok('5 → 2: λ ≈ 434 nm, ν ≈ 6.9 × 10¹⁴ Hz', Math.round(j.wavelength_air_nm) === 434 && Math.abs(j.frequency_hz - 6.905e14) < 0.01e14, `${j.wavelength_air_nm} ${j.frequency_hz}`); }
ok('He⁺ n = 1: E = −8.72 × 10⁻¹⁸ J (Problem 2.11)', Math.abs(EL({ Z: 2 }).levels[0].E_J + 8.72e-18) < 0.01e-18);
ok('He⁺ n = 1 radius 26.5 pm (Problem 2.11: 0.02645 nm)', Math.abs(EL({ Z: 2 }).levels[0].r_pm - 26.5) < 0.1);
ok('H n = 2: E = −0.545 × 10⁻¹⁸ J', Math.abs(EL({}).levels[1].E_J + 0.545e-18) < 0.002e-18);
ok('Lyman is ultraviolet, Paschen infrared', EL({ n_i: 2, n_f: 1 }).jump.region === 'ultraviolet' && EL({ n_i: 4, n_f: 3 }).jump.region === 'infrared');
ok('1 → 3 is absorption with ΔE > 0', (j => j.kind === 'absorption' && j.dE_J > 0)(EL({ n_i: 1, n_f: 3 }).jump));
for (let a = 1; a <= 6; a++) for (let b = 1; b <= 6; b++) if (a !== b) for (const Z of [1, 2, 3]) { let okj = true; try { F.render('energy_levels', { n_i: a, n_f: b, Z, at: 1.1 }, { id: 'chk' }); } catch (x) { okj = false; } ok(`energy_levels ${a} → ${b} Z=${Z} draws`, okj); }
ok('Fig 2.11 and Fig 2.16 draw', /<svg/.test(F.render('energy_levels', {}, { id: 'chk' })) && /<svg/.test(F.render('energy_levels', { mode: 'subshells' }, { id: 'chk' })) && /<svg/.test(F.render('energy_levels', { mode: 'subshells', split: 0.4 }, { id: 'chk' })));
ok('Fig 2.11 Balmer arrows labelled 656, 486, 434, 410 nm', ['656 nm', '486 nm', '434 nm', '410 nm'].every(t => F.render('energy_levels', {}, { id: 'chk' }).includes(`>${t}</text>`)));
ok('energy_levels refuses n_i = n_f', F.validate('energy_levels', { n_i: 2, n_f: 2 }).length > 0);
// line_spectrum: hydrogen's visible lines are NIST's (air), violet bends more than red, every view draws
{ const L = F.compute('line_spectrum', {}).lines.map(l => l.nm);
  [656.3, 486.1, 434.1, 410.2, 397.0, 388.9].forEach(nm => ok(`H line ${nm} nm present`, L.some(x => Math.abs(x - nm) < 0.15), L.join(' ')));
  ok('prism: 410 nm bends more than 656 nm (BK7 ≈ 39.8° vs 38.4°)', (c => c.deviation_410nm_deg > c.deviation_656nm_deg && Math.abs(c.deviation_656nm_deg - 38.4) < 0.2)(F.compute('line_spectrum', {}).prism)); }
ok('He⁺ shows its 468.6 nm line', F.compute('line_spectrum', { species: 'He+' }).lines.some(l => Math.abs(l.nm - 468.6) < 0.1));
ok('tap a line: selected toggles', (() => { const A = F.families.line_spectrum.act; const a = A({}, 'line:5'), b = A(a, 'line:5'); return a.selected === 5 && b.selected === null; })());
for (const sp of ['H', 'He+', 'Li2+']) for (const p of [{}, { absorb: 1, selected: 0 }, { absorb: 0, at: 1.5 }]) { let okd = true; try { F.render('line_spectrum', Object.assign({ species: sp }, p), { id: 'chk' }); } catch (x) { okd = false; } ok(`line_spectrum ${sp} ${JSON.stringify(p)} draws`, okd); }
// radial_plot (Fig 2.12): real ψ values in nm units, nodes, the most likely radius, every orbital draws
{ const c = F.compute('radial_plot', {}).orbitals;
  ok('ψ1s(0) = 46.3 nm⁻³ᐟ², ψ2s(0) = 16.4', Math.abs(c[0].psi0_nm - 46.35) < 0.05 && Math.abs(c[1].psi0_nm - 16.39) < 0.05);
  ok('2s node at 2a₀ = 105.8 pm', Math.abs(c[1].radial_nodes_pm[0] - 105.8) < 0.1); }
ok('3s nodes at 100.6 and 375.6 pm', (r => Math.abs(r[0] - 100.6) < 0.2 && Math.abs(r[1] - 375.6) < 0.2)(F.compute('radial_plot', { n: 3, l: 0 }).orbitals[0].radial_nodes_pm));
ok('3p: 1 radial + 1 angular = 2 nodes', (o => o.radial_nodes_pm.length === 1 && o.total_nodes === 2)(F.compute('radial_plot', { n: 3, l: 1 }).orbitals[0]));
for (let n = 1; n <= 4; n++) for (let l = 0; l < n && l <= 2; l++) { let d = true; try { F.render('radial_plot', { n, l, why: true }, { id: 'chk' }); } catch (x) { d = false; } ok(`radial_plot n=${n} l=${l} draws`, d); }
ok('radial_plot zoom marks the true height', /goes up to 26[89] at r = 0/.test(F.render('radial_plot', { zoom: { '2s-psi2': 12 } }, { id: 'chk' })));
ok('radial_plot refuses 2d', F.validate('radial_plot', { orbitals: ['2d'] }).length > 0);
// orbital_3d (Figs 2.13–2.15): the 90% surface where it is known exactly; nodes; every orbital draws
{ // 1s: 90% inside r where 1 − e^(−2r)(1 + 2r + 2r²) = 0.9 → r = 2.661 a₀ = 140.8 pm
  let lo = 1, hi = 5; for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2, f = 1 - Math.exp(-2 * m) * (1 + 2 * m + 2 * m * m); if (f < 0.9) lo = m; else hi = m; }
  const want = lo * F.sci.K.a0_nm * 1000, got = F.compute('orbital_3d', { orbital: '1s' }).boundary_90_pm;
  ok('1s 90% surface at 140.8 pm (exact)', Math.abs(got - want) / want < 0.04, `${got} vs ${want.toFixed(1)}`); }
ok('2s is larger than 1s', F.compute('orbital_3d', { orbital: '2s' }).boundary_90_pm > 3 * F.compute('orbital_3d', { orbital: '1s' }).boundary_90_pm);
ok('2pz: nodal plane xy', F.compute('orbital_3d', { orbital: '2pz' }).nodal_planes === 'xy');
ok('3dxy: 2 angular, 0 radial', (c => c.angular_nodes === 2 && c.radial_nodes === 0)(F.compute('orbital_3d', { orbital: '3dxy' })));
ok('phase view has both signs for 2pz', (svg => /#de5660|#e[0-9a-f]{5}/i.test(svg))(F.render('orbital_3d', { orbital: '2pz', colour: 'phase' }, { id: 'chk' })));
for (const o of ['1s', '2s', '3s', '2px', '2py', '2pz', '3pz', '3dxy', '3dxz', '3dyz', '3dx2-y2', '3dz2', '4fxyz']) {
    let d = true, kb = 0; try { kb = F.render('orbital_3d', { orbital: o, turn: 40, tilt: 30 }, { id: 'chk' }).length / 1024; F.render('orbital_3d', { orbital: o, view: 'dots' }, { id: 'chk' }); } catch (x) { d = false; }
    ok(`orbital_3d ${o} draws (under 900 KB)`, d && kb < 900, `${kb.toFixed(0)} KB`);
}
ok('orbital_3d refuses 2d', F.validate('orbital_3d', { orbital: '2d' }).length > 0);
ok('blank s, p, d draws', !F.validate('orbital_boxes', { blank: ['s', 'p', 'd'] }).length && /<rect/.test(F.render('orbital_boxes', { blank: ['s', 'p', 'd'] }, { id: 'chk' })));

console.log(`atom engine: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  ✗', f));
process.exit(fails.length ? 1 : 0);
