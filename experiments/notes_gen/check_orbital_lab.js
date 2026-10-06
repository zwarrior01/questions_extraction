// orbital_lab (the explore views of NCERT Chem 11 Figs 2.13–2.15), checked against the hydrogen atom's known numbers.
//   node experiments/notes_gen/check_orbital_lab.js        → prints a summary and every failure; exits 1 on failure
const path = require('path'), fs = require('fs');
const N = f => path.join(__dirname, '..', '..', 'frontend', 'notes', f);
const F = require(N('figures.js'));
require(N('figures-phys.js'));
require(N('figures-chem.js'));
F.chem.setData(JSON.parse(fs.readFileSync(N('data/elements.json'), 'utf8')));
let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const near = (name, got, want, tol) => ok(name, Math.abs(got - want) <= tol, `got ${got}, want ${want} ± ${tol}`);
const B = p => F.compute('orbital_lab', Object.assign({ mode: 'boundary' }, p));
const a0 = F.sci.K.a0_nm * 1000;   // pm

// boundary (Fig 2.13): the sphere holding a share of the probability, the nodes and the most likely distance
near('1s: 90% inside r = 2.66 a0 (141 pm)', B({ n: 1, enclose: 90 }).r_a0, 2.661, 0.005);
near('1s: most likely distance = a0 (53 pm)', B({ n: 1 }).most_likely_pm, a0, 1);
near('2s: node at r = 2 a0 (106 pm)', B({ n: 2 }).nodes_pm[0], 2 * a0, 1);
near('2s: most likely at (3 + √5) a0 (277 pm)', B({ n: 2 }).most_likely_pm, (3 + Math.sqrt(5)) * a0, 1.5);
{ const nd = B({ n: 3 }).nodes_pm; ok('3s: two nodes', nd.length === 2); near('3s: first node (9 − 3√3)/2 a0', nd[0], (9 - 3 * Math.sqrt(3)) / 2 * a0, 1); near('3s: second node (9 + 3√3)/2 a0', nd[1], (9 + 3 * Math.sqrt(3)) / 2 * a0, 1); }
ok('1s has no node', B({ n: 1 }).nodes_pm.length === 0);
for (const n of [1, 2, 3]) {
    const r = [50, 80, 90, 99, 99.9].map(e => B({ n, enclose: e }).r_a0);
    ok(`${n}s: the sphere grows as it holds more`, r.every((v, i) => !i || v > r[i - 1]), r.join(' < '));
    ok(`${n}s: 99.9% is much bigger than 90%`, r[4] > 1.5 * r[2]);
}
ok('90% spheres grow 1s < 2s < 3s', B({ n: 1 }).r90_pm < B({ n: 2 }).r90_pm && B({ n: 2 }).r90_pm < B({ n: 3 }).r90_pm);
{ // the cumulative probability really is the integral of R²r²: check 1s against its closed form 1 − e^(−2x)(1 + 2x + 2x²)
    const x = B({ n: 1, enclose: 75 }).r_a0, P = 1 - Math.exp(-2 * x) * (1 + 2 * x + 2 * x * x);
    near('1s: closed-form probability inside the 75% sphere', P, 0.75, 0.002);
}

// p (Fig 2.14): ψ ∝ cos θ, the nodal plane, the three add up to a sphere
const Pc = p => F.compute('orbital_lab', Object.assign({ mode: 'p' }, p));
near('density on the axis = 1', Pc({ orbital: 'pz', theta: 0 }).density_rel, 1, 1e-9);
near('density at 60° = cos²60° = 0.25', Pc({ orbital: 'pz', theta: 60 }).density_rel, 0.25, 1e-3);
near('density at 90° = 0 (the nodal plane)', Pc({ orbital: 'px', theta: 90 }).density_rel, 0, 1e-9);
ok('ψ changes sign across the plane', Pc({ orbital: 'pz', theta: 30 }).psi_rel > 0 && Pc({ orbital: 'pz', theta: 150 }).psi_rel < 0);
ok('nodal planes: px yz, py xz, pz xy', Pc({ orbital: 'px' }).nodal_plane === 'yz' && Pc({ orbital: 'py' }).nodal_plane === 'xz' && Pc({ orbital: 'pz' }).nodal_plane === 'xy');
{ const H = F.sci.H, r = 3, vals = [];
    for (let k = 0; k < 40; k++) { const z = Math.cos(k * 0.7), q = Math.sqrt(1 - z * z), ph = k * 2.3, d = [r * q * Math.cos(ph), r * q * Math.sin(ph), r * z];
        vals.push(['2px', '2py', '2pz'].reduce((a, o) => a + H.psi(o, ...d) ** 2, 0)); }
    ok('px² + py² + pz² is the same in every direction (Unsöld)', Math.max(...vals) - Math.min(...vals) < 1e-12 * Math.max(...vals) + 1e-15); }
{ const H = F.sci.H; ok('ψ(2pz) is zero everywhere on the xy plane', [[1, 2], [3, -1], [-4, 0.5]].every(([x, y]) => Math.abs(H.psi('2pz', x, y, 0)) < 1e-15)); }

// d (Fig 2.15): the families and the nodes
const Dc = o => F.compute('orbital_lab', { mode: 'd', orbital: o });
ok('dxy, dyz, dxz: lobes between the axes', ['dxy', 'dyz', 'dxz'].every(o => Dc(o).family === 'lobes between the axes'));
ok('dx²−y², dz²: lobes on the axes', ['dx2-y2', 'dz2'].every(o => Dc(o).family === 'lobes on the axes'));
ok('every 3d has 2 angular nodes', ['dxy', 'dyz', 'dxz', 'dx2-y2', 'dz2'].every(o => Dc(o).angular_nodes === 2));
{ const H = F.sci.H, c = Math.atan(Math.SQRT2), r = 6;
    ok('dz²: ψ = 0 on the cone at 54.7° from z', [0, 1, 2.5, 4].every(ph => Math.abs(H.psi('3dz2', r * Math.sin(c) * Math.cos(ph), r * Math.sin(c) * Math.sin(ph), r * Math.cos(c))) < 1e-15));
    ok('dz²: + on the z axis, − in the xy plane', H.psi('3dz2', 0, 0, r) > 0 && H.psi('3dz2', r, 0, 0) < 0);
    ok('dx²−y²: ψ = 0 on the plane x = y', Math.abs(H.psi('3dx2-y2', 3, 3, 1.5)) < 1e-15);
    ok('dx²−y² is dxy turned 45°', Math.abs(H.psi('3dx2-y2', r, 0, 0) - H.psi('3dxy', r / Math.SQRT2, r / Math.SQRT2, 0)) < 1e-12); }

// taps, sliders, refusals, drawing
const act = (p, a) => F.families.orbital_lab.act(p, a);
ok('tap 2py in p mode', act({ mode: 'p', orbital: 'pz' }, 'orb:py').orbital === 'py');
ok('tap all three', act({ mode: 'p', orbital: 'pz' }, 'orb:all').orbital === 'all');
ok('tap dz2 in d mode', act({ mode: 'd', orbital: 'dxy' }, 'orb:dz2').orbital === 'dz2');
ok('a d orbital is not a p tap', act({ mode: 'p', orbital: 'pz' }, 'orb:dxy') === null);
ok('p mode refuses a d orbital', F.validate('orbital_lab', { mode: 'p', orbital: 'dxy' }).length > 0);
ok('mode is required', F.validate('orbital_lab', {}).length > 0);
{ const live = F.renderLive('orbital_lab', { mode: 'boundary', n: 2, enclose: 90 }, { id: 'chk' });
    ok('boundary: enclose and n sliders', /data-param="enclose"/.test(live) && /data-param="n"/.test(live)); }
{ const live = F.renderLive('orbital_lab', { mode: 'p', orbital: 'pz', theta: 30, turn: -35, tilt: 18 }, { id: 'chk' });
    ok('p: probe angle slider and orbital taps', /data-param="theta"/.test(live) && /data-act="orb:px"/.test(live) && /data-act="orb:all"/.test(live)); }
for (const p of [{ mode: 'boundary', n: 1, enclose: 50 }, { mode: 'boundary', n: 3, enclose: 99.9 }, ...['px', 'py', 'pz', 'all'].map(o => ({ mode: 'p', orbital: o, theta: 90 })),
    ...['dxy', 'dyz', 'dxz', 'dx2-y2', 'dz2'].map(o => ({ mode: 'd', orbital: o, turn: 20, tilt: -10 }))]) {
    let svg = '';
    try { svg = F.render('orbital_lab', p, { id: 'chk' }); } catch (x) { svg = ''; }
    ok(`orbital_lab ${JSON.stringify(p)} draws`, svg.startsWith('<svg'));
}
ok('p view names the nodal plane', /the nodal plane \(xy\), ψ = 0/.test(F.render('orbital_lab', { mode: 'p', orbital: 'pz' }, { id: 'chk' })));
ok('dz² view names the cones', /nodal cones/.test(F.render('orbital_lab', { mode: 'd', orbital: 'dz2' }, { id: 'chk' })));
console.log(`orbital_lab (Chem 11 Figs 2.13–2.15): ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  ✗', f));
process.exit(fails.length ? 1 : 0);
