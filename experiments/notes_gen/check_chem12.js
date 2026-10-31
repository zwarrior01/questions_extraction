// Figure tools for NCERT Chemistry Class 12 (Solutions, Electrochemistry, Kinetics, Haloalkanes, Alcohols, Aldehydes),
// and the shared graph and lab_setup tools they use, checked against the book.
//   node experiments/notes_gen/check_chem12.js      → prints a summary and every failure; exits 1 on failure
const path = require('path');
const N = f => path.join(__dirname, '..', '..', 'frontend', 'notes', f);
const F = require(N('figures.js'));
require(N('figures-phys.js'));
require(N('figures-chem.js'));
let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const eq = (name, got, want) => ok(name, JSON.stringify(got) === JSON.stringify(want), `got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`);
const near = (name, got, want, tol) => ok(name, Math.abs(got - want) <= tol, `got ${got}, want ${want} ± ${tol}`);
const clean = (name, svg) => ok(`${name}: no NaN / undefined`, !/NaN|undefined/.test(svg) && !/could not be drawn/.test(svg));
const parts = svg => [...svg.matchAll(/data-figpart="chk:([^"]+)"/g)].map(m => m[1]);
const act = (tool, p, a) => F.families[tool].act(p, a);
const frames = (tool, p, end, name, step = 0.5) => { for (let t = 0; t <= end + step; t += step) clean(`${name} t=${t}`, F.render(tool, Object.assign({}, p, { at: t }), { id: 'chk' })); };
const rd = (tool, p, label) => { const r = F.readout(tool, p).find(x => x[0] === label); return r ? r[1] : null; };

/* ---- the shared graph tool: vars, sliders, play, marker, tangent, chord, points, bars */
{
    const g = { x: { label: 't', min: 0, max: 10 }, y: { label: 'c', min: 0, max: 1 }, vars: { k: 0.3, t0: 2 }, sliders: [{ var: 'k', label: 'k', min: 0.1, max: 1, step: 0.05 }], play: { var: 't0', from: 0, to: 10, seconds: 5 },
        items: [{ id: 'c', type: 'curve', fn: 'exp(0-k*x)' }, { id: 'm', type: 'marker', fn: 'exp(0-k*x)', at: 't0' }, { id: 'tg', type: 'tangent', fn: 'exp(0-k*x)', at: 't0' }, { id: 'ch', type: 'chord', fn: 'exp(0-k*x)', from: 1, to: 3 }, { id: 'p', type: 'points', data: [[1, 0.7], [2, 0.5]] }, { id: 'b', type: 'bars', groups: [{ label: 'A', values: [0.2, 0.4] }] }],
        readout: [{ label: 'k', fn: 'k' }, { label: 'value', marker: 'm' }, { label: 'slope', tangent: 'tg' }] };
    eq('graph: valid spec', F.validate('graph', g), []);
    ok('graph: unknown var in fn is an error', F.validate('graph', Object.assign({}, g, { items: [{ id: 'c', type: 'curve', fn: 'exp(0-q*x)' }] })).length > 0);
    ok('graph: slider must name a var', F.validate('graph', Object.assign({}, g, { sliders: [{ var: 'zz', min: 0, max: 1 }] })).length > 0);
    eq('graph: sliders become controls', F.liveControls('graph', g).map(c => c.param), ['vars.k']);
    near('graph: marker value e^(−0.3·2)', +rd('graph', g, 'value'), Math.exp(-0.6), 1e-3);
    near('graph: tangent slope −k e^(−kt)', +String(rd('graph', g, 'slope')).replace('slope ', ''), -0.3 * Math.exp(-0.6), 1e-3);
    near('graph: play moves the var (t = 2.5 s → t0 = 5)', +rd('graph', Object.assign({}, g, { at: 2.5 }), 'value'), Math.exp(-1.5), 1e-3);
    ['c', 'm', 'tg', 'ch', 'p', 'b'].forEach(k => ok(`graph: draws ${k}`, parts(F.render('graph', g, { id: 'chk' })).includes(k)));
    for (let t = 0; t <= 5; t += 0.5) clean(`graph play ${t}`, F.render('graph', Object.assign({}, g, { at: t }), { id: 'chk' }));
    ok('graph: old specs unchanged (no vars)', !/NaN/.test(F.render('graph', F.families.graph.example, { id: 'chk' })));
    ok('graph: curve paths are never filled', !/class="curve"[^>]*style="(?!fill:none)/.test(F.render('graph', g, { id: 'chk' })));
}
/* ---- the shared lab_setup tool */
{
    const L = { items: [{ type: 'beaker', x: 200, y: 180, w: 200, h: 180, level: { from: 0.2, to: 0.8, t0: 0, t1: 4 }, fill: { from: '#FFFFFF', to: '#2563EB' }, id: 'b' }, { type: 'bubbles', x: 300, y0: 350, y1: 260, show: [2, 9], id: 'bub' }, { type: 'resistor', x1: 10, y1: 10, x2: 110, y2: 10, text: 'R' }, { type: 'meter', x: 50, y: 50, text: 'G' }], steps: [[0, 'start'], [2, 'bubbles']], eq: ['A → B'], at: 0 };
    eq('lab_setup: valid', F.validate('lab_setup', L), []);
    ok('lab_setup: unknown item rejected', F.validate('lab_setup', { items: [{ type: 'teapot' }] }).length > 0);
    ok('lab_setup: show hides an item until its time', !parts(F.render('lab_setup', L, { id: 'chk' })).includes('bub') && parts(F.render('lab_setup', Object.assign({}, L, { at: 3 }), { id: 'chk' })).includes('bub'));
    ok('lab_setup: colours change with time', /rgb\(37,99,235\)/.test(F.render('lab_setup', Object.assign({}, L, { at: 8 }), { id: 'chk' })));
    eq('lab_setup: caption follows the steps', [F.compute('lab_setup', L).step, F.compute('lab_setup', Object.assign({}, L, { at: 3 })).step], ['start', 'bubbles']);
    frames('lab_setup', L, 8, 'lab_setup');
}

/* ---- Ch 1 Solutions */
{
    near('Fig 1.2: p = K_H x (x 0.012 → 499 torr)', F.compute('henry_law', { view: 'graph', x: 0.012 }).p_torr, 499, 1);
    eq('Fig 1.1: dissolved gas ∝ pressure', F.compute('henry_law', { weights: 3 }).dissolved_ratio, 3);
    const r = F.compute('raoult', { view: 'ideal', x2: 0.5 });
    eq('Fig 1.3: Raoult at x₂ = 0.5 (Example 1.5: 200, 415 mmHg)', [r.p1, r.p2, r.total], [100, 207.5, 307.5]);
    ok('Fig 1.6: positive deviation above Raoult, negative below', F.compute('raoult', { view: 'positive', x2: 0.4 }).total > F.compute('raoult', { view: 'positive', x2: 0.4 }).ideal_total && F.compute('raoult', { view: 'negative', x2: 0.4 }).total < F.compute('raoult', { view: 'negative', x2: 0.4 }).ideal_total);
    eq('Fig 1.7: water, 1 molal: ΔTb 0.52 K (Table 1.3)', F.compute('raoult', { view: 'boiling', molality: 1 }).dTb, 0.52);
    eq('Fig 1.8: water, 1 molal: ΔTf 1.86 K', F.compute('raoult', { view: 'freezing', molality: 1 }).dTf, 1.86);
    near('Example 1.9: 1.2 molal glycol → ΔTf ≈ 2.2 K', F.compute('raoult', { view: 'freezing', molality: 1.2 }).dTf, 2.23, 0.01);
    eq('Table 1.3: cyclohexane Kf 20.0', F.compute('raoult', { view: 'freezing', molality: 1, solvent: 'cyclohexane' }).Kf, 20);
    ['ideal', 'surface', 'solvent', 'positive', 'negative', 'boiling', 'freezing'].forEach(v => { clean(`raoult ${v}`, F.render('raoult', { view: v }, { id: 'chk' })); [0, 0.5, 1].forEach(x => clean(`raoult ${v} ${x}`, F.render('raoult', { view: v, x2: x, molality: x * 3 }, { id: 'chk' }))); });
    frames('raoult', { view: 'surface' }, 6, 'raoult surface');
    {   // the owner's figure requests: Fig 1.4 has part ids, Fig 1.5 a solvent slider, Fig 1.6 a positive / negative tap
        const sp = parts(F.render('raoult', { view: 'surface', at: 6 }, { id: 'chk' }));
        ['solvent', 'solute', 'escaped'].forEach(k => ok(`Fig 1.4: part ${k}`, sp.includes(k)));
        eq('Fig 1.5: p₁ = x₁ p₁° at x₁ = 0.6', F.compute('raoult', { view: 'solvent', x1: 0.6 }).p_over_p0, 0.6);
        ok('Fig 1.5: marker part and slider', parts(F.render('raoult', { view: 'solvent', x1: 0.6 }, { id: 'chk' })).includes('marker') && F.families.raoult.controls({ view: 'solvent', x1: 0.6 }).length === 1);
        [0, 0.5, 1].forEach(x => clean(`raoult solvent x1 ${x}`, F.render('raoult', { view: 'solvent', x1: x }, { id: 'chk' })));
        eq('Fig 1.6: tap switches positive to negative', act('raoult', { view: 'positive', x2: 0.4 }, 'dev:negative'), { view: 'negative', x2: 0.4 });
        ok('Fig 1.6: tappable with a slider value only', F.families.raoult.tappable({ view: 'positive', x2: 0.4 }) && !F.families.raoult.tappable({ view: 'positive' }));
        ok('Fig 1.6: both chips drawn', /dev:positive/.test(F.render('raoult', { view: 'negative', x2: 0.4 }, { id: 'chk' })) && /dev:negative/.test(F.render('raoult', { view: 'negative', x2: 0.4 }, { id: 'chk' })));
    }
    eq('osmosis: flow direction by applied pressure', [0.5, 1, 1.5].map(a => F.compute('osmosis', { view: 'pistons', applied: a }).flow.split(' ')[0]), ['solvent', 'none', 'solution']);
    ok('Fig 1.9: level rises to equilibrium', F.compute('osmosis', { at: 8 }).rise_fraction > 0.95 && F.compute('osmosis', { at: 1 }).rise_fraction < 0.5);
    frames('osmosis', { view: 'thistle' }, 8, 'thistle');
    ['pistons', 'reverse'].forEach(v => [0.5, 1, 1.5].forEach(a => frames('osmosis', { view: v, applied: a }, 10, `osmosis ${v} ${a}`, 1)));
    ok('Fig 1.10 Play: below Π the solution level rises', (() => { const s0 = F.render('osmosis', { view: 'pistons', applied: 0.5, at: 0 }, { id: 'chk' }), s1 = F.render('osmosis', { view: 'pistons', applied: 0.5, at: 8 }, { id: 'chk' }); const y = s => +(/:solution"><rect x="42" y="([\d.]+)"/.exec(s) || [0, 0])[1]; return y(s1) < y(s0) - 10; })());
    ok('Fig 1.10 Play: at Π nothing moves', F.render('osmosis', { view: 'pistons', applied: 1, at: 0 }, { id: 'chk' }).replace(/opacity="[^"]*"/g, '') === F.render('osmosis', { view: 'pistons', applied: 1, at: 8 }, { id: 'chk' }).replace(/opacity="[^"]*"/g, ''));
    ['pistons', 'reverse'].forEach(v => [0, 0.5, 1, 1.5, 2].forEach(a => clean(`osmosis ${v} ${a}`, F.render('osmosis', { view: v, applied: a }, { id: 'chk' }))));
}
/* ---- Ch 2 Electrochemistry */
{
    eq('Fig 2.2: E_ext < 1.1 galvanic, = 1.1 balanced, > 1.1 electrolytic', [0.6, 1.1, 1.6].map(e => F.compute('daniell_cell', { Eext: e }).mode), ['galvanic', 'balanced', 'electrolytic']);
    ok('Fig 2.2: no electrons drawn when balanced', !parts(F.render('daniell_cell', { Eext: 1.1 }, { id: 'chk' })).includes('electrons') && parts(F.render('daniell_cell', { Eext: 1.6 }, { id: 'chk' })).includes('electrons'));
    for (let e = 0; e <= 2; e += 0.1) clean(`daniell E_ext ${e}`, F.render('daniell_cell', { Eext: +e.toFixed(2) }, { id: 'chk' }));
    ['dry', 'mercury', 'lead', 'nicd', 'fuel', 'corrosion'].forEach(k => { frames('electro_cell', { kind: k }, 8, `cell ${k}`); clean(`cell ${k} book`, F.render('electro_cell', { kind: k }, { id: 'chk' })); });
    ok('lead battery: charging reverses the reactions', /PbSO₄ \+ 2e⁻ → Pb \+ SO₄²⁻/.test(rd('electro_cell', { kind: 'lead', at: 3, charging: true }, 'negative plate (now cathode)') || ''));
    eq('fuel cell overall 2H₂ + O₂ → 2H₂O', F.compute('electro_cell', { kind: 'fuel' }).overall, '2H₂ + O₂ → 2H₂O');
    eq('charge chip', act('electro_cell', { kind: 'lead', at: 0 }, 'charge').charging, true);
    // the explained Daniell cell (Figs 2.1, 2.2)
    ['explain'].forEach(() => { [{}, { bridge: false }, { Eext: 0.6 }, { Eext: 1.1 }, { Eext: 1.7 }].forEach(o => frames('daniell_cell', Object.assign({ explain: true }, o), 12, `daniell explain ${JSON.stringify(o)}`)); });
    eq('explain: bridge chip toggles', act('daniell_cell', { explain: true }, 'bridge').bridge, false);
    ok('explain: without the bridge the current dies away', F.readout('daniell_cell', { explain: true, bridge: false, at: 11 })[0][1] === 'not moving' && F.readout('daniell_cell', { explain: true, at: 11 })[0][1] === 'Zn → wire → Cu');
    eq('explain: E_ext 1.7 V reverses the electrons, 1.1 V stops them', [F.readout('daniell_cell', { explain: true, Eext: 1.7, at: 6 })[0][1], F.readout('daniell_cell', { explain: true, Eext: 1.1, at: 6 })[0][1]], ['Cu → wire → Zn', 'not moving']);
    // conductivity (Figs 2.4, 2.5): Table 2.3 κ of KCl, R = G*/κ, the bridge balances at R₁ = R₂
    [[0.01, 0.00141], [0.1, 0.0129], [1, 0.1113]].forEach(([c, k]) => near(`κ of ${c} M KCl (Table 2.3)`, F.compute('conductivity', { c }).kappa_S_per_cm, k, k * 0.01));
    near('R = G*/κ: 0.1 M, l = 2 cm, A = 1 cm² → 155 Ω', F.compute('conductivity', { c: 0.1, l: 2, A: 1 }).R_ohm, 155.0, 0.2);
    ok('bridge: balanced near R₁ = 78 Ω for 0.1 M', F.compute('conductivity', { view: 'bridge', c: 0.1, R1: 78 }).balanced && !F.compute('conductivity', { view: 'bridge', c: 0.1, R1: 30 }).balanced);
    ['cell', 'bridge'].forEach(v => [0.001, 0.01, 0.1, 1].forEach(c => frames('conductivity', { view: v, c, R1: 50, l: 1, A: 1 }, 8, `conductivity ${v} ${c}`, 1)));
    eq('conductivity: design chip', act('conductivity', { view: 'cell' }, 'design:dip').design, 'dip');
}
/* ---- Ch 3 Kinetics (collision_view; the graphs are checked through the bank below) */
{
    ['hi', 'orientation'].forEach(v => { frames('collision_view', { view: v }, 6, `collision ${v}`); frames('collision_view', { view: v, proper: false }, 6, `collision ${v} improper`); });
    eq('Fig 3.12: improper orientation gives no products', F.compute('collision_view', { view: 'orientation', proper: false }).products, 'none: the molecules bounce apart');
}
/* ---- Ch 6–8 organic */
{
    eq('Fig 6.3: relative SN2 rates 30, 1, 0.02, 0', [0, 1, 2, 3].map(i => F.compute('haloalkane', { view: 'steric', substrate: i }).relative_rate), [30, 1, 0.02, 0]);
    frames('haloalkane', { view: 'sn2' }, 6, 'sn2');
    eq('chirality: propan-2-ol achiral, butan-2-ol chiral', [F.compute('chirality', { view: 'propan2ol' }).chiral, F.compute('chirality', { view: 'butan2ol' }).chiral, F.compute('chirality', { view: 'model' }).chiral], [false, true, true]);
    ['objects', 'propan2ol', 'butan2ol', 'model'].forEach(v => { frames('chirality', { view: v }, 5, `chirality ${v}`); [0, 90, 180, 270].forEach(a => clean(`chirality ${v} ${a}`, F.render('chirality', { view: v, turn: a }, { id: 'chk' }))); });
    ok('propan-2-ol: turned 180°, the mirror image matches', /superposable, so achiral/.test(F.render('chirality', { view: 'propan2ol', turn: 180 }, { id: 'chk' })));
    eq('Fig 7.1 bond parameters (142 pm, 108.9°; 136 pm; 111.7°)', [F.compute('carbonyl', { view: 'bond_params' }).methanol.CO_pm, F.compute('carbonyl', { view: 'bond_params' }).methanol.angle, F.compute('carbonyl', { view: 'bond_params' }).phenol.CO_pm, F.compute('carbonyl', { view: 'bond_params' }).ether.angle], [142, 108.9, 136, 111.7]);
    ['orbitals', 'addition'].forEach(v => frames('carbonyl', { view: v }, 6, `carbonyl ${v}`));
}

/* ---- the banks, including the book numbers carried in graph specs */
const BANKS = [['Ch 1', '74482fa9-7501-42fb-b013-6ca5ea25bb09', 11], ['Ch 2', 'cfeaa112-edac-4c58-896e-53af03b1fcdb', 13], ['Ch 3', 'a5e52cd5-d78e-4404-a382-e64523ed22a1', 12], ['Ch 6', '341dff38-a4d1-40d3-a1cd-d9ef33ec8fa0', 7], ['Ch 7', '8e868925-d418-4410-94b1-a7eae8791a5d', 1], ['Ch 8', '226a38d1-21e8-41b8-bf1a-ff73be06e358', 2]];
const all = {};
BANKS.forEach(([ch, id, n]) => {
    const bank = require(N(`data/figures/${id}.json`));
    eq(`${ch} bank holds the ${n} book figures`, bank.figures.filter(f => f.origin === 'textbook').length, n);
    bank.figures.forEach(f => {
        all[f.id] = f;
        ok(`${f.id} has a section`, !!f.section);
        [['book', f.tool, f.params], ['explore', f.explore && (f.explore.tool || f.tool), f.explore && f.explore.params]].forEach(([k, tool, p]) => {
            if (!p) return;
            const e = F.validate(tool, p);
            ok(`${f.id} ${k} validates`, !e.length, e.join('; '));
            if (!e.length) { clean(`${f.id} ${k}`, F.render(tool, p, { id: 'chk' })); if (k === 'explore' && F.families[tool].animate) { const end = F.families[tool].animate.end(p); if (end) frames(tool, p, end, `${f.id} explore`, 1); } }
        });
        ok(`${f.id} has a why`, !!(f.explore && f.explore.why && f.explore.why.length > 80));
    });
});
const ex = id => all[id].explore.params;
near('Fig 2.7: Λm on the KCl line at √c = 0.02 (150.0 − 87.46 √c)', +rd('graph', ex('chem12-02-fig-2-7'), 'Λm on the line').split(' ')[0], 148.25, 0.01);
near('Fig 2.6: acetic acid at c = 0.01 M has Λm ≈ 16 (α from Ka 1.8 × 10⁻⁵)', +rd('graph', Object.assign({}, ex('chem12-02-fig-2-6'), { vars: { s: 0.1 } }), 'Λm of acetic acid').split(' ')[0], 16.4, 0.5);
// the book rounds the intercept to 150.0 (a fit through its points gives 149.84), so the points sit up to 0.16 below the line
ok('Fig 2.7: the book\'s four KCl points lie within 0.2 of the line, with its slope', all['chem12-02-fig-2-7'].params.items.find(i => i.type === 'points').data.every(([x, y]) => Math.abs(150 - 87.46 * x - y) < 0.2));
near('Fig 3.2: rate at 600 s ≈ 0.59 × 10⁻⁴ M s⁻¹ (tangent)', +rd('graph', ex('chem12-03-fig-3-2'), 'rate = −slope').split(' ')[0], 0.59, 0.03);
ok('Fig 3.2: the fitted curve passes within 0.004 M of the book\'s readings', all['chem12-03-fig-3-2'].params.items.find(i => i.type === 'points').data.every(([t, c]) => Math.abs(0.1 * Math.exp(-0.00212 * t) - c) < 0.004));
near('Fig 3.4: half-life 0.693/k at k = 0.25', +rd('graph', ex('chem12-03-fig-3-4'), 'half-life 0.693/k').split(' ')[0], 2.77, 0.01);
near('Fig 3.9: warmer tail ratio > 1', +rd('graph', ex('chem12-03-fig-3-9'), 'ratio (about how much faster)'), 2.0, 1.2);
near('Fig 3.10: slope −Ea/R for 50 kJ', +rd('graph', ex('chem12-03-fig-3-10'), 'slope −Ea/R').split(' ')[0].replace('−', '-').replace(/\s/g, ''), -6014, 2);

console.log(`Class 12 chemistry and shared graph / lab tools: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
