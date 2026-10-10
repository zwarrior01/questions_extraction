/* Guided solve: one question, taught in four steps (prototype, solve-guided.html).

   A teaching plan (data/solve/guided/<question id>.json) holds the stored question row and what a teacher would say:
   the data to match, the steps, hints, worked lines, optional help and the slips worth naming. Code computes every number:
     chain     each quantity from a formula of math-formulas.js, run through QXMath.run('formula'), or a local step
               (product, sum, convert) on the question's own numbers with the engine's exact arithmetic
     mistakes  a changed chain ("N.L": "0 N" = no lift from the pull; "sign"; one of a formula's own slips), so a
               wrong value is compared with what that slip would give, never with a number typed into the plan.
               A match only says the value equals that slip's result; the page words it that way.
   Text uses {{id}} for a computed or given number. The page is static: it reads two JSON files and writes nothing.

   QXGuided.compute(plan) → {ctx, mistakes}; QXGuided.judge(part, input, computed); QXGuided.mount(el, plan). */
(function (root) {
    'use strict';
    const M = root.QXMath || (typeof require !== 'undefined' ? require('./math-core.js') : null);
    if (!M) throw new Error('load math-core.js, math-quantity.js and math-formulas.js first');
    const Q = M.qty;

    /* ---------- numbers ---------- */
    const val = x => Q.val(x);
    const fmt = x => { const s = String(Number(Number(x).toPrecision(4))); return s === '-0' ? '0' : s; };

    function runChain(plan, change) {
        const set = (change && change.set) || {}, sign = (change && change.sign) || {}, slip = change && change.slip;
        const data = {};
        plan.data.filter(d => !d.unknown && !d.display_only).forEach(d => {
            const q = Q.qty(d.value);
            if (!q) throw new Error(`data ${d.sym}: cannot read "${d.value}"`);
            data[d.sym] = q;
        });
        const out = {};
        const ref = r => (r.startsWith('$') ? out[r.slice(1)] : data[r] || Q.qty(r));
        for (const s of plan.chain) {
            const inp = {};
            for (const [k, r] of Object.entries(s.in)) {
                const q = ref(set[`${s.id}.${k}`] || r);
                if (!q) throw new Error(`${s.id}: no value for ${k} (${r})`);
                inp[k] = q;
            }
            if (s.local === 'product') {   // F × (a ratio the question states); optional whole-number powers: v² / r = {v: 2, r: -1}
                const pw = s.powers || {};
                out[s.id] = { v: Object.entries(inp).reduce((acc, [k, q]) => {
                    const n = pw[k] == null ? 1 : pw[k];
                    for (let i = 0; i < Math.abs(n); i++) acc = n > 0 ? Q.R.mul(acc, q.v) : Q.R.div(acc, q.v);
                    return acc;
                }, Q.num('1')), unit: Q.unitKey(s.unit) };
            } else if (s.local === 'sum') {   // N = mg − F sin θ: signed terms of one unit
                out[s.id] = { v: Object.entries(inp).reduce((acc, [k, q]) => Q.R.add(acc, Q.R.mul(Q.num(String(sign[`${s.id}.${k}`] || s.signs[k])), q.v)), Q.num('0')), unit: Q.unitKey(s.unit) };
            } else if (s.local === 'convert') {   // 72 km/h → 20 m/s: the one input in the step's unit, exactly
                out[s.id] = Q.inUnit(inp.q, Q.unitKey(s.unit));
            } else if (s.local === 'sqrt') {
                const unit = Q.UNITS[Q.unitKey(s.unit)], q = inp.q, source = Q.UNITS[q.unit];
                if (!unit || !source || !source.dim.every((d, i) => d === 2 * unit.dim[i])) throw new Error(`${s.id}: square root units`);
                const v = val(q.v);
                if (v < 0) throw new Error(`${s.id}: negative radicand`);
                out[s.id] = { v: Q.num(String(Math.sqrt(v * val(source.f)) / val(unit.f))), unit: Q.unitKey(s.unit) };
            } else if (s.local === 'norm2' || s.local === 'angle2') {
                // Named vector operations, with compatible input units; never an expression from a template.
                const a = inp.x, source = Q.UNITS[a.unit], other = Q.UNITS[inp.y.unit], target = Q.UNITS[Q.unitKey(s.unit)];
                if (!source || !other || !target || !source.dim.every((d, i) => d === other.dim[i])) throw new Error(`${s.id}: incompatible vector component units`);
                if (s.local === 'norm2' && !source.dim.every((d, i) => d === target.dim[i])) throw new Error(`${s.id}: incompatible magnitude unit`);
                if (s.local === 'angle2' && Q.unitKey(s.unit) !== '°') throw new Error(`${s.id}: direction must use degrees`);
                const b = Q.inUnit(inp.y, a.unit);
                if (!b) throw new Error(`${s.id}: incompatible vector components`);
                const x = val(a.v), y = val(b.v);
                if (s.local === 'angle2' && x === 0 && y === 0) throw new Error(`${s.id}: zero vector has no direction`);
                const q = s.local === 'norm2' ? Q.qty(`${Math.hypot(x, y)} ${a.unit}`)
                    : Q.qty(`${Math.atan2(y, x) * 180 / Math.PI} °`);
                out[s.id] = Q.inUnit(q, Q.unitKey(s.unit));
            } else if (slip && slip.step === s.id) {
                const F = Q.FORMULAS[s.formula], hit = Q.formulaSlips(F, s.find).find(x => x[0].includes(slip.match));
                if (!hit) throw new Error(`${s.id}: ${s.formula} has no slip matching "${slip.match}"`);
                out[s.id] = { v: hit[1](Object.fromEntries(Object.entries(inp).map(([k, q]) => [k, q.v]))), unit: Q.unitKey(s.unit) };
            } else {
                out[s.id] = M.run('formula', { formula: s.formula, find: s.find, given: inp, want: s.unit }).value;
            }
        }
        return out;
    }
    const valueOf = (plan, base, change, id) => change && change.value_of ? val(base[change.value_of].v) : val(runChain(plan, change)[id].v);

    function compute(plan) {
        const base = runChain(plan, null), ctx = {};
        plan.data.filter(d => !d.unknown).forEach(d => { const q = Q.qty(d.value); if (q) ctx[d.sym] = val(q.v); });
        Object.entries(base).forEach(([k, q]) => { ctx[k] = val(q.v); });
        Object.entries(plan.derived || {}).forEach(([k, d]) => { ctx[k] = valueOf(plan, base, d.change, d.of); });
        const mistakes = {};
        plan.steps.forEach(s => (s.parts || []).forEach(p => {
            mistakes[p.target] = (p.mistakes || []).map(m => ({ id: m.id, say: m.say, tol: m.tol || 0.005, convention: !!m.convention, value: valueOf(plan, base, m.change, p.target) }));
        }));
        return { ctx, base, mistakes };
    }
    const fill = (text, ctx) => String(text).replace(/\{\{(\w+)\}\}/g, (all, k) => (k in ctx ? fmt(ctx[k]) : all));

    /* ---------- reading and judging a typed answer ----------
       part.precision says what counts as right:
         {exact: true}  the value comes out exactly from the question's numbers (N = 64, f = 25.6): only that value
         {dp: 2}        the exercise asks for two decimal places (a = 2.24, as in the answer options); a longer value
                        that rounds to it ("2.236") is accepted ("rounds"), with what it may come from, said tentatively
       A value that is the answer with fewer decimal places ("2.2", "26") is not precise enough, never accepted.
       No significant-figure rule: the data are not all given to the same number of figures. */
    // significant figures as typed: "2.2" → 2, "2.240" → 4, "64" → 2, "0.80" → 2
    function sigFigs(s) {
        const m = String(s).replace(/^[-+]/, '').match(/^(\d*)(?:\.(\d*))?/);
        const int = (m[1] || '').replace(/^0+/, ''), dec = m[2];
        if (dec == null) return Math.max(1, int.replace(/0+$/, '').length);
        return int ? int.length + dec.length : Math.max(1, dec.replace(/^0+/, '').length);
    }
    const decimals = s => ((String(s).split('.')[1] || '').length);
    const near = (x, y, rel) => Math.abs(x - y) <= rel * Math.abs(y) + 1e-9;
    const roundDp = (y, n) => Number(y.toFixed(n));
    // the fewest decimal places that show y exactly (64 → 0, 25.6 → 1, 2.24 → 2)
    const exactDp = y => { for (let n = 0; n < 10; n++) if (Math.abs(roundDp(y, n) - y) < 1e-9) return n; return 10; };
    function judge(part, input, computed) {
        const target = computed.ctx[part.target], want = Q.unitKey(part.unit), prec = part.precision || { exact: true };
        let s = String(input || '').trim().replace(/\s+/g, ' ');
        if (!s) return { kind: 'empty' };
        s = s.replace(/^[^=\d-]{1,12}=\s*/, '').replace(/(\d),(\d)/g, '$1.$2').replace(/\bm\/s2\b|ms\^?-2|m\s*s\^?-2/i, 'm/s^2');
        const numText = (s.match(/^-?\d*\.?\d+/) || [''])[0];
        const q = Q.qty(s);
        if (!q || !numText) return { kind: 'unreadable' };
        let x;
        if (q.unit === '') x = val(q.v);
        else if (Q.UNITS[q.unit] && Q.dimKey(Q.UNITS[q.unit].dim) === Q.dimKey(Q.UNITS[want].dim)) x = val(Q.inUnit(q, want).v);
        else return { kind: 'unit', unit: Q.label(q.unit) || q.unit };
        if (near(x, target, 1e-9)) return { kind: 'right', x };
        // a rounded approximation: as typed (same unit), fewer decimals than needed, and equal to the answer rounded that far
        const typedDp = q.unit === '' || q.unit === want ? decimals(numText) : null, need = prec.dp != null ? prec.dp : exactDp(target);
        const slip = (computed.mistakes[part.target] || []).find(k => near(x, k.value, k.tol) && !near(k.value, target, k.tol));
        if (prec.dp != null && (typedDp == null || typedDp > prec.dp) && roundDp(x, prec.dp) === roundDp(target, prec.dp)) return { kind: 'rounds', x, dp: prec.dp, mistake: slip || null };
        if (typedDp != null && typedDp < need && x === roundDp(target, typedDp)) return { kind: 'precision', x, typedDp, dp: prec.dp != null ? prec.dp : null, why: prec.why || null };
        if (slip) return { kind: 'match', x, mistake: slip };
        if (near(-x, target, 0.005)) return { kind: 'sign', x };
        if (near(x, target, 0.1)) return { kind: 'close', x };
        return { kind: 'unknown', x };
    }

    /* ---------- the figure: one structured spec (plan.figure), drawn in stages ----------
       plan.figure = {tool, params, stages, expect_net}: a tool from the figure catalogue and its params, as a model
       selects them. Every size is a reference to the calculation ("$N"); the page, not the spec, decides what may be
       written on the drawing: a force's value appears, and an unknown force is drawn to scale, only once the student
       has found it (known_after: "data" or a part's target). The drawing is schematic: a force at an angle the question
       states is drawn at that angle (angle: {stated}); every number on it is the lesson's. figureCheck() compares the
       drawing with the calculation before it is ever shown: a difference within the rounding of the question's ratios
       (sin 37° given as 0.6) is a geometric approximation and is listed; a larger one is an inconsistency, and the
       figure is left out (the step works from the text alone). */
    const refOf = r => (typeof r === 'string' && r[0] === '$' ? r.slice(1) : null);
    const targetsOf = plan => plan.steps.flatMap(s => (s.parts || []).map(p => p.target));
    const statedAngle = (plan, a) => { const d = plan.data.find(x => x.sym === a.stated); return d ? parseFloat(d.value) : null; };
    // how far a stated ratio may be from the true value and still be that value rounded: half a unit of its last digit
    const roundingOf = (plan, sym) => { const d = plan.data.find(x => x.sym === sym); return d ? 0.5 * 10 ** -((String(d.value).split('.')[1] || '').length) : 0; };
    const figPart = n => (n === 'components' || n === 'net' ? n : 'force-' + String(n).toLowerCase().replace(/[^a-z0-9]+/g, '-'));

    function figureParams(plan, C, stage, isKnown) {
        const f = plan.figure, P = f.params, sp = f.stages[stage] || f.stages.review, show = new Set(sp.show), unit = P.unit || 'N';
        const targets = new Set(targetsOf(plan));
        const forces = P.forces.filter(x => show.has(x.name)).map(x => {
            const id = refOf(x.mag), known = isKnown(x.known_after), out = { name: x.name };
            if (x.color) out.color = x.color;
            if (x.dir) out.dir = x.dir; else out.angle = typeof x.angle === 'object' ? statedAngle(plan, x.angle) : x.angle;
            if (x.angle_mark) out.angle_mark = x.angle_mark;
            // a force the student is still to find: no size written, and drawn at a set length (not to scale)
            if (known || !targets.has(id)) out.mag = C.ctx[id];
            out.label = known ? `${x.label} = ${fmt(C.ctx[id])} ${unit}` : targets.has(id) ? `${x.label} = ?` : x.label;
            return out;
        });
        const params = { body: P.body, body_label: P.body_label, surface: P.surface, unit, forces, hints: show.has('net') };
        if (P.avoid_arrows) params.avoid_arrows = true;
        if (show.has('net')) params.net = true;
        if (show.has('components')) params.components = (P.components || []).filter(c => forces.some(x => x.name === c.of))
            .map(c => ({ of: c.of, axis: c.axis, labels: c.labels.map((l, k) => (isKnown(c.known_after[k]) ? `${l} = ${fmt(C.ctx[c.refs[k]])} ${unit}` : l)) }));
        return params;
    }
    const plainTex = t => String(t).replace(/\$([^$]*)\$/g, (m, x) => x.replace(/\\sin/g, 'sin').replace(/\\cos/g, 'cos').replace(/\\theta/g, 'θ')
        .replace(/\\circ/g, '°').replace(/\^/g, '').replace(/_\{?(\w+)\}?/g, '$1').replace(/\\[a-z]+/g, '').replace(/[{}]/g, ''));
    // the figure's accessible name, by the same rule: no value the student has not found yet
    function figureLabel(plan, C, stage, isKnown) {
        const f = plan.figure, show = new Set((f.stages[stage] || f.stages.review).show), unit = f.params.unit || 'N', targets = new Set(targetsOf(plan));
        const parts = f.params.forces.filter(x => show.has(x.name)).map(x => {
            const id = refOf(x.mag);
            return plainTex(x.say) + (isKnown(x.known_after) ? ` (${fmt(C.ctx[id])} ${unit})` : targets.has(id) ? ' (to find)' : '');
        });
        return `${f.label}: ${parts.join('; ')}.${show.has('components') ? ' Dashed arrows: the two parts of F, not extra forces.' : ''}${show.has('net') ? ' A blue arrow: the resultant force.' : ''}`;
    }
    // → {problems, approximations}: problems keep the figure out; approximations are the drawing's known, harmless differences
    function figureCheck(plan, C) {
        const f = plan.figure, out = [], approx = [], F = root.QXFigures, done = () => ({ problems: out, approximations: approx });
        if (!f) { out.push('this question has no figure'); return done(); }
        if (!F) { out.push('the figure library is not loaded'); return done(); }
        const order = ['data', ...targetsOf(plan)], at = k => order.indexOf(k), last = order[order.length - 1];
        const early = (what, id, after) => {
            if (at(after) < 0) out.push(`${what}: known_after "${after}" is not a step`);
            if (id === last) out.push(`${what}: the final answer is never written on the figure`);
            else if (at(id) >= 0 && at(after) < at(id)) out.push(`${what}: its value would show before the student finds ${id}`);
        };
        let slack = 0;   // how far the drawing may differ from the lesson's numbers, from the rounding of the stated ratios
        (f.params.forces || []).forEach(x => {
            const id = refOf(x.mag);
            if (!id || !(id in C.ctx)) out.push(`${x.name}: a size must refer to the calculation ("$id"), not "${x.mag}"`);
            early(x.name, id, x.known_after);
            if (x.angle && typeof x.angle === 'object') {
                const th = statedAngle(plan, x.angle);
                if (th == null) { out.push(`${x.name}: no stated angle "${x.angle.stated}"`); return; }
                Object.entries(x.angle.ratios || {}).forEach(([fn, sym]) => {
                    const given = C.ctx[sym], exact = Math[fn](th * Math.PI / 180), tol = roundingOf(plan, sym), diff = Math.abs(exact - given);
                    if (diff > tol + 1e-12) out.push(`${x.name}: ${fn} ${th}° = ${exact.toFixed(4)} is not ${given} rounded (more than ${tol} apart): an inconsistency in the question`);
                    else if (diff > 1e-9) {
                        approx.push(`${fn} ${th}° = ${exact.toFixed(4)} is given as ${given} (rounded); the pull is drawn at ${th}° and every number is calculated with ${given}`);
                        slack += C.ctx[id] * tol;
                    }
                });
            }
        });
        (f.params.components || []).forEach((c, i) => {
            if (!(f.params.forces || []).some(x => x.name === c.of)) out.push(`components[${i}]: no force named ${c.of}`);
            (c.refs || []).forEach((r, k) => { if (!(r in C.ctx)) out.push(`components[${i}]: no value ${r}`); early(`components[${i}] ${c.labels[k]}`, r, c.known_after[k]); });
        });
        Object.keys(f.stages || {}).forEach(k => { if (k !== 'review' && !plan.steps.some(s => s.id === k)) out.push(`stage ${k}: no such step`); });
        if (out.length) return done();
        // the drawing with everything known, against the calculation: equal up to the approximation above, no more
        const all = figureParams(plan, C, 'review', () => true), errs = F.validate(f.tool, all);
        if (errs.length) { out.push(...errs); return done(); }
        const r = F.compute(f.tool, all), tol = slack + 1e-3;
        if (r.forces.length !== f.params.forces.length) out.push(`the tool adds ${r.forces.length} forces, the spec has ${f.params.forces.length}`);
        (f.params.components || []).forEach(c => {
            const fr = r.forces.find(z => z.name === c.of), ax = (c.axis || 0) * Math.PI / 180;
            const along = fr.x * Math.cos(ax) + fr.y * Math.sin(ax), across = -fr.x * Math.sin(ax) + fr.y * Math.cos(ax);
            [[along, c.refs[0]], [across, c.refs[1]]].forEach(([v, ref]) => { if (Math.abs(v - C.ctx[ref]) > tol) out.push(`${c.of}: the drawn part ${fmt(v)} is not the calculated ${ref} = ${fmt(C.ctx[ref])}`); });
        });
        if (f.expect_net) ['x', 'y'].forEach(k => {
            const want = typeof f.expect_net[k] === 'string' ? C.ctx[f.expect_net[k]] : f.expect_net[k];
            if (Math.abs(r.net[k] - want) > tol) out.push(`the drawn resultant has ${k} = ${fmt(r.net[k])}, the calculation ${fmt(want)}`);
        });
        return done();
    }

    const api = { compute, judge, fill, fmt, runChain, sigFigs, figureParams, figureLabel, figureCheck, figPart };
    root.QXGuided = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
    if (typeof document === 'undefined') return;

    /* ======================= the page ======================= */
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const math = el => {
        if (el && root.renderMathInElement) root.renderMathInElement(el, { delimiters: [{ left: '$', right: '$', display: false }], throwOnError: false });
        return el;
    };
    const unitTxt = u => u.replace('^2', '²');
    const unitTex = u => (u === 'm/s^2' ? '\\text{m/s}^2' : `\\text{${u}}`);
    // a fixed order for the cards that is not the order of the slots
    const CARD_ORDER = ['sin', 'g', 'a', 'F', 'mu', 'th', 'm', 'cos'];

    /* mount(el, plan, opts): opts.embedded (inside the notes' solving panel: no page title or theme button, confirmations
       inline), opts.state (a saved state to resume), opts.onChange(state) after every change. */
    function mount(el, plan, opts = {}) {
        const C = compute(plan), T = t => fill(t, C.ctx), embedded = !!opts.embedded;
        const figCheck = plan.figure ? figureCheck(plan, C) : { problems: [], approximations: [] }, figProblems = figCheck.problems;
        if (figProblems.length) console.warn('[guided] the figure is left out:', figProblems);
        const hasFig = !!plan.figure && !figProblems.length;
        const src = plan.source, steps = plan.steps, data = plan.data;
        const dataBy = Object.fromEntries(data.map(d => [d.sym, d]));
        const chainBy = Object.fromEntries(plan.chain.map(c => [c.id, c]));
        const cards = [...CARD_ORDER.filter(k => dataBy[k]), ...data.map(d => d.sym).filter(k => !CARD_ORDER.includes(k))];
        let st;
        const phone = () => !!(root.matchMedia && root.matchMedia('(max-width: 600px)').matches);
        function reset(mode) {
            const fig = st ? st.fig : !phone();   // shown or not: the student's choice, kept when starting again
            st = { mode, view: 'task', opened: false, i: 0, fig,
                rec: Object.fromEntries(steps.map(s => [s.id, { misses: 0, hints: 0, worked: false, done: false, part: 0, help: [], open: null }])),
                place: {}, sel: null, wrong: {} };
            if (mode === 'solo') { st.i = steps.findIndex(s => s.final); steps.slice(0, st.i).forEach(s => { st.rec[s.id].skipped = true; }); }
        }
        const visible = () => steps.filter(s => !st.rec[s.id].skipped);
        const save = () => { if (opts.onChange) try { opts.onChange(st); } catch (err) { /* not kept */ } };

        el.classList.toggle('gd-embedded', embedded);
        el.innerHTML = `
            ${embedded ? '' : '<a class="gd-skip" href="#gd-task">Skip to the current step</a>'}
            <header class="gd-head">
                ${embedded ? '' : `<div class="gd-crumbs">${esc(src.taxonomy.subject)} · Class 11 · Ch ${esc(src.taxonomy.chapter_order)} ${esc(src.taxonomy.chapter.replace(/\b(Of|And)\b/g, w => w.toLowerCase()))} · ${esc(src.taxonomy.topic)}</div>
                <h1 class="gd-title">${esc(plan.title)}</h1>`}
                <div class="gd-actions">
                    <button type="button" class="gd-btn ghost" data-act="solution">Worked solution</button>
                    <button type="button" class="gd-btn ghost" data-act="restart">Start again</button>
                    ${embedded ? '' : '<button type="button" class="gd-btn ghost" data-act="theme" aria-label="Switch dark or light theme">Theme</button>'}
                </div>
                <div class="gd-pop" id="gd-pop" hidden></div>
            </header>
            <ol class="gd-progress" id="gd-progress" aria-label="Progress"></ol>
            <section class="gd-q" aria-labelledby="gd-q-h"><h2 class="gd-h" id="gd-q-h">Question</h2><div class="gd-qtext" id="gd-qtext"></div>
                <div class="gd-strip" id="gd-strip" hidden></div></section>
            <section class="gd-task" id="gd-task" tabindex="-1" aria-live="polite"></section>`;
        const $ = id => el.querySelector('#' + id);

        /* ----- the question, with the data marked ----- */
        let qhtml = esc(src.question_text);
        data.forEach(d => { const e = esc(d.phrase), k = qhtml.indexOf(e); if (k >= 0) qhtml = qhtml.slice(0, k) + `<mark class="${d.unknown ? 'gd-find' : 'gd-g'}">${e}</mark>` + qhtml.slice(k + e.length); });
        $('gd-qtext').innerHTML = qhtml;
        math($('gd-qtext'));

        /* ----- the student's data and results, under the question once step 1 is done ----- */
        function drawStrip() {
            const show = st.rec.data.done && !st.rec.data.skipped;
            $('gd-strip').hidden = !show;
            if (!show) return;
            const found = steps.flatMap(s => (s.parts || []).map((p, k) => [s, p, k])).filter(([s, , k]) => st.rec[s.id].done || st.rec[s.id].part > k);
            const solved = found.some(([, p]) => p.target === 'a');
            $('gd-strip').innerHTML = data.filter(d => !(d.unknown && solved)).map(d => `<span class="gd-chip${d.unknown ? ' find' : ''}">$${d.tex} = ${d.card}$</span>`).join('')
                + found.map(([, p]) => `<span class="gd-chip found">$${chainBy[p.target].tex} = ${fmt(C.ctx[p.target])}\\ ${unitTex(p.unit)}$</span>`).join('');
            math($('gd-strip'));
        }

        function drawProgress() {
            const list = visible(), cur = steps[st.i];
            $('gd-progress').innerHTML = list.map((s, k) => {
                const r = st.rec[s.id], now = st.view === 'task' && s === cur;
                return `<li class="${r.done ? (r.worked ? 'done helped' : 'done') : now ? 'now' : ''}"${now ? ' aria-current="step"' : ''}><span class="gd-pn" aria-hidden="true">${r.done ? '✓' : k + 1}</span><span class="gd-pl">${esc(s.label)}</span><span class="sr-only">${r.done ? ' (done)' : now ? ' (current)' : ''}</span></li>`;
            }).join('');
            $('gd-progress').classList.toggle('one', list.length === 1);
        }

        /* ----- optional help panels, hints, worked step ----- */
        function helpHTML(s, r, p) {
            const solo = st.mode === 'solo';
            const hints = p ? (solo && p.solo_hints ? p.solo_hints : p.hints) : s.hints || [];
            const worked = p ? p.worked : s.worked;
            let out = '';
            const ids = s.help || [];
            if (r.open) {
                const h = plan.help[r.open];
                out += `<div class="gd-panel" id="gd-panel"><div class="gd-panel-h"><span class="gd-tag">${esc(h.label)}</span><button type="button" class="gd-x" data-act="close-help" aria-label="Close ${esc(h.label)}">×</button></div>
                    ${h.text.map(t => `<p>${T(t)}</p>`).join('')}</div>`;
            }
            out += (hints || []).slice(0, r.hintsShown || 0).map((t, k) => `<div class="gd-hint"><span class="gd-tag">Hint ${k + 1}</span> ${T(t)}</div>`).join('');
            if (r.workedShown) out += `<div class="gd-worked"><span class="gd-tag">Worked step</span>${worked.map(t => `<p>${T(t)}</p>`).join('')}</div>`;
            if (r.done) return out;
            const btn = (act, label, extra = '') => `<button type="button" class="gd-btn quiet" data-act="${act}"${extra}>${label}</button>`;
            const moreHints = (r.hintsShown || 0) < (hints || []).length && !r.workedShown;
            out += `<div class="gd-help" role="group" aria-label="Help">
                ${moreHints ? btn('hint', r.hintsShown ? 'Another hint' : 'Hint') : ''}
                ${solo && s.final ? btn('steps', 'Break it into steps') : !r.workedShown ? btn('worked', 'Show this step') : ''}
                ${ids.map(id => btn('help', esc(plan.help[id].label), ` data-help="${id}" aria-expanded="${r.open === id}"`)).join('')}
            </div>`;
            return out;
        }

        /* ----- the diagram: one figure, staged (figureParams); values only once the student has them ----- */
        function isKnown(after) {
            if (st.view === 'review') return true;   // the full solution shows every value anyway
            if (after === 'data') return st.rec.data.done;
            for (const s of steps) {
                const k = (s.parts || []).findIndex(p => p.target === after);
                if (k >= 0) return st.rec[s.id].done || st.rec[s.id].part > k;
            }
            return false;
        }
        function diagramHTML(stage, r) {
            if (!hasFig || !plan.figure.stages[stage]) return '';
            const shown = st.fig !== false, sp = plan.figure.stages[stage];
            let art = '', note = '';
            if (shown) {
                const params = figureParams(plan, C, stage, isKnown);
                art = root.QXFigures.renderSafe(plan.figure.tool, params, { id: 'gdfig', label: figureLabel(plan, C, stage, isKnown) });
                note = [params.forces.some(x => x.mag == null) ? 'Arrows marked ? are not drawn to scale.' : '',
                    params.components ? 'Dashed arrows are the two parts of $F$, not extra forces.' : ''].filter(Boolean).join(' ');
            }
            const light = (r && r.open && plan.help[r.open].light) || sp.light || [];
            return `<figure class="gd-diagram">
                <div class="gd-diagram-h"><span class="gd-tag">Diagram</span><button type="button" class="gd-btn ${shown ? 'quiet' : 'ghost'}" data-act="fig" aria-expanded="${shown}" aria-controls="gd-fig">${shown ? 'Hide diagram' : 'Show diagram'}</button></div>
                ${shown ? `<div class="gd-fig" id="gd-fig" data-light="${esc(light.join(' '))}">${art}</div><figcaption class="gd-figcap">${T(sp.caption)} ${note}</figcaption>` : ''}
            </figure>`;
        }
        // stage highlights: the parts this step is about stay strong, the rest fade (the body and the floor stay)
        function lightUp(box) {
            const fig = box.querySelector('#gd-fig'), svg = fig && fig.querySelector('svg');
            if (!svg) return;
            const names = fig.dataset.light.split(' ').filter(Boolean).map(figPart);
            svg.classList.toggle('gd-staged', names.length > 0);
            names.forEach(n => svg.querySelectorAll(`[data-figpart="gdfig:${n}"]`).forEach(x => x.classList.add('gd-lit')));
        }

        /* ----- step 1: data cards into quantity slots ----- */
        function matchHTML(s, r) {
            const placed = new Set(Object.values(st.place));
            const tray = cards.filter(k => !placed.has(k));
            const card = k => `$${dataBy[k].card}$`;
            const trayHTML = tray.length ? tray.map(k => `<button type="button" class="gd-card${st.sel && st.sel.card === k ? ' sel' : ''}" data-card="${k}" aria-pressed="${!!(st.sel && st.sel.card === k)}">${card(k)}</button>`).join('')
                : '<span class="gd-sub">All cards placed.</span>';
            const slots = data.map(d => {
                const k = st.place[d.sym], ok = r.done || (r.checked && k === d.sym), bad = st.wrong[d.sym];
                const cls = ['gd-slot', k ? 'full' : 'empty', ok ? 'ok' : '', bad ? 'bad' : '', st.sel && st.sel.slot === d.sym ? 'sel' : ''].join(' ');
                return `<button type="button" class="${cls}" data-slot="${d.sym}"${ok ? ' disabled' : ''} aria-label="${esc(d.name)}: ${k ? 'holds a card, select to take it back' : 'empty'}">
                    <span class="gd-slot-sym">$${d.tex}$</span><span class="gd-slot-name">${esc(d.name)}</span>
                    <span class="gd-slot-val">${k ? card(k) : '<span class="gd-slot-empty">empty</span>'}</span></button>`;
            }).join('');
            return `<div class="gd-tray" role="group" aria-label="Value cards">${r.done ? '' : trayHTML}</div>
                <div class="gd-slots" role="group" aria-label="Quantities">${slots}</div>
                ${r.done ? '' : '<div class="gd-row"><button type="button" class="gd-btn" data-act="check-match">Check</button></div>'}`;
        }

        /* ----- steps 2–4: one or two typed values ----- */
        function partsHTML(s, r) {
            return s.parts.map((p, k) => {
                if (k > r.part && !r.done) return '';
                const done = r.done || k < r.part;
                const v = done ? (r.typed && r.typed[k] != null ? r.typed[k] : fmt(C.ctx[p.target])) : (r.draft && r.draft[k]) || '';
                return `<form class="gd-num${done ? ' done' : ''}" data-part="${k}" novalidate>
                    <label class="gd-numlab" for="gd-in-${k}">$${p.answer_tex}$</label>
                    <input id="gd-in-${k}" class="gd-in" type="text" inputmode="decimal" autocomplete="off" spellcheck="false" value="${esc(v)}"${done ? ' disabled' : ''} aria-describedby="gd-unit-${k} gd-fb">
                    <span class="gd-unit" id="gd-unit-${k}">${esc(unitTxt(p.unit))}</span>
                    ${done ? '<span class="gd-tick" aria-label="correct">✓</span>' : '<button type="submit" class="gd-btn">Check</button>'}
                </form>`;
            }).join('');
        }

        function drawTask(focus) {
            const s = steps[st.i], r = st.rec[s.id], box = $('gd-task'), list = visible(), solo = st.mode === 'solo';
            const p = s.parts ? s.parts[Math.min(r.part, s.parts.length - 1)] : null;
            const title = solo && s.solo_title ? s.solo_title : s.title, intro = solo && s.solo_intro ? s.solo_intro : s.intro;
            const fb = r.fb ? `<div class="gd-fb ${r.fb.ok ? 'ok' : 'bad'}" id="gd-fb" role="status">${r.fb.html}</div>` : '<div class="gd-fb" id="gd-fb" role="status"></div>';
            const canGo = r.done || (s.parts && r.workedShown);
            box.innerHTML = `<p class="gd-stepno">Step ${list.indexOf(s) + 1} of ${list.length}${solo ? ' · less help' : ''}</p>
                <h2 class="gd-task-title" id="gd-task-title" tabindex="-1">${esc(title)}</h2>
                <p class="gd-intro">${T(intro)}</p>
                ${diagramHTML(s.id, r)}
                ${s.kind === 'match' ? matchHTML(s, r) : partsHTML(s, r)}
                ${fb}
                ${helpHTML(s, r, p)}
                ${canGo ? `<div class="gd-row"><button type="button" class="gd-btn" data-act="next">${r.done ? (s.final ? 'See the full solution' : 'Next step') : 'Use the worked value and go on'}</button></div>` : ''}`;
            math(box); lightUp(box); save();
            if (focus === 'title') $('gd-task-title').focus();
            else if (focus === 'next') { const b = box.querySelector('[data-act="next"]'); if (b) b.focus(); }
            else if (focus === 'input') { const i = box.querySelector('.gd-in:not(:disabled)'); if (i) i.focus(); }
            else if (focus === 'panel') { const x = $('gd-panel'); if (x) x.scrollIntoView({ block: 'nearest' }); }
        }

        /* ----- the full solution ----- */
        function summary() {
            return visible().map(s => {
                const r = st.rec[s.id];
                const how = !r.done ? 'not reached' : r.shown ? 'shown for you' : r.worked ? 'worked step shown' : [r.misses ? `${r.misses} wrong ${r.misses > 1 ? 'tries' : 'try'}` : 'first try', r.hints ? `${r.hints} hint${r.hints > 1 ? 's' : ''}` : ''].filter(Boolean).join(', ');
                const looked = r.help.length ? ` · looked at: ${r.help.map(h => plan.help[h].label.toLowerCase()).join(', ')}` : '';
                return `<li class="${!r.done ? 'todo' : r.worked || r.shown ? 'helped' : r.hints ? 'hinted' : 'solo'}"><span>${esc(s.label)}</span><span>${esc(how + looked)}</span></li>`;
            }).join('');
        }
        function drawReview(focus) {
            const R = plan.review, box = $('gd-task'), finished = st.rec.a.done;
            const opts = (src.question_data && src.question_data.options) || [], key = opts.indexOf(src.correct_answer);
            box.innerHTML = `<p class="gd-stepno">${finished ? 'Finished' : 'Worked solution'}</p>
                <h2 class="gd-task-title" id="gd-task-title" tabindex="-1">The full solution</h2>
                <div class="gd-answer"><span class="gd-tag">Answer</span> $a = ${fmt(C.ctx.a)}\\ \\text{m/s}^2$${key >= 0 ? ` <span class="gd-sub">(option ${'ABCD'[key]} of the original question)</span>` : ''}</div>
                <p class="gd-intro">${T(R.summary)}</p>
                ${diagramHTML('review', null)}
                <ol class="gd-sol">${R.steps.map(x => `<li><b>${esc(x.title)}.</b> ${T(x.text)}</li>`).join('')}</ol>
                <p class="gd-note"><b>Common mistake.</b> ${T(R.common_mistake)}</p>
                <details class="gd-more"><summary>${esc(plan.help.sense.label)}</summary><ul class="gd-checks">${plan.help.sense.text.map(t => `<li>${T(t)}</li>`).join('')}</ul></details>
                ${st.opened || finished ? `<h3 class="gd-h3">Your attempt${st.mode === 'solo' ? ' (less help)' : ''}</h3><ul class="gd-summary">${summary()}</ul>` : ''}
                <div class="gd-row wrap">
                    ${finished ? '' : '<button type="button" class="gd-btn" data-act="back">Back to my step</button>'}
                    <button type="button" class="gd-btn${finished ? '' : ' ghost'}" data-act="again-solo">Try again with less help</button>
                    <button type="button" class="gd-btn ghost" data-act="again-guided">Start again with steps</button>
                </div>
                <details class="gd-more"><summary>About this question and its explanation</summary>
                    <p>Question <code>${esc(src.id)}</code> · ${esc(src.taxonomy.chapter)} (Class 11 Physics, Ch ${esc(src.taxonomy.chapter_order)}) · ${esc(src.taxonomy.topic)} · ${esc(src.taxonomy.subtopic)}. Copied from the question bank on 2026-10-09 (read only).</p>
                    <ul>${R.notes.map(n => `<li>${n}</li>`).join('')}</ul>
                    <p class="gd-sub">The stored explanation, as written:</p>
                    <ol class="gd-orig">${(src.explanation.steps || []).map(x => `<li><b>${esc(x.title)}.</b> ${esc(x.text)}</li>`).join('')}</ol>
                    <p class="gd-sub">Stored common mistake: ${esc(src.explanation.common_mistake)}</p>
                </details>`;
            math(box); lightUp(box); save();
            if (focus) $('gd-task-title').focus();
        }

        function draw(focus) {
            drawProgress(); drawStrip();
            if (st.view === 'review') drawReview(focus); else drawTask(focus);
        }

        /* ----- answering ----- */
        function finish(s, r, focus = 'next') { r.done = true; r.part = (s.parts || []).length; draw(focus); }
        function tapCard(k) {
            if (st.sel && st.sel.slot) return place(st.sel.slot, k);
            st.sel = st.sel && st.sel.card === k ? null : { card: k };
            drawTask();
            const b = el.querySelector(`[data-card="${k}"]`); if (b) b.focus();
        }
        function place(slot, k) {
            Object.keys(st.place).forEach(x => { if (st.place[x] === k) delete st.place[x]; });
            st.place[slot] = k; delete st.wrong[slot]; st.sel = null;
            drawTask();
            const next = el.querySelector('.gd-card') || el.querySelector('[data-act="check-match"]'); if (next) next.focus();
        }
        function tapSlot(slot) {
            if (st.sel && st.sel.card) return place(slot, st.sel.card);
            if (st.place[slot]) { delete st.place[slot]; st.sel = null; }
            else st.sel = st.sel && st.sel.slot === slot ? null : { slot };
            drawTask();
            const b = el.querySelector(`[data-slot="${slot}"]`); if (b) b.focus();
        }
        function checkMatch(s, r) {
            const empty = data.filter(d => !st.place[d.sym]);
            if (empty.length) { r.fb = { ok: false, html: `Place a card in every quantity first (${empty.length} still empty).` }; return drawTask(); }
            r.checked = true; st.wrong = {};
            const lines = [];
            data.forEach(d => {
                const k = st.place[d.sym];
                if (k === d.sym) return;
                const c = dataBy[k];
                st.wrong[d.sym] = true; delete st.place[d.sym];
                const name = `$${d.tex}$ (${d.name})`;
                lines.push(d.unknown ? `${name} is what the question asks for, so it has no value yet.`
                    : c.unknown ? `${name} is given in the question; the card $?$ is for the unknown.`
                    : c.dim !== d.dim ? `$${c.card}$ is ${plan.dims[c.dim]}, but ${name} is ${plan.dims[d.dim]}.`
                    : `$${c.card}$ is not ${name}. Find where the question states it.`);
            });
            if (lines.length) r.misses++;
            if (!lines.length) { r.fb = { ok: true, html: 'All matched. These values are now listed under the question.' }; return finish(s, r); }
            r.fb = { ok: false, html: `<p>${lines.length} of ${data.length} need another look; those cards are back above.</p><ul>${lines.map(l => `<li>${l}</li>`).join('')}</ul>` };
            drawTask();
        }
        function checkNum(s, r, k) {
            const p = s.parts[k], input = el.querySelector(`#gd-in-${k}`).value;
            (r.draft = r.draft || [])[k] = input;
            const j = judge(p, input, C), u = esc(unitTxt(p.unit)), name = esc(chainBy[p.target].name);
            const say = html => { r.fb = { ok: false, html }; drawTask('input'); };
            if (j.kind === 'empty') return say('Enter a number first.');
            if (j.kind === 'unreadable') return say(`That could not be read as a number. Enter just the number, for example <b>12.5</b>; the unit (${u}) is already shown.`);
            if (j.kind === 'unit') return say(`That unit is ${esc(j.unit)}, but the ${name} is measured in ${u}.`);
            if (j.kind === 'right' || j.kind === 'rounds') {
                (r.typed = r.typed || [])[k] = input.trim();
                const words = ['no', 'one', 'two', 'three', 'four'];
                r.fb = { ok: true, html: j.kind === 'right' ? `Correct: $${p.answer_tex} ${fmt(C.ctx[p.target])}\\ ${unitTex(p.unit)}$.`
                    : `Accepted: ${esc(String(Number(j.x.toPrecision(10))))} rounds to $${p.answer_tex} ${fmt(C.ctx[p.target])}\\ ${unitTex(p.unit)}$ at ${words[j.dp] || j.dp} decimal places, the precision this exercise asks for.`
                        + (j.mistake && j.mistake.say ? ` <span class="gd-sub">${T(j.mistake.say)}</span>` : '') };
                r.hintsShown = 0; r.workedShown = false;
                if (k + 1 < s.parts.length) { r.part = k + 1; return draw('input'); }
                return finish(s, r);
            }
            r.misses++;
            const shown = esc(String(Number(j.x.toPrecision(10))));
            const lead = `<b>Not yet: ${shown} ${u}.</b> `;
            if (j.kind === 'precision') {
                const words = ['no', 'one', 'two', 'three', 'four'];
                return say(`<b>Not precise enough: ${shown} ${u}.</b> ` + (j.dp != null
                    ? `This exercise asks for $${chainBy[p.target].tex}$ to ${words[j.dp] || j.dp} decimal places${j.why ? `, ${esc(j.why)}` : ''}; ${shown} has ${words[j.typedDp] || j.typedDp}.`
                    : `With the question's numbers the ${name} comes out exactly, so enter it without rounding; the later steps then stay exact.`));
            }
            if (j.kind === 'match' && j.mistake.convention) return say(`<b>${shown} ${u} is not the value this exercise expects.</b> ${T(j.mistake.say)}`);
            if (j.kind === 'match') return say(`${lead}This value matches a common slip. ${T(j.mistake.say)} <span class="gd-sub">If you did something else, a hint may help.</span>`);
            if (j.kind === 'sign') return say(`${lead}The size matches but the sign does not. Take the direction of the pull along the floor as positive.`);
            if (j.kind === 'close') return say(`${lead}Close, but not within rounding. Recheck the arithmetic, using the question's $\\sin\\theta = ${C.ctx.sin}$ and $\\cos\\theta = ${C.ctx.cos}$.`);
            return say(`${lead}This does not match a slip we can recognise, so we can't tell where it went wrong. Check your working, or ask for a hint.`);
        }
        // after a worked step, the student goes on with the worked value
        function useWorked(s, r) {
            const k = r.part;
            (r.typed = r.typed || [])[k] = fmt(C.ctx[s.parts[k].target]);
            r.hintsShown = 0; r.workedShown = false; r.fb = null;
            if (k + 1 < s.parts.length) { r.part = k + 1; return draw('input'); }
            return finish(s, r);
        }

        function pop(html) { const x = $('gd-pop'); x.innerHTML = html; x.hidden = !html; if (html) { const b = x.querySelector('button'); if (b) b.focus(); } }

        el.addEventListener('click', e => {
            const b = e.target.closest('button'); if (!b || b.disabled) return;
            const s = steps[st.i], r = st.rec[s.id], act = b.dataset.act;
            if (b.dataset.card) return tapCard(b.dataset.card);
            if (b.dataset.slot) return tapSlot(b.dataset.slot);
            switch (act) {
                case 'check-match': return checkMatch(s, r);
                case 'hint': r.hintsShown = (r.hintsShown || 0) + 1; r.hints++; return drawTask();
                case 'worked':
                    r.workedShown = true; r.worked = true; r.fb = null;
                    if (s.kind === 'match') { data.forEach(d => { st.place[d.sym] = d.sym; }); st.wrong = {}; st.sel = null; return finish(s, r); }
                    return drawTask('next');
                case 'help': {
                    const id = b.dataset.help;
                    r.open = r.open === id ? null : id;
                    if (r.open && !r.help.includes(id)) r.help.push(id);
                    return drawTask(r.open ? 'panel' : null);
                }
                case 'close-help': r.open = null; return drawTask();
                case 'fig': st.fig = st.fig === false; return st.view === 'review' ? drawReview() : drawTask();
                case 'steps':   // less help → the guided steps from the normal reaction on, data already matched
                    st.mode = 'guided'; steps.forEach(x => { st.rec[x.id].skipped = false; });
                    data.forEach(d => { st.place[d.sym] = d.sym; }); Object.assign(st.rec.data, { done: true, shown: true });
                    st.i = steps.findIndex(x => x.parts); return draw('title');
                case 'next':
                    if (!r.done) return useWorked(s, r);
                    if (st.i < steps.length - 1) { st.i++; return draw('title'); }
                    st.view = 'review'; return draw('title');
                case 'solution':
                    if (st.view === 'review') return;
                    return pop('<p>The worked solution shows every step and the final answer.</p><div class="gd-row wrap"><button type="button" class="gd-btn" data-act="open-solution">Show worked solution</button><button type="button" class="gd-btn ghost" data-act="close-pop">Keep working</button></div>');
                case 'open-solution': pop(''); st.opened = true; st.view = 'review'; return draw('title');
                case 'back': st.view = 'task'; return draw('title');
                case 'restart':
                    return pop('<p>Start this question again?</p><div class="gd-row wrap"><button type="button" class="gd-btn" data-act="again-guided">With steps</button><button type="button" class="gd-btn ghost" data-act="again-solo">With less help</button><button type="button" class="gd-btn ghost" data-act="close-pop">Cancel</button></div>');
                case 'again-guided': pop(''); reset('guided'); return draw('title');
                case 'again-solo': pop(''); reset('solo'); return draw('title');
                case 'close-pop': return pop('');
                case 'theme': {
                    const t = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
                    document.documentElement.setAttribute('data-theme', t);
                    try { localStorage.setItem('qx_theme', t); } catch (err) { /* not kept */ }
                    return st.view === 'task' ? drawTask() : null;
                }
            }
        });
        el.addEventListener('submit', e => {
            e.preventDefault();
            const s = steps[st.i], f = e.target.closest('[data-part]');
            if (f && s.parts) checkNum(s, st.rec[s.id], +f.dataset.part);
        });
        // Escape closes a confirmation first (and goes no further, so a surrounding panel stays open)
        el.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('gd-pop').hidden) { e.preventDefault(); e.stopPropagation(); pop(''); } });

        if (opts.state && opts.state.rec && steps.every(x => opts.state.rec[x.id])) st = opts.state;
        else reset('guided');
        draw();
        return {
            computed: C, figureProblems: figProblems, figureApproximations: figCheck.approximations,
            focus() { const t = $('gd-task-title'); if (t) t.focus(); },
            progress() {
                const list = visible(), s = steps[st.i];
                return { started: Object.values(st.rec).some(x => x.done || x.misses || x.hints || x.checked) || st.i > 0 || st.view === 'review',
                    finished: !!st.rec[steps[steps.length - 1].id].done, step: list.indexOf(s) + 1, of: list.length, label: s.label, review: st.view === 'review' };
            }
        };
    }
    api.mount = mount;
})(typeof window !== 'undefined' ? window : globalThis);
