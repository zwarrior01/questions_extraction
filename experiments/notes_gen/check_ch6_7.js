// Figure tools for NCERT Chemistry 11 Ch 6 (Equilibrium) and Ch 7 (Redox Reactions), checked against the book.
//   node experiments/notes_gen/check_ch6_7.js      → prints a summary and every failure; exits 1 on failure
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
const frames = (tool, p, end, name, step = 0.25) => { for (let t = 0; t <= end + step; t += step) clean(`${name} t=${t}`, F.render(tool, Object.assign({}, p, { at: t }), { id: 'chk' })); };

/* ---- Ch 6 */
{
    // Fig 6.1: water's vapour pressure 3.17 kPa at 298 K; the pressure rises to it after the water goes in
    near('vapour pressure of water at 298 K = 3.17 kPa', F.compute('vapour_pressure', { T: 298 }).equilibrium_kPa, 3.17, 0.01);
    ok('vapour pressure rises with temperature', F.compute('vapour_pressure', { T: 330 }).equilibrium_kPa > F.compute('vapour_pressure', { T: 298 }).equilibrium_kPa);
    eq('Fig 6.1 Play: dry air first', [F.compute('vapour_pressure', { at: 1 }).pressure_kPa, F.compute('vapour_pressure', { at: 1 }).stage], [0, 'drying']);
    ok('Fig 6.1 Play: ends at equilibrium, condensation = evaporation', F.compute('vapour_pressure', { at: 9 }).stage === 'equilibrium' && F.compute('vapour_pressure', { at: 9 }).condensation > 0.97);
    ok('Fig 6.1 pressure only rises', [2, 3, 4, 6, 8].every((t, i, a) => !i || F.compute('vapour_pressure', { at: t }).pressure_kPa >= F.compute('vapour_pressure', { at: a[i - 1] }).pressure_kPa));
    frames('vapour_pressure', { T: 298 }, 9, 'vapour');
    // Figs 6.2, 6.4, 6.5, 6.8: kinetics settle where the equilibrium law says
    const ek = p => F.compute('eq_kinetics', p);
    const hi = ek({ reaction: 'hi' }), hiR = ek({ reaction: 'hi', from: 'products' });
    eq('Fig 6.5 from H₂ + I₂: Table 6.2 experiment 5 (0.345, 0.345, 2.35)', Object.values(hi.equilibrium), [0.345, 0.345, 2.35]);
    eq('Fig 6.5 from HI: the same mixture', Object.values(hiR.equilibrium), [0.345, 0.345, 2.35]);
    near('HI equilibrium: Qc = Kc = 46.4', hi.Qc, 46.4, 0.2);
    ok('HI equilibrium: forward rate = reverse rate', hi.at_equilibrium && Math.abs(hi.forward_rate - hi.reverse_rate) < 1e-3);
    ok('HI start: forward faster, Qc < Kc', ek({ reaction: 'hi', at: 0.3 }).Qc < 46.4 && ek({ reaction: 'hi', at: 0.3 }).forward_rate > ek({ reaction: 'hi', at: 0.3 }).reverse_rate);
    ok('HI from products: reverse faster at first', ek({ reaction: 'hi', from: 'products', at: 0.3 }).reverse_rate > ek({ reaction: 'hi', from: 'products', at: 0.3 }).forward_rate);
    const g = ek({ reaction: 'generic' });
    near('Fig 6.2: Kc = 4 → [C][D]/[A][B] = 4', g.equilibrium.C * g.equilibrium.D / (g.equilibrium.A * g.equilibrium.B), 4, 0.05);
    const h = ek({ reaction: 'haber' }).equilibrium;
    ok('Fig 6.4: H₂ > N₂ > NH₃ at equilibrium, as drawn', h['H₂'] > h['N₂'] && h['N₂'] > h['NH₃'] && h['NH₃'] > 0);
    near('Fig 6.4: N used up 1 : 3 (ΔH₂ = 3 ΔN₂)', (1 - h['H₂']) / (0.5 - h['N₂']), 3, 0.05);
    const before = ek({ reaction: 'hi_add', at: 1.4 }).concentrations, just = ek({ reaction: 'hi_add', at: 1.52 }).concentrations, after = ek({ reaction: 'hi_add' });
    ok('Fig 6.8: H₂ jumps at t₁', just['H₂'] > before['H₂'] + 0.7);
    ok('Fig 6.8: then H₂ falls but stays above its old value; I₂ falls; HI rises', after.equilibrium['H₂'] < just['H₂'] && after.equilibrium['H₂'] > before['H₂'] && after.equilibrium['I₂'] < before['I₂'] && after.equilibrium['HI'] > before['HI']);
    near('Fig 6.8: Kc unchanged (46.4)', after.Qc, 46.4, 0.3);
    ['generic', 'haber', 'hi', 'hi_add'].forEach(r => frames('eq_kinetics', { reaction: r }, r === 'hi_add' ? 7 : 6, `kinetics ${r}`, 0.5));
    ['reactants', 'products', 'both'].forEach(fr => frames('eq_kinetics', { reaction: 'hi', from: fr }, 6, `kinetics hi ${fr}`, 0.5));
    eq('Fig 6.5 chips', act('eq_kinetics', { reaction: 'hi', at: 0 }, 'from:products').from, 'products');
    // Fig 6.3: the transfers become equal, the levels unequal
    const w = F.compute('water_transfer', { at: 16 });
    ok('Fig 6.3: transfers equal at the end', w.steady, JSON.stringify(w));
    ok('Fig 6.3: levels unequal (different bores)', Math.abs(w.cylinder1_mL - w.cylinder2_mL) > 5);
    near('Fig 6.3: water conserved (50 mL)', w.cylinder1_mL + w.cylinder2_mL, 50, 0.15);
    near('Fig 6.3: a₁h₁ = a₂h₂ at equilibrium (5 mm vs 4 mm)', w.equilibrium_2_mL / w.equilibrium_1_mL, 1.53, 0.08);
    frames('water_transfer', {}, 16, 'water', 0.5);
    // Figs 6.6, 6.7
    const kc = lg => F.compute('kc_extent', { log_k: lg });
    ok('Fig 6.6: Kc < 10⁻³ hardly proceeds, > 10³ near completion', /hardly/.test(kc(-4).extent) && /completion/.test(kc(4).extent) && /both/i.test(kc(0).extent));
    near('Fig 6.6: Kc = 1 → half converted', kc(0).product_fraction, 0.5, 1e-9);
    const d0 = F.compute('kc_extent', { view: 'direction', at: 0 });
    near('Fig 6.7: book problem Qc = 0.40² / (0.10 × 0.20) = 8.0', d0.Qc, 8.0, 1e-6);
    ok('Fig 6.7: Qc < Kc goes forward', /forward/.test(d0.direction));
    const d1 = F.compute('kc_extent', { view: 'direction', at: 5 });
    near('Fig 6.7 Play: Qc reaches 57.0', d1.Qc, 57, 0.1);
    ok('Fig 6.7 Play: H₂ and I₂ fall by the same amount, HI rises by twice it', Math.abs((0.10 - d1.now[0]) - (0.20 - d1.now[1])) < 0.002 && Math.abs((d1.now[2] - 0.40) - 2 * (0.10 - d1.now[0])) < 0.003);
    ok('Fig 6.7: too much HI goes backward', /reverse/.test(F.compute('kc_extent', { view: 'direction', case: 'more' }).direction));
    near('Fig 6.7: Qc = Kc case is already at equilibrium', F.compute('kc_extent', { view: 'direction', case: 'equal', at: 0 }).Qc, 57, 0.1);
    frames('kc_extent', { view: 'direction' }, 5, 'kc dir', 0.5);
    for (let lg = -8; lg <= 8; lg += 1) clean(`kc scale ${lg}`, F.render('kc_extent', { log_k: lg }, { id: 'chk' }));
    // Fig 6.9: ΔH = −57.2 kJ mol⁻¹; Kp(298) from ΔG° ≈ −4.73 kJ; colder → less NO₂
    const n2 = T => F.compute('no2_temperature', { T });
    near('Fig 6.9: Kp at 298 K ≈ 6.7 bar⁻¹', n2(298).Kp_per_bar, 6.73, 0.1);
    ok('Fig 6.9: NO₂ fraction 270 K < 298 K < 363 K', n2(270).p_NO2_bar < n2(298).p_NO2_bar && n2(298).p_NO2_bar < n2(363).p_NO2_bar);
    ok('Fig 6.9: mostly N₂O₄ at 270 K, mostly NO₂ at 363 K', n2(270).p_N2O4_bar > 0.8 && n2(363).p_NO2_bar > 0.8);
    near('Fig 6.9: van \'t Hoff slope gives ΔH = −57.2 kJ', -8.314 * (Math.log(n2(300).Kp_per_bar) - Math.log(n2(280).Kp_per_bar)) / (1 / 300 - 1 / 280) / 1000, -57.2, 0.6);
    for (let T = 250; T <= 380; T += 10) clean(`no2 ${T}`, F.render('no2_temperature', { T }, { id: 'chk' }));
    eq('Fig 6.9 tap a bath', act('no2_temperature', { T: 298 }, 'T:363').T, 363);
    // Fig 6.10
    frames('hydration', {}, 9, 'hydration', 0.5);
    eq('Fig 6.10: six ions freed by the end', F.compute('hydration', { at: 9 }).ions_hydrated, 6);
    ok('Fig 6.10: water drawn round the ions', parts(F.render('hydration', { at: 5 }, { id: 'chk' })).includes('na') && parts(F.render('hydration', { at: 5 }, { id: 'chk' })).includes('cl'));
    // p 23, 24: Brönsted pairs
    const pt = F.compute('proton_transfer', { reaction: 'hcl' }), pn = F.compute('proton_transfer', { reaction: 'nh3' });
    eq('HCl + H₂O: acid, base, conjugate acid, conjugate base', pt.roles, ['acid', 'base', 'conjugate acid', 'conjugate base']);
    eq('NH₃ + H₂O: water is the acid', [pn.roles[0], pn.roles[1], pn.proton_from], ['base', 'acid', 'H₂O(l)']);
    ['hcl', 'nh3'].forEach(r => frames('proton_transfer', { reaction: r }, 6, `proton ${r}`, 0.5));
    clean('H₉O₄⁺', F.render('proton_transfer', { reaction: 'h9o4' }, { id: 'chk' }));
    ok('book equation brackets drawn', ['adds', 'loses'].every(k => parts(F.render('proton_transfer', { reaction: 'hcl' }, { id: 'chk' })).includes(k)));
    // Fig 6.11
    near('pH 2.2: [H⁺] = 6.3 × 10⁻³', F.compute('ph_paper', { pH: 2.2 }).H_mol_per_L, 6.3e-3, 1e-4);
    eq('pH + pOH = 14; 7 is neutral', [F.compute('ph_paper', { pH: 9 }).pOH, F.compute('ph_paper', { pH: 7 }).nature], [5, 'neutral']);
    for (let v = 0; v <= 14; v += 0.5) clean(`ph ${v}`, F.render('ph_paper', { pH: v }, { id: 'chk' }));
    eq('pH chips: lemon juice 2.2 (the book\'s table)', act('ph_paper', { pH: 7 }, 'ph:2.2').pH, 2.2);
    // portraits
    ['faraday', 'arrhenius'].forEach(k => ok(`portrait ${k}`, /data\/portraits\//.test(F.render('portrait', { person: k }, { id: 'chk' }))));
}

/* ---- Ch 7 */
{
    ['cl2', 'o2', 's'].forEach(r => frames('redox_transfer', { reaction: r }, 6, `electron ${r}`, 0.5));
    ok('p 3: each equation has its loss and gain brackets', ['loss', 'gain', 'loss-2', 'gain-3'].every(k => parts(F.render('redox_transfer', {}, { id: 'chk' })).includes(k)));
    const md = (pair, at) => F.compute('metal_displacement', { pair, at });
    eq('E°: Zn in Cu²⁺ 1.10 V, Cu in Ag⁺ 0.46 V, Cu in Zn²⁺ −1.10 V', ['zn_cu', 'cu_ag', 'cu_zn'].map(k => md(k, 8).E_cell_V), [1.1, 0.46, -1.1]);
    ok('Fig 7.1: the blue fades as Cu²⁺ is used', md('zn_cu', 0.2).blue > md('zn_cu', 4).blue && md('zn_cu', 8).blue < 0.1);
    ok('Fig 7.2: the blue appears as Cu²⁺ forms', md('cu_ag', 0.2).blue < md('cu_ag', 4).blue);
    ok('Cu in Zn²⁺: no reaction at all', !md('cu_zn', 8).reacts && md('cu_zn', 8).extent === 0);
    ['zn_cu', 'cu_ag', 'cu_zn'].forEach(k => { frames('metal_displacement', { pair: k }, 8, `displace ${k}`, 0.5); clean(`displace ${k} book`, F.render('metal_displacement', { pair: k }, { id: 'chk' })); });
    const dc = p => F.compute('daniell_cell', p);
    ok('Fig 7.3: switch open, nothing flows', !dc({}).closed && dc({}).electron_flow.startsWith('none'));
    near('Fig 7.3: E° = 1.10 V at the start', dc({ closed: true }).E_cell_V, 1.10, 1e-9);
    ok('Fig 7.3 Play: closes at 1 s, then E falls (Nernst)', dc({ at: 0.5 }).closed === false && dc({ at: 2 }).closed && dc({ at: 10 }).E_cell_V < dc({ at: 2 }).E_cell_V && dc({ at: 10 }).E_cell_V > 1.05);
    near('Fig 7.3: [Zn²⁺] + [Cu²⁺] stays 2 M', dc({ at: 7 }).Zn2_M + dc({ at: 7 }).Cu2_M, 2, 1e-3);
    eq('Fig 7.3: tap the switch', act('daniell_cell', {}, 'switch').closed, true);
    frames('daniell_cell', {}, 10, 'daniell', 0.5);
    ok('Fig 7.3: electrons and current drawn when closed', ['electrons', 'current', 'salt_bridge', 'anode', 'cathode'].every(k => parts(F.render('daniell_cell', { closed: true }, { id: 'chk' })).includes(k)));
    const ox = k => F.compute('oxidation_states', { species: k });
    eq('C₃O₂: C +2, 0, +2 (average 4/3)', [ox('C3O2').numbers, ox('C3O2').average], [[2, 0, 2], 1.333]);
    eq('Br₃O₈: Br +6, +4, +6 (average 16/3)', [ox('Br3O8').numbers, ox('Br3O8').average], [[6, 4, 6], 5.333]);
    eq('S₄O₆²⁻: S +5, 0, 0, +5 (average 5/2)', [ox('S4O6').numbers, ox('S4O6').average], [[5, 0, 0, 5], 2.5]);
    ['C3O2', 'Br3O8', 'S4O6'].forEach(k => ok(`${k}: oxidation numbers add up to the charge`, ox(k).total === ox(k).charge));
    ['C3O2', 'Br3O8', 'S4O6'].forEach(k => [undefined, 0, 1, 2, 3].forEach(sel => clean(`ox ${k} ${sel}`, F.render('oxidation_states', { species: k, selected: sel, chips: true }, { id: 'chk' }))));
    clean('ox all', F.render('oxidation_states', { all: true }, { id: 'chk' }));
}

/* ---- the banks: every figure and its explore version draws and validates */
[['Ch 6', '6eaad21a-376c-4b2e-a1ff-a59829d25aa2', 16], ['Ch 7', '8ccab7ab-5797-40a8-bd10-8f510c3ee743', 5]].forEach(([ch, id, n]) => {
    const bank = require(N(`data/figures/${id}.json`));
    eq(`${ch} bank holds the ${n} book figures`, bank.figures.filter(f => f.origin === 'textbook').length, n);
    bank.figures.forEach(f => {
        [['book', f.tool, f.params], ['explore', f.explore && (f.explore.tool || f.tool), f.explore && f.explore.params]].forEach(([k, tool, p]) => {
            if (!p) return;
            const e = F.validate(tool, p);
            ok(`${f.id} ${k} validates`, !e.length, e.join('; '));
            if (!e.length) clean(`${f.id} ${k}`, F.render(tool, p, { id: 'chk' }));
        });
        if (f.tool !== 'portrait' && f.book_ref !== 'Unnumbered diagram p23: hydrated proton') ok(`${f.id} has a why`, !!(f.explore && f.explore.why && f.explore.why.length > 80));
    });
});

console.log(`Chem 11 Ch 6–7 tools: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
