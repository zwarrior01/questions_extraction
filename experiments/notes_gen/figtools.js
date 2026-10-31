// Bridge from Python to the figure library (frontend/notes/figures.js), which runs unchanged in Node.
//   node figtools.js catalog [subject]   → JSON tool definitions for the prompt
//   node figtools.js check <note.json>   → JSON list of {block, tool, errors} for figure blocks with bad values
//   node figtools.js checkbank <bank.json> → JSON list of {id, tool, errors} for a chapter's figure bank (data/figures)
//   node figtools.js compute <figure.json|-> → JSON of what the figure works out ({tool, params} in; e.g. a resultant)
const path = require('path');
const fs = require('fs');
const F = require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-bio.js'));   // biology tools register themselves
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-bio-diversity.js'));   // + their base drawings, unit by unit
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-bio-physiology.js'));   // Human Physiology unit (Ch 15 on)
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-bio-art.js'));   // third-party art for the bases below
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-bio-cell.js'));   // Cell unit (Ch 8–10) + shared cell components
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-phys.js'));   // physics tools (with sliders for the notes)
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-chem.js'));   // chemistry tools, drawn from data/elements.json
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'math-core.js'));     // the maths engine (steps and words)
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math.js'));  // maths tools, Class 6 upwards
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math2.js')); // maths tools, Phase 2 (large numbers, integers, primes, fractions)
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math3.js')); // maths tools, Phase 3 (properties, decimals, ratio, percentage)
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math4.js')); // maths tools, Phase 4 (algebra tiles)
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math5.js')); // mistake doctor
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-geom.js'));  // geometry kit
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-sci.js'));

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
    // an example played by the solution page's player must carry a built 3.2 solution (EXS builds and checks it)
    blocks.filter(b => b.type === 'example' && b.solution != null).forEach(b => {
        const s = b.solution;
        if (!s || s.schema !== 'qx-solution' || s.schema_version !== '3.2' || !s.computed)
            out.push({ block: b.id, tool: 'solution', errors: ['solution must be a built qx-solution 3.2 spec (build it with EXS)'] });
    });
    // a played example (play: one picture spec, list or null per step) is checked as the worked_steps it becomes
    blocks.filter(b => b.type === 'example' && b.play != null).forEach(b => {
        if (!Array.isArray(b.play) || b.play.length !== (b.steps || []).length) {
            out.push({ block: b.id, tool: 'worked_steps', errors: ['play needs one entry (null or a picture) per step'] });
            return;
        }
        const errors = F.validate('worked_steps', { problem: b.problem, steps: b.steps.map((s, i) => (b.play[i] ? { say: s, maths: b.play[i] } : { say: s })) });
        if (errors.length) out.push({ block: b.id, tool: 'worked_steps', errors });
    });
    process.stdout.write(JSON.stringify(out));
} else if (cmd === 'checkbank') {
    const bank = JSON.parse(fs.readFileSync(arg, 'utf8'));
    const out = (bank.figures || []).map(f => {
        const errors = F.validate(f.tool, f.params || {});
        if (!errors.length) {
            try { F.render(f.tool, f.params || {}, { id: f.id }); } catch (e) { errors.push(`could not draw: ${e.message}`); }
        }
        // the explore version ({params, why, tool?}): valid, drawn, and live (sliders, Play or taps), or it is only a second book figure
        if (f.explore) {
            const tool = f.explore.tool || f.tool, ep = f.explore.params || {};
            const ee = F.validate(tool, ep).map(e => `explore: ${e}`);
            if (!ee.length) {
                try {
                    F.render(tool, ep, { id: `${f.id}-explore` });
                    const live = F.renderLive(tool, ep, { id: `${f.id}-explore`, controls: f.explore.controls });
                    if (!/class="fig-live"/.test(live)) ee.push('explore: nothing to try (no sliders, Play or taps)');
                } catch (e) { ee.push(`explore: could not draw: ${e.message}`); }
            }
            if (!f.explore.why) ee.push('explore: needs a "why"');
            errors.push(...ee);
        }
        return { id: f.id, tool: f.tool, errors };
    });
    process.stdout.write(JSON.stringify(out));
} else if (cmd === 'parts') {
    // {block id: {figure id: {part id: [names a reader would use: the id in words, the drawn label]}}}; panels give
    // one figure id per panel ("<fig>-a"). Used to link part names in the text to the figure (notes_core.autolink).
    const note = JSON.parse(fs.readFileSync(arg === '-' ? 0 : arg, 'utf8'));
    const blocks = [...(note.intro || []), ...(note.subtopics || []).flatMap(s => s.blocks || [])];
    const out = {};
    blocks.filter(b => b.type === 'figure' && b.tool).forEach(b => {
        const id = b.fig_id || `fig-${b.id}`;
        let svg;
        try { svg = F.render(b.tool, b.params || {}, { id }); } catch (e) { return; }
        const labels = {};
        try {
            (F.bio ? F.bio.answerKey(b.tool, b.params || {}, { id }) : []).forEach(k => {
                const f = k.panel ? `${id}-${k.panel}` : id;
                labels[f] = labels[f] || {};
                (labels[f][k.part] = labels[f][k.part] || []).push(k.text);
            });
        } catch (e) { /* tools without labelled parts */ }
        for (const m of svg.matchAll(/data-figpart="([\w-]+):([\w-]+)"/g)) {
            const [, f, part] = m;
            const names = new Set([part.replace(/[_-]+/g, ' ')]);
            ((labels[f] || {})[part] || []).forEach(t => names.add(String(t).replace(/\s+/g, ' ').trim()));
            out[b.id] = out[b.id] || {};
            out[b.id][f] = out[b.id][f] || {};
            out[b.id][f][part] = [...names];
        }
    });
    process.stdout.write(JSON.stringify(out));
} else if (cmd === 'compute') {
    const fig = JSON.parse(fs.readFileSync(arg === '-' || !arg ? 0 : arg, 'utf8'));
    try { process.stdout.write(JSON.stringify({ ok: true, result: F.compute(fig.tool, fig.params || {}) })); }
    catch (e) { process.stdout.write(JSON.stringify({ ok: false, error: e.message })); }
} else {
    console.error('usage: node figtools.js catalog [subject] | check <note.json> | checkbank <bank.json> | parts <note.json|-> | compute <figure.json|->');
    process.exit(2);
}
