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
const PROJ = T('phys11.mip.proj_level.v1'), VA = T('phys11.mip.va_dir.v1');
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
    const a = POOL('phys11.mip.proj_level.v1'), b = POOL('phys11.mip.va_dir.v1');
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
    for (const i of POOL('phys11.mip.proj_level.v1').instances) {
        const targets = i.steps.flatMap(s => s.parts.filter(p => p.kind === 'number').map(p => p.target));
        if (i.variant === 'find_T') { assert.ok(!targets.includes('R') && !targets.includes('ux'), i.id); assert.strictEqual(targets[targets.length - 1], 'T'); }
        else assert.deepStrictEqual(targets.slice(-2), ['T', 'R']);
        assert.ok(!i.chain.some(c => c.id === 'R') || i.variant === 'find_R', 'the range is not even calculated for a time-of-flight question');
        // km/h questions convert first; m/s questions have no conversion step
        assert.strictEqual(i.steps[0].id === 'convert', i.params.u.endsWith('km/h'), i.id);
    }
});

test('angles are given only as exact sin/cos pairs; g and the precision are stated in every question', () => {
    for (const i of POOL('phys11.mip.proj_level.v1').instances) {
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
    const i = POOL('phys11.mip.proj_level.v1').instances.find(x => x.variant === 'find_R' && x.accepted_alternatives.some(a => a.display !== x.answer.display));
    const R = i.steps.slice(-1)[0].parts.find(p => p.kind === 'number');
    assert.strictEqual(QX.judgeNumber(R, i.answer.display).kind, 'right');
    assert.strictEqual(QX.judgeNumber(R, String(i.answer.value)).kind, 'right');
    assert.strictEqual(QX.judgeNumber(R, i.accepted_alternatives[0].display).kind, 'accepted');
    assert.strictEqual(QX.judgeNumber(R, i.wrong_answers.find(w => w.id === 'half_time').display).kind, 'match');
    assert.strictEqual(QX.judgeNumber(R, '-' + i.answer.display).kind, 'sign');
    assert.strictEqual(QX.judgeNumber(R, '12 s').kind, 'unit');
    assert.strictEqual(QX.judgeNumber(R, 'abc').kind, 'unreadable');
    assert.strictEqual(QX.judgeNumber(R, '0.001').kind, 'unknown');
    const T = POOL('phys11.mip.proj_level.v1').instances.find(x => x.variant === 'find_T' && !Number.isInteger(x.answer.value * 10)).steps.slice(-1)[0].parts.find(p => p.kind === 'number');
    assert.strictEqual(QX.judgeNumber(T, QX.round(T.value, 1).toFixed(1)).kind, 'precision');
    assert.strictEqual(QX.judgeNumber(T, `${QX.round(T.value * 1000, 0)} ms`).kind, 'right', 'a value in another unit of time is converted');
});

test('fresh checks change more than the numbers: another context (numerical) or the other motion (conceptual)', () => {
    for (const id of ['phys11.mip.proj_level.v1', 'phys11.mip.va_dir.v1']) {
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
    const launch = QX.renderFigure(POOL('phys11.mip.proj_level.v1').instances[0].figure, 'x');
    assert.doesNotMatch(launch, />\s*\d/, 'the launch figure carries no numbers');
});
