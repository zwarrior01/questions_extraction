// Stage 2 families (2026-10-10): XY-CONST and PROJ-CONSTRAINED. Each review requirement has a test on the served pool.
// node --test experiments/notes_gen/tests/qb_stage2.test.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const fs = require('fs');

const NOTES = path.resolve(__dirname, '../../../frontend/notes');
const QX = require(path.join(NOTES, 'qb-core.js'));
require(path.join(NOTES, 'qb-generic.js'));
const T = id => JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/templates', id + '.json'), 'utf8'));
const POOL = id => JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/instances', id + '.json'), 'utf8')).instances;
const XY = 'phys11.mip.xy_const.v1', PC = 'phys11.mip.proj_constrained.v1';
const near = (a, b) => Math.abs(a - b) < 1e-9 * Math.max(1, Math.abs(b));

test('both families are in review, stored checks pass, and a fresh check agrees', () => {
    for (const id of [XY, PC]) {
        const t = T(id);
        assert.strictEqual(t.status, 'in_review');
        assert.match(JSON.stringify(t.syllabus), /provisional/i, `${id}: syllabus alignment labelled provisional`);
        for (const i of POOL(id)) {
            assert.strictEqual(i.status, 'in_review');
            assert.deepStrictEqual(i.checks.filter(c => !c.ok).map(c => c.id), [], i.id);
            assert.deepStrictEqual(QX.checkInstance(t, i).filter(c => !c.ok).map(c => c.id), [], `${i.id} (re-checked)`);
        }
    }
});

test('XY-CONST: every stem states the starting point; the displacement question asks from where it started', () => {
    const pool = POOL(XY);
    pool.forEach(i => assert.match(i.question.stem, /At \$t = 0\$ it is at (the point )?\$\(-?[\d.]+, -?[\d.]+\)/, i.id));
    pool.filter(i => i.variant === 'displacement').forEach(i => {
        assert.match(i.question.ask, /from where it was at \$t = 0\$/);
        const v = i.values;
        assert.ok(near(i.answer.value, Math.hypot(v.x - v.x0, v.y - v.y0)), `${i.id}: displacement, not distance from the origin`);
        assert.ok(i.wrong_answers.some(w => w.id === 'from_origin') || !near(Math.hypot(v.x, v.y), i.answer.value));
    });
});

test('XY-CONST: "moving parallel to an axis" happens at a positive time, when the other component is zero', () => {
    POOL(XY).filter(i => i.variant === 'parallel').forEach(i => {
        const v = i.values, axis = i.params.axis;
        assert.ok(v.t_star > 0, i.id);
        const comp = axis === 'par_y' ? v.ux + v.ax * v.t_star : v.uy + v.ay * v.t_star;
        assert.ok(Math.abs(comp) < 1e-9, `${i.id}: the ${axis === 'par_y' ? 'x' : 'y'} velocity is zero then`);
    });
    assert.strictEqual(new Set(POOL(XY).filter(i => i.variant === 'parallel').map(i => i.params.axis)).size, 2, 'both axes asked');
});

test('XY-CONST spot the error: the axes are independent, so an x mistake leaves y alone and only the line is corrected', () => {
    const spot = POOL(XY).filter(i => i.variant === 'spot_error');
    assert.ok(new Set(spot.map(i => i.fault.line)).size >= 2, 'the faulty line is not always the same line');
    spot.forEach(i => {
        const axis = i.fault.part.split('.')[1];
        assert.deepStrictEqual(i.steps.map(s => s.id), ['which', 'fix'], `${i.id}: no final step the fault does not reach`);
        assert.strictEqual(i.answer.target, axis);
        assert.ok(near(i.answer.value, i.values[axis]));
        assert.doesNotMatch(i.question.ask, /coordinates\./, 'the ask matches what is checked');
    });
});

test('PROJ-CONSTRAINED: g and assumptions are stated; the obstacle is met during the flight', () => {
    const pool = POOL(PC);
    pool.forEach(i => {
        assert.match(i.question.stem, /take \$g = 10\\ \\text\{m\/s\}\^2\$/, i.id);
        assert.match(i.question.stem, /level ground|ground level/, i.id);
        assert.match(i.question.stem, /air resistance/, i.id);
    });
    pool.filter(i => i.variant === 'clear').forEach(i => {
        const v = i.values, T_ = 2 * v.u * v.sin / v.g;
        assert.ok(v.tw > 0 && v.tw < T_, `${i.id}: reaches the obstacle at ${v.tw} s, before landing at ${T_} s`);
        assert.ok(v.D < v.Rfull && v.yw > 0);
        const y = v.u * v.sin * v.tw - 0.5 * v.g * v.tw ** 2;
        assert.ok(near(v.yw, y) && near(v.yw_alt, y), `${i.id}: both paths give the same height`);
        assert.strictEqual(i.answer.options[0], y > v.Hw ? 'over' : 'hits');
    });
});

test('PROJ-CONSTRAINED: both outcomes at the obstacle, and two, one and no angles, in each setting', () => {
    const pool = POOL(PC);
    for (const ctx of ['football', 'hose']) {
        assert.deepStrictEqual([...new Set(pool.filter(i => i.variant === 'clear' && i.context === ctx).map(i => i.answer.options[0]))].sort(), ['hits', 'over'], ctx);
        assert.deepStrictEqual([...new Set(pool.filter(i => i.variant === 'possible' && i.context === ctx).map(i => i.answer.options[0]))].sort(), ['none', 'one', 'two'], ctx);
    }
    pool.filter(i => i.variant === 'possible').forEach(i => {
        const r = i.values.Rgiven / (i.values.u ** 2 / i.values.g);
        assert.strictEqual(i.answer.options[0], r < 1 - 1e-12 ? 'two' : Math.abs(r - 1) < 1e-12 ? 'one' : 'none', i.id);
        assert.match(i.question.stem, /between \$0\^\\circ\$ and \$90\^\\circ\$/);
    });
});

test('PROJ-CONSTRAINED: the inverse question gives both angles, which add to 90 degrees and give the stated range', () => {
    POOL(PC).filter(i => i.variant === 'two_angles').forEach(i => {
        const v = i.values, rad = Math.PI / 180;
        assert.ok(v.th_low > 0 && v.th_low < 45 && near(v.th_low + v.th_high, 90), i.id);
        [v.th_low, v.th_high].forEach(th => assert.ok(near(v.u ** 2 * Math.sin(2 * th * rad) / v.g, v.Rgiven), `${i.id}: ${th}°`));
        assert.match(i.review.answer_line, /\\theta_1 = [\d.]+\^\\circ\$ or \$\\theta_2 = [\d.]+\^\\circ/);
        assert.match(i.question.stem, /between \$0\^\\circ\$ and \$90\^\\circ\$/);
        const high = i.steps.find(s => s.id === 'high').parts[0];
        assert.ok(high.mistakes.some(m => /180/.test(m.say)), 'the 180° − θ slip is explained');
    });
    assert.strictEqual(new Set(POOL(PC).filter(i => i.variant === 'two_angles').map(i => i.params.case)).size, 4, 'different angle pairs');
});
