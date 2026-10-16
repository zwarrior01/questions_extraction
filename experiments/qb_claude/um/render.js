// node render.js -> out/<key>.svg, and figs_compute.json (what each tool works out, used by check.py)
const fs = require('fs'), path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
const F = require(path.join(NOTES, 'figures.js')); require(path.join(NOTES, 'figures-phys.js'));
const specs = require('./figs.js'), out = {};
for (const [key, s] of Object.entries(specs)) {
    const errors = F.validate(s.tool, s.params);
    if (errors.length) throw new Error(key + ': ' + errors.join('; '));
    fs.writeFileSync(path.join(__dirname, 'out', key + '.svg'), F.render(s.tool, s.params, { id: key }));
    const parts = s.tool === 'panels' ? s.params.panels : [s];
    out[key] = parts.map(p => ({ tool: p.tool, params: p.params, computes: F.compute(p.tool, p.params) }));
}
fs.writeFileSync(path.join(__dirname, 'figs_compute.json'), JSON.stringify(out, null, 1));
console.log(Object.keys(out).join(' '));
