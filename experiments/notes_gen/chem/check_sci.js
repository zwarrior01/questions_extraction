// QXFigures.sci (frontend/notes/figures.js) checked against exact results and NIST values.
//   node experiments/notes_gen/chem/check_sci.js        → prints a summary and every failure; exits 1 on failure
// The expected numbers below are not computed by the code under test: normalisation integrals must be 1, node radii
// are the exact roots of the Laguerre polynomials, line wavelengths are NIST ASD (air, hydrogen).
const path = require('path');
const F = require(path.join(__dirname, '..', '..', '..', 'frontend', 'notes', 'figures.js'));
const { K, H, wavelengthRGB, airWavelength } = F.sci;

let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const near = (name, got, want, tol) => ok(name, Math.abs(got - want) <= tol, `got ${got}, want ${want} ± ${tol}`);

// 1. every radial function up to n = 7 is normalised: ∫ R² r² dr = 1 (Simpson, r in a0)
for (let n = 1; n <= 7; n++) for (let l = 0; l < n; l++) {
    const top = 6 * n * n + 30, N = 20000, h = top / N;
    let s = 0;
    for (let i = 0; i <= N; i++) { const r = i * h, f = Math.pow(H.R(n, l, r), 2) * r * r; s += f * (i === 0 || i === N ? 1 : i % 2 ? 4 : 2); }
    near(`∫R²r²dr = 1 for n=${n} l=${l}`, s * h / 3, 1, 1e-6);
}

// 2. real spherical harmonics: normalised and orthogonal over the sphere (Gauss-like grid in cos θ and φ)
const shapes = H.shapes, NT = 600, NP = 400;
const grid = [];
for (let i = 0; i < NT; i++) {
    const u = -1 + (i + 0.5) * 2 / NT, st = Math.sqrt(1 - u * u);
    for (let j = 0; j < NP; j++) { const p = (j + 0.5) * 2 * Math.PI / NP; grid.push([st * Math.cos(p), st * Math.sin(p), u]); }
}
const dOm = (2 / NT) * (2 * Math.PI / NP);
for (let a = 0; a < shapes.length; a++) for (let b = a; b < shapes.length; b++) {
    let s = 0;
    for (const [x, y, z] of grid) s += H.Y(shapes[a], x, y, z) * H.Y(shapes[b], x, y, z);
    near(`∫Y(${shapes[a]})Y(${shapes[b]})dΩ`, s * dOm, a === b ? 1 : 0, 2e-4);
}

// 3. radial nodes at the exact roots (a0): 2s at 2; 3s at (9 ∓ 3√3)/2; 3p at 6; 4d none; counts n − l − 1
near('2s node', H.radialNodes(2, 0)[0], 2, 1e-6);
near('3s first node', H.radialNodes(3, 0)[0], (9 - 3 * Math.sqrt(3)) / 2, 1e-6);
near('3s second node', H.radialNodes(3, 0)[1], (9 + 3 * Math.sqrt(3)) / 2, 1e-6);
near('3p node', H.radialNodes(3, 1)[0], 6, 1e-6);
for (let n = 1; n <= 7; n++) for (let l = 0; l < n; l++) ok(`${n}${'spdfghi'[l]} has ${n - l - 1} radial nodes`, H.radialNodes(n, l).length === n - l - 1);
near('He⁺ 2s node at 1 a0 (Z = 2)', H.radialNodes(2, 0, 2)[0], 1, 1e-6);

// 4. values at the nucleus: ψ1s(0) = 1/√(π a0³); in nm^(-3/2) about 46.4 (the book's schematic prints 160)
near('ψ1s(0) in a0^-3/2', H.psi('1s', 0, 0, 0), 1 / Math.sqrt(Math.PI), 1e-12);
near('ψ1s(0) in nm^-3/2', H.psi('1s', 0, 0, 0) * Math.pow(K.a0_nm, -1.5), 46.35, 0.01);
near('ψ2s(0) in nm^-3/2', H.psi('2s', 0, 0, 0) * Math.pow(K.a0_nm, -1.5), 16.39, 0.01);
ok('ψ2pz is zero in the xy plane', H.psi('2pz', 1.3, 0.7, 0) === 0);
ok('ψ2pz changes sign through the nucleus', H.psi('2pz', 0, 0, 1) > 0 && H.psi('2pz', 0, 0, -1) < 0);
ok('ψ3dz2 is negative in the xy plane', H.psi('3dz2', 2, 0, 0) < 0 && H.psi('3dz2', 0, 0, 2) > 0);

// 5. orbitals that cannot exist are refused
['2d', '1p', '3f', '4g', 'px', '2pw'].forEach(o => { let threw = false; try { H.parseOrbital(o); } catch (e) { threw = true; } ok(`refuses "${o}"`, threw); });
ok('reads 3dx2-y2', H.parseOrbital('3dx2-y2').l === 2 && H.parseOrbital('3dx²-y²').shape === 'dx2-y2');

// 6. energies and lines (NIST ASD hydrogen, air wavelengths above 200 nm, vacuum below)
near('E1 (eV)', H.energy(1).eV, -13.598, 0.001);
near('E1 matches NCERT 2.18 × 10⁻¹⁸ J', H.energy(1).J / -2.18e-18, 1, 0.001);
near('E2 (eV)', H.energy(2).eV, -3.3996, 0.001);
const lines = [[3, 2, 656.279], [4, 2, 486.135], [5, 2, 434.047], [6, 2, 410.175], [4, 3, 1875.10]];
lines.forEach(([a, b, nm]) => near(`H ${a}→${b} air λ (nm)`, H.transition(a, b).wavelength_air_nm, nm, 0.02));
near('Lyman α vacuum λ (nm)', H.transition(2, 1).wavelength_nm, 121.567, 0.002);
near('Lyman limit (nm)', 1e9 / K.RH, 91.176, 0.002);
near('He⁺ 3→2 ≈ ¼ of H Hα (Z², and a heavier nucleus)', H.transition(3, 2, 2).wavelength_nm / H.transition(3, 2).wavelength_nm, 0.25 * (1 + K.me / K.nucleus[2]) / (1 + K.me / K.mp), 1e-12);
near('He II 4→3 (NIST 468.57 nm, air)', H.transition(4, 3, 2).wavelength_air_nm, 468.57, 0.02);
near('He II Pickering 7→4 (NIST 541.15 nm, air)', H.transition(7, 4, 2).wavelength_air_nm, 541.15, 0.02);
near('He II 2→1 (NIST 30.378 nm)', H.transition(2, 1, 2).wavelength_nm, 30.378, 0.003);
near('Hα frequency (Hz) = c / 656.469 nm (NIST vacuum)', H.transition(3, 2).frequency_hz, 299792458 / 656.469e-9, 0.0002e14);
near('air correction at 656 nm', H.transition(3, 2).wavelength_nm - airWavelength(H.transition(3, 2).wavelength_nm), 0.181, 0.003);

// 7. colours: the right channel leads at each named colour; nothing outside 380–780 nm
const lead = nm => { const c = wavelengthRGB(nm); return 'RGB'[c.indexOf(Math.max(...c))]; };
[[650, 'R'], [700, 'R'], [530, 'G'], [550, 'G'], [460, 'B'], [440, 'B']].forEach(([nm, ch]) => ok(`${nm} nm leads with ${ch}`, lead(nm) === ch, wavelengthRGB(nm).map(v => v.toFixed(2)).join(',')));
{ const c = wavelengthRGB(580); ok('580 nm is yellow (R and G high, B low)', c[0] > 0.8 && c[1] > 0.7 && c[2] < 0.2, c.map(v => v.toFixed(2)).join(',')); }
{ const c = wavelengthRGB(410); ok('410 nm is violet (B and some R, little G)', c[2] > c[1] && c[0] > c[1], c.map(v => v.toFixed(2)).join(',')); }
ok('370 nm and 800 nm have no colour', wavelengthRGB(370) === null && wavelengthRGB(800) === null);

console.log(`check_sci: ${pass} passed, ${fails.length} failed`);
fails.forEach(f => console.log('  FAIL ' + f));
process.exit(fails.length ? 1 : 0);
