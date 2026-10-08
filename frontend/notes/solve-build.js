/* "Solve it": one small `solve` record per question → walkthrough, hints, try-one, diagnosis and reflection.
   Pure data in, moves out; no drawing here (solve-view.js draws). Runs unchanged in the browser and in Node.

   Numericals: the model writes only WHAT the question says (given values with the phrase they come from, the formula
   per stage, the unknown); the math engine (math-quantity.js) does every number. From that this file builds:
     moves     situation · plan · given · units · relation · substitute · compute · check · answer · insight
     slips     wrong answers made by known slips (units not changed, forgot the 2, v − u for v² − u², sign …),
               so MCQ options and diagnoses are engine-made, not guessed
     twin      the same question with new numbers (Try one), options from the same slips
   Theory (eliminate · statements · assertion_reason · pick_one · chain): the model writes verdicts + reasons; code derives the
   answer (a free answer-key check) and maps any picked option back to the step that went wrong.

   QXSolve.build(item)          → {ok, errors, moves, answer, …}   (numerical or theory)
   QXSolve.twin(item, seed)     → a new-numbers MCQ {problem, choices: [{text, why, move}], answer}
   QXSolve.diagnose(item, built, pickedIndex) → {right, why, move}
   QXSolve.ASK_BUDGET           → how many moves a student is asked in "Solve along"; the rest are shown */
(function (root) {
    'use strict';
    const M = root.QXMath || (typeof require !== 'undefined' ? require('./math-core.js') : null);
    if (!M) throw new Error('load math-core.js first');
    if (!M.qty && typeof require !== 'undefined') require('./math-quantity.js');
    const Q = M.qty, R = Q.R;

    const ASK_BUDGET = 5;
    // which decisions are worth asking when there are more than the budget (lower = asked first)
    const PRIORITY = { plan: 1, key_given: 2, relation: 3, compute_final: 4, given: 5, units: 6, check: 7, unit_result: 8, situation: 9, compute: 10 };

    const SYS = Q.SYSTEMS;   // SYS[system][dimKey] → the unit a stage works in (math-quantity's unit systems)
    const dimKey = d => d.join(',');
    const dimOf = u => Q.UNITS[u].dim;
    const isRef = v => typeof v === 'string' && v.startsWith('$');
    const lbl = u => Q.label(u);
    const uTex = u => { const l = lbl(u); return !l ? '' : l.endsWith('²') ? `\\text{${l.slice(0, -1)}}^{2}` : `\\text{${l}}`; };   // m/s² → \text{m/s}^{2}
    const SYM_TEX = { vr: 'v_{rel}', vA: 'v_A', vB: 'v_B', v1: 'v_1', v2: 'v_2', sn: 's_n', vs: 'v_s', vavg: '\\bar{v}' };
    const symTex = s => SYM_TEX[s] || (Q.symTex ? Q.symTex(s) : s);
    // a formula's slips: the hand-written ones for motion, the generated ones for library formulas
    const slipsOf = (formula, find) => ((SLIPS[formula] || {})[find] || []).concat(SLIPS[formula] ? [] : Q.formulaSlips(Q.FORMULAS[formula], find));

    /* ---------- small helpers ---------- */
    function seeded(seed) {   // FNV hash → mulberry32, so nearby seeds ("n2:1", "n2:2") give unrelated sequences
        let h = 2166136261;
        for (const c of String(seed)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); }
        return () => {
            h = (h + 0x6D2B79F5) | 0;
            let t = Math.imul(h ^ (h >>> 15), 1 | h);
            t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
    }
    function shuffle(items, rnd) {
        return items.map((x, i) => ({ x, i, k: rnd() })).sort((p, q) => p.k - q.k);
    }
    const fmt = x => { const r = Number(Number(x).toPrecision(4)); return Object.is(r, -0) ? '0' : String(r); };
    const qText = (v, unit) => `${fmt(v)}${lbl(unit) ? ' ' + lbl(unit) : ''}`;
    // MCQ choices: correct first in `list`, then wrong ones; dedupe by text, shuffle, keep the correct index
    function mcq(list, rnd, max = 4) {
        const seen = new Set(), keep = [];
        for (const c of list) { if (!seen.has(c.text) && keep.length < max) { seen.add(c.text); keep.push(c); } }
        const s = shuffle(keep, rnd);
        return { choices: s.map(o => o.x), answer: s.findIndex(o => o.i === 0) };
    }

    /* ---------- units as tokens: m/s² = m over s·s; used for the "units cancel" line ---------- */
    // a unit's tokens, numerator and denominator, repeated by power: m/s² → [m], [s, s]
    const TOK = new Proxy({}, { get: (_, u) => { const t = Q.unitTokens(u); return [t.num, t.den]; } });
    const bag = list => list.reduce((b, t) => (b[t] = (b[t] || 0) + 1, b), {});
    const addBag = (a, b) => { const o = { ...a }; for (const [k, n] of Object.entries(b)) o[k] = (o[k] || 0) + n; return o; };
    // what the units of a formula do when its values are put in: evaluate the formula's own compute() on unit bags
    function unitAlgebra(F, find, units) {
        const compute = F.solve[find][2], saved = { ...R };
        const one = { num: {}, den: {} }, empty = u => !Object.keys(u.num).length && !Object.keys(u.den).length;
        const cancelled = u => { const num = { ...u.num }, den = { ...u.den }; for (const k of Object.keys(num)) if (den[k]) { const c = Math.min(num[k], den[k]); num[k] -= c; den[k] -= c; } return { num, den }; };
        let out;
        try {
            Object.assign(R, {
                add: (a, b) => empty(a) ? b : a, sub: (a, b) => empty(a) ? b : a,
                mul: (a, b) => ({ num: addBag(a.num, b.num), den: addBag(a.den, b.den) }),
                div: (a, b) => ({ num: addBag(a.num, b.den), den: addBag(a.den, b.num) }),
                sq: a => R.mul(a, a),
                sqrt: a => { const c = cancelled(a), half = o => Object.fromEntries(Object.entries(o).filter(([, n]) => n).map(([k, n]) => [k, n / 2])); return { num: half(c.num), den: half(c.den) }; },
                of: () => one, half: one
            });
            out = compute(Object.fromEntries(Object.entries(units).map(([s, u]) => [s, { num: bag(TOK[u][0]), den: bag(TOK[u][1]) }])));
        } catch (e) { out = null;   // a compute that branches on values (eq2 for t: which root) has no unit algebra
        } finally { Object.assign(R, saved); }
        if (!out) return { cancel: null };
        // one group per unit with its power; a group that appears equally above and below is struck out whole
        // (h/h, s²/s²); an unequal pair (m²/m) stays for the final "= m/s²" to settle
        const both = Object.keys(out.num).filter(k => out.den[k]);
        if (!both.length) return { cancel: null };
        const group = (k, n, cut) => { const t = `\\text{${k}}${n > 1 ? `^{${n}}` : ''}`; return cut ? `\\cancel{${t}}` : t; };
        const side = b => Object.entries(b).filter(([, n]) => n).map(([k, n]) => group(k, n, out.num[k] === out.den[k])).join('\\,') || '1';
        return { cancel: `\\dfrac{${side(out.num)}}{${side(out.den)}}` };
    }

    /* ---------- known slips: each makes a wrong number from the same values ---------- */
    const two = () => R.of(2);
    const SLIPS = {
        speed: {
            d: [['divided speed by time instead of multiplying', x => R.div(x.vs, x.t), 'relation'], ['divided time by speed', x => R.div(x.t, x.vs), 'relation']],
            vs: [['multiplied distance by time instead of dividing', x => R.mul(x.d, x.t), 'relation'], ['divided time by distance (upside down)', x => R.div(x.t, x.d), 'relation']],
            t: [['multiplied distance by speed', x => R.mul(x.d, x.vs), 'relation'], ['divided speed by distance (upside down)', x => R.div(x.vs, x.d), 'relation']]
        },
        eq1: {
            v: [['subtracted $at$ instead of adding it', x => R.sub(x.u, R.mul(x.a, x.t)), 'relation']],
            a: [['used $u - v$ instead of $v - u$', x => R.div(R.sub(x.u, x.v), x.t), 'compute']],
            t: [['used $u - v$ instead of $v - u$', x => R.div(R.sub(x.u, x.v), x.a), 'compute']]
        },
        rel_opp: {
            vr: [['used only one body\'s speed: moving towards each other, the speeds add', x => x.vA, 'relation'],
                 ['subtracted the speeds: that is for the same direction', x => R.sub(x.vB, x.vA), 'relation']]
        },
        rel_same: {
            vr: [['added the speeds: in the same direction they subtract', x => R.add(x.vA, x.vB), 'relation']]
        },
        eq2: {
            t: [['used $s = 0$: that is the time to come back to the starting point', x => R.div(R.mul(R.of(-2), x.u), x.a), 'given'],
                ['took the time to reach the top ($v = 0$) only', x => R.div(R.sub(R.of(0), x.u), x.a), 'relation'],
                ['ignored the starting velocity, as if it were dropped from rest', x => R.sqrt(R.div(R.mul(R.of(2), x.s), x.a)), 'given']],
            s: [['forgot the $\\tfrac{1}{2}$ in $\\tfrac{1}{2}at^2$', x => R.add(R.mul(x.u, x.t), R.mul(x.a, R.sq(x.t))), 'relation'],
                ['forgot to square $t$', x => R.add(R.mul(x.u, x.t), R.mul(R.half, R.mul(x.a, x.t))), 'compute']]
        },
        eq_avg: {
            s: [['used half the final velocity, as if it started from rest', x => R.mul(R.div(x.v, R.of(2)), x.t), 'relation'],
                ['multiplied the final velocity by the time', x => R.mul(x.v, x.t), 'relation'],
                ['used $\\tfrac{v - u}{2}$ instead of $\\tfrac{u + v}{2}$', x => R.mul(R.div(R.sub(x.v, x.u), R.of(2)), x.t), 'relation']]
        },
        s_nth: {
            sn: [['used $ut + \\tfrac{1}{2}at^2$ with $t = n$: that is the distance in the first $n$ seconds, not in the $n$th second', x => R.add(R.mul(x.u, x.n), R.mul(R.half, R.mul(x.a, R.sq(x.n)))), 'relation'],
                 ['used $u + an$ (forgot that the $n$th second starts at $t = n - 1$)', x => R.add(x.u, R.mul(x.a, x.n)), 'relation']],
            a: [['used $s_n = \\tfrac{1}{2}an^2$, the distance in the first $n$ seconds', x => R.div(R.mul(R.of(2), R.sub(x.sn, x.u)), R.sq(x.n)), 'relation']]
        },
        eq3: {
            a: [['forgot the 2 in $2as$', x => R.div(R.sub(R.sq(x.v), R.sq(x.u)), x.s), 'relation'],
                ['used $v - u$ instead of $v^2 - u^2$', x => R.div(R.sub(x.v, x.u), R.mul(two(), x.s)), 'relation']],
            s: [['forgot the 2 in $2as$', x => R.div(R.sub(R.sq(x.v), R.sq(x.u)), x.a), 'relation'],
                ['used $v - u$ instead of $v^2 - u^2$', x => R.div(R.sub(x.v, x.u), R.mul(two(), x.a)), 'relation']],
            v: [['forgot the square root at the end', x => R.add(R.sq(x.u), R.mul(two(), R.mul(x.a, x.s))), 'compute']]
        }
    };

    // slips that belong to a whole chain, not one formula (the classic "s ∝ u, not u²")
    const CHAIN_SLIPS = {
        'eq3>eq3': (stages) => {
            const [s1, s2] = stages.filter(s => s.formula);
            if (s1.find !== 'a' || s2.find !== 's' || !s1.given.u || !s1.given.s || !s2.given.u) return [];
            const u1 = Q.qty(s1.given.u), u2 = Q.qty(s2.given.u), d1 = Q.qty(s1.given.s);
            const r = R.div(Q.inUnit(u2, 'm/s').v, Q.inUnit(u1, 'm/s').v);
            return [['assumed the stopping distance grows in proportion to the speed, not to its square', { v: R.mul(d1.v, r), unit: d1.unit }, 'relation'],
                ['assumed a faster car stops in a shorter distance', { v: R.div(d1.v, r), unit: d1.unit }, 'relation'],
                ['assumed the stopping distance does not change with speed', d1, 'given']];
        }
    };

    /* ---------- numericals ---------- */
    // bank text keeps LaTeX ("\\(30\\) km/h", "\\(144 \\text{ km/h}\\)"): read it as plain text for phrases and options
    function plainText(s) {
        return String(s == null ? '' : s).replace(/\\\\/g, '\\').replace(/\\\(|\\\)|\\\[|\\\]|\$\$?/g, '')
            .replace(/\\(?:text|mathrm)\s*\{([^}]*)\}/g, '$1').replace(/\\[,;!:]|\\ /g, ' ').replace(/\^\{?2\}?/g, '²')
            .replace(/[^\S\n]+/g, ' ').replace(/ ?\n\s*/g, '\n').replace(/ +([.,?)])/g, '$1').trim();   // keep line breaks: statement lists, columns
    }
    // an option is read as a quantity; "5%" offered for a rate per year is 5 %/year
    // a phrase copied from inside \( … \) ("5 \, \text{m}") is maths without delimiters: show it as maths
    const quote = s => { s = String(s).replace(/\\\(([\s\S]*?)\\\)/g, (a, x) => `$${x.trim()}$`); return /\\[a-zA-Z,]/.test(s) && !/\$/.test(s) ? `$${s}$` : s; };
    const optQty = (o, want) => {
        const q = Q.qty(plainText(o)) || Q.parseOption(o);
        if (q && q.unit === '%' && want && Q.UNITS[want] && dimKey(Q.UNITS[want].dim) === dimKey(Q.D(0, 0, -1))) return { v: q.v, unit: Q.unitKey('%/year') };
        // a bare number ("98", the question says "in SI unit") is in the answer's unit
        if (q && q.unit === '' && want && Q.UNITS[want] && dimKey(Q.UNITS[want].dim) !== dimKey(Q.DIM.none)) return { v: q.v, unit: want };
        return q;
    };
    // every quantity written in an option ("a = 5.2 m/s², T ≈ 14.4 N, the 6 kg block moving up") → [{v, unit}]
    function optQtys(o) {
        const t = plainText(o).replace(/\\approx|≈|~/g, ' ').replace(/\\[a-zA-Z]+/g, ' ');
        const out = [], rx = /(-?\d+(?:\.\d+)?)\s*([^\s,;()]+)?(?:\s+([^\s,;()]+))?/g;
        let m;
        while ((m = rx.exec(t))) {
            const tries = [m[2] && m[3] ? `${m[2]} ${m[3]}` : null, m[2]].filter(Boolean);
            const q = tries.map(u => Q.qty(`${m[1]} ${u}`)).find(q => q && q.unit !== '');
            if (q) out.push(q);
        }
        return out;
    }
    // an option with words or several quantities ("1.0 m/s², m₁ moves up", "a = 5.2 m/s², T = 14.4 N") matches when each
    // quantity in it is a value the engine found or a given ("the 6 kg block"), and one of them is the asked answer
    function compoundHits(options, answer, results) {
        const close = (q, r) => dimKey(dimOf(q.unit)) === dimKey(dimOf(r.unit)) && Math.abs(Q.val(Q.inUnit(q, r.unit).v) - Q.val(r.v)) <= 0.015 * Math.abs(Q.val(r.v)) + 1e-9;
        return options.map((o, i) => {
            const qs = optQtys(o);
            if (!qs.length) return -1;
            return qs.every(q => results.some(r => close(q, r))) && qs.some(q => close(q, answer)) ? i : -1;
        }).filter(i => i >= 0);
    }
    // "masses m and 2m", "at the same angle θ": a quantity the question never gives a number for. The record says
    // {sym, case, cancels: "m", times: 2}. Solved with a stand-in (m = 1 kg, θ = 30°) and again with another (3 kg, 50°):
    // equal answers show it cancels; different answers reject the record.
    const cancelText = g => `${g.times && g.times !== 1 ? g.times : ''}${g.cancels === 'th' ? 'θ' : g.cancels}`;
    function standIn(g, variant) {
        const S = Q.SYMBOLS && Q.SYMBOLS[g.sym];
        if (!S) throw new Error(`${g.sym}: no kind of quantity known for a stand-in value`);
        const ang = dimKey(S[2]) === dimKey(Q.DIM.ang), base = ang ? [30, 50][variant] : [1, 3][variant];
        return `${fmt(base * (g.times || 1))} ${ang ? '°' : Q.label(Q.unitFor('SI', S[2]))}`.trim();
    }
    const caseOf = (g, item) => g.case != null ? String(g.case) : g.stage ? g.stage : null;
    // a record names WHAT is known and wanted; stages come from the route-finder unless the record pins them
    function prepare(item, variant = 0) {
        const multiCase = new Set((item.given || []).map(g => String(g.case || 1))).size > 1;
        // case 2 of s_n is s_{n,2}, not s_n_2 (a double subscript does not render)
        const autoLabel = (sym, c) => {
            if (!multiCase) return symTex(sym);
            const t = symTex(sym), m = t.match(/^(\w+)_\{?([^}]*)\}?$/);
            return m ? `${m[1]}_{${m[2]},${c}}` : `${t}_${c}`;
        };
        if (item.stages) {
            const ans = item.answer_ref || `$${item.stages[item.stages.length - 1].id}`;
            return { stages: item.stages, answerRef: ans, routed: false, label: autoLabel };
        }
        if (!M.route) throw new Error('load math-route.js to solve a record without stages');
        const given = {}, same = [...(item.same || [])];
        // "with the same brakes" is written as {sym: "a", case: 2, same_as: "a@1"}: a link, not a value
        (item.given || []).forEach(g => { if (g.same_as) same.push([`${g.sym}@${g.case || 1}`, g.same_as]); else given[`${g.sym}@${g.case || 1}`] = g.cancels ? standIn(g, variant) : g.value; });
        // a rate written "5%" is 5 % per year when the symbol is a rate
        Object.keys(given).forEach(k => { const s = k.split('@')[0], q = Q.qty(given[k]), want = Q.SYMBOLS && Q.SYMBOLS[s];
            if (q && q.unit === '%' && want && dimKey(want[2]) === dimKey(Q.D(0, 0, -1))) given[k] = `${Q.txt(q.v)} %/year`;
            if (q && q.unit === '' && want && dimKey(want[2]) === dimKey(Q.DIM.ang)) given[k] = `${Q.txt(q.v)} °`; });
        // constants (g, G, h, c, N_A, R, k) the formulas use and the question did not state: the standard value, in every case
        const library = item.formulas || item.bank;
        if (Q.CONSTANTS) {
            const cases = [...new Set(['1', ...(item.given || []).map(g => String(g.case || 1))])], stated = {};
            const asked = new Set([].concat(item.find || [], item.total ? item.total.of : []).map(k => String(k).includes('@') ? String(k) : `${k}@1`));
            (item.given || []).forEach(g => { if (Q.CONSTANTS[g.sym] && !g.same_as) stated[g.sym] = g.value; });
            new Set((library || Object.keys(Q.FORMULAS)).flatMap(id => (Q.FORMULAS[String(id).split('@')[0]] || {}).consts || []))
                // never into the quantity asked for (g on another planet) or one linked to another case
                .forEach(sym => cases.forEach(c => { const k = `${sym}@${c}`; if (!given[k] && !asked.has(k) && !same.some(([a]) => a === k)) given[k] = stated[sym] || Q.CONSTANTS[sym]; }));
        }
        const spec = { given, same, find: item.find, formulas: library, pre: item.pre, total: item.total };
        let r;
        try { r = M.route(spec); } catch (e) {
            // "formulas" only settles which meaning a symbol has; a list that leaves a step out is widened, not fatal
            if (!library) throw e;
            // pinned formulas (body_up@1) stay pinned: only formulas the list does not name are added
            const named = new Set(library.map(id => String(id).split('@')[0]));
            r = M.route({ ...spec, formulas: library.some(id => String(id).includes('@')) ? [...library, ...Object.keys(Q.FORMULAS).filter(id => !named.has(id))] : undefined });
        }
        const finds = Array.isArray(item.find) ? item.find : [item.find];
        const want = item.answer_of ? finds.findIndex(f => f.split('@')[0] === item.answer_of) : 0;
        const answerRef = item.total ? r.total : Array.isArray(r.answer) ? r.answer[Math.max(0, want)] : r.answer;
        r.stages.forEach(s => { if (!s.label && s.find) s.label = autoLabel(s.find, s.case); });
        return { stages: r.stages, answerRef, routed: true, route: r, label: autoLabel, given, same };
    }
    function runStages(stages, answerRef) {
        if (M.routePlan) return M.solve(M.routePlan(stages, answerRef));
        return M.solve({ steps: stages.map(s => ({ id: s.id, tool: 'formula', params: { formula: s.formula, find: s.find, given: s.given } })), answer: answerRef });
    }
    const refOf = (v, recs) => { const [id, f] = v.slice(1).split('.'); const r = recs[id]; return f ? r[f] : r.value; };
    // the values a stage really used, in its unit system (and the same numbers with no unit change, for the slip)
    function stageValues(stage, rec, recs) {
        const vals = {}, raw = {}, conv = {};
        for (const [sym, v] of Object.entries(stage.given)) {
            const q = isRef(v) ? refOf(v, recs) : Q.qty(v);
            const to = SYS[rec.system][dimKey(dimOf(q.unit))];
            const c = Q.val(q.v) === 0 ? { v: q.v, unit: to } : Q.inUnit(q, to);
            vals[sym] = c.v;
            raw[sym] = isRef(v) ? c.v : q.v;   // "used 72 km/h as 72 m/s": same number, no change
            if (!isRef(v) && q.unit !== to && Q.val(q.v) !== 0) conv[sym] = { from: q, to };
        }
        return { vals, raw, conv };
    }
    function slipChoices(stage, rec, recs, answerAs) {
        const F = Q.FORMULAS[stage.formula], unit = rec.value.unit, { vals, raw, conv } = stageValues(stage, rec, recs);
        const show = v => qText(answerAs === 'magnitude' ? Math.abs(Q.val(v)) : Q.val(v), unit);
        const out = [{ text: show(rec.value.v), right: true }];
        const tryAdd = (why, f, move) => { try { out.push({ text: show(f()), why, move }); } catch (e) { /* a slip that divides by zero is no option */ } };
        const syms = Object.keys(conv);
        if (syms.length) {
            const c = conv[syms[0]];
            tryAdd(`used ${Q.qtxt(c.from)} as if it were ${Q.txt(c.from.v)} ${lbl(c.to)}: the unit was not changed first`, () => F.solve[stage.find][2](raw), 'units');
        }
        slipsOf(stage.formula, stage.find).forEach(([why, f, move]) => tryAdd(why, () => f(vals), move));
        if (answerAs !== 'magnitude' && Q.val(rec.value.v) < 0) tryAdd('dropped the minus sign', () => R.sub(R.of(0), rec.value.v), 'check');
        const right = out[0].text;
        return out.filter((o, i) => i === 0 || o.text !== right);
    }

    // put values into the rearranged formula, each value tagged with its symbol's colour class; unknowns stay letters
    function substituteTex(F, find, vals, withUnits, units, letters) {
        const template = F.solve[find][1];
        const plain = !/\^|\+|-|sqrt/.test(template);
        return template.replace(/\{(\w+)\}(\^2)?/g, (all, sym, pow) => {
            if (letters && letters.includes(sym)) return `\\htmlClass{sv sv-${sym}}{${symTex(sym)}}${pow || ''}`;
            if (!(sym in vals)) return all;
            const t = Q.tex(vals[sym]) + (F.vars[sym] && dimKey(F.vars[sym][1]) === dimKey(Q.DIM.ang) ? '^\\circ' : '');
            const u = withUnits && plain && lbl(units[sym]) && dimKey(F.vars[sym][1]) !== dimKey(Q.DIM.ang) ? `\\ ${uTex(units[sym])}` : '';
            const wrap = Q.val(vals[sym]) < 0 || (pow && !/^\d+(\.\d+)?$/.test(t));
            return `\\htmlClass{sv sv-${sym}}{${wrap ? `\\left(${t}\\right)` : t}${u}}${pow || ''}`;
        });
    }
    function unitsTex(F, find, units) {
        return F.solve[find][1].replace(/\{(\w+)\}(\^2)?/g, (all, sym, pow) => {
            if (!(sym in units)) return all;
            const l = lbl(units[sym]) || '1', t = uTex(units[sym]) || '1';
            return pow || l.includes('/') ? `(${t})${pow || ''}` : t;
        });
    }

    // km/h → m/s as unit_chain data (explainers.js draws and cancels it)
    function unitStr(u) {
        const [n, d] = TOK[u], b = bag(d);
        return [...n, ...Object.entries(b).map(([k, p]) => `${k}^-${p}`)].join(' ');
    }
    function chainData(from, to) {
        const fp = Q.UNITS[from.unit].parts || [from.unit], tp = Q.UNITS[to].parts || [to];
        const factors = [];
        fp.forEach((b, i) => {
            const t = tp[i];
            if (!t || b === t) return;
            const r = Q.val(R.div(Q.UNITS[b].f, Q.UNITS[t].f));
            const big = r >= 1 ? { num: { value: r, unit: t }, den: { value: 1, unit: b } } : { num: { value: 1, unit: t }, den: { value: 1 / r, unit: b } };
            factors.push(i === 0 ? big : { num: big.den, den: big.num });   // a unit below the line is cancelled from above
        });
        const out = Q.inUnit(from, to);
        return { start: { value: Q.val(from.v), unit: unitStr(from.unit) }, factors, result: { value: Number(fmt(Q.val(out.v))), unit: unitStr(to) } };
    }
    function unitsAsk(c, rnd) {
        const k = R.div(Q.UNITS[c.from.unit].f, Q.UNITS[c.to].f), right = Q.inUnit(c.from, c.to);
        const list = [{ text: qText(Q.val(right.v), c.to) },
            { text: qText(Q.val(R.div(c.from.v, k)), c.to), why: 'That uses the conversion factor upside down.' }];
        const fp = Q.UNITS[c.from.unit].parts, tp = Q.UNITS[c.to].parts;
        if (fp && tp) {
            const k0 = R.div(Q.UNITS[fp[0]].f, Q.UNITS[tp[0]].f);
            list.push({ text: qText(Q.val(R.mul(c.from.v, k0)), c.to), why: `That changes ${fp[0]} to ${tp[0]} but forgets ${fp[1]} → ${tp[1]}.` });
        }
        const m = mcq(list, rnd);
        return { prompt: `Change ${Q.qtxt(c.from)} to ${lbl(c.to)}.`, choices: m.choices.map(o => o.text), answer: m.answer, why: m.choices.map(o => o.why || '') };
    }

    function relationAsk(F, find, knowns, rnd, reason) {
        const m = mcq([{ text: `$${F.latex}$` }, ...F.confusions.map(c => ({ text: `$${c}$`, why: 'A common mix-up. Check it against the textbook form.' }))], rnd);
        const names = knowns.map(s => `$${symTex(s)}$`).join(', ');
        const wanted = (Array.isArray(find) ? find : [find]).map(s => `$${symTex(s)}$`).join(' and ');
        return {
            prompt: `Which relation links ${names} and the unknown ${wanted}?`, choices: m.choices.map(o => o.text), answer: m.answer, why: m.choices.map(o => o.why || ''),
            reason: reason || `It contains exactly ${names} (known) and ${wanted} (wanted), and nothing else.`
        };
    }
    const cleanNum = v => Q.tex(v) === String(Q.val(v)) || /^-?\d+(\.\d{1,2})?$/.test(Q.tex(v));

    /* ---------- the chapter's formula board: what is known (green), wanted (red), not yet known (yellow) ---------- */
    // Built when the item names its chapter bank (item.bank = formula ids). Step 1 matches each phrase to a quantity;
    // then before every stage the student picks, from the whole bank, a formula with exactly one non-green symbol.
    function boardState(item, prep, stages, recs) {
        const parent = {}, norm = k => k.includes('@') ? k : `${k}@1`;
        const canon = k => { k = norm(k); while (parent[k] && parent[k] !== k) k = parent[k]; return k; };
        (prep.same || []).forEach(([a, b]) => { const ra = canon(a), rb = canon(b); if (ra !== rb) parent[ra] = rb; });
        const known = new Set(), dims = {}, values = {};
        Object.entries(prep.given || {}).forEach(([k, v]) => {
            known.add(canon(k));
            const q = isRef(v) ? (recs && refOf(v, recs)) : Q.qty(v);
            if (q) { dims[canon(k)] = dimKey(dimOf(q.unit)); values[canon(k)] = q; }
        });
        const outKeys = st => st.tool === 'simultaneous' ? st.unknowns.map(u => canon(`${u}@${st.equations[0].case}`))
            : st.tool === 'combine' ? [] : [canon(`${st.find}@${st.case || 1}`)];
        const needed = new Set(stages.flatMap(outKeys));
        const targets = new Set((item.total ? item.total.of.filter(t => typeof t === 'string' && /^[A-Za-z]\w*(@\w+)?$/.test(t) && !Q.qty(t)) : [].concat(item.find || []))
            .map(canon));
        const bank = item.bank.map(id => Q.FORMULAS[id]).filter(Boolean);
        const syms = {};
        bank.forEach(F => Object.entries(F.vars).forEach(([s, [name, d]]) => { syms[s] = syms[s] || { name, dim: dimKey(d) }; }));
        // the value each stage finds, keyed like the board
        const results = {};
        stages.forEach(st => { const rec = recs && recs[st.id]; if (!rec) return; if (st.tool === 'simultaneous') st.unknowns.forEach(u => { results[canon(`${u}@${st.equations[0].case}`)] = rec[u]; }); else if (st.formula) results[canon(`${st.find}@${st.case || 1}`)] = rec.value; });
        // a quantity linked across cases (one string's T and a, one g) is one quantity: printed without a case number
        const shared = new Set((prep.same || []).map(([, b]) => canon(b)));
        return { canon, known, dims, needed, targets, bank, syms, outKeys, values, results, shared };
    }
    const BOARD_CLASS = { known: 'sv-bk', target: 'sv-bt', unknown: 'sv-bu' };
    // one formula with every symbol coloured for this case
    function boardTex(F, c, state, prep) {
        const status = s => { const k = state.canon(`${s}@${c}`); return state.known.has(k) ? 'known' : state.targets.has(k) ? 'target' : 'unknown'; };
        const paint = s => `\\htmlClass{${BOARD_CLASS[status(s)]}}{${state.shared && state.shared.has(state.canon(`${s}@${c}`)) ? symTex(s) : prep.label(s, c)}}`;
        const tpl = F.tpl_full || `{${F.subject}} = ${F.solve[F.subject][1]}`;
        return tpl.replace(/ \\times (?=\{)/g, '\\,').replace(/\{(\w+)\}/g, (all, s) => F.vars[s] ? paint(s) : all);
    }
    // which bank formulas apply here, and their state: ready (one non-green symbol), blocked (more), useless
    function boardRows(state, c, prep) {
        return state.bank.map(F => {
            const keys = Object.keys(F.vars).map(s => [s, state.canon(`${s}@${c}`)]);
            // a known value of another kind under this letter (s = 30 m/s is a speed here): the formula does not apply
            if (keys.some(([s, k]) => state.dims[k] && state.dims[k] !== dimKey(F.vars[s][1]))) return null;
            const open = keys.filter(([, k]) => !state.known.has(k));
            const gives = open.length === 1 ? open[0] : null;
            // a formula with nothing known and nothing wanted in it is not on this board
            if (!keys.some(([, k]) => state.known.has(k) || state.targets.has(k))) return null;
            let value = null, fits = true;
            if (gives && F.solve[gives[0]]) {
                try {
                    value = M.run('formula', { formula: F.id, find: gives[0], given: Object.fromEntries(keys.filter(([s]) => s !== gives[0]).map(([s, k]) => [s, state.values[k]])) }).value;
                    const want = state.results[gives[1]];
                    if (want && Q.UNITS[want.unit] && dimKey(dimOf(want.unit)) === dimKey(dimOf(value.unit))) fits = Math.abs(Q.val(Q.inUnit(value, want.unit).v) - Q.val(want.v)) <= 1e-9 * Math.max(1, Math.abs(Q.val(want.v)));
                } catch (e) { value = null; }
            }
            return { F, tex: boardTex(F, c, state, prep), open: open.map(([s]) => s), ready: !!gives, knownCount: keys.length - open.length,
                useful: !!gives && fits && (state.needed.has(gives[1]) || state.targets.has(gives[1])), wrongSituation: !!gives && !fits, value, gives: gives && gives[0] };
        }).filter(Boolean);
    }
    function boardMove(st, state, prep, rnd, stageTag) {
        const c = st.tool === 'simultaneous' ? st.equations[0].case : st.case || 1;
        const rows = boardRows(state, c, prep);
        const lab = s => `$${state.shared && state.shared.has(state.canon(`${s}@${c}`)) ? symTex(s) : prep.label(s, c)}$`;
        const rightRow = rows.find(r => r.F.id === st.formula);
        const wrongWhy = r => r.wrongSituation ? `It can be solved, but it is the ${r.F.name}${r.value ? ` (it gives ${Q.qtxt(r.value)})` : ''}; this situation needs the ${(rightRow || { F: Q.FORMULAS[st.formula] }).F.name}.`
            : r.ready ? (r.useful ? '' : `It can be solved (it gives ${lab(r.gives)}), but ${lab(r.gives)} is not needed on the way to the answer.`)
            : !r.open.length ? 'Everything in it is already known (all green): it gives nothing new.'
            : `It has ${r.open.length} unknowns here (${r.open.map(lab).join(', ')}): one formula gives only one unknown.`;
        if (st.tool === 'simultaneous') {
            const pair = st.equations.map(e => e.formula);
            // connected bodies: each formula is written for its own body (case), so it is drawn in that case
            const ownCases = new Set(st.equations.map(e => String(e.case))).size > 1;
            const texIn = (id, cc) => boardTex(Q.FORMULAS[id], cc, state, prep);
            const both = ownCases ? `$${st.equations.map(e => texIn(e.formula, e.case)).join('$ and $')}$` : `$${rows.filter(r => pair.includes(r.F.id)).map(r => r.tex).join('$ and $')}$`;
            const others = rows.filter(r => !pair.includes(r.F.id)).slice(0, 2).map(r => ({ text: `$${r.tex}$ alone`, why: wrongWhy(r) || 'One formula alone cannot fix two unknowns.' }));
            // the classic slip: the two bodies' equations swapped (the lighter body written as going down)
            if (ownCases && pair[0] !== pair[1]) others.unshift({ text: `$${texIn(pair[1], st.equations[0].case)}$ and $${texIn(pair[0], st.equations[1].case)}$`,
                why: 'Same two equations, but each is written for the other body: look again at which way each body moves.' });
            const m = mcq([{ text: both }, ...others.slice(0, 3)], rnd);
            return { kind: 'board', tag: 'Pick formulas' + stageTag, rows: rows.map(r => ({ tex: r.tex, ready: r.ready, open: r.open.length })), sim: true,
                pri: PRIORITY.relation, ask: { prompt: `No formula has just one unknown. Which two share the same two unknowns (${st.unknowns.map(s => lab(s)).join(', ')})?`, choices: m.choices.map(o => o.text), answer: m.answer, why: m.choices.map(o => o.why || '') } };
        }
        const right = rows.find(r => r.F.id === st.formula);
        // also right: another ready formula whose result is needed (the order of two independent stages is free)
        const also = rows.filter(r => r !== right && r.ready && r.useful);
        const wrong = rows.filter(r => r !== right && !also.includes(r));
        // the closest wrong picks: ready but not needed, then the fewest unknowns, the most knowns
        const pick = [...wrong.filter(r => r.ready), ...wrong.filter(r => !r.ready).sort((p, q) => p.open.length - q.open.length || q.knownCount - p.knownCount)]
            .filter((r, i, a) => a.indexOf(r) === i).slice(0, Math.max(0, 3 - also.length));
        const list = [{ text: `$${right ? right.tex : Q.FORMULAS[st.formula].latex}$` }, ...also.slice(0, 1).map(r => ({ text: `$${r.tex}$`, also: true })), ...pick.map(r => ({ text: `$${r.tex}$`, why: wrongWhy(r) }))];
        const m = mcq(list, rnd);
        const alsoIdx = m.choices.map((o, i) => o.also ? i : -1).filter(i => i >= 0);
        return { kind: 'board', tag: 'Pick a formula' + stageTag, pri: PRIORITY.relation,
            rows: rows.map(r => ({ tex: r.tex, ready: r.ready, useful: r.useful, open: r.open.length, chosen: r === right, other: r.wrongSituation })),
            ask: { prompt: `Which formula has just one unknown, the one you need next${stageTag ? '' : ''}?`, choices: m.choices.map(o => o.text), answer: m.answer, also: alsoIdx,
                why: m.choices.map(o => o.why || ''), reason: `$${right ? right.tex : ''}$ has only ${lab(st.find)} unknown; everything else in it is known.` } };
    }
    // step 1: each phrase of the question → the quantity it gives (a match-the-following); then what is asked
    function matchMove(item, state, prep, rnd) {
        const multi = new Set((item.given || []).map(g => String(g.case || 1))).size > 1;
        const cases = multi ? [...new Set((item.given || []).map(g => String(g.case || 1)))] : ['1'];
        const name = s => (state.syms[s] || { name: (Q.SYMBOLS && Q.SYMBOLS[s] ? Q.SYMBOLS[s][1] : s) }).name;
        const dimOfSym = s => state.syms[s] ? state.syms[s].dim : null;
        const option = (s, c) => `${name(s)} $${prep.label(s, c)}$`;
        // the formulas this question really uses come first: their symbols are the believable confusions
        const used = new Set((prep.stages || []).flatMap(st => st.formula ? Object.keys(Q.FORMULAS[st.formula].vars) : (st.equations || []).flatMap(e => Object.keys(Q.FORMULAS[e.formula].vars))));
        const sameKind = (s, c) => Object.keys(state.syms).filter(x => x !== s && state.syms[x].dim === dimOfSym(s))
            .sort((p, q) => used.has(q) - used.has(p))
            .flatMap(x => cases.map(cc => [x, cc])).concat(multi ? cases.filter(cc => cc !== String(c)).map(cc => [s, cc]) : [])
            .sort((p, q) => used.has(q[0]) - used.has(p[0]));
        const rows = [];
        (item.given || []).forEach(g => {
            const c = String(g.case || 1), lab = prep.label(g.sym, c);
            if (g.same_as) {
                const [os, oc] = g.same_as.split('@'), right = `$${lab} = ${prep.label(os, oc || 1)}$`;
                const alt = sameKind(os, oc || 1).filter(([x, cc]) => !(x === os && String(cc) === String(oc || 1)) && !(x === g.sym && String(cc) === c)).slice(0, 2)
                    .map(([x, cc]) => ({ text: `$${lab} = ${prep.label(x, cc)}$`, why: `“${quote(g.from)}” is not about the ${name(x)}.` }));
                alt.push({ text: `$${lab} = 0$`, why: `Nothing in “${quote(g.from)}” says it is zero.` }, { text: `$${lab}$ differs from $${prep.label(os, oc || 1)}$`, why: `Read it again: “${quote(g.from)}” says they are the same.` });
                const m = mcq([{ text: right }, ...alt], rnd);
                rows.push({ from: g.from, value: `same as $${prep.label(os, oc || 1)}$`, label: lab, hidden: true,
                    ask: g.ask || { prompt: `“${quote(g.from)}” tells you that…`, choices: m.choices.map(o => o.text), answer: m.answer, why: m.choices.map(o => o.why || '') } });
                return;
            }
            const value = g.cancels ? cancelText(g) : Q.qtxt(Q.qty(g.value) || { v: Q.R.of(0), unit: '' });
            const others = sameKind(g.sym, c).filter(([x, cc]) => !(x === g.sym && cc === c));
            const pickOthers = shuffle(others, rnd).map(o => o.x).slice(0, 3);
            const unitWord = (Q.qty(g.value) || {}).unit ? lbl(Q.qty(g.value).unit) : '';
            const otherKinds = pickOthers.length >= 2 ? [] : shuffle(Object.keys(state.syms).filter(x => state.syms[x].dim !== dimOfSym(g.sym) && !(Q.CONSTANTS || {})[x])
                .sort((p, q) => used.has(q) - used.has(p)).slice(0, 5), rnd).map(o => o.x).slice(0, 3 - pickOthers.length);
            const m = mcq([{ text: option(g.sym, c) }, ...pickOthers.map(([x, cc]) => ({ text: option(x, cc), why: `Look at what “${quote(g.from)}” describes: is it the ${name(x)}?` })),
                ...otherKinds.map(x => ({ text: option(x, c), why: unitWord ? `Look at the unit: a value in ${unitWord} cannot be the ${name(x)}.` : `A plain number cannot be the ${name(x)}.` }))], rnd);
            rows.push({ from: g.from, value, label: lab, hidden: !!g.hidden,
                ask: g.hidden && g.ask ? g.ask : { prompt: g.hidden ? `“${quote(g.from)}” tells you a value: ${value}. Of which quantity?` : `“${quote(g.from)}”: which quantity is ${value}?`, choices: m.choices.map(o => o.text), answer: m.answer, why: m.choices.map(o => o.why || '') } });
        });
        // what is asked
        const target = item.total ? null : [].concat(item.find || [])[0];
        if (target) {
            const [ts, tc] = target.split('@'), c = tc || '1';
            const others = sameKind(ts, c).slice(0, 3);
            if (others.length < 2) Object.keys(state.syms).filter(x => state.syms[x].dim !== dimOfSym(ts) && !(Q.CONSTANTS || {})[x] && used.has(x)).slice(0, 3 - others.length).forEach(x => others.push([x, c]));
            const m = mcq([{ text: option(ts, c) }, ...others.map(([x, cc]) => ({ text: option(x, cc), why: `Read the question again: what does it ask for?` }))], rnd);
            rows.push({ from: 'the question', value: '?', label: prep.label(ts, c), target: true, ask: { prompt: 'What does the question ask you to find?', choices: m.choices.map(o => o.text), answer: m.answer, why: m.choices.map(o => o.why || '') } });
        }
        return { kind: 'match', tag: 'What is given?', pri: PRIORITY.key_given, rows, ask: rows.length ? rows[0].ask : null };
    }

    // position given as x(t): velocity by differentiating, turning points, positions, then the legs
    function buildPosition(item) {
        if (!M.poly && typeof require !== 'undefined') require('./math-motion.js');
        const errors = [], rnd = seeded(item.id || item.problem), pos = item.position, find = item.find;
        const [from, to] = item.interval || [];
        let rec;
        try { rec = M.run('position', { x: pos.x, find, from, to, at: item.at, x_unit: pos.x_unit, t_unit: pos.t_unit }); } catch (e) { return { ok: false, errors: [`engine: ${e.message}`] }; }
        const problemText = plainText(item.problem);
        if (pos.from && !problemText.includes(plainText(pos.from))) errors.push(`position: phrase "${pos.from}" is not in the problem`);
        const P = M.poly, c = P.parsePoly(pos.x), u = rec.units, T = t => `${Q.tex(t)}\\ \\text{${lbl(u.t)}}`;
        const what = { distance: 'distance travelled', displacement: 'displacement', v: 'velocity', a: 'acceleration', turn: 'time when it turns back' }[find];
        const moves = [{ kind: 'given', tag: 'Given', pri: null, asks: [],
            rows: [{ sym: 'x', label: 'x(t)', value: `$x = ${rec.x_tex}$`, from: pos.from || '', hidden: false, g: -1 },
                ...(from ? [{ sym: 't', label: 't', value: `${Q.qtxt(Q.qty(from))} to ${Q.qtxt(Q.qty(to))}`, from: '', hidden: false, g: -1 }] : []),
                ...(item.at ? [{ sym: 't', label: 't', value: Q.qtxt(Q.qty(item.at)), from: '', hidden: false, g: -1 }] : [])],
            find: { label: { distance: 'd', displacement: '\\Delta x', v: 'v', a: 'a', turn: 't' }[find], what, unit: lbl(rec.value.unit) } }];
        // differentiate: the slips are not multiplying by the power, and multiplying without lowering it
        const noMul = P.polyTex(c.slice(1)), keepPow = P.polyTex(c.map((x, k) => k ? R.mul(x, R.of(k)) : R.of(0)));
        const dm = mcq([{ text: `$v = ${rec.v_tex}$` }, { text: `$v = ${noMul}$`, why: 'Each power comes down as a multiplier: $\\tfrac{d}{dt}t^n = n\\,t^{n-1}$.' },
            { text: `$v = ${keepPow}$`, why: 'The power also drops by one: $\\tfrac{d}{dt}t^n = n\\,t^{n-1}$.' }], rnd);
        moves.push({ kind: 'work', tag: 'Velocity', pri: PRIORITY.relation, lines: [`v = \\dfrac{dx}{dt} = ${rec.v_tex}`], say: 'Velocity is how fast the position changes: differentiate each term.',
            ask: { prompt: `Differentiate $x = ${rec.x_tex}$. What is $v$?`, choices: dm.choices.map(o => o.text), answer: dm.answer, why: dm.choices.map(o => o.why || '') } });
        let finalAsk = null, slips = null, lhs = moves[0].find.label, result = Q.qtex(rec.value);
        if (find === 'a') moves.push({ kind: 'work', tag: 'Acceleration', lines: [`a = \\dfrac{dv}{dt} = ${rec.a_tex}`], say: 'Differentiate once more.' });
        if (find === 'distance' || find === 'turn') {
            const turns = (find === 'turn' ? [rec.value.v] : rec.turns);
            moves.push({ kind: 'work', tag: 'Turning points', pri: PRIORITY.plan, say: 'The body turns back where $v = 0$ and changes sign.',
                lines: [turns.length ? `${rec.v_tex} = 0 \\;\\Rightarrow\\; t = ${turns.map(T).join(',\\ ')}` : `v \\ne 0 \\text{ inside the interval}`],
                ask: find === 'distance' ? { prompt: 'Why find where $v = 0$ before adding distances?', choices: ['The body may turn back there: each leg must be added as a positive length', 'To find the acceleration', 'Distance is $x$ at the last instant'], answer: 0,
                    why: ['', 'Acceleration is not needed for the distance.', 'That is the position, and it ignores any turning back on the way.'] } : null });
        }
        if (find === 'distance') {
            moves.push({ kind: 'work', tag: 'Positions', say: 'Position at the start, at each turning point and at the end:', lines: rec.points.map(pt => `x(${Q.tex(pt.t)}) = ${Q.tex(pt.x)}\\ \\text{${lbl(u.x)}}`) });
            const legs = rec.legs, abs = v => Math.abs(Q.val(v));
            const list = [{ text: Q.qtxt(rec.value) },
                { text: qText(abs(rec.displacement.v), u.x), why: 'found the displacement (end minus start), not the distance: the body turned back on the way', move: 'work' }];
            if (legs.length > 1) list.push({ text: qText(legs.slice(0, -1).reduce((s, l) => s + abs(l), 0), u.x), why: 'left out the last leg, after the final turning point', move: 'work' });
            list.push({ text: qText(Math.abs(legs.reduce((s, l, i) => s + (i % 2 ? -abs(l) : abs(l)), 0)), u.x), why: 'subtracted the legs where the body moved back instead of adding their lengths', move: 'work' });
            slips = list.filter((o, i) => i === 0 || !list.slice(0, i).some(p => p.text === o.text)).map((o, i) => ({ ...o, right: i === 0 }));
            const m = mcq(slips, rnd);
            result = `${rec.leg_tex} = ${Q.qtex(rec.value)}`;
            finalAsk = { prompt: 'Add the legs. Distance $= \\;?$', choices: m.choices.map(o => o.text), answer: m.answer, why: m.choices.map(o => o.why ? `Looks like you ${o.why}.` : '') };
        }
        moves.push({ kind: 'compute', tag: 'Work out', lhs, result, pri: PRIORITY.compute_final, ask: finalAsk, engine: rec.steps.map(s => s.text), slips });
        moves.push({ kind: 'answer', tag: 'Answer', text: `$${lhs} = ${Q.qtex(rec.value)}$`, note: item.answer_note || '' });
        const asked = moves.filter(m => m.pri != null && m.ask).sort((a, b) => a.pri - b.pri).slice(0, ASK_BUDGET);
        moves.forEach(m => { m.asked = asked.includes(m); });
        let key = null;
        if (item.options) {
            const target = rec.value;
            const hits = item.options.map((o, i) => { const q = optQty(o, target.unit); return q && Q.UNITS[q.unit] && dimKey(dimOf(q.unit)) === dimKey(dimOf(target.unit)) && Math.abs(Q.val(Q.inUnit(q, target.unit).v) - Q.val(target.v)) <= 0.015 * Math.abs(Q.val(target.v)) + 1e-300 ? i : -1; }).filter(i => i >= 0);
            key = { ok: hits.length === 1 && hits[0] === item.correct, matches: hits, engine_index: hits.length === 1 ? hits[0] : null };
            if (!key.ok) errors.push(`answer key: engine gives ${Q.qtxt(target)}, matching option(s) ${JSON.stringify(hits)}, stored correct is ${item.correct}`);
        }
        const sig = `position:${find}`;
        return { ok: !errors.length, errors, kind: 'numerical', moves, answer: Q.qtxt(rec.value), answer_tex: Q.qtex(rec.value), answer_value: Q.val(rec.value.v), answer_unit: rec.value.unit, key,
            signature: sig, method_key: sig, routed: false, shortest: null, stages: [], skeleton: skeleton(moves), records: [{ id: 'x', summary: rec.summary }], problem_text: problemText };
    }

    // {{answer}} and {{<given label or sym>}} in the record's own words (answer_note, insight, situation, plan, check,
    // a given's ask) are filled from the engine's answer and the givens, so the stored question and every new-numbers
    // version state the numbers they really have. Literal numbers still work; twin() maps or hides them.
    const REF = /\{\{\s*(\w+)\s*\}\}/g;
    function fillRefs(item, answer, errors) {
        const mag = item.answer_as === 'magnitude' && Q.val(answer.v) < 0 ? { v: R.mul(answer.v, R.of(-1)), unit: answer.unit } : answer;
        const one = s => typeof s !== 'string' ? s : s.replace(REF, (all, k) => {
            if (k === 'answer') return Q.qtxt(mag);
            const g = (item.given || []).find(x => x.label === k) || (item.given || []).find(x => x.sym === k);
            const q = g && !isRef(g.value) ? Q.qty(g.value) : null;
            if (!q) { errors.push(`reference {{${k}}}: no given with that label or symbol and a value`); return all; }
            return Q.qtxt(q);
        });
        const deep = x => typeof x === 'string' ? one(x) : Array.isArray(x) ? x.map(deep)
            : x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([k, v]) => [k, deep(v)])) : x;
        if (!JSON.stringify(item).includes('{{')) return item;
        const out = { ...item, given: (item.given || []).map(g => g.ask ? { ...g, ask: deep(g.ask) } : g) };
        TWIN_TEXT.forEach(k => { if (item[k] != null) out[k] = deep(item[k]); });
        return out;
    }
    function buildNumerical(item) {
        if (item.position) return buildPosition(item);
        const errors = [], rnd = seeded(item.id || item.problem);
        let prep, res;
        try { prep = prepare(item); res = runStages(prep.stages, prep.answerRef); } catch (e) { return { ok: false, errors: [`engine: ${e.message}`] }; }
        // a quantity said to cancel must really cancel: the second stand-in gives the same answer
        const cancels = (item.given || []).filter(g => g.cancels);
        if (cancels.length) {
            let other;
            try { const p2 = prepare(item, 1); other = runStages(p2.stages, p2.answerRef).answer; } catch (e) { other = null; }
            const a1 = Q.val(res.answer.v), a2 = other && Q.val(Q.inUnit(other, res.answer.unit).v);
            if (other == null || Math.abs(a1 - a2) > 1e-6 * Math.max(1, Math.abs(a1))) return { ok: false, errors: [`engine: the answer depends on ${[...new Set(cancels.map(g => g.cancels))].join(', ')} (${Q.qtxt(res.answer)} with one stand-in value, ${other ? Q.qtxt(other) : 'no answer'} with another): it does not cancel, so the question needs its value`] };
        }
        const stages = prep.stages, recs = {}, moves = [];
        res.records.forEach(r => { recs[r.id] = r.rec; });
        const answer = res.answer;
        item = fillRefs(item, answer, errors);
        const solving = stages.filter(s => s.tool !== 'combine');
        const multi = solving.length > 1 || solving.some(s => s.tool === 'simultaneous');
        const givens = item.given || [];
        const problemText = plainText(item.problem);
        // every given phrase must be in the problem text: the "read the question" highlight depends on it
        // (both read as plain text: generated questions carry LaTeX such as "$15\,\text{m s}^{-1}$")
        givens.forEach(g => { if (g.from && !problemText.includes(plainText(g.from))) errors.push(`given ${g.label || g.sym}: phrase "${g.from}" is not in the problem`); });
        const stageNo = id => solving.findIndex(t => t.id === id) + 1;
        const givenFor = (st, sym) => givens.find(g => g.sym === sym && (g.stage === st.id || (g.case != null && st.case != null && String(g.case) === String(st.case)))) ||
            (st === solving[0] ? givens.find(g => g.sym === sym && !g.stage && g.case == null) : null);
        const refLabel = v => {
            const [id, f] = v.slice(1).split('.'), st = stages.find(t => t.id === id) || {};
            if (st.tool === 'combine') return `${st.label ? `$${st.label}$` : ''} (combined)`;
            return `= $${f ? prep.label(f, (st.cases || [])[0] || 1) : st.label || id}$ (stage ${stageNo(id)})`;
        };

        if (item.situation) moves.push({ kind: 'situation', tag: 'Picture it', pri: PRIORITY.situation, ask: item.situation });
        if (cancels.length) {
            const letter = c => c === 'th' ? '\\theta' : c;
            const names = [...new Set(cancels.map(g => letter(g.cancels)))];
            const shown = cancels.map(g => `$${prep.label(g.sym, g.case || 1)} = ${g.times && g.times !== 1 ? g.times : ''}${letter(g.cancels)}$`).join(', ');
            moves.push({ kind: 'insight', tag: 'No number for ' + names.join(', '), text: `The question gives ${shown} but no number for $${names.join('$, $')}$. It is in every term, so it cancels: any value gives the same answer. The steps use $${cancels.map(g => `${letter(g.cancels)} = ${Q.qtex(Q.qty(standIn({ ...g, times: 1 }, 0)))}`).filter((t, i, a) => a.indexOf(t) === i).join('$, $')}$ (another value gives the same answer: checked).` });
        }
        if (multi) {
            const map = solving.map(s => {
                if (s.tool === 'simultaneous') {
                    const F = Q.FORMULAS[s.equations[0].formula];
                    const own = s.equations.some(e => e.formula !== s.equations[0].formula);
                    return { label: s.unknowns.map(symTex).join(', '), latex: own ? s.equations.map(e => Q.FORMULAS[e.formula].latex).join(',\\quad ') : `${F.latex}\\ \\text{twice}`, say: s.say || (own ? `one equation for each ${item.case_word || 'case'}; both share $${s.unknowns.map(symTex).join('$ and $')}$` : `two equations (${s.equations.length} intervals) share $${s.unknowns.map(symTex).join('$ and $')}$`),
                        needs: s.equations.flatMap((e, i) => Object.entries(e.given).map(([sym, v]) => ({ label: prep.label(sym, e.case), from: isRef(v) ? (stages.find(t => t.id === v.slice(1).split('.')[0]) || {}).tool === 'combine' ? 'combine' : `stage ${stageNo(v.slice(1).split('.')[0])}` : null }))) };
                }
                const F = Q.FORMULAS[s.formula];
                return { label: s.label || symTex(s.find), latex: F.latex, say: s.say || '',
                    needs: Object.entries(s.given).map(([sym, v]) => {
                        const g = givenFor(s, sym);
                        return { label: (g && g.label) || prep.label(sym, s.case || 1), from: isRef(v) ? `stage ${stageNo(v.slice(1).split('.')[0])}` : null };
                    }) };
            });
            moves.push({ kind: 'plan', tag: 'Plan', pri: PRIORITY.plan, ask: item.plan, map, route: prep.routed ? 'found by the route-finder' : 'from the record' });
        }
        // with the chapter's formula bank: match the givens first, then a board before every stage
        const board = item.bank && prep.routed ? boardState(item, prep, stages, recs) : null;
        if (board) moves.push(matchMove(item, board, prep, rnd));

        let prevFormula = null;
        stages.forEach((st, si) => {
            const rec = recs[st.id], isLast = st.id === prep.answerRef.slice(1).split('.')[0];
            const stageTag = solving.length > 1 && st.tool !== 'combine' ? ` · stage ${stageNo(st.id)}` : '';
            if (st.tool === 'combine') { moves.push(combineMove(st, rec, rnd, recs, isLast)); return; }
            if (board) {
                // what earlier stages found is green now
                stages.slice(0, si).forEach(p => board.outKeys(p).forEach(k => { board.known.add(k); if (p.formula) board.dims[k] = dimKey(Q.FORMULAS[p.formula].vars[p.find][1]); if (board.results[k]) board.values[k] = board.results[k]; }));
                moves.push(boardMove(st, board, prep, rnd, stageTag));
            }
            if (st.tool === 'simultaneous') { simMoves(st, rec, recs, stages, item, prep, rnd, moves, stageTag); prevFormula = st.equations[0].formula; return; }
            const F = Q.FORMULAS[st.formula];
            // given: explicit values shown; a hidden one (rest → 0, "same brakes" → same a) is the decision to ask
            const rows = Object.entries(st.given).map(([sym, v]) => {
                const g = givenFor(st, sym) || {};
                return { sym, label: g.label || prep.label(sym, st.case || 1), value: isRef(v) ? refLabel(v) : g.cancels ? `${cancelText(g)} (taken as ${Q.qtxt(Q.qty(v))})` : Q.qtxt(Q.qty(v)), from: g.from || (Q.CONSTANTS && Q.CONSTANTS[sym] && !isRef(v) ? 'constant: the standard value' : ''), constant: !g.from && !!(Q.CONSTANTS && Q.CONSTANTS[sym]), hidden: !!g.hidden, g: givens.indexOf(g) };
            });
            const asks = board ? [] : rows.filter(r => r.hidden).map(r => givens[r.g]).map(g => {
                if (g.ask) return { g: givens.indexOf(g), key: !!g.key, ask: g.ask };
                const syms = Object.keys(F.vars), lab = s => (rows.find(x => x.sym === s) || {}).label || symTex(s);
                const m = mcq([{ text: `$${lab(g.sym)} = 0$` }, ...syms.filter(s => s !== g.sym && s !== st.find).map(s => ({ text: `$${lab(s)} = 0$`, why: rows.find(x => x.sym === s) ? `$${lab(s)}$ is ${rows.find(x => x.sym === s).value} here.` : '' }))], rnd);
                return { g: givens.indexOf(g), key: !!g.key, ask: { prompt: `“${quote(g.from)}” tells you that…`, choices: m.choices.map(c => c.text), answer: m.answer, why: m.choices.map(c => c.why || '') } };
            });
            moves.push({
                kind: 'given', tag: 'Given' + stageTag, rows, asks,
                find: { label: st.label || symTex(st.find), what: F.vars[st.find][0], unit: lbl(rec.value.unit) },
                pri: asks.some(a => a.key) ? PRIORITY.key_given : asks.length ? PRIORITY.given : null
            });
            // units: change them before putting values in
            if ((rec.conversions || []).length) {
                const cs = rec.conversions.map(c => {
                    const from = Q.qty(st.given[c.sym]);
                    return { sym: c.sym, label: (givenFor(st, c.sym) || {}).label || symTex(c.sym), from: Q.qtxt(from), to: lbl(Q.unitKey(c.to)), value: Q.qtxt(c.value), chain: chainData(from, Q.unitKey(c.to)) };
                });
                const first = rec.conversions[0];
                moves.push({ kind: 'units', tag: 'Units' + stageTag, pri: PRIORITY.units, convs: cs, system: rec.system === 'SI' ? 'metres and seconds' : 'km and hours',
                    ask: unitsAsk({ from: Q.qty(st.given[first.sym]), to: Q.unitKey(first.to) }, rnd) });
            }
            // relation (asked once per formula), rearranged when the unknown is not its subject
            moves.push({
                kind: 'relation', tag: 'Formula' + stageTag, latex: F.latex, name: F.name,
                rearranged: st.find !== F.subject ? F.solve[st.find][0] : null,
                pri: st.formula === prevFormula || board ? null : PRIORITY.relation,
                ask: st.formula === prevFormula || board ? null : relationAsk(F, st.find, Object.keys(st.given), rnd),
                same: st.formula === prevFormula
            });
            prevFormula = st.formula;
            // substitute + units cancel
            const { vals } = stageValues(st, rec, recs);
            const units = Object.fromEntries(Object.keys(vals).map(s => [s, SYS[rec.system][dimKey(F.vars[s][1])]]));
            const ua = unitAlgebra(F, st.find, units);
            const lhs = st.label || symTex(st.find);
            moves.push({
                kind: 'substitute', tag: 'Put in' + stageTag, lhs,
                tex: substituteTex(F, st.find, vals, true, units),
                // s_nth: n counts seconds, so its units line is a note instead of a cancellation
                units: F.unit_note ? null : `${unitsTex(F, st.find, units)}${ua.cancel ? ` = ${ua.cancel}` : ''} = ${uTex(rec.value.unit) || '\\text{no unit}'}`,
                unit_note: F.unit_note || null
            });
            // compute: ask the value when it is the final answer or a clean number
            const clean = cleanNum(rec.value.v);
            const slips = slipChoices(st, rec, recs, isLast ? item.answer_as : null);
            if (isLast && CHAIN_SLIPS[methodKey(stages)]) {
                const extra = CHAIN_SLIPS[methodKey(stages)](stages).map(([why, q, move]) => ({ text: qText(Q.val(Q.inUnit(q, rec.value.unit).v), rec.value.unit), why, move }));
                slips.splice(1, 0, ...extra.filter(e => !slips.some(x => x.text === e.text)));
            }
            const m = mcq(slips, rnd);
            moves.push({
                kind: 'compute', tag: 'Work out' + stageTag, lhs, result: `${Q.qtex(rec.value)}${Q.approx(rec.value.v) ? `${Q.approx(rec.value.v)}\\ \\text{${lbl(rec.value.unit)}}` : ''}`,
                keep_exact: !clean && !isLast ? `Keep $${Q.tex(rec.value.v)}$ as it is for the next stage: rounding now makes the final answer drift.` : null,
                pri: isLast ? PRIORITY.compute_final : clean ? PRIORITY.compute : null,
                ask: isLast || clean ? { prompt: `$${lhs} = ${substituteTex(F, st.find, vals, false, units)} = \\;?$`, choices: m.choices.map(c => c.text), answer: m.answer, why: m.choices.map(c => c.why ? `Looks like you ${c.why}.` : '') } : null,
                engine: rec.steps.map(s => s.text), slips: isLast ? slips : undefined
            });
            // unit of the result: worth asking when units cancel (km/h × h → km)
            if (item.ask_unit && isLast) {
                const opts = [...new Set([lbl(rec.value.unit), ...Object.values(st.given).filter(v => !isRef(v)).map(v => lbl(Q.qty(v).unit))])].filter(Boolean);
                const mu = mcq(opts.map((t, i) => ({ text: t, why: i ? 'Multiply the units too: a unit on top cancels the same unit below.' : '' })), rnd);
                moves.splice(moves.length - 2, 0, { kind: 'unit_result', tag: 'Unit first', pri: PRIORITY.unit_result,
                    ask: { prompt: `Before the numbers: what unit will $${lhs}$ come out in?`, choices: mu.choices.map(c => c.text), answer: mu.answer, why: mu.choices.map(c => c.why || '') } });
            }
        });

        // a slip in an earlier stage, carried through the rest of the chain, is a wrong final answer too
        const finalMove = moves.filter(m => m.slips).pop();
        if (finalMove) {
            const have = new Set(finalMove.slips.map(s => s.text));
            carriedSlips(prep, recs, item.answer_as).forEach(s => { if (!have.has(s.text)) { have.add(s.text); finalMove.slips.push(s); } });
        }

        if (item.check) moves.push({ kind: 'check', tag: 'Sense check', pri: PRIORITY.check, ask: item.check });
        const ansStage = stages.find(s => s.id === prep.answerRef.slice(1).split('.')[0]);
        const ansLabel = item.answer_label || (ansStage.tool === 'simultaneous' ? symTex(prep.answerRef.split('.')[1]) : ansStage.label || symTex(ansStage.find));
        moves.push({ kind: 'answer', tag: 'Answer', text: `$${ansLabel} = ${Q.qtex(answer)}$`, note: item.answer_note || '' });
        if (item.insight) moves.push({ kind: 'insight', tag: 'Shortcut', text: item.insight });

        // the ask budget: keep the highest-priority decisions, show the rest
        const asked = moves.filter(m => m.pri != null && (m.ask || (m.asks && m.asks.length))).sort((a, b) => a.pri - b.pri).slice(0, ASK_BUDGET);
        moves.forEach(m => { m.asked = asked.includes(m); });

        // the answer key check: does the engine land on the stored correct option? (text and letter both checked)
        let key = null;
        if (item.options) {
            const target = item.answer_as === 'magnitude' ? { v: R.of(Math.abs(Q.val(answer.v))), unit: answer.unit } : answer;
            let hits = item.options.map((o, i) => { const q = optQty(o, answer.unit); return q && Q.UNITS[q.unit] && dimKey(dimOf(q.unit)) === dimKey(dimOf(answer.unit)) && Math.abs(Q.val(Q.inUnit(q, answer.unit).v) - Q.val(target.v)) <= 0.015 * Math.abs(Q.val(target.v)) + 1e-300 ? i : -1; }).filter(i => i >= 0);
            let decided = null;
            if (!hits.length) {
                // options with two quantities (a and T): every value the stages found counts
                const results = [...res.records.flatMap(r => [r.rec.value, ...(r.rec.unknowns || []).map(u => r.rec[u])]), ...(item.given || []).map(g => g.value && Q.qty(g.value))].filter(q => q && q.unit !== undefined);
                hits = compoundHits(item.options, target, results);
                // same numbers, different words ("moving up" / "moving down"): the record's wrong-option list decides
                if (hits.length > 1 && item.distractors) {
                    const wrong = new Set(item.distractors.map(d => String(d.option).replace(/\\\\/g, '\\').trim()));
                    const left = hits.filter(i => !wrong.has(String(item.options[i]).replace(/\\\\/g, '\\').trim()));
                    if (left.length === 1) { hits = left; decided = 'record'; }
                }
            }
            key = { ok: hits.length === 1 && hits[0] === item.correct, matches: hits, engine_index: hits.length === 1 ? hits[0] : null, ...(decided ? { words_decided_by: decided } : {}) };
            if (!key.ok) errors.push(`answer key: engine gives ${Q.qtxt(answer)}, matching option(s) ${JSON.stringify(hits)}, stored correct is ${item.correct}`);
            if (item.correct_letter != null && hits.length === 1 && 'ABCD'.indexOf(item.correct_letter) !== hits[0]) {
                key.letter_ok = false;
                key.letter_note = `letter column says ${item.correct_letter} (${item.options['ABCD'.indexOf(item.correct_letter)]}) but the engine and the stored answer text say ${'ABCD'[hits[0]]}`;
            }
        }
        if (item.expect) {
            const e = Q.qty(item.expect);
            if (!e || Math.abs(Q.val(Q.inUnit(e, answer.unit).v) - Q.val(answer.v)) > 1e-6 * Math.max(1, Math.abs(Q.val(answer.v)))) errors.push(`expected ${item.expect}, engine gives ${Q.qtxt(answer)}`);
        }
        const sig = M.routeSignature ? M.routeSignature(stages) : stages.map(s => `${s.formula}:${s.find}`).join('>');
        // was a shorter route available than the one pinned by the record?
        let shortest = null;
        if (!prep.routed && M.route && item.find) { try { shortest = M.route({ given: Object.fromEntries(givens.filter(g => !g.same_as).map(g => [`${g.sym}@${g.case || 1}`, g.value])), same: [...(item.same || []), ...givens.filter(g => g.same_as).map(g => [`${g.sym}@${g.case || 1}`, g.same_as])], find: item.find, formulas: item.formulas, pre: item.pre }).signature; } catch (e) { shortest = null; } }
        return { ok: !errors.length, errors, kind: 'numerical', moves, answer: Q.qtxt(answer), answer_tex: Q.qtex(answer), answer_value: Q.val(answer.v), answer_unit: answer.unit, key,
            signature: sig, method_key: methodKey(stages), routed: prep.routed, shortest, stages,
            skeleton: skeleton(moves), records: res.records.map(r => ({ id: r.id, summary: r.rec.summary })), problem_text: problemText };
    }
    // every non-final stage's slips, re-run through the later stages: "used one train's length only" → 6 s
    function carriedSlips(prep, recs, answerAs) {
        const finalId = prep.answerRef.slice(1).split('.')[0], out = [];
        const lit = q => `${'f' in q.v ? q.v.f : q.v.d === 1 ? q.v.n : `${q.v.n}/${q.v.d}`} ${q.unit}`;   // exact: "50/9 m/s^2"
        const swapRef = (x, id, text) => typeof x === 'string' ? (x === `$${id}` ? text : x)
            : Array.isArray(x) ? x.map(y => swapRef(y, id, text)) : x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([k, y]) => [k, swapRef(y, id, text)])) : x;
        const solving = prep.stages.filter(s => s.tool !== 'combine');
        prep.stages.forEach(st => {
            if (st.id === finalId || st.tool === 'simultaneous') return;
            const rec = recs[st.id], alts = [];
            const where = st.tool === 'combine' ? '' : solving.length > 1 ? ` (stage ${solving.indexOf(st) + 1})` : '';
            if (st.tool === 'combine') {
                const read = v => isRef(v) ? refOf(v, recs) : Q.qty(v), a = read(st.params.a), b = read(st.params.b);
                if (st.params.op === '+') alts.push([a, `used only ${Q.qtxt(a)} instead of ${Q.qtxt(a)} + ${Q.qtxt(b)}`, 'combine'], [b, `used only ${Q.qtxt(b)} instead of ${Q.qtxt(a)} + ${Q.qtxt(b)}`, 'combine']);
            } else {
                const F = Q.FORMULAS[st.formula], unit = SYS[rec.system][dimKey(F.vars[st.find][1])], { vals, raw, conv } = stageValues(st, rec, recs);
                const add = (why, f, move) => { try { alts.push([{ v: f(), unit }, `${why}${where}`, move]); } catch (e) { /* a slip that divides by zero */ } };
                if (Object.keys(conv).length) { const c = conv[Object.keys(conv)[0]]; add(`used ${Q.qtxt(c.from)} as if it were ${Q.txt(c.from.v)} ${lbl(c.to)}: the unit was not changed first`, () => F.solve[st.find][2](raw), 'units'); }
                slipsOf(st.formula, st.find).forEach(([why, f, move]) => add(why, () => f(vals), move));
            }
            alts.forEach(([q, why, move]) => {
                try {
                    const stages = prep.stages.map(s => s.id === st.id ? s : swapRef(s, st.id, lit(q)));
                    const res = runStages(stages.filter(s => s.id !== st.id), prep.answerRef);
                    const x = answerAs === 'magnitude' ? Math.abs(Q.val(res.answer.v)) : Q.val(res.answer.v);
                    if (Number.isFinite(x)) out.push({ text: qText(x, res.answer.unit), why, move, right: false, carried: true });
                } catch (e) { /* the slipped value breaks a later stage (a negative under a root): no option */ }
            });
        });
        return out;
    }

    // the method without the unknowns' names: questions that chain the same formulas are siblings
    function methodKey(stages) {
        return stages.map(s => s.tool === 'simultaneous' ? `sim(${s.equations.map(e => e.formula).join('+')})` : s.tool === 'combine' ? 'combine' : s.formula).join('>');
    }

    // "64 m in the next 4 s" → distance from t = 0 (the key reading step of interval questions)
    // a closing combine (reaction + braking distance, up + down) adds stage results, so its params can be refs
    function combineMove(st, rec, rnd, recs, isLast) {
        const read = v => isRef(v) ? refOf(v, recs) : Q.qty(v);
        const a = read(st.params.a), b = read(st.params.b), op = st.params.op;
        const right = rec.value;
        const list = [{ text: Q.qtxt(right) }];
        if (op === '+') {
            list.push({ text: Q.qtxt(b), why: `${Q.qtxt(b)} is only one part; ${st.say || 'the total'} includes ${Q.qtxt(a)} too.`, move: 'combine' });
            if (isLast) list.push({ text: Q.qtxt(a), why: `${Q.qtxt(a)} is only one part; ${st.say || 'the total'} includes ${Q.qtxt(b)} too.`, move: 'combine' });
            try { list.push({ text: Q.qtxt(M.run('combine', { a: b, b: a, op: '-' }).value), why: 'Subtracting gives the difference between the parts, not the total.', move: 'combine' }); } catch (e) { /* units differ */ }
        }
        const m = mcq(list, rnd);
        // the last stage carries its slips, so a picked wrong option can be explained
        const slips = isLast ? list.map((c, i) => i ? { ...c, right: false, why: `took ${c.text}: ${c.why.charAt(0).toLowerCase()}${c.why.slice(1)}` } : { ...c, right: true }) : undefined;
        return { kind: 'combine', tag: 'Combine', pri: st.key === false ? PRIORITY.given : PRIORITY.key_given, label: st.label || '',
            text: `$${st.label ? st.label + ' = ' : ''}${Q.qtex(a)} ${op === '-' ? '-' : op} ${Q.qtex(b)} = ${Q.qtex(right)}$`, say: st.say || '',
            ask: { prompt: st.prompt || `What is ${st.say || 'the total'}?`, choices: m.choices.map(c => c.text), answer: m.answer, why: m.choices.map(c => c.why || '') }, slips };
    }

    // two equations in two unknowns: relation → set up both (ask the harder one) → eliminate (ask the answer)
    function simMoves(st, rec, recs, stages, item, prep, rnd, moves, stageTag) {
        const [x, y] = st.unknowns, F = Q.FORMULAS[st.equations[0].formula];
        const caseName = c => (item.case_labels || {})[c] || `${item.case_word || 'case'} ${c}`;
        const sameFormula = st.equations.every(e => e.formula === st.equations[0].formula);
        if (sameFormula) {
            const knownSyms = Object.keys(st.equations[0].given);
            moves.push({ kind: 'relation', tag: 'Formula' + stageTag, latex: F.latex, name: F.name, pri: PRIORITY.relation,
                ask: relationAsk(F, [x, y], knownSyms, rnd, `Each ${item.case_word || 'interval'} starts from the same moment with the same $${symTex(x)}$ and $${symTex(y)}$, so each gives one equation in them. Two equations fix two unknowns.`) });
        } else {
            // one equation per body (connected bodies): each body's own relation, both sharing the two unknowns
            st.equations.forEach((e, i) => {
                const Fi = Q.FORMULAS[e.formula];
                moves.push({ kind: 'relation', tag: `Formula · ${caseName(e.case)}${stageTag}`, latex: Fi.latex, name: Fi.name, pri: PRIORITY.relation + i * 0.01,
                    ask: relationAsk(Fi, [x, y], Object.keys(e.given), rnd, `${caseName(e.case).charAt(0).toUpperCase() + caseName(e.case).slice(1)}: ${Fi.about || Fi.name}. Both share $${symTex(x)}$ and $${symTex(y)}$, so two equations fix them.`) });
            });
        }
        const eqs = rec.equations.map((e, i) => {
            const Fi = Q.FORMULAS[e.formula], k = M.linearForm(Fi, e.vals, x, y).via;   // the known the equation is written for (s here)
            // a written-out formula (expr) is shown whole, with the knowns put in and the two unknowns left as letters
            const sub = k === 'residual' ? fullTex(Fi, e.vals, [x, y]) : `${Q.tex(e.vals[k])} = ${substituteTex(Fi, k, e.vals, false, {}, [x, y])}`;
            return { n: i + 1, case: caseName(st.equations[i].case), sub, line: e.line };
        });
        // the slips for the second equation: the part instead of the total; the interval's own length as t
        const e2 = st.equations[1], lf = (given) => {
            const vals = Object.fromEntries(Object.entries(given).map(([s, v]) => { const q = isRef(v) ? refOf(v, recs) : Q.qty(v); return [s, Q.inUnit(q, SYS[rec.system][dimKey(dimOf(q.unit))]).v]; }));
            const f = M.linearForm(Q.FORMULAS[e2.formula], vals, x, y);
            return f ? lineOf(f, x, y) : null;
        };
        const combineRef = Object.entries(e2.given).find(([, v]) => isRef(v) && (stages.find(t => t.id === v.slice(1)) || {}).tool === 'combine');
        const alt = [];
        if (combineRef) { const cst = stages.find(t => t.id === combineRef[1].slice(1)); const l = lf({ ...e2.given, [combineRef[0]]: cst.params.b }); if (l) alt.push({ text: `$${l}$`, why: `That uses ${cst.params.b}, only the second part, as if it were measured from the start.` }); }
        const tSym = Object.keys(e2.given).find(s => dimKey(Q.FORMULAS[e2.formula].vars[s][1]) === dimKey(Q.DIM.T));
        if (tSym && !isRef(e2.given[tSym])) {
            const t1 = Q.qty(st.equations[0].given[tSym]), t2 = Q.qty(e2.given[tSym]);
            if (t1 && t2) { const l = lf({ ...e2.given, [tSym]: Q.qtxt({ v: R.sub(t2.v, t1.v), unit: t2.unit }) }); if (l) alt.push({ text: `$${l}$`, why: `That uses the length of the second interval as $t$; $t$ in the formula is counted from the start.` }); }
        }
        const m2 = mcq([{ text: `$${eqs[1].line}$` }, ...alt], rnd);
        moves.push({ kind: 'equations', tag: 'Two equations' + stageTag, eqs, pri: PRIORITY.plan + 0.5,
            ask: alt.length ? { prompt: `Equation (1), ${eqs[0].case}: $${eqs[0].line}$. What is equation (2), ${eqs[1].case}?`, choices: m2.choices.map(c => c.text), answer: m2.answer, why: m2.choices.map(c => c.why || '') } : null });
        // eliminate: the engine's own steps after the two equation lines; ask the value the question wants
        const want = (prep.answerRef.split('.')[1]) || y, other = want === x ? y : x;
        const right = rec[want], unitW = right.unit;
        const list = [{ text: Q.qtxt(right) }, { text: qText(Q.val(rec[other].v), unitW), why: `gave the value of $${symTex(other)}$, not $${symTex(want)}$` }];
        if (combineRef) {
            try {
                const cst = stages.find(t => t.id === combineRef[1].slice(1));
                const r2 = M.run('simultaneous', { equations: st.equations.map((e, i) => ({ formula: e.formula, given: Object.fromEntries(Object.entries(e.given).map(([s, v]) => [s, i === 1 && s === combineRef[0] ? cst.params.b : isRef(v) ? refOf(v, recs) : v])) })), unknowns: [x, y] });
                list.push({ text: Q.qtxt(r2[want]), why: `used ${cst.params.b} (only the second part) as if it were measured from the start` });
            } catch (e) { /* the slipped equations had no single solution */ }
        }
        if (st.equations.every(e => e.formula === 'eq2') && M.SLIP_FORMULAS) {
            try {
                const r3 = M.run('simultaneous', { equations: st.equations.map(e => ({ formula: 'eq2_no_half', given: Object.fromEntries(Object.entries(e.given).map(([s, v]) => [s, isRef(v) ? refOf(v, recs) : v])) })), unknowns: [x, y] });
                list.push({ text: Q.qtxt(r3[want]), why: 'forgot the $\\tfrac{1}{2}$ in $\\tfrac{1}{2}at^2$ in both equations' });
            } catch (e) { /* no single solution */ }
        }
        const m = mcq(list, rnd);
        const steps = rec.steps.filter(s => !s.eq && !/Make the units match/.test(s.text)).map(s => s.text);
        moves.push({ kind: 'eliminate', tag: 'Eliminate' + stageTag, steps, result: `${symTex(x)} = ${Q.qtex(rec[x])},\\quad ${symTex(y)} = ${Q.qtex(rec[y])}`,
            pri: PRIORITY.compute_final, ask: { prompt: `Solve the two equations. $${symTex(want)} = \\;?$`, choices: m.choices.map(c => c.text), answer: m.answer, why: m.choices.map(c => c.why ? `Looks like you ${c.why}.` : '') },
            engine: rec.steps.map(s => s.text), slips: list.map((c, i) => ({ ...c, right: i === 0 })) });
    }
    // the whole formula (tpl_full) with values in and some symbols left as coloured letters
    function fullTex(F, vals, letters) {
        return F.tpl_full.replace(/\{(\w+)\}(\^2)?/g, (all, sym, pow) => {
            if (letters.includes(sym)) return `\\htmlClass{sv sv-${sym}}{${symTex(sym)}}${pow || ''}`;
            if (!(sym in vals)) return all;
            const t = Q.tex(vals[sym]) + (F.vars[sym] && dimKey(F.vars[sym][1]) === dimKey(Q.DIM.ang) ? '^\\circ' : '');
            const wrap = Q.val(vals[sym]) < 0 || (pow && !/^\d+(\.\d+)?$/.test(t));
            return `\\htmlClass{sv sv-${sym}}{${wrap ? `\\left(${t}\\right)` : t}}${pow || ''}`;
        });
    }
    function lineOf(f, x, y) {
        const c = (v, s, first) => { const n = Q.val(v); if (!n) return ''; const t = Q.tex(n < 0 ? R.sub(R.of(0), v) : v); return `${first ? (n < 0 ? '-' : '') : n < 0 ? ' - ' : ' + '}${t === '1' ? '' : t}${symTex(s)}`; };
        return `${c(f.p, x, true)}${c(f.q, y, !Q.val(f.p))} = ${Q.tex(f.r)}`;
    }

    const MOVE_NAMES = { situation: 'Picture it', plan: 'Plan the stages', given: 'Read the givens', units: 'Make units match', relation: 'Pick the relation', unit_result: 'Predict the unit', substitute: 'Put values in', compute: 'Work it out', check: 'Sense check', answer: 'Answer', insight: 'Shortcut',
        combine: 'Combine the parts', work: 'Work it through', match: 'Match the givens', board: 'Pick from the formula board', equations: 'Set up two equations', eliminate: 'Eliminate', cue: 'Decode the question', members: 'Judge each item', options: 'Strike options', statements: 'Judge each statement', count: 'Count', gate_a: 'Is A true?', gate_r: 'Is R true?', link: 'A because R?', pick: 'Pick', chain: 'Build the chain', trap: 'Avoid the trap', write: 'Write it' };
    function skeleton(moves) {
        const out = [];
        moves.forEach(m => { if (!['answer', 'insight'].includes(m.kind) && !out.includes(m.kind)) out.push(m.kind); });
        return out.map(k => ({ kind: k, name: MOVE_NAMES[k] || k }));
    }

    /* ---------- try one: the same question, new numbers ---------- */
    const numRx = s => new RegExp(`(?<![\\d.^{])${s.replace('.', '\\.')}(?![\\d.]|\\s*\\^|\\s*(st|nd|rd|th)\\b)`, 'g');
    const nice = x => Number.isFinite(x) && Math.abs(x - Math.round(x * 100) / 100) < 1e-9 && x !== 0;
    const ANGLES = [30, 45, 60, 37, 53], isAngle = k => k.endsWith(' °');
    // The record's own words (answer_note, insight, situation, check, …) were written for its numbers. In a twin every
    // number in them is mapped through the engine, by its role: a given, a unit conversion, a stage result or the
    // answer, old → new, matched on value AND kind of quantity when the text names a unit ("20 m" is the distance, not
    // the 20 m/s speed). Structure is never data: powers and coefficients (v^2, 2as) and small counts ("2 forces").
    // A text whose numbers cannot all be accounted for is not shown, so no panel can state an old number as the answer.
    // {{answer}} / {{u}} references (fillRefs) need none of this: they are filled from the twin's own values.
    const TWIN_TEXT = ['answer_note', 'insight', 'situation', 'plan', 'check', 'pattern'];
    function twinPairs(base, res, lits, map) {
        const pair = (x, y, unit) => { const f = Q.val(Q.UNITS[unit].f); return { x, y, si: x * f, siNew: y * f, dim: dimKey(Q.UNITS[unit].dim) }; };
        const out = Object.keys(lits).map(k => pair(Number(lits[k]), Number(map[k] ?? lits[k]), k.slice(k.indexOf(' ') + 1)));
        const recs = r => Object.fromEntries(r.records.map(x => [x.id, x.rec]));
        const b = recs(base), a = recs(res);
        Object.keys(b).forEach(id => {
            if (!a[id]) return;
            out.push(pair(Q.val(b[id].value.v), Q.val(Q.inUnit(a[id].value, b[id].value.unit).v), b[id].value.unit));
            (b[id].conversions || []).forEach((c, i) => {
                const d = (a[id].conversions || [])[i];
                if (d && c.sym === d.sym) out.push(pair(Q.val(c.value.v), Q.val(Q.inUnit(d.value, c.value.unit).v), c.value.unit));
            });
        });
        return out.filter(p => [p.x, p.y, p.si, p.siNew].every(Number.isFinite));
    }
    // what follows a number: a unit ("$7.5$ m/s²", "54 km/h", "15\,\text{m}"), a word ("2 forces"), or nothing
    function unitAfter(s, end) {
        const t = s.slice(end).replace(/^\$/, '').replace(/^(?:\s|\\[,;!: ]|~)+/, '');
        const tx = t.match(/^\\(?:text|mathrm)\s*\{([^}]*)\}/);
        const cand = (tx ? tx[1] : (t.match(/^[A-Za-zμΩ°%][A-Za-zμΩ°%²³⁻¹]*(?:\s*\/\s*[A-Za-z²³]+)?/) || [''])[0]).replace(/[.,;:)]+$/, '');
        if (!cand) return null;
        const k = Q.unitKey(cand);
        return k ? { unit: k, f: Q.val(Q.UNITS[k].f), dim: dimKey(Q.UNITS[k].dim) } : { word: cand };
    }
    const isMoved = p => Math.abs(p.y - p.x) > 1e-9 * Math.max(Math.abs(p.x), 1e-300);
    function retext(s, pairs) {   // → the text with its numbers moved to the twin's, or null when one cannot be accounted for
        if (typeof s !== 'string') return s;
        let ok = true;
        const part = (txt, base) => txt.replace(/\d+(?:\.\d+)?/g, (tok, at) => {
            const n = Number(tok), dp = (tok.split('.')[1] || '').length, tol = 0.5 * 10 ** -dp + 1e-9 * n;
            const prev = txt[at - 1] || '', next = txt[at + tok.length] || '';
            if (/[\^_]/.test(prev) || /[A-Za-z(]/.test(next) || /[\d.]/.test(prev)) return tok;   // v^2, u_1, 2as: structure
            const u = unitAfter(txt, at + tok.length);
            const small = Number.isInteger(n) && n <= 12;
            if (u && u.unit) {   // a quantity: match it by kind and size, write the new size in the text's own unit
                const hits = pairs.filter(p => p.dim === u.dim && Math.abs(Math.abs(p.si) - n * u.f) <= tol * u.f);
                const news = new Set(hits.map(p => fmt(Math.abs(p.siNew) / u.f)));
                if (!hits.length || news.size > 1) { ok = false; return tok; }
                return [...news][0];
            }
            if (small && u && u.word) return tok;   // a count: "2 forces", "3 blocks"
            const hits = pairs.filter(p => Math.abs(Math.abs(p.x) - n) <= tol), moved = hits.filter(isMoved);
            if (!hits.length) { if (!small) ok = false; return tok; }
            if (!moved.length) return tok;
            const news = new Set(moved.map(p => fmt(Math.abs(p.y))));
            if (small || news.size > 1 || moved.length < hits.length || /[{\\A-Za-z]/.test(prev)) { ok = false; return tok; }
            return [...news][0];
        });
        const out = s.split(/(\{\{\s*\w+\s*\}\})/).map((x, i) => i % 2 ? x : part(x)).join('');
        // a ratio in words ("double the speed", "four times as far") was read off the old numbers; and any sum left
        // in the text ("8 × 4 = 32") must still be true with the new ones
        if (!ok || (pairs.some(isMoved) && RATIO_WORDS.test(out)) || !sumsHold(out)) return null;
        return out;
    }
    const RATIO_WORDS = /\b(doubl\w*|twice|half|halv\w*|thrice|tripl\w*|quadrupl\w*|(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+times|times\s+(?:as|more|less|bigger|smaller|greater))\b/i;
    function sumsHold(s) {   // "a × b = c", "a + b = c" with plain numbers (TeX or text operators)
        const t = s.replace(/\\times|×/g, '*').replace(/\\div|÷/g, '/').replace(/−/g, '-');
        const rx = /(\d+(?:\.\d+)?)\s*([*\/+-])\s*(\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)/g;
        for (const [, a, op, b, c] of t.matchAll(rx)) {
            const v = op === '*' ? a * b : op === '/' ? a / b : op === '+' ? +a + +b : a - b;
            if (Math.abs(v - c) > 0.005 * Math.max(Math.abs(v), 1)) return false;
        }
        return true;
    }
    function retextDeep(x, pairs) {   // strings, arrays and objects; null when any string in it fails
        if (typeof x === 'string') return retext(x, pairs);
        if (Array.isArray(x)) { const a = x.map(v => retextDeep(v, pairs)); return a.some(v => v === null) ? null : a; }
        if (x && typeof x === 'object') {
            const o = {};
            for (const [k, v] of Object.entries(x)) { if (typeof v === 'number') { o[k] = v; continue; } const r = retextDeep(v, pairs); if (r === null) return null; o[k] = r; }
            return o;
        }
        return x;
    }
    function twinTexts(item, pairs) {
        const out = {}, dropped = [];
        TWIN_TEXT.forEach(k => {
            if (item[k] == null) return;
            const r = retextDeep(item[k], pairs);
            if (r === null) { out[k] = undefined; dropped.push(k); } else out[k] = r;
        });
        return { out, dropped };
    }
    function twin(item, seed) {
        const rnd = seeded(`${item.id}:${seed}`);
        const prep = prepare(item);
        if (prep.stages.some(s => s.tool && s.tool !== 'formula')) return { reason: 'new numbers are made for single-formula chains only (so far)' };
        const problemText = plainText(item.problem);
        const lits = {};
        // constants (g, h, c …) stay: g = 19.6 m/s² would be another planet. A constant can reach a stage under
        // another name (a = g for a falling body), so they are kept out by value: the record's own and the standard ones
        const qKey = v => { const q = Q.qty(v); return q ? `${Q.txt(q.v)} ${q.unit}` : null; };
        const fixed = new Set([...(item.given || []).filter(g => Q.CONSTANTS && Q.CONSTANTS[g.sym] && g.value).map(g => qKey(g.value)),
            ...Object.values(Q.CONSTANTS || {}).map(qKey)].filter(Boolean));
        prep.stages.forEach(s => Object.entries(s.given).forEach(([sym, v]) => {
            if (isRef(v) || (Q.CONSTANTS && Q.CONSTANTS[sym]) || fixed.has(qKey(v))) return;
            const q = Q.qty(v);
            if (q && Q.val(q.v) !== 0) lits[`${Q.txt(q.v)} ${q.unit}`] = String(v).trim().match(/^-?[\d.]+/)[0];
        }));
        const cands = Object.keys(lits).filter(k => (problemText.match(numRx(lits[k])) || []).length === 1);
        if (!cands.length) return { reason: 'no given number appears exactly once in the question' };
        const baseRun = runStages(prep.stages, prep.answerRef), base = baseRun.answer;
        const factors = [1.5, 2, 0.5, 1.25, 2.5, 0.75, 3];   // modest changes keep the story believable
        const tries = shuffle(cands.flatMap(k => factors.map(f => [[k, f]])), rnd).map(t => t.x);
        if (cands.length > 1) shuffle(factors, rnd).forEach(f => factors.forEach(g => tries.push([[cands[0], f.x], [cands[1], g]])));
        for (const change of tries) {
            // an angle is not scaled: it moves to another angle a student knows (60° × 3 = 180° would be no question)
            const map = Object.fromEntries(change.map(([k, f]) => [k, isAngle(k) ? String(ANGLES.filter(a => a !== Number(lits[k]))[factors.indexOf(f) % 4]) : fmt(Number(lits[k]) * f)]));
            const after = Object.keys(lits).map(k => `${map[k] ?? lits[k]} ${k.split(' ')[1]}`);
            if (new Set(after).size !== after.length) continue;
            const keyOf = v => { const q = Q.qty(v); return q ? `${Q.txt(q.v)} ${q.unit}` : null; };
            const swap = v => typeof v === 'string' && !isRef(v) && map[keyOf(v)] ? v.replace(/^(-?[\d.]+)/, map[keyOf(v)]) : v;
            const stages = prep.stages.map(s => ({ ...s, given: Object.fromEntries(Object.entries(s.given).map(([k, v]) => [k, swap(v)])) }));
            let res;
            try { res = runStages(stages, prep.answerRef); } catch (e) { continue; }
            const a = res.answer, x = item.answer_as === 'magnitude' ? Math.abs(Q.val(a.v)) : Q.val(a.v);
            // with an angle in it the answer is a decimal (√3 …): fine, it prints to 4 figures
            if (!(nice(x) || ((change.some(([k]) => isAngle(k)) || !nice(Math.abs(Q.val(base.v)))) && Number.isFinite(x) && x !== 0)) || Math.abs(Q.val(a.v) - Q.val(base.v)) < 1e-9) continue;
            const recs = {};
            res.records.forEach(r => { recs[r.id] = r.rec; });
            const lastSt = stages.find(s => s.id === prep.answerRef.slice(1));
            const cs = slipChoices(lastSt, recs[lastSt.id], recs, item.answer_as);
            if (cs.length < 3) continue;
            let problem = problemText;
            change.forEach(([k]) => { problem = problem.replace(numRx(lits[k]), map[k]); });
            const m = mcq(cs, rnd);
            // the writer's words follow the new numbers or are left out; distractor reasons were for the stored options
            const pairs = twinPairs(baseRun, res, lits, map), texts = twinTexts(item, pairs);
            if (texts.dropped.includes('answer_note') && item.answer_as === 'magnitude') texts.out.answer_note = `Its size is $${fmt(x)}$${lbl(a.unit) ? ' ' + lbl(a.unit) : ''}.`;
            const tw = { ...item, ...texts.out, options: undefined, correct: undefined, correct_letter: undefined, expect: undefined, distractors: undefined,
                id: `${item.id}~${seed}`, problem, stages, answer_ref: prep.answerRef,
                given: (item.given || []).map(g => {
                    const ask = g.ask ? retextDeep(g.ask, pairs) : undefined;
                    if (g.ask && ask === null) texts.dropped.push(`given ${g.label || g.sym} ask`);
                    // "3m" with no number: the stand-in (3 kg) moved, so the multiplier moves with it ("1.5m")
                    let times = g.times;
                    if (g.cancels && g.times != null) {
                        const k = keyOf(standIn(g, 0));
                        if (k && map[k] != null) times = Number(fmt(g.times * Number(map[k]) / Number(lits[k])));
                    }
                    return { ...g, ...(times !== g.times ? { times } : {}), value: swap(g.value), from: g.from && change.reduce((t, [k]) => t.replace(numRx(lits[k]), map[k]), g.from), ask: ask || undefined };
                }) };
            return { problem, choices: m.choices, answer: m.answer, answer_text: m.choices[m.answer].text, changed: change.map(([k]) => `${lits[k]} → ${map[k]}`), dropped: texts.dropped, item: tw };
        }
        return { reason: 'no change of numbers gave a clean answer' };
    }
    // a stored MCQ (exemplar / bank): each wrong option is diagnosed by the engine slip that lands on it
    function practiceChoices(item, built) {
        built = built || build(item);
        const final = (built.moves || []).filter(m => m.slips).pop();
        const slips = final ? final.slips.filter(x => !x.right) : [];
        return item.options.map((o, i) => {
            if (i === item.correct) return { text: o, right: true };
            const q = optQty(o), s = q && slips.find(x => { const y = Q.qty(x.text); return y && Q.UNITS[q.unit] && dimKey(dimOf(y.unit)) === dimKey(dimOf(q.unit)) && Math.abs(Q.val(Q.inUnit(y, q.unit).v) - Q.val(q.v)) <= 0.01 * Math.abs(Q.val(q.v)); });
            if (s) return { text: o, why: s.why, move: s.move, source: 'engine' };
            // the question writer's own reason for this distractor, when no engine slip lands on it
            const w = (item.distractors || []).find(d => plainText(d.option).toLowerCase() === plainText(o).toLowerCase());
            return { text: o, why: w ? w.slip : null, move: null, source: w ? 'writer' : null };
        });
    }

    /* ---------- theory ---------- */
    // Formats: eliminate (combination options: groups, "which statements", match-the-columns) · statements (how many are
    // correct) · assertion_reason · pick_one (the one correct / incorrect statement) · chain (free answer).
    // Bank rows keep their own option text and order; code reads it (AR wording, "Two", "(i), (iii) & (iv)", "a(iv), b(i)")
    // so the record carries only verdicts and reasons, and the derived answer is checked against the stored key.
    const AR_OPTIONS = [
        'Both A and R are true, and R is the correct explanation of A.',
        'Both A and R are true, but R is not the correct explanation of A.',
        'A is true, but R is false.',
        'A is false, but R is true.',
        'Both A and R are false.'
    ];
    const arIndex = (a, r, link) => a && r ? (link ? 0 : 1) : a ? 2 : r ? 3 : 4;
    const arGates = i => [[true, true, true], [true, true, false], [true, false, null], [false, true, null], [false, false, null]][i];
    // which of the five an option's wording means (bank options come in their own order and punctuation)
    function arClass(text) {
        const t = plainText(text).toLowerCase();
        if (/both\b.*\b(false|incorrect)/.test(t)) return 4;
        if (/^a is (false|incorrect)/.test(t)) return 3;
        if (/\br is (false|incorrect)/.test(t)) return 2;
        if (/both\b.*\btrue/.test(t) && /\bnot\b.*explanation|does not explain/.test(t)) return 1;
        if (/both\b.*\btrue/.test(t) && /explanation|explains/.test(t)) return 0;
        return -1;
    }
    const NUM_WORDS = { zero: 0, none: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10 };
    const numOf = text => {
        const t = plainText(text).toLowerCase().replace(/^only\s+/, '').trim(), m = t.match(/^\d+/);
        return m ? +m[0] : t in NUM_WORDS ? NUM_WORDS[t] : NUM_WORDS[t.split(/\s+/)[0]] ?? null;
    };
    // "(i), (iii) & (iv)" · "A and D" · "a(iv), b(i), c(ii), d(iii)" → member names
    // "I and III only", "Both A and B", "(i), (ii) and (iii) all" → only the names
    const membersOf = text => plainText(text).replace(/^\s*(both|only)\s+|\s+(only|both|all)\s*$/gi, '')
        .split(/\s*(?:,|&|\band\b|;)\s*/).map(s => s.trim()).filter(Boolean);
    // pick_one: does the question ask for the incorrect one? Read from its wording; a record that says otherwise is flagged
    const asksFalse = problem => /\b(incorrect|not|false|wrong|except|exception)\b/i.test(plainText(problem || ''));
    // match the columns: the record gives the key (a → iv) and a note per row; every pair in the options is judged from it
    function matchMembers(item) {
        const { left, right } = item.columns, names = new Set();
        item.options.forEach(o => (Array.isArray(o) ? o : membersOf(o)).forEach(n => names.add(n)));
        return [...names].sort().map(n => {
            // "a(iv)" (bank style) or "1-C" (generator style)
            const m = n.match(/^([a-z0-9]+)\s*\(\s*([ivx]+|[a-z0-9])\s*\)$/i) || n.match(/^([a-z0-9]+)\s*[-–→]\s*([a-z0-9]+)$/i);
            if (!m) return { name: n, verdict: false, why: `"${n}" is not a row–column pair`, bad: true };
            const [, r, c] = m, ok = item.key[r] === c, note = item.notes && item.notes[r] ? ' ' + item.notes[r] : '';
            return { name: n, text: `${left[r] || r} → ${right[c] || c}`, verdict: ok,
                why: ok ? `${left[r]} goes with ${right[c]}.${note}` : `${left[r]} goes with (${item.key[r]}) ${right[item.key[r]]}, not ${right[c]}.${note}` };
        });
    }
    // fill in what code can read from the bank row, so the walk and the diagnosis see one shape
    function theoryItem(item) {
        if (item._theory) return item;
        const it = { ...item, _theory: true };
        if (it.kind === 'eliminate') {
            if (it.columns) it.members = matchMembers(it);
            it.option_text = it.options.map(o => Array.isArray(o) ? o.join(' and ') : o);
            it.options = it.options.map(o => Array.isArray(o) ? o : membersOf(o));
            it.variant = it.variant || (it.columns ? 'match' : it.members.some(m => m.text) ? 'statements' : 'items');
        }
        if (it.kind === 'pick_one' && it.want == null) it.want = !asksFalse(it.problem);
        // verdicts that name their option survive an option shuffle: put them back in option order
        if (it.kind === 'pick_one' && (it.judged || []).every(j => j.option != null)) {
            const key = t => plainText(t).toLowerCase();
            const byText = new Map(it.judged.map(j => [key(j.option), j]));
            it.judged = it.options.map(o => byText.get(key(o)) || { missing: true, verdict: null, why: `no verdict names the option "${plainText(o)}"` });
        }
        return it;
    }
    // eliminate: the answer is the option whose members are all right; if several are, the one that leaves out no right
    // member (so "(i) & (iii)" loses to "(i), (iii) & (iv)" when (iv) is true too)
    function eliminateAnswer(it) {
        const v = Object.fromEntries(it.members.map(m => [m.name, !!m.verdict]));
        const offered = [...new Set(it.options.flat())];
        const allRight = it.options.map((o, i) => o.every(n => v[n]) ? i : -1).filter(i => i >= 0);
        const complete = allRight.filter(i => offered.every(n => !v[n] || it.options[i].includes(n)));
        return { v, good: allRight.length > 1 ? complete : allRight };
    }
    // the decode step of pick_one is the same every time, so code writes it
    const pickCue = want => ({ prompt: 'What does the question ask for?', choices: ['The one statement that is correct', 'The one statement that is NOT correct'], answer: want ? 0 : 1,
        why: want ? ['', 'Read it again: it asks which one is correct.'] : ['Read it again: it asks for the one that is NOT correct. Circle that word first.', ''] });

    function buildTheory(item) {
        const errors = [], it = theoryItem(item);
        let answer, options, extra = {};
        const moves = [];
        const cueMove = () => { if (it.cue) moves.push({ kind: 'cue', tag: 'Decode', ask: it.cue, pri: 3 }); };
        if (it.kind === 'eliminate') {
            const { v, good } = eliminateAnswer(it);
            it.options.forEach(o => o.forEach(n => { if (!(n in v)) errors.push(`option member "${n}" has no verdict`); }));
            it.members.filter(m => m.bad).forEach(m => errors.push(m.why));
            it.members.filter(m => !m.verdict && !m.bad && it.variant === 'statements' && !m.fix).forEach(m => errors.push(`false statement ${m.name} needs a fix`));
            if (good.length !== 1) errors.push(`${good.length} options fit the verdicts; need exactly 1`);
            answer = good[0];
            options = it.option_text;
            // a right member also strikes options without it, when the answer lists every right member on offer
            it.strike_missing = answer != null && it.members.every(m => !m.verdict || !it.options.flat().includes(m.name) || it.options[answer].includes(m.name));
            cueMove();
            moves.push({ kind: 'members', tag: it.variant === 'match' ? 'Judge each pair' : it.variant === 'statements' ? 'Judge each statement' : 'Judge each item', pri: 1 }, { kind: 'options', tag: 'Strike options' });
        } else if (it.kind === 'statements') {
            const n = it.statements.filter(s => s.verdict).length;
            it.statements.filter(s => !s.verdict && !s.fix).forEach(s => errors.push(`false statement needs a fix: "${s.text}"`));
            options = it.options;
            const nums = options.map(numOf);
            if (nums.every(x => x != null)) { extra.counts = nums; answer = nums.indexOf(n); }
            else answer = n - (it.count_from == null ? 1 : it.count_from);
            if (!(answer >= 0 && answer < options.length)) errors.push(`count ${n} is not among the options`);
            cueMove();
            moves.push({ kind: 'statements', tag: 'Judge each statement', pri: 1 }, { kind: 'count', tag: 'Count' });
        } else if (it.kind === 'assertion_reason') {
            options = it.options || AR_OPTIONS.slice(0, it.five ? 5 : 4);
            extra.ar = options.map(arClass);
            extra.ar.forEach((c, i) => { if (c < 0) errors.push(`option ${i + 1} is not an A/R option I can read: "${options[i]}"`); });
            if (new Set(extra.ar).size !== extra.ar.length) errors.push('two options read as the same A/R case');
            answer = extra.ar.indexOf(arIndex(it.a_true, it.r_true, it.explains));
            if (answer < 0) errors.push('the A/R case of the verdicts is not among the options');
            moves.push({ kind: 'gate_a', tag: 'Is A true?' }, { kind: 'gate_r', tag: 'Is R true?' });
            if (it.a_true && it.r_true) moves.push({ kind: 'link', tag: 'A because R?' });
        } else if (it.kind === 'pick_one') {
            options = it.options;
            const judged = it.judged || [];
            if (judged.length !== options.length) errors.push('pick_one needs a verdict per option');
            judged.filter(j => j.missing).forEach(j => errors.push(j.why));
            const good = judged.map((j, i) => !!j.verdict === it.want ? i : -1).filter(i => i >= 0);
            if (good.length !== 1) errors.push(`${good.length} options are ${it.want ? 'correct' : 'incorrect'}; need exactly 1`);
            judged.forEach((j, i) => { if (!j.verdict && !j.fix) errors.push(`false option ${i + 1} needs a fix`); });
            if (item.want != null && item.want === asksFalse(it.problem)) errors.push(`want=${item.want}, but the question reads as asking for the ${asksFalse(it.problem) ? 'incorrect' : 'correct'} one`);
            answer = good[0];
            it.cue = it.cue || pickCue(it.want);
            moves.push({ kind: 'cue', tag: 'Decode', ask: it.cue, pri: 3 }, { kind: 'statements', tag: 'Judge each option', pri: 1 }, { kind: 'pick', tag: 'Pick' });
        } else if (it.kind === 'chain') {
            if (!(it.links || []).length) errors.push('chain needs links');
            moves.push({ kind: 'chain', tag: 'Build the chain' });
            if ((it.traps || []).length) moves.push({ kind: 'trap', tag: 'Avoid the trap' });
            moves.push({ kind: 'write', tag: 'Write it' });
        } else errors.push(`unknown kind "${it.kind}"`);
        if (item.correct != null && answer !== item.correct) errors.push(`answer key: derived option ${answer}, stored ${item.correct}`);
        return { ok: !errors.length, errors, kind: it.kind, moves, options, answer, skeleton: skeleton(moves), method_key: theoryMethodKey(it), item: it, ...extra };
    }
    // theory siblings share the procedure, not the content
    function theoryMethodKey(it) {
        if (it.kind === 'eliminate') return `theory:${it.variant === 'match' ? 'match' : it.variant === 'statements' ? 'which_statements' : 'groups'}`;
        return `theory:${{ statements: 'how_many', assertion_reason: 'assertion_reason', pick_one: 'pick_one', chain: 'chain' }[it.kind] || it.kind}`;
    }

    // which step went wrong for a picked option: derived from the structure, not guessed
    function diagnose(item, built, pick, choices) {
        if (item.kind === 'numerical') {
            const c = choices[pick];
            return c.right ? { right: true } : { right: false, why: c.why ? `This is what you get if you ${c.why}.` : 'No known slip gives this number: it may have been a guess.', move: c.move || null };
        }
        if (pick === built.answer) return { right: true };
        const it = built.item || theoryItem(item);
        if (it.kind === 'eliminate') {
            const mem = n => it.members.find(m => m.name === n), label = n => mem(n).text ? `${n} (${mem(n).text})` : n;
            const wrong = it.options[pick].filter(n => !mem(n).verdict);
            // one wrong member sinks the option: name the first, count the rest
            const w = wrong[0], more = wrong.length - 1;
            if (wrong.length) return { right: false, move: 'members', why: `This option ${it.variant === 'match' ? `pairs ${mem(w).text}` : `includes ${label(w)}`}${more ? ` (and ${more} more wrong ${it.variant === 'match' ? 'pair' : 'one'}${more > 1 ? 's' : ''})` : ''}. ${mem(w).fix || mem(w).why}` };
            const missing = it.members.filter(m => m.verdict && !it.options[pick].includes(m.name) && it.options.flat().includes(m.name));
            return { right: false, move: 'options', why: `Everything in it is right, but it leaves out ${missing.map(m => label(m.name)).join(' and ')}, which is right too. The answer has to list all of them.` };
        }
        if (it.kind === 'statements') {
            const n = it.statements.filter(s => s.verdict).length;
            const off = built.counts ? built.counts[pick] - n : pick - built.answer;
            return { right: false, move: 'statements', why: off > 0 ? `You counted ${off} more than there are: ${off === 1 ? 'a false one' : `${off} false ones`} got past you.` : `You counted ${-off} fewer: ${-off === 1 ? 'a true one' : `${-off} true ones`} looked wrong to you.`, off };
        }
        if (it.kind === 'assertion_reason') {
            const [a, r] = arGates(built.ar ? built.ar[pick] : pick), truth = [it.a_true, it.r_true, it.explains];
            if (a !== truth[0]) return { right: false, move: 'gate_a', why: `Your option says A is ${a ? 'true' : 'false'}. ${it.why.a}` };
            if (r !== truth[1]) return { right: false, move: 'gate_r', why: `Your option says R is ${r ? 'true' : 'false'}. ${it.why.r}` };
            return { right: false, move: 'link', why: `Both are true; the slip is the “because” step. ${it.why.link}` };
        }
        if (it.kind === 'pick_one') {
            const j = it.judged[pick];
            return { right: false, move: 'statements', why: it.want ? `That statement is false. ${j.fix || j.why}`
                : `That statement is true: ${j.why} The question asks for the one that is NOT correct.` };
        }
        return { right: false };
    }
    // every option of a theory MCQ with its diagnosis (what a bank row stores)
    function theoryChoices(item, built) {
        built = built || build(item);
        return built.options.map((o, i) => i === built.answer ? { text: o, right: true } : { text: o, ...diagnose(item, built, i) });
    }

    function build(item) {
        try {
            const b = item.kind === 'numerical' ? buildNumerical(item) : buildTheory(item);
            // many keys use g = 10 m/s² without saying so: when only that makes the key match, use it and say so
            if (!b.ok && item.kind === 'numerical' && b.errors.length === 1 && /^answer key/.test(b.errors[0]) && !(item.given || []).some(g => g.sym === 'g' && !g.same_as)) {
                const b2 = buildNumerical({ ...item, given: [...(item.given || []), { sym: 'g', case: 1, value: '10 m/s^2', hidden: true, assumed: true }] });
                if (b2.ok) return { ...b2, warnings: [...(b2.warnings || []), `the key uses g = 10 m/s², which the question does not state (with g = 9.8 m/s²: ${b.answer})`], assumed_g: '10 m/s^2' };
            }
            return b;
        }
        catch (e) { if (globalThis.SOLVE_DEBUG) console.error(e.stack); return { ok: false, errors: [e.message] }; }
    }

    const api = { build, twin, practiceChoices, theoryChoices, theoryItem, arClass, plainText, methodKey, diagnose, unitAlgebra, chainData, ASK_BUDGET, PRIORITY, MOVE_NAMES, AR_OPTIONS, arGates, seeded, shuffle };
    root.QXSolve = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
