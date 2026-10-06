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

console.log(`Chem 11 Ch 1 tools: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
