// Print each bank figure of a chapter with its linkable part ids (JSON lines). Usage: node bankparts.js <repo> <chapter_id>
const path = require('path');
const repo = process.argv[2], ch = process.argv[3];
const F = require(path.join(repo, 'frontend/notes/figures.js'));
global.QXFigures = F;
require(path.join(repo, 'frontend/notes/figures-bio.js'));
require(path.join(repo, 'frontend/notes/figures-bio-diversity.js'));
require(path.join(repo, 'frontend/notes/figures-bio-physiology.js'));
require(path.join(repo, 'frontend/notes/figures-bio-art.js'));
require(path.join(repo, 'frontend/notes/figures-bio-cell.js'));
require(path.join(repo, 'frontend/notes/figures-phys.js'));
require(path.join(repo, 'frontend/notes/figures-chem.js'));
F.chem.setData(require(path.join(repo, 'frontend/notes/data/elements.json')));
const bank = require(path.join(repo, 'frontend/notes/data/figures', ch + '.json'));
// notes teach, so a figure with an explore version ({params, why, tool?}) goes into the note as that version (sliders,
// Play, taps); the book view stays in the bank for questions
const out = bank.figures.map(f0 => {
    const f = f0.explore ? Object.assign({}, f0, { tool: f0.explore.tool || f0.tool, params: f0.explore.params, why: f0.explore.why }) : f0;
    const svg = F.render(f.tool, f.params, { id: f.id });
    const parts = [...new Set([...svg.matchAll(new RegExp(`data-figpart="${f.id}:([^"]+)"`, 'g'))].map(m => m[1]))];
    // panels (<fig>-a, <fig>-b …) and drawings inside a figure (<fig>-a-fbd, <fig>-fb …) have their own ids:
    // link to {{<fig>-a.part|…}}
    const panels = {};
    for (const m of svg.matchAll(new RegExp(`data-figpart="${f.id}-([^":]+):([^"]+)"`, 'g'))) (panels[m[1]] = panels[m[1]] || new Set()).add(m[2]);
    const out = { fig_id: f.id, book_ref: f.book_ref, section: f.section, title: f.title, caption: f.caption, tool: f.tool, params: f.params, parts, ...(f.why ? { why: f.why } : {}) };
    if (Object.keys(panels).length) out.panels = Object.fromEntries(Object.entries(panels).map(([k, v]) => [k, [...v]]));
    return out;
});
console.log(JSON.stringify(out));
