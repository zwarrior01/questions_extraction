const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
const F = require(path.join(NOTES, 'figures.js')); require(path.join(NOTES, 'figures-phys.js'));
const fbd = { body: 'box', body_label: 'm', surface: { angle: 30 }, hints: false,
  forces: [{ label: 'mg', mag: 40, dir: 'down' }, { label: 'N', mag: 34.6, dir: 'normal', unknown: true }, { label: 'f', mag: 8.7, dir: 'up_slope', unknown: true }] };
const svg = String(F.render('free_body', fbd, 'q1'));
const i = svg.indexOf('net force'); console.log(svg.slice(Math.max(0, i - 200), i + 60));
const three = [{ name: 'A', mag: 10, angle: 0 }, { name: 'B', mag: 10, angle: 120 }, { name: 'C', mag: 10, angle: 240 }];
const out = F.compute('vector_diagram', { vectors: three.concat([{ name: 'R', sum: ['A', 'B', 'C'] }]) });
console.log(JSON.stringify(out).slice(0, 500));
const out2 = F.compute('vector_diagram', { vectors: three.slice(1).concat([{ name: 'R', sum: ['B', 'C'] }]) });
console.log(JSON.stringify(out2).slice(0, 500));
