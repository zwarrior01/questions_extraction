// FM5: the free_body tool validates parameter formats only. Physically invalid diagrams pass validate() and render.
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
const F = require(path.join(NOTES, 'figures.js')); require(path.join(NOTES, 'figures-phys.js'));
const tool = F.get ? F.get('free_body') : null;
const validate = p => (tool && tool.validate) ? tool.validate(p) : (F.validate ? F.validate('free_body', p) : ['no validate found']);
const level = { angle: 0 };
const cases = {
  'normal force pointing INTO the surface (pulling)': { surface: level, forces: [{ label: 'mg', mag: 20, dir: 'down' }, { label: 'N', mag: 20, dir: 'down' }] },
  'friction perpendicular to the surface': { surface: level, forces: [{ label: 'mg', mag: 20, dir: 'down' }, { label: 'N', mag: 20, dir: 'up' }, { label: 'f', mag: 5, dir: 'up' }] },
  "a separate 'centripetal force' arrow": { forces: [{ label: 'T', mag: 10, dir: 'left' }, { label: 'F_c', mag: 10, dir: 'left' }] },
  "a 'force of motion' along the velocity": { surface: level, forces: [{ label: 'mg', mag: 20, dir: 'down' }, { label: 'N', mag: 20, dir: 'up' }, { label: 'F_motion', mag: 6, dir: 'right' }] },
  'body stated at rest but forces unbalanced (net 8 N)': { surface: level, body_label: 'at rest', forces: [{ label: 'mg', mag: 20, dir: 'down' }, { label: 'N', mag: 20, dir: 'up' }, { label: 'F', mag: 8, dir: 'right' }] },
  'a force the body exerts on the floor drawn on the body': { surface: level, forces: [{ label: 'mg', mag: 20, dir: 'down' }, { label: 'N', mag: 20, dir: 'up' }, { label: 'push on floor', mag: 20, dir: 'down' }] },
};
// control: a format error must be caught, which shows validate() is the tool's real validator
const control = validate({ forces: [{ label: 'mg', mag: 'heavy', dir: 'down' }], body: 'spaceship' });
console.log('control (bad formats: mag "heavy", body "spaceship"): validate() errors =', JSON.stringify(control));
let accepted = 0;
for (const [name, p] of Object.entries(cases)) {
  const errs = validate(p); let rendered = false;
  try { rendered = String(F.render('free_body', p, {})).includes('<svg'); } catch (e) { rendered = 'error: ' + e.message; }
  if (!errs.length && rendered === true) accepted++;
  console.log(`${name}: validate() errors = ${JSON.stringify(errs)}; renders = ${rendered}`);
}
console.log(accepted ? `REPRODUCED: ${accepted} of ${Object.keys(cases).length} physically invalid diagrams accepted (format checks only)` : 'NOT REPRODUCED');
