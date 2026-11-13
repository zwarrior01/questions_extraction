/* Checks the parts of a 3.2 solution that only the page's own JavaScript understands, with that same code
   (tools/blocks.py runs it; nothing here draws a page):

     figure     QXFigures.validate(fig, params) from frontend/notes/figures*.js, plus: every param is one the tool
                takes, and the figure really draws
     equation   chem-core.js parses every formula, and the equation balances exactly as written (coefficients
                included); '<=>' is checked like '->'

     maths      a maths spec (eq / longdiv / tool, shared/mathmotion.js): it plans, and every frame of its motion draws

   stdin:  [{where, kind: "figure", fig, params} | {where, kind: "equation", equation} | {where, kind: "maths", spec}]
   stdout: {errors: [{where, error}], parts: {where: [part ids the drawn figure has, for [[part]] links]},
            texts: {where: [the words written on the drawn figure, for the answer-leak check of a question's figure]}}
*/
'use strict';
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
const F = require(path.join(NOTES, 'figures.js'));
['figures-bio.js', 'figures-bio-diversity.js', 'figures-bio-physiology.js', 'figures-bio-art.js', 'figures-bio-cell.js',
    'figures-phys.js', 'figures-phys-ext.js', 'figures-chem.js'].forEach(f => require(path.join(NOTES, f)));
// QX_LAB=1 (the question factory only): tools still being made in figures-lab.js count too; loads never set it
if (process.env.QX_LAB === '1') require(path.join(NOTES, 'figures-lab.js'));
const C = require(path.join(NOTES, 'chem-core.js'));
// maths: the shared engines and the notes' maths figure packs, exactly what the page loads
const SHARED = path.join(NOTES, '..', 'shared');
['math-core.js', 'figures-math.js', 'figures-math2.js', 'figures-math3.js', 'figures-math4.js', 'figures-math5.js', 'figures-geom.js', 'figures-sci.js'].forEach(f => require(path.join(NOTES, f)));
['eqmotion.js', 'longdiv.js'].forEach(f => require(path.join(SHARED, f)));
const MM = require(path.join(SHARED, 'mathmotion.js'));
const TOOLS = Object.fromEntries(F.catalog({}).map(t => [t.tool, t]));

function figure(it) {
    const t = TOOLS[it.fig];
    if (!t) return [`no figure tool called "${it.fig}" (see QXFigures.catalog(), or /notes/figures.html)`];
    const params = it.params || {};
    const extra = Object.keys(params).filter(k => !(k in t.params));
    if (extra.length) return [`"${it.fig}" takes no param ${extra.map(k => `"${k}"`).join(', ')} (it takes: ${Object.keys(t.params).join(', ')})`];
    const errs = F.validate(it.fig, params);
    if (errs.length) return errs.map(e => `${it.fig}: ${e}`);
    let svg;
    try { svg = F.render(it.fig, params, { id: 'f' }); } catch (e) { return [`${it.fig} does not draw: ${e.message}`]; }
    parts[it.where] = [...new Set([...svg.matchAll(/data-figpart="f:([^"]+)"/g)].map(m => m[1]))];
    texts[it.where] = [...new Set([...svg.matchAll(/<text\b[^>]*>([\s\S]*?)<\/text>/g)]
        .map(m => m[1].replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
            .replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/\s+/g, ' ').trim()).filter(Boolean))];
    return [];
}

function equation(it) {
    const text = it.equation.replace('<=>', '->').replace(/[↑↓]/g, '');
    let e;
    try { e = C.equation(text); } catch (x) { return [x.message]; }
    // chem-core finds the coefficients itself when none are written; the page shows what is written, so it must balance
    if (!e.species.some(s => s.coef) && e.co.some(c => c !== 1)) {
        const fix = e.species.map((s, j) => (e.co[j] !== 1 ? e.co[j] : '') + s.formula);
        return [`"${it.equation}" is not balanced as written; balanced: ${fix.slice(0, e.nR).join(' + ')} -> ${fix.slice(e.nR).join(' + ')}`];
    }
    return [];
}

// a maths spec: a figure tool's params are checked like a figure's; then every frame of the motion must draw
function maths(it) {
    const s = it.spec || {};
    if (s.tool) { const e = figure({ where: it.where, fig: s.tool, params: s.params || {} }); if (e.length) return e; }
    return MM.check(s);
}

const parts = {}, texts = {};
let input = '';
process.stdin.on('data', d => { input += d; });
process.stdin.on('end', () => {
    const out = [];
    for (const it of JSON.parse(input || '[]')) {
        const errs = it.kind === 'figure' ? figure(it) : it.kind === 'maths' ? maths(it) : equation(it);
        errs.forEach(error => out.push({ where: it.where, error }));
    }
    process.stdout.write(JSON.stringify({ errors: out, parts, texts }));
});
