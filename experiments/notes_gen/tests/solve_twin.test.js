// Try one (new numbers): the calculation and every text the student sees follow the twin's numbers.
//   node --test experiments/notes_gen/tests/*.test.js
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
globalThis.window = globalThis;   // solve-view.js reads window.QXSolve; nothing here touches the DOM
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js', 'solve-build.js', 'solve-view.js']
    .forEach(f => require(path.join(NOTES, f)));
const S = globalThis.QXSolve, V = globalThis.QXSolveView;
const items = require(path.join(NOTES, 'data', 'solve', 'samples.json'));
const byId = id => items.find(x => x.id === id);
const plain = s => String(s).replace(/<[^>]+>/g, ' ').replace(/\\text\{([^}]*)\}/g, '$1').replace(/\\ /g, ' ');
const numbers = s => (plain(s).match(/\d+(?:\.\d+)?/g) || []).map(Number);

test('e1, seed 1: 54 → 108 km/h gives 30 m/s², and the note says 30, not 7.5', () => {
    const t = S.twin(byId('e1'), 1);
    assert.deepStrictEqual(t.changed, ['54 → 108']);
    assert.match(t.problem, /108 km\/h/);
    assert.strictEqual(t.answer_text, '30 m/s²');
    // u = 30 m/s, v = 0, s = 15 m: a = (0 − 30²) / (2 × 15) = −30 m/s²
    const b = S.build({ ...t.item, expect: null });
    assert.ok(b.ok, b.errors && b.errors.join('; '));
    const ans = b.moves.find(m => m.kind === 'answer');
    assert.match(ans.text, /-30/);
    assert.strictEqual(ans.note, 'The retardation is $30$ m/s².');
    const shown = V.twinWorked(b) + V.hintsFor(t.item, b).map(h => h.text).join(' ') + t.choices.find((c, i) => i === t.answer).text;
    assert.ok(!numbers(shown).includes(7.5), `7.5 still shown: ${plain(shown)}`);
    assert.ok(numbers(V.twinWorked(b)).includes(30));
});

test('the stored question still says 7.5', () => {
    const b = S.build(byId('e1'));
    assert.strictEqual(b.moves.find(m => m.kind === 'answer').note, 'The retardation is $7.5$ m/s².');
});

test('a ratio in words is not carried into a twin that changes the ratio (n3: 60 → 150 km/h)', () => {
    const it = byId('n3');
    const seeds = [1, 2, 3, 4, 5, 6].map(s => S.twin(it, s)).filter(t => t.problem);
    const changedSpeed = seeds.find(t => t.changed.some(c => c.startsWith('60 →')));
    assert.ok(changedSpeed, 'expected a twin that changes the second speed');
    const b = S.build({ ...changedSpeed.item, expect: null });
    const text = V.twinWorked(b);
    assert.doesNotMatch(plain(text), /double|four times|8 × 4/i);
    // the plan question names the new speed
    assert.match(changedSpeed.item.plan.prompt, new RegExp(changedSpeed.changed[0].split(' → ')[1] + ' km/h'));
});

test('every twin of every numerical sample: no text keeps a number that moved', () => {
    for (const it of items.filter(x => x.kind === 'numerical')) {
        for (const seed of [1, 2, 3]) {
            const t = S.twin(it, seed);
            if (!t.problem) continue;
            const b = S.build({ ...t.item, expect: null });
            assert.ok(b.ok, `${it.id}~${seed}: ${b.errors && b.errors.join('; ')}`);
            const moved = t.changed.map(c => Number(c.split(' → ')[0]));
            const texts = JSON.stringify(['answer_note', 'insight', 'situation', 'plan', 'check'].map(k => t.item[k]))
                + (t.item.given || []).map(g => JSON.stringify(g.ask || '') + (g.from || '')).join(' ')
                + V.twinWorked(b) + V.hintsFor(t.item, b).map(h => h.text).join(' ');
            // an old value may still appear only as a quantity of the twin itself: in its question or its answer
            const Q = globalThis.QXMath.qty;
            const conv = (t.item.stages || []).flatMap(st => Object.values(st.given || {})).map(v => Q.qty(v)).filter(Boolean)
                .flatMap(q => { const u = Q.SYSTEMS.SI[Q.dimKey(Q.UNITS[q.unit].dim)]; return [Q.val(q.v), u ? Q.val(Q.inUnit(q, u).v) : NaN]; });
            const own = new Set([...numbers(t.problem), ...numbers(t.answer_text), ...conv.map(x => +Math.abs(x).toPrecision(4))]);
            const stale = moved.filter(n => n > 12 && numbers(texts).includes(n) && !own.has(n));
            assert.deepStrictEqual(stale, [], `${it.id}~${seed} still shows ${stale}`);
        }
    }
});
