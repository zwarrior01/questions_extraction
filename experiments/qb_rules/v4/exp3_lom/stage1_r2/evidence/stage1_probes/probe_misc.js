// Throwaway probe: FBD rendering for a question, vector sums of several forces, polynomial derivative tool. Read-only.
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const F = require(path.join(NOTES, 'figures.js')); require(path.join(NOTES, 'figures-phys.js'));
const M = globalThis.QXMath;
// 1. FBD for a question (hints false): does it render, and does the SVG avoid printing unknown sizes?
const fbd = { body: 'box', body_label: 'm', surface: { angle: 30 }, hints: false,
  forces: [{ label: 'mg', mag: 40, dir: 'down' }, { label: 'N', mag: 34.6, dir: 'normal', unknown: true }, { label: 'f', mag: 8.7, dir: 'up_slope', unknown: true }] };
console.log('validate:', F.validate('free_body', fbd));
let svg = ''; try { svg = F.render('free_body', fbd, 'q1'); } catch (e) { svg = 'ERR ' + e.message; }
svg = typeof svg === 'string' ? svg : JSON.stringify(svg);
console.log('render length', svg.length, '| contains "34.6"?', svg.includes('34.6'), '| contains "net"?', /net force/.test(svg));
// a WRONG diagram (misconception: "force of motion" along the velocity; N drawn vertical) is just another param set
const wrong = JSON.parse(JSON.stringify(fbd)); wrong.forces[1].dir = 'up'; wrong.forces.push({ label: 'F_{motion}', mag: 10, dir: 'down_slope' });
console.log('wrong-FBD validate:', F.validate('free_body', wrong), '| renders:', String(F.render('free_body', wrong, 'q2')).length > 0);
// 2. vector_diagram: three 10 N forces at 0/120/240 (equilibrium), then remove one
const vd = vs => F.compute('vector_diagram', { vectors: vs.concat([{ name: 'R', sum: vs.map(v => v.name) }]) });
const three = [{ name: 'A', mag: 10, angle: 0 }, { name: 'B', mag: 10, angle: 120 }, { name: 'C', mag: 10, angle: 240 }];
const r3 = vd(three), r2 = vd(three.slice(1));
const row = r => (r.table || []).find(v => v.name === 'R');
console.log('sum of three:', JSON.stringify(row(r3)), '| without A:', JSON.stringify(row(r2)), '(hand: 10 N at 180°)');
// 3. polynomial derivative tool on a momentum function p(t) = 2t^2 + 3t (kg m/s): F at t = 2 s should be 11 N
try { const r = M.run('position', { x: '2t^2 + 3t', find: 'v', at: '2 s' }); console.log('position tool d/dt at 2 s:', r.summary); } catch (e) { console.log('position ERR', e.message); }
