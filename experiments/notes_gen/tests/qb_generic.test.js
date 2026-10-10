// Question-bank pilot, generic template schema v2 (frontend/notes/qb-generic.js): the vector families.
// node --test experiments/notes_gen/tests/qb_generic.test.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const fs = require('fs');

const NOTES = path.resolve(__dirname, '../../../frontend/notes');
const QX = require(path.join(NOTES, 'qb-core.js'));
require(path.join(NOTES, 'qb-generic.js'));
const T = id => JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/templates', id + '.json'), 'utf8'));
const POOL = id => JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/instances', id + '.json'), 'utf8'));
const clone = x => JSON.parse(JSON.stringify(x));
const COMP = T('phys11.mip.vec_comp.v1'), RES = T('phys11.mip.vec_resultant.v1');
const failed = (t, i) => QX.checkInstance(t, i).filter(c => !c.ok).map(c => c.id);

test('the vector templates are valid, original, in review, with a level and reason per variant', () => {
    for (const t of [COMP, RES]) {
        assert.deepStrictEqual(QX.validateTemplate(t), []);
        assert.strictEqual(t.status, 'in_review');
        assert.strictEqual(t.provenance.exemplar_text_used, false);
        Object.values(t.variants).forEach(v => assert.ok(['foundational', 'intermediate', 'advanced'].includes(v.level) && v.level_why));
    }
});

test('pools: every instance passes, regenerates exactly, and has a fresh question in another context', () => {
    for (const [t, id] of [[COMP, 'phys11.mip.vec_comp.v1'], [RES, 'phys11.mip.vec_resultant.v1']]) {
        const pool = POOL(id);
        for (const i of pool.instances) {
            assert.deepStrictEqual(failed(t, i), [], i.id);
            const { checks, fresh_check, ...stored } = i;
            assert.deepStrictEqual(JSON.parse(JSON.stringify(QX.generate(t, i.variant, i.context, i.seed))), stored);
            const f = QX.freshFor(i, pool.instances, []);
            assert.ok(f && f.variant === i.variant && f.context !== i.context);
        }
        assert.ok(pool.pool_checks.every(c => c.ok) && pool.hand_reference_cases.every(h => h.ok));
    }
});

test('components: the right option is decided by the calculation, and each wrong one gets ratio or sign feedback', () => {
    const i = QX.generate(COMP, 'find_x', 'hiker', 7, { A: '500 m', angle: 't345', heading: 'W_of_N' });
    const opts = i.steps[0].parts[0].options;
    assert.deepStrictEqual(opts.filter(o => o.correct).map(o => o.id), ['mAsin']);
    assert.match(opts.find(o => o.id === 'Asin').say, /sign is not/);
    assert.match(opts.find(o => o.id === 'mAcos').say, /wrong ratio/);
    assert.strictEqual(i.answer.value, -300);
    const num = i.steps[0].parts[1];
    assert.deepStrictEqual(QX.judgeNumber(num, '-300').outcome, 'correct');
    const j = QX.judgeNumber(num, '300');
    assert.deepStrictEqual([j.outcome, j.mistake && j.mistake.id], ['retry', 'sign']);
    assert.strictEqual(QX.judgeNumber(num, '-0.3 km').outcome, 'correct', 'units converted');
    assert.ok(!num.tolerance, 'no practice tolerance on a component step');
});

test('resultant: two valid paths agree; mistakes that equal the answer at 90° are left out; tolerance only on R', () => {
    const a90 = QX.generate(RES, 'find_R', 'ropes', 9, { F1: '60 N', F2: '30 N', angle: 'a90' });
    const R = a90.steps[1].parts[0];
    assert.deepStrictEqual(R.dropped_mistakes, ['pyth', 'flip']);
    assert.ok(Math.abs(a90.alternatives[0].value - a90.answer.value) < 1e-9);
    assert.deepStrictEqual(R.tolerance, { percent: 5, modes: ['guided'] });
    const a60 = QX.generate(RES, 'find_R', 'ropes', 9, { F1: '50 N', F2: '30 N', angle: 'a60' });
    assert.strictEqual(a60.answer.display, '70.00');
    assert.strictEqual(QX.judgeNumber(a60.steps[1].parts[0], '68').outcome, 'close');
    assert.strictEqual(QX.judgeNumber(a60.steps[1].parts[0], '68', { mode: 'check' }).outcome, 'retry');
});

test('"which sizes are possible": the correct set is the calculated range; judging needs the exact set', () => {
    const i = QX.generate(RES, 'possible_R', 'tugs', 9, { F1: '5000 N', F2: '3000 N', angle: 'a90' });
    const p = i.steps[2].parts[0];
    assert.ok(p.multi);
    assert.deepStrictEqual(p.options.filter(o => o.correct).map(o => o.id).sort(), ['max', 'mid', 'min']);
    assert.strictEqual(QX.judgeChoice(p, ['min', 'mid', 'max']).kind, 'right');
    const w = QX.judgeChoice(p, ['min', 'above']);
    assert.deepStrictEqual([w.kind, w.extra, w.missing.sort()], ['wrong', ['above'], ['max', 'mid']]);
    assert.strictEqual(QX.judgeChoice(p, []).kind, 'empty');
});

test('the generic validator rejects hand-set truth in rule parts, expressions, missing levels and unlabelled limits', () => {
    const cases = [
        ['correct set by hand in a rule part', t => { t.steps.x.parts[0].options[0].correct = true; }],
        ['a formula as an expression', t => { t.chain[0].formula = 'A*cos'; }],
        ['an unknown local step', t => { t.chain[0].local = 'eval'; }],
        ['a power that is not a small whole number', t => { t.chain[0].powers = { A: 0.5 }; }],
        ['a variant without a level reason', t => { delete t.variants.find_x.level_why; }],
        ['a limit without a kind', t => { t.contexts.hiker.limits.A.kind = 'nice'; }],
        ['only one context', t => { delete t.contexts.drone; }],
        ['provenance from Exemplar text', t => { t.provenance.exemplar_text_used = true; }],
        ['an unknown figure builder', t => { t.figure.builder = 'svg_text'; }]
    ];
    for (const [what, f] of cases) { const t = clone(COMP); f(t); assert.ok(QX.validateTemplate(t).length > 0, what); }
});

test('checks catch a figure whose angle mark disagrees with the question, and a hint that gives the answer', () => {
    const i = clone(POOL('phys11.mip.vec_comp.v1').instances[0]);
    i.figure.arc.from = (i.figure.arc.from + 90) % 360;
    assert.ok(failed(COMP, i).includes('figure_matches_question'));
    const t = clone(RES); t.steps.R.parts[0].hints.push('$R = {{R}}$');
    assert.ok(failed(t, QX.generate(t, 'find_R', 'ropes', 2)).includes('unknown_not_revealed'));
});

/* ---------- batch 2: relative velocity (wording drafted by Muse, reviewed) ---------- */
const REL = T('phys11.mip.rel_vel.v1');

test('river family: valid, in review, provenance names Muse drafting and Claude review; every instance passes', () => {
    assert.deepStrictEqual(QX.validateTemplate(REL), []);
    assert.match(REL.provenance.written_by, /Muse/);
    assert.match(REL.provenance.written_by, /reviewed/);
    for (const i of POOL('phys11.mip.rel_vel.v1').instances) assert.deepStrictEqual(failed(REL, i), [], i.id);
});

test('"can it land directly opposite?": both answers occur, decided by v_r / v_b, never by hand', () => {
    const pool = POOL('phys11.mip.rel_vel.v1').instances.filter(i => i.variant === 'can_cross');
    const answers = new Set(pool.map(i => i.answer.options[0]));
    assert.deepStrictEqual([...answers].sort(), ['no', 'yes']);
    const eq = QX.generate(REL, 'can_cross', 'swimmer', 1, { d: '50 m', speeds: 'x3' });   // equal speeds: impossible
    assert.deepStrictEqual(eq.answer.options, ['no']);
    const ok = QX.generate(REL, 'can_cross', 'ferry', 1, { d: '200 m', speeds: 'b2' });
    assert.deepStrictEqual(ok.answer.options, ['yes']);
});

test('river: the shortcut fails as intended; pointing straight across drifts; aiming upstream takes longer', () => {
    const i = QX.generate(REL, 'opposite', 'ferry', 1, { d: '480 m', speeds: 'b2' });
    assert.strictEqual(i.answer.value, 160);
    const T = i.steps.find(s => s.id === 'topp').parts[0];
    assert.strictEqual(QX.judgeNumber(T, '96').mistake.id, 'straight', 'the straight-across time is a named mistake');
    const d = QX.generate(REL, 'cross_drift', 'swimmer', 1, { d: '70 m', speeds: 's3' });
    const X = d.steps.find(s => s.id === 'drift').parts[0];
    assert.strictEqual(QX.judgeNumber(X, '0').mistake.id, 'zero');
    assert.strictEqual(QX.judgeNumber(X, '42').outcome, 'correct');
});

test('figures: the heading is drawn only when the question gives it', () => {
    assert.strictEqual(QX.generate(REL, 'cross_drift', 'ferry', 2).figure.heading_deg, 90);
    assert.strictEqual(QX.generate(REL, 'opposite', 'ferry', 2).figure.heading_deg, null);
    assert.doesNotMatch(QX.renderFigure(QX.generate(REL, 'opposite', 'ferry', 2).figure, 'x'), /heading/);
});

test('choice options are shuffled per instance, so the right one moves around across a pool', () => {
    for (const id of ['phys11.mip.vec_comp.v1', 'phys11.mip.vec_resultant.v1', 'phys11.mip.rel_vel.v1']) {
        const where = new Set();
        POOL(id).instances.forEach(i => i.steps.forEach(s => s.parts.filter(p => p.kind === 'choice' && !p.multi).forEach(p => where.add(p.options.findIndex(o => o.correct)))));
        assert.ok(where.size >= 2, `${id}: the correct option is not always in one place`);
    }
});

/* ---------- batch 3: beyond the shortcut ---------- */
const HGT = T('phys11.mip.proj_height.v1'), CMP = T('phys11.mip.proj_compare.v1');

test('launch from a height: the level-ground shortcut and the negative root are named mistakes; two paths agree', () => {
    assert.deepStrictEqual(QX.validateTemplate(HGT), []);
    const i = QX.generate(HGT, 'find_T', 'cliff', 1, { u: '10 m/s', h: '27 m', angle: 't345' });
    assert.strictEqual(i.answer.display, '3.00');
    const Tp = i.steps.find(s => s.id === 'T').parts[0];
    assert.strictEqual(QX.judgeNumber(Tp, '1.2').mistake.id, 'level', '2u_y/g = 1.2 s brings it back to the launch level only');
    assert.strictEqual(QX.judgeNumber(Tp, '-1.8').mistake.id, 'other_root');
    assert.ok(Math.abs(i.alternatives[0].value - 3) < 1e-9, 'up to the top, then down');
    const flat = QX.generate(HGT, 'find_T', 'balcony', 1, { u: '5 m/s', h: '10 m', angle: 'horiz' });
    assert.ok(!flat.steps.some(s => s.id === 'uy'), 'no vertical-part step for a horizontal throw');
    assert.ok(POOL('phys11.mip.proj_height.v1').instances.filter(x => x.variant === 'find_R').every(x => x.params.angle !== 'horiz'));
    for (const x of POOL('phys11.mip.proj_height.v1').instances) assert.deepStrictEqual(failed(HGT, x), [], x.id);
});

test('comparing two launches: every instance has true and false statements, decided by calculation', () => {
    assert.deepStrictEqual(QX.validateTemplate(CMP), []);
    for (const x of POOL('phys11.mip.proj_compare.v1').instances) {
        assert.deepStrictEqual(failed(CMP, x), [], x.id);
        const st = x.steps[x.steps.length - 1].parts[0];
        assert.ok(st.multi && st.options.some(o => o.correct) && st.options.some(o => !o.correct));
    }
    const comp = QX.generate(CMP, 'compare', 'football', 1, { pair: 'comp' });
    assert.ok(comp.answer.options.includes('R_eq'), 'complementary angles, same speed: same range');
    assert.ok(!comp.answer.options.includes('T_eq'), '... but not the same time');
    const same = QX.generate(CMP, 'compare', 'fountain', 1, { pair: 'same_uy' });
    assert.deepStrictEqual(same.answer.options.slice().sort(), ['R_B', 'T_eq']);
});

/* ---------- batch 4: circular motion and error analysis ---------- */
const UCM = T('phys11.mip.ucm_num.v1');

test('circular motion: radius from a stated diameter, rpm converted, two valid paths, context limits by setting', () => {
    assert.deepStrictEqual(QX.validateTemplate(UCM), []);
    const a = QX.generate(UCM, 'find_a', 'ride', 1, { L: '8 m', size: 'diameter', v: '6 m/s', n: '10' });
    assert.strictEqual(a.answer.display, '9.00');
    const A = a.steps.find(s => s.id === 'acc').parts[1];
    assert.strictEqual(QX.judgeNumber(A, '4.5').mistake.id, 'diameter');
    const b = QX.generate(UCM, 'find_a_rpm', 'dryer', 1, { L: '0.5 m', size: 'diameter', v: '10 m/s', n: '600' });
    assert.strictEqual(b.answer.display, '985.96');
    assert.ok(Math.abs(b.alternatives[0].value - b.answer.value) < 1e-6, 'through v = ωr agrees');
    const big = QX.generate(UCM, 'find_a', 'dryer', 1, { L: '0.6 m', size: 'radius', v: '20 m/s', n: '400' });
    assert.ok(failed(UCM, big).includes('limit_context_r'), 'a 0.6 m drum radius is not a home washing machine');
    // v1 is a frozen record: its instances passed every check of their day (later checks, e.g. the spot-the-error
    // layout check added in v2, are applied to new versions only)
    for (const i of POOL('phys11.mip.ucm_num.v1').instances) assert.ok(i.checks.every(c => c.ok), i.id);
});

test('spot the error: one first wrong line, later lines carry it, the right answer never appears in the shown work', () => {
    const pool = POOL('phys11.mip.ucm_num.v1').instances.filter(i => i.variant === 'spot_error');
    assert.ok(new Set(pool.map(i => i.fault.mistake)).size >= 2, 'different faults across the pool');
    for (const i of pool) {
        const which = i.steps[0].parts[0];
        assert.deepStrictEqual(which.options.filter(o => o.correct).map(o => o.id), [`L${i.fault.line}`]);
        assert.ok(!i.worklines.join(' ').includes(i.answer.display));
        const fix = i.steps[1].parts[0];
        assert.strictEqual(QX.judgeNumber(fix, String(fix.mistakes[0].value)).mistake.id, 'copied', 'copying the student value is recognised');
        assert.deepStrictEqual(i.check_parts[0], 'which_line');
    }
    const t = clone(UCM); t.variants.spot_error.faults = t.variants.spot_error.faults.slice(0, 1);
    assert.ok(QX.validateTemplate(t).length > 0, 'at least two faults');
});

test('text: TeX like \\dfrac{d}{v_b} is never mistaken for a placeholder, and TeX outside $…$ is caught', () => {
    const i = QX.generate(REL, 'cross_drift', 'swimmer', 1, { d: '70 m', speeds: 's3' });
    assert.strictEqual(i.steps[0].parts[1].hints[1], '$t = \\dfrac{d}{v_b} = \\dfrac{ 70 }{ 2 }$');
    const t = clone(RES); t.steps.R.parts[0].hints[0] = 'With θ = {th:tex}, $\\cos\\theta = {{cth}}$.';
    assert.ok(failed(t, QX.generate(t, 'find_R', 'ropes', 2)).includes('tex_inside_math'));
});
