// node render_pyq.js -> figures/redrawn/<key>.svg + figs_pyq_compute.json
const fs = require('fs'), path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', '..', 'frontend', 'notes');
const F = require(path.join(NOTES, 'figures.js')); require(path.join(NOTES, 'figures-phys.js'));
const specs = require('./figs_pyq.js'), out = {};
fs.mkdirSync(path.join(__dirname, 'figures', 'redrawn'), { recursive: true });
for (const [key, s] of Object.entries(specs)) {
    const errors = F.validate(s.tool, s.params);
    if (errors.length) throw new Error(key + ': ' + errors.join('; '));
    fs.writeFileSync(path.join(__dirname, 'figures', 'redrawn', key + '.svg'), F.render(s.tool, s.params, { id: key }));
    const parts = s.tool === 'panels' ? s.params.panels : [s];
    out[key] = parts.map(p => ({ tool: p.tool, computes: F.compute ? F.compute(p.tool, p.params) : null }));
}
fs.writeFileSync(path.join(__dirname, 'figs_pyq_compute.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1).slice(0, 1500));
