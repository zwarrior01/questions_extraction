/* Route-finder and two-equation solver, on top of math-quantity.js. Formulas stay declared once (FORMULAS); these
   tools only decide HOW to chain them, so a harder question is never a new tool.

     simultaneous  {equations: [{formula, given}, {formula, given}], unknowns: [x, y]}
                   two formula instances that share two unknowns (e.g. s = ut + ½at² for 0–4 s and for 0–8 s):
                   each is turned into a linear equation  p·x + q·y = r  (checked to be linear), then eliminated.
                   Record fields rec[x], rec[y] hold the two answers ("$id.a" in a plan).
     QXMath.route({given, same?, find, formulas?, pre?})
                   given    {"u@1": "0 m/s", "s@1": "100 m", "t@1": "5 s", "s@2": "$S"}   (sym@case; case defaults to 1)
                   same     [["a@2", "a@1"]]      one quantity in two cases ("with the same brakes")
                   find     "v@1" or ["u@1", "a@1"]
                   formulas ids to use (default: all); pre: stages that run first (e.g. a combine making "$S")
                 → {stages, answer, signature, cost} — the shortest chain: one stage = one formula, one unknown;
                   two unknowns that no single formula can give → one simultaneous stage. */
(function (root) {
    'use strict';
    const M = root.QXMath || (typeof require !== 'undefined' ? require('./math-core.js') : null);
    if (!M) throw new Error('load math-core.js first');
    if (!M.qty && typeof require !== 'undefined') require('./math-quantity.js');
    const Q = M.qty, R = Q.R;
    const { SYSTEMS, systemFor, dimKey, UNITS, FORMULAS } = Q;
    const SYM_TEX = { vr: 'v_{rel}', vA: 'v_A', vB: 'v_B', v1: 'v_1', v2: 'v_2', sn: 's_n', vs: 'v_s', vavg: '\\bar{v}' };
    const symTex = s => SYM_TEX[s] || (Q.symTex ? Q.symTex(s) : s);
    const eq = (a, b) => Math.abs(Q.val(a) - Q.val(b)) < 1e-12 * Math.max(1, Math.abs(Q.val(a)));

    /* ---------- slipped forms of a formula: they make wrong options, the route-finder never uses them ---------- */
    const SLIP_FORMULAS = {
        eq2_no_half: { id: 'eq2_no_half', name: 's = ut + at² (the ½ forgotten)', latex: 's = ut + at^2', subject: 's', vars: FORMULAS.eq2.vars,
            solve: { s: ['s = ut + at^2', '{u} \\times {t} + {a} \\times {t}^2', x => R.add(R.mul(x.u, x.t), R.mul(x.a, R.sq(x.t)))] } }
    };
    const formulaOf = id => FORMULAS[id] || SLIP_FORMULAS[id];

    /* ---------- two equations, two unknowns ---------- */
    // p·x + q·y = r from one formula instance; null when the formula is not linear in x and y
    function linearForm(F, vals, x, y) {
        // a formula that knows its own left − right (expr) is tested directly: no division by a trial 0
        if (F.residual) {
            const r = (xv, yv) => F.residual({ ...vals, [x]: R.of(xv), [y]: R.of(yv) });
            try {
                const c0 = r(0, 0), p = R.sub(r(1, 0), c0), q = R.sub(r(0, 1), c0);
                const lin = (a, b) => R.add(c0, R.add(R.mul(R.of(a), p), R.mul(R.of(b), q)));
                if (eq(r(2, 3), lin(2, 3)) && eq(r(-1, 5), lin(-1, 5))) return { p, q, r: R.sub(R.of(0), c0), via: 'residual' };
            } catch (e) { /* a value is missing */ }
            return null;
        }
        for (const k of Object.keys(F.vars)) {
            if (k === x || k === y || !F.solve[k] || !(k in vals)) continue;
            const r = (xv, yv) => R.sub(F.solve[k][2]({ ...vals, [x]: R.of(xv), [y]: R.of(yv) }), vals[k]);
            try {
                const c0 = r(0, 0), p = R.sub(r(1, 0), c0), q = R.sub(r(0, 1), c0);
                const lin = R.add(c0, R.add(R.mul(R.of(2), p), R.mul(R.of(3), q)));
                if (eq(r(2, 3), lin) && eq(r(-1, 5), R.add(c0, R.add(R.mul(R.of(-1), p), R.mul(R.of(5), q))))) return { p, q, r: R.sub(R.of(0), c0), via: k };
            } catch (e) { /* this form divides by zero; try another symbol */ }
        }
        return null;
    }
    const coef = (c, s, first) => {
        const v = Q.val(c);
        if (v === 0) return '';
        const sign = v < 0 ? '-' : first ? '' : '+';
        const t = Q.tex(v < 0 ? R.sub(R.of(0), c) : c);
        return `${first ? sign : ` ${sign} `}${t === '1' ? '' : t}${symTex(s)}`;
    };
    const lineTex = (e, x, y) => `${coef(e.p, x, true)}${coef(e.q, y, Q.val(e.p) === 0)} = ${Q.tex(e.r)}`;

    M.def('simultaneous', {
        grade: 9, title: 'Two equations, two unknowns',
        use_when: 'two unknowns that no single formula gives; two formula instances (two intervals, two cases) share them',
        params: { equations: { type: 'any', required: true }, unknowns: { type: 'any', required: true } },
        validate({ equations, unknowns }) {
            if (!Array.isArray(equations) || equations.length !== 2) return ['equations needs exactly two {formula, given}'];
            if (!Array.isArray(unknowns) || unknowns.length !== 2) return ['unknowns needs two symbols'];
            const errs = [];
            equations.forEach((e, i) => {
                const F = formulaOf(e.formula);
                if (!F) return errs.push(`equation ${i + 1}: unknown formula "${e.formula}"`);
                unknowns.forEach(u => { if (!F.vars[u]) errs.push(`equation ${i + 1}: ${e.formula} has no "${u}"`); });
                Object.keys(F.vars).filter(s => !unknowns.includes(s) && !(e.given || {})[s]).forEach(s => errs.push(`equation ${i + 1} needs ${s}`));
            });
            return errs;
        },
        example: { equations: [{ formula: 'eq2', given: { t: '4 s', s: '24 m' } }, { formula: 'eq2', given: { t: '8 s', s: '88 m' } }], unknowns: ['u', 'a'] },
        builds_on: ['formula', 'convert'],
        solve({ equations, unknowns: [x, y] }, ctx) {
            const all = equations.flatMap(e => Object.values(e.given).map(v => Q.qty(v)));
            const sys = systemFor(all.map(q => q.unit));
            const conversions = [];
            const forms = equations.map((e, i) => {
                const F = formulaOf(e.formula), vals = {};
                for (const [s, raw] of Object.entries(e.given)) {
                    const q = Q.qty(raw), to = SYSTEMS[sys][dimKey(UNITS[q.unit].dim)];
                    if (q.unit !== to && Q.val(q.v) !== 0) {
                        const c = ctx.run('convert', { q, to });
                        ctx.step(`Make the units match: ${c.summary}.`, { uses: c });
                        conversions.push({ sym: s, eq: i, from: Q.qtxt(q), to: Q.label(to), value: c.value });
                        vals[s] = c.value.v;
                    } else vals[s] = q.v;
                }
                const lf = linearForm(F, vals, x, y);
                if (!lf) throw new Error(`${e.formula} is not linear in ${x} and ${y}: two-equation elimination cannot be used`);
                return { F, vals, ...lf, given: e.given };
            });
            const [E1, E2] = forms;
            forms.forEach((e, i) => ctx.step(`Equation (${i + 1}) from $${e.F.latex}$: $${lineTex(e, x, y)}$.`, { eq: i + 1, line: lineTex(e, x, y) }));
            const det = R.sub(R.mul(E1.p, E2.q), R.mul(E2.p, E1.q));
            if (Q.val(det) === 0) throw new Error('the two equations are not independent: they cannot fix both unknowns');
            // eliminate x: (2) − k·(1), k = p2/p1 (if p1 = 0, (1) already gives y)
            let yv;
            if (Q.val(E1.p) === 0) {
                yv = R.div(E1.r, E1.q);
                ctx.step(`Equation (1) has no $${symTex(x)}$: $${symTex(y)} = ${Q.tex(yv)}$.`);
            } else {
                const k = R.div(E2.p, E1.p);
                const q2 = R.sub(E2.q, R.mul(k, E1.q)), r2 = R.sub(E2.r, R.mul(k, E1.r));
                if (!eq(k, R.of(1))) ctx.step(`Multiply (1) by $${Q.tex(k)}$ so $${symTex(x)}$ has the same coefficient: $${lineTex({ p: E2.p, q: R.mul(k, E1.q), r: R.mul(k, E1.r) }, x, y)}$.`, { scale: Q.tex(k) });
                ctx.step(`Subtract it from (2): $${symTex(x)}$ cancels, leaving $${coef(q2, y, true)} = ${Q.tex(r2)}$.`, { eliminated: x });
                yv = R.div(r2, q2);
                ctx.step(`So $${symTex(y)} = \\dfrac{${Q.tex(r2)}}{${Q.tex(q2)}} = ${Q.tex(yv)}$.`);
            }
            const use1 = Q.val(E1.p) !== 0, E = use1 ? E1 : E2;
            const xv = R.div(R.sub(E.r, R.mul(E.q, yv)), E.p);
            ctx.step(`Put $${symTex(y)} = ${Q.tex(yv)}$ back into (${Q.val(E1.p) ? 1 : 2}): $${symTex(x)} = ${Q.tex(xv)}$.`);
            const qx = { v: xv, unit: SYSTEMS[sys][dimKey(E1.F.vars[x][1])] }, qy = { v: yv, unit: SYSTEMS[sys][dimKey(E1.F.vars[y][1])] };
            return {
                value: qx, [x]: qx, [y]: qy, system: sys, conversions, unknowns: [x, y],
                equations: forms.map(e => ({ formula: e.F.id, p: e.p, q: e.q, r: e.r, line: lineTex(e, x, y), vals: e.vals })),
                summary: `${x} = ${Q.qtxt(qx)}, ${y} = ${Q.qtxt(qy)}`
            };
        }
    });

    /* ---------- route-finder ---------- */
    function route(spec) {
        // "body_up@1" pins a formula to one case (body 1 moves up, body 2 down): without the pin a body could get both
        const lib = (spec.formulas || Object.keys(FORMULAS)).map(id => { const [fid, only] = String(id).split('@'); return FORMULAS[fid] ? { F: FORMULAS[fid], only } : null; }).filter(Boolean);
        const library = lib.map(x => x.F);
        const norm = k => k.includes('@') ? k : `${k}@1`;
        // one quantity in two cases: union-find over "sym@case"
        const parent = {};
        const find = k => { k = norm(k); while (parent[k] && parent[k] !== k) k = parent[k]; return k; };
        (spec.same || []).forEach(([a, b]) => { const ra = find(a), rb = find(b); if (ra !== rb) parent[ra] = rb; });
        // values of the pre-stages (a combine making "$S"), so their units are known
        const preVals = {};
        if (spec.pre && spec.pre.length) M.solve({ steps: spec.pre.map(s => ({ id: s.id, tool: s.tool, params: s.params })) }).records.forEach(r => { preVals[r.id] = r.rec.value; });
        const known = {};   // canonical key → {value (as written), dim}
        for (const [k, v] of Object.entries(spec.given || {})) {
            const q = typeof v === 'string' && v.startsWith('$') ? preVals[v.slice(1)] : Q.qty(v);
            if (!q) throw new Error(`given ${k}: "${v}" is not a quantity`);
            known[find(k)] = { value: v, dim: dimKey(UNITS[q.unit].dim), key: norm(k) };
        }
        // total: a closing sum of stage results and plain quantities ("reaction distance + braking distance")
        const totalTerms = spec.total ? spec.total.of.map(t => typeof t === 'string' && !t.startsWith('$') && !Q.qty(t) ? { key: norm(t) } : { value: t }) : [];
        const finds = [...(spec.find == null ? [] : Array.isArray(spec.find) ? spec.find : [spec.find]), ...totalTerms.filter(t => t.key).map(t => t.key)]
            .map(norm).filter((k, i, all) => all.indexOf(k) === i);
        const cases = [...new Set([...Object.keys(spec.given || {}), ...finds, ...(spec.same || []).flat()].map(k => norm(k).split('@')[1]))];
        const best = {};   // canonical key → {cost, dim, how}
        const have = k => known[k] || best[k];
        const costOf = k => known[k] ? 0 : best[k].cost;
        const inputsOf = (k, h) => h.type === 'sim' ? h.eqs.flatMap(e => Object.values(e.keys)).filter(x => !h.keys.includes(x)) : Object.values(h.keys).filter(x => x !== k);
        const dependsOn = (x, k, seen = new Set()) => {
            if (known[x] || !best[x] || seen.has(x)) return false;
            seen.add(x);
            return inputsOf(x, best[x].how).some(y => y === k || dependsOn(y, k, seen));
        };
        for (let pass = 0, changed = true; changed && pass < 12; pass++) {
            changed = false;
            const pairs = {};
            for (const c of cases) for (const { F, only } of lib) {
                if (only && only !== c) continue;
                const keys = Object.fromEntries(Object.keys(F.vars).map(s => [s, find(`${s}@${c}`)]));
                // a known with another kind of unit means this formula's symbol is a different quantity here
                if (Object.entries(keys).some(([s, k]) => have(k) && have(k).dim !== dimKey(F.vars[s][1]))) continue;
                const missing = Object.keys(keys).filter(s => !have(keys[s]));
                const inputs = Object.keys(keys).filter(s => have(keys[s])).map(s => keys[s]);
                const base = 1 + inputs.reduce((n, k) => n + costOf(k), 0);
                // every symbol whose partners are all available can come from this formula: keep the cheapest way
                // (a quantity already derived another way is still re-checked, so a shorter route wins)
                const targets = missing.length === 1 ? missing : missing.length === 0 ? Object.keys(keys).filter(s => !known[keys[s]]) : [];
                for (const s of targets) {
                    if (!F.solve[s]) continue;
                    const k = keys[s], cost = 1 + Object.values(keys).filter(x => x !== k).reduce((n, x) => n + costOf(x), 0);
                    // never derive a quantity from something that was itself derived from it
                    if (Object.values(keys).some(x => x !== k && dependsOn(x, k))) continue;
                    if (!best[k] || cost < best[k].cost) { best[k] = { cost, dim: dimKey(F.vars[s][1]), how: { type: 'formula', formula: F.id, case: c, find: s, keys } }; changed = true; }
                }
                if (missing.length === 2) {
                    const sig = missing.map(s => keys[s]).sort().join('|');
                    (pairs[sig] = pairs[sig] || []).push({ F, c, keys, missing, base });
                }
            }
            // two instances missing the same two quantities → one simultaneous stage
            for (const list of Object.values(pairs)) {
                for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
                    const A = list[i], B = list[j];
                    if (A.c === B.c && A.F.id === B.F.id) continue;
                    // only if each instance is linear in the two unknowns (checked with sample values)
                    if (![A, B].every(I => linearForm(I.F, Object.fromEntries(Object.keys(I.F.vars).map((s, n) => [s, R.of(n + 2)])), I.missing[0], I.missing[1]))) continue;
                    const cost = A.base + B.base - 1;
                    const ks = A.missing.map(s => A.keys[s]);
                    if (ks.every(k => best[k] && best[k].cost <= cost)) continue;
                    const how = { type: 'sim', eqs: [A, B].map(I => ({ formula: I.F.id, case: I.c, keys: I.keys })), unknowns: A.missing, keys: ks };
                    ks.forEach((k, n) => { best[k] = { cost, dim: dimKey(A.F.vars[A.missing[n]][1]), how }; });
                    changed = true;
                }
            }
        }
        const missingFinds = finds.filter(k => !have(find(k)));
        if (missingFinds.length) throw new Error(`no route to ${missingFinds.join(', ')} from the givens (formulas tried: ${library.map(F => F.id).join(', ')})`);

        // the chain: derivations needed for the finds, inputs first
        const stages = [...(spec.pre || [])], made = new Map();   // how → stage
        const ref = k => {
            if (known[k]) return known[k].value;
            const h = best[k].how, st = made.get(h);
            return h.type === 'sim' ? `$${st.id}.${h.unknowns[h.keys.indexOf(k)]}` : `$${st.id}`;
        };
        const usedIds = new Set(stages.map(s => s.id));
        const idFor = base => { let id = base, n = 2; while (usedIds.has(id)) id = `${base}_${n++}`; usedIds.add(id); return id; };
        const visit = k => {
            if (known[k]) return;
            const h = best[k].how;
            if (made.has(h)) return;
            const inputs = h.type === 'sim' ? h.eqs.flatMap(e => Object.values(e.keys)).filter(x => !h.keys.includes(x)) : Object.values(h.keys).filter(x => x !== k);
            inputs.forEach(visit);
            if (h.type === 'formula') {
                const st = { id: idFor(`${h.find}${h.case}`), formula: h.formula, find: h.find, case: h.case,
                    given: Object.fromEntries(Object.entries(h.keys).filter(([s]) => s !== h.find).map(([s, kk]) => [s, ref(kk)])) };
                made.set(h, st); stages.push(st);
            } else {
                const st = { id: idFor(`${h.unknowns.join('')}`), tool: 'simultaneous', unknowns: h.unknowns, cases: h.eqs.map(e => e.case),
                    equations: h.eqs.map(e => ({ formula: e.formula, case: e.case, given: Object.fromEntries(Object.entries(e.keys).filter(([s]) => !h.unknowns.includes(s)).map(([s, kk]) => [s, ref(kk)])) })) };
                made.set(h, st); stages.push(st);
            }
        };
        finds.forEach(k => visit(find(k)));
        const answer = finds.map(k => ref(find(k)));
        // the closing sum: one combine per extra term, each adding to the running total
        let total = null;
        if (spec.total) {
            const terms = totalTerms.map(t => t.key ? ref(find(t.key)) : t.value);
            total = terms[0];
            terms.slice(1).forEach((t, i) => {
                const last = i === terms.length - 2;
                const st = { id: idFor('total'), tool: 'combine', params: { a: total, b: t, op: spec.total.op || '+' },
                    label: last ? spec.total.label || 'D' : '', say: last ? spec.total.say || 'the total' : 'the running total' };
                stages.push(st);
                total = `$${st.id}`;
            });
        }
        return { stages, answer: answer.length === 1 ? answer[0] : answer, total, signature: signature(stages), cost: Math.max(0, ...finds.map(k => costOf(find(k)))) };
    }
    // the method, independent of the numbers: siblings share it
    function signature(stages) {
        return stages.map(s => !s.tool || s.tool === 'formula' ? `${s.formula}:${s.find}`
            : s.tool === 'simultaneous' ? `sim(${s.equations.map(e => e.formula).join('+')}):${s.unknowns.join(',')}` : s.tool).join('>');
    }

    // route stages → a QXMath.solve plan
    function plan(stages, answer) {
        return {
            steps: stages.map(s => !s.tool || s.tool === 'formula' ? { id: s.id, tool: 'formula', params: { formula: s.formula, find: s.find, given: s.given } }
                : s.tool === 'simultaneous' ? { id: s.id, tool: 'simultaneous', params: { equations: s.equations.map(e => ({ formula: e.formula, given: e.given })), unknowns: s.unknowns } }
                : { id: s.id, tool: s.tool, params: s.params }),
            answer
        };
    }

    M.route = route;
    M.routePlan = plan;
    M.routeSignature = signature;
    M.linearForm = linearForm;
    M.SLIP_FORMULAS = SLIP_FORMULAS;
})(typeof window !== 'undefined' ? window : globalThis);
