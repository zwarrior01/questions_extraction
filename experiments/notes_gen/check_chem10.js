// Figure tools for NCERT Science Class 10, Chemistry Chapters 1–3, checked against the book.
//   node experiments/notes_gen/check_chem10.js      → prints a summary and every failure; exits 1 on failure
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
const has = (svg, re) => re.test(svg.replace(/<[^>]+>/g, ' '));

/* ---- every scene, every variant, every frame */
const SC = F.families.lab_experiment.params.scene.enum;
eq('26 experiment scenes', SC.length, 26);
const VAR = { conduct: ['liquid', ['hcl', 'h2so4', 'glucose', 'alcohol']], hcl_dry: ['litmus', ['dry', 'moist']], heat_conduct: ['metal', ['al', 'cu']], circuit: ['sample', ['iron', 'copper', 'aluminium', 'sulphur', 'graphite', 'wood']], salt_heat: ['salt', ['NaCl', 'LiCl', 'CaCl2', 'CaO', 'MgCl2']], salt_conduct: ['state', ['solution', 'solid', 'water']] };
SC.forEach(s => {
    const end = F.families.lab_experiment.animate.end({ scene: s, at: 0 });
    ok(`${s}: plays (end > 0)`, end > 0);
    const vs = VAR[s] ? VAR[s][1].map(v => ({ [VAR[s][0]]: v })) : [{}];
    vs.forEach(v => { clean(`${s} book ${JSON.stringify(v)}`, F.render('lab_experiment', Object.assign({ scene: s }, v), { id: 'chk' }));
        for (let t = 0; t <= end + 0.5; t += 0.5) clean(`${s} ${JSON.stringify(v)} t=${t}`, F.render('lab_experiment', Object.assign({ scene: s, at: t, chips: true }, v), { id: 'chk' })); });
    const f = F.compute('lab_experiment', { scene: s, at: end });
    ok(`${s}: a final step and a reaction type`, !!f.step && !!f.kind);
});

/* ---- the book's chemistry */
const eqOf = s => F.compute('lab_experiment', { scene: s }).equation.join(' | ');
[['mg_burn', /2Mg\(s\) \+ O₂\(g\) → 2MgO\(s\)/], ['zn_acid', /Zn\(s\) \+ H₂SO₄\(aq\) → ZnSO₄\(aq\) \+ H₂\(g\)/], ['cao_water', /CaO\(s\) \+ H₂O\(l\) → Ca\(OH\)₂\(aq\) \+ heat/],
 ['feso4_heat', /2FeSO₄\(s\) → Fe₂O₃\(s\) \+ SO₂\(g\) \+ SO₃\(g\)/], ['pbno3_heat', /2Pb\(NO₃\)₂\(s\) → 2PbO\(s\) \+ 4NO₂\(g\) \+ O₂\(g\)/], ['electrolysis', /2H₂O\(l\) → 2H₂\(g\) \+ O₂\(g\)/],
 ['agcl_sun', /2AgCl\(s\) → 2Ag\(s\) \+ Cl₂\(g\)/], ['fe_cuso4', /Fe\(s\) \+ CuSO₄\(aq\) → FeSO₄\(aq\) \+ Cu\(s\)/], ['bacl2', /Na₂SO₄\(aq\) \+ BaCl₂\(aq\) → BaSO₄\(s\) \+ 2NaCl\(aq\)/],
 ['cu_heat', /2Cu \+ O₂ → 2CuO.*CuO \+ H₂ → Cu \+ H₂O/], ['co2_test', /Na₂CO₃\(s\) \+ 2HCl\(aq\) → 2NaCl\(aq\) \+ H₂O\(l\) \+ CO₂\(g\).*CaCO₃/], ['chlor_alkali', /2NaCl\(aq\) \+ 2H₂O\(l\) → 2NaOH\(aq\) \+ Cl₂\(g\) \+ H₂\(g\)/],
 ['cuso4_water', /CuSO₄·5H₂O/], ['extinguisher', /2NaHCO₃\(aq\) \+ H₂SO₄\(aq\) → Na₂SO₄\(aq\) \+ 2H₂O\(l\) \+ 2CO₂\(g\)/], ['steam', /3Fe\(s\) \+ 4H₂O\(g\) → Fe₃O₄\(s\) \+ 4H₂\(g\)/],
 ['thermit', /Fe₂O₃\(s\) \+ 2Al\(s\) → 2Fe\(l\) \+ Al₂O₃\(s\) \+ heat/], ['refining', /Cu\(s\) → Cu²⁺\(aq\) \+ 2e⁻.*Cu²⁺\(aq\) \+ 2e⁻ → Cu\(s\)/]].forEach(([s, re]) => ok(`${s}: the book's equation`, re.test(eqOf(s)), eqOf(s)));
// reaction types as the book classifies them
[['mg_burn', /combination/], ['cao_water', /exothermic/], ['feso4_heat', /thermal/], ['electrolysis', /electrolytic/], ['agcl_sun', /photolytic/], ['fe_cuso4', /displacement/], ['bacl2', /double displacement/], ['cu_heat', /oxidation.*reduction/]]
    .forEach(([s, re]) => ok(`${s}: type`, re.test(F.compute('lab_experiment', { scene: s }).kind)));
// atoms balance in each single-line equation (counts by element on both sides)
const count = side => { const c = {}; side.split(' + ').forEach(term => { const m = term.trim().match(/^(\d*)(.+?)(\((s|l|g|aq)\))?$/); if (!m) return; const k = +(m[1] || 1); let f = m[2].replace(/·(\d*)H₂O/, (x, n) => `(H₂O)${n || 1}`); const sub = s => s.replace(/[₀-₉]/g, d => '₀₁₂₃₄₅₆₇₈₉'.indexOf(d)); f = sub(f).replace(/[⁺⁻²³]/g, '');
    const parse = (s, mult) => { const re = /([A-Z][a-z]?|\()(\d*)/g; let i = 0; while (i < s.length) { if (s[i] === '(') { let d = 1, j = i + 1; while (d) { if (s[j] === '(') d++; if (s[j] === ')') d--; j++; } const inner = s.slice(i + 1, j - 1); const nm = s.slice(j).match(/^\d*/)[0]; parse(inner, mult * (+nm || 1)); i = j + nm.length; } else { const m2 = s.slice(i).match(/^([A-Z][a-z]?)(\d*)/); if (!m2) { i++; continue; } c[m2[1]] = (c[m2[1]] || 0) + mult * (+m2[2] || 1); i += m2[0].length; } } };
    parse(f, k); }); return c; };
['mg_burn', 'zn_acid', 'feso4_heat', 'pbno3_heat', 'electrolysis', 'agcl_sun', 'fe_cuso4', 'bacl2', 'chlor_alkali', 'extinguisher', 'steam', 'thermit'].forEach(s => {
    const e = F.compute('lab_experiment', { scene: s }).equation.find(x => x.includes('→') && !x.includes('·')).replace(/\s+\(.*?\)\s*$/, '').replace(/ \+ heat/, '');
    const [l, r] = e.split('→').map(x => x.trim());
    eq(`${s}: atoms balance (${e})`, JSON.stringify(Object.entries(count(l)).sort()), JSON.stringify(Object.entries(count(r)).sort()));
});
// what the scenes show
ok('electrolysis: hydrogen tube twice the oxygen', has(F.render('lab_experiment', { scene: 'electrolysis', at: 8 }, { id: 'chk' }), /2 : 1/));
ok('conduct: bulb glows only for acids', /rgba\(253,224,71,\.45\)/.test(F.render('lab_experiment', { scene: 'conduct', liquid: 'hcl', at: 3 }, { id: 'chk' })) && !/rgba\(253,224,71,\.45\)/.test(F.render('lab_experiment', { scene: 'conduct', liquid: 'glucose', at: 3 }, { id: 'chk' })));
ok('circuit: graphite conducts, sulphur does not', /rgba\(253,224,71,\.45\)/.test(F.render('lab_experiment', { scene: 'circuit', sample: 'graphite', at: 3 }, { id: 'chk' })) && !/rgba\(253,224,71,\.45\)/.test(F.render('lab_experiment', { scene: 'circuit', sample: 'sulphur', at: 3 }, { id: 'chk' })));
ok('salt_conduct: only the solution lights the bulb', /rgba\(253,224,71,\.45\)/.test(F.render('lab_experiment', { scene: 'salt_conduct', at: 3 }, { id: 'chk' })) && !/rgba\(253,224,71,\.45\)/.test(F.render('lab_experiment', { scene: 'salt_conduct', state: 'solid', at: 3 }, { id: 'chk' })));
ok('hcl_dry: dry litmus stays blue, moist turns red', /fill:#3B82F6;stroke:#1E3A8A/.test(F.render('lab_experiment', { scene: 'hcl_dry', litmus: 'dry', at: 7 }, { id: 'chk' })) && /fill:rgb\(220,38,38\);stroke:#1E3A8A/.test(F.render('lab_experiment', { scene: 'hcl_dry', litmus: 'moist', at: 7 }, { id: 'chk' })));
ok('heat_conduct: the pin falls sooner with copper', has(F.render('lab_experiment', { scene: 'heat_conduct', metal: 'cu', at: 4.5 }, { id: 'chk' }), /the pin fell/) && !has(F.render('lab_experiment', { scene: 'heat_conduct', metal: 'al', at: 4.5 }, { id: 'chk' }), /the pin fell/));
ok('salt_heat: NaCl (1074 K) melts in the flame, CaO (2850 K) does not', has(F.render('lab_experiment', { scene: 'salt_heat', salt: 'NaCl', at: 8 }, { id: 'chk' }), /molten/) && !has(F.render('lab_experiment', { scene: 'salt_heat', salt: 'CaO', at: 8 }, { id: 'chk' }), /molten/));
ok('Table 3.4 melting points shown', has(F.render('lab_experiment', { scene: 'salt_heat', salt: 'MgCl2', at: 3 }, { id: 'chk' }), /981 K/));
eq('chips switch the variant', act('lab_experiment', { scene: 'conduct', chips: true }, 'liquid:glucose').liquid, 'glucose');
ok('chips only act on the scene\'s own choice', act('lab_experiment', { scene: 'conduct', chips: true }, 'metal:cu') === null);

/* ---- pH, metallurgy, hazard, ionic bonds */
const ph = v => F.compute('ph_scale', { pH: v });
eq('pH 7 neutral, 3 acidic, 10 basic', [ph(7).nature, ph(3).nature, ph(10).nature], ['neutral', 'acidic', 'basic']);
near('pH 3: [H⁺] = 10⁻³', ph(3).H_mol_per_L, 1e-3, 1e-9);
near('pH 3 has 10 000 times the H⁺ of water', ph(3).vs_water, 1e4, 1);
['ions', 'indicator'].forEach(v => { clean(`ph_scale ${v}`, F.render('ph_scale', { view: v }, { id: 'chk' })); for (let x = 0; x <= 14; x += 1) clean(`ph_scale ${v} ${x}`, F.render('ph_scale', { view: v, pH: x }, { id: 'chk' })); });
ok('Fig 2.7 has the book\'s substances', ['Gastric juice', 'Lemon juice', 'Milk of magnesia'].every(n => has(F.render('ph_scale', { view: 'indicator' }, { id: 'chk' }), new RegExp(n))));
eq('pH chip: lemon juice', act('ph_scale', { view: 'indicator', pH: 7 }, 'ph:2.2').pH, 2.2);
const met = m => F.compute('metallurgy', { metal: m }).method;
eq('Fig 3.9: K, Al electrolysis; Zn, Cu carbon; Ag, Au native', ['K', 'Al', 'Zn', 'Cu', 'Ag', 'Au'].map(met), ['electrolysis', 'electrolysis', 'carbon', 'carbon', 'native', 'native']);
eq('Fig 3.10: sulphide route roasts, carbonate route calcines', [F.compute('metallurgy', { view: 'flow', path: 'medium_sulphide' }).steps.includes('roasting'), F.compute('metallurgy', { view: 'flow', path: 'medium_carbonate' }).steps.includes('calcination')], [true, true]);
['series', 'flow'].forEach(v => clean(`metallurgy ${v}`, F.render('metallurgy', { view: v }, { id: 'chk' })));
['K', 'Fe', 'Au'].forEach(m => clean(`metallurgy ${m}`, F.render('metallurgy', { metal: m }, { id: 'chk' })));
Object.keys({ high: 1, medium_carbonate: 1, medium_sulphide: 1, low: 1 }).forEach(k => clean(`flow ${k}`, F.render('metallurgy', { view: 'flow', path: k }, { id: 'chk' })));
['surface', 'hand', undefined].forEach(k => clean(`hazard ${k}`, F.render('hazard_sign', { selected: k }, { id: 'chk' })));
['Na', 'Mg'].forEach(m => clean(`electron_transfer ${m}Cl`, F.render('electron_transfer', { metal: m, nonmetal: 'Cl', at: 4 }, { id: 'chk' })));

/* ---- the banks */
[['Ch 1', 'a577f55d-af2d-4765-b7cc-366ee56302b9', 11], ['Ch 2', 'cd323839-6c60-4489-81ef-da9a850fc375', 10], ['Ch 3', 'b4731dc6-8d18-4b73-ae58-8c4b83d1cf58', 13]].forEach(([ch, id, n]) => {
    const bank = require(N(`data/figures/${id}.json`));
    eq(`${ch} bank holds the ${n} book figures`, bank.figures.filter(f => f.origin === 'textbook').length, n);
    bank.figures.forEach(f => {
        ok(`${f.id} has a section`, !!f.section);
        [['book', f.tool, f.params], ['explore', f.explore && (f.explore.tool || f.tool), f.explore && f.explore.params]].forEach(([k, tool, p]) => {
            if (!p) return;
            const e = F.validate(tool, p);
            ok(`${f.id} ${k} validates`, !e.length, e.join('; '));
            if (!e.length) clean(`${f.id} ${k}`, F.render(tool, p, { id: 'chk' }));
        });
        ok(`${f.id} has a why`, !!(f.explore && f.explore.why && f.explore.why.length > 80));
    });
});

console.log(`Class 10 chemistry tools: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
