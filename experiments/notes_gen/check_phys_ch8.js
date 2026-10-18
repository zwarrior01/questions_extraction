// Physics-pack tools for NCERT Physics 11 Ch 8 (Mechanical Properties of Solids), checked against the book's own examples,
// exercises and tables, and as live figures: every slider end draws, and moving any slider changes the drawing.
//   node experiments/notes_gen/check_phys_ch8.js        → prints a summary and every failure; exits 1 on failure
const path = require('path');
const F = require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-phys.js'));
const bank = require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'data', 'figures', 'dc50d588-a261-4d0e-a68c-5cff99b7cd20.json'));
let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const rel = (name, got, want, tol) => ok(name, Math.abs(got / want - 1) <= tol, `got ${got}, want ${want} ± ${tol * 100}%`);
const C = (tool, p) => F.compute(tool, p);
const TOOLS = ['stress_body', 'stress_strain', 'human_pyramid', 'shear_slab', 'beam_bending', 'beam_section', 'pillar', 'hanging_wires'];

// the book's answers
const rod = { kind: 'tension', F: 1e5, A: Math.PI * 0.01 ** 2, L: 1, material: 'steel' };
rel('Example 8.1: stress 3.18 × 10⁸ N m⁻²', C('stress_body', rod).stress, 3.18e8, 0.005);
rel('Example 8.1: elongation 1.59 × 10⁻³ m', C('stress_body', rod).dL, 1.59e-3, 0.005);
const pair = { wires: [{ L: 2.2, d_mm: 3, material: 'copper' }, { L: 1.6, d_mm: 3, material: 'steel' }], F: 1.8e2 };
rel('Example 8.2: 1.8 × 10² N stretches the pair by 0.70 mm', C('hanging_wires', pair).total_dL, 0.70e-3, 0.03);
ok('Example 8.2: both wires carry the same tension', C('hanging_wires', pair).wires.every(w => w.T === 180));
rel('Example 8.3: each femur compressed 4.55 × 10⁻⁵ m', C('human_pyramid', { M: 280, m: 60, L_cm: 50, r_cm: 2 }).dL, 4.55e-5, 0.01);
rel('Example 8.3: 1078 N on each femur', C('human_pyramid', { M: 280, m: 60, L_cm: 50, r_cm: 2 }).F, 1078, 0.001);
const slab = C('shear_slab', { F: 9.0e4, side: 0.5, thickness: 0.1, material: 'lead' });
rel('Example 8.4: stress 1.80 × 10⁶ N m⁻² (from 9.0 × 10⁴ N)', slab.stress, 1.8e6, 0.001);
rel('Example 8.4: top edge moves 1.6 × 10⁻⁴ m', slab.dx, 1.6e-4, 0.01);
rel('Example 8.5: ΔV/V = −1.36 × 10⁻² at 3 × 10⁷ N m⁻²', C('stress_body', { kind: 'hydraulic', p: 30, material: 'water' }).volume_strain, -1.36e-2, 0.005);
const ex85 = C('hanging_wires', { wires: [{ L: 1.5, d_mm: 2.5, material: 'steel', m: 4 }, { L: 1, d_mm: 2.5, material: 'brass', m: 6 }] }).wires;
ok('Exercise 8.5: steel carries 4 + 6 kg, brass 6 kg', Math.abs(ex85[0].T - 98) < 1e-9 && Math.abs(ex85[1].T - 58.8) < 1e-9);
rel('Exercise 8.5: steel stretches 1.49 × 10⁻⁴ m', ex85[0].dL, 1.49e-4, 0.01);
rel('Exercise 8.5: brass stretches 1.3 × 10⁻⁴ m', ex85[1].dL, 1.3e-4, 0.03);
const f89 = bank.figures.find(f => f.id === 'phy11-08-fig-8-9').params;
rel('Exercise 8.2: Young\'s modulus 7.5 × 10¹⁰ N m⁻² from Fig 8.9', C('stress_strain', f89).Y, 7.5e10, 0.01);
const crane = C('hanging_wires', { wires: [{ L: 10, d_mm: 20.5, material: 'steel', m: 1e4 }], yield_MPa: 300 }).wires[0];
rel('Eq. 8.15: A ≥ Mg/σ_y = 3.3 × 10⁻⁴ m² for 10 t', crane.A, 3.3e-4, 0.01);
rel('Eq. 8.15: that rope is just at the yield strength', crane.stress, 300e6, 0.02);
rel('Eq. 8.16: δ = Wl³/(4bd³Y)', C('beam_bending', { W: 500, l: 1, b: 0.04, d: 0.02, Y: 200 }).delta, 500 / (4 * 0.04 * 0.02 ** 3 * 2e11), 1e-12);
rel('Eq. 8.16: twice the depth, an eighth of the sag', C('beam_bending', { W: 500, l: 1, b: 0.04, d: 0.04, Y: 200 }).delta * 8, C('beam_bending', { W: 500, l: 1, b: 0.04, d: 0.02, Y: 200 }).delta, 1e-12);
rel('Table 8.1 → u = ½σε on the straight part', C('stress_strain', Object.assign({}, f89, { energy: true })).energy_density, 0.5 * 150e6 * 0.002, 0.01);
rel('Text of 8.5.1: 2000 N gives a 0.1 cm² steel wire a strain of 0.1 %', C('stress_body', { kind: 'tension', F: 2000, A: 1e-5, L: 1, material: 'steel' }).strain, 1e-3, 1e-9);
rel('Text of 8.5.1: brass needs 900 N for the same', C('stress_body', { kind: 'tension', F: 900, A: 1e-5, L: 1, material: 'brass' }).strain, 1e-3, 1e-9);
// Fig 8.2: beyond B the wire comes back parallel to OA and keeps a permanent set; up to B it returns to O
for (const at of [0.3, 0.45, 0.7, 0.9]) {
    const c = C('stress_strain', { curve: 'metal', at, unload: true });
    rel(`metal at ${at}: the unloading line is parallel to OA`, c.stress / (at - c.permanent_set), 0.676 / 0.095, 1e-9);
}
ok('metal at 0.12 (between A and B): elastic, no permanent set', C('stress_strain', { curve: 'metal', at: 0.12, unload: true }).permanent_set === 0);
ok('tissue (Fig 8.3) stiffens: the slope grows', C('stress_strain', { curve: 'tissue', at: 0.9 }).slope_SI > 5 * C('stress_strain', { curve: 'tissue', at: 0.4 }).slope_SI);
rel('tissue (Fig 8.3) passes the book\'s 0.085 × 10⁶ N m⁻² at strain 0.5', C('stress_strain', { curve: 'tissue', at: 0.5 }).stress_SI, 0.085e6, 0.03);

// live figures: every slider at its ends validates and draws; moving a slider changes the drawing (values hidden, so
// only the drawing can change); the SVG has no duplicate attribute; readouts use × 10⁻³ and a real minus sign
const dupAttr = svg => [...svg.matchAll(/<[a-zA-Z][^<>]*>/g)].some(m => { const n = [...m[0].matchAll(/\s([\w:-]+)="/g)].map(a => a[1]); return new Set(n).size !== n.length; });
const getP = (o, k) => String(k).split('.').reduce((a, x) => (a == null ? a : a[x]), o);
const setP = (o, k, v) => { const c = JSON.parse(JSON.stringify(o)), ks = String(k).split('.'); let a = c; ks.slice(0, -1).forEach(x => { a = a[x]; }); a[ks[ks.length - 1]] = v; return c; };
const figs = bank.figures.flatMap(f => (f.tool === 'panels' ? f.params.panels.map(q => ({ id: f.id, tool: q.tool, params: q.params })) : [f]))
    .filter(f => TOOLS.includes(f.tool)).concat(TOOLS.map(t => ({ id: `${t} example`, tool: t, params: F.families[t].example })));
for (const f of figs) {
    const ctl = F.liveControls(f.tool, f.params);
    const draw = p => { try { return F.render(f.tool, p, { id: 'chk' }); } catch (e) { return 'ERR ' + e.message; } };
    const base = draw(f.params);
    ok(`${f.id} (${f.tool}) draws`, base.startsWith('<svg'), base.slice(0, 120));
    ok(`${f.id}: no duplicate SVG attributes`, !dupAttr(base));
    for (const c of ctl) {
        const lo = setP(f.params, c.param, c.min), hi = setP(f.params, c.param, c.max);
        for (const [end, p] of [['min', lo], ['max', hi]]) {
            ok(`${f.id} ${c.param} at its ${end} validates`, F.validate(f.tool, p).length === 0, F.validate(f.tool, p).join('; '));
            const live = F.renderLive(f.tool, p, { id: 'chk' });
            ok(`${f.id} ${c.param} at its ${end}: readout has no ^ or ASCII minus`, !/<dd>[^<]*(\^|-\d)/.test(live));
            ok(`${f.id} ${c.param} at its ${end}: no duplicate SVG attributes`, !dupAttr(live));
        }
        const step = getP(f.params, c.param) + c.step <= c.max ? c.step : -c.step;
        ok(`${f.id}: the slider sits on its steps at ${c.param} = ${getP(f.params, c.param)}`, Math.abs((getP(f.params, c.param) - c.min) / c.step - Math.round((getP(f.params, c.param) - c.min) / c.step)) < 1e-6);
        const q = p => Object.assign(p, { values: false });
        ok(`${f.id}: moving ${c.param} changes the drawing`, draw(q(lo)) !== draw(q(hi)) || draw(q(setP(f.params, c.param, getP(f.params, c.param) + step))) !== draw(q(Object.assign({}, f.params))));
    }
}
for (const t of TOOLS) ok(`${t}: refuses an empty call`, F.validate(t, {}).length > 0);
ok('stress_body refuses a material without the modulus it needs', F.validate('stress_body', { kind: 'shear', F: 1, A: 1, L: 1, material: 'bone' }).length > 0);
ok('beam_section refuses a web wider than the flange', F.validate('beam_section', { shape: 'i_section', b: 4, d: 10, web: 5, flange: 1 }).length > 0);
ok('human_pyramid refuses M ≤ m', F.validate('human_pyramid', { M: 50, m: 60, L_cm: 50, r_cm: 2 }).length > 0);
ok('every bank figure is checked', bank.figures.every(f => f.status === 'checked'), bank.figures.filter(f => f.status !== 'checked').map(f => f.id).join(', '));
ok('the bank has all 11 figures and 4 tables of the book', ['8.1', '8.2', '8.3', '8.4', '8.5', '8.6', '8.7', '8.8', '8.9', '8.10', '8.11'].every(n => bank.figures.some(f => f.book_ref === `Fig. ${n}`))
    && [1, 2, 3, 4].every(n => bank.figures.some(f => f.book_ref === `Table 8.${n}`)));

console.log(`Physics Ch 8 tools: ${pass} checks passed, ${fails.length} failed`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
