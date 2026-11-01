// node experiments/solution_studio/export_catalog.js > experiments/solution_studio/TOOLS_CATALOG.md
// Every figure / maths tool a solution may use, with its parameters, as one Markdown file for authors (and other AIs).
const path = require('path');
const FRONT = path.join(__dirname, '..', '..', 'frontend');
global.window = globalThis;
const F = require(path.join(FRONT, 'notes', 'figures.js'));
['math-core.js', 'figures-math.js', 'figures-math2.js', 'figures-math3.js', 'figures-math4.js', 'figures-math5.js', 'figures-geom.js', 'figures-phys.js', 'figures-sci.js']
    .forEach(f => require(path.join(FRONT, 'notes', f)));

const cat = Object.values(typeof F.catalog === 'function' ? F.catalog() : F.catalog);
const bySubject = {};
cat.forEach(t => (t.subjects && t.subjects.length ? t.subjects : ['Other']).forEach(s => (bySubject[s] = bySubject[s] || []).push(t)));
const out = [
    '# Figure and maths tool catalog',
    '',
    `Generated from the tool library (${cat.length} tools). Use a tool by its \`tool\` name:`,
    '- as the pinned picture of a solution: `figure: {tool, params}` (a step can light parts with `fig: {light: [part ids]}` or change params with `fig: {params}`);',
    '- or as an animated maths picture inside a step: `maths: {tool, params, caption?}` (tools marked **plays** animate move by move as the reader scrolls).',
    '',
    'Two more maths pictures are not in this list: `maths: {eq: "3x + 7 = 22", solve: "x"}` (solve an equation step by step; also `{eq: "18/24"}` to simplify, `{eq: "13/12", mixed: true}` for a mixed number) and `maths: {longdiv: [1, 5]}` (long division).',
    ''
];
Object.keys(bySubject).sort().forEach(s => {
    out.push(`## ${s}`, '');
    bySubject[s].forEach(t => {
        const fam = F.families && F.families[t.tool];
        out.push(`### \`${t.tool}\` — ${t.title || ''}${fam && fam.animate ? ' (plays)' : ''}`);
        if (t.use_when) out.push(`Use when: ${t.use_when}`);
        if (t.parts) out.push(`Parts (for light): ${typeof t.parts === 'string' ? t.parts : JSON.stringify(t.parts)}`);
        if (t.params) {
            out.push('Params:');
            Object.entries(t.params).forEach(([k, v]) => out.push(`- \`${k}\`: ${typeof v === 'string' ? v : JSON.stringify(v)}`));
        }
        if (t.example) out.push('Example: `' + JSON.stringify(t.example) + '`');
        out.push('');
    });
});
console.log(out.join('\n'));
