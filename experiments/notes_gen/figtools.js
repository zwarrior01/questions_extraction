// Bridge from Python to the figure library (frontend/notes/figures.js), which runs unchanged in Node.
//   node figtools.js catalog [subject]   → JSON tool definitions for the prompt
//   node figtools.js check <note.json>   → JSON list of {block, tool, errors} for figure blocks with bad values
//   node figtools.js checkbank <bank.json> → JSON list of {id, tool, errors} for a chapter's figure bank (data/figures)
const path = require('path');
const fs = require('fs');
const F = require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-bio.js'));   // biology tools register themselves

const [cmd, arg] = process.argv.slice(2);
if (cmd === 'catalog') {
    process.stdout.write(JSON.stringify(F.catalog(arg ? { subject: arg } : {})));
} else if (cmd === 'check') {
    const note = JSON.parse(fs.readFileSync(arg, 'utf8'));
    const blocks = [...(note.intro || []), ...(note.subtopics || []).flatMap(s => s.blocks || [])];
    const out = [];
    blocks.filter(b => b.type === 'figure').forEach(b => {
        if (!b.tool) {
            if (!b.template && !b.spec) out.push({ block: b.id, tool: null, errors: ['figure block needs "tool" and "params"'] });
            return;
        }
        const errors = F.validate(b.tool, b.params || {});
        if (!errors.length) {
            try { F.render(b.tool, b.params || {}, { id: b.fig_id || `fig-${b.id}` }); }
            catch (e) { errors.push(`could not draw: ${e.message}`); }
        }
        if (errors.length) out.push({ block: b.id, tool: b.tool, errors });
    });
    process.stdout.write(JSON.stringify(out));
} else if (cmd === 'checkbank') {
    const bank = JSON.parse(fs.readFileSync(arg, 'utf8'));
    const out = (bank.figures || []).map(f => {
        const errors = F.validate(f.tool, f.params || {});
        if (!errors.length) {
            try { F.render(f.tool, f.params || {}, { id: f.id }); } catch (e) { errors.push(`could not draw: ${e.message}`); }
        }
        return { id: f.id, tool: f.tool, errors };
    });
    process.stdout.write(JSON.stringify(out));
} else {
    console.error('usage: node figtools.js catalog [subject] | check <note.json> | checkbank <bank.json>');
    process.exit(2);
}
