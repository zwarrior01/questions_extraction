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

console.log(`physics tools (Chem 11 Ch 2): ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  ✗', f));
process.exit(fails.length ? 1 : 0);
