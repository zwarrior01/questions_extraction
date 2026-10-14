// FM3: figures rendered in question mode (hints: false) carry the tested relation in their SVG, via the tool title used
// as aria-label. Harmless in notes; a leak if the figure is shown with a question on that relation.
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
const F = require(path.join(NOTES, 'figures.js')); require(path.join(NOTES, 'figures-phys.js'));
const cases = [['lift_scale', { m: 60, a: 2, g: 10, hints: false }, /m\(g \+ a\)/], ['incline_tilt', { mu_s: 0.5, m: 2, g: 10, theta: 20, hints: false }, /tan θ_max = μ_s/],
  ['banked_road', { mode: 'banked', theta: 15, mu_s: 0.2, R: 100, g: 10, hints: false }, /N sin θ \+ f cos θ/], ['impulse_catch', { m: 0.15, u: 20, t1: 0.01, t2: 0.1, hints: false }, /impulse = F Δt/]];
let n = 0;
for (const [tool, p, re] of cases) {
  const svg = String(F.render(tool, p, {}));
  const aria = (svg.match(/aria-label="([^"]*)"/) || [])[1] || '';
  const custom = String(F.render(tool, p, { label: 'Figure for the question' }));
  const leak = re.test(aria), leakCustom = re.test((custom.match(/aria-label="([^"]*)"/) || [])[1] || '');
  if (leak) n++;
  console.log(`${tool}: relation in aria-label (default) = ${leak}; with a custom label = ${leakCustom}`);
}
console.log(n ? `REPRODUCED: ${n} of ${cases.length} question-mode figures state the tested relation in their accessible label` : 'NOT REPRODUCED');
