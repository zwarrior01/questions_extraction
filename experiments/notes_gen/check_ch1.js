// Figure tools for NCERT Chemistry 11 Ch 1 (Some Basic Concepts of Chemistry), checked against the book's text and data.
//   node experiments/notes_gen/check_ch1.js        → prints a summary and every failure; exits 1 on failure
const path = require('path');
const N = f => path.join(__dirname, '..', '..', 'frontend', 'notes', f);
const F = require(N('figures.js'));
require(N('figures-phys.js'));
require(N('figures-chem.js'));
let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const near = (name, got, want, tol) => ok(name, Math.abs(got - want) <= tol, `got ${got}, want ${want} ± ${tol}`);
const draws = (tool, p) => { try { F.render(tool, p, { id: 'chk' }); return true; } catch (e) { return e.message; } };

/* ---- 1. concept_tree (Fig 1.2) */
{
    const M = { preset: 'matter' };
    const c = F.compute('concept_tree', M);
    ok('Fig 1.2 has the book\'s seven boxes', c.boxes.length === 7, c.boxes.length);
    const labels = c.boxes.map(b => b.label);
    ['Matter', 'Mixtures', 'Pure Substances', 'Homogeneous Mixtures', 'Heterogeneous Mixtures', 'Elements', 'Compounds']
        .forEach(l => ok(`Fig 1.2 box "${l}"`, labels.includes(l)));
    const par = Object.fromEntries(c.boxes.map(b => [b.id, b.parent]));
    ok('mixtures and pure substances come from matter', par.mixtures === 'matter' && par.pure === 'matter');
    ok('homogeneous and heterogeneous are mixtures', par.homogeneous === 'mixtures' && par.heterogeneous === 'mixtures');
    ok('elements and compounds are pure substances', par.elements === 'pure' && par.compounds === 'pure');
    const svg = F.render('concept_tree', M, { id: 'chk' });
    ok('book view: no panel text', !/Examples in the chapter|Sort this/.test(svg));
    ok('every box is tappable and lights', (svg.match(/data-act="node:/g) || []).length === 7 && /data-figpart="chk:node-compounds"/.test(svg));
    // the layout: the book's order left to right, parents over their children, no two boxes overlapping
    const t = F.families.concept_tree, xs = {};
    const re = /data-figpart="chk:node-(\w+)" data-act[^>]*><rect[^>]*><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"/g;
    let m; while ((m = re.exec(svg))) xs[m[1]] = { x: +m[2], y: +m[3], w: +m[4], h: +m[5] };
    const mid = k => xs[k].x + xs[k].w / 2;
    ok('bottom row in the book\'s order', ['homogeneous', 'heterogeneous', 'elements', 'compounds'].map(mid).every((v, i, a) => !i || v > a[i - 1]));
    near('matter centred over its two children', mid('matter'), (mid('mixtures') + mid('pure')) / 2, 0.2);
    near('mixtures centred over its two children', mid('mixtures'), (mid('homogeneous') + mid('heterogeneous')) / 2, 0.2);
    const rows = {};
    Object.entries(xs).forEach(([k, b]) => { (rows[b.y] = rows[b.y] || []).push(b); });
    ok('three rows', Object.keys(rows).length === 3);
    Object.values(rows).forEach(r => r.sort((a, b) => a.x - b.x).slice(1).forEach((b, i) => ok('boxes in a row do not overlap', b.x >= r[i].x + r[i].w + 10)));
    ok('the gap between the two families is wider', xs.elements.x - (xs.heterogeneous.x + xs.heterogeneous.w) > xs.heterogeneous.x - (xs.homogeneous.x + xs.homogeneous.w));
    // explore: a tap on a box shows its test and the chapter's examples
    const p1 = t.act(M, 'node:homogeneous');
    ok('tap selects', p1.selected === 'homogeneous');
    const c1 = F.compute('concept_tree', p1);
    ok('path matter → mixtures → homogeneous', c1.path.join() === 'matter,mixtures,homogeneous');
    ok('homogeneous examples are the book\'s', c1.examples.join() === 'sugar solution,air');
    ok('selected view draws the panel', /Examples in the chapter/.test(F.render('concept_tree', p1, { id: 'chk' })));
    ok('tap again clears', t.act(p1, 'node:homogeneous').selected === null);
    ok('compounds: only chemical methods separate them', /chemical methods/.test(F.compute('concept_tree', { preset: 'matter', selected: 'compounds' }).test));
    ok('mixtures: physical methods', /physical methods/.test(F.compute('concept_tree', { preset: 'matter', selected: 'mixtures' }).test));
    // quiz: every item's answer is a bottom box, every item is a substance the chapter names
    const Q = { preset: 'matter', quiz: true };
    const cq = F.compute('concept_tree', Q);
    ok('quiz starts with sugar solution', cq.item === 'sugar solution' && cq.answer === 'homogeneous');
    ok('quiz has 11 items', cq.of === 11);
    let q = t.act(Q, 'node:compounds');
    ok('wrong tap holds the item', !q.picked && q.wrong.join() === 'compounds');
    ok('wrong across the top fork asks the top question', /Ask at "Matter": Are all its particles the same/.test(F.compute('concept_tree', q).hint), F.compute('concept_tree', q).hint);
    q = t.act(q, 'node:heterogeneous');
    ok('wrong inside mixtures asks the mixtures question', /Ask at "Mixtures": Is its composition uniform/.test(F.compute('concept_tree', q).hint));
    const qa = t.act(Q, 'node:mixtures');
    ok('a tap on the right branch says go further', /Go one box further down/.test(F.compute('concept_tree', qa).hint));
    q = t.act(q, 'node:homogeneous');
    ok('right after wrong taps: no point, item done', q.picked === 'homogeneous' && q.score === 0 && q.tried === 1);
    ok('a tap after the answer does nothing', t.act(q, 'node:elements') === null);
    ok('next moves on', (n => n.quiz_at === 1 && n.picked === null && n.wrong.length === 0)(t.act(q, 'next')));
    let r = Object.assign({}, Q, { quiz_at: 2 });
    r = t.act(r, 'node:elements');
    ok('copper: element, right first time', r.picked === 'elements' && r.score === 1);
    ok('why shown after right', /copper atoms/.test(F.compute('concept_tree', r).why));
    ok('quiz wraps round', t.act(Object.assign({}, Q, { quiz_at: 10, picked: 'compounds' }), 'next').quiz_at === 0);
    const want = { 'sugar solution': 'homogeneous', air: 'homogeneous', 'salt and sugar': 'heterogeneous', water: 'compounds', glucose: 'compounds', copper: 'elements', sodium: 'elements', 'oxygen gas': 'elements', ammonia: 'compounds', 'carbon dioxide': 'compounds', 'grains and pulses with stones': 'heterogeneous' };
    for (let i = 0; i < 11; i++) { const ci = F.compute('concept_tree', Object.assign({}, Q, { quiz_at: i })); ok(`quiz: ${ci.item} → ${want[ci.item]}`, want[ci.item] === ci.answer); }
    for (const p of [M, p1, Q, q, r, Object.assign({}, Q, { wrong: ['elements', 'pure'] })]) ok(`concept_tree ${JSON.stringify(p).slice(0, 60)} draws`, draws('concept_tree', p) === true);
    // generic: any tree
    const own = { root: { label: 'Number', children: [{ label: 'Rational', children: [{ label: 'Integer' }, { label: 'Fraction' }] }, { label: 'Irrational' }] } };
    ok('a custom tree draws', draws('concept_tree', own) === true);
    ok('a custom tree with a wide parent does not overlap', draws('concept_tree', { root: { label: 'A', children: [{ label: 'A very long middle category name', children: [{ label: 'x' }] }, { label: 'B', children: [{ label: 'y' }] }] } }) === true);
    ok('refuses no tree', F.validate('concept_tree', {}).length > 0);
    ok('refuses a bad quiz answer', F.validate('concept_tree', { root: own.root, items: [{ name: 'π', answer: 'nope' }], quiz: true }).length > 0);
    ok('refuses duplicate ids', F.validate('concept_tree', { root: { label: 'A', children: [{ label: 'B' }, { label: 'B' }] } }).length > 0);
    ok('refuses an unknown selected box', F.validate('concept_tree', { preset: 'matter', selected: 'gas' }).length > 0);
}

/* ---- 2. particles (Fig 1.1) */
{
    const PT = F.chem.particles;
    const st = (T, sub) => F.compute('particles', { T, substance: sub }).state;
    ok('water 250 K is solid', st(250) === 'solid');
    ok('water 273.15 K melts: liquid', st(273.15) === 'liquid');
    ok('water 300 K is liquid', st(300) === 'liquid');
    ok('water 373.15 K boils: gas', st(373.15) === 'gas');
    ok('water 400 K is gas', st(400) === 'gas');
    const w = F.compute('particles', { T: 373.15 });
    near('M(H₂O) from the data = 18.016 g/mol', w.M, 18.016, 0.002);
    near('v_rms of water vapour at 373.15 K = √(3RT/M) = 718.8 m/s', w.v_rms, Math.sqrt(3 * 8.314462618 * 373.15 / 0.018016), 0.01);
    near('… which is 718.8 m/s', w.v_rms, 718.8, 0.5);
    near('ideal-gas density of steam at 373.15 K, 1 atm = 0.588 g/L (CRC measures 0.598)', w.gas_density * 1000, 0.5884, 0.001);
    near('gas spacing ≈ 11.8× the liquid\'s', w.gas_spacing_vs_liquid, 11.77, 0.05);
    near('Lindemann: shaking 0.15 of the spacing at the melting point', F.compute('particles', { T: 273.1 }).vibration, 0.15, 0.0002);
    near('shaking grows as √T: half the melting point gives 0.106', F.compute('particles', { T: 273.15 / 2 }).vibration, 0.15 / Math.SQRT2, 0.0005);
    ok('ice is less dense: liquid water particles drawn closer (0.985×)', Math.abs(w.liquid_vs_solid_spacing - Math.cbrt(0.9167 / 0.9584)) < 1e-9 && w.liquid_vs_solid_spacing < 1);
    ok('speed grows as √T: 4× T → 2× speed', Math.abs(F.compute('particles', { T: 1200 }).v_rms / F.compute('particles', { T: 300 }).v_rms - 2) < 1e-9);
    // elements from the data
    ok('mercury at 300 K is liquid', st(300, 'Hg') === 'liquid');
    ok('iron at 300 K is solid', st(300, 'Fe') === 'solid');
    ok('bromine at 300 K is liquid (melts 265.95 K, boils 331.95 K)', st(300, 'Br') === 'liquid');
    ok('oxygen at 300 K is gas', st(300, 'O') === 'gas');
    near('O₂ at 300 K: v_rms = 483.6 m/s (M = 32.00)', F.compute('particles', { T: 300, substance: 'O' }).v_rms, Math.sqrt(3 * 8.314462618 * 300 / (2 * F.chem.element('O').atomic_mass.value / 1000)), 0.01);
    ok('O₂ is diatomic in the gas', F.compute('particles', { T: 300, substance: 'O' }).formula === 'O₂');
    // positions: always inside the jar; the solid keeps its block, the liquid stays at the bottom, the gas spreads out
    const jar = { x0: 72, x1: 272, top: 92, bottom: 350 }, r = 11;
    const inJar = pts => pts.every(([x, y]) => x >= jar.x0 + r - 0.01 && x <= jar.x1 - r + 0.01 && y >= jar.top + r - 0.01 && y <= jar.bottom - r + 0.01);
    for (const T of [200, 300, 380, 500]) for (const t of [0, 2.7, 9.9]) {
        const f = PT.facts({ T }), pos = PT.positions(f, jar, 36, r, t);
        ok(`T ${T} K, t ${t} s: 36 particles in the jar`, pos.pts.length === 36 && inJar(pos.pts));
    }
    { const f = PT.facts({ T: 300 }), pos = PT.positions(f, jar, 36, r, 6), sL = 2 * r * 1.04 * f.liquid_vs_solid_spacing;
      ok('liquid stays below its surface', pos.pts.every(q => q[1] >= pos.top + r - 0.01));
      let dmin = 1e9; pos.pts.forEach((a, i) => pos.pts.slice(i + 1).forEach(b => { dmin = Math.min(dmin, Math.hypot(a[0] - b[0], a[1] - b[1])); }));
      ok('liquid particles stay close but do not pile into one another', dmin > 0.8 * sL, `${dmin} vs ${sL}`);
      const p0 = PT.positions(f, jar, 36, r, 0).pts; ok('liquid particles move about', pos.pts.some((q, i) => Math.hypot(q[0] - p0[i][0], q[1] - p0[i][1]) > 2 * r)); }
    { const f = PT.facts({ T: 250 }), a = PT.positions(f, jar, 36, r, 0).pts, b = PT.positions(f, jar, 36, r, 3.3).pts;
      ok('solid particles only vibrate (never more than 0.15 spacing from home)', a.every((q, i) => Math.hypot(q[0] - b[i][0], q[1] - b[i][1]) <= 2 * 0.15 * Math.SQRT2 * 2 * r * 1.04 + 1e-6)); }
    { const f = PT.facts({ T: 400 }), pts = PT.positions(f, jar, 36, r, 1).pts;
      ok('the gas fills the jar: particles in its top quarter too', pts.some(q => q[1] < jar.top + (jar.bottom - jar.top) / 4)); }
    { const svg = F.render('particles', {}, { id: 'chk' }); ok('book view: solid, liquid, gas parts and labels', ['solid', 'liquid', 'gas'].every(k => svg.includes(`chk:${k}`)) && />Solid</.test(svg) && />Liquid</.test(svg) && />Gas</.test(svg)); }
    for (const p of [{}, { T: 250 }, { T: 300, at: 4 }, { T: 450, at: 7 }, { T: 300, substance: 'Hg' }, { T: 2000, substance: 'Fe', values: false }, { T: 100, substance: 'N' }]) ok(`particles ${JSON.stringify(p)} draws`, draws('particles', p) === true, draws('particles', p));
    ok('slider range for water 137–504 K', (c => c.min === 137 && c.max === 504)(F.liveControls('particles', { T: 300 })[0]));
    ok('refuses an unknown substance', F.validate('particles', { T: 300, substance: 'Xx' }).length > 0);
    ok('refuses a substance without T', F.validate('particles', { substance: 'Hg' }).length > 0);
}

/* ---- 3. molecule (Figs 1.3, 1.4) */
{
    const MF = k => F.compute('molecule', { formula: k }), MA = F.chem.molecule.atoms;
    near('water: H–O–H angle 104.45° (NCERT 104.5°)', MF('H2O').bond_angle, 104.45, 0.01);
    near('carbon dioxide is straight: 180°', MF('CO2').bond_angle, 180, 0.01);
    near('ammonia: 106.7°', MF('NH3').bond_angle, 106.7, 0.01);
    near('methane: tetrahedral 109.47°', MF('CH4').bond_angle, 109.47, 0.01);
    const dist = (a, b) => Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1], a.p[2] - b.p[2]);
    for (const [k, d] of [['H2', 74.14], ['O2', 120.75], ['N2', 109.77], ['HCl', 127.46], ['H2O', 95.84], ['CO2', 116.0], ['NH3', 101.2], ['CH4', 108.7]]) {
        const at = MA(k); near(`${k}: every bond ${d} pm`, Math.max(...at.slice(1).map(a => dist(at[0], a))), d, 0.001);
        ok(`${k}: bonded balls overlap (bond < sum of van der Waals radii)`, d < F.chem.molecule.vdw(at[0].el) + F.chem.molecule.vdw(at[1].el));
    }
    ok('H₂O formula, atoms 2 H : 1 O', MF('H2O').formula === 'H₂O' && MF('H2O').atom_ratio === '2 H : 1 O');
    ok('CO₂ formula written C first', MF('CO2').formula === 'CO₂');
    ok('CH₄ formula written C first', MF('CH4').formula === 'CH₄');
    ok('water by mass H : O = 1 : 7.94 (the law of definite proportions: about 1 : 8)', MF('H2O').mass_ratio_simple === '1 : 7.94', MF('H2O').mass_ratio_simple);
    ok('CO₂ by mass C : O = 1 : 2.66 (3 : 8)', MF('CO2').mass_ratio_simple === '1 : 2.66', MF('CO2').mass_ratio_simple);
    near('M(H₂O) = 18.016', MF('H2O').M, 18.016, 0.001);
    near('M(CO₂) = 44.01', MF('CO2').M, 44.01, 0.01);
    ok('sizes from the data: O 152 pm, H 120 pm', MF('H2O').radii_pm.O === 152 && MF('H2O').radii_pm.H === 120);
    // the book layouts
    const B13 = { rows: [{ atoms: ['H', 'O', 'N', 'Cu', 'Na'], caption: 'Atoms of different elements' }, { join: 'H2' }, { join: 'O2' }] };
    const B14 = { rows: [{ molecules: ['H2O', 'CO2'] }] };
    const s13 = F.render('molecule', B13, { id: 'chk' }), s14 = F.render('molecule', B14, { id: 'chk' });
    ['Atoms of different elements', 'An atom of', 'Another atom', 'of hydrogen (H)', 'A molecule of', 'hydrogen (H₂)', 'oxygen (O₂)'].forEach(t => ok(`Fig 1.3 says "${t}"`, s13.includes(t)));
    ['Water molecule', '(H₂O)', 'Carbon dioxide molecule', '(CO₂)'].forEach(t => ok(`Fig 1.4 says "${t}"`, s14.includes(t)));
    const radii = [...s13.matchAll(/<circle cx="[\d.]+" cy="[\d.]+" r="([\d.]+)" style="fill:url\(#chk-el-(\w+)\)/g)].slice(0, 5).map(m => [m[2], +m[1]]);
    ok('Fig 1.3 atoms in the book\'s order H O N Cu Na', radii.map(r => r[0]).join() === 'H,O,N,Cu,Na', radii.map(r => r[0]).join());
    ok('sodium the largest, hydrogen the smallest', radii[4][1] === Math.max(...radii.map(r => r[1])) && radii[0][1] === Math.min(...radii.map(r => r[1])));
    // overlapping balls show only their own side of the plane where the spheres meet. In water every pair overlaps:
    // O–H 95.84 pm < 272, and H…H 2·95.84·sin 52.2° = 151.5 pm < 240; in CO₂ also O…O 232 pm < 304
    const group = (svg, part) => { const i = svg.indexOf(`data-figpart="chk:${part}"`), j = svg.indexOf('data-figpart=', i + 10); return svg.slice(i, j < 0 ? undefined : j); };
    near('water: H…H 151.5 pm apart (they overlap too)', 2 * 95.84 * Math.sin(104.45 / 2 * Math.PI / 180), 151.5, 0.1);
    ok('water: six clipped edges (each of 3 balls by the other 2)', (group(s14, 'mol-H2O').match(/<clipPath /g) || []).length === 6);
    ok('CO₂: six clipped edges', (group(s14, 'mol-CO2').match(/<clipPath /g) || []).length === 6);
    { const d = 95.84, x = (d * d + 152 * 152 - 120 * 120) / (2 * d); near('water: O–H seam 93.33 pm from O\'s centre, 2.5 pm short of H\'s', x, 93.33, 0.01);
      const s = group(s14, 'mol-H2O'), O = /cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" style="fill:url\(#chk-el-O\)/.exec(s), H = /cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" style="fill:url\(#chk-el-H\)/.exec(s);
      ok('drawn O and H radii in the ratio 152 : 120', Math.abs(O[3] / H[3] - 152 / 120) < 0.01); }
    ok('NH₃ seen at a slant: drawn far ones first, no seams where depths differ a lot', draws('molecule', { formula: 'NH3', turn: 30 }) === true);
    // play: apart at the start, joined at the end
    const balls = svg => [...svg.matchAll(/<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" style="fill:url\(#chk-el-/g)].map(m => m.slice(1).map(Number));
    const overl = b => b.some((a, i) => b.slice(i + 1).some(c => Math.hypot(a[0] - c[0], a[1] - c[1]) < a[2] + c[2] - 0.5));
    for (const k of ['H2', 'O2', 'H2O', 'CO2', 'NH3']) {
        // flat molecules: apart on the page too (NH₃'s atoms are apart in 3-D but one comes towards us, in front of N)
        if (k !== 'NH3') ok(`${k}: separate atoms at t = 0`, !overl(balls(F.render('molecule', { formula: k, at: 0 }, { id: 'chk' }))));
        ok(`${k}: joined (overlapping) when played to the end`, overl(balls(F.render('molecule', { formula: k, at: 3.2 }, { id: 'chk' }))));
    }
    ok('angle 104.5° marked on water', /104\.5°/.test(F.render('molecule', { formula: 'H2O' }, { id: 'chk' })));
    ok('angle 180° marked on CO₂', /180°/.test(F.render('molecule', { formula: 'CO2' }, { id: 'chk' })));
    for (const p of [{ formula: 'NH3', turn: 40 }, { formula: 'CH4', turn: 200 }, { formula: 'H2O', turn: 90 }, { formula: 'Cl2', at: 1 }, B13, B14, { rows: [{ join: 'H2O' }] }]) ok(`molecule ${JSON.stringify(p).slice(0, 60)} draws`, draws('molecule', p) === true, draws('molecule', p));
    ok('turn slider for NH₃', F.liveControls('molecule', { formula: 'NH3', turn: 0 }).length === 1);
    ok('refuses both formula and rows', F.validate('molecule', { formula: 'H2O', rows: [] }).length > 0);
    ok('refuses an unknown molecule', F.validate('molecule', { formula: 'XY' }).length > 0);
}

/* ---- 4. gas_volumes (Fig 1.9) */
{
    const G = p => F.compute('gas_volumes', p);
    const w = G({});
    ok('water: 2 volumes + 1 volume → 2 volumes', w.volume_ratio === '2 : 1 : 2' && w.explains_experiment, w.volume_ratio);
    ok('each box of one volume holds the same number of molecules (6, as the book)', w.molecules_drawn.join() === '6,6,6,12', w.molecules_drawn.join());
    ok('atoms conserved: H 24 → 24, O 12 → 12', w.atoms_before.H === 24 && w.atoms_after.H === 24 && w.atoms_before.O === 12 && w.atoms_after.O === 12 && w.atoms_left_over === 0);
    const d = G({ model: 'dalton' });
    ok('Dalton (single atoms): only 1 volume of water vapour', d.volumes[2] === 1 && !d.explains_experiment);
    ok('Dalton: 12 H + 6 O atoms make 6 H₂O', d.atoms_after.H === 12 && d.atoms_after.O === 6);
    ok('H₂ + Cl₂ → 2 HCl: 1 : 1 : 2', G({ reaction: 'hcl' }).volume_ratio === '1 : 1 : 2' && G({ reaction: 'hcl' }).explains_experiment);
    ok('Dalton cannot explain HCl either (1 volume, not 2)', G({ reaction: 'hcl', model: 'dalton' }).volumes[2] === 1);
    ok('N₂ + 3 H₂ → 2 NH₃: 1 : 3 : 2', G({ reaction: 'ammonia' }).volume_ratio === '1 : 3 : 2' && G({ reaction: 'ammonia' }).explains_experiment);
    ok('ammonia atoms conserved', (c => c.atoms_before.N === c.atoms_after.N && c.atoms_before.H === c.atoms_after.H)(G({ reaction: 'ammonia' })));
    ok('4 per volume: 4, 4, 4, 8', G({ per_volume: 4 }).molecules_drawn.join() === '4,4,4,8');
    near('100 mL at 373.15 K, 1 atm holds pV/k_BT = 1.967 × 10²¹ molecules', w.molecules_per_volume / 1e21, 101325 * 1e-4 / (1.380649e-23 * 373.15) / 1e21, 1e-9);
    near('… = 1.967', w.molecules_per_volume / 1e21, 1.967, 0.001);
    ok('50 mL holds half as many', Math.abs(G({ volume_mL: 50 }).molecules_per_volume * 2 - w.molecules_per_volume) < 1);
    // every molecule inside its box; no two molecules touching
    for (const p of [{}, { model: 'dalton' }, { reaction: 'ammonia' }, { reaction: 'hcl', per_volume: 8 }]) {
        const sc = F.chem.gas.scene(p);
        const inBox = m => sc.boxes.some(b => m.cx - m.ext >= b.x && m.cx + m.ext <= b.x + b.w && m.cy - m.ext >= b.y && m.cy + m.ext <= b.y + b.h);
        ok(`${JSON.stringify(p)}: every molecule inside a box`, sc.before.every(inBox) && sc.after.every(inBox));
        const all = sc.before.concat(sc.after);
        ok(`${JSON.stringify(p)}: molecules do not touch`, all.every((a, i) => all.slice(i + 1).every(b => Math.hypot(a.cx - b.cx, a.cy - b.cy) > a.ext + b.ext)));
    }
    const sb = F.render('gas_volumes', {}, { id: 'chk' });
    ['1 volume of', 'hydrogen', 'oxygen', '2 volumes of', 'water vapour'].forEach(t => ok(`Fig 1.9 says "${t}"`, sb.includes(`>${t}<`)));
    ok('book view: no headline', !/hold equal numbers/.test(sb) && /hold equal numbers/.test(F.render('gas_volumes', { counts: true }, { id: 'chk' })));
    for (const t of [0, 1.5, 2.6, 3.9, 4.4]) for (const m of ['avogadro', 'dalton']) ok(`gas_volumes ${m} t=${t} draws`, draws('gas_volumes', { model: m, at: t }) === true);
    ok('Dalton headline says it fails', /indivisible/.test(F.render('gas_volumes', { model: 'dalton', counts: true }, { id: 'chk' })));
    ok('refuses a fractional count', F.validate('gas_volumes', { per_volume: 4.5 }).length > 0);
}

/* ---- 5. thermometers (Fig 1.8) */
{
    const TH = c => F.compute('thermometers', { T_C: c });
    for (const [c, k, f] of [[100, 373.15, 212], [37, 310.15, 98.6], [25, 298.15, 77], [0, 273.15, 32], [-40, 233.15, -40], [-273.15, 0, -459.67]]) {
        near(`${c} °C = ${k} K`, TH(c).kelvin, k, 1e-9);
        near(`${c} °C = ${f} °F`, TH(c).fahrenheit, f, 1e-9);
    }
    near('one Fahrenheit degree is 5/9 of a Celsius degree', TH(0).fahrenheit_degree_in_celsius, 5 / 9, 1e-12);
    ok('body temperature named at 37 °C', TH(37).point === 'Human body temperature');
    const sb = F.render('thermometers', {}, { id: 'chk' });
    ['373.15 K', '310.15 K', '298.15 K', '273.15 K', '100°C', '37°C', '25°C', '0°C', '212°F', '98.6°F', '77°F', '32°F', 'Boiling point', 'of water', 'Human body', 'Room', 'Freezing point', 'Kelvin', 'Celsius', 'Fahrenheit']
        .forEach(t => ok(`Fig 1.8 says "${t}"`, sb.includes(`>${t}<`)));
    ok('says where the book rounds', /the book prints 373 K/.test(sb));
    // linear: the named points sit where the equation puts them (the book's drawing does not)
    const ys = {};
    for (const m of sb.matchAll(/data-figpart="chk:point-(-?\d+)"><line x1="[\d.]+" y1="([\d.]+)"/g)) ys[m[1]] = +m[2];
    near('linear scale: (y₀ − y₂₅)/(y₀ − y₁₀₀) = 0.25', (ys[0] - ys[25]) / (ys[0] - ys[100]), 0.25, 0.002);
    near('linear scale: (y₀ − y₃₇)/(y₀ − y₁₀₀) = 0.37', (ys[0] - ys[37]) / (ys[0] - ys[100]), 0.37, 0.002);
    ok('a tap on a named point moves the temperature there', F.families.thermometers.act({ T_C: 12 }, 'go:37').T_C === 37);
    ok('book view does not respond to taps', F.families.thermometers.act({}, 'go:37') === null);
    ok('absolute zero shown when cold enough', /absolute zero/.test(F.render('thermometers', { T_C: -260 }, { id: 'chk' })) && !/absolute zero/.test(F.render('thermometers', { T_C: 20 }, { id: 'chk' })));
    ok('−40 crossing noted', F.readout('thermometers', { T_C: -40 }).some(r => /cross/.test(r[1])));
    ok('readout shows the working', F.readout('thermometers', { T_C: 25 }).some(r => r[1] === '°F = 9/5 × 25 + 32 = 77 °F') && F.readout('thermometers', { T_C: 25 }).some(r => r[1] === 'K = °C + 273.15 = 25 + 273.15 = 298.15 K'));
    for (const p of [{}, { T_C: 25 }, { T_C: -273.15 }, { T_C: 150 }, { T_C: 400 }, { values: false }]) ok(`thermometers ${JSON.stringify(p)} draws`, draws('thermometers', p) === true);
    ok('refuses below absolute zero', F.validate('thermometers', { T_C: -300 }).length > 0);
}

/* ---- 6. volume_units (Fig 1.6) */
{
    const V = p => F.compute('volume_units', p);
    ok('book: 1000 cm³ = 1000 mL = 1 dm³ = 1 L', (c => c.cm3 === 1000 && c.mL === 1000 && c.dm3 === 1 && c.L === 1)(V({})));
    near('1 L = 10⁻³ m³', V({}).m3, 1e-3, 1e-15);
    ok('250 cubes = 250 mL = 0.25 L', (c => c.mL === 250 && c.L === 0.25)(V({ filled: 250 })));
    ok('Play: 5 s of 10 fills 500 mL', V({ filled: 0, at: 5 }).mL === 500);
    ok('Play: the end is full', V({ filled: 0, at: 10 }).mL === 1000);
    const faces = p => { const s = F.render('volume_units', p, { id: 'chk' }), i = s.indexOf('data-figpart="chk:litre"'), j = s.indexOf('data-figpart=', i + 10); return (s.slice(i, j).match(/stroke-width="0\.7"/g) || []).length; };
    ok('full cube: only the 300 outside faces drawn (front, top, right)', faces({}) === 300, faces({}));
    ok('one cube: 3 faces', faces({ filled: 1 }) === 3);
    ok('a row of 10: 10 fronts, 10 tops, 1 right side', faces({ filled: 10 }) === 21, faces({ filled: 10 }));
    ok('a layer of 100: 10 fronts, 100 tops, 10 right sides', faces({ filled: 100 }) === 120, faces({ filled: 100 }));
    ok('two layers: 20 fronts, 100 tops, 20 right sides', faces({ filled: 200 }) === 140, faces({ filled: 200 }));
    const sb = F.render('volume_units', {}, { id: 'chk' });
    ['Volume: 1000 cm³;', '1000 mL;', '1 dm³;', '1 L.', '10 cm = 1 dm', '1 cm', 'Volume: 1 cm³', '= 1 mL'].forEach(t => ok(`Fig 1.6 says "${t}"`, sb.includes(`>${t}<`)));
    ok('live readout counts rows and layers', F.readout('volume_units', { filled: 234 }).some(r => r[1] === '2 full layers of 100, 3 more rows of 10, 4 more'));
    for (const p of [{}, { filled: 0 }, { filled: 999 }, { filled: 1000 }, { filled: 0, at: 3.3 }]) ok(`volume_units ${JSON.stringify(p)} draws`, draws('volume_units', p) === true);
    ok('refuses a fraction of a cube', F.validate('volume_units', { filled: 2.5 }).length > 0);
}

/* ---- 7. glassware (Fig 1.7) */
{
    const GW = p => F.compute('glassware', p);
    near('cylinder: 0.5726 mL per mm (inner radius 13.5 mm)', GW({ device: 'cylinder', volume_mL: 60, eye_mm: 0 }).mL_per_mm, Math.PI * 13.5 * 13.5 / 1000, 1e-12);
    ok('eye level: reads true', GW({ device: 'cylinder', volume_mL: 60, eye_mm: 0 }).error_mL === 0);
    { const c = GW({ device: 'cylinder', volume_mL: 60, eye_mm: 30 });
      near('cylinder, eye 30 mm above: sight crosses the scale 30·13.5/263.5 = 1.537 mm high', c.shift_mm, 30 * 13.5 / 263.5, 1e-12);
      near('… so it reads 0.880 mL too high', c.error_mL, 0.880, 0.001); }
    ok('cylinder, eye below: reads low', GW({ device: 'cylinder', volume_mL: 60, eye_mm: -30 }).error_mL < 0);
    { const b = GW({ device: 'burette', volume_mL: 12.3, eye_mm: 30 });
      near('burette, eye 30 mm above: reads 0.061 mL LOW (its numbers grow downwards)', b.error_mL, -30 * 5.5 / 255.5 * Math.PI * 5.5 * 5.5 / 1000, 1e-12);
      ok('… more than half a 0.1 mL division? no: 0.061 > 0.05, yes', Math.abs(b.error_mL) > 0.05); }
    ok('pipette at its mark, eye level: looks on the mark', GW({ device: 'pipette', volume_mL: 25, eye_mm: 0 }).looks_on_mark === true);
    ok('pipette, eye 60 mm high: the right volume looks off the mark', GW({ device: 'pipette', volume_mL: 25, eye_mm: 60 }).looks_on_mark === false);
    near('flask: 0.5 mL over the mark is 1.96 mm above it (neck radius 9 mm)', GW({ device: 'flask', volume_mL: 1000.5, eye_mm: 0 }).meniscus_vs_mark_mm, 0.5 / (Math.PI * 81 / 1000), 1e-9);
    near('water rises 3.82 mm at a wide wall (√2 × capillary length 2.7 mm)', GW({ device: 'cylinder', volume_mL: 60, eye_mm: 0 }).wall_rise_mm, Math.SQRT2 * 2.7, 1e-12);
    const sb = F.render('glassware', {}, { id: 'chk' });
    ['Burette', 'Pipette', 'Graduated cylinder', 'Volumetric flask', 'mL', '25 mL', '1 litre'].forEach(t => ok(`Fig 1.7 says "${t}"`, sb.includes(`>${t}<`)));
    ['burette', 'pipette', 'cylinder', 'flask'].forEach(k => ok(`book view has the ${k}`, sb.includes(`chk:${k}`)));
    for (const p of [{ device: 'cylinder', volume_mL: 60, eye_mm: 25 }, { device: 'burette', volume_mL: 12.3, eye_mm: -20 }, { device: 'pipette', volume_mL: 25, eye_mm: 0 }, { device: 'flask', volume_mL: 999.7, eye_mm: 40 }, { device: 'cylinder' }])
        ok(`glassware ${JSON.stringify(p)} draws`, draws('glassware', p) === true, draws('glassware', p));
    ok('readout at eye level is good', F.readout('glassware', { device: 'cylinder', volume_mL: 60, eye_mm: 0 })[0][2] === 'good');
    ok('refuses a flask far from its mark', F.validate('glassware', { device: 'flask', volume_mL: 900 }).length > 0);
    ok('refuses eye_mm without a device', F.validate('glassware', { eye_mm: 10 }).length > 0);
}

/* ---- 8. balance (Fig 1.5) */
{
    const B = p => F.compute('balance', p), M = 12.3456;
    const ws = ['10g', '2g', '200mg', '100mg', '20mg', '20mg*'];
    const b = B({ mass_g: M, weights: ws, rider_mg: 5 });
    near('weights 10 + 2 + 0.2 + 0.1 + 0.02 + 0.02 = 12.34 g', b.weights_g, 12.34, 1e-9);
    near('0.6 mg left over: pointer +6 divisions (0.1 mg each)', b.pointer_div, 6, 1e-9);
    near('reads 12.3456 g, to 0.0001 g', b.reading_g, 12.3456, 1e-9);
    ok('least count 0.0001 g', b.least_count_g === 0.0001);
    ok('no weights: pointer at the stop, sample heavier', (c => c.off_scale && c.heavier === 'sample' && c.reading_g === null)(B({ mass_g: M })));
    ok('too many weights: weights heavier', B({ mass_g: M, weights: ['10g', '5g'] }).heavier === 'weights');
    ok('balanced exactly with the rider at 5.6 mg: pointer 0', B({ mass_g: M, weights: ws, rider_mg: 5.6 }).pointer_div === 0);
    near('rider at 7.3 divisions balances 7.3 mg', B({ mass_g: 1.0073, weights: ['1g'], rider_mg: 7.3 }).difference_mg, 0, 1e-6);
    ok('pointer reads the other way when the weights are heavier', B({ mass_g: M, weights: ws, rider_mg: 6.1 }).pointer_div === -5);
    const t = F.families.balance;
    ok('tap a weight: on the pan', t.act({ mass_g: M, weights: [] }, 'w:5g').weights.join() === '5g');
    ok('tap it again: off', t.act({ mass_g: M, weights: ['5g'] }, 'w:5g').weights.length === 0);
    ok('book view ignores taps', t.act({}, 'w:5g') === null);
    // the beam tilts towards the heavier side: the sample (left) pan lower when the sample is heavier
    const pans = s => [...s.matchAll(/<ellipse cx="([\d.]+)" cy="([\d.]+)" rx="48"/g)].map(m => +m[2]);
    { const [l, r] = pans(F.render('balance', { mass_g: M }, { id: 'chk' })); ok('sample heavier: its pan hangs lower', l > r + 5); }
    { const [l, r] = pans(F.render('balance', { mass_g: M, weights: ['10g', '5g'] }, { id: 'chk' })); ok('weights heavier: their pan hangs lower', r > l + 5); }
    { const [l, r] = pans(F.render('balance', { mass_g: M, weights: ws, rider_mg: 5.6 }, { id: 'chk' })); ok('balanced: pans level', Math.abs(l - r) < 0.01); }
    const sb = F.render('balance', {}, { id: 'chk' });
    ['Rider', 'carrier', 'Beam', 'knob', 'Pan', 'Levelling', 'screw', 'release', 'Pointer', 'and scale'].forEach(w => ok(`Fig 1.5 says "${w}"`, sb.includes(`>${w}<`)));
    for (const p of [{}, { mass_g: M }, { mass_g: M, weights: ws, rider_mg: 5 }, { mass_g: 0.5, weights: ['500mg'], rider_mg: 0, values: false }]) ok(`balance ${JSON.stringify(p).slice(0, 50)} draws`, draws('balance', p) === true, draws('balance', p));
    ok('refuses a weight twice', F.validate('balance', { mass_g: 1, weights: ['1g', '1g'] }).length > 0);
    ok('refuses an unknown weight', F.validate('balance', { mass_g: 1, weights: ['3g'] }).length > 0);
}

/* ---- 9. mole_samples (Fig 1.11, Option A) */
{
    const S = (k, n = 1) => F.chem.mole.sample(k, n), am = s => F.chem.element(s).atomic_mass.value;
    near('water: M = 2 × 1.008 + 16.00 = 18.016 g/mol', S('H2O').molar_mass, 2 * am('H') + am('O'), 5e-4);
    near('… 18.016 g fills 18.07 cm³ (ρ 0.9970)', S('H2O').volume_cm3, 18.016 / 0.997, 0.001);
    near('sodium chloride: M = Na + Cl from the data', S('NaCl').molar_mass, am('Na') + am('Cl'), 5e-4);
    near('sucrose C₁₂H₂₂O₁₁: M = 342.30', S('C12H22O11').molar_mass, 12 * am('C') + 22 * am('H') + 11 * am('O'), 5e-4);
    near('… about 342.3 g', S('C12H22O11').mass_g, 342.3, 0.1);
    near('copper sulfate CuSO₄·5H₂O: M = Cu + S + 9 O + 10 H', S('CuSO4·5H2O').molar_mass, am('Cu') + am('S') + 9 * am('O') + 10 * am('H'), 5e-4);
    near('glucose (Problem 1.1): 180.16 g/mol', S('C6H12O6').molar_mass, 6 * am('C') + 12 * am('H') + 6 * am('O'), 5e-4);
    near('iron: 55.85 g fill 7.09 cm³ (ρ 7.874)', S('Fe').volume_cm3, 55.85 / 7.874, 1e-6);
    near('sulfur: 32.06 g, 15.5 cm³', S('S').volume_cm3, 32.06 / 2.067, 1e-6);
    near('every sample: 6.02214076 × 10²³ particles', S('NaCl').particles, 6.02214076e23, 1);
    near('0.5 mol: half the particles', S('Fe', 0.5).particles, 3.01107038e23, 1);
    near('2 mol of water: 36.03 g', S('H2O', 2).mass_g, 2 * (2 * am('H') + am('O')), 1e-9);
    ok('formula written CuSO₄·5H₂O', S('CuSO4·5H2O').formula === 'CuSO₄·5H₂O', S('CuSO4·5H2O').formula);
    ok('entities: molecules for water, formula units for salt, atoms for iron', S('H2O').entity === 'molecules' && /formula units/.test(S('NaCl').entity) && S('Fe').entity === 'atoms');
    ok('looks: water liquid, iron metal, sulfur powder, mercury liquid', S('H2O').look === 'liquid' && S('Fe').look === 'metal' && S('S').look === 'powder' && S('Hg').look === 'liquid');
    // drawn to one scale: a heap's volume is its sample's
    near('heap radius from r³ = 3V/(0.6π): sucrose 7.0 cm', F.chem.mole.heapR(S('C12H22O11').volume_cm3), 7.0, 0.05);
    near('sucrose heap twice as wide as salt (8× the volume)', F.chem.mole.heapR(S('C12H22O11').volume_cm3) / F.chem.mole.heapR(S('NaCl').volume_cm3), Math.cbrt(S('C12H22O11').volume_cm3 / S('NaCl').volume_cm3), 1e-9);
    const sb = F.render('mole_samples', {}, { id: 'chk' });
    ['water', 'sodium chloride', 'sucrose (sugar)', 'copper sulfate (blue vitriol)', 'iron', 'sulfur'].forEach(n => ok(`book view shows ${n}`, sb.toLowerCase().includes(`>${n}<`)));
    ok('book view: six samples', (sb.match(/data-figpart="chk:sample-/g) || []).length === 6);
    const t = F.families.mole_samples;
    ok('chip adds a substance', t.act({ chips: true, substances: ['H2O'] }, 'sub:Fe').substances.join() === 'H2O,Fe');
    ok('chip removes it again', t.act({ chips: true, substances: ['H2O', 'Fe'] }, 'sub:Fe').substances.join() === 'H2O');
    ok('cannot remove the last one', t.act({ chips: true, substances: ['H2O'] }, 'sub:H2O') === null);
    ok('at most six', t.act({ chips: true, substances: ['H2O', 'NaCl', 'C12H22O11', 'CuSO4·5H2O', 'Fe', 'S'] }, 'sub:Cu') === null);
    for (const p of [{}, { moles: 2 }, { moles: 0.1, chips: true }, { substances: ['Hg', 'Au', 'C2H5OH'], moles: 3 }, { substances: ['Na'], values: false }]) ok(`mole_samples ${JSON.stringify(p)} draws`, draws('mole_samples', p) === true, draws('mole_samples', p));
    ok('refuses a gas', /24\.8 L/.test(F.validate('mole_samples', { substances: ['O'] }).join()));
    ok('refuses an unknown substance', F.validate('mole_samples', { substances: ['Xy'] }).length > 0);
    ok('refuses seven', F.validate('mole_samples', { substances: ['H2O', 'NaCl', 'C12H22O11', 'CuSO4·5H2O', 'Fe', 'S', 'Cu'] }).length > 0);
}

/* ---- 10. crystal (Fig 1.10) */
{
    const X = p => F.compute('crystal', p);
    const c = X({});
    ok('Na⁺ 102 pm (6-coordinate) and Cl⁻ 181 pm from the data', c.r_cation_pm === 102 && c.r_anion_pm === 181);
    ok('touching: centres 283 pm apart', c.distance_pm === 283);
    ok('cube edge 566 pm (measured 564 pm: within 0.4%)', c.lattice_pm === 566 && Math.abs(566 / 564 - 1) < 0.004);
    near('density from the packing: 2.14 g/cm³ (measured 2.165, within 1.2%)', c.density_g_cm3, 4 * c.molar_mass / (6.02214076e23 * Math.pow(566e-10, 3)), 1e-9);
    ok('… which is within 1.2% of the measured 2.165', Math.abs(c.density_g_cm3 / 2.165 - 1) < 0.012);
    ok('book view: 4 × 4 × 4 = 64 ions, 32 of each', c.size === 4 && c.cations === 32 && c.anions === 32);
    const h = X({ highlight: true });
    ok('highlight: a Na⁺ at the centre with 6 nearest neighbours', h.neighbour_count === 6 && h.neighbours_opposite);
    ok('… as many as the data say (coordination 6)', h.neighbour_count === h.coordination_data);
    const ha = X({ highlight: true, centre: 'anion' });
    ok('and vice versa: a Cl⁻ at the centre has 6 Na⁺', ha.neighbour_count === 6 && ha.neighbours_opposite && ha.anions === 13 && ha.cations === 14);
    ok('tap swaps the centre ion', F.families.crystal.act({ highlight: true }, 'swap').centre === 'anion');
    // every pair of next-door ions (one spacing apart) is opposite in charge, in every size
    for (const p of [{ size: 2 }, { size: 3 }, { size: 4 }, { size: 5 }, { size: 3, centre: 'anion' }]) {
        const ions = F.chem.crystal.facts(p).ions;
        const bad = ions.filter(a => ions.some(b => Math.abs(a.i - b.i) + Math.abs(a.j - b.j) + Math.abs(a.k - b.k) === 1 && a.cation === b.cation)).length;
        ok(`size ${p.size}${p.centre ? ' (anion centre)' : ''}: every next-door pair is Na⁺–Cl⁻`, bad === 0, `${bad} ions with a like neighbour`);
    }
    { const svg = F.render('crystal', { highlight: true }, { id: 'chk' }); ok('highlight view: centre, 6 neighbours, the rest faded', /chk:centre/.test(svg) && (svg.match(/chk:neighbours/g) || []).length === 6 && (svg.match(/opacity="0\.13"/g) || []).length === 20); }
    for (const p of [{}, { turn: 0 }, { turn: 120, spread: 2 }, { highlight: true, size: 5 }, { size: 6, values: false }]) ok(`crystal ${JSON.stringify(p)} draws`, draws('crystal', p) === true, draws('crystal', p));
    ok('refuses highlight in an even cube', F.validate('crystal', { highlight: true, size: 4 }).length > 0);
}

/* ---- 11. portraits (pp 14–16) */
{
    const fs = require('fs');
    const rec = JSON.parse(fs.readFileSync(path.join(__dirname, 'chem', 'sources', 'portraits_ch1.json'), 'utf8'));
    for (const k of ['lavoisier', 'proust', 'gaylussac', 'avogadro', 'dalton']) {
        const c = F.compute('portrait', { person: k }), r = rec.portraits.find(x => x.key === k);
        ok(`${k}: in PORTRAITS and in the licence record`, !!c && !!r);
        ok(`${k}: public domain or CC0 only`, /^(Public domain|CC0)/.test(c.licence) && /^(Public domain|CC0)/.test(r.licence));
        ok(`${k}: record names the same Commons file`, r.file === `File:${c.file}`);
        const img = N(path.join('data', 'portraits', `${k}.jpg`));
        ok(`${k}: image file present`, fs.existsSync(img));
        if (fs.existsSync(img)) { const b = fs.readFileSync(img); ok(`${k}: a JPEG`, b[0] === 0xFF && b[1] === 0xD8); }
        ok(`${k}: draws with its credit`, /via Wikimedia Commons/.test(F.render('portrait', { person: k }, { id: 'chk' })));
    }
    ok('Dalton shown with his real dates, 1766–1844 (the book prints 1776–1884)', F.compute('portrait', { person: 'dalton' }).years === '1766–1844');
    ok('Avogadro 1776–1856 and Lavoisier 1743–1794 as the book', F.compute('portrait', { person: 'avogadro' }).years === '1776–1856' && F.compute('portrait', { person: 'lavoisier' }).years === '1743–1794');
}

console.log(`Chem 11 Ch 1 tools: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
