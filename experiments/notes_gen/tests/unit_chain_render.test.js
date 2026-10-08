// unit_chain as the pages draw it (explainers.js with the quantity engine): every existing chain draws, a wrong
// factor is shown as a fault, and a page without the engine never draws an unchecked chain.
//   node --test experiments/notes_gen/tests/*.test.js
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
globalThis.window = globalThis;
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js', 'explainers.js', 'solve-build.js']
    .forEach(f => require(path.join(NOTES, f)));
const X = globalThis.QXExplain;
// the reported mistake: a local fixture only, never written into chapter content
const WRONG = { start: { value: 1, unit: 'm' }, factors: [{ num: { value: 2, unit: 'cm' }, den: { value: 1, unit: 'm' } }], result: { value: 2, unit: 'cm' } };

function existingChains() {
    const out = [];
    const walk = (o, where) => {
        if (Array.isArray(o)) o.forEach((v, i) => walk(v, `${where}[${i}]`));
        else if (o && typeof o === 'object') {
            if (o.type === 'unit_chain' && o.data) out.push([where, o.data]);
            Object.entries(o).forEach(([k, v]) => walk(v, `${where}.${k}`));
        }
    };
    const dir = path.join(NOTES, 'data', 'chapters');
    for (const ch of fs.readdirSync(dir)) for (const f of fs.readdirSync(path.join(dir, ch)).filter(f => f.endsWith('.note.json')))
        walk(JSON.parse(fs.readFileSync(path.join(dir, ch, f), 'utf8')), `${ch.slice(0, 8)}/${f}`);
    walk(JSON.parse(fs.readFileSync(path.join(NOTES, 'data', 'explainer_gallery.json'), 'utf8')), 'gallery');
    // the conversions Solve it draws (km/h → m/s and others), made by solve-build.js from every sample
    const S = globalThis.QXSolve, items = JSON.parse(fs.readFileSync(path.join(NOTES, 'data', 'solve', 'samples.json'), 'utf8'));
    items.filter(it => it.kind === 'numerical').forEach(it => {
        const b = S.build(it);
        (b.moves || []).filter(m => m.kind === 'units').forEach(m => m.convs.forEach((c, i) => out.push([`solve ${it.id} conv ${i}`, c.chain])));
    });
    return out;
}

test('every existing unit chain draws without a fault (notes, gallery, Solve it)', () => {
    const chains = existingChains();
    assert.ok(chains.length >= 10, `expected the existing chains, found ${chains.length}`);
    assert.ok(chains.some(([w]) => w.startsWith('solve')), 'expected Solve it conversions');
    for (const [where, d] of chains) {
        const html = X.render('unit_chain', d);
        assert.doesNotMatch(html, /ex-missing/, `${where}: ${html.slice(0, 200)}`);
        assert.match(html, /data-ex-units/, where);
    }
});

test('1 m × (2 cm / 1 m) = 2 cm is shown as a fault, not drawn', () => {
    const html = X.render('unit_chain', WRONG);
    assert.match(html, /does not check/);
    assert.match(html, /2 cm is not equal to 1 m/);
    assert.doesNotMatch(html, /data-ex-units/);
});

test('without the quantity engine a chain is not drawn unchecked', () => {
    const saved = globalThis.QXMath;
    try {
        delete globalThis.QXMath;
        const html = X.render('unit_chain', existingChains()[0][1]);
        assert.match(html, /cannot be checked/);
        assert.doesNotMatch(html, /data-ex-units/);
    } finally { globalThis.QXMath = saved; }
});
