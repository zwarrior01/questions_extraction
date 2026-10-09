// Guided solve prototype (solve-guided.js + data/solve/guided/<id>.json): the plan's numbers, the stored key and
// explanation, the recognised slips and the answer reader.   node --test experiments/notes_gen/tests/guided_solve.test.js
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const fs = require('fs');
const NOTES = path.join(__dirname, '../../../frontend/notes');
['math-core', 'math-quantity', 'math-formulas', 'figures', 'figures-phys'].forEach(f => require(path.join(NOTES, f + '.js')));
const FIG = globalThis.QXFigures;
const Q = globalThis.QXMath.qty;
const G = require(path.join(NOTES, 'solve-guided.js'));
const DIR = path.join(NOTES, 'data/solve/guided');
const plans = fs.readdirSync(DIR).filter(f => f.endsWith('.json')).map(f => JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8')));
const near = (x, y, tol = 1e-9) => Math.abs(x - y) <= tol * Math.max(1, Math.abs(y));
const parts = plan => plan.steps.flatMap(s => s.parts || []);

test('there is a plan, named after its question id', () => {
    assert.ok(plans.length >= 1);
    plans.forEach(p => assert.strictEqual(p.id, p.source.id));
});

for (const plan of plans) {
    const C = G.compute(plan);
    const final = parts(plan).find(p => p.target === 'a');

    test(`${plan.id}: four steps, the first matching every datum and the unknown`, () => {
        assert.deepStrictEqual(plan.steps.map(s => s.kind === 'match' ? 'match' : s.parts.map(p => p.target).join('+')), ['match', 'N', 'f+Fnet', 'a']);
        assert.ok(plan.data.some(d => d.unknown && d.sym === 'a'));
        plan.data.forEach(d => assert.ok(plan.source.question_text.includes(d.phrase), `phrase for ${d.sym} not in the question`));
    });

    test(`${plan.id}: the engine's answer is the stored correct option`, () => {
        const opts = plan.source.question_data.options;
        assert.deepStrictEqual(Q.matchOption(`${C.ctx.a} m/s^2`, opts, 0.001), [opts.indexOf(plan.source.correct_answer)]);
    });

    test(`${plan.id}: exactly the question's sin and cos are used, and every number of the stored explanation is reproduced`, () => {
        assert.strictEqual(C.ctx.N, 64);   // 100 − 60 × 0.6 exactly (the calculator's sin 37° would give 63.89)
        assert.strictEqual(C.ctx.Fx, 48);
        const text = plan.source.explanation.steps.map(s => s.text).join(' ');
        const stated = [...text.matchAll(/=\s*(-?\d+(?:\.\d+)?)\s*\\,?\s*\\text/g)].map(m => +m[1]);
        assert.ok(stated.length >= 4, `found ${stated}`);
        stated.forEach(x => assert.ok(Object.values(C.ctx).some(y => near(x, y)), `${x} is not one of the computed values`));
    });

    test(`${plan.id}: chain agrees with plain arithmetic from the stated data`, () => {
        const m = 10, g = 10, F = 60, mu = 0.4, s = 0.6, c = 0.8;
        const N = m * g - F * s, f = mu * N, Fnet = F * c - f;
        [['N', N], ['f', f], ['Fnet', Fnet], ['a', Fnet / m]].forEach(([k, v]) => assert.ok(near(C.ctx[k], v, 1e-12), `${k}: ${C.ctx[k]} vs ${v}`));
    });

    test(`${plan.id}: each wrong option of the original question matches a named slip`, () => {
        plan.source.question_data.options.filter(o => o !== plan.source.correct_answer).forEach(o => {
            const j = G.judge(final, String(Q.val(Q.parseOption(o).v)), C);
            assert.strictEqual(j.kind, 'match', `${o} → ${JSON.stringify(j)}`);
        });
    });

    test(`${plan.id}: slips are distinct from the answer and from each other`, () => {
        for (const [id, list] of Object.entries(C.mistakes)) {
            const t = C.ctx[id];
            // each slip lies outside its own matching window around the answer (calc_trig is close: 63.89 vs 64)
            list.forEach(m => assert.ok(Math.abs(m.value - t) > 2 * m.tol * Math.abs(t), `${id}/${m.id} is within its tolerance of the answer`));
            list.forEach((m, i) => list.slice(i + 1).forEach(n => assert.ok(Math.abs(m.value - n.value) > 0.01 * Math.abs(m.value), `${id}: ${m.id} = ${n.id}`)));
        }
    });

    test(`${plan.id}: slip feedback says what the value matches, not what the student did`, () => {
        parts(plan).forEach(p => p.mistakes.forEach(m => assert.ok(!/^You\b/.test(m.say), `${m.id}: "${m.say.slice(0, 40)}…"`)));
    });

    test(`${plan.id}: every {{number}} in the text is computed`, () => {
        const blob = JSON.stringify({ s: plan.steps, r: plan.review, h: plan.help });
        const missing = [...new Set([...blob.matchAll(/\{\{(\w+)\}\}/g)].map(m => m[1]))].filter(k => !(k in C.ctx));
        assert.deepStrictEqual(missing, []);
    });
}

test('the answer reader: exact intermediate values, two decimal places for a, units, signs', () => {
    const plan = plans.find(p => p.id.startsWith('d8c6cfe4'));
    const C = G.compute(plan), P = t => parts(plan).find(p => p.target === t);
    for (const x of ['2.24', '2.24 m/s^2', '2,24', 'a = 2.24', '224 cm/s^2', '2.240']) assert.strictEqual(G.judge(P('a'), x, C).kind, 'right', x);
    // a longer value that rounds to 2.24 at two decimal places is accepted; 2.236 also names what it may come from
    const r236 = G.judge(P('a'), '2.236', C);
    assert.strictEqual(r236.kind, 'rounds'); assert.strictEqual(r236.mistake.id, 'calc_trig');
    assert.ok(/may come from/.test(r236.mistake.say) && /correct method/.test(r236.mistake.say), 'tentative, and not called a wrong method');
    assert.deepStrictEqual(G.judge(P('a'), '2.241', C), { kind: 'rounds', x: 2.241, dp: 2, mistake: null });
    assert.strictEqual(G.judge(P('a'), '2.245', C).kind, 'close');   // rounds to 2.25 (toFixed of 2.245 → 2.25)
    // 2.2 and 2 are not precise enough; the exercise asks for two decimal places (no significant-figure rule)
    assert.deepStrictEqual(G.judge(P('a'), '2.2', C), { kind: 'precision', x: 2.2, typedDp: 1, dp: 2, why: 'as in the answer options' });
    assert.strictEqual(G.judge(P('a'), '2', C).kind, 'precision');
    // intermediate values are exact with the question's numbers: a rounded one is named, not accepted
    assert.deepStrictEqual(G.judge(P('f'), '26', C), { kind: 'precision', x: 26, typedDp: 0, dp: null, why: null });
    assert.strictEqual(G.judge(P('Fnet'), '22', C).kind, 'precision');
    assert.strictEqual(G.judge(P('f'), '25.60', C).kind, 'right');
    assert.strictEqual(G.judge(P('N'), '64.0', C).kind, 'right');
    // intermediate values with a calculator's sin 37° / cos 37°: recognised as the supplied-ratio convention, said tentatively
    assert.strictEqual(G.judge(P('N'), '63.89', C).mistake.id, 'calc_trig');
    parts(plan).forEach(p => p.mistakes.filter(m => m.id === 'calc_trig').forEach(m => assert.ok(m.convention && /may (be|come)/.test(m.say) && !/^You\b/.test(m.say), p.target)));
    assert.strictEqual(G.judge(P('f'), '25.56', C).mistake.id, 'calc_trig');
    assert.strictEqual(G.judge(P('Fnet'), '22.36', C).mistake.id, 'calc_trig');
    assert.strictEqual(G.judge(P('a'), '2.3', C).kind, 'close');
    assert.strictEqual(G.judge(P('a'), '3', C).kind, 'unknown');
    assert.strictEqual(G.judge(P('a'), '-2.24', C).kind, 'sign');
    assert.strictEqual(G.judge(P('a'), '2.24 N', C).kind, 'unit');
    assert.strictEqual(G.judge(P('a'), 'about two', C).kind, 'unreadable');
    assert.strictEqual(G.judge(P('a'), '', C).kind, 'empty');
    assert.strictEqual(G.judge(P('N'), '64 N', C).kind, 'right');
    assert.strictEqual(G.judge(P('N'), '100', C).mistake.id, 'n_mg');
    assert.strictEqual(G.judge(P('N'), '136', C).mistake.id, 'n_plus');
    assert.strictEqual(G.judge(P('N'), '52', C).mistake.id, 'n_cos');
    assert.strictEqual(G.sigFigs('0.80'), 2);
    assert.strictEqual(G.sigFigs('2.240'), 4);
});

/* ---------- the figure: one structured spec, drawn from the lesson's calculation ---------- */
const figPlan = () => JSON.parse(JSON.stringify(plans.find(p => p.id.startsWith('d8c6cfe4'))));
const allKnown = () => true;
// what the student knows after finishing the steps up to (not including) `stage`
function knownBefore(plan, stage) {
    const order = ['data', ...plan.steps.flatMap(s => (s.parts || []).map(p => p.target))];
    const firstOfStage = { N: 'N', fr: 'f', a: 'a', review: null }[stage];
    const upto = firstOfStage ? order.indexOf(firstOfStage) : order.length;
    return after => order.indexOf(after) >= 0 && order.indexOf(after) < upto;
}

test('figure: the spec is valid, and every size refers to the calculation', () => {
    const plan = figPlan(), C = G.compute(plan), chk = G.figureCheck(plan, C);
    assert.deepStrictEqual(chk.problems, []);
    plan.figure.params.forces.forEach(f => assert.match(f.mag, /^\$\w+$/, `${f.name}: a typed number`));
    assert.deepStrictEqual(FIG.validate(plan.figure.tool, G.figureParams(plan, C, 'review', allKnown)), []);
});

test('figure: the stated 37° is drawn; numbers are the lesson\'s; rounded ratios are an approximation, not an error', () => {
    const plan = figPlan(), C = G.compute(plan), p = G.figureParams(plan, C, 'review', allKnown);
    const F = p.forces.find(f => f.name === 'F');
    assert.strictEqual(F.angle, 37);
    assert.strictEqual(F.angle_mark, 'θ = 37°');
    // every number written on the figure is a lesson value
    assert.ok(p.components[0].labels[0].endsWith('= 48 N') && p.components[0].labels[1].endsWith('= 36 N'), JSON.stringify(p.components));
    const chk = G.figureCheck(plan, C);
    assert.strictEqual(chk.approximations.length, 2, chk.approximations.join('; '));
    assert.ok(chk.approximations.every(a => /given as 0\.[68] \(rounded\)/.test(a)));
    // a genuine inconsistency (cos 37° stated as 0.7) keeps the figure out
    const off = figPlan(); off.data.find(d => d.sym === 'cos').value = '0.7';
    assert.ok(G.figureCheck(off, G.compute(off)).problems.some(e => /inconsistency/.test(e)));
    // the same ratios at a different stated angle (45°) are inconsistent too
    const ang = figPlan(); ang.data.find(d => d.sym === 'th').value = '45°';
    assert.ok(G.figureCheck(ang, G.compute(ang)).problems.length > 0);
});

test('figure: the dashed component arrows are not counted as forces', () => {
    const plan = figPlan(), C = G.compute(plan), p = G.figureParams(plan, C, 'review', allKnown), r = FIG.compute('free_body', p);
    assert.ok(p.components && p.components.length === 1);
    assert.strictEqual(r.forces.length, 4);
    // the drawn resultant is the lesson's up to the ratios' rounding (F × 0.05 each way), not F cos θ + its parts again
    assert.ok(Math.abs(r.net.x - C.ctx.Fnet) < 0.2 && Math.abs(r.net.y) < 0.2, JSON.stringify(r.net));
    // a spec that also listed the parts as forces is caught
    const dbl = figPlan();
    dbl.figure.params.forces.push({ name: 'Fx', label: 'F cos θ', mag: '$Fx', dir: 'right', known_after: 'Fnet', say: 'x' });
    dbl.figure.stages.review.show.push('Fx');
    assert.ok(G.figureCheck(dbl, G.compute(dbl)).problems.some(e => /resultant/.test(e)));
});

test('figure: no unknown value, label or arrow length shows before the student finds it', () => {
    const plan = figPlan(), C = G.compute(plan), targets = ['N', 'f', 'Fnet', 'a'];
    for (const stage of ['N', 'fr', 'a', 'review']) {
        if (!plan.figure.stages[stage]) continue;
        const known = stage === 'review' ? allKnown : knownBefore(plan, stage);
        const p = G.figureParams(plan, C, stage, known), label = G.figureLabel(plan, C, stage, known);
        const svg = FIG.render('free_body', p, { id: 't', label });
        targets.filter(t => !known(t)).forEach(t => {
            const v = String(C.ctx[t]);
            assert.ok(!svg.includes(`${v} N`) && !svg.includes(`= ${v}`) && !label.includes(`(${v}`), `${stage}: ${t} = ${v} shows early`);
        });
        // unknown forces are drawn at a set length, not to scale
        p.forces.filter(f => /\?$/.test(f.label)).forEach(f => assert.strictEqual(f.mag, undefined, `${stage}: ${f.name} drawn to scale`));
        // never the final answer, no motion and no sliders
        assert.ok(!svg.includes('2.24') && !/v = /.test(svg), `${stage}: answer or motion on the figure`);
        assert.ok(!p.move && !p.build && !p.mass && !p.acceleration, `${stage}: animation or acceleration`);
    }
    const early = figPlan(); early.figure.params.forces.find(f => f.name === 'N').known_after = 'data';
    assert.ok(G.figureCheck(early, C).problems.some(e => /before the student finds N/.test(e)));
    const literal = figPlan(); literal.figure.params.forces[0].mag = 100;
    assert.ok(G.figureCheck(literal, C).problems.some(e => /refer to the calculation/.test(e)));
});

test('figure: an unsupported or failing figure is left out, never replaced', () => {
    const plan = figPlan(), C = G.compute(plan);
    delete plan.figure;
    assert.deepStrictEqual(G.figureCheck(plan, C).problems, ['this question has no figure']);
    const wrongTool = figPlan(); wrongTool.figure.tool = 'no_such_tool';
    assert.ok(G.figureCheck(wrongTool, G.compute(wrongTool)).problems.length > 0);
});

test('free_body: angle_mark and avoid_arrows are opt-in; without them the drawing is unchanged', () => {
    const base = { body: 'box', body_label: 'm', surface: { angle: 0 }, forces: [{ name: 'mg', label: 'mg', mag: 100, dir: 'down' }, { name: 'F', label: 'F', mag: 60, angle: 37 }],
        components: [{ of: 'F', axis: 0, labels: ['F cos θ', 'F sin θ'] }] };
    const plain = FIG.render('free_body', base, { id: 'x' });
    assert.ok(!/θ = 37°/.test(plain));
    const marked = FIG.render('free_body', { ...base, forces: [base.forces[0], { ...base.forces[1], angle_mark: 'θ = 37°' }] }, { id: 'x' });
    assert.ok(marked.includes('θ = 37°') && marked.includes('<path d="M'), 'arc and label drawn');
    assert.deepStrictEqual(FIG.validate('free_body', { ...base, avoid_arrows: true }), []);
    // no angle to mark along the surface or straight across it
    const along = FIG.render('free_body', { ...base, components: [], forces: [{ name: 'P', label: 'P', mag: 10, dir: 'right', angle_mark: 'α' }] }, { id: 'x' });
    assert.ok(!along.includes('>α<'));
});
