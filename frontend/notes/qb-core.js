/* Question-bank pilot (local preview): reusable templates → reproducible instances, checked before anyone sees them.

   A template (data/qb/templates/<id>.v<n>.json) is DATA, never code: a fixed set of keys, calculation steps that are
   either named formulas of math-formulas.js or the guided engine's local steps (product, sum, convert), and mistakes
   written as changes to that calculation. validateTemplate() rejects anything else, so an authored or model-drafted
   template cannot carry an expression to evaluate.

   generate(template, variant, context, seed) → one instance: the question, its givens, the steps of THIS variant's
   own solving path, hints, worked lines, recognised wrong answers and the answer. Every number comes from
   QXGuided.compute / runChain (solve-guided.js) on the instance's own values, so question, answer, hints and steps
   cannot disagree. The same (template version, variant, context, seed) always gives the same instance.

   checkInstance(template, inst) → [{id, ok, detail}]: dimensions, signs, context limits, rounding, distinct wrong
   answers, unique correct option, no unfilled text, no number in the question that is not a given, the answer never
   in the question or the hints before it is found, and the stated assumptions. An instance that fails is never used.
   The answers are ALSO checked by an independent reference (experiments/qb/reference.py: closed forms and finite
   differences in plain Python) and by hand-worked cases stored in the template.

   judgeNumber(part, input, inst) and judgeChoice(part, optionId) grade an entry. A numerical slip is only ever said to
   MATCH a possible mistake; it is stated as the student's working only when the student chose that relation themself.
   Figures are drawn here as small SVGs: the path, the point P and the direction of travel; never an answer. */
(function (root) {
    'use strict';
    const node = typeof require !== 'undefined' && typeof module !== 'undefined';
    const M = root.QXMath || (node ? require('./math-core.js') : null);
    if (!M) throw new Error('load math-core.js, math-quantity.js, math-formulas.js and solve-guided.js first');
    if (node && !M.qty) require('./math-quantity.js');
    if (node && !M.qty.FORMULAS.newton2) require('./math-formulas.js');   // the full formula library (resultant, river_*, …)
    const G = root.QXGuided || (node ? require('./solve-guided.js') : null);
    const Q = M.qty;
    const ENGINE = 'qb-core/1';

    /* ---------- a small seeded generator (mulberry32): the same seed, the same choices, everywhere ---------- */
    function rng(seed) {
        let a = (seed >>> 0) || 1;
        const next = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
        for (let i = 0; i < 4; i++) next();   // warm-up: the first outputs of nearby seeds are too alike
        return next;
    }
    const pick = (r, list) => list[Math.floor(r() * list.length)];
    const shuffle = (r, list) => { const a = list.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

    /* ---------- numbers and text ---------- */
    const round = (x, dp) => Number((Math.round(x * 10 ** dp + 1e-9 * Math.sign(x)) / 10 ** dp).toFixed(dp));
    const isTerminating = (x, dp = 4) => Math.abs(round(x, dp) - x) < 1e-12;
    const disp = (x, dp) => round(x, dp).toFixed(dp);
    // a value written into text: exactly when it is a short decimal, otherwise 4 significant figures followed by "…"
    function num(x) {
        if (isTerminating(x)) return String(round(x, 4));
        return String(Number(x.toPrecision(4))) + '\\ldots';
    }
    const fill = (text, ctx) => String(text).replace(/\{\{(\w+)\}\}/g, (all, k) => (k in ctx ? num(ctx[k]) : all));
    const words = (text, w) => String(text).replace(/\{(\w+)\}/g, (all, k) => (k in w ? w[k] : all));
    // numbers as they appear in a text: TeX exponents and unit powers dropped, "…" values ignored
    function numbersIn(text) {
        const t = String(text).replace(/\^\{?-?\d+\}?/g, ' ').replace(/\\ldots/g, '~').replace(/\\[a-zA-Z]+/g, ' ');
        return (t.match(/(?<![\d.~])\d+(?:\.\d+)?(?![\d~]|\.\d)/g) || []).map(Number);
    }
    // the template placeholders (TeX braces such as \dfrac{2u_y}{g} are not placeholders)
    const UNFILLED = /\{\{\w+\}\}|\{(?:u|sin|cos|g|object|dp_words|phase_words|sense|updown)\}/;
    const unitTex = u => ({ 'm^2': '\\text{m}^2', 'm^3': '\\text{m}^3', 's^-1': '\\text{s}^{-1}', 'm/s': '\\text{m/s}', 'km/h': '\\text{km/h}', 'm/s^2': '\\text{m/s}^2', s: '\\text{s}', m: '\\text{m}' }[u] || `\\text{${u}}`);
    const qtyTex = (n, u) => `$${n}\\ ${unitTex(u)}$`;

    /* ======================= templates: what is allowed ======================= */
    const STATUS = ['draft', 'in_review', 'approved', 'retired'];
    const TOP = { numerical: ['schema', 'id', 'version', 'status', 'kind', 'title', 'skill', 'provenance', 'assumptions', 'sign_convention', 'angles', 'precision', 'practice_tolerance', 'contexts', 'variants', 'quantities', 'chain', 'steps', 'review', 'fresh', 'reference_cases', 'changes', 'shuffle_options'],
        concept_choice: ['schema', 'id', 'version', 'status', 'kind', 'title', 'skill', 'provenance', 'assumptions', 'rule', 'directions', 'variants', 'ask', 'steps', 'explain', 'fresh', 'reference_cases', 'changes'] };
    const LOCAL = ['product', 'sum', 'convert'];
    const VALUE_OPS = ['times', 'as_unit', 'rounded'];
    const PARAM_SYMS = ['u', 'sin', 'cos', 'g'];

    /* other template schemas (qb-generic.js registers 'qx-qb-template/v2') take over validate, generate and check;
       the projectile and VA-DIR templates keep schema v1 and the code below, so their pools stay reproducible */
    const SCHEMAS = {};
    const schemaOf = t => (t && SCHEMAS[t.schema]) || null;
    function registerSchema(name, impl) { SCHEMAS[name] = impl; }

    function validateTemplate(t) {
        if (schemaOf(t)) return schemaOf(t).validate(t);
        const e = [];
        const need = (c, m) => { if (!c) e.push(m); };
        need(t && t.schema === 'qx-qb-template/v1', 'schema must be qx-qb-template/v1');
        if (!t || !TOP[t.kind]) { e.push(`unknown kind "${t && t.kind}"`); return e; }
        Object.keys(t).forEach(k => need(TOP[t.kind].includes(k), `unknown top-level key "${k}"`));
        need(/^[a-z0-9_.]+$/.test(t.id || ''), 'id: lowercase letters, digits, dots and underscores');
        need(Number.isInteger(t.version) && t.version > 0, 'version: a positive whole number');
        need(STATUS.includes(t.status), `status must be one of ${STATUS.join(', ')}`);
        const p = t.provenance || {};
        need(p.origin === 'original' && p.derived_from_bank === false && p.exemplar_text_used === false && p.basis,
            'provenance: origin "original", derived_from_bank false, exemplar_text_used false, and a basis');
        need(Array.isArray(t.reference_cases) && t.reference_cases.length >= 2, 'at least two hand-worked reference_cases');
        if (t.kind === 'numerical') validateNumerical(t, e); else validateConcept(t, e);
        return e;
    }

    function validateNumerical(t, e) {
        const need = (c, m) => { if (!c) e.push(m); };
        const ids = [];
        (t.chain || []).forEach((s, i) => {
            const where = `chain[${i}] ${s.id}`;
            need(/^\w+$/.test(s.id || '') && !ids.includes(s.id), `${where}: a new id`);
            Object.keys(s).forEach(k => need(['id', 'local', 'formula', 'find', 'unit', 'in', 'signs'].includes(k), `${where}: unknown key "${k}"`));
            need(!!s.local !== !!s.formula, `${where}: exactly one of "local" or "formula"`);
            if (s.local) need(LOCAL.includes(s.local), `${where}: local must be ${LOCAL.join(', ')}`);
            if (s.formula) {
                const F = Q.FORMULAS[s.formula];
                need(!!F, `${where}: no formula "${s.formula}" in math-formulas.js`);
                if (F) need(!!F.vars[s.find], `${where}: ${s.formula} has no quantity "${s.find}"`);
            }
            need(Q.unitKey(s.unit) !== null, `${where}: unknown unit "${s.unit}"`);
            Object.entries(s.in || {}).forEach(([k, r]) => {
                need(typeof r === 'string', `${where}.${k}: a reference or a quantity`);
                if (typeof r !== 'string') return;
                if (r[0] === '$') need(ids.includes(r.slice(1)), `${where}.${k}: "${r}" is not an earlier step`);
                else need(PARAM_SYMS.includes(r) || !!Q.qty(r), `${where}.${k}: "${r}" is not a given or a quantity`);
            });
            if (s.local === 'sum') Object.keys(s.in).forEach(k => need([1, -1].includes((s.signs || {})[k]), `${where}: sign of ${k} must be 1 or -1`));
            ids.push(s.id);
        });
        const changeOk = (c, where) => {
            if (!c || typeof c !== 'object') return e.push(`${where}: a change object`);
            Object.keys(c).forEach(k => need(k === 'set', `${where}: only "set" changes are allowed (got "${k}")`));
            Object.entries(c.set || {}).forEach(([key, v]) => {
                const [step, inp] = key.split('.');
                const s = (t.chain || []).find(x => x.id === step);
                need(!!s && s.in && inp in s.in, `${where}: "${key}" is not an input of the calculation`);
                if (typeof v === 'string') need(v[0] === '$' ? ids.includes(v.slice(1)) : PARAM_SYMS.includes(v) || !!Q.qty(v), `${where}: "${v}" is not a step, given or quantity`);
                else need(v && Object.keys(v).length === 1 && VALUE_OPS.includes(Object.keys(v)[0]), `${where}: a value must be a string or one of ${VALUE_OPS.join(', ')}`);
            });
        };
        Object.entries(t.steps || {}).forEach(([sid, s]) => {
            (s.parts || []).forEach((p, i) => {
                const where = `steps.${sid}.parts[${i}]`;
                need(['number', 'choice'].includes(p.kind), `${where}: kind must be number or choice`);
                if (p.kind === 'number') {
                    need(ids.includes(p.target), `${where}: target "${p.target}" is not a step of the calculation`);
                    need(p.precision && (p.precision.exact === true || Number.isInteger(p.precision.dp)), `${where}: precision {exact: true} or {dp: n}`);
                    if (p.tolerance != null) toleranceOk(t, p, where, need);
                    (p.mistakes || []).forEach((m, k) => changeOk(m.change, `${where}.mistakes[${k}] ${m.id}`));
                    (p.accept || []).forEach((m, k) => changeOk(m.change, `${where}.accept[${k}] ${m.id}`));
                    need(Array.isArray(p.hints) && p.hints.length && Array.isArray(p.worked) && p.worked.length, `${where}: hints and worked lines`);
                } else {
                    need((p.options || []).filter(o => o.correct).length === 1, `${where}: exactly one correct option`);
                    need(new Set((p.options || []).map(o => o.id)).size === (p.options || []).length, `${where}: option ids must differ`);
                    (p.options || []).filter(o => !o.correct).forEach(o => need(o.say, `${where}: option ${o.id} needs feedback ("say")`));
                }
            });
        });
        Object.entries(t.variants || {}).forEach(([vid, v]) => {
            (v.steps || []).forEach(sid => need(!!(t.steps || {})[sid], `variants.${vid}: no step "${sid}"`));
            const last = (t.steps || {})[(v.steps || []).slice(-1)[0]];
            const lastNum = last && (last.parts || []).filter(p => p.kind === 'number').slice(-1)[0];
            need(lastNum && lastNum.target === v.target, `variants.${vid}: its last step must ask for the target "${v.target}"`);
        });
        validatePracticeTolerance(t, need);
        Object.entries(t.contexts || {}).forEach(([cid, c]) => {
            ['{u}', '{sin}', '{cos}', '{g}'].forEach(k => need((c.stem || '').includes(k), `contexts.${cid}: the stem must state ${k}`));
            (c.stem_assumptions || []).forEach(a => need((c.stem || '').toLowerCase().includes(a.toLowerCase()), `contexts.${cid}: the stem must state "${a}"`));
            need(c.limits && c.limits.T && c.limits.R, `contexts.${cid}: limits for T and R`);
            need(!!Q.qty(c.g), `contexts.${cid}: g must be a quantity`);
        });
        (t.angles || []).forEach(a => {
            const s = Number(a.sin), c = Number(a.cos);
            need(s > 0 && c > 0 && Math.abs(s * s + c * c - 1) < 1e-12, `angles.${a.id}: sin² + cos² must be exactly 1, both positive (got ${a.sin}, ${a.cos})`);
        });
    }

    // practice tolerance: a template default ({percent, modes}) that a number part opts into ("default"), overrides
    // ({percent}, {absolute, near_zero_below}) or switches off ({off: true}); nothing else is accepted
    function toleranceOk(t, p, where, need) {
        const T = t.practice_tolerance, tl = p.tolerance;
        if (tl === 'default') return need(!!T, `${where}: tolerance "default" but the template has no practice_tolerance`);
        if (!tl || typeof tl !== 'object') return need(false, `${where}: tolerance must be "default" or an object`);
        Object.keys(tl).forEach(k => need(['off', 'percent', 'absolute', 'near_zero_below', 'modes'].includes(k), `${where}: unknown tolerance key "${k}"`));
        if (tl.off) return;
        const pct = tl.percent != null ? tl.percent : T && T.percent;
        need(typeof pct === 'number' && pct > 0 && pct <= 20, `${where}: tolerance percent must be above 0 and at most 20`);
        ['absolute', 'near_zero_below'].forEach(k => {
            if (tl[k] == null) return;
            const q = Q.qty(tl[k]);
            need(q && Q.UNITS[q.unit] && sameDims(Q.UNITS[q.unit].dim, Q.UNITS[Q.unitKey(p.unit)].dim), `${where}: tolerance ${k} must be a quantity in units of ${p.unit}`);
        });
        need((tl.near_zero_below == null) || tl.absolute != null, `${where}: near_zero_below needs an absolute tolerance`);
    }
    function validatePracticeTolerance(t, need) {
        const T = t.practice_tolerance;
        if (!T) return;
        Object.keys(T).forEach(k => need(['percent', 'modes', 'note'].includes(k), `practice_tolerance: unknown key "${k}"`));
        need(typeof T.percent === 'number' && T.percent > 0 && T.percent <= 20, 'practice_tolerance.percent must be above 0 and at most 20');
        need(Array.isArray(T.modes) && T.modes.length && T.modes.every(m => ['guided', 'check'].includes(m)), 'practice_tolerance.modes: "guided" and/or "check"');
    }

    function validateConcept(t, e) {
        const need = (c, m) => { if (!c) e.push(m); };
        Object.entries(t.variants || {}).forEach(([vid, v]) => {
            need(['projectile', 'ucm'].includes(vid), `variants.${vid}: the geometry knows projectile and ucm only`);
            (v.check_parts || []).forEach(sid => need(!!t.steps[sid], `variants.${vid}.check_parts: no step "${sid}"`));
            ['v', 'a'].forEach(sid => (t.steps[sid].pool[vid] || []).forEach(d => need(t.directions[d] && t.directions[d][vid], `steps.${sid}.pool.${vid}: "${d}" has no wording for ${vid}`)));
            (v.angles || []).forEach(a => need(Number(a.cos) > 0, `variants.${vid}: the launch must not be vertical (cos θ > 0)`));
        });
        need(t.steps && t.steps.speed && t.steps.speed.final, 'steps.speed must be the final step');
    }

    /* ======================= numerical instances ======================= */
    function numericalParams(t, context, seed) {
        const r = rng(seed * 7919 + 17), c = t.contexts[context], sp = c.speed;
        const kmh = sp['km/h'] && sp['km/h_every'] && seed % sp['km/h_every'] === 0;
        let u;
        if (kmh) u = `${pick(r, sp['km/h'].values)} km/h`;
        else { const m = sp['m/s'], n = Math.floor((m.max - m.min) / m.step) + 1; u = `${m.min + m.step * Math.floor(r() * n)} m/s`; }
        return { u, angle: pick(r, t.angles).id };
    }

    // the calculation steps this variant needs: its targets, what its mistakes and accepted forms refer to, and their inputs
    function neededChain(t, partsList) {
        const want = new Set();
        const refOf = v => (typeof v === 'string' && v[0] === '$' ? v.slice(1) : v && v.rounded ? v.rounded.of : null);
        partsList.forEach(p => {
            if (p.target) want.add(p.target);
            [...(p.mistakes || []), ...(p.accept || [])].forEach(m => Object.entries(m.change.set || {}).forEach(([k, v]) => { want.add(k.split('.')[0]); const r = refOf(v); if (r) want.add(r); }));
        });
        const by = Object.fromEntries(t.chain.map(s => [s.id, s]));
        const visit = id => { if (!by[id]) return; Object.values(by[id].in).forEach(r => { if (r[0] === '$' && !want.has(r.slice(1))) { want.add(r.slice(1)); visit(r.slice(1)); } }); };
        [...want].forEach(visit);
        return t.chain.filter(s => want.has(s.id));
    }

    // a part's practice tolerance, resolved to plain numbers in the part's own unit (null: none)
    function resolveTolerance(t, p) {
        const T = t.practice_tolerance, tl = p.tolerance;
        if (!tl || tl.off) return null;
        const o = tl === 'default' ? {} : tl;
        const inUnit = v => Q.val(Q.inUnit(Q.qty(v), Q.unitKey(p.unit)).v);
        const out = { percent: o.percent != null ? o.percent : T.percent, modes: o.modes || T.modes };
        if (o.absolute != null) out.absolute = inUnit(o.absolute);
        if (o.near_zero_below != null) out.near_zero_below = inUnit(o.near_zero_below);
        return out;
    }

    function generate(t, variant, context, seed, fixed) {
        if (schemaOf(t)) return schemaOf(t).generate(t, variant, context, seed, fixed);
        if (t.kind === 'concept_choice') return generateConcept(t, variant, seed, fixed);
        const params = fixed || numericalParams(t, context, seed);
        const c = t.contexts[context], v = t.variants[variant], ang = t.angles.find(a => a.id === params.angle);
        const uq = Q.qty(params.u), uUnit = uq.unit, uNum = Q.val(uq.v);
        const when = w => !w || (w.speed_unit == null || w.speed_unit === uUnit);
        const data = [
            { sym: 'u', tex: 'u', name: 'launch speed', value: params.u },
            { sym: 'sin', tex: '\\sin\\theta', name: 'sine of the launch angle', value: ang.sin },
            { sym: 'cos', tex: '\\cos\\theta', name: 'cosine of the launch angle', value: ang.cos },
            { sym: 'g', tex: 'g', name: 'acceleration due to gravity', value: c.g }
        ];
        // set-values written as operations become plain quantities for this instance (no expression survives)
        const literal = (val, base) => {
            if (typeof val === 'string') return val;
            if (val.times) { const q = Q.qty(params[val.times.param]); return `${round(Q.val(q.v) * Number(val.times.by), 6)} ${val.times.unit}`; }
            if (val.as_unit) { const q = Q.qty(params[val.as_unit.param]); return `${Q.val(q.v)} ${val.as_unit.unit}`; }
            if (val.rounded) return `${round(Q.val(base[val.rounded.of].v), val.rounded.dp)} ${val.rounded.unit}`;
            throw new Error('unknown value operation');
        };
        const stepIds = v.steps.filter(sid => when(t.steps[sid].when));
        const rawParts = stepIds.flatMap(sid => t.steps[sid].parts);
        const chain = neededChain(t, rawParts.map(p => ({ ...p, mistakes: (p.mistakes || []).filter(m => when(m.when)) })));
        const base = G.runChain({ data, chain }, null);
        const prec = t.precision;
        const steps = stepIds.map(sid => {
            const s = t.steps[sid];
            return { id: sid, label: s.label, title: s.title, intro: s.intro, final: sid === stepIds[stepIds.length - 1],
                // a relation choice: its "show the answer" names the right relation and why the step needs it
                parts: s.parts.map(p => p.kind === 'choice' ? { kind: 'choice', id: p.id, prompt: p.prompt, options: p.options.map(o => ({ ...o })),
                    hints: [], worked: [`${p.options.find(o => o.correct).tex}. ${s.intro}`] } : {
                    kind: 'number', id: `${sid}.${p.target}`, target: p.target, unit: p.unit, answer_tex: p.answer_tex, precision: p.precision,
                    hints: p.hints, worked: p.worked,
                    mistakes: (p.mistakes || []).filter(m => when(m.when)).map(m => ({ id: m.id, say: m.say, change: { set: Object.fromEntries(Object.entries(m.change.set).map(([k, x]) => [k, literal(x, base)])) } })),
                    accept: (p.accept || []).map(m => ({ id: m.id, say: m.say, change: { set: Object.fromEntries(Object.entries(m.change.set).map(([k, x]) => [k, literal(x, base)])) } })),
                    ...(resolveTolerance(t, p) ? { tolerance: resolveTolerance(t, p) } : {})
                }) };
        });
        const inst = {
            schema: 'qx-qb-instance/v1', id: `${t.id}@${t.version}:${variant}:${context}:s${seed}`, template_id: t.id, template_version: t.version,
            status: t.status === 'approved' ? 'approved' : 'in_review', kind: t.kind, variant, context, seed, params, engine: ENGINE,
            skill_key: t.skill.key, subtopic_id: v.subtopic_id, title: `${t.title}: ${v.label.toLowerCase()}`,
            data, chain, steps
        };
        // shown in a seeded shuffled order when the template asks for it (from PROJ-LEVEL v3; earlier versions unchanged)
        if (t.shuffle_options) steps.forEach((s, k) => s.parts.forEach(p => { if (p.kind === 'choice') p.options = shuffle(rng(seed * 37 + k * 11 + 3), p.options); }));
        const C = G.compute(inst);   // the guided engine: every value, every mistake's value
        const ctx = { ...C.ctx };
        if (uUnit === 'km/h') ctx.u_kmh = uNum;
        const wordsMap = { u: qtyTex(uNum, uUnit), sin: ang.sin, cos: ang.cos, // g sits inside the stem's own "$g = {g}$", so it carries no $ of its own
            g: `${Q.val(Q.qty(c.g).v)}\\ ${unitTex(Q.qty(c.g).unit)}`, object: c.object, dp_words: prec.words };
        const stem = words(c.stem, wordsMap), ask = words(v.ask, wordsMap);
        inst.question = { stem, ask, text: `${stem} ${ask}` };
        inst.assumptions = t.assumptions;
        inst.sign_convention = t.sign_convention;
        inst.figure = { type: 'launch', sin: Number(ang.sin), cos: Number(ang.cos) };
        // fill the hints and worked lines with this instance's numbers; keep every value the page may show
        steps.forEach(s => s.parts.forEach(p => {
            if (p.kind !== 'number') return;
            p.hints = p.hints.map(h => fill(h, ctx)); p.worked = p.worked.map(h => fill(h, ctx));
            p.value = ctx[p.target];
            const mv = C.mistakes[p.target] || [];
            p.mistakes.forEach(m => { m.value = mv.find(x => x.id === m.id).value; });
            p.accept.forEach(a => { a.value = Q.val(G.runChain(inst, a.change)[p.target].v); });
            p.mistakes.forEach(m => { m.say = fill(m.say, ctx); });
        }));
        const finalPart = steps[steps.length - 1].parts.filter(p => p.kind === 'number').slice(-1)[0];
        const exact = C.base[v.target].v;
        inst.answer = { target: v.target, value: ctx[v.target], exact: `${exact.n}/${exact.d}`, unit: finalPart.unit, dp: prec.dp, display: disp(ctx[v.target], prec.dp),
            tex: `${t.quantities[v.target].tex} = ${disp(ctx[v.target], prec.dp)}\\ ${unitTex(finalPart.unit)}` };
        inst.check_parts = [finalPart.id];
        inst.wrong_answers = finalPart.mistakes.map(m => ({ id: m.id, value: m.value, display: disp(m.value, prec.dp), say: m.say }));
        // MCQ-style distractors: the recognised wrong answers that are believable sizes in THIS context (a 400 m football
        // kick is a useful thing to diagnose but not a believable option); every one is kept for feedback either way
        const band = c.limits[v.target];
        inst.distractors = inst.wrong_answers.filter(w => w.value >= band[0] / 2 && w.value <= band[1] * 1.5).map(w => w.id);
        inst.accepted_alternatives = finalPart.accept.map(a => ({ id: a.id, value: a.value, display: disp(a.value, prec.dp), say: a.say }));
        inst.review = { summary: t.review[variant].summary, worked: steps.flatMap(s => s.parts.filter(p => p.kind === 'number').flatMap(p => p.worked)),
            answer_line: `$${inst.answer.tex}$ (to ${prec.words}${isTerminating(inst.answer.value, prec.dp) ? '' : `; the exact value is ${num(inst.answer.value).replace('\\ldots', '…')}`})` };
        inst.values = Object.fromEntries(Object.entries(ctx).map(([k, x]) => [k, x]));
        inst.context_label = c.label;
        return inst;
    }

    /* ======================= conceptual instances (VA-DIR) ======================= */
    const deg = r => r * 180 / Math.PI;
    const unit2 = ([x, y]) => { const n = Math.hypot(x, y); return n < 1e-12 ? null : [x / n, y / n]; };
    const angleBetween = (a, b) => (a && b ? deg(Math.acos(Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1])))) : a === b ? 0 : 180);
    // the motion, as positions in time; velocity and acceleration are its exact derivatives
    function motionAt(variant, p) {
        if (variant === 'projectile') {
            // u = 1, g = 1: x = d·c·t, y = s·t − t²/2 on 0 ≤ t ≤ 2s (the shape only; directions do not depend on the scale)
            const d = p.travel === 'left' ? -1 : 1, s = p.sin, c = p.cos, T = 2 * s, t = p.f * T;
            return { r: [d * c * t, s * t - t * t / 2], v: [d * c, s - t], a: [0, -1], T, d, s, c,
                pos: tt => [d * c * tt, s * tt - tt * tt / 2], speedAt: tt => Math.hypot(c, s - tt), t };
        }
        const ph = p.phi * Math.PI / 180, w = p.sense === 'clockwise' ? -1 : 1;
        return { r: [Math.cos(ph), Math.sin(ph)], v: [-w * Math.sin(ph), w * Math.cos(ph)], a: [-Math.cos(ph), -Math.sin(ph)], w,
            pos: tt => [Math.cos(ph + w * tt), Math.sin(ph + w * tt)], speedAt: () => 1, t: 0 };
    }
    function directionVector(id, m) {
        const v = unit2(m.v);
        switch (id) {
            case 'travel_tangent': return v;
            case 'tangent_back': return v && [-v[0], -v[1]];
            case 'horizontal_travel': return [Math.sign(m.v[0]) || 1, 0];
            case 'up': return [0, 1];
            case 'down': return [0, -1];
            case 'to_centre': return unit2([-m.r[0], -m.r[1]]);
            case 'from_centre': return unit2(m.r);
            case 'zero': return null;
        }
        throw new Error(`unknown direction ${id}`);
    }
    const speedCategory = (variant, m) => {
        const dot = m.v[0] * m.a[0] + m.v[1] * m.a[1];
        if (variant === 'ucm') return 'constant';
        return Math.abs(dot) < 1e-9 ? 'momentary' : dot > 0 ? 'inc' : 'dec';
    };
    const angleCategory = m => { const dot = m.v[0] * m.a[0] + m.v[1] * m.a[1]; return Math.abs(dot) < 1e-9 ? 'eq90' : dot > 0 ? 'lt90' : 'gt90'; };
    // feedback for an option: by option id, then the most specific situation ("projectile_top", "projectile", "any")
    const feedbackText = (fb, id, variant, phase) => {
        const x = fb && (fb[id] != null ? fb[id] : fb.any);
        return x == null ? null : typeof x === 'string' ? x : x[`${variant}_${phase}`] || x[variant] || x.any || null;
    };

    function conceptParams(t, variant, seed) {
        const r = rng(seed * 104729 + 3), v = t.variants[variant];
        if (variant === 'projectile') {
            const phases = Object.keys(v.phases), phase = phases[seed % phases.length], ang = pick(r, v.angles.map((a, k) => k));
            return { phase, f: pick(r, v.phases[phase].f), travel: pick(r, v.travel), angle: ang };
        }
        return { phi: pick(r, v.phi), sense: pick(r, v.sense) };
    }

    function generateConcept(t, variant, seed, fixed) {
        const params = fixed || conceptParams(t, variant, seed), v = t.variants[variant], r = rng(seed * 31 + 5);
        const geo = variant === 'projectile' ? { ...params, sin: Number(v.angles[params.angle].sin), cos: Number(v.angles[params.angle].cos) } : params;
        const m = motionAt(variant, geo);
        const fillW = s => words(s, { updown: m.v[1] > 0 ? 'up' : 'down', sense: params.sense || '' });
        const truth = { v: unit2(m.v), a: unit2(m.a) };
        const correct = { angle: angleCategory(m), speed: speedCategory(variant, m) };
        const steps = (v.steps || ['v', 'a', 'angle', 'speed']).map(sid => {
            const s = t.steps[sid];
            let options;
            if (Array.isArray(s.static_options)) {   // authored options with their truth (a reasoning step, not a direction)
                options = s.static_options.map(o => ({ id: o.id, text: fillW(o.text), correct: !!o.correct, say: o.correct ? null : fillW(o.say) }));
            } else if (s.pool) {
                const cands = s.pool[variant].map(id => ({ id, vec: directionVector(id, m) }));
                const isRight = c => angleBetween(c.vec, truth[sid]) < 1;
                // directions that coincide here (at the top, "along the path" = "horizontal") keep one option only
                const kept = [];
                const prefer = s.prefer || [];
                cands.forEach(c => {
                    const same = kept.find(k => angleBetween(k.vec, c.vec) < 10);
                    if (!same) return kept.push(c);
                    if (prefer.includes(c.id) && !prefer.includes(same.id)) kept[kept.indexOf(same)] = c;
                });
                const right = kept.filter(isRight), wrong = kept.filter(c => !isRight(c)).slice(0, 3);
                options = [...right, ...wrong].map(c => ({ id: c.id, text: t.directions[c.id][variant], vector: c.vec, correct: isRight(c),
                    say: isRight(c) ? null : fillW(feedbackText(s.feedback, c.id, variant, params.phase) || 'Not this one.') }));
            } else {
                const right = sid === 'angle' ? correct.angle : correct.speed;
                options = Object.entries(s.options).map(([id, text]) => ({ id, text, correct: id === right,
                    say: id === right ? null : fillW(feedbackText(s.feedback, id, variant, params.phase) || feedbackText(s.feedback, 'any', variant, params.phase)) }));
            }
            const hints = (s.hints[variant] || s.hints.any || []).map(fillW);
            return { id: sid, label: s.label, title: s.title, final: !!s.final,
                parts: [{ kind: 'choice', id: sid, prompt: s.title, options: shuffle(r, options), hints }] };
        });
        const ex = t.explain[variant];
        const phaseWords = variant === 'projectile' ? v.phases[params.phase].words : '';
        const stem = words(v.stem, { phase_words: phaseWords, sense: params.sense || '' });
        const pid = variant === 'projectile' ? `${params.phase}-${params.travel}-f${params.f}-a${params.angle}` : `phi${params.phi}-${params.sense}`;
        const inst = {
            schema: 'qx-qb-instance/v1', id: `${t.id}@${t.version}:${variant}:${variant}:s${seed}`, template_id: t.id, template_version: t.version,
            status: t.status === 'approved' ? 'approved' : 'in_review', kind: t.kind, variant, context: variant, seed, params, engine: ENGINE,
            skill_key: t.skill.key, subtopic_id: v.subtopic_id, title: `${t.title}: ${v.label.toLowerCase()}`, situation: pid,
            question: { stem, ask: t.ask, text: `${stem} ${t.ask}` },
            assumptions: t.assumptions, steps,
            figure: variant === 'projectile' ? { type: 'projectile_point', sin: geo.sin, cos: geo.cos, f: params.f, travel: params.travel, phase: params.phase }
                : { type: 'ucm_point', phi: params.phi, sense: params.sense },
            check_parts: v.check_parts
        };
        inst.steps.forEach(s => s.parts.forEach(p => { p.worked = [ex[params.phase] || ex.any]; }));
        inst.answer = Object.fromEntries(steps.map(s => [s.id, s.parts[0].options.find(o => o.correct).id]));
        inst.review = { summary: ex[params.phase] || ex.any, answer_line: steps.map(s => `${s.label}: ${s.parts[0].options.find(o => o.correct).text}`).join('; ') };
        inst.context_label = v.label;
        return inst;
    }

    /* ======================= checks: an instance that fails one is never used ======================= */
    function dimsOf(unit) { const k = Q.unitKey(unit); return k == null ? null : Q.UNITS[k].dim; }
    const addDims = (a, b) => a.map((x, i) => x + b[i]);
    const sameDims = (a, b) => a && b && a.every((x, i) => x === b[i]);

    function checkInstance(t, inst) {
        if (schemaOf(t)) return schemaOf(t).check(t, inst);
        const out = [], ok = (id, pass, detail) => out.push({ id, ok: !!pass, detail: detail || '' });
        if (inst.kind === 'concept_choice') return checkConcept(t, inst, ok, out);
        const c = t.contexts[inst.context], v = t.variants[inst.variant], dp = t.precision.dp, x = inst.values;
        // the stored answer is what the engine gives now (reproducibility of the calculation)
        const C = G.compute(inst);
        ok('engine_answer', Math.abs(C.ctx[v.target] - inst.answer.value) < 1e-12, `${v.target} = ${inst.answer.value}`);
        // dimensions: every step's declared unit is what its inputs make
        const dataDim = Object.fromEntries(inst.data.map(d => [d.sym, Q.UNITS[Q.qty(d.value).unit].dim]));
        const stepDim = {};
        const dimErr = [];
        inst.chain.forEach(s => {
            const inDim = r => (r[0] === '$' ? stepDim[r.slice(1)] : dataDim[r] || Q.UNITS[Q.qty(r).unit].dim);
            const want = dimsOf(s.unit);
            let got;
            if (s.local === 'product') got = Object.values(s.in).map(inDim).reduce(addDims);
            else if (s.local === 'sum' || s.local === 'convert') { const ds = Object.values(s.in).map(inDim); got = ds.every(d => sameDims(d, ds[0])) ? ds[0] : null; }
            else { const F = Q.FORMULAS[s.formula]; got = F.vars[s.find][1]; Object.entries(s.in).forEach(([k, r]) => { if (!sameDims(inDim(r), F.vars[k][1])) dimErr.push(`${s.id}.${k}`); }); }
            if (!sameDims(got, want)) dimErr.push(s.id);
            stepDim[s.id] = want;
        });
        ok('dimensions', !dimErr.length, dimErr.length ? `wrong dimensions: ${dimErr.join(', ')}` : 'every step');
        // signs: up is positive; the asked quantities are magnitudes
        const signs = { uy: 1, ux: 1, vland: -1, ay: -1, T: 1, Tup: 1, R: 1, u_si: 1 };
        const bad = Object.entries(signs).filter(([k, s]) => k in x && Math.sign(x[k]) !== s).map(([k]) => k);
        ok('signs', !bad.length, bad.length ? `wrong sign: ${bad.join(', ')}` : 'u_y, u_x > 0; v_y on landing < 0; a_y < 0; T, R > 0');
        // physically plausible for THIS context (H from the closed form, independently of the chain)
        const g = Q.val(Q.qty(c.g).v), uy = x.uy, H = uy * uy / (2 * g);
        const lim = (k, val) => val == null || (val >= c.limits[k][0] && val <= c.limits[k][1]);
        ok('context_limits', lim('T', x.T) && lim('R', x.R) && (!c.limits.H || lim('H', H)), `T ${x.T != null ? x.T.toFixed(3) : '-'} s, R ${x.R != null ? x.R.toFixed(2) : '-'} m, H ${H.toFixed(2)} m within ${JSON.stringify(c.limits)}`);
        // rounding: not near a rounding boundary, so a correct method with fair intermediate rounding still rounds the same way
        const frac = Math.abs(inst.answer.value * 10 ** dp) % 1, margin = t.precision.boundary_margin * 10 ** dp;
        ok('rounding_margin', isTerminating(inst.answer.value, dp) || Math.abs(frac - 0.5) > margin, `${inst.answer.value} → ${inst.answer.display}`);
        // every recognised wrong answer stays wrong, differs from the others, and is a plausible size
        const finalPart = inst.steps.slice(-1)[0].parts.filter(p => p.kind === 'number').slice(-1)[0];
        const rightShown = new Set([inst.answer.display, ...inst.accepted_alternatives.map(a => a.display)]);
        const clash = inst.wrong_answers.filter(w => rightShown.has(w.display));
        ok('distractors_wrong', !clash.length, clash.length ? `equal to the answer: ${clash.map(w => w.id).join(', ')}` : inst.wrong_answers.map(w => `${w.id} ${w.display}`).join(', '));
        const shown = inst.wrong_answers.map(w => w.display);
        ok('distractors_distinct', new Set(shown).size === shown.length, shown.join(', '));
        ok('wrong_answers_positive', inst.wrong_answers.every(w => w.value > 0), 'every recognised wrong answer is a positive size');
        const band = c.limits[v.target];
        ok('distractors_plausible', inst.distractors.length >= 2 && inst.distractors.every(id => { const w = inst.wrong_answers.find(z => z.id === id); return w.value >= band[0] / 2 && w.value <= band[1] * 1.5; }),
            `${inst.distractors.length} believable for ${c.label.toLowerCase()} (${band[0] / 2}–${band[1] * 1.5} ${inst.answer.unit}): ${inst.distractors.join(', ')}`);
        // every part's own slips differ from its answer too (feedback must never call a right value a slip)
        const partClash = inst.steps.flatMap(s => s.parts.filter(p => p.kind === 'number').flatMap(p => p.mistakes.filter(m => Math.abs(m.value - p.value) <= 1e-9 * Math.max(1, Math.abs(p.value)) || (p.precision.dp != null && round(m.value, p.precision.dp) === round(p.value, p.precision.dp))).map(m => `${p.id}:${m.id}`)));
        ok('part_slips_wrong', !partClash.length, partClash.join(', ') || 'every step');
        // text: nothing unfilled; the only numbers in the question are its givens; assumptions stated
        // the question uses {name} placeholders; hints, worked lines and feedback use {{id}} (single braces there are TeX)
        const texts = inst.steps.flatMap(s => s.parts.flatMap(p => [...(p.hints || []), ...(p.worked || []), ...(p.mistakes || []).map(m => m.say)]));
        const unfilled = [inst.question.text].filter(s => UNFILLED.test(s)).concat(texts.filter(s => /\{\{\w+\}\}/.test(s)));
        ok('text_filled', !unfilled.length, unfilled[0] || 'no placeholder left');
        const givens = new Set([Q.val(Q.qty(inst.params.u).v), Number(inst.data[1].value), Number(inst.data[2].value), g]);
        const extra = numbersIn(inst.question.text).filter(n => !givens.has(n));
        ok('question_numbers_are_givens', !extra.length, extra.length ? `not a given: ${extra.join(', ')}` : [...givens].join(', '));
        const dollars = (inst.question.text.match(/(?<!\\)\$/g) || []).length;
        ok('math_delimiters', dollars % 2 === 0 && !/\$\s*\$/.test(inst.question.text), `${dollars} maths delimiters, none empty or doubled`);
        ok('assumptions_stated', (c.stem_assumptions || []).every(a => inst.question.stem.toLowerCase().includes(a.toLowerCase())), (c.stem_assumptions || []).join('; '));
        // the unknown is never revealed early: not in the question, the givens, or any hint up to the step that finds it
        const targets = inst.steps.flatMap(s => s.parts.filter(p => p.kind === 'number').map(p => p.target));
        const shows = (text, val) => numbersIn(text).some(n => Math.abs(n - val) < 1e-9 || (n === round(val, dp) && !isTerminating(val, dp)));
        const leaks = [];
        if (shows(inst.question.text, inst.answer.value)) leaks.push('question');
        inst.steps.forEach(s => s.parts.filter(p => p.kind === 'number').forEach(p => {
            const later = targets.slice(targets.indexOf(p.target)).filter((k, i, a) => a.indexOf(k) === i);
            p.hints.forEach((h, i) => later.forEach(k => { if (shows(h, x[k]) && !givens.has(x[k])) leaks.push(`${p.id} hint ${i + 1} shows ${k}`); }));
        }));
        ok('unknown_not_revealed', !leaks.length, leaks.join('; ') || 'question, givens and hints');
        // this variant's own path: a time-of-flight question never asks for the range
        const allowed = { find_T: ['u_si', 'uy', 'T'], find_R: ['u_si', 'ux', 'uy', 'T', 'R'] }[inst.variant] || targets;
        ok('own_solving_path', targets.every(k => allowed.includes(k)) && targets[targets.length - 1] === v.target, targets.join(' → '));
        ok('choices_one_correct', inst.steps.every(s => s.parts.filter(p => p.kind === 'choice').every(p => p.options.filter(o => o.correct).length === 1)), 'every relation choice');
        // answer checking: the expected value is judged correct; with a practice tolerance, every named mistake is still
        // judged "retry" (never close), and a value near zero has an absolute tolerance
        const nums = inst.steps.flatMap(s => s.parts.filter(p => p.kind === 'number'));
        const show = (p, v) => (p.precision.dp != null ? round(v, p.precision.dp).toFixed(p.precision.dp) : String(round(v, 6)));
        ok('expected_judged_correct', nums.every(p => judgeNumber(p, show(p, p.value), { mode: 'guided' }).outcome === 'correct'), 'every step');
        const tolParts = nums.filter(p => p.tolerance);
        const badZero = tolParts.filter(p => (p.value === 0 || (p.tolerance.near_zero_below != null && Math.abs(p.value) < p.tolerance.near_zero_below)) && p.tolerance.absolute == null);
        ok('tolerance_policy', tolParts.every(p => p.tolerance.percent > 0 && p.tolerance.percent <= 20) && !badZero.length,
            tolParts.length ? tolParts.map(p => `${p.id}: ${p.tolerance.percent}% (${p.tolerance.modes.join(', ')})`).join('; ') : 'no practice tolerance');
        const leak = tolParts.flatMap(p => p.mistakes.filter(m => judgeNumber(p, show(p, m.value), { mode: 'guided' }).outcome !== 'retry').map(m => `${p.id}:${m.id}`));
        ok('mistakes_never_close', !leak.length, leak.join(', ') || 'every named mistake is "retry" in guided mode');
        const inside = tolParts.flatMap(p => p.mistakes.filter(m => pctDiff(m.value, p.value) <= p.tolerance.percent).map(m => `${p.id}:${m.id} (${pctDiff(m.value, p.value).toFixed(2)}%)`));
        ok('mistakes_inside_tolerance', true, inside.length ? `inside the tolerance, still rejected: ${inside.join(', ')}` : 'none');
        return out;
    }

    function checkConcept(t, inst, ok, out) {
        const v = t.variants[inst.variant], p = inst.params;
        const geo = inst.variant === 'projectile' ? { ...p, sin: Number(v.angles[p.angle].sin), cos: Number(v.angles[p.angle].cos) } : p;
        const m = motionAt(inst.variant, geo);
        const truth = { v: unit2(m.v), a: unit2(m.a) };
        inst.steps.forEach(s => {
            const opts = s.parts[0].options, right = opts.filter(o => o.correct);
            ok(`${s.id}_one_correct`, right.length === 1, `${right.length} correct of ${opts.length}`);
            if (s.id === 'v' || s.id === 'a') {
                const r = right[0];
                ok(`${s.id}_rule`, r && angleBetween(r.vector, truth[s.id]) < 1, r ? `${r.id} within 1° of the true direction` : '');
                const wrong = opts.filter(o => !o.correct);
                ok(`${s.id}_distractors_wrong`, wrong.every(o => angleBetween(o.vector, truth[s.id]) >= 10), wrong.map(o => o.id).join(', '));
                const pairs = []; opts.forEach((a, i) => opts.slice(i + 1).forEach(b => { if (angleBetween(a.vector, b.vector) < 10) pairs.push(`${a.id}/${b.id}`); }));
                ok(`${s.id}_options_distinct`, !pairs.length, pairs.join(', ') || 'no two options point the same way');
                ok(`${s.id}_feedback`, wrong.every(o => o.say), 'every wrong option has feedback');
            }
        });
        ok('angle_rule', inst.answer.angle === angleCategory(m), inst.answer.angle);
        if (inst.answer.speed != null) ok('speed_rule', inst.answer.speed === speedCategory(inst.variant, m), inst.answer.speed);
        inst.steps.filter(s => !['v', 'a', 'angle', 'speed'].includes(s.id)).forEach(s => {
            const o = s.parts[0].options;
            ok(`${s.id}_one_correct`, o.filter(x => x.correct).length === 1 && o.every(x => x.correct || x.say), 'authored step: one correct option, feedback on the others');
        });
        if (inst.variant === 'projectile') {
            ok('launch_not_vertical', geo.cos > 0 && Math.abs(m.v[0]) > 0, `horizontal velocity ${m.v[0].toFixed(3)} (never zero, so the speed at the top is not zero)`);
            if (inst.answer.speed === 'momentary') ok('speed_changes_elsewhere', Math.abs(m.speedAt(0) - m.speedAt(m.t)) > 1e-6, `speed at launch ${m.speedAt(0).toFixed(3)}, at P ${m.speedAt(m.t).toFixed(3)}`);
            ok('assumptions_stated', /not straight up/.test(inst.question.stem) && /air resistance/i.test(inst.question.stem), 'not straight up; air resistance ignored');
        } else ok('assumptions_stated', /constant speed/.test(inst.question.stem) && inst.question.stem.includes(p.sense), `constant speed; ${p.sense}`);
        // the figure: P is drawn where the motion puts it, and every travel arrowhead points along the velocity there
        const f = figureGeometry(inst.figure);
        ok('figure_point', f.inside(f.P), 'P inside the drawing');
        const badArrows = f.arrows.filter(a => a.dir[0] * a.vel[0] + a.dir[1] * a.vel[1] <= 0);
        ok('figure_travel_arrows', f.arrows.length >= 2 && !badArrows.length, `${f.arrows.length} arrowheads, all in the direction of travel`);
        // …and the drawing agrees with the motion the QUESTION states (sense of rotation, direction of the throw, where P is)
        let agree;
        if (inst.variant === 'ucm') {
            const pAngle = (deg(Math.atan2(-(f.P[1] - f.cy), f.P[0] - f.cx)) + 360) % 360;
            agree = Math.abs(pAngle - p.phi) < 0.5 && f.arrows.every(a => {
                const at = deg(Math.atan2(-(a.at[1] - f.cy), a.at[0] - f.cx)), mv = motionAt('ucm', { phi: at, sense: p.sense }).v;
                return a.dir[0] * mv[0] + a.dir[1] * -mv[1] > 0;
            });
        } else {
            const d = p.travel === 'left' ? -1 : 1;
            agree = f.arrows.every(a => Math.sign(a.dir[0]) === d) && Math.abs(f.P[0] - (f.x0 + d * f.k * geo.cos * p.f * 2 * geo.sin)) < 0.5
                && inst.figure.sin === geo.sin && inst.figure.cos === geo.cos;
        }
        ok('figure_matches_question', agree, inst.variant === 'ucm' ? `P at ${p.phi}°, moving ${p.sense}` : `thrown ${p.travel}, P at ${p.f} of the flight`);
        ok('figure_no_answer', !f.drawsVectors, 'no velocity or acceleration arrows drawn');
        ok('text_filled', ![inst.question.text, ...inst.steps.flatMap(s => s.parts[0].options.map(o => o.say || '').concat(s.parts[0].hints))].some(s => /\{\{\w+\}\}|\{(?:phase_words|sense|updown|object)\}/.test(s)), 'no placeholder left');
        return out;
    }

    // a pool: no repeated situation, contexts balanced, every instance has a fresh check to go to
    function checkPool(t, insts) {
        if (schemaOf(t) && schemaOf(t).checkPool) return schemaOf(t).checkPool(t, insts);
        const out = [], ok = (id, pass, detail) => out.push({ id, ok: !!pass, detail });
        const ids = insts.map(i => i.id);
        ok('ids_unique', new Set(ids).size === ids.length, `${ids.length} instances`);
        const sig = i => (i.kind === 'numerical' ? `${i.variant}|${i.context}|${i.params.u}|${i.params.angle}` : `${i.variant}|${i.situation}`);
        const sigs = insts.map(sig);
        ok('no_repeats', new Set(sigs).size === sigs.length, 'no two instances with the same variant, context and values');
        const groups = {};
        insts.forEach(i => { (groups[i.variant] = groups[i.variant] || {})[i.context] = ((groups[i.variant] || {})[i.context] || 0) + 1; });
        if (t.kind === 'numerical') Object.keys(groups).forEach(v => {
            const used = new Set(insts.filter(i => i.variant === v).map(i => i.params.angle));
            ok(`angles_${v}`, t.angles.every(a => used.has(a.id)), `angles used: ${[...used].join(', ')}`);
        });
        if (t.kind === 'numerical') Object.entries(groups).forEach(([v, cs]) => {
            const n = Object.values(cs).reduce((a, b) => a + b, 0);
            ok(`balance_${v}`, Object.keys(cs).length === Object.keys(t.contexts).length && Object.values(cs).every(k => k / n >= 0.3), JSON.stringify(cs));
        });
        else {
            const phases = {}; insts.filter(i => i.variant === 'projectile').forEach(i => { phases[i.params.phase] = (phases[i.params.phase] || 0) + 1; });
            ok('balance_phases', ['rise', 'top', 'fall'].every(k => phases[k]), JSON.stringify(phases));
        }
        const noFresh = insts.filter(i => !freshFor(i, insts, []));
        ok('fresh_available', !noFresh.length, noFresh.map(i => i.id).join(', ') || 'every instance');
        return out;
    }

    /* fresh check: the same skill in a different setting (numerical: same unknown, other context; concept: other variant).
       More than the numbers change: the setting, g and number style, or the whole picture and the questions asked. */
    function freshFor(inst, pool, seen) {
        const done = new Set(seen || []);
        const cands = pool.filter(i => i.id !== inst.id && !done.has(i.id) && i.template_id === inst.template_id && (inst.kind === 'numerical' || inst.fresh_rule === 'other_context'
            ? i.variant === inst.variant && i.context !== inst.context : i.variant !== inst.variant));
        if (!cands.length) return null;
        // deterministic: the first candidate after this one's seed, so a student meets a spread of them
        cands.sort((a, b) => a.seed - b.seed);
        return cands.find(i => i.seed > inst.seed) || cands[0];
    }

    /* ======================= judging an entry ======================= */
    // digit grouping: international 1,000 / 12,345.6 and Indian 1,00,000; a single comma before 1-2 digits is a decimal
    // comma (2,45); anything else with commas is left as it is (and may not read)
    const GROUPED = /^[+-]?(\d{1,3}(,\d{3})+|\d{1,2}(,\d{2})+,\d{3})(\.\d+)?(?=\s|[a-zA-Z]|$)/;
    function parseEntry(input, unit) {
        let s = String(input == null ? '' : input).trim().replace(/\s+/g, ' ');
        if (!s) return { kind: 'empty' };
        s = s.replace(/^[^=\d+-]{1,12}=\s*/, '');
        const g = s.match(GROUPED);
        if (g) s = g[0].replace(/,/g, '') + s.slice(g[0].length);
        s = s.replace(/^\+\s*/, '').replace(/(\d),(\d)/g, '$1.$2').replace(/\bm\/s2\b/i, 'm/s^2').replace(/\bsec(onds?)?\b|\bseconds?\b/i, 's').replace(/\bmetres?\b|\bmeters?\b/i, 'm');
        const numText = (s.match(/^-?\d*\.?\d+/) || [''])[0];
        const q = numText ? Q.qty(s) : null;
        if (!q) return { kind: 'unreadable' };
        const want = Q.unitKey(unit);
        let x;
        if (q.unit === '') x = Q.val(q.v);
        else if (Q.UNITS[q.unit] && sameDims(Q.UNITS[q.unit].dim, Q.UNITS[want].dim)) x = Q.val(Q.inUnit(q, want).v);
        else return { kind: 'unit', unit: Q.label(q.unit) || q.unit };
        const typedDp = q.unit === '' || q.unit === want ? (numText.split('.')[1] || '').length : null;
        return { kind: 'number', x, typedDp };
    }

    /* judgeNumber(part, input, {mode, carried}) → {outcome: correct | close | retry | invalid, kind, reason, x, pct, …}
       In this order, stopping at the first that applies:
         1 read the entry (units converted); a wrong kind of unit → retry (reason unit)
         2 the declared rule: exact, or the stated decimal places by half-up rounding, or a listed fair-rounding path → correct
         3 a named mistake: its value to the stated rounding, or (with a practice tolerance) nearer to it than to the answer
           and within the tolerance of it → retry, worded as a possible explanation
         4 the right size with the wrong sign → retry (reason sign)
         5 the right relation applied to the student's own earlier close value(s) → close (reason carried)
         6 fewer decimal places than asked, but the answer rounded that far → close if within the practice tolerance,
           else retry (reason precision)
         7 within the practice tolerance for this mode → close (reason tolerance)
         8 otherwise → retry (reason unknown)
       The practice tolerance exists only where the part declares one, and only in its modes (the pilot: guided only).
       Percentage difference = |student − expected| / |expected| × 100; near zero, the part's absolute tolerance. */
    const pctDiff = (x, v) => (v === 0 ? (x === 0 ? 0 : Infinity) : Math.abs(x - v) / Math.abs(v) * 100);
    const tolFor = (part, mode) => (part.tolerance && (part.tolerance.modes || ['guided']).includes(mode) ? part.tolerance : null);
    function withinTol(x, v, tol) {
        if (tol.near_zero_below != null && Math.abs(v) < tol.near_zero_below) return Math.abs(x - v) <= tol.absolute + 1e-12;
        if (v === 0) return tol.absolute != null && Math.abs(x) <= tol.absolute + 1e-12;
        return pctDiff(x, v) <= tol.percent + 1e-9;
    }
    function judgeNumber(part, input, opts = {}) {
        const mode = opts.mode || 'guided';
        if (!part || typeof part.value !== 'number' || !part.precision || (part.precision.exact !== true && !Number.isInteger(part.precision.dp)))
            return { outcome: 'invalid', kind: 'invalid', reason: 'policy' };   // a template error, never a crash
        const e = parseEntry(input, part.unit);
        if (e.kind === 'empty' || e.kind === 'unreadable') return { ...e, outcome: 'retry', reason: e.kind, counted: false };
        if (e.kind === 'unit') return { ...e, outcome: 'retry', reason: 'unit' };
        const { x, typedDp } = e, target = part.value, dp = part.precision.dp, tol = tolFor(part, mode);
        const res = (kind, outcome, extra = {}) => ({ kind, outcome, reason: extra.reason || kind, x, typedDp, expected: target, pct: pctDiff(x, target), ...extra });
        const same = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b));
        const atRounding = (a, b) => (dp != null ? round(a, dp) === round(b, dp) || same(a, b) : Math.abs(a - b) <= 0.005 * Math.abs(b));
        // 2 the declared rule
        if (same(x, target)) return res('right', 'correct');
        if (dp != null) {
            if ((typedDp == null || typedDp >= dp) && round(x, dp) === round(target, dp)) return res('right', 'correct', { rounded: true });
            const alt = (part.accept || []).find(a => (typedDp == null || typedDp >= dp) && round(x, dp) === round(a.value, dp));
            if (alt) return res('accepted', 'correct', { alt, reason: 'fair_rounding' });
        }
        // 3 a named mistake, before any tolerance: a known conceptual mistake never passes as close
        const ms = (part.mistakes || []).filter(m => !same(m.value, target));
        const exact = ms.find(m => atRounding(x, m.value));
        if (exact) return res('match', 'retry', { mistake: exact, reason: 'mistake' });
        if (tol) {
            const near = ms.filter(m => Math.abs(x - m.value) < Math.abs(x - target) && withinTol(x, m.value, tol))
                .sort((a, b) => Math.abs(x - a.value) - Math.abs(x - b.value))[0];
            if (near) return res('match', 'retry', { mistake: near, nearer: true, reason: 'mistake' });
        }
        // 4 sign
        if (same(-x, target) || (dp != null && round(-x, dp) === round(target, dp))) return res('sign', 'retry', { reason: 'sign' });
        // 5 follow-through from the student's own earlier close values
        const carried = (opts.carried || []).find(c => c && typeof c.value === 'number' && !same(c.value, target) && atRounding(x, c.value));
        if (carried) return res('carried', 'close', { carried, reason: 'carried' });
        // 6 too few decimal places (the answer, rounded further than asked)
        const fewer = typedDp != null && (dp == null || typedDp < dp) && same(x, round(target, typedDp)) && !isTerminating(target, typedDp);
        if (fewer) return res('precision', tol && withinTol(x, target, tol) ? 'close' : 'retry', { reason: 'precision', dp: dp != null ? dp : null });
        // 7 practice tolerance
        if (tol && withinTol(x, target, tol)) return res('near', 'close', { reason: 'tolerance', tolerance: tol });
        return res('unknown', 'retry', { reason: 'unknown' });
    }
    /* the value a later part has when the student's own earlier values (for the targets in `own`) replace the expected
       ones: the same calculation chain, with those values set in; null when they do not change this part */
    function carriedValue(inst, part, own) {
        const set = {};
        Object.entries(own || {}).forEach(([k, v]) => {
            const unit = (inst.chain.find(c => c.id === k) || {}).unit;
            if (unit == null) return;
            inst.chain.forEach(c => Object.entries(c.in).forEach(([inp, r]) => { if (r === `$${k}`) set[`${c.id}.${inp}`] = `${v} ${unit}`; }));
        });
        if (!Object.keys(set).length) return null;
        const out = G.runChain(inst, { set })[part.target];
        const v = out && Q.val(out.v);
        return v == null || Math.abs(v - part.value) <= 1e-12 * Math.max(1, Math.abs(part.value)) ? null : v;
    }
    function judgeChoice(part, optionId) {
        if (part.multi) {   // select all that apply: right only when the selected set is exactly the correct set
            const picked = new Set([].concat(optionId || [])), right = part.options.filter(o => o.correct).map(o => o.id);
            if (!picked.size) return { kind: 'empty' };
            const missing = right.filter(id => !picked.has(id)), extra = [...picked].filter(id => !right.includes(id));
            return !missing.length && !extra.length ? { kind: 'right', picked: [...picked] }
                : { kind: 'wrong', picked: [...picked], missing, extra, options: part.options.filter(o => extra.includes(o.id)) };
        }
        const o = part.options.find(z => z.id === optionId);
        if (!o) return { kind: 'empty' };
        return o.correct ? { kind: 'right', option: o } : { kind: 'wrong', option: o };
    }

    /* ======================= figures ======================= */
    // geometry shared by the drawing and its check: P, the path, and the travel arrowheads with the velocity there
    function figureGeometry(fig) {
        const W = 320, H = 200;
        if (fig.type === 'ucm_point') {
            const cx = 160, cy = 100, R = 70, w = fig.sense === 'clockwise' ? -1 : 1, to = a => [cx + R * Math.cos(a), cy - R * Math.sin(a)];
            const ph = fig.phi * Math.PI / 180;
            // dir: how the arrowhead is drawn (from the formula); vel: where the drawn track goes next in time
            const arrows = [ph + 2.2, ph + 4.3].map(a => { const p0 = to(a), p1 = to(a + w * 0.01); return { at: p0, dir: [-w * Math.sin(a), -w * Math.cos(a)], vel: [p1[0] - p0[0], p1[1] - p0[1]] }; });
            return { W, H, type: 'ucm', cx, cy, R, P: to(ph), arrows, inside: q => q[0] > 0 && q[0] < W && q[1] > 0 && q[1] < H, drawsVectors: false };
        }
        // projectile and launch: the path for u = 1, g = 1, scaled to fit
        const s = fig.sin, c = fig.cos, d = fig.travel === 'left' ? -1 : 1, T = 2 * s, Rg = c * T, Hm = s * s / 2;
        const k = Math.min(250 / Rg, 120 / Hm), x0 = d > 0 ? 35 : W - 35, y0 = H - 30;
        const to = t => [x0 + d * k * c * t, y0 - k * (s * t - t * t / 2)];
        const vel = t => [d * c, -(s - t)];   // screen y points down
        const pts = []; for (let i = 0; i <= 40; i++) pts.push(to(T * i / 40));
        const arrows = [0.12, 0.88].map(f => { const p0 = to(f * T), p1 = to(f * T + 1e-3); return { at: p0, dir: unit2(vel(f * T)), vel: [p1[0] - p0[0], p1[1] - p0[1]] }; });
        return { W, H, type: fig.type, x0, y0, k, d, s, c, T, to, pts, P: fig.f != null ? to(fig.f * T) : null, arrows,
            inside: q => q && q[0] > 0 && q[0] < W && q[1] > 0 && q[1] < H, drawsVectors: false };
    }
    const arrowHead = (at, dir, size = 9) => {
        const [x, y] = at, [ux, uy] = unit2(dir), px = -uy, py = ux;
        return `<path class="qb-arrow" d="M${(x + ux * size).toFixed(1)},${(y + uy * size).toFixed(1)} L${(x - ux * size * 0.6 + px * size * 0.7).toFixed(1)},${(y - uy * size * 0.6 + py * size * 0.7).toFixed(1)} L${(x - ux * size * 0.6 - px * size * 0.7).toFixed(1)},${(y - uy * size * 0.6 - py * size * 0.7).toFixed(1)} Z"/>`;
    };
    const FIGS = {};   // figure types registered by other modules (qb-generic.js): {render(fig, label)}
    function registerFigure(type, impl) { FIGS[type] = impl; }
    function renderFigure(fig, label) {
        if (FIGS[fig.type]) return FIGS[fig.type].render(fig, label);
        const f = figureGeometry(fig), L = String(label || '').replace(/[&<>"]/g, '');
        const open = `<svg class="qb-fig" viewBox="0 0 ${f.W} ${f.H}" role="img" aria-label="${L}" xmlns="http://www.w3.org/2000/svg">`;
        if (f.type === 'ucm') {
            const [px, py] = f.P;
            return open + `<circle class="qb-track" cx="${f.cx}" cy="${f.cy}" r="${f.R}"/>`
                + `<circle class="qb-centre" cx="${f.cx}" cy="${f.cy}" r="3"/><text class="qb-small" x="${f.cx + 6}" y="${f.cy + 14}">centre</text>`
                + f.arrows.map(a => arrowHead(a.at, a.dir)).join('')
                + `<circle class="qb-p" cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="6"/>`
                + `<text class="qb-plabel" x="${(px + (px - f.cx) * 0.22).toFixed(1)}" y="${(py + (py - f.cy) * 0.22 + 5).toFixed(1)}" text-anchor="middle">P</text>`
                + `<text class="qb-small" x="8" y="${f.H - 8}">Seen from above · ${fig.sense}</text></svg>`;
        }
        const path = `<polyline class="qb-path" points="${f.pts.map(p => p.map(z => z.toFixed(1)).join(',')).join(' ')}"/>`;
        const ground = `<line class="qb-ground" x1="10" y1="${f.y0}" x2="${f.W - 10}" y2="${f.y0}"/>`;
        if (fig.type === 'launch') {
            // the launch: u along the angle and θ from the horizontal; no number on it
            const len = 70, ux = f.d * f.c, uy = -f.s, tip = [f.x0 + ux * len, f.y0 + uy * len];
            const a0 = f.d > 0 ? 0 : Math.PI, a1 = Math.atan2(-uy, ux), r = 30;
            const arc = [a0, a1].map(a => [f.x0 + r * Math.cos(a), f.y0 - r * Math.sin(a)]);
            const sweep = f.d > 0 ? 0 : 1;
            return open + ground + path
                + `<line class="qb-u" x1="${f.x0}" y1="${f.y0}" x2="${tip[0].toFixed(1)}" y2="${tip[1].toFixed(1)}"/>` + arrowHead(tip, [ux, uy], 8).replace("qb-arrow", "qb-uhead")
                + `<text class="qb-ulabel" x="${(tip[0] + f.d * 6).toFixed(1)}" y="${(tip[1] - 4).toFixed(1)}">u</text>`
                + `<path class="qb-arc" d="M${arc[0][0].toFixed(1)},${arc[0][1].toFixed(1)} A${r},${r} 0 0 ${sweep} ${arc[1][0].toFixed(1)},${arc[1][1].toFixed(1)}"/>`
                + `<text class="qb-small" x="${(f.x0 + f.d * 38).toFixed(1)}" y="${(f.y0 - 8).toFixed(1)}" text-anchor="middle">θ</text>`
                + `<text class="qb-small" x="8" y="${f.H - 8}">Launch and landing at the same level</text></svg>`;
        }
        const [px, py] = f.P;
        return open + ground + path + f.arrows.map(a => arrowHead(a.at, a.dir)).join('')
            + `<circle class="qb-p" cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="6"/><text class="qb-plabel" x="${px.toFixed(1)}" y="${(py - 12).toFixed(1)}" text-anchor="middle">P</text>`
            + `<text class="qb-small" x="8" y="${f.H - 8}">Arrowheads: direction of travel</text></svg>`;
    }
    // a direction option as a small arrow (screen coordinates flip y); zero as a dot
    function directionIcon(vec) {
        if (!vec) return '<svg class="qb-dir" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="4"/></svg>';
        const [x, y] = vec, a = [20 - x * 13, 20 + y * 13], b = [20 + x * 13, 20 - y * 13];
        return `<svg class="qb-dir" viewBox="0 0 40 40" aria-hidden="true"><line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${b[0].toFixed(1)}" y2="${b[1].toFixed(1)}"/>${arrowHead(b, [x, -y], 6)}</svg>`;
    }

    const api = { ENGINE, rng, registerSchema, registerFigure, validateTemplate, generate, checkInstance, checkPool, freshFor, judgeNumber, judgeChoice, parseEntry, pctDiff, carriedValue,
        renderFigure, figureGeometry, directionIcon, motionAt, numbersIn, round, num, fill, isTerminating, unitTex, qtyTex, arrowHead, unit2 };
    root.QXQB = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
