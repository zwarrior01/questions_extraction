// The explainer catalogue (frontend/notes/explainer-catalog.js) and the renderers describe the same tools.
//   node --test experiments/notes_gen/tests/*.test.js
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
globalThis.window = globalThis;
['explainer-catalog.js', 'explainers.js', 'explainers-chem-data.js', 'chem-core.js', 'explainers-chem.js', 'explainers-learn.js']
    .forEach(f => require(path.join(NOTES, f)));
const CAT = globalThis.QXExplainCatalog.tools, X = globalThis.QXExplain;

test('every catalogue tool has a renderer and a chip, and every renderer is in the catalogue', () => {
    const types = CAT.map(t => t.type);
    assert.strictEqual(new Set(types).size, types.length, 'duplicate type in the catalogue');
    for (const t of CAT) {
        assert.ok(X.kinds[t.type] && X.kinds[t.type].icon && X.kinds[t.type].label, `${t.type}: no chip`);
        assert.doesNotMatch(X.render(t.type, {}), /Unknown explainer/, `${t.type}: no renderer`);
    }
    assert.deepStrictEqual(Object.keys(X.kinds).sort(), [...types].sort());
});

test('catalogue entries are complete', () => {
    for (const t of CAT) {
        assert.ok(['all', 'chemistry'].includes(t.subject), `${t.type}: subject`);
        for (const k of ['group', 'use_when', 'shape']) assert.ok(t[k], `${t.type}: ${k}`);
        assert.ok(t.prompt[0].startsWith(`- ${t.type}:`), `${t.type}: the prompt must open with its name`);
    }
});
