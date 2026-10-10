// Stage 1 fixes (2026-10-10): each reviewed problem has a test on the NEW version; old versions stay as committed.
// node --test experiments/notes_gen/tests/qb_fixes.test.js
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const fs = require('fs');
const { execFileSync } = require('child_process');

const NOTES = path.resolve(__dirname, '../../../frontend/notes');
const QX = require(path.join(NOTES, 'qb-core.js'));
require(path.join(NOTES, 'qb-generic.js'));
const T = id => JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/templates', id + '.json'), 'utf8'));
const POOL = id => JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/instances', id + '.json'), 'utf8')).instances;
const positions = insts => new Set(insts.flatMap(i => i.steps.flatMap(s => s.parts.filter(p => p.kind === 'choice' && !p.multi).map(p => p.options.findIndex(o => o.correct)))));

test('older versions are untouched and listed as retired, so saved attempts can be reopened', () => {
    const changed = execFileSync('git', ['status', '--porcelain', '--', 'frontend/notes/data/qb/instances/'], { cwd: path.resolve(NOTES, '../..'), encoding: 'utf8' })
        .split('\n').filter(l => /\.v1\.json|proj_level\.v2\.json/.test(l) && !l.startsWith('??'));
    assert.deepStrictEqual(changed, [], 'no committed v1 (or projectile v2) pool file is modified');
    const idx = JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/instances/index.json'), 'utf8'));
    const retired = new Set(idx.retired.map(r => r.template));
    ['phys11.mip.proj_level@2', 'phys11.mip.va_dir@1', 'phys11.mip.vec_comp@1', 'phys11.mip.rel_vel@1', 'phys11.mip.ucm_num@1'].forEach(k => assert.ok(retired.has(k), k));
    idx.retired.forEach(r => assert.ok(fs.existsSync(path.join(NOTES, r.file)), r.file));
});

test('PROJ-LEVEL v3: the correct relation is no longer always first', () => {
    const v2 = POOL('phys11.mip.proj_level.v2'), v3 = POOL('phys11.mip.proj_level.v3');
    assert.deepStrictEqual([...positions(v2)], [0], 'v2 (as committed): always first');
    assert.ok(positions(v3).size === 3, 'v3: all three positions used');
});

test('VA-DIR v2: the circle keeps "constant speed" and asks why there is still an acceleration', () => {
    const t = T('phys11.mip.va_dir.v2');
    for (const i of POOL('phys11.mip.va_dir.v2').filter(x => x.variant === 'ucm')) {
        assert.match(i.question.stem, /constant speed/);
        assert.deepStrictEqual(i.steps.map(s => s.id), ['v', 'a', 'angle', 'why']);
        assert.strictEqual(i.answer.why, 'direction');
        assert.deepStrictEqual(QX.checkInstance(t, i).filter(c => !c.ok), []);
    }
});

test('UCM-NUM v2: the faulty line looks like a correct line, and faults are spread', () => {
    const spot = POOL('phys11.mip.ucm_num.v2').filter(i => i.variant === 'spot_error');
    assert.ok(new Set(spot.map(i => i.fault.mistake)).size >= 3);
    spot.forEach(i => assert.ok(i.checks.find(c => c.id === 'spot_layout_same').ok));
    const v1 = POOL('phys11.mip.ucm_num.v1').find(i => i.variant === 'spot_error' && i.fault.mistake === 'diameter');
    const t2 = T('phys11.mip.ucm_num.v2');
    assert.ok(QX.checkInstance(t2, { ...v1, template_version: 2 }).some(c => c.id === 'spot_layout_same' && !c.ok), 'the new check catches the v1 layout clue');
    const ride = POOL('phys11.mip.ucm_num.v2').filter(i => i.variant === 'find_a' && i.params.size === 'radius');
    ride.forEach(i => assert.ok(i.wrong_answers.length >= 2, 'a radius question keeps two wrong answers'));
});

test('REL-VEL v2: realistic swimmers; slower, equal and faster currents all appear', () => {
    const pool = POOL('phys11.mip.rel_vel.v2');
    pool.filter(i => i.context === 'swimmer').forEach(i => assert.ok(i.values.vb <= 1.5, `${i.id}: ${i.values.vb} m/s`));
    const can = pool.filter(i => i.variant === 'can_cross');
    const kinds = new Set(can.map(i => (i.values.vr < i.values.vb ? 'slower' : i.values.vr === i.values.vb ? 'equal' : 'faster')));
    assert.deepStrictEqual([...kinds].sort(), ['equal', 'faster', 'slower']);
    can.forEach(i => assert.deepStrictEqual(i.answer.options, [i.values.vr < i.values.vb ? 'yes' : 'no']));
});

test('PROJ-COMPARE v2: six different pairs, statements in both directions, a varied subset each time', () => {
    const pool = POOL('phys11.mip.proj_compare.v2');
    assert.strictEqual(new Set(pool.map(i => i.params.pair)).size, 6);
    const shown = pool.map(i => i.steps[i.steps.length - 1].parts[0].options.map(o => o.id).sort().join(','));
    assert.ok(new Set(shown).size >= 4, 'not the same statement set every time');
    pool.forEach(i => { const o = i.steps[i.steps.length - 1].parts[0].options; assert.ok(o.length === 6 && o.some(x => x.correct) && o.some(x => !x.correct)); });
});

test('VEC-COMP v2 and VEC-RESULTANT v2: variety and fuller distractors', () => {
    const comp = POOL('phys11.mip.vec_comp.v2');
    assert.ok(new Set(comp.map(i => i.params.heading)).size >= 5 && new Set(comp.map(i => i.params.angle)).size === 3);
    const sit = v => new Set(comp.filter(i => i.variant === v).map(i => JSON.stringify(i.params)));
    const both = [...sit('find_x')].filter(x => sit('find_y').has(x));
    assert.ok(both.length <= 1, `find_x and find_y share ${both.length} situations`);
    const res = POOL('phys11.mip.vec_resultant.v2');
    res.filter(i => i.variant === 'find_R' && i.params.angle === 'a90').forEach(i => assert.ok(i.wrong_answers.length >= 3, `${i.id}: ${i.wrong_answers.length}`));
    const sets = res.filter(i => i.variant === 'possible_R').map(i => i.steps[2].parts[0].options.map(o => o.id).sort().join(','));
    assert.ok(new Set(sets).size >= 4);
});
