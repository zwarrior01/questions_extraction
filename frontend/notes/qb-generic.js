/* Question-bank pilot: the generic template schema 'qx-qb-template/v2' (local preview; loads after qb-core.js).

   One schema for the new numerical families, so each family is a data file, not code:
     params       numbers ({unit, min, max, step} or {values}) and choices ({type: "choose", options: [{id, ..., data}]});
                  a chosen option adds named data (e.g. a heading adds rx = "@cos", sx = "-1"); "@sym" = that data's value
     contexts     each with its own stem, data (g …), parameter ranges, and LIMITS labelled by kind:
                  physical (a law or the model would break), context (believable for this setting), teaching (a choice)
     chain        the same calculation steps as the guided engine (named formulas; product with whole-number powers,
                  sum, convert); no expressions
     variants     each with its own solving steps, target, ask, level and the reason for the level
     choice parts static options, or RULE-CHECKED options: an option's truth comes from the calculation, never typed in:
                    change      the option is a change to the calculation; it is right when it gives the step's value
                    correct_if  {between: [a, b]} on a calculated option value (multiple correct: multi: true)
     alternatives other valid solution paths (another chain target that must equal the answer)
     figure       a code-defined builder (vector_heading, two_vectors, river) that draws from the instance's own values
   Instances are checked like the v1 ones (dimensions, signs, limits by kind, rounding, distractors, text, the unknown
   never revealed early, choices, answer checking, alternative paths, figure consistency). Numbers come from
   QXGuided.runChain / compute. The same (template version, variant, context, seed) always gives the same instance. */
(function (root) {
    'use strict';
    const node = typeof require !== 'undefined' && typeof module !== 'undefined';
    const QX = root.QXQB || (node ? require('./qb-core.js') : null);
    const M = root.QXMath || (node ? require('./math-core.js') : null);
    const G = root.QXGuided || (node ? require('./solve-guided.js') : null);
    if (!QX || !M || !G) throw new Error('load qb-core.js first');
    const Q = M.qty;
    const SCHEMA = 'qx-qb-template/v2', ENGINE = 'qb-generic/1';
    const { rng, round, num, isTerminating, unitTex, judgeNumber, pctDiff, numbersIn } = QX;
    const disp = (x, dp) => round(x, dp).toFixed(dp);
    const pick = (r, list) => list[Math.floor(r() * list.length)];
    const shuffle = (r, list) => { const a = list.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
    const same = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b));
    const qv = s => Q.val(Q.qty(s).v);
    const dimOf = u => { const k = Q.unitKey(u); return k == null ? null : Q.UNITS[k].dim; };
    const sameDims = (a, b) => a && b && a.every((x, i) => x === b[i]);

    /* ---------- text: {name}, {name:num}, {name:tex}, {param.field}; {{id}} for calculated numbers ---------- */
    const PH = /\{([A-Za-z_]\w*(?:\.\w+)?)(?::(num|tex|unit))?\}/g;
    // inside $…$ a plain {name} is TeX (\dfrac{d}{v_b}), never a placeholder: substituting it would nest "$…$" in maths.
    // There only {name:tex}, {name:num} and {param.field} are filled.
    const ij = (a, b) => {   // (3\hat{i} - 2\hat{j}) from two numbers
        const n = x => String(Number(x));
        const bx = Number(b);
        return `(${n(a)}\\hat{i} ${bx < 0 ? '-' : '+'} ${n(Math.abs(bx))}\\hat{j})`;
    };
    function words(text, map) {
        text = String(text).replace(/\{ij:(\w+),(\w+)\}/g, (all, a, b) => (map[`${a}:num`] != null && map[`${b}:num`] != null ? ij(map[`${a}:num`], map[`${b}:num`]) : all));
        return String(text).split(/(\$[^$]*\$)/).map((seg, i) => {
            const inMath = i % 2 === 1;
            return seg.replace(PH, (all, k, style) => {
                if (inMath && !style && !k.includes('.')) return all;
                const v = map[style ? `${k}:${style}` : k];
                return v == null ? all : v;
            });
        }).join('');
    }
    // {{id}} a calculated number (exact if short, else 4 significant figures with "…"); {{id:2}} rounded to 2 decimal places
    const fillNums = (text, ctx) => String(text).replace(/\{\{(\w+)(?::(\d))?\}\}/g, (all, k, dp) => (k in ctx ? (dp != null ? disp(ctx[k], Number(dp)) : num(ctx[k])) : all));

    /* ======================= validation ======================= */
    const TOP = ['schema', 'id', 'version', 'status', 'kind', 'title', 'level', 'skill', 'provenance', 'assumptions', 'sign_convention',
        'params', 'constraints', 'contexts', 'quantities', 'chain', 'steps', 'variants', 'precision', 'practice_tolerance', 'review',
        'alternatives', 'figure', 'sign_rules', 'fresh', 'reference_cases', 'changes', 'limits_note', 'allowed_numbers', 'seed_per_variant', 'pool_rules', 'given_values', 'syllabus'];
    const LOCAL = ['product', 'sum', 'convert', 'norm2', 'angle2', 'sqrt'];
    const BUILDERS = ['vector_heading', 'two_vectors', 'river', 'velocity_graph', 'route_grid', 'component_grid', 'vector_construction'];
    function validate(t) {
        const e = [], need = (c, m) => { if (!c) e.push(m); };
        Object.keys(t).forEach(k => need(TOP.includes(k), `unknown top-level key "${k}"`));
        need(/^[a-z0-9_.]+$/.test(t.id || '') && Number.isInteger(t.version) && t.version > 0, 'id and version');
        need(['draft', 'in_review', 'approved', 'retired'].includes(t.status), 'status');
        need(t.kind === 'numerical', 'kind: numerical (schema v2)');
        const p = t.provenance || {};
        need(p.origin === 'original' && p.derived_from_bank === false && p.exemplar_text_used === false && p.basis, 'provenance: original, not from the bank or Exemplar text, with a basis');
        need(Array.isArray(t.reference_cases) && t.reference_cases.length >= 2, 'at least two hand-worked reference_cases');
        const syms = new Set(Object.keys(t.params || {}).filter(k => t.params[k].type !== 'choose'));
        Object.entries(t.params || {}).forEach(([k, sp]) => {
            if (sp.type === 'choose') {
                need(Array.isArray(sp.options) && sp.options.length >= 2, `params.${k}: at least two options`);
                (sp.options || []).forEach(o => Object.keys(o.data || {}).forEach(d => syms.add(d)));
            } else need(sp.unit != null, `params.${k}: a unit ("" for a pure number)`);
        });
        Object.values(t.contexts || {}).forEach(c => Object.keys(c.data || {}).forEach(d => syms.add(d)));
        const ids = [];
        (t.chain || []).forEach((s, i) => {
            const where = `chain[${i}] ${s.id}`;
            Object.keys(s).forEach(k => need(['id', 'local', 'formula', 'find', 'unit', 'in', 'signs', 'powers'].includes(k), `${where}: unknown key "${k}"`));
            need(!!s.local !== !!s.formula, `${where}: exactly one of local or formula`);
            if (s.local) need(LOCAL.includes(s.local), `${where}: local must be ${LOCAL.join(', ')}`);
            if (['norm2', 'angle2', 'sqrt'].includes(s.local)) {
                const keys = Object.keys(s.in || {}).sort().join(',');
                need(keys === (s.local === 'sqrt' ? 'q' : 'x,y'), `${where}: named operation inputs`);
                need(!!dimOf(s.unit), `${where}: known output unit`);
                if (s.local === 'angle2') need(s.unit === '°', `${where}: direction is in degrees`);
            }
            if (s.formula) need(!!Q.FORMULAS[s.formula] && !!Q.FORMULAS[s.formula].vars[s.find], `${where}: formula/find`);
            if (s.powers) Object.values(s.powers).forEach(n => need(Number.isInteger(n) && n !== 0 && Math.abs(n) <= 3, `${where}: powers are whole numbers from -3 to 3`));
            Object.values(s.in || {}).forEach(r => need(typeof r === 'string' && (r[0] === '$' ? ids.includes(r.slice(1)) : syms.has(r) || !!Q.qty(r)), `${where}: "${r}" is not an earlier step, a given or a quantity`));
            ids.push(s.id);
        });
        Object.entries(t.steps || {}).forEach(([sid, s]) => (s.parts || []).forEach((pt, i) => {
            const where = `steps.${sid}.parts[${i}]`;
            need(['number', 'choice'].includes(pt.kind), `${where}: number or choice`);
            if (pt.kind === 'number') {
                need(ids.includes(pt.target), `${where}: target is a step of the calculation`);
                need(pt.precision && (pt.precision.exact === true || Number.isInteger(pt.precision.dp)), `${where}: precision`);
                need((pt.hints || []).length && (pt.worked || []).length, `${where}: hints and worked lines`);
                (pt.mistakes || []).forEach(m => Object.keys(m.change || {}).forEach(k => need(k === 'set' || (k === 'value_of' && ids.includes(m.change.value_of)), `${where}: only "set" changes or "value_of" an existing step`)));
                if (pt.tolerance) need(pt.tolerance === 'default' ? !!t.practice_tolerance : !pt.tolerance.percent || (pt.tolerance.percent > 0 && pt.tolerance.percent <= 20), `${where}: tolerance`);
            } else {
                const rule = pt.options && pt.options.some(o => o.change) ? 'change' : pt.correct_if ? 'between' : pt.options && pt.options.some(o => o.correct_if) ? 'option_rules' : 'static';
                if (rule === 'option_rules') need(pt.options.every(o => o.correct_if && o.value && Array.isArray(o.correct_if.between)), `${where}: every option needs value and correct_if.between`);
                if (rule === 'static') need(pt.options.filter(o => o.correct).length === (pt.multi ? pt.options.filter(o => o.correct).length || -1 : 1), `${where}: static options need exactly one correct`);
                if (rule === 'change') need(ids.includes(pt.of) && pt.options.every(o => o.change && o.say !== undefined), `${where}: rule options need "of" (a step) and a change and feedback each`);
                if (rule === 'between') need(pt.options.every(o => o.value) && Array.isArray(pt.correct_if.between), `${where}: correct_if.between and option values`);
                (pt.options || []).forEach(o => need(!('correct' in o) || rule === 'static', `${where}: option ${o.id} must not set "correct" by hand in a rule-checked part`));
            }
        }));
        Object.entries(t.variants || {}).forEach(([vid, v]) => {
            if (v.type === 'spot_error') {
                need(t.variants[v.source] && !t.variants[v.source].type, `variants.${vid}: source must be an ordinary variant`);
                need(Array.isArray(v.faults) && v.faults.length >= 2 && v.faults.every(f => f.part && f.mistake && f.student_line), `variants.${vid}: at least two faults, each with part, mistake and student_line`);
                need(['foundational', 'intermediate', 'advanced'].includes(v.level) && v.level_why && v.ask, `variants.${vid}: level, level_why and ask`);
                return;
            }
            (v.steps || []).forEach(sid => need(!!t.steps[sid], `variants.${vid}: no step ${sid}`));
            need(['foundational', 'intermediate', 'advanced'].includes(v.level) && v.level_why, `variants.${vid}: level and level_why`);
            need(v.target, `variants.${vid}: target`);
            if (v.answer_format) need(['mcq', 'matching'].includes(v.answer_format), `variants.${vid}: supported answer format`);
            if (v.reflection) need(typeof v.reflection.prompt === 'string' && Array.isArray(v.reflection.points) && v.reflection.points.length > 0 && v.reflection.points.every(p => typeof p === 'string'), `variants.${vid}: reflection prompt and key points`);
            Object.entries(v.limits || {}).forEach(([k, l]) => need(Array.isArray(l.range) && ['physical', 'context', 'teaching'].includes(l.kind) && l.why, `variants.${vid}.limits.${k}: range, kind and why`));
        });
        Object.entries(t.contexts || {}).forEach(([cid, c]) => {
            [c.stem, ...Object.values(c.stems || {})].filter(Boolean).forEach(st => (c.stem_assumptions || []).forEach(a => need(st.toLowerCase().includes(a.toLowerCase()), `contexts.${cid}: every stem must state "${a}"`)));
            Object.entries(c.limits || {}).forEach(([k, l]) => need(Array.isArray(l.range) && ['physical', 'context', 'teaching'].includes(l.kind) && l.why, `contexts.${cid}.limits.${k}: range, kind (physical | context | teaching) and why`));
        });
        need(Object.keys(t.contexts || {}).length >= 2, 'at least two contexts (a fresh question changes the setting)');
        if (t.figure) need(BUILDERS.includes(t.figure.builder), `figure.builder must be one of ${BUILDERS.join(', ')}`);
        if (t.figure && t.figure.only_variants) need(t.figure.only_variants.every(v => !!t.variants[v]), 'figure.only_variants must exist');
        return e;
    }

    /* ======================= generation ======================= */
    const hashText = x => [...String(x)].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) >>> 0, 7);
    function sampleParams(t, cid, seed, variant, own) {
        // with seed_per_variant (from the v2 templates on), each variant draws its own situations for the same seed;
        // "variant_context" (Stage 2 families) also separates contexts and a spot_error variant from its source variant
        const key = t.seed_per_variant === 'variant_context' ? `${own || variant}|${cid}` : variant;
        const r = rng(seed * 7919 + 101 + (t.seed_per_variant ? hashText(key) % 100003 : 0)), c = t.contexts[cid], vp = ((t.variants[variant] || {}).params) || {};
        for (let tries = 0; tries < 60; tries++) {
            const out = {};
            Object.entries(t.params).forEach(([k, base]) => {
                const sp = { ...base, ...((c.params || {})[k] || {}) }, va = (vp[k] || {}).allow;
                if (sp.type === 'choose') {   // the context's allowed options, narrowed further by the variant's
                    const opts = sp.options.filter(o => (!sp.allow || sp.allow.includes(o.id)) && (!va || va.includes(o.id)));
                    out[k] = pick(r, opts).id; return;
                }
                const n = sp.values ? pick(r, sp.values) : sp.min + sp.step * Math.floor(r() * (Math.floor((sp.max - sp.min) / sp.step + 1e-9) + 1));
                out[k] = sp.unit ? `${round(n, 6)} ${sp.unit}` : String(round(n, 6));
            });
            if (constraintsOk(t, out) && constraintsOk({ constraints: (t.variants[variant] || {}).constraints || [] }, out)) return out;
        }
        return null;
    }
    function constraintsOk(t, params) {
        const v = k => (params[k] != null && Q.qty(params[k]) ? qv(params[k]) : null);
        return (t.constraints || []).every(c => {
            if (c.lt) return v(c.lt[0]) < v(c.lt[1]);
            if (c.le) return v(c.le[0]) <= v(c.le[1]);
            if (c.ne) return v(c.ne[0]) !== v(c.ne[1]);
            if (c.nonzero) return c.nonzero.every(k => v(k) !== 0);
            return false;
        });
    }
    function buildData(t, cid, params) {
        const c = t.contexts[cid], data = [], byS = {};
        const add = (sym, value, extra = {}) => { data.push({ sym, value, ...extra }); byS[sym] = value; };
        Object.entries(t.params).forEach(([k, sp]) => { if (sp.type !== 'choose') add(k, params[k], { tex: sp.tex, name: sp.name }); });
        Object.entries(c.data || {}).forEach(([k, v]) => add(k, v, { context: true }));
        Object.entries(t.params).forEach(([k, sp]) => {
            if (sp.type !== 'choose') return;
            const o = sp.options.find(x => x.id === params[k]);
            Object.entries(o.data || {}).forEach(([d, v]) => add(d, typeof v === 'string' && v[0] === '@' ? byS[v.slice(1)] : v, { from: k }));
        });
        return data;
    }
    function neededChain(t, partsList, extraTargets, texts) {
        const want = new Set(extraTargets || []);
        // every calculated value a hint, worked line or answer line names ({{id}}) must be calculated too
        const ids = new Set(t.chain.map(c => c.id));
        (JSON.stringify(partsList) + JSON.stringify(texts || [])).replace(/\{\{(\w+)(?::\d)?\}\}/g, (all, k) => { if (ids.has(k)) want.add(k); return all; });
        const refOf = v => (typeof v === 'string' && v[0] === '$' ? v.slice(1) : v && v.rounded ? v.rounded.of : null);
        partsList.forEach(p => {
            if (p.target) want.add(p.target);
            if (p.of) want.add(p.of);
            if (p.correct_if) p.correct_if.between.forEach(x => { const r = refOf(x); if (r) want.add(r); });
            (p.options || []).forEach(o => {
                const r = refOf(o.value); if (r) want.add(r);
                Object.keys((o.change || {}).set || {}).forEach(k => want.add(k.split('.')[0]));
                ((o.correct_if || {}).between || []).forEach(b => { const rb = refOf(b); if (rb) want.add(rb); });
            });
            [...(p.mistakes || []), ...(p.accept || [])].forEach(m => {
                if (m.change.value_of) want.add(m.change.value_of);
                Object.entries(m.change.set || {}).forEach(([k, v]) => { want.add(k.split('.')[0]); const r = refOf(v); if (r) want.add(r); });
            });
        });
        const by = Object.fromEntries(t.chain.map(s => [s.id, s]));
        const visit = id => { if (!by[id]) return; Object.values(by[id].in).forEach(r => { if (r[0] === '$' && !want.has(r.slice(1))) { want.add(r.slice(1)); visit(r.slice(1)); } }); };
        [...want].forEach(visit);
        return t.chain.filter(s => want.has(s.id));
    }
    function resolveTolerance(t, p) {
        const tl = p.tolerance;
        if (!tl || tl.off) return null;
        const T = t.practice_tolerance || {}, o = tl === 'default' ? {} : tl;
        return { percent: o.percent != null ? o.percent : T.percent, modes: o.modes || T.modes || ['guided'] };
    }
    // a set value: a reference, a given, a quantity, or {rounded: {of, dp, unit}} / {times: {param, by, unit}} / {as_unit: {param, unit}}
    function literal(val, base, params) {
        if (typeof val === 'string') return val;
        if (val.rounded) return `${round(Q.val(base[val.rounded.of].v), val.rounded.dp)} ${val.rounded.unit}`;
        if (val.times) return `${round(qv(params[val.times.param]) * Number(val.times.by), 6)} ${val.times.unit}`;
        if (val.as_unit) return `${qv(params[val.as_unit.param])} ${val.as_unit.unit}`;
        throw new Error('unknown value operation');
    }
    const lit = (change, base, params) => (change && change.value_of ? { value_of: change.value_of }
        : { set: Object.fromEntries(Object.entries((change || {}).set || {}).map(([k, x]) => [k, literal(x, base, params)])) });
    const valueUnder = (plan, change, target) => (change.value_of ? Q.val(G.runChain(plan, null)[change.value_of].v) : Q.val(G.runChain(plan, change)[target].v));

    /* error analysis ("spot the error"): a variant {type: "spot_error", source, faults: [{part, mistake, student_line}]}
       shows a worked solution of the source variant in which ONE line uses a named mistake (the student's own wrong
       line, as authored); lines before it are right, lines after it are worked correctly FROM the wrong value. The
       student finds the first wrong line, corrects that value, then gives the right final answer. */
    function generateSpotError(t, variant, cid, seed, params) {
        const v = t.variants[variant], src = generate(t, v.source, cid, seed, params);
        const nums = src.steps.flatMap(s => s.parts.filter(p => p.kind === 'number'));
        const usable = v.faults.filter(f => { const p = nums.find(x => x.id === f.part); return p && p.mistakes.some(m => m.id === f.mistake); });
        const fault = usable[Math.floor(rng(seed * 13 + 7)() * usable.length)];
        const fi = nums.findIndex(x => x.id === fault.part), fp = nums[fi], fm = fp.mistakes.find(m => m.id === fault.mistake);
        const base = src.values;
        let wrong;
        if (fm.change.value_of) { wrong = { ...base, [fp.target]: base[fm.change.value_of] }; }
        else { const out = G.runChain(src, fm.change); wrong = { ...base }; Object.entries(out).forEach(([k, q]) => { wrong[k] = Q.val(q.v); }); }
        const map = wordsMap(t, cid, params, src.data);
        const raw = id => { const [sid] = id.split('.'); return t.steps[sid].parts.find(p => p.kind === 'number' && `${sid}.${p.target}` === id).worked[0]; };
        const lines = nums.map((p, k) => words(fillNums(k === fi ? fault.student_line : raw(p.id), k < fi ? base : wrong), map));
        const lineOpts = lines.map((l, k) => ({ id: `L${k + 1}`, text: `Line ${k + 1}`, correct: k === fi,
            say: k === fi ? null : k < fi ? `Line ${k + 1} is right.` : `Line ${k + 1} follows correctly from the line before it; any error in it was carried forward from earlier.` }));
        const last = nums[nums.length - 1];
        const steps = [
            { id: 'which', label: 'Find the error', title: words(v.which_title || 'Which line has the first mistake?', map), intro: words(v.which_intro || '', map), final: false,
              parts: [{ kind: 'choice', id: 'which_line', prompt: words(v.which_title || 'Which line has the first mistake?', map), multi: false, hints: (v.which_hints || []).map(h => words(h, map)), worked: [`The first wrong line is line ${fi + 1}.`], options: lineOpts, rule: 'static' }] },
            { id: 'fix', label: 'Correct it', title: words(v.fix_title || 'Correct that line', map), intro: '', final: false,
              parts: [{ ...fp, id: `fix.${fp.target}`, hints: (v.fix_hints || []).map(h => words(h, map)), worked: [words(fillNums(raw(fp.id), base), map)],
                mistakes: [{ id: 'copied', change: fm.change, value: fm.value, say: words(v.copied_say || 'This is the value in the student\'s line, which has the mistake.', map) }], accept: [] }] }
        ];
        // the final step only when the fault reaches the final answer (independent axes: an x error leaves y unchanged)
        if (last !== fp && !same(wrong[last.target], base[last.target])) steps.push({ id: 'final', label: 'Final answer', title: words(v.final_title || 'The correct final answer', map), intro: '', final: true,
            parts: [{ ...last, id: `final.${last.target}`, mistakes: [{ id: 'student_final', change: fm.change, value: wrong[last.target], say: words(v.student_final_say || 'This is the student\'s final answer, which carries the mistake forward.', map) }] }] });
        else steps[1].final = true;
        steps.forEach(s => s.parts.forEach(p => { if (p.kind === 'number') delete p.dropped_mistakes; }));
        const finalPart = steps[steps.length - 1].parts[0], dp = finalPart.precision.dp, show = x => (dp != null ? disp(x, dp) : String(round(x, 6)));
        const inst = { ...src, id: `${t.id}@${t.version}:${variant}:${cid}:s${seed}`, variant, title: `${t.title}: ${v.label.toLowerCase()}`,
            subtopic_id: v.subtopic_id, level: v.level, level_why: v.level_why, steps,
            question: { stem: src.question.stem, ask: words(v.ask, map) },
            worklines: lines, fault: { part: fp.id, mistake: fm.id, line: fi + 1 },
            check_parts: ['which_line', finalPart.id], alternatives: [] };
        inst.question.text = `${inst.question.stem} ${inst.question.ask}`;
        inst.answer = { ...src.answer, target: finalPart.target, value: base[finalPart.target], display: show(base[finalPart.target]) };
        inst.wrong_answers = finalPart.mistakes.map(m => ({ id: m.id, value: m.value, display: show(m.value), say: m.say }));
        inst.distractors = inst.wrong_answers.map(w => w.id);
        inst.accepted_alternatives = (finalPart.accept || []).map(a => ({ id: a.id, value: a.value, display: show(a.value), say: a.say }));
        inst.review = { summary: words(fillNums(v.review || '', base), map), worked: nums.map(p => words(fillNums(raw(p.id), base), map)),
            // (wording kept exactly as in the committed UCM-NUM pools when the last line is the answer being checked)
            answer_line: finalPart.target === last.target ? `Line ${fi + 1} has the first mistake; the correct final answer is $${src.answer.tex}$`
                : `Line ${fi + 1} has the first mistake; the correct value is $${(t.quantities[finalPart.target] || { tex: finalPart.target }).tex} = ${show(base[finalPart.target])}${finalPart.unit ? `\\ ${unitTex(finalPart.unit)}` : ''}$` };
        delete inst.label; inst.label = `${src.label} · spot the error`;
        return inst;
    }
    function wordsMap(t, cid, params, data) {
        const c = t.contexts[cid], map = { object: c.object || '', dp_words: (t.precision || {}).words || '', ...(c.words || {}) };
        data.forEach(d => {
            const q = Q.qty(d.value); if (!q) return;
            const n = String(round(Q.val(q.v), 6)), tx = q.unit === '°' ? `${n}^\\circ` : q.unit ? `${n}\\ ${unitTex(q.unit)}` : n;
            map[d.sym] = q.unit ? `$${tx}$` : n; map[`${d.sym}:num`] = n; map[`${d.sym}:tex`] = tx; map[`${d.sym}:unit`] = q.unit ? unitTex(q.unit) : '';
        });
        Object.entries(t.params).forEach(([k, sp]) => { if (sp.type !== 'choose') return; const o = sp.options.find(x => x.id === params[k]); Object.entries(o).forEach(([f, val]) => { if (typeof val === 'string') map[`${k}.${f}`] = val; }); });
        return map;
    }

    function generate(t, variant, cid, seed, fixed) {
        const params = fixed || sampleParams(t, cid, seed, (t.variants[variant] || {}).source || variant, variant);
        if (t.variants[variant].type === 'spot_error') return generateSpotError(t, variant, cid, seed, params);
        if (!params) throw new Error(`${t.id}: no parameters satisfy the constraints (context ${cid})`);
        const v = t.variants[variant], c = t.contexts[cid];
        const data = buildData(t, cid, params);
        // a unit written "@A" is the unit of parameter A in this context (metres for a hiker, m/s for a drone)
        const U = u => (typeof u === 'string' && u[0] === '@' ? Q.qty(params[u.slice(1)]).unit : u);
        // a step or mistake that applies only for some parameter values: {param, is} / {param, not} / {param, unit}
        const when = w => !w || !w.param || (w.is != null ? params[w.param] === w.is : w.not != null ? params[w.param] !== w.not
            : w.unit != null ? (Q.qty(params[w.param] || '') || {}).unit === w.unit : true);
        const stepIds = v.steps.filter(sid => when(t.steps[sid].when));
        const rawParts = stepIds.flatMap(sid => t.steps[sid].parts);
        const altTargets = ((t.alternatives || {})[variant] || []).map(a => a.target);
        const texts = [v.answer_line, v.ask, (c.stems || {})[variant] || c.stem, ((t.alternatives || {})[variant] || []).map(a => a.worked), t.steps && stepIds.map(sid => t.steps[sid].intro)];
        const chain = neededChain(t, rawParts, [v.target, ...altTargets, ...((t.figure && t.figure.needs) || [])], texts).map(st => ({ ...st, unit: U(st.unit) }));
        const plan = { data, chain };
        const base = G.runChain(plan, null);
        // the words a template may use: numbers with units, bare numbers, chosen options' fields
        const map = { object: c.object || '', dp_words: (t.precision || {}).words || '', ...(c.words || {}) };
        data.forEach(d => {
            const q = Q.qty(d.value); if (!q) return;
            const n = String(round(Q.val(q.v), 6));
            const tx = q.unit === '°' ? `${n}^\\circ` : q.unit ? `${n}\\ ${unitTex(q.unit)}` : n;   // 60° as 60^\circ
            map[d.sym] = q.unit ? `$${tx}$` : n; map[`${d.sym}:num`] = n; map[`${d.sym}:tex`] = tx;
            map[`${d.sym}:unit`] = q.unit ? unitTex(q.unit) : '';
        });
        Object.entries(t.params).forEach(([k, sp]) => {
            if (sp.type !== 'choose') return;
            const o = sp.options.find(x => x.id === params[k]);
            Object.entries(o).forEach(([f, val]) => { if (typeof val === 'string') map[`${k}.${f}`] = val; });
        });
        const W = s => words(s, map);
        const steps = stepIds.map(sid => {
            const s = t.steps[sid];
            return { id: sid, label: s.label, title: W(s.title), intro: W(s.intro || ''), final: sid === stepIds[stepIds.length - 1],
                parts: s.parts.map(p => {
                    if (p.kind === 'choice') {
                        const part = { kind: 'choice', id: p.id, prompt: W(p.prompt), multi: !!p.multi, hints: (p.hints || []).map(W), worked: (p.worked || []).map(W) };
                        part.options = p.options.map(o => {
                            const opt = { id: o.id, say: o.say == null ? null : W(o.say) };
                            if (o.tex) opt.tex = W(o.tex);
                            if (o.text) opt.text = W(o.text);
                            if (o.change) opt.change = lit(o.change, base, params);
                            if (o.value) opt.value_ref = o.value;
                            if (o.correct_if) opt.correct_if = o.correct_if;
                            if (o.slip) opt.slip = o.slip;
                            if ('correct' in o) opt.correct = !!o.correct;
                            return opt;
                        });
                        if (p.of) part.of = p.of;
                        if (p.correct_if) part.correct_if = p.correct_if;
                        if (p.show) part.show = p.show;
                        if (p.unit) part.unit = U(p.unit);
                        if (p.feedback_by_diff) part.feedback_by_diff = Object.fromEntries(Object.entries(p.feedback_by_diff).map(([k, x]) => [k, W(x)]));
                        return part;
                    }
                    const part = { kind: 'number', id: `${sid}.${p.target}`, target: p.target, unit: U(p.unit), answer_tex: p.answer_tex, precision: p.precision,
                        hints: p.hints, worked: p.worked, signed: !!p.signed,
                        mistakes: (p.mistakes || []).filter(m => when(m.when)).map(m => ({ id: m.id, say: m.say, change: lit(m.change, base, params) })),
                        accept: (p.accept || []).map(m => ({ id: m.id, say: m.say, change: lit(m.change, base, params) })) };
                    if (p.sign_say) part.sign_say = p.sign_say;
                    const tol = resolveTolerance(t, p);
                    if (tol) part.tolerance = tol;
                    return part;
                }) };
        });
        const inst = {
            schema: 'qx-qb-instance/v2', id: `${t.id}@${t.version}:${variant}:${cid}:s${seed}`, template_id: t.id, template_version: t.version,
            status: t.status === 'approved' ? 'approved' : 'in_review', kind: 'numerical', fresh_rule: 'other_context', variant, context: cid, seed, params, engine: ENGINE,
            skill_key: t.skill.key, subtopic_id: v.subtopic_id, level: v.level, level_why: v.level_why,
            title: `${t.title}: ${v.label.toLowerCase()}`, context_label: c.label, data, chain, steps
        };
        const C = G.compute(inst);
        const ctx = { ...C.ctx };
        // choice options: truth from the calculation
        steps.forEach(s => s.parts.forEach(p => {
            if (p.kind !== 'choice') return;
            p.rule = p.options.some(o => o.change) ? 'change' : p.options.some(o => o.correct_if) ? 'option_rules' : p.correct_if ? 'between' : 'static';
            if (p.options.some(o => o.change)) {
                const want = ctx[p.of];
                p.options.forEach(o => { o.value = Q.val(G.runChain(inst, o.change)[p.of].v); o.correct = same(o.value, want); });
                // feedback for a wrong option by what it changes compared with the right one (e.g. ratio, sign, both)
                const right = p.options.find(o => o.correct);
                if (right && p.feedback_by_diff) p.options.forEach(o => {
                    if (o.correct) return;
                    const diff = Object.keys(o.change.set).filter(k => o.change.set[k] !== right.change.set[k]).map(k => k.split('.')[1]).sort().join('+');
                    o.say = p.feedback_by_diff[diff] || p.feedback_by_diff.any || o.say;
                });
                delete p.feedback_by_diff;
            } else if (p.options.some(o => o.correct_if)) {   // each option carries its own rule on a calculated value
                const ref = x => (x[0] === '$' ? ctx[x.slice(1)] : qv(x));
                p.options.forEach(o => {
                    const val = ref(o.value_ref), [lo, hi] = o.correct_if.between.map(b => (b === 'inf' ? Infinity : ref(b)));
                    o.value = val; o.correct = val >= lo - 1e-9 && val <= hi + 1e-9;
                    if (o.say) o.say = fillNums(o.say, ctx);
                    delete o.correct_if;
                });
            } else if (p.correct_if) {
                const ref = x => (x[0] === '$' ? ctx[x.slice(1)] : qv(x));
                const [lo, hi] = p.correct_if.between.map(ref);
                p.options.forEach(o => {
                    o.value = ref(o.value_ref);
                    o.correct = o.value >= lo - 1e-9 && o.value <= hi + 1e-9;
                    const u = p.unit || '';
                    o.tex = `$${num(o.value)}${u ? `\\ ${unitTex(u)}` : ''}$`;
                    if (o.say) o.say = fillNums(o.say, { ...ctx, lo, hi });
                });
            }
            p.options.forEach(o => { delete o.value_ref; });
            // a seeded subset of the candidates (some right, some wrong), so the options are not the same set every time
            if (p.show && p.options.length > p.show) {
                const r2 = rng(seed * 53 + p.id.length * 13 + 1), pool = shuffle(r2, p.options);
                const right = pool.filter(o => o.correct), wrong = pool.filter(o => !o.correct);
                const pickR = Math.max(1, Math.min(right.length, p.show - 1 - Math.floor(r2() * Math.max(1, Math.min(right.length, p.show - 1)))));
                p.options = [...right.slice(0, pickR), ...wrong.slice(0, p.show - pickR)];
                if (p.options.length < p.show) p.options.push(...right.slice(pickR, pickR + p.show - p.options.length));
            }
            delete p.show;
            // shown in a seeded shuffled order, so the right option is not always in the same place
            if (!p.keep_order) p.options = shuffle(rng(seed * 31 + p.id.length * 7 + p.id.charCodeAt(0)), p.options);
            if (p.options.some(o => o.say)) p.options.forEach(o => { if (o.correct) o.say = null; });
        }));
        // number parts: their values, their slips' values; a "mistake" that gives the right value here is dropped
        steps.forEach(s => s.parts.forEach(p => {
            if (p.kind !== 'number') return;
            // numbers first ({{id}}), then words ({name}): the other order would read "{{sx}}" as a word inside braces
            p.hints = p.hints.map(h => W(fillNums(h, ctx))); p.worked = p.worked.map(h => W(fillNums(h, ctx)));
            p.value = ctx[p.target];
            const mv = C.mistakes[p.target] || [];
            p.mistakes.forEach(m => { m.value = valueUnder(inst, m.change, p.target); m.say = W(fillNums(m.say, ctx)); });
            p.dropped_mistakes = p.mistakes.filter(m => same(m.value, p.value)).map(m => m.id);
            p.mistakes = p.mistakes.filter(m => !same(m.value, p.value));
            if (!p.dropped_mistakes.length) delete p.dropped_mistakes;
            p.accept.forEach(a => { a.value = Q.val(G.runChain(inst, a.change)[p.target].v); });
            if (p.sign_say) p.sign_say = W(p.sign_say);
            void mv;
        }));
        if (v.answer_format === 'mcq' || v.answer_format === 'matching') {
            const selected = v.answer_format === 'matching' ? steps.flatMap(s => s.parts.filter(p => p.kind === 'number').map(p => ({s,p})))
                : [{s:steps[steps.length-1],p:steps[steps.length-1].parts.slice(-1)[0]}];
            selected.forEach(({s,p}) => {
                if (p.kind !== 'number') throw new Error(`${t.id}/${variant}: numeric options need a numeric source`);
                const shown = x => disp(x,p.precision.dp == null ? 2 : p.precision.dp);
                const candidates = [{ id:'answer', value:p.value, correct:true, say:null },...p.mistakes.map(m=>({id:m.id,value:m.value,correct:false,say:m.say}))];
                const ordered=v.sample_distractors ? [candidates[0],...shuffle(rng(seed*103+hashText(cid+p.id)),candidates.slice(1))] : candidates;
                const used=new Set(),opts=ordered.filter(o=>{ const k=shown(o.value);if(used.has(k))return false;used.add(k);return true; }).slice(0,4);
                s.parts[s.parts.indexOf(p)]={kind:'choice',id:p.id,target:p.target,prompt:v.sample_distractors && v.answer_format === 'mcq' ? `Choose the value of $${p.answer_tex}$.` : `Match $${p.answer_tex}$ to its value.`,multi:false,rule:'calculated_mcq',
                    options:shuffle(rng(seed*71+hashText(cid+p.id)),opts.map(o=>({...o,tex:`$${shown(o.value)}\\ ${unitTex(p.unit)}$`}))).map((o,k)=>v.sample_distractors ? {...o,id:`value_${k}`} : o),hints:p.hints,worked:p.worked};
            });
            inst.mcq_target=v.target;
        }
        // a variant may need its own stem; {{id}} in a stem may name only a declared given value (given_values)
        const givenCtx = Object.fromEntries((t.given_values || []).filter(k => k in ctx).map(k => [k, ctx[k]]));
        inst.question = { stem: W(fillNums((c.stems || {})[variant] || c.stem, givenCtx)), ask: W(fillNums(v.ask, givenCtx)) };
        inst.question.text = `${inst.question.stem} ${inst.question.ask}`;
        inst.assumptions = t.assumptions;
        if (t.sign_convention) inst.sign_convention = W(t.sign_convention);
        const last = steps[steps.length - 1].parts.slice(-1)[0];
        if (last.kind === 'number') {
            const dp = last.precision.dp, show = x => (dp != null ? disp(x, dp) : String(round(x, 6)));
            const exact = C.base[v.target].v;
            inst.answer = { target: v.target, value: ctx[v.target], exact: exact.n != null ? `${exact.n}/${exact.d}` : String(exact.f), unit: last.unit, dp: dp == null ? null : dp, display: show(ctx[v.target]),
                tex: `${t.quantities[v.target].tex} = ${show(ctx[v.target])}${last.unit ? `\\ ${unitTex(last.unit)}` : ''}` };
            inst.check_parts = v.check_parts ? steps.flatMap(s => s.parts).filter(p => v.check_parts.includes(p.id)).map(p => p.id) : [last.id];
            inst.wrong_answers = last.mistakes.map(m => ({ id: m.id, value: m.value, display: show(m.value), say: m.say }));
            const band = (c.limits || {})[v.target] ? c.limits[v.target].range : [Math.abs(inst.answer.value) / 10, Math.abs(inst.answer.value) * 10];
            inst.distractors = inst.wrong_answers.filter(w => Math.abs(w.value) >= band[0] / 2 && Math.abs(w.value) <= band[1] * 1.5).map(w => w.id);
            inst.accepted_alternatives = last.accept.map(a => ({ id: a.id, value: a.value, display: show(a.value), say: a.say }));
            inst.review = { summary: W((t.review || {})[variant] || ''), worked: steps.flatMap(s => s.parts.filter(p => p.kind === 'number' || ['mcq','matching'].includes(v.answer_format)).flatMap(p => p.worked || [])),
                answer_line: v.answer_line ? W(fillNums(v.answer_line, ctx)) : `$${inst.answer.tex}$${dp != null ? ` (to ${(t.precision || {}).words || `${dp} decimal places`})` : ''}` };
        } else {
            inst.answer = { target: last.id, options: last.options.filter(o => o.correct).map(o => o.id), multi: !!last.multi };
            inst.check_parts = v.check_parts ? steps.flatMap(s => s.parts).filter(p => v.check_parts.includes(p.id)).map(p => p.id) : [last.id];
            inst.review = { summary: W((t.review || {})[variant] || ''), worked: steps.flatMap(s => s.parts.filter(p => p.kind === 'number' || ['mcq','matching'].includes(v.answer_format)).flatMap(p => p.worked || [])),
                // a variant that also asks for a number states it first (e.g. the height at the obstacle, then the decision)
                answer_line: `${v.answer_line ? `${W(fillNums(v.answer_line, ctx))}. ` : ''}Correct: ${last.options.filter(o => o.correct).map(o => o.tex || o.text).join(', ')}` };
        }
        inst.alternatives = ((t.alternatives || {})[variant] || []).map(a => ({ label: a.label, target: a.target, value: ctx[a.target], worked: a.worked.map(x => W(fillNums(x, ctx))) }));
        if (inst.alternatives.length) inst.review.alternatives = inst.alternatives.map(a => ({ label: a.label, worked: a.worked }));
        if (t.figure && (!t.figure.only_variants || t.figure.only_variants.includes(variant))) inst.figure = buildFigure(t.figure, inst, ctx, params, t);
        if (v.reflection) inst.reflection = { prompt: W(v.reflection.prompt), points: v.reflection.points.map(p => W(fillNums(p, ctx))) };
        inst.values = ctx;
        inst.label = W(c.label_line || `${c.label}`);
        return inst;
    }

    /* ======================= figures: builders draw from the instance's own values ======================= */
    function buildFigure(spec, inst, ctx, params, t) {
        if (spec.builder === 'vector_construction') {
            const labels = t.params.labels.options.find(o=>o.id===params.labels), triangle = inst.variant === 'triangle';
            const vec = (name, x, y, from) => ({label:name, magnitude:Math.hypot(x,y), angle:Math.atan2(y,x)*180/Math.PI, from});
            return {type:'vector_construction', mode:inst.variant, components:[ctx.ax,ctx.ay,ctx.bx,ctx.by],
                params:{vectors:[vec('A',ctx.ax,ctx.ay,'origin'),vec('B',ctx.bx,ctx.by,triangle?'tip:A':'origin')],
                    show_resultant:false,parallelogram:!triangle,
                    vertices:[{label:labels.start,x:0,y:0},{label:labels.corner,x:ctx.ax,y:ctx.ay},
                        {label:labels.end,x:ctx.ax+ctx.bx,y:ctx.ay+ctx.by},...(!triangle?[{label:labels.other,x:ctx.bx,y:ctx.by}]:[])]}};
        }
        if (spec.builder === 'velocity_graph') return { type: 'velocity_graph', uy: ctx.uy, T: ctx.T, tTop: ctx.tTop };
        if (spec.builder === 'route_grid') return { type: 'route_grid', points: [[ctx.x0, ctx.y0], [ctx.x0 + ctx.a, ctx.y0], [ctx.x0 + ctx.a, ctx.y0 + ctx.b]], close: inst.variant === 'return_trip' };
        if (spec.builder === 'component_grid') return { type: 'component_grid', x: ctx.ax, y: ctx.ay };
        if (spec.builder === 'vector_heading') {
            // the vector's direction from its signed component factors; the angle mark from the reference axis
            const fx = ctx.sx * ctx.rx, fy = ctx.sy * ctx.ry, deg = (Math.atan2(fy, fx) * 180 / Math.PI + 360) % 360;
            return { type: 'vectors', compass: true, arrows: [{ deg, label: spec.label || 'A' }], arc: { from: ctx.ref_deg, to: deg, label: 'θ' } };
        }
        if (spec.builder === 'two_vectors') {
            const th = ctx.th;   // degrees, the angle between them when tail to tail
            return { type: 'vectors', compass: false, arrows: [{ deg: 0, label: spec.labels[0] }, { deg: th, label: spec.labels[1] }], arc: { from: 0, to: th, label: 'θ' } };
        }
        if (spec.builder === 'river') {
            // the heading is drawn only when the question gives it (straight across); where choosing it is the task, it is not
            return { type: 'river', heading_deg: inst.variant === 'cross_drift' ? 90 : null, flow: 'right' };
        }
        return null;
    }
    const R2 = (x, y) => [x.toFixed(1), y.toFixed(1)].join(',');
    function renderVectors(fig, label) {
        const W = 300, H = 250, cx = 150, cy = 122, L = 85, L2 = (s => s.replace(/[&<>"]/g, ''))(String(label || ''));
        const pt = (deg, r) => [cx + r * Math.cos(deg * Math.PI / 180), cy - r * Math.sin(deg * Math.PI / 180)];
        let out = `<svg class="qb-fig" viewBox="0 0 ${W} ${H}" role="img" aria-label="${L2}" xmlns="http://www.w3.org/2000/svg">`;
        if (fig.compass) {
            out += `<line class="qb-ground" x1="${cx - 110}" y1="${cy}" x2="${cx + 110}" y2="${cy}"/><line class="qb-ground" x1="${cx}" y1="${cy - 105}" x2="${cx}" y2="${cy + 105}"/>`
                + [['E', cx + 118, cy + 4], ['W', cx - 128, cy + 4], ['N', cx - 4, cy - 108], ['S', cx - 4, cy + 117]].map(([t, x, y]) => `<text class="qb-small" x="${x}" y="${y}">${t}</text>`).join('');
        }
        fig.arrows.forEach(a => {
            const tip = pt(a.deg, L), d = [Math.cos(a.deg * Math.PI / 180), -Math.sin(a.deg * Math.PI / 180)];
            const lab = pt(a.deg, L + 14);
            out += `<line class="qb-u" x1="${cx}" y1="${cy}" x2="${tip[0].toFixed(1)}" y2="${tip[1].toFixed(1)}"/>` + QX.arrowHead(tip, d, 8).replace('qb-arrow', 'qb-uhead')
                + `<text class="qb-ulabel" x="${lab[0].toFixed(1)}" y="${(lab[1] + 5).toFixed(1)}" text-anchor="middle">${a.label}</text>`;
        });
        if (fig.arc) {
            let a0 = fig.arc.from, a1 = fig.arc.to, span = ((a1 - a0) % 360 + 360) % 360;
            if (span > 180) { [a0, a1] = [a1, a0]; span = 360 - span; }
            const r = 32, s0 = pt(a0, r), s1 = pt(a0 + span, r), mid = pt(a0 + span / 2, r + 12);
            out += `<path class="qb-arc" d="M${R2(...s0)} A${r},${r} 0 0 0 ${R2(...s1)}"/><text class="qb-small" x="${mid[0].toFixed(1)}" y="${(mid[1] + 4).toFixed(1)}" text-anchor="middle">${fig.arc.label}</text>`;
        }
        return out + '</svg>';
    }
    function renderRiver(fig, label) {
        const L2 = String(label || '').replace(/[&<>"]/g, '');
        const W = 300, H = 200, top = 40, bot = 160, x0 = 90, hd = fig.heading_deg == null ? 90 : fig.heading_deg;
        const tip = [x0 + 80 * Math.cos(hd * Math.PI / 180), bot - 80 * Math.sin(hd * Math.PI / 180)];
        return `<svg class="qb-fig" viewBox="0 0 ${W} ${H}" role="img" aria-label="${L2}" xmlns="http://www.w3.org/2000/svg">`
            + `<line class="qb-ground" x1="10" y1="${top}" x2="${W - 10}" y2="${top}"/><line class="qb-ground" x1="10" y1="${bot}" x2="${W - 10}" y2="${bot}"/>`
            + `<text class="qb-small" x="12" y="${top + 16}">far bank</text><text class="qb-small" x="12" y="${bot + 16}">near bank (start)</text>`
            + [70, 100, 130].map(y => `<line class="qb-path" x1="170" y1="${y}" x2="250" y2="${y}"/>` + QX.arrowHead([254, y], [1, 0], 6)).join('')
            + `<text class="qb-small" x="185" y="${top + 18}">river flows →</text>`
            + (fig.heading_deg == null ? `<circle class="qb-p" cx="${x0}" cy="${bot}" r="5"/><text class="qb-small" x="${x0 + 8}" y="${bot - 6}">start</text><circle class="qb-centre" cx="${x0}" cy="${top}" r="4"/><text class="qb-small" x="${x0 + 8}" y="${top - 6}">directly opposite</text></svg>`
                : `<line class="qb-u" x1="${x0}" y1="${bot}" x2="${tip[0].toFixed(1)}" y2="${tip[1].toFixed(1)}"/>` + QX.arrowHead(tip, [Math.cos(fig.heading_deg * Math.PI / 180), -Math.sin(fig.heading_deg * Math.PI / 180)], 8).replace('qb-arrow', 'qb-uhead')
                + `<text class="qb-ulabel" x="${(tip[0] - 14).toFixed(1)}" y="${(tip[1] - 2).toFixed(1)}">heading</text></svg>`);
    }
    QX.registerFigure('vectors', { render: renderVectors });
    QX.registerFigure('river', { render: renderRiver });

    const svgEsc = s => String(s).replace(/[&<>"']/g, c => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[c]));
    function renderCoordinateFigure(fig, label) {
        const pts = fig.type === 'component_grid' ? [[0, 0], [fig.x, fig.y]] : fig.points;
        const xmin = Math.min(0, ...pts.map(p => p[0])), xmax = Math.max(1, ...pts.map(p => p[0]));
        const ymin = Math.min(0, ...pts.map(p => p[1])), ymax = Math.max(1, ...pts.map(p => p[1]));
        const scale = Math.min(220 / Math.max(1, xmax - xmin), 140 / Math.max(1, ymax - ymin));
        const xy = p => [45 + (p[0] - xmin) * scale, 175 - (p[1] - ymin) * scale];
        const start = xy([0,0]), tick = p => xy(p).map(x => x.toFixed(2)).join(',');
        const title = fig.type === 'component_grid' ? 'Vector endpoint coordinates in metres' : 'Route coordinates in metres';
        const path = fig.close ? [...pts, ...pts.slice(0,-1).reverse()] : pts;
        return `<svg class="qb-fig" viewBox="0 0 340 230" role="img" aria-label="${svgEsc(label || title)}" xmlns="http://www.w3.org/2000/svg"><title>${svgEsc(title)}</title>`
            + `<line class="qb-ground" x1="25" y1="${start[1]}" x2="315" y2="${start[1]}"/><line class="qb-ground" x1="${start[0]}" y1="20" x2="${start[0]}" y2="195"/>`
            + `<text class="qb-small" x="313" y="${start[1]-8}">x (m)</text><text class="qb-small" x="${start[0]+6}" y="20">y (m)</text>`
            + `<polyline class="qb-path" points="${path.map(tick).join(' ')}" fill="none"/>`
            + pts.map((p,k) => { const [x,y] = xy(p), left = x > 170; return `<circle class="qb-p" cx="${x}" cy="${y}" r="4"/><text class="qb-small" x="${x+(left ? -6 : 6)}" y="${y+16}" text-anchor="${left ? 'end' : 'start'}">${svgEsc(fig.type === 'component_grid' && k === 1 ? 'A' : ['Start','Turn','End'][k])}: (${p.join(', ')})</text>`; }).join('')
            + (fig.type === 'component_grid' ? QX.arrowHead(xy(pts[1]), [fig.x, -fig.y], 7) : '') + '</svg>';
    }
    function renderVelocityGraph(fig, label) {
        const x0=45,y0=112,sx=235/(fig.T*1.2),sy=70/fig.uy;
        const x = t => x0+t*sx, y = v => y0-v*sy;
        return `<svg class="qb-fig" viewBox="0 0 340 220" role="img" aria-label="${svgEsc(label || 'Vertical velocity versus time graph')}" xmlns="http://www.w3.org/2000/svg"><title>Vertical velocity versus time; read values from the axes</title>`
            + `<line class="qb-ground" x1="30" y1="${y0}" x2="315" y2="${y0}"/><line class="qb-ground" x1="${x0}" y1="15" x2="${x0}" y2="205"/>`
            + `<line class="qb-path" x1="${x0}" y1="${y(fig.uy)}" x2="${x(fig.T*1.15)}" y2="${y(-fig.uy*1.3)}"/>`
            + `<text class="qb-small" x="${x0-8}" y="${y0+16}">0</text><text class="qb-small" x="10" y="${y(fig.uy)}">${fig.uy}</text><text class="qb-small" x="${x(fig.tTop)}" y="${y0+20}" text-anchor="middle">${num(fig.tTop)}</text>`
            + `<line class="qb-ground" x1="${x(fig.tTop)}" y1="${y0-4}" x2="${x(fig.tTop)}" y2="${y0+4}"/><text class="qb-small" x="286" y="${y0-9}">t (s)</text><text class="qb-small" x="52" y="18">v_y (m/s)</text></svg>`;
    }
    QX.registerFigure('component_grid', { render: renderCoordinateFigure });
    QX.registerFigure('route_grid', { render: renderCoordinateFigure });
    QX.registerFigure('velocity_graph', { render: renderVelocityGraph });
    QX.registerFigure('vector_construction', { render: (fig,label) => {
        const library = root.QXFigures || (typeof require === 'function' ? require('./figures.js') : null);
        if (!library) throw new Error('The vector figure library is not loaded');
        return library.render('vectors',fig.params,{id:'qb-vector-construction',label});
    }});

    /* ======================= checks ======================= */
    function check(t, inst) {
        const out = [], ok = (id, pass, detail) => out.push({ id, ok: !!pass, detail: detail || '' });
        if (inst.figure && inst.figure.type === 'vector_construction') {
            const f=inst.figure, a=f.params.vectors[0], b=f.params.vectors[1], c=f.components;
            const component=(v,k)=>v.magnitude*(k===0?Math.cos:Math.sin)(v.angle*Math.PI/180);
            ok('construction_vectors', c.every((x,k)=>Math.abs(x-component(k<2?a:b,k%2))<1e-8), 'Arrow lengths/directions equal the stated components');
            const end=f.params.vertices[2];
            ok('construction_endpoint',Math.abs(end.x-c[0]-c[2])<1e-8 && Math.abs(end.y-c[1]-c[3])<1e-8,'Endpoint is the vector sum');
            ok('construction_answer_hidden',f.params.show_resultant===false && b.from===(f.mode==='triangle'?'tip:A':'origin'),'Correct translated construction; no resultant arrow');
        }
        const v0 = t.variants[inst.variant], v = v0.type === 'spot_error' ? t.variants[v0.source] : v0, c = t.contexts[inst.context], x = inst.values;
        const C = G.compute(inst);
        const tgt = inst.fault ? inst.answer.target : v.target;
        if (inst.answer.value != null) ok('engine_answer', same(C.ctx[tgt], inst.answer.value), `${tgt} = ${inst.answer.value}`);
        // dimensions (product powers included)
        const dataDim = Object.fromEntries(inst.data.map(d => { const q = Q.qty(d.value); return [d.sym, q ? Q.UNITS[q.unit].dim : null]; }));
        const stepDim = {}, dimErr = [];
        inst.chain.forEach(s => {
            const inDim = r => (r[0] === '$' ? stepDim[r.slice(1)] : dataDim[r] || Q.UNITS[Q.qty(r).unit].dim);
            let got;
            if (s.local === 'product') got = Object.entries(s.in).map(([k, r]) => inDim(r).map(n => n * ((s.powers || {})[k] == null ? 1 : s.powers[k]))).reduce((a, b) => a.map((n, i) => n + b[i]));
            else if (s.local === 'sqrt') got = inDim(s.in.q).map(n => n / 2);
            else if (['sum', 'convert', 'norm2', 'angle2'].includes(s.local)) { const ds = Object.values(s.in).map(inDim); got = ds.every(d => sameDims(d, ds[0])) ? (s.local === 'angle2' ? dimOf('°') : ds[0]) : null; }
            else { const F = Q.FORMULAS[s.formula]; got = F.vars[s.find][1]; Object.entries(s.in).forEach(([k, r]) => { if (!sameDims(inDim(r), F.vars[k][1])) dimErr.push(`${s.id}.${k}`); }); }
            if (!sameDims(got, dimOf(s.unit))) dimErr.push(s.id);
            stepDim[s.id] = dimOf(s.unit);
        });
        ok('dimensions', !dimErr.length, dimErr.length ? `wrong: ${dimErr.join(', ')}` : 'every step');
        // signs declared by the template: a number, or a data symbol whose sign the value must carry
        const sr = t.sign_rules || {}, bad = Object.entries(sr).filter(([k, s]) => k in x && Math.sign(x[k]) !== Math.sign(typeof s === 'number' ? s : x[s])).map(([k]) => k);
        ok('signs', !bad.length, bad.length ? `wrong sign: ${bad.join(', ')}` : Object.keys(sr).join(', ') || 'none declared');
        // limits, by kind
        Object.entries({ ...(c.limits || {}), ...(v0.limits || {}) }).forEach(([k, l]) => {
            const val = k in x ? x[k] : null;
            if (val == null) return;
            ok(`limit_${l.kind}_${k}`, val >= l.range[0] - 1e-9 && val <= l.range[1] + 1e-9, `${k} = ${num(val).replace('\\ldots', '…')} in [${l.range.join(', ')}] (${l.kind}: ${l.why})`);
        });
        const nums = inst.steps.flatMap(s => s.parts.filter(p => p.kind === 'number'));
        const show = (p, val) => (p.precision.dp != null ? disp(val, p.precision.dp) : String(round(val, 6)));
        if (inst.answer.value != null) {
            const dp = inst.answer.dp, margin = ((t.precision || {}).boundary_margin || 0.001) * 10 ** (dp || 0);
            const frac = Math.abs(inst.answer.value * 10 ** (dp || 0)) % 1;
            ok('rounding_margin', dp == null || isTerminating(inst.answer.value, dp) || Math.abs(frac - 0.5) > margin, `${inst.answer.value} → ${inst.answer.display}`);
            const shownRight = new Set([inst.answer.display, ...inst.accepted_alternatives.map(a => a.display)]);
            ok('distractors_wrong', inst.wrong_answers.every(w => !shownRight.has(w.display)), inst.wrong_answers.map(w => `${w.id} ${w.display}`).join(', ') || 'none');
            const sh = inst.wrong_answers.map(w => w.display);
            ok('distractors_distinct', new Set(sh).size === sh.length, sh.join(', ') || 'none');
            ok('distractors_plausible', inst.distractors.length >= Math.min(2, inst.wrong_answers.length), `${inst.distractors.length} believable: ${inst.distractors.join(', ')}`);
        }
        const partClash = nums.flatMap(p => p.mistakes.filter(m => (p.precision.dp != null ? round(m.value, p.precision.dp) === round(p.value, p.precision.dp) : same(m.value, p.value))).map(m => `${p.id}:${m.id}`));
        ok('part_slips_wrong', !partClash.length, partClash.join(', ') || 'every step');
        // text
        const texts = inst.steps.flatMap(s => s.parts.flatMap(p => [...(p.hints || []), ...(p.worked || []), ...(p.mistakes || []).map(m => m.say), ...(p.options || []).map(o => o.say || '')]));
        const unfilled = [inst.question.text].filter(s => /\{[A-Za-z_]\w*(?:\.\w+)?(?::(?:num|tex))?\}/.test(s.replace(/\\[a-zA-Z]+\{[^}]*\}/g, ''))).concat(texts.filter(s => /\{\{\w+\}\}/.test(s)));
        ok('text_filled', !unfilled.length, unfilled[0] || 'no placeholder left');
        // TeX commands keep all their brace groups (\tfrac{1}{2}); only braces left around a bare number or "$" are stray
        const stray = texts.filter(s => /\{\$|\{-?\d+(\.\d+)?\}/.test(s.replace(/\\[a-zA-Z]+(\{[^{}]*\})+/g, '').replace(/[_^]\{[^}]*\}/g, '')));
        ok('text_clean', !stray.length, stray[0] || 'no stray braces around numbers');
        // TeX belongs inside $…$: a backslash command outside the maths would print literally
        const outside = [inst.question.text, ...texts, ...(inst.worklines || [])].filter(s => /\\[a-zA-Z]+/.test(String(s).replace(/\$[^$]*\$/g, '')));
        ok('tex_inside_math', !outside.length, outside[0] || 'every TeX command is inside $…$');
        const dollars = (inst.question.text.match(/(?<!\\)\$/g) || []).length;
        ok('math_delimiters', dollars % 2 === 0 && !/\$\s*\$/.test(inst.question.text), `${dollars} delimiters`);
        const givens = new Set(inst.data.map(d => { const q = Q.qty(d.value); return q ? round(Q.val(q.v), 6) : null; }).filter(n => n != null).map(Math.abs));
        (t.given_values || []).forEach(k => { if (k in x) givens.add(round(Math.abs(x[k]), 6)); });
        const extra = numbersIn(inst.question.text).filter(n => !givens.has(n) && !(t.allowed_numbers || []).includes(n));
        ok('question_numbers_are_givens', !extra.length, extra.length ? `not a given: ${extra.join(', ')}` : [...givens].join(', '));
        ok('assumptions_stated', (c.stem_assumptions || []).every(a => inst.question.stem.toLowerCase().includes(a.toLowerCase())), (c.stem_assumptions || []).join('; ') || 'none listed');
        // the unknown never appears in the question or in a hint before it is found
        if (inst.answer.value != null) {
            const showsVal = (text, val) => numbersIn(text).some(n => Math.abs(n - Math.abs(val)) < 1e-9 || (inst.answer.dp != null && n === round(Math.abs(val), inst.answer.dp) && !isTerminating(val, inst.answer.dp)));
            const targets = nums.map(p => p.target), leaks = [];
            if (showsVal(inst.question.text, inst.answer.value) && !givens.has(round(Math.abs(inst.answer.value), 6))) leaks.push('question');
            nums.forEach(p => targets.slice(targets.indexOf(p.target)).forEach(k => p.hints.forEach((h, i) => { if (showsVal(h, x[k]) && !givens.has(round(Math.abs(x[k]), 6))) leaks.push(`${p.id} hint ${i + 1} shows ${k}`); })));
            ok('unknown_not_revealed', !leaks.length, leaks.join('; ') || 'question and hints');
        }
        // choices: rule-checked truth; one correct (or, for "select all", some right and some wrong)
        const choices = inst.steps.flatMap(s => s.parts.filter(p => p.kind === 'choice'));
        const badChoice = choices.filter(p => { const n = p.options.filter(o => o.correct).length; return p.multi ? n < 1 || n === p.options.length : n !== 1; }).map(p => p.id);
        if (choices.some(p => p.rule === 'calculated_mcq')) ok('calculated_options_four', choices.filter(p => p.rule === 'calculated_mcq').every(p => p.options.length === 4 && p.options.every(o => Number.isFinite(o.value)) && new Set(p.options.map(o => o.tex)).size === 4), 'four finite distinct displayed values per calculated option row');
        ok('choices_answer_unique', !badChoice.length, badChoice.join(', ') || choices.map(p => `${p.id}: ${p.options.filter(o => o.correct).map(o => o.id).join('+')}`).join('; '));
        // options that ARE values ("which sizes are possible") must differ; yes/no options judged on one shared value need not
        const optVals = choices.filter(p => p.rule === 'between' || p.rule === 'change').filter(p => new Set(p.options.map(o => round(o.value, 6))).size !== p.options.length).map(p => p.id);
        ok('choice_options_distinct', !optVals.length, optVals.join(', ') || 'every rule-checked part');
        ok('wrong_options_explained', choices.every(p => p.options.every(o => o.correct || o.say)), 'every wrong option has feedback');
        // answer checking (tolerance policy)
        ok('expected_judged_correct', nums.every(p => judgeNumber(p, show(p, p.value), { mode: 'guided' }).outcome === 'correct'), 'every step');
        const tolParts = nums.filter(p => p.tolerance);
        const leak = tolParts.flatMap(p => p.mistakes.filter(m => judgeNumber(p, show(p, m.value), { mode: 'guided' }).outcome !== 'retry').map(m => `${p.id}:${m.id}`));
        ok('mistakes_never_close', !leak.length, leak.join(', ') || (tolParts.length ? 'every named mistake is "retry"' : 'no practice tolerance'));
        const inside = tolParts.flatMap(p => p.mistakes.filter(m => pctDiff(m.value, p.value) <= p.tolerance.percent).map(m => `${p.id}:${m.id} (${pctDiff(m.value, p.value).toFixed(2)}%)`));
        ok('mistakes_inside_tolerance', true, inside.length ? `inside the tolerance, still rejected: ${inside.join(', ')}` : 'none');
        // other valid paths agree
        (inst.alternatives || []).forEach(a => ok(`alternative_${a.target}`, Math.abs(a.value - x[v.target]) <= 1e-6 * Math.max(1, Math.abs(x[v.target])), `${a.label}: ${num(a.value).replace('\\ldots', '…')}`));
        // error analysis: exactly one first wrong line, and the error really shows (later lines and the final answer differ)
        if (inst.fault) {
            const which = inst.steps[0].parts[0];
            ok('spot_one_fault_line', which.options.filter(o => o.correct).length === 1 && which.options.findIndex(o => o.correct) + 1 === inst.fault.line, `line ${inst.fault.line}`);
            const fix = inst.steps[1].parts[0], copied = fix.mistakes[0];
            ok('spot_fault_wrong', !same(copied.value, fix.value), `${inst.fault.mistake}: student ${num(copied.value)} vs ${num(fix.value)}`);
            ok('spot_final_differs', inst.wrong_answers.every(w => w.display !== inst.answer.display), inst.wrong_answers.map(w => w.display).join(', '));
            const wordsOnly = x => String(x).replace(/\$[^$]*\$/g, '§').trim();
            const correctLine = words(fillNums(t.steps[inst.fault.part.split('.')[0]].parts.find(p => p.kind === 'number' && `${inst.fault.part.split('.')[0]}.${p.target}` === inst.fault.part).worked[0], x), wordsMap(t, inst.context, inst.params, inst.data));
            ok('spot_layout_same', wordsOnly(inst.worklines[inst.fault.line - 1]) === wordsOnly(correctLine), 'the faulty line has the same words around its maths as a correct line would');
            ok('spot_answer_not_shown', !inst.worklines.some(l => numbersIn(l).some(n => n === round(inst.answer.value, inst.answer.dp == null ? 6 : inst.answer.dp))), 'the correct final value is not in the shown solution');
        }
        // figure agrees with the values
        if (inst.figure && inst.figure.type === 'vectors' && t.figure.builder === 'vector_heading') {
            const th = Math.atan2(x.sin, x.cos) * 180 / Math.PI, a = inst.figure.arc;
            const span = Math.min(((a.to - a.from) % 360 + 360) % 360, 360 - ((a.to - a.from) % 360 + 360) % 360);
            ok('figure_matches_question', Math.abs(span - th) < 0.5, `arc ${span.toFixed(2)}° = θ ${th.toFixed(2)}° from the stated reference line`);
        }
        if (inst.figure && t.figure && t.figure.builder === 'two_vectors') ok('figure_matches_question', Math.abs(inst.figure.arrows[1].deg - x.th) < 1e-9, `drawn ${inst.figure.arrows[1].deg}° = θ`);
        return out;
    }
    function checkPool(t, insts) {
        const out = [], ok = (id, pass, detail) => out.push({ id, ok: !!pass, detail });
        ok('ids_unique', new Set(insts.map(i => i.id)).size === insts.length, `${insts.length} instances`);
        const sig = i => `${i.variant}|${i.context}|${JSON.stringify(i.params)}`;
        ok('no_repeats', new Set(insts.map(sig)).size === insts.length, 'no two instances with the same variant, context and values');
        Object.keys(t.variants).forEach(vid => {
            const cs = {}; insts.filter(i => i.variant === vid).forEach(i => { cs[i.context] = (cs[i.context] || 0) + 1; });
            ok(`contexts_${vid}`, Object.keys(cs).length >= 2, JSON.stringify(cs));
        });
        // a variant ending in a judged choice must not always have the same answer (a student could pass by always picking it)
        Object.keys(t.variants).forEach(vid => {
            // judged by what the student sees: the positions of the right option(s) in the shown order
            const list = insts.filter(i => i.variant === vid && i.answer.options);
            const where = i => { const p = i.steps[i.steps.length - 1].parts.slice(-1)[0]; return p.options.map((o, k) => (o.correct ? k + 1 : null)).filter(Boolean).join('+'); };
            if (list.length >= 3) ok(`answer_variety_${vid}`, new Set(list.map(where)).size >= 2, [...new Set(list.map(where))].map(x => `positions ${x}`).join(' / '));
        });
        const noFresh = insts.filter(i => !QX.freshFor(i, insts, []));
        ok('fresh_available', !noFresh.length, noFresh.map(i => i.id).join(', ') || 'every instance');
        return out;
    }

    QX.registerSchema(SCHEMA, { validate, generate, check, checkPool });
    const api = { SCHEMA, ENGINE, validate, generate, check, checkPool, words };
    root.QXQBGeneric = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
