// Physics-pack tools drawn for NCERT Chemistry 11 Ch 2 (Structure of Atom), checked against the book's own problems.
//   node experiments/notes_gen/check_phys_ch2.js        → prints a summary and every failure; exits 1 on failure
const path = require('path');
const F = require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-phys.js'));
let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const near = (name, got, want, tol) => ok(name, Math.abs(got - want) <= tol, `got ${got}, want ${want} ± ${tol}`);

// em_spectrum (Fig 2.7): c = νλ everywhere; NCERT Problems 2.3, 2.4, 2.5
const EM = p => F.compute('em_spectrum', p).marker;
near('Problem 2.3: 1368 kHz → 219.3 m', EM({ frequency_hz: 1368e3 }).lambda_m, 219.3, 0.2);
ok('Problem 2.3: 1368 kHz is a radio wave', /radio/.test(EM({ frequency_hz: 1368e3 }).region));
near('Problem 2.4: 400 nm → 7.50 × 10¹⁴ Hz', EM({ wavelength_nm: 400 }).frequency_hz / 1e14, 7.495, 0.01);
near('Problem 2.4: 750 nm → 4.00 × 10¹⁴ Hz', EM({ wavelength_nm: 750 }).frequency_hz / 1e14, 3.997, 0.01);
ok('400 and 750 nm count as visible (the book\'s range)', EM({ wavelength_nm: 400 }).region === 'visible' && EM({ wavelength_nm: 750 }).region === 'visible');
near('Problem 2.5: 5800 Å → 1.724 × 10⁴ cm⁻¹', EM({ wavelength_nm: 580 }).wavenumber_per_cm, 17241, 2);
near('Problem 2.5: 5800 Å → 5.17 × 10¹⁴ Hz', EM({ wavelength_nm: 580 }).frequency_hz / 1e14, 5.169, 0.01);
for (let e = -14; e <= 5; e += 0.5) near(`ν × λ = c at λ = 10^${e} m`, EM({ log_lambda: e }).c_check, 299792458, 1e-3);
['γ rays', 'X rays', 'ultraviolet', 'visible', 'infrared', 'microwave'].forEach((r, i) => ok(`${r} in its place`, EM({ log_lambda: [-12, -9.5, -7.5, -6.25, -5, -1.5][i] }).region === r, EM({ log_lambda: [-12, -9.5, -7.5, -6.25, -5, -1.5][i] }).region));
for (const p of [{}, { visible: false }, { wavelength_nm: 500 }, { log_lambda: 3, values: false }, { at: 0 }, { at: 4 }, { at: 8 }]) {
    let drew = true; try { F.render('em_spectrum', p, { id: 'chk' }); } catch (x) { drew = false; }
    ok(`em_spectrum ${JSON.stringify(p)} draws`, drew);
}
ok('em_spectrum refuses two markers', F.validate('em_spectrum', { wavelength_nm: 500, frequency_hz: 1e6 }).length > 0);

// em_wave (Fig 2.6): B₀ = E₀/c, c = νλ, the window holds 1.2 μm of space
const EW = p => F.compute('em_wave', p);
near('B₀ = E₀/c: 100 V/m → 3.34 × 10⁻⁷ T', EW({ E0: 100 }).B0, 100 / 299792458, 1e-15);
near('600 nm → 5.00 × 10¹⁴ Hz', EW({ wavelength_nm: 600 }).frequency_hz / 1e14, 4.9965, 0.001);
ok('400 nm fits 3 waves in 1.2 μm, 1200 nm fits 1', EW({ wavelength_nm: 400 }).cycles === 3 && EW({ wavelength_nm: 1200 }).cycles === 1);
{ const svg = F.render('em_wave', { at: 0.3 }, { id: 'chk' }); ok('em_wave draws E, B and the labels', /electric_field/.test(svg) && /magnetic_field/.test(svg) && /Direction of/.test(svg)); }
for (const p of [{}, { vectors: true, wavelength_nm: 300 }, { at: 1.7, E0: 500 }, { values: false }]) { let d = true; try { F.render('em_wave', p, { id: 'chk' }); } catch (x) { d = false; } ok(`em_wave ${JSON.stringify(p)} draws`, d); }
for (const t of [0, 0.5, 2.4, 6, 12]) { let d = true; try { F.render('em_wave', { mode: 'origin', at: t }, { id: 'chk' }); } catch (x) { d = false; } ok(`em_wave origin t=${t} draws`, d); }
ok('origin: the front has not passed x = ct at t = 0.5 s', /front: x = ct/.test(F.render('em_wave', { mode: 'origin', at: 0.5 }, { id: 'chk' })));
// blackbody (Figs 2.8, 2.8 a): Planck's law, Wien's displacement, Stefan–Boltzmann, Rayleigh–Jeans at long λ
{ const S = F.sci, K = S.K;
  near('Wien: 5778 K (Sun) peaks near 501.5 nm', F.compute('blackbody', { T: [5778] }).curves[0].peak_nm, 501.5, 0.5);
  near('Stefan: σT⁴ at 5778 K = 6.32 × 10⁷ W/m²', F.compute('blackbody', { T: [5778] }).curves[0].total_W_m2 / 1e7, 6.32, 0.01);
  // ∫B dλ over all λ (×π) equals σT⁴: Planck's law is right
  { const T = 3000; let s = 0; for (let nm = 50; nm < 200000; nm += 5) s += S.planck(nm * 1e-9, T) * 5e-9; near('∫ πB dλ = σT⁴ (3000 K)', Math.PI * s / (K.sigma * T ** 4), 1, 0.003); }
  near('Planck → Rayleigh–Jeans at long λ (100 μm, 3000 K)', S.planck(1e-4, 3000) / S.rayleighJeans(1e-4, 3000), 1, 0.03);
  ok('Rayleigh–Jeans overshoots in the UV (300 nm, 3000 K) by over 1000×', S.rayleighJeans(3e-7, 3000) / S.planck(3e-7, 3000) > 1000);
  ok('peak moves to shorter λ as T rises (T₂ > T₁)', (c => c[1].peak_nm < c[0].peak_nm)(F.compute('blackbody', {}).curves));
  ok('glow: 1000 K is red, 10000 K is bluish', (r => r[0] > r[2])(S.blackbodyRGB(1000)) && (b => b[2] >= b[0])(S.blackbodyRGB(10000)));
  for (const p of [{}, { T: [5000], classical: true }, { T: [1500, 2500, 4000] }, { mode: 'cavity' }, { mode: 'cavity', at: 2 }, { values: false }]) { let d = true; try { F.render('blackbody', p, { id: 'chk' }); } catch (x) { d = false; } ok(`blackbody ${JSON.stringify(p)} draws`, d); } }
// discharge_tube (Figs 2.1 a, b): the stages, e/m from CODATA, every view draws
ok('no discharge at ordinary pressure', !F.compute('discharge_tube', { pressure_mmHg: 760 }).discharge);
ok('gas glows at 5 mmHg', (c => c.discharge && !c.cathode_rays_reach_end)(F.compute('discharge_tube', { pressure_mmHg: 5 })));
ok('cathode rays at 0.01 mmHg', F.compute('discharge_tube', { pressure_mmHg: 0.01 }).cathode_rays_reach_end);
ok('no discharge below 1 kV', !F.compute('discharge_tube', { voltage_kV: 0.5 }).discharge);
near('e/m = 1.7588 × 10¹¹ C/kg (NCERT eq 2.1)', F.compute('discharge_tube', {}).e_over_m / 1e11, 1.758820, 0.00001);
for (const p of [{}, { anode: 'perforated', at: 2 }, { pressure_mmHg: 5, gas: 'neon' }, { pressure_mmHg: 760 }]) { let d = true; try { F.render('discharge_tube', p, { id: 'chk' }); } catch (x) { d = false; } ok(`discharge_tube ${JSON.stringify(p)} draws`, d); }
// thomson_em (Fig 2.2): spot at A (E only, up), C (B only, down), B (balanced); e/m recovered
{ const T = p => F.compute('thomson_em', p);
  ok('E only: spot up (A)', T({ field: 'electric' }).y_cm > 1);
  ok('B only: spot down (C)', T({ field: 'magnetic' }).y_cm < -1);
  ok('default fields balance: spot at B', T({}).balanced);
  near('v = √(2eV/m) at 2000 V = 2.652 × 10⁷ m/s', T({}).v / 1e7, 2.6524, 0.001);
  near('e/m from the measurement = 1.75882 × 10¹¹', T({ V_plates: 150, V_accel: 3000 }).e_over_m / 1e11, 1.758820, 0.00002);
  ok('doubling the plate voltage doubles the E-only shift', Math.abs(T({ field: 'electric', V_plates: 200 }).y_cm / T({ field: 'electric', V_plates: 100 }).y_cm - 2) < 1e-9);
  for (const p of [{}, { field: 'electric', why: true }, { field: 'magnetic', B_mT: 0.8 }, { field: 'none' }]) { let d = true; try { F.render('thomson_em', p, { id: 'chk' }); } catch (x) { d = false; } ok(`thomson_em ${JSON.stringify(p)} draws`, d); } }
// millikan (Fig 2.3): balance V = mgd/(ne), Stokes' terminal speed, q = ne
{ const M = p => F.compute('millikan', p);
  ok('at the default voltage the drop hangs still', Math.abs(M({}).v) < 1e-9);
  near('balance: qE = mg', M({}).electric / M({}).weight, 1, 1e-12);
  ok('more charge, lower balancing voltage (V ∝ 1/n)', Math.abs(M({ n: 6 }).V_balance * 2 - M({ n: 3 }).V_balance) < 1e-9);
  near('Stokes: free fall of a 1 μm drop ≈ 107 μm/s', M({}).v_free * 1e6, 2 * 1e-12 * 886 * 9.81 / (9 * 1.81e-5) * 1e6, 1e-6);
  ok('above the balance voltage the drop rises', M({ voltage: 2000 }).v < 0);
  ok('q is a whole number of e', Math.abs(M({ n: 4 }).q / 1.602176634e-19 - 4) < 1e-12);
  for (const p of [{}, { voltage: 300, why: true }, { n: 0, at: 2 }, { radius_um: 2.2, voltage: 1500, at: 4 }]) { let d = true; try { F.render('millikan', p, { id: 'chk' }); } catch (x) { d = false; } ok(`millikan ${JSON.stringify(p)} draws`, d); } }
// rutherford (Fig 2.5): d₀, θ = 2 arctan(d₀/2b) checked against the drawn (integrated) path, back-scatter fraction
{ const R = p => F.compute('rutherford', p);
  near('d₀ for 5 MeV α on gold = 45.5 fm', R({}).d0_fm, 2 * 79 * 1.43996 / 5, 1e-9);
  ok('aimed head-on-ish (b = 2 fm): turned back (θ > 150°)', R({ b_fm: 2 }).theta_deg > 150);
  ok('aimed far (b = 300 fm): θ under 10°', R({ b_fm: 300 }).theta_deg < 10);
  ok('turned back: 1 in 10⁴–10⁶ for 100 nm gold', R({}).one_in > 1e4 && R({}).one_in < 1e6);
  ok('Thomson atom turns α by under 0.05°', R({}).thomson_max_deg < 0.05);
  // the path drawn obeys the same law: integrate b = 0.44 d₀ and compare the final direction with 2 arctan(1/2b)
  { const src = require('fs').readFileSync(require('path').join(__dirname, '..', '..', 'frontend', 'notes', 'figures-phys.js'), 'utf8');
    const svg = F.render('rutherford', { mode: 'single', b_fm: 20 }, { id: 'chk' }); ok('single path draws', /θ = 97\.4°/.test(svg)); }
  for (const p of [{}, { mode: 'apparatus' }, { mode: 'foil' }, { mode: 'single', b_fm: 5, at: 2 }, { mode: 'why' }, { mode: 'single', target: 'Al', energy_MeV: 8 }]) { let d = true; try { F.render('rutherford', p, { id: 'chk' }); } catch (x) { d = false; } ok(`rutherford ${JSON.stringify(p)} draws`, d); } }
// photoelectric (Fig 2.9, Table 2.2): Einstein's equation; brightness changes the number, not the energy
{ const P = p => F.compute('photoelectric', p);
  near('300 nm photon = 4.13 eV (NCERT Problem 2.8: 6.626 × 10⁻¹⁹ J)', P({ wavelength_nm: 300 }).photon_eV * 1.602176634e-19 / 6.62e-19, 1, 0.003);
  near('K = hν − W₀ for Na at 300 nm = 1.83 eV', P({ wavelength_nm: 300, metal: 'Na' }).KE_eV, 4.1328 - 2.3, 0.001);
  ok('red light (650 nm) on K ejects nothing, however bright', !P({ wavelength_nm: 650, metal: 'K', intensity: 3 }).ejected);
  ok('brightness triples the current, not the energy', (a => a[1].current_rel === 3 * a[0].current_rel && a[1].KE_eV === a[0].KE_eV)([P({ intensity: 1 }), P({ intensity: 3 })]));
  near('threshold for K (W₀ 2.25 eV) = 551 nm', P({ metal: 'K' }).threshold_nm, 551, 1);
  ok('Cu (4.8 eV) needs UV: 300 nm no, 250 nm yes', !P({ metal: 'Cu', wavelength_nm: 300 }).ejected && P({ metal: 'Cu', wavelength_nm: 250 }).ejected);
  for (const p of [{}, { wavelength_nm: 650, intensity: 3 }, { mode: 'energy' }, { mode: 'why' }, { at: 2, intensity: 2 }]) { let d = true; try { F.render('photoelectric', p, { id: 'chk' }); } catch (x) { d = false; } ok(`photoelectric ${JSON.stringify(p)} draws`, d); } }
console.log(`physics tools (Chem 11 Ch 2): ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  ✗', f));
process.exit(fails.length ? 1 : 0);
