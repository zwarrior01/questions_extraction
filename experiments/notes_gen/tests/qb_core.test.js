// Question-bank pilot (frontend/notes/qb-core.js): templates, instances, checks, judging, fresh checks.
// node --test experiments/notes_gen/tests/qb_core.test.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const fs = require('fs');

const NOTES = path.resolve(__dirname, '../../../frontend/notes');
const QX = require(path.join(NOTES, 'qb-core.js'));
const { build } = require(path.resolve(__dirname, '../../qb/build_pool.js'));
const T = id => JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/templates', id + '.json'), 'utf8'));
const POOL = id => JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/instances', id + '.json'), 'utf8'));
const PROJ = T('phys11.mip.proj_level.v2'), VA = T('phys11.mip.va_dir.v1');
const clone = x => JSON.parse(JSON.stringify(x));
const failed = (t, inst) => QX.checkInstance(t, inst).filter(c => !c.ok).map(c => c.id);

test('both pilot templates are valid, original and in review', () => {
    for (const t of [PROJ, VA]) {
        assert.deepStrictEqual(QX.validateTemplate(t), []);
        assert.strictEqual(t.status, 'in_review');
        assert.strictEqual(t.provenance.origin, 'original');
        assert.strictEqual(t.provenance.exemplar_text_used, false);
        assert.strictEqual(t.provenance.derived_from_bank, false);
    }
});

test('the pools on disk are exactly what the templates generate (reproducible, byte for byte)', () => {
    const { files } = build();
    for (const [p, s] of Object.entries(files)) assert.strictEqual(fs.readFileSync(p, 'utf8'), s, path.basename(p));
});

test('pool sizes: about 20 numerical and 10 conceptual, every instance in review and passing every check', () => {
    const a = POOL('phys11.mip.proj_level.v2'), b = POOL('phys11.mip.va_dir.v1');
    assert.deepStrictEqual(a.counts, { find_T: 10, find_R: 10 });
    assert.deepStrictEqual(b.counts, { projectile: 5, ucm: 5 });
    for (const [t, pool] of [[PROJ, a], [VA, b]]) {
        for (const i of pool.instances) {
            assert.strictEqual(i.status, 'in_review');
            assert.deepStrictEqual(failed(t, i), [], i.id);
            // regenerating from (template version, variant, context, seed) gives the stored instance
            const again = QX.generate(t, i.variant, i.context, i.seed);
            const { checks, fresh_check, ...stored } = i;
            assert.deepStrictEqual(JSON.parse(JSON.stringify(again)), stored, i.id);
        }
        assert.ok(pool.pool_checks.every(c => c.ok));
        assert.ok(pool.hand_reference_cases.every(h => h.ok));
    }
});

test('each numerical variant has its own solving path; a time-of-flight question never asks for the range', () => {
    for (const i of POOL('phys11.mip.proj_level.v2').instances) {
        const targets = i.steps.flatMap(s => s.parts.filter(p => p.kind === 'number').map(p => p.target));
        if (i.variant === 'find_T') { assert.ok(!targets.includes('R') && !targets.includes('ux'), i.id); assert.strictEqual(targets[targets.length - 1], 'T'); }
        else assert.deepStrictEqual(targets.slice(-2), ['T', 'R']);
        assert.ok(!i.chain.some(c => c.id === 'R') || i.variant === 'find_R', 'the range is not even calculated for a time-of-flight question');
        // km/h questions convert first; m/s questions have no conversion step
        assert.strictEqual(i.steps[0].id === 'convert', i.params.u.endsWith('km/h'), i.id);
    }
});

test('angles are given only as exact sin/cos pairs; g and the precision are stated in every question', () => {
    for (const i of POOL('phys11.mip.proj_level.v2').instances) {
        const s = Number(i.data[1].value), c = Number(i.data[2].value);
        assert.ok(Math.abs(s * s + c * c - 1) < 1e-12);
        assert.match(i.question.text, /\$g = (10|9\.8)\\ \\text\{m\/s\}\^2\$/);
        assert.match(i.question.text, /to two decimal places/);
        assert.doesNotMatch(i.question.text, /°/, 'no degree value is stated, so no rounded trig ratio is mixed with an exact angle');
    }
});

/* ---------- broken templates and instances must be rejected ---------- */
test('validation rejects expressions, unknown operations and unsafe or inconsistent templates', () => {
    const cases = [
        ['a formula given as an expression', t => { t.chain[5].formula = '2*uy/g'; }],
        ['an unknown key on a calculation step', t => { t.chain[1].eval = 'u*r'; }],
        ['a local step that is not product, sum or convert', t => { t.chain[1].local = 'expression'; }],
        ['a change that is not "set"', t => { t.steps.T.parts[1].mistakes[0].change = { expr: 'T/2' }; }],
        ['a set value that is an operation outside the list', t => { t.steps.T.parts[1].mistakes[0].change = { set: { 'T.v': { eval: '0' } } }; }],
        ['a reference to a later step', t => { t.chain[1].in.u = '$R'; }],
        ['two correct options', t => { t.steps.uy.parts[0].options[1].correct = true; }],
        ['sin² + cos² ≠ 1', t => { t.angles[0].cos = '0.7'; }],
        ['a stem without the air-resistance assumption', t => { t.contexts.football.stem = t.contexts.football.stem.replace('Ignore air resistance and t', 'T'); }],
        ['a stem that does not state g', t => { t.contexts.sprinkler.stem = t.contexts.sprinkler.stem.replace('take $g = {g}$', 'take g as usual'); }],
        ['provenance from the question bank', t => { t.provenance.derived_from_bank = true; }],
        ['provenance using Exemplar text', t => { t.provenance.exemplar_text_used = true; }],
        ['a variant whose last step does not ask for its target', t => { t.variants.find_T.steps = ['convert', 'uy']; }]
    ];
    for (const [what, f] of cases) { const t = clone(PROJ); f(t); assert.ok(QX.validateTemplate(t).length > 0, what); }
    const va = clone(VA); va.variants.projectile.angles.push({ sin: '1', cos: '0' });
    assert.ok(QX.validateTemplate(va).length > 0, 'a vertical launch');
});

test('instance checks catch a distractor equal to the answer (sin and cos swapped in the range)', () => {
    const t = clone(PROJ);
    t.steps.R.parts[1].mistakes.push({ id: 'swap_both', change: { set: { 'uy.r': 'cos', 'ux.r': 'sin' } }, say: 'Swapping sin and cos.' });
    const i = QX.generate(t, 'find_R', 'football', 2);
    assert.ok(failed(t, i).includes('distractors_wrong'), 'complementary angles give the same range, so this "mistake" is right');
});

test('instance checks catch a wrong sign, a hint that reveals the answer, and an implausible context', () => {
    const t1 = clone(PROJ); t1.chain[3].signs.v = 1;   // landing with +u_y: T comes out 0
    assert.ok(failed(t1, QX.generate(t1, 'find_T', 'football', 2)).some(f => ['signs', 'context_limits', 'distractors_plausible'].includes(f)));
    const t2 = clone(PROJ); t2.steps.T.parts[1].hints.push('$T = {{T}}$');
    assert.ok(failed(t2, QX.generate(t2, 'find_T', 'football', 2)).includes('unknown_not_revealed'));
    const t3 = clone(PROJ); t3.contexts.sprinkler.limits.R = [100, 200];
    assert.ok(failed(t3, QX.generate(t3, 'find_R', 'sprinkler', 2)).includes('context_limits'));
    const t4 = clone(PROJ); t4.contexts.football.stem += ' The answer is {u}.';
    assert.ok(QX.validateTemplate(t4).length === 0);
});

test('conceptual checks catch a wrongly marked option and a figure whose arrowheads point backwards', () => {
    const i = clone(POOL('phys11.mip.va_dir.v1').instances[0]);
    const opts = i.steps[1].parts[0].options;
    opts.forEach(o => { o.correct = o.id === 'zero'; });
    assert.ok(QX.checkInstance(VA, i).some(c => !c.ok && c.id.startsWith('a_')));
    const j = clone(POOL('phys11.mip.va_dir.v1').instances.find(x => x.variant === 'ucm'));
    j.figure.sense = j.figure.sense === 'clockwise' ? 'anticlockwise' : 'clockwise';   // the drawing no longer matches the question
    assert.ok(QX.checkInstance(VA, j).some(c => !c.ok), 'a figure that disagrees with the stated motion is caught');
});

/* ---------- conceptual answers by rule ---------- */
test('VA-DIR: at the top the velocity is horizontal (not zero) and the speed is only momentarily not changing', () => {
    const tops = POOL('phys11.mip.va_dir.v1').instances.filter(i => i.params.phase === 'top');
    assert.ok(tops.length >= 1);
    for (const i of tops) assert.deepStrictEqual(i.answer, { v: 'horizontal_travel', a: 'down', angle: 'eq90', speed: 'momentary' });
    for (const i of POOL('phys11.mip.va_dir.v1').instances.filter(x => x.variant === 'ucm')) assert.deepStrictEqual(i.answer, { v: 'travel_tangent', a: 'to_centre', angle: 'eq90', speed: 'constant' });
    const rise = POOL('phys11.mip.va_dir.v1').instances.find(i => i.params.phase === 'rise');
    assert.deepStrictEqual([rise.answer.angle, rise.answer.speed], ['gt90', 'dec']);
    const opts = tops[0].steps[3].parts[0].options.map(o => o.id).sort();
    assert.deepStrictEqual(opts, ['constant', 'dec', 'inc', 'momentary'], 'both "not changing at this instant" and "constant throughout" are offered');
});

/* ---------- judging ---------- */
test('judgeNumber: right, rounded, accepted alternative, precision, a matched slip, sign, unit, unknown', () => {
    const i = POOL('phys11.mip.proj_level.v2').instances.find(x => x.variant === 'find_R' && x.accepted_alternatives.some(a => a.display !== x.answer.display));
    const R = i.steps.slice(-1)[0].parts.find(p => p.kind === 'number');
    assert.strictEqual(QX.judgeNumber(R, i.answer.display).kind, 'right');
    assert.strictEqual(QX.judgeNumber(R, String(i.answer.value)).kind, 'right');
    assert.strictEqual(QX.judgeNumber(R, i.accepted_alternatives[0].display).kind, 'accepted');
    assert.strictEqual(QX.judgeNumber(R, i.wrong_answers.find(w => w.id === 'half_time').display).kind, 'match');
    assert.strictEqual(QX.judgeNumber(R, '-' + i.answer.display).kind, 'sign');
    assert.strictEqual(QX.judgeNumber(R, '12 s').kind, 'unit');
    assert.strictEqual(QX.judgeNumber(R, 'abc').kind, 'unreadable');
    assert.strictEqual(QX.judgeNumber(R, '0.001').kind, 'unknown');
    const T = POOL('phys11.mip.proj_level.v2').instances.find(x => x.variant === 'find_T' && !Number.isInteger(x.answer.value * 10)).steps.slice(-1)[0].parts.find(p => p.kind === 'number');
    assert.strictEqual(QX.judgeNumber(T, QX.round(T.value, 1).toFixed(1)).kind, 'precision');
    assert.strictEqual(QX.judgeNumber(T, `${QX.round(T.value * 1000, 0)} ms`).kind, 'right', 'a value in another unit of time is converted');
});

test('fresh checks change more than the numbers: another context (numerical) or the other motion (conceptual)', () => {
    for (const id of ['phys11.mip.proj_level.v2', 'phys11.mip.va_dir.v1']) {
        const pool = POOL(id).instances;
        for (const i of pool) {
            const f = QX.freshFor(i, pool, []);
            assert.ok(f && f.id !== i.id);
            if (i.kind === 'numerical') { assert.strictEqual(f.variant, i.variant); assert.notStrictEqual(f.context, i.context); }
            else assert.notStrictEqual(f.variant, i.variant);
            assert.strictEqual(f.id, i.fresh_check);
        }
    }
});

test('figures: P is where the motion puts it, at the top it is the highest point, and nothing reveals an answer', () => {
    for (const i of POOL('phys11.mip.va_dir.v1').instances) {
        const g = QX.figureGeometry(i.figure), svg = QX.renderFigure(i.figure, 'x');
        assert.ok(g.inside(g.P));
        if (i.params.phase === 'top') assert.ok(Math.abs(g.P[1] - Math.min(...g.pts.map(p => p[1]))) < 0.5);
        assert.ok(g.arrows.every(a => a.dir[0] * a.vel[0] + a.dir[1] * a.vel[1] > 0));
        assert.doesNotMatch(svg, /\d+(\.\d+)?\s*(m\/s|N)/, 'no values on the drawing');
    }
    const launch = QX.renderFigure(POOL('phys11.mip.proj_level.v2').instances[0].figure, 'x');
    assert.doesNotMatch(launch, />\s*\d/, 'the launch figure carries no numbers');
});

/* ---------- practice tolerance (guided practice only), parsing fixes, three outcomes ---------- */
const P100 = (extra = {}) => ({ unit: 'm', value: 100, precision: { dp: 2 }, mistakes: [], tolerance: { percent: 5, modes: ['guided'] }, ...extra });
const J = (p, v, opts) => QX.judgeNumber(p, v, opts);

test('expected 100 m: correct, close enough to continue, needs another attempt', () => {
    const p = P100();
    for (const v of ['100', '100.0', '100.00', '0.1 km', '10000 cm', '+100', '1.0 × 10^2']) assert.strictEqual(J(p, v).outcome, 'correct', v);
    for (const v of ['96', '104', '95', '105']) { const j = J(p, v); assert.strictEqual(j.outcome, 'close', v); assert.strictEqual(j.reason, 'tolerance'); }
    assert.ok(Math.abs(J(p, '96').pct - 4) < 1e-9);
    for (const v of ['90', '94.9', '110']) assert.strictEqual(J(p, v).outcome, 'retry', v);
    assert.strictEqual(J(p, '100 s').reason, 'unit');
    assert.strictEqual(J(p, '-100').reason, 'sign');
});

test('the declared half-up rounding rule is kept: 100.005 is not correct for 100.00, but can be close', () => {
    assert.strictEqual(J(P100(), '100.005').outcome, 'close');
    assert.strictEqual(J(P100(), '99.995').outcome, 'correct');
    assert.strictEqual(J(P100({ tolerance: undefined }), '100.005').outcome, 'retry', 'no tolerance: not accepted');
});

test('too few decimal places continues only within the practice tolerance, and is close, never correct', () => {
    const T = { unit: 's', value: 2.4489795918367347, precision: { dp: 2 }, mistakes: [], tolerance: { percent: 5, modes: ['guided'] } };
    const j = J(T, '2.4');
    assert.deepStrictEqual([j.outcome, j.reason], ['close', 'precision']);
    assert.strictEqual(J({ ...T, tolerance: { percent: 1, modes: ['guided'] } }, '2.4').outcome, 'retry', '2% off is outside a 1% tolerance');
    assert.strictEqual(J({ ...T, tolerance: undefined }, '2.4').outcome, 'retry');
});

test('tolerance applies only in its modes: never in a fresh question, and never where the step has none', () => {
    assert.strictEqual(J(P100(), '96', { mode: 'check' }).outcome, 'retry');
    assert.strictEqual(J(P100({ tolerance: undefined }), '96').outcome, 'retry');
    const v2 = POOL('phys11.mip.proj_level.v2').instances;
    for (const i of v2) for (const s of i.steps) for (const p of s.parts.filter(x => x.kind === 'number')) {
        assert.strictEqual(!!p.tolerance, ['T.T', 'R.R'].includes(p.id), `${i.id} ${p.id}`);
        if (p.tolerance) assert.deepStrictEqual(p.tolerance, { percent: 5, modes: ['guided'] });
    }
});

test('a known conceptual mistake inside 5% is still "needs another attempt" (real instance: u instead of u cos θ)', () => {
    const i = POOL('phys11.mip.proj_level.v2').instances.find(x => x.variant === 'find_R' && x.params.u === '18 m/s' && x.params.angle === 't7_24');
    const R = i.steps.find(s => s.id === 'R').parts.find(p => p.kind === 'number');
    const m = R.mistakes.find(x => x.id === 'unresolved_R');
    assert.ok(QX.pctDiff(m.value, R.value) < 5, 'the mistake really is within 5%');
    const j = J(R, m.value.toFixed(2));
    assert.deepStrictEqual([j.outcome, j.reason, j.mistake.id], ['retry', 'mistake', 'unresolved_R']);
    // a value between the two, nearer the mistake and within 5% of it, is also not passed as close
    const between = (R.value + 3 * m.value) / 4;
    assert.strictEqual(J(R, between.toFixed(2)).outcome, 'retry');
    // nearer the expected answer: close
    assert.strictEqual(J(R, ((3 * R.value + m.value) / 4).toFixed(2)).outcome, 'close');
});

test('follow-through: the right relation on the student\'s own earlier close value is close, not correct', () => {
    const i = POOL('phys11.mip.proj_level.v2').instances.find(x => x.variant === 'find_R' && x.context === 'sprinkler' && x.params.u === '7 m/s');
    const T = i.steps.find(s => s.id === 'T').parts.find(p => p.kind === 'number'), R = i.steps.find(s => s.id === 'R').parts.find(p => p.kind === 'number');
    assert.strictEqual(J(T, '0.83').outcome, 'close');
    const cv = QX.carriedValue(i, R, { T: 0.83 });
    assert.ok(Math.abs(cv - 5.6 * 0.83) < 1e-12);
    const j = J(R, '4.65', { carried: [{ value: cv, own: { T: 0.83 } }] });
    assert.deepStrictEqual([j.outcome, j.reason], ['close', 'carried']);
    assert.strictEqual(J(R, '4.80', { carried: [{ value: cv }] }).outcome, 'correct');
    assert.strictEqual(J(R, '4.82', { carried: [{ value: cv }] }).outcome, 'correct', 'with the corrected 0.86 s (fair rounding)');
    assert.strictEqual(J(R, '6.10', { carried: [{ value: cv }] }).outcome, 'retry');
});

test('near zero: an explicit absolute tolerance in the step\'s units; percentages are not used there', () => {
    const v0 = { unit: 'm/s', value: 0, precision: { dp: 2 }, mistakes: [], tolerance: { percent: 5, modes: ['guided'], absolute: 0.05, near_zero_below: 0.1 } };
    assert.strictEqual(J(v0, '0').outcome, 'correct');
    assert.strictEqual(J(v0, '0.04').outcome, 'close');
    assert.strictEqual(J(v0, '0.2').outcome, 'retry');
    assert.strictEqual(J({ ...v0, tolerance: { percent: 5, modes: ['guided'] } }, '0.04').outcome, 'retry', 'no absolute tolerance: nothing is close to zero');
    const t = clone(PROJ); t.steps.T.parts[1].tolerance = { percent: 5, near_zero_below: '0.1 s' };
    assert.ok(QX.validateTemplate(t).length > 0, 'near_zero_below without absolute is rejected');
    const t2 = clone(PROJ); t2.steps.T.parts[1].tolerance = { percent: 5, absolute: '0.05 m' };
    assert.ok(QX.validateTemplate(t2).length > 0, 'an absolute tolerance in the wrong units is rejected');
});

test('tolerance settings: per step override or off; out-of-range or unknown settings are rejected', () => {
    const on = clone(PROJ); on.steps.T.parts[1].tolerance = { percent: 2 };
    assert.deepStrictEqual(QX.validateTemplate(on), []);
    assert.strictEqual(QX.generate(on, 'find_T', 'football', 2).steps.find(s => s.id === 'T').parts[1].tolerance.percent, 2);
    const off = clone(PROJ); off.steps.T.parts[1].tolerance = { off: true };
    assert.ok(!QX.generate(off, 'find_T', 'football', 2).steps.find(s => s.id === 'T').parts[1].tolerance);
    for (const bad of [{ percent: 0 }, { percent: 50 }, { percent: 5, eval: 'x' }, 'everything']) {
        const t = clone(PROJ); t.steps.T.parts[1].tolerance = bad;
        assert.ok(QX.validateTemplate(t).length > 0, JSON.stringify(bad));
    }
    const t = clone(PROJ); t.practice_tolerance.modes = ['exam'];
    assert.ok(QX.validateTemplate(t).length > 0);
});

test('parsing: grouped numbers, a leading plus, decimal commas; a missing policy is reported, never a crash', () => {
    const m = { unit: 'm', value: 100000, precision: { exact: true }, mistakes: [] };
    for (const v of ['1,00,000', '100,000', '1,00,000 m', '100 km']) assert.strictEqual(J(m, v).outcome, 'correct', v);
    assert.strictEqual(QX.parseEntry('2,45', 'm').x, 2.45);
    assert.strictEqual(QX.parseEntry('12,345.6 m', 'm').x, 12345.6);
    assert.strictEqual(QX.parseEntry('+ 3.5', 'm').x, 3.5);
    assert.strictEqual(J({ unit: 'm', value: 100, mistakes: [] }, '100').outcome, 'invalid');
    assert.strictEqual(J(undefined, '100').outcome, 'invalid');
});

test('every v2 instance: the answer is correct, every named mistake is "retry", and the policy is recorded', () => {
    for (const i of POOL('phys11.mip.proj_level.v2').instances) {
        for (const id of ['expected_judged_correct', 'tolerance_policy', 'mistakes_never_close']) assert.ok(i.checks.find(c => c.id === id).ok, `${i.id} ${id}`);
    }
});
