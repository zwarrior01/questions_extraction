/* figkit, the Node half: everything about a tool that needs no browser.

   node figkit_node.js <tool> [brief.json]   ->  stdout JSON {errors: [...], warnings: [...], examples: [{name, params}], info}

   - registration: title, use_when, every param documented, parts, an example that validates
   - the brief's examples validate and draw
   - edge cases: every number param at its min, max and middle; every enum value; booleans both ways; values
     false; each must draw without throwing (or be refused by validate with a message)
   - validate refuses what it must: a missing required param, a number outside its range
   - source: no Math.random, no colour written as a literal outside var(--token, fallback), no images or URLs,
     no document/window access in render (a figure is a pure function of its params)
   The examples list (brief examples + the tool's own example + the edge cases that drew) is what the browser
   half renders and measures. */
'use strict';
const fs = require('fs');
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', 'frontend', 'notes');
const F = require(path.join(NOTES, 'figures.js'));
['figures-bio.js', 'figures-bio-diversity.js', 'figures-bio-physiology.js', 'figures-bio-art.js', 'figures-bio-cell.js',
    'figures-phys.js', 'figures-phys-ext.js', 'figures-lab.js', 'figures-chem.js'].forEach(f => require(path.join(NOTES, f)));

const tool = process.argv[2], briefPath = process.argv[3];
const out = { errors: [], warnings: [], examples: [], info: {} };
const err = m => out.errors.push(m), warn = m => out.warnings.push(m);
const fam = F.families[tool];
if (!fam) { err(`no tool "${tool}" is registered (is it in figures-lab.js, between the markers?)`); finish(); }

// ---------------------------------------------------------------- registration
if (!fam.title || fam.title.length < 15) err('title: one line saying what is drawn (at least 15 characters)');
if (!fam.use_when || fam.use_when.length < 60) err('use_when: when a question or note should use this tool, with the book figures/sections it covers (at least 60 characters)');
const params = fam.params || {};
Object.entries(params).forEach(([k, s]) => {
    if (!s || !s.type) err(`params.${k}: needs a type`);
    if (!s || !s.desc || s.desc.length < 8) err(`params.${k}: needs desc saying what it is, with its unit`);
    if (s && s.type === 'number' && /\b(m|kg|N|s|Pa|K|J|W|mm|cm|km|GPa|MPa|kPa|rad|deg|Hz|mol|V|A|C|cm²|m²|m³|kg m⁻³|N m⁻¹|K⁻¹|per K)\b|°|cm²|m²|K⁻¹/.test(k + ' ' + (s.desc || '')) === false && !/ratio|count|number of|fraction|factor|scale|time|index/i.test(s.desc || ''))
        warn(`params.${k}: the desc does not name a unit (write it: "length, m")`);
});
if (!('values' in params) && /\d/.test(JSON.stringify(fam.example || {}))) warn('no "values" param: a question must be able to show symbols instead of numbers (values: false); use D.VALUES');
if (!fam.parts) err('parts: list the parts the drawing marks with part(id, name, ...) (comma separated)');
if (!fam.example || !Object.keys(fam.example).length) err('example: one typical set of params');
else {
    const e = F.validate(tool, fam.example);
    if (e.length) err(`the tool's own example does not validate: ${e.join('; ')}`);
}

// ---------------------------------------------------------------- source lint
const files = ['figures-lab.js', 'figures-phys-ext.js'].map(f => path.join(NOTES, f));
let src = null;
for (const f of files) {
    const s = fs.readFileSync(f, 'utf8'), i = s.search(new RegExp(`register\\(\\s*['"]${tool}['"]`));
    if (i >= 0) { const j = s.indexOf('/* ===', i + 10); src = s.slice(Math.max(0, s.lastIndexOf('/* ===', i)), j > 0 ? j : s.length); out.info.file = path.basename(f); break; }
}
if (src) {
    if (/Math\.random/.test(src)) err('source: Math.random makes the figure change every time; use fixed positions');
    const lits = (src.replace(/var\(--[\w-]+\s*,\s*#[0-9a-fA-F]{3,8}\)/g, '').match(/#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\(/g) || []);
    if (lits.length) err(`source: colours written as literals (${[...new Set(lits)].slice(0, 4).join(', ')}): use the palette (ink, a, v, green, amber, pencil via cvar or the helpers) so the figure follows the page's theme`);
    if (/<image|https?:\/\//.test(src)) err('source: no images or URLs inside a figure');
    if (/\bdocument\.|\bwindow\./.test(src)) err('source: render must be a pure function of params (no document/window)');
    if (!/\bfigure\(\s*id/.test(src)) err('source: render must return figure(id, W, H, body, label, key([...])) from the kit');
    if (!/\bpart\(\s*id/.test(src)) warn('source: no part(id, name, ...): parts let notes and solutions point at pieces of the drawing');
    if (/font-family/.test(src)) warn('source: do not set fonts: figure() sets the handwriting font for the whole drawing');
    out.info.lines = src.split('\n').length;
} else if (fam) out.info.source = 'in a book pack: checked by drawing only';

// ---------------------------------------------------------------- examples to draw
const tryRender = (p, name) => {
    try {
        const s = F.render(tool, p, { id: 'k' });
        if (typeof s !== 'string' || !s.includes('<svg')) return 'render did not return an svg string';
        if (/NaN|undefined|Infinity/.test(s)) return 'the svg contains NaN/undefined/Infinity (a value was not computed)';
        return null;
    } catch (e) { return `throws: ${e.message}`; }
};
const add = (name, p, from) => out.examples.push({ name, params: p, from });
let brief = null;
if (briefPath) {
    try { brief = JSON.parse(fs.readFileSync(briefPath, 'utf8')); } catch (e) { err(`brief: cannot read ${briefPath} (${e.message})`); }
}
if (fam && fam.example) add('example', fam.example, 'tool');
((brief && brief.examples) || []).forEach((ex, i) => {
    const name = ex.name || `brief-${i + 1}`, e = F.validate(tool, ex.params || {});
    if (e.length) return err(`brief example "${name}" does not validate: ${e.join('; ')} (the tool must accept every situation in the brief)`);
    const r = tryRender(ex.params, name);
    if (r) return err(`brief example "${name}": ${r}`);
    add(name, ex.params, 'brief');
});
// edge cases around the example
if (fam && fam.example) {
    const base = JSON.parse(JSON.stringify(fam.example));
    let n = 0, bad = 0;
    Object.entries(params).forEach(([k, s]) => {
        const tries = [];
        if (s.type === 'number') {
            if (s.min != null) tries.push(s.min === 0 ? 0 : s.min);
            if (s.max != null) tries.push(s.max);
            if (s.min != null && s.max != null) tries.push((s.min + s.max) / 2);
            if (typeof base[k] === 'number') tries.push(base[k] * 3, base[k] / 3);
        } else if (s.enum) tries.push(...s.enum);
        else if (s.type === 'boolean') tries.push(true, false);
        tries.forEach(v => {
            if (k === 't' || k === 'choose') return;
            const p = Object.assign({}, base, { [k]: v }), e = F.validate(tool, p);
            if (e.length) return;                         // refused with a message: fine
            n++;
            const r = tryRender(p, `${k}=${v}`);
            if (r) { bad++; err(`edge case ${k} = ${JSON.stringify(v)}: ${r}`); }
            else if (s.enum || s.type === 'boolean' || (s.type === 'number' && (v === s.min || v === s.max))) add(`${k}=${v}`, p, 'edge');
        });
    });
    // values false
    if ('values' in params) { const p = Object.assign({}, base, { values: false }); if (!tryRender(p)) add('values=false', p, 'edge'); }
    // played: a few moments
    if (fam.animate) {
        const end = typeof fam.animate.end === 'function' ? fam.animate.end(base) : 3;
        [0, end / 2, end].forEach(t => { const r = tryRender(Object.assign({}, base, { t }), `t=${t}`); if (r) err(`played, t = ${t}: ${r}`); });
    }
    out.info.edge_cases = n;
    // validate must refuse nonsense
    Object.entries(params).forEach(([k, s]) => {
        if (s.required) { const p = Object.assign({}, base); delete p[k]; if (!F.validate(tool, p).length) err(`validate accepts a missing required param "${k}"`); }
        if (s.type === 'number' && s.min != null) { const p = Object.assign({}, base, { [k]: s.min - 1e3 }); if (!F.validate(tool, p).length) err(`validate accepts ${k} below its min`); }
    });
}
// keep the drawing set small: brief + example + a few edge cases
const seen = new Set();
out.examples = out.examples.filter(e => { const k = JSON.stringify(e.params); if (seen.has(k)) return false; seen.add(k); return true; });
const edges = out.examples.filter(e => e.from === 'edge');
out.examples = out.examples.filter(e => e.from !== 'edge').concat(edges.slice(0, 6));
out.info.parts = String((fam && fam.parts) || '').split(',').map(s => s.trim()).filter(Boolean);
out.info.has_compute = !!(fam && typeof fam.compute === 'function');
finish();

function finish() { process.stdout.write(JSON.stringify(out)); process.exit(0); }
