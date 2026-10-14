// Throwaway probe: do question-mode figures (hints: false) carry the tested formula in their SVG text (aria-label etc.)?
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
const F = require(path.join(NOTES, 'figures.js')); require(path.join(NOTES, 'figures-phys.js'));
const cases = [['lift_scale', { m: 60, a: 2, g: 10, hints: false }, /m\(g \+ a\)/],
               ['incline_tilt', { mu_s: 0.5, m: 2, g: 10, theta: 20, hints: false }, /tan θ_max = μ_s/],
               ['banked_road', { mode: 'banked', theta: 15, mu_s: 0.2, R: 100, g: 10, hints: false }, /N sin θ \+ f cos θ/],
               ['impulse_catch', { m: 0.15, u: 20, t1: 0.01, t2: 0.1, hints: false }, /impulse = F Δt/]];
for (const [tool, p, re] of cases) {
  const svg = String(F.render(tool, p, { label: process.argv[2] || undefined }));
  const m = svg.match(/aria-label="([^"]*)"/);
  console.log(tool, '| formula in SVG:', re.test(svg), '| aria-label:', m ? m[1] : '(none)');
}
