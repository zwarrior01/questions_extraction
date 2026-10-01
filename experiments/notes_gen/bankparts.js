// Print each bank figure of a chapter with its linkable part ids (JSON lines). Usage: node bankparts.js <repo> <chapter_id>
const path = require('path');
const repo = process.argv[2], ch = process.argv[3];
const F = require(path.join(repo, 'frontend/notes/figures.js'));
global.QXFigures = F;
require(path.join(repo, 'frontend/notes/figures-bio.js'));
require(path.join(repo, 'frontend/notes/figures-bio-diversity.js'));
require(path.join(repo, 'frontend/notes/figures-phys.js'));
const bank = require(path.join(repo, 'frontend/notes/data/figures', ch + '.json'));
const out = bank.figures.map(f => {
    const svg = F.render(f.tool, f.params, { id: f.id });
    const parts = [...new Set([...svg.matchAll(new RegExp(`data-figpart="${f.id}:([^"]+)"`, 'g'))].map(m => m[1]))];
    return { fig_id: f.id, book_ref: f.book_ref, section: f.section, title: f.title, caption: f.caption, tool: f.tool, params: f.params, parts };
});
console.log(JSON.stringify(out));
