// Figure tools for NCERT Chemistry 11 Ch 4 (Chemical Bonding) and Ch 5 (Thermodynamics), checked against the book.
//   node experiments/notes_gen/check_ch4_5.js      → prints a summary and every failure; exits 1 on failure
const path = require('path');
const N = f => path.join(__dirname, '..', '..', 'frontend', 'notes', f);
const F = require(N('figures.js'));
require(N('figures-phys.js'));
require(N('figures-chem.js'));
const B = F.chem.bonding, T = F.chem.thermo;
let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const eq = (name, got, want) => ok(name, JSON.stringify(got) === JSON.stringify(want), `got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`);
const near = (name, got, want, tol) => ok(name, Math.abs(got - want) <= tol, `got ${got}, want ${want} ± ${tol}`);
const clean = (name, svg) => ok(`${name}: no NaN / undefined`, !/NaN|undefined/.test(svg));
const act = (tool, p, a) => F.families[tool].act(p, a);
const parts = svg => [...svg.matchAll(/data-figpart="chk:([^"]+)"/g)].map(m => m[1]);

/* ---- Ch 4 */
{
    // Fig 4.1, 4.2: radii (Tables 4.2, 4.4)
    const r = B.radii({ a: 'H', b: 'Cl' });
    eq('H–Cl: 37 + 99 = 136 pm, measured 127 pm', [r.sum_pm, r.measured_pm], [136, 127]);
    eq('Cl–Cl: 99 + 99 = 198, measured 199', [B.radii({ a: 'Cl', b: 'Cl' }).sum_pm, B.radii({ a: 'Cl', b: 'Cl' }).measured_pm], [198, 199]);
    eq('Cl₂: covalent 99, bond 198, vdW 180, contact 360', Object.values(r.cl), [99, 198, 180, 360]);
    const cl = F.render('bond_radii', { view: 'chlorine' }, { id: 'chk' });
    ['vdw', 'covalent', 'bond', 'contact', 'space_filling'].forEach(k => ok(`Fig 4.2 part ${k}`, parts(cl).includes(k)));
    ok('Fig 4.2 prints 198 pm and 360 pm', />198 pm</.test(cl) && />360 pm</.test(cl));
    // Figs 4.3–4.5: resonance, formal charges counted from the structures
    const o3 = B.resonance({ molecule: 'O3' });
    eq('O₃: 18 valence electrons in each form', o3.forms.map(f => f.electrons), [18, 18]);
    eq('O₃ form I formal charges (centre +1, single-bonded end −1)', o3.forms[0].formal, [1, -1, 0]);
    eq('O₃ average bond order 1.5 and 1.5', o3.average_bond_order, [1.5, 1.5]);
    const co3 = B.resonance({ molecule: 'CO3' });
    eq('CO₃²⁻: 24 electrons, charges sum to −2', [co3.forms[0].electrons, co3.forms.map(f => f.formal.reduce((a, b) => a + b, 0))], [24, [-2, -2, -2]]);
    ok('CO₃²⁻ average bond order 4/3', co3.average_bond_order.every(v => Math.abs(v - 4 / 3) < 1e-9));
    const co2 = B.resonance({ molecule: 'CO2' });
    eq('CO₂: 16 electrons; forms II and III carry −1/+1', [co2.forms[0].electrons, co2.forms[1].formal, co2.forms[2].formal], [16, [-1, 0, 1], [1, 0, -1]]);
    const svg3 = F.render('resonance', { molecule: 'O3' }, { id: 'chk' });
    ok('Fig 4.3 prints 148, 121 and 128 pm', /148 pm/.test(svg3) && /121 pm/.test(svg3) && /128 pm/.test(svg3));
    // VSEPR (Figs 4.6, 4.17, 4.18 and Tables 4.6–4.8)
    const SH = { BeCl2: ['linear', [180]], BF3: ['trigonal planar', [120]], CH4: ['tetrahedral', [109.5]], PCl5: ['trigonal bipyramidal', [90, 120, 180]],
                 SF6: ['octahedral', [90, 180]], NH3: ['trigonal pyramidal', [107]], H2O: ['bent (angular)', [104.5]], SF4: ['see-saw', [90, 120, 180]],
                 ClF3: ['T-shape', [90, 180]], XeF2: ['linear', [180]], XeF4: ['square planar', [90, 180]], BrF5: ['square pyramidal', [90, 180]] };
    Object.entries(SH).forEach(([m, [shape, ang]]) => { const f = F.compute('vsepr', { molecule: m }); eq(`${m}: ${shape}`, [f.shape, f.angles], [shape, ang]); });
    eq('lone pairs: NH₃ 1, H₂O 2, XeF₂ 3', ['NH3', 'H2O', 'XeF2'].map(m => F.compute('vsepr', { molecule: m }).lone_pairs), [1, 2, 3]);
    ok('Fig 4.17: P with five Cl', (F.render('vsepr', { molecule: 'PCl5', view: 'polyhedron' }, { id: 'chk' }).match(/>Cl</g) || []).length === 5);
    // Figs 4.7, 4.8
    near('H₂ curve minimum −435.8 at 74 pm', B.h2E(74), -435.8, 1e-9);
    ok('H₂ curve: 74 pm is the minimum', B.h2E(70) > B.h2E(74) && B.h2E(78) > B.h2E(74));
    ok('H₂ curve: → 0 far apart, steep when pushed together', Math.abs(B.h2E(600)) < 5 && B.h2E(40) > -200);
    eq('net force at 150 pm: attraction', B.h2({ r_pm: 150 }).net, 'attraction wins: the atoms pull together');
    eq('net force at 50 pm: repulsion', B.h2({ r_pm: 50 }).net, 'repulsion wins: the atoms push apart');
    const h2 = F.render('h2_bond', { view: 'forces' }, { id: 'chk' });
    ['nucleus_a', 'nucleus_b', 'electron_a', 'electron_b', 'attraction', 'repulsion'].forEach(k => ok(`Fig 4.7 part ${k}`, parts(h2).includes(k)));
    // Fig 4.9
    eq('overlap: same phase +, flipped −, perpendicular 0', [B.overlap('pz_pz', false, 0) > 0, B.overlap('pz_pz', true, 0) < 0, B.overlap('s_py', false, 0)], [true, true, 0]);
    eq('overlap ∝ cos θ: zero at 90°, negative at 180°', [B.overlap('pz_pz', false, 90), B.overlap('pz_pz', false, 180) < 0], [0, true]);
    eq('Fig 4.9 has 9 pairs', (F.render('orbital_overlap', {}, { id: 'chk' }).match(/data-figpart="chk:pair-/g) || []).length, 9);
    // Figs 4.10–4.16
    const HY = { BeCl2: ['sp', 50, 2, 0, 0], BCl3: ['sp²', 33.3, 3, 0, 0], CH4: ['sp³', 25, 4, 0, 0], NH3: ['sp³', 25, 3, 0, 1], H2O: ['sp³', 25, 2, 0, 2], C2H4: ['sp²', 33.3, 5, 1, 0], C2H2: ['sp', 50, 3, 2, 0] };
    Object.entries(HY).forEach(([m, w]) => { const f = B.hybrid({ molecule: m }); eq(`${m}: ${w[0]}, ${w[1]}% s, ${w[2]} σ, ${w[3]} π, ${w[4]} lone pairs`, [f.hybridisation, f.s_character_pct, f.sigma_bonds, f.pi_bonds, f.lone_pairs], w); });
    ok('ethene draws one π, ethyne two', parts(F.render('hybrid_orbitals', { molecule: 'C2H4' }, { id: 'chk' })).includes('pi') && ['pi-1', 'pi-2'].every(k => parts(F.render('hybrid_orbitals', { molecule: 'C2H2' }, { id: 'chk' })).includes(k)));
    // Figs 4.19–4.21: bond orders and magnetism
    eq('H₂ 1, H₂⁺ 0.5, He₂⁺ 0.5, He₂ 0', ['H2', 'H2+', 'He2+', 'He2'].map(m => B.moPair(m).bond_order), [1, 0.5, 0.5, 0]);
    const MO = { B2: [1, 'paramagnetic', 290, 159], C2: [2, 'diamagnetic', 620, 131], N2: [3, 'diamagnetic', 945, 110], O2: [2, 'paramagnetic', 495, 121], F2: [1, 'diamagnetic', 155, 141], Ne2: [0, 'diamagnetic', null, null] };
    Object.entries(MO).forEach(([m, w]) => { const f = B.mo(m); eq(`${m}: bond order, magnetism, Fig 4.21 energy and length`, [f.bond_order, f.magnetic, f.bond_energy, f.bond_length], w); });
    eq('O₂ has two unpaired π* electrons', B.mo('O2').unpaired, 2);
    ok('N₂: π2p below σ2pz; O₂: σ2pz below π2p', B.mo('N2').occupancy[2].name === 'π2p' && B.mo('O2').occupancy[2].name === 'σ2pz');
    // Fig 4.22
    ok('Fig 4.22 has the H bond', parts(F.render('h_bond', {}, { id: 'chk' })).includes('h_bond'));
}

/* ---- Ch 5 */
{
    eq('open: matter, heat, work; closed: heat, work; isolated: nothing', ['open', 'closed', 'isolated'].map(k => T.system({ kind: k }).exchanges), [{ matter: true, heat: true, work: true }, { matter: false, heat: true, work: true }, { matter: false, heat: false, work: false }]);
    eq('adiabatic forces q = 0: ΔU = w', [T.system({ kind: 'adiabatic', q: 300, w: 800 }).q_J, T.system({ kind: 'adiabatic', q: 300, w: 800 }).dU_J], [0, 800]);
    eq('isolated: ΔU = 0', T.system({ kind: 'isolated', q: 500, w: 500 }).dU_J, 0);
    near('1000 J warms 100 g water by 2.39 K', T.system({ kind: 'closed', q: 1000 }).dT_K, 2.39, 0.005);
    // Fig 5.5: 1 mol at 298.15 K, 20 L → 10 L
    eq('one step: w = pf (Vi − Vf) = 2479 J', T.pv({}).work_J, 2479);
    eq('reversible: w = nRT ln 2 = 1718 J', T.pv({ mode: 'reversible' }).work_J, 1718);
    const st = [1, 2, 5, 30].map(k => T.pv({ mode: 'steps', steps: k }).work_J);
    ok('more steps, less work, towards the reversible value', st.every((v, i) => !i || v < st[i - 1]) && st[3] > 1718 && st[3] < 1760, st.join(', '));
    // Figs 5.7, 5.8: Problem 5.6
    const cal = T.calorimeter({ kind: 'bomb', at: 99 });
    eq('bomb: ΔT 1 K, q −20.7 kJ, ΔU −248.4 kJ mol⁻¹', [cal.dT_K, cal.q_kJ, cal.dU_per_mol_kJ], [1, -20.7, -248.4]);
    eq('cup: exothermic warms, endothermic cools', [T.calorimeter({ kind: 'cup', at: 99 }).T_change, T.calorimeter({ kind: 'cup', at: 99, reaction: 'endothermic' }).T_change], ['rises', 'falls']);
    // Fig 5.9: Born–Haber
    const bh = T.bornHaber();
    near('lattice enthalpy of NaCl from the cycle ≈ 788', bh.lattice_kJ, 788, 0.5);
    eq('levels: Na(g) + ½Cl₂ at 519.6, top at 1136.2', [+bh.levels['Na(g) + ½Cl₂(g)'].toFixed(1), +bh.levels['Na⁺(g) + e⁻ + Cl(g)'].toFixed(1)], [519.6, 1136.2]);
    const bsvg = F.render('enthalpy_diagram', {}, { id: 'chk' });
    ['sublimation', 'ionization', 'dissociation', 'electron_gain', 'formation', 'lattice'].forEach(k => ok(`Fig 5.9 step ${k}`, parts(bsvg).includes(k)));
    eq('Fig 5.10 reactions: book values', Object.values(T.RXN).map(r => r.dH), [-285.8, -92.32, 33.2, 128.5]);
    // Fig 5.11
    const m0 = F.compute('gas_mixing', {}), m1 = F.compute('gas_mixing', { mixed: true });
    eq('before mixing all 24 A on the left', m0.A_on_left, 24);
    ok('after mixing about half', m1.A_on_left > 6 && m1.A_on_left < 18, String(m1.A_on_left));
    near('ΔmixS = 2R ln 2', m0.dS_mix_J_K, 11.53, 0.01);
}

/* ---- the explaining versions: Play / slide, every frame draws, and the physics they show */
{
    const frames = (tool, p, end, name) => { for (let t = 0; t <= end + 0.25; t += 0.25) clean(`${name} t=${t}`, F.render(tool, Object.assign({}, p, { at: t }), { id: 'chk' })); };
    // Fig 4.6: the pairs start crowded and push apart to the VSEPR angles
    ['BeCl2', 'BF3', 'CH4', 'PCl5', 'SF6', 'NH3', 'H2O'].forEach(m => frames('vsepr', { molecule: m, chips: true }, 5, `vsepr ${m}`));
    const vs = (m, t) => F.readout('vsepr', { molecule: m, at: t });
    ok('Fig 4.6 Play: crowded at the start (says still pushing)', vs('CH4', 0.3).some(r => r[0] === 'right now'));
    ok('Fig 4.6 Play: settled at the end', !vs('CH4', 5).some(r => r[0] === 'right now'));
    ok('Fig 4.6 Play: draws the push arrows only while moving', parts(F.render('vsepr', { molecule: 'CH4', at: 1 }, { id: 'chk' })).includes('push') && !parts(F.render('vsepr', { molecule: 'CH4', at: 0 }, { id: 'chk' })).includes('push'));
    eq('Fig 4.6 chips choose the molecule', act('vsepr', { molecule: 'CH4', chips: true }, 'mol:PCl5').molecule, 'PCl5');
    // Figs 4.7, 4.8: the forces on B follow the curve: attraction wins outside 74 pm, repulsion inside, equal at 74 pm
    const hf = r => F.compute('h2_bond', { view: 'both', r_pm: r });
    near('at 74 pm attraction = repulsion', hf(74).attraction - hf(74).repulsion, 0, 1e-9);
    ok('at 120 pm attraction wins', hf(120).attraction > hf(120).repulsion && /attraction wins/.test(hf(120).net));
    ok('at 56 pm repulsion wins', hf(56).repulsion > hf(56).attraction && /repulsion wins/.test(hf(56).net));
    ok('at 300 pm almost no force', /far apart/.test(hf(300).net));
    near('Play: B gets too close (56 pm) …', F.compute('h2_bond', { view: 'both', r_pm: 74, at: 4.2 }).r_pm, 56, 0.5);
    near('… and is pushed back to 74 pm', F.compute('h2_bond', { view: 'both', r_pm: 74, at: 6.9 }).r_pm, 74, 0.5);
    frames('h2_bond', { view: 'both', r_pm: 74 }, 7, 'h2 both'); frames('h2_bond', { view: 'energy', r_pm: 74 }, 7, 'h2 energy');
    ok('the atoms move with the point: B and the point at one x', (() => { const s = F.render('h2_bond', { view: 'energy', r_pm: 150 }, { id: 'chk' }); const b = s.match(/data-figpart="chk:nucleus_b"><circle cx="([\d.]+)"/), q = s.match(/data-figpart="chk:point"><circle cx="([\d.]+)"/); return b && q && b[1] === q[1]; })());
    // Figs 4.10–4.16: the step-by-step story
    const steps = m => { const out = []; for (let t = 0; t < 16; t += 0.2) { const s = F.render('hybrid_orbitals', { molecule: m, view: 'story', at: t }, { id: 'chk' }); const k = (s.match(/Step \d of \d: ([^<]+)</) || [])[1]; if (k && out[out.length - 1] !== k) out.push(k); } return out; };
    eq('CH₄ story: ground, promote, mix, σ, molecule', steps('CH4'), ['Ground state', 'Promote an electron', 'Mix: hybrid orbitals', 'Overlap: σ bonds', 'The molecule']);
    eq('NH₃ story has no promotion and ends with the lone pair push', steps('NH3'), ['Ground state', 'Mix: hybrid orbitals', 'Overlap: σ bonds', 'Lone pairs push']);
    eq('ethyne story ends with π bonds', steps('C2H2').slice(-1), ['Side by side: π bonds']);
    ok('NH₃ angle closes to 107°, H₂O to 104.5°', />107°</.test(F.render('hybrid_orbitals', { molecule: 'NH3', view: 'story', at: 20 }, { id: 'chk' })) && />104.5°</.test(F.render('hybrid_orbitals', { molecule: 'H2O', view: 'story', at: 20 }, { id: 'chk' })));
    ok('promotion step shows the excited state', /excited state/.test(F.render('hybrid_orbitals', { molecule: 'BeCl2', view: 'story', at: 3.6 }, { id: 'chk' })));
    Object.keys(F.chem.bonding.HY_MOL || { BeCl2: 1, BCl3: 1, CH4: 1, NH3: 1, H2O: 1, C2H4: 1, C2H2: 1 }).forEach(m => frames('hybrid_orbitals', { molecule: m, view: 'story' }, 14, `story ${m}`));
    // Figs 4.19, 4.20: LCAO computed; far apart no overlap, bonded the levels split; ψA − ψB has a node
    const lc = p => F.compute('mo_diagram', Object.assign({ view: 'lcao' }, p));
    ok('LCAO far apart: no splitting', !lc({ at: 0.2 }).split);
    ['1s', '2pz', '2px'].forEach(o => ok(`LCAO ${o} bonded: the levels split`, lc({ orbital: o }).split));
    eq('LCAO names', ['1s', '2pz', '2px'].flatMap(o => [lc({ orbital: o }).mo, lc({ orbital: o, combo: 'antibonding' }).mo]), ['σ1s', 'σ*1s', 'σ2pz', 'σ*2pz', 'π2px', 'π*2px']);
    ok('LCAO antibonding draws the node, bonding does not', parts(F.render('mo_diagram', { view: 'lcao', combo: 'antibonding' }, { id: 'chk' })).includes('node') && !parts(F.render('mo_diagram', { view: 'lcao' }, { id: 'chk' })).includes('node'));
    eq('LCAO taps', [act('mo_diagram', { view: 'lcao' }, 'mo:antibonding').combo, act('mo_diagram', { view: 'lcao' }, 'orb:2px').orbital], ['antibonding', '2px']);
    ['1s', '2pz', '2px'].forEach(o => ['bonding', 'antibonding'].forEach(c => frames('mo_diagram', { view: 'lcao', orbital: o, combo: c }, 5, `lcao ${o} ${c}`)));
    // Fig 5.5: push the piston; the work so far is the area swept
    const pv = p => F.compute('pv_work', p);
    eq('one step, pushed 4 L: w = pex × 4 L = 992 J', pv({ mode: 'single', pushed: 4 }).work_so_far_J, 992);
    eq('pushed all the way: one step 2479 J, reversible 1718 J', [pv({ mode: 'single', pushed: 10 }).work_so_far_J, pv({ mode: 'reversible', pushed: 10 }).work_so_far_J], [2479, 1718]);
    eq('3 steps, all the way, equals the 3-step total', pv({ mode: 'steps', steps: 3, pushed: 10 }).work_so_far_J, pv({ mode: 'steps', steps: 3 }).work_J);
    ok('one step: pex above the gas until the end', pv({ mode: 'single', pushed: 5 }).p_ex_bar > pv({ mode: 'single', pushed: 5 }).p_gas_bar && pv({ mode: 'single', pushed: 10 }).done);
    near('reversible: pex = gas pressure all the way', pv({ mode: 'reversible', pushed: 5 }).p_ex_bar - pv({ mode: 'reversible', pushed: 5 }).p_gas_bar, 0, 1e-9);
    eq('chips switch the mode', act('pv_work', { pushed: 0, chips: true }, 'mode:reversible').mode, 'reversible');
    for (let v = 0; v <= 10; v += 0.5) ['single', 'steps', 'reversible'].forEach(m => clean(`pv ${m} pushed ${v}`, F.render('pv_work', { mode: m, steps: 3, pushed: v, chips: true }, { id: 'chk' })));
}

/* ---- the banks: every figure and its explore version draws and validates */
[['Ch 4', '89087082-8c54-474e-a7b2-6ecf46e022e2', 22], ['Ch 5', '437781cc-2c72-41e0-898a-6485b299668d', 11]].forEach(([ch, id, n]) => {
    const bank = require(N(`data/figures/${id}.json`));
    eq(`${ch} bank holds the ${n} book figures`, bank.figures.filter(f => f.origin === 'textbook').length, n);
    bank.figures.forEach(f => {
        [['book', f.tool, f.params], ['explore', f.explore && (f.explore.tool || f.tool), f.explore && f.explore.params]].forEach(([k, tool, p]) => {
            if (!p) return;
            const e = F.validate(tool, p);
            ok(`${f.id} ${k} validates`, !e.length, e.join('; '));
            if (!e.length) clean(`${f.id} ${k}`, F.render(tool, p, { id: 'chk' }));
        });
        ok(`${f.id} has a why`, !!(f.explore && f.explore.why && f.explore.why.length > 80));
    });
});

console.log(`Chem 11 Ch 4–5 tools: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
