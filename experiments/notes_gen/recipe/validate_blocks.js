// stdin: JSON list of {tool, params}; stdout: JSON list of {errors, value}.   node validate_blocks.js < blocks.json
const path = require('path');
const root = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
const F = require(path.join(root, 'figures.js'));
for (const f of ['math-core', 'figures-math', 'figures-math2', 'figures-math3', 'figures-math4', 'figures-math5', 'figures-geom', 'figures-sci']) require(path.join(root, f + '.js'));
let s = ''; process.stdin.on('data', d => { s += d; }).on('end', () => {
    const out = JSON.parse(s).map(b => {
        let errors = [], value = null;
        try { errors = F.validate(b.tool, b.params); if (!errors.length) { try { const c = F.families[b.tool].compute; value = c ? c(b.params) : null; } catch (e) { errors = [e.message]; } } }
        catch (e) { errors = [e.message]; }
        return { errors, value };
    });
    console.log(JSON.stringify(out));
});
