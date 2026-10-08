// New-numbers questions: a number in the record's words is moved by its ROLE, never by a global replace.
// Fixtures are local records (frontend data is not changed).
//   node --test experiments/notes_gen/tests/*.test.js
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
globalThis.window = globalThis;
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js', 'solve-build.js', 'solve-view.js']
    .forEach(f => require(path.join(NOTES, f)));
const S = globalThis.QXSolve, V = globalThis.QXSolveView, Q = globalThis.QXMath.qty;
const samples = require(path.join(NOTES, 'data', 'solve', 'samples.json'));
const sample = id => JSON.parse(JSON.stringify(samples.find(x => x.id === id)));
const twins = (item, n = 12) => [...Array(n).keys()].map(k => S.twin(item, k + 1)).filter(t => t.problem);
const given = (t, sym) => Q.qty(t.item.given.find(g => g.sym === sym).value);
const val = (t, sym) => Math.abs(Q.val(given(t, sym).v));
const answerOf = t => Math.abs(Q.val(Q.qty(t.answer_text).v));
const n = x => String(+Number(x).toPrecision(4));

test('"two forces" stays a count while the 2 kg mass (and the acceleration it gives) change by role', () => {
    // a = F / m, then v = u + at with u in km/h: the last stage changes a unit, which gives the engine its slips
    const item = { id: 'fx-forces', kind: 'numerical', title: 'fixture',
        problem: 'Two forces act on a block of mass 2 kg moving at 18 km/h, with a net force of 8 N along its motion. Find its speed after 5 s.',
        given: [{ stage: 'a', sym: 'm', value: '2 kg', from: 'mass 2 kg' }, { stage: 'a', sym: 'F', value: '8 N', from: 'net force of 8 N' },
            { stage: 'v', sym: 'u', value: '18 km/h', from: 'moving at 18 km/h' }, { stage: 'v', sym: 't', value: '5 s', from: 'after 5 s' }],
        stages: [{ id: 'a', formula: 'newton2', find: 'a', given: { m: '2 kg', F: '8 N' } },
            { id: 'v', formula: 'eq1', find: 'v', given: { u: '18 km/h', a: '$a', t: '5 s' } }],
        answer_note: 'The two forces give the 2 kg block an acceleration of 4 m/s², so after 5 s it moves at $25$ m/s.' };
    const b0 = S.build(item);
    assert.ok(b0.ok, b0.errors && b0.errors.join('; '));
    const all = twins(item);
    assert.ok(all.some(t => val(t, 'm') !== 2), `expected a twin that changes the mass: ${all.map(t => t.changed)}`);
    for (const t of all) {
        const note = t.item.answer_note, acc = val(t, 'F') / val(t, 'm');
        assert.ok(note, `${t.changed}: the note was dropped`);
        assert.strictEqual(note, `The two forces give the ${n(val(t, 'm'))} kg block an acceleration of ${n(acc)} m/s², so after ${n(val(t, 't'))} s it moves at $${n(answerOf(t))}$ m/s.`, t.changed.join());
    }
});

test('the fixed 2 in v² = u² + 2as is never treated as the 2 m distance', () => {
    const item = { id: 'fx-2as', kind: 'numerical', title: 'fixture', answer_as: 'magnitude',
        problem: 'A cart moving at 4 m/s slows uniformly to rest over 2 m. Find its retardation.',
        given: [{ sym: 'u', value: '4 m/s', from: 'moving at 4 m/s' }, { sym: 'v', value: '0 m/s', from: 'to rest', hidden: true },
            { sym: 's', value: '2 m', from: 'over 2 m' }],
        stages: [{ id: 'a', formula: 'eq3', find: 'a', given: { u: '4 m/s', v: '0 m/s', s: '2 m' } }],
        insight: 'Put $v = 0$ in $v^2 = u^2 + 2as$: the cart stops in 2 m, so the retardation is $4$ m/s².' };
    assert.ok(S.build(item).ok, S.build(item).errors);
    const all = twins(item);
    assert.ok(all.some(t => val(t, 's') !== 2), 'expected a twin that changes the distance');
    for (const t of all) {
        const ins = t.item.insight;
        assert.ok(ins, `${t.changed}: insight dropped`);
        assert.ok(ins.includes('$v^2 = u^2 + 2as$') && ins.includes('$v = 0$'), `${t.changed}: formula changed: ${ins}`);
        assert.ok(ins.includes(`stops in ${n(val(t, 's'))} m`), `${t.changed}: ${ins}`);
        assert.ok(ins.includes(`$${n(answerOf(t))}$ m/s²`), `${t.changed}: ${ins}`);
    }
});

test('two quantities with the same value (20 m/s and 20 m) move separately, by their units', () => {
    const item = sample('n2');   // 72 km/h is 20 m/s; the distance is 20 m
    item.answer_note = 'At 20 m/s the car needs 20 m to stop, so the retardation is $10$ m/s².';
    const all = twins(item);
    const sChanged = all.find(t => val(t, 's') !== 20 && val(t, 'u') === 72);
    const uChanged = all.find(t => val(t, 'u') !== 72 && val(t, 's') === 20);
    assert.ok(sChanged && uChanged, 'expected one twin changing each');
    for (const t of [sChanged, uChanged]) {
        const speed = n(val(t, 'u') / 3.6), dist = n(val(t, 's'));
        assert.strictEqual(t.item.answer_note, `At ${speed} m/s the car needs ${dist} m to stop, so the retardation is $${n(answerOf(t))}$ m/s².`, t.changed.join());
    }
});

test('the same value without units cannot be told apart: the text is left out, the computed answer stays', () => {
    const item = sample('n2');
    item.answer_note = 'Both numbers are 20 here; the retardation is $10$ m/s².';
    const t = twins(item).find(x => val(x, 's') !== 20 && val(x, 'u') === 72);
    assert.strictEqual(t.item.answer_note, undefined);
    assert.ok(t.dropped.includes('answer_note'));
    const b = S.build({ ...t.item, expect: null });
    assert.match(b.moves.find(m => m.kind === 'answer').text, new RegExp(n(answerOf(t))));
});

test('"double the speed" is left out when the ratio of the speeds changes', () => {
    const t = twins(sample('n3')).find(x => x.changed.some(c => c.startsWith('60 →')));
    assert.ok(t, 'expected a twin that changes the second speed');
    for (const k of ['answer_note', 'insight']) assert.strictEqual(t.item[k], undefined, `${k}: ${t.item[k]}`);
    assert.match(V.twinWorked(S.build({ ...t.item, expect: null })), new RegExp(n(answerOf(t))));
});

test('{{answer}} and {{u}} references are filled from the computed values, in the stored question and its twin', () => {
    const item = sample('e1');
    item.answer_note = 'Starting from {{u}}, the retardation is {{answer}}.';
    const b = S.build(item);
    assert.ok(b.ok, b.errors);
    assert.strictEqual(b.moves.find(m => m.kind === 'answer').note, 'Starting from 54 km/h, the retardation is 7.5 m/s².');
    const t = S.twin(item, 1);
    const tb = S.build({ ...t.item, expect: null });
    assert.strictEqual(tb.moves.find(m => m.kind === 'answer').note, 'Starting from 108 km/h, the retardation is 30 m/s².');
});

test('an unknown reference is an error, not text shown to a student', () => {
    const item = sample('e1');
    item.answer_note = 'The answer is {{nope}}.';
    const b = S.build(item);
    assert.ok(!b.ok && b.errors.some(e => /\{\{nope\}\}/.test(e)), b.errors);
});

test('hints, diagnosis, worked answer and Reflect all use the new-numbers question', () => {
    for (const id of ['n1', 'n2', 'n3', 'trig-sym-1']) {
        const item = sample(id), base = S.build(item);
        const oldAns = Math.abs(Q.val(Q.qty(base.answer).v));
        for (const t of twins(item, 3)) {
            const b = S.build({ ...t.item, expect: null }), ans = answerOf(t), label = `${id} ${t.changed}`;
            // the marked option, the worked answer and the last hint (the substitution) give one value
            assert.strictEqual(Math.abs(Q.val(Q.qty(t.choices[t.answer].text).v)), ans, label);
            assert.match(V.twinWorked(b), new RegExp(`${n(ans)}`), label);
            // no hint states an old given that the twin changed (as a whole number, not a digit inside 288)
            const hintNums = new Set((V.hintsFor(t.item, b).map(h => h.text).join(' ').match(/\d+(?:\.\d+)?/g) || []).map(Number));
            // its own numbers: the question's, and its givens in SI (72 km/h is also 20 m/s)
            const own = new Set([...(t.problem.match(/\d+(?:\.\d+)?/g) || []).map(Number),
                ...t.item.stages.flatMap(st => Object.values(st.given)).map(v => Q.qty(v)).filter(Boolean)
                    .map(q => { const u = Q.SYSTEMS.SI[Q.dimKey(Q.UNITS[q.unit].dim)]; return u ? +Math.abs(Q.val(Q.inUnit(q, u).v)).toPrecision(4) : NaN; })]);
            for (const c of t.changed) { const old = Number(c.split(' → ')[0]); assert.ok(!hintNums.has(old) || own.has(old), `${label}: a hint still says ${old}`); }
            // a wrong option's diagnosis is the slip the engine made with THESE numbers
            t.choices.forEach((c, k) => { if (k !== t.answer) assert.ok(c.why, `${label}: option ${c.text} has no diagnosis`); });
            // Reflect draws the path of this question (built from its item) and its own pattern card
            assert.ok(b.skeleton.length >= 2, label);
            if (ans !== oldAns) assert.doesNotMatch(V.twinWorked(b), new RegExp(`=\\s*-?${n(oldAns)}\\b`), `${label}: old answer shown`);
        }
    }
});
