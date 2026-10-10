/* Builds the pilot's instance pools and the review sheet (local files only: no model calls, no database).

     node experiments/qb/build_pool.js            # write the pools, index.json and the review sheet
     node experiments/qb/build_pool.js --check    # build in memory and compare with the files on disk (reproducibility)

   For each template: validateTemplate; the template's hand-worked reference cases through the engine; then seeds 1, 2, …
   per (variant, context) until the wanted number of instances pass every check in qb-core.checkInstance and do not
   repeat an earlier instance. Rejected seeds are counted by reason. The pool is checked as a whole (no repeats, contexts
   balanced, a fresh check for every instance). Output is deterministic: the same templates give byte-identical files.
   The review sheet includes the independent reference (experiments/qb/reference.py) run on the written pools. */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '../..');
const NOTES = path.join(ROOT, 'frontend/notes');
const QB = path.join(NOTES, 'data/qb');
const QX = require(path.join(NOTES, 'qb-core.js'));
require(path.join(NOTES, 'qb-generic.js'));   // registers the generic schema (qx-qb-template/v2)

// Whole-chapter representative practice pools; all templates remain in review.
const PLAN = {
    'phys11.mip.position_function': {"version": 1, "per": {"v": 6, "a": 6}},
    'phys11.mip.trajectory_equation': {"version": 1, "per": {"equation": 6}},
    'phys11.mip.graphical_addition': {"version": 1, "per": {"triangle": 6, "parallelogram": 6}},

    'phys11.mip.ucm_transfer': {"version": 1, "per": {"period": 6, "average": 6}},
    // served versions (older versions stay on disk as committed and are listed as retired, for reopening attempts)
    'phys11.mip.proj_level': { version: 3, per: { find_T: 10, find_R: 10 } },
    'phys11.mip.va_dir': { version: 2, per: { projectile: 5, ucm: 5 } },
    'phys11.mip.vec_comp': { version: 2, per: { find_x: 6, find_y: 6 } },
    'phys11.mip.vec_resultant': { version: 2, per: { find_R: 6, possible_R: 6 } },
    'phys11.mip.rel_vel': { version: 2, per: { cross_drift: 4, opposite: 4, can_cross: 6 } },
    'phys11.mip.proj_height': { version: 2, per: { find_T: 4, find_R: 4 } },
    'phys11.mip.proj_compare': { version: 2, per: { compare: 6 } },
    'phys11.mip.ucm_num': { version: 2, per: { find_a: 4, find_a_rpm: 4, spot_error: 4 } },
    // stage 2 (2026-10-10)
    'phys11.mip.xy_const': {"version": 3, "per": {"velocity": 4, "position": 4, "displacement": 4, "parallel": 4, "spot_error": 6, "position_distance": 4}},
    'phys11.mip.proj_constrained': { version: 1, per: { clear: 6, two_angles: 4, possible: 6 } },
    'phys11.mip.vec_basics': {"version": 1, "per": {"classify": 6, "scale": 6, "add": 6, "subtract": 6, "unit": 6, "diagram": 6}},
    'phys11.mip.motion_statements': {"version": 2, "per": {"vectors": 6, "speed": 6, "acceleration": 6, "assertion_reason": 16}},
    'phys11.mip.vec_products': {"version": 2, "per": {"products": 6, "angle": 6, "matching": 6, "triple": 6}},
    'phys11.mip.disp_2d': {"version": 1, "per": {"displacement": 6, "averages": 6, "return_trip": 6}},
    'phys11.mip.graph_vyt': {"version": 2, "per": {"flight": 6, "height": 6, "height_mcq": 6}},
    'phys11.mip.proj_synthesis': {"version": 2, "per": {"height": 6, "speed": 6, "elevation": 6, "screen": 6, "height_mcq": 6, "minimum": 6}},
    'phys11.mip.proj_incline': {"version": 1, "per": {"incline": 6, "rebound": 6, "optimal": 6}},
    'phys11.mip.relative_frames': {"version": 1, "per": {"rain": 6, "launch": 6, "inverse_rain": 6}},
};

const readJSON = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const templatePath = (id, v) => path.join(QB, 'templates', `${id}.v${v}.json`);

function referenceCases(t) {
    const out = [];
    t.reference_cases.forEach((c, k) => {
        const inst = QX.generate(t, c.variant, c.context || c.variant, 0, c.params);
        if (t.kind === 'numerical') {
            Object.entries(c.expect).forEach(([key, hand]) => {
                const dp = (hand.split('.')[1] || '').length, got = inst.values[key];
                const ok = got != null && (QX.round(got, dp) === Number(hand) || Math.abs(got - Number(hand)) < 1e-12);
                out.push({ case: k, key, hand, engine: got, ok });
            });
        } else {
            Object.entries(c.expect).forEach(([key, hand]) => out.push({ case: k, key, hand, engine: inst.answer[key], ok: inst.answer[key] === hand }));
        }
    });
    return out;
}

function buildPool(t, per) {
    const instances = [], rejected = {}, seen = new Set();
    const sig = i => (i.schema === 'qx-qb-instance/v2' ? `${i.variant}|${i.context}|${JSON.stringify(i.params)}`
        : i.kind === 'numerical' ? `${i.variant}|${i.context}|${i.params.u}|${i.params.angle}` : `${i.variant}|${i.situation}`);
    for (const [variant, want] of Object.entries(per)) {
        const contexts = t.contexts ? Object.keys(t.contexts) : [variant];
        const seeds = Object.fromEntries(contexts.map(c => [c, 0]));
        let made = 0, turn = 0;
        while (made < want) {
            const context = contexts[turn % contexts.length];
            const seed = ++seeds[context];
            if (seed > 500) throw new Error(`${t.id} ${variant}/${context}: no instance passes after 500 seeds (rejections: ${JSON.stringify(rejected)})`);
            const inst = QX.generate(t, variant, context, seed);
            const checks = QX.checkInstance(t, inst);
            const failed = checks.filter(c => !c.ok).map(c => c.id);
            if (seen.has(sig(inst))) failed.push('repeat');
            // variety: a launch speed (or situation) at most once per variant and context
            const v1 = t.schema === 'qx-qb-template/v1';   // the projectile pool's own variety rules
            if (v1 && inst.kind === 'numerical' && instances.some(i => i.variant === variant && i.context === context && i.params.u === inst.params.u)) failed.push('repeat_speed');
            // and the launch angles shared out: none more than its fair share (rounded up) plus one in a variant
            if (v1 && inst.kind === 'numerical' && instances.filter(i => i.variant === variant && i.params.angle === inst.params.angle).length >= Math.ceil(want / t.angles.length) + 1) failed.push('angle_overused');
            // generic families: no repeated main value within a variant and context (e.g. the same magnitude twice)
            const numeric = t.params ? Object.keys(t.params).filter(k => t.params[k].type !== 'choose') : [];
            if (!v1 && numeric.length && instances.some(i => i.variant === variant && i.context === context && numeric.every(k => i.params[k] === inst.params[k]))) failed.push('repeat_values');
            // template pool rules (v2 templates): balance chosen options; cover named groups of cases; spread faults
            const rules = (!v1 && t.pool_rules) || {};
            // balance: a list for every variant, or {variant: [params]} for named variants only
            (Array.isArray(rules.balance) ? rules.balance : (rules.balance || {})[variant] || []).forEach(k => {
                const n = (t.params[k] && t.params[k].options || []).length;
                if (n && instances.filter(i => i.variant === variant && i.params[k] === inst.params[k]).length >= Math.max(1, Math.ceil(want / n))) failed.push(`balance_${k}`);
            });
            const cover = (rules.cover || {})[variant];
            if (cover) {
                const group = id => Object.keys(cover.groups).find(g => cover.groups[g].includes(id));
                const g = group(inst.params[cover.param]);
                if (instances.filter(i => i.variant === variant && group(i.params[cover.param]) === g).length >= Math.ceil(want / Object.keys(cover.groups).length)) failed.push('cover_spread');
            }
            if (!v1 && inst.fault && instances.filter(i => i.variant === variant && i.fault.mistake === inst.fault.mistake).length >= Math.max(1, Math.ceil(want / t.variants[variant].faults.length))) failed.push('fault_overused');
            // (opt-in "fault_line_spread": the faulty line is not always the same line, so its position is no clue)
            if (rules.fault_line_spread && inst.fault && instances.filter(i => i.variant === variant && i.fault.line === inst.fault.line).length >= Math.ceil(want / (rules.fault_line_count || 2))) failed.push('fault_line_overused');
            // a variant ending in a judged choice: no one answer (and its shown position) in more than half the slots
            if (!v1 && inst.answer && inst.answer.options) {
                const pos = i => { const p = i.steps[i.steps.length - 1].parts.slice(-1)[0]; return p.options.map((o, k) => (o.correct ? k : '')).join(''); };
                const same = f => instances.filter(i => i.variant === variant && f(i) === f(inst)).length >= Math.ceil(want / 2);
                // where the template names the cases to cover, that rule sets the answer mix; positions are still spread
                const covered = !!(((t.pool_rules || {}).cover || {})[variant]);
                if (same(pos) || (!covered && !inst.mcq_target && same(i => i.answer.options.join('+')))) failed.push('answer_overused');
                // and within each setting, so the setting never tells the answer (e.g. every football kick clears)
                const perCtx = Math.ceil(want / Object.keys(t.contexts).length);
                // (opt-in "setting_mix": a covered variant spreads its cases inside each setting too, e.g. not every hose question "one")
                const perOutcome = covered ? (rules.setting_mix ? Math.ceil(perCtx / Object.keys(rules.cover[variant].groups).length) : null) : Math.ceil(perCtx / 2);
                if (!inst.mcq_target && perOutcome && perCtx >= 2 && instances.filter(i => i.variant === variant && i.context === context && i.answer.options.join('+') === inst.answer.options.join('+')).length >= perOutcome) failed.push('answer_by_setting');
            }
            // Opt-in numeric rank balance prevents every correct height being the second-smallest choice.
            if (rules.mcq_rank_spread && inst.mcq_target) {
                const rank = i => { const p=i.steps.at(-1).parts.at(-1); const opts=[...p.options].sort((a,b)=>a.value-b.value); return opts.findIndex(o=>o.correct); };
                if (instances.filter(i=>i.variant===variant && rank(i)===rank(inst)).length>=Math.ceil(want/2)) failed.push('mcq_rank_overused');
            }
            if (failed.length) { failed.forEach(f => { rejected[f] = (rejected[f] || 0) + 1; }); continue; }
            seen.add(sig(inst));
            inst.checks = checks;
            instances.push(inst);
            made++; turn++;
        }
    }
    instances.forEach(i => { const f = QX.freshFor(i, instances, []); i.fresh_check = f ? f.id : null; });
    return { instances, rejected, poolChecks: QX.checkPool(t, instances) };
}

function build() {
    const files = {}, summary = [];
    for (const [id, { version, per }] of Object.entries(PLAN)) {
        const t = readJSON(templatePath(id, version));
        const errors = QX.validateTemplate(t);
        if (errors.length) throw new Error(`${id}: template is not valid:\n  ${errors.join('\n  ')}`);
        const hand = referenceCases(t);
        const { instances, rejected, poolChecks } = buildPool(t, per);
        const pool = {
            schema: 'qx-qb-pool/v1', template_id: t.id, template_version: t.version, template_status: t.status, engine: QX.ENGINE,
            note: 'Generated by experiments/qb/build_pool.js. Local preview pilot: every instance is in_review until the owner reviews it.',
            counts: Object.fromEntries(Object.keys(per).map(v => [v, instances.filter(i => i.variant === v).length])),
            rejected_seeds: rejected, hand_reference_cases: hand, pool_checks: poolChecks, instances
        };
        files[path.join(QB, 'instances', `${t.id}.v${t.version}.json`)] = JSON.stringify(pool, null, 1) + '\n';
        summary.push({ template: `${t.id}@${t.version}`, status: t.status, title: t.title, kind: t.kind, file: `data/qb/instances/${t.id}.v${t.version}.json`,
            counts: pool.counts, variants: Object.fromEntries(Object.entries(t.variants).map(([k, v]) => [k, v.label])),
            hand_cases_ok: hand.every(h => h.ok), pool_checks_ok: poolChecks.every(c => c.ok),
            instance_checks_ok: instances.every(i => i.checks.every(c => c.ok)), rejected_seeds: rejected });
        if (!hand.every(h => h.ok)) throw new Error(`${id}: hand-worked reference cases disagree: ${JSON.stringify(hand.filter(h => !h.ok))}`);
        // every named group of cases must appear (e.g. a current slower than, equal to and faster than the boat)
        Object.entries((t.pool_rules || {}).cover || {}).forEach(([vid, cv]) => {
            const seen = new Set(instances.filter(i => i.variant === vid).map(i => Object.keys(cv.groups).find(g => cv.groups[g].includes(i.params[cv.param]))));
            poolChecks.push({ id: `cover_${vid}`, ok: Object.keys(cv.groups).every(g => seen.has(g)), detail: [...seen].join(', ') });
        });
        if (!poolChecks.every(c => c.ok)) throw new Error(`${id}: pool checks fail: ${JSON.stringify(poolChecks.filter(c => !c.ok))}`);
        // every subtopic named must exist in the chapter's taxonomy (the repo manifest), never a made-up id
        const known = new Set(readJSON(path.join(NOTES, 'data/chapters/0c443508-6b4d-40ed-9b39-957189f55164/manifest.json')).topics.flatMap(x => x.subtopics.map(s => s.id)));
        const unknown = [...new Set([...instances.map(i => i.subtopic_id), ...((t.skill || {}).subtopic_ids || [])])].filter(sid => sid && !known.has(sid));
        if (unknown.length) throw new Error(`${id}: subtopic ids not in the chapter manifest: ${unknown.join(', ')}`);
    }
    // older pool files stay on disk exactly as committed; listed so a saved attempt on them can still be reopened
    const served = new Set(Object.keys(files).map(f => path.basename(f)));
    const retired = fs.readdirSync(path.join(QB, 'instances')).filter(f => /^phys11\..+\.v\d+\.json$/.test(f) && !served.has(f)).sort()
        .map(f => { const m = f.match(/^(.+)\.v(\d+)\.json$/); return { template: `${m[1]}@${m[2]}`, file: `data/qb/instances/${f}` }; });
    files[path.join(QB, 'instances', 'index.json')] = JSON.stringify({ schema: 'qx-qb-index/v1', pools: summary, retired }, null, 1) + '\n';
    return { files, summary };
}

/* ---------- the review sheet: every instance, readable, with its checks ---------- */
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
function reviewSheet(files, reference) {
    const pools = Object.entries(files).filter(([p]) => !p.endsWith('index.json')).map(([, j]) => JSON.parse(j));
    const refBy = {}; reference.pools.forEach(p => Object.assign(refBy, p.per_instance));
    const tick = ok => (ok ? '<span class="ok">✓</span>' : '<span class="bad">✗</span>');
    const part = p => {
        if (p.kind === 'choice') return `<div class="part"><p class="lab">${p.multi ? 'Select all that apply' : 'Choice'}${p.of || p.correct_if ? ' (truth computed from the calculation)' : ''}: ${esc(p.prompt)}</p><ul>${p.options.map(o => `<li>${o.correct ? '<b>✓</b> ' : '✗ '}${o.tex ? esc(o.tex) : esc(o.text)}${o.say ? `<div class="fb">Feedback: ${esc(o.say)}</div>` : ''}</li>`).join('')}</ul>${p.hints && p.hints.length ? `<p class="lab">Hints</p><ol>${p.hints.map(h => `<li>${esc(h)}</li>`).join('')}</ol>` : ''}</div>`;
        return `<div class="part"><p class="lab">Enter $${esc(p.answer_tex)}$ … ${esc(p.unit)} · correct value <b>${esc(QX.num(p.value).replace('\\ldots', '…'))}</b>${p.precision.dp != null ? ` (asked to ${p.precision.dp} d.p.: ${esc(QX.round(p.value, p.precision.dp).toFixed(p.precision.dp))})` : ' (exact)'}</p>
            <p class="lab">Answer checking</p><p>${p.tolerance ? `Practice tolerance ${p.tolerance.percent}% in ${esc(p.tolerance.modes.join(', '))} mode only: a value within it that the ordinary rule does not accept is "close enough to continue" (never "correct"). Named mistakes are always "needs another attempt"${p.mistakes.filter(m => QX.pctDiff(m.value, p.value) <= p.tolerance.percent).length ? `, including these inside the tolerance: ${esc(p.mistakes.filter(m => QX.pctDiff(m.value, p.value) <= p.tolerance.percent).map(m => `${m.id} (${QX.pctDiff(m.value, p.value).toFixed(2)}%)`).join(', '))}` : ''}.` : 'No practice tolerance: the declared rule only (exact, or the stated decimal places by half-up rounding).'}</p>
            <p class="lab">Hints (shown one at a time, only when asked)</p><ol>${p.hints.map(h => `<li>${esc(h)}</li>`).join('')}</ol>
            <p class="lab">Worked step (only when asked)</p>${p.worked.map(w => `<p>${esc(w)}</p>`).join('')}
            ${p.mistakes.length ? `<p class="lab">Recognised wrong values (feedback is worded as a possibility)</p><table><tr><th>Mistake</th><th>Value</th><th>Feedback</th></tr>${p.mistakes.map(m => `<tr><td>${esc(m.id)}</td><td>${esc(p.precision.dp != null ? QX.round(m.value, p.precision.dp).toFixed(p.precision.dp) : QX.num(m.value))}</td><td>${esc(m.say)}</td></tr>`).join('')}</table>` : ''}
            ${(p.dropped_mistakes || []).length ? `<p class="lab">Mistakes left out here (they give the right value in this instance)</p><p>${esc(p.dropped_mistakes.join(', '))}</p>` : ''}
            ${(p.accept || []).length ? `<p class="lab">Also accepted</p><ul>${p.accept.map(a => `<li>${esc(a.id)}: ${esc(QX.round(a.value, p.precision.dp).toFixed(p.precision.dp))}: ${esc(a.say)}</li>`).join('')}</ul>` : ''}</div>`;
    };
    const card = (i, n) => {
        const ref = refBy[i.id] || ['not checked by the reference'];
        const figure = i.figure ? QX.renderFigure(i.figure, 'Figure for this question') : '';
        return `<section class="inst" id="${esc(i.id)}"><h3>${n}. ${esc(i.title)} <small>${esc(i.context_label)} · seed ${i.seed}</small></h3>
            ${i.level ? `<p class="meta">Level: <b>${esc(i.level)}</b> (${esc(i.level_why)})</p>` : ''}
            <p class="meta"><code>${esc(i.id)}</code> · status <b>${esc(i.status)}</b> · template ${esc(i.template_id)}@${i.template_version} · subtopic <code>${esc(i.subtopic_id)}</code> · params <code>${esc(JSON.stringify(i.params))}</code></p>
            <div class="row"><div class="q"><p class="lab">Question</p><p>${esc(i.question.stem)}</p><p><b>${esc(i.question.ask)}</b></p></div><div class="fig">${figure}</div></div>
            ${i.worklines ? `<p class="lab">The student's worked solution shown (first mistake: line ${i.fault.line}, ${esc(i.fault.mistake)})</p><ol>${i.worklines.map(l => `<li>${esc(l)}</li>`).join('')}</ol>` : ''}
            ${i.reflection ? `<p class="lab">Optional written explanation (self-review only)</p><p>${esc(i.reflection.prompt)}</p><ul>${i.reflection.points.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>` : ''}
            <p class="lab">Assumptions</p><ul>${i.assumptions.map(a => `<li>${esc(a)}</li>`).join('')}</ul>
            ${i.sign_convention ? `<p class="lab">Signs</p><p>${esc(i.sign_convention)}</p>` : ''}
            <p class="lab">Answer</p><p class="ans">${esc(i.review.answer_line)}</p>
            ${i.wrong_answers ? `<p class="lab">Distractors (believable sizes in this context)</p><p>${i.wrong_answers.filter(w => i.distractors.includes(w.id)).map(w => `${esc(w.display)} (${esc(w.id)})`).join(' · ')}</p><p class="lab">Every recognised wrong answer (used for feedback)</p><p>${i.wrong_answers.map(w => `${esc(w.display)} (${esc(w.id)})`).join(' · ')}${i.accepted_alternatives.length ? ` · also accepted: ${i.accepted_alternatives.map(a => `${esc(a.display)} (${esc(a.id)})`).join(', ')}` : ''}</p>` : ''}
            <details open><summary>Solving path (${i.steps.length} steps; the fresh check asks only: ${esc(i.check_parts.join(', '))})</summary>${i.steps.map((s, k) => `<div class="step"><p class="sh">Step ${k + 1}: ${esc(s.title || s.label)}</p>${s.intro ? `<p class="intro">${esc(s.intro)}</p>` : ''}${s.parts.map(part).join('')}</div>`).join('')}</details>
            <p class="lab">Explanation shown at the end</p><p>${esc(i.review.summary)}</p>
            ${(i.review.alternatives || []).map(a => `<p class="lab">Another valid path: ${esc(a.label)}</p><ol>${a.worked.map(w => `<li>${esc(w)}</li>`).join('')}</ol>`).join('')}
            ${i.review.worked ? `<ol>${i.review.worked.map(w => `<li>${esc(w)}</li>`).join('')}</ol>` : ''}
            <p class="lab">Fresh check after this one</p><p><code>${esc(i.fresh_check)}</code></p>
            <details><summary>Automatic checks: ${i.checks.filter(c => c.ok).length}/${i.checks.length} pass · independent reference: ${ref.length ? 'DISAGREES' : 'agrees'}</summary><table>${i.checks.map(c => `<tr><td>${tick(c.ok)}</td><td>${esc(c.id)}</td><td>${esc(c.detail)}</td></tr>`).join('')}${ref.map(r => `<tr><td>${tick(false)}</td><td>reference</td><td>${esc(r)}</td></tr>`).join('')}</table></details>
            <p class="decide">Reviewer: ☐ accept ☐ change ☐ reject · minutes spent: ____ · notes: ______________________ (record in experiments/qb/review_log.json)</p></section>`;
    };
    let n = 0;
    const body = pools.map(p => `<h2>${esc(p.template_id)}@${p.template_version} <small>template status: ${esc(p.template_status)}</small></h2>
        <p>${Object.entries(p.counts).map(([k, v]) => `${esc(k)}: ${v}`).join(' · ')} · seeds rejected by the checks: ${esc(JSON.stringify(p.rejected_seeds))} · pool checks: ${p.pool_checks.map(c => `${c.ok ? '✓' : '✗'} ${esc(c.id)}`).join(', ')}</p>
        <p>Hand-worked reference cases: ${p.hand_reference_cases.filter(h => h.ok).length}/${p.hand_reference_cases.length} values agree with the engine${(reference.pools.find(r => r.template === `${p.template_id}@${p.template_version}`) || {}).hand_case_failures && (reference.pools.find(r => r.template === `${p.template_id}@${p.template_version}`)).hand_case_failures.length ? ' · <b class="bad">the independent reference disagrees with a hand case</b>' : ' and with the independent reference'}.</p>
        ${p.instances.map(i => card(i, ++n)).join('')}`).join('');
    return `<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Pilot Review Sheet</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/contrib/auto-render.min.js" onload="renderMathInElement(document.body,{delimiters:[{left:'$',right:'$',display:false}],throwOnError:false})"></script>
<style>
:root { --ink:#1d2330; --soft:#5a6170; --rule:#e3e6ec; --bg:#fbfbfa; --card:#fff; --ok:#1d7a46; --bad:#b3261e; --accent:#2f5bd3; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --ink:#e8eaef; --soft:#a6adbb; --rule:#333a46; --bg:#14171c; --card:#1c2027; --ok:#5fcf8f; --bad:#ff8a80; --accent:#8fb0ff; } }
body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.5 system-ui, sans-serif; }
main { max-width: 980px; margin: 0 auto; padding: 16px; }
h1 { font-size: 22px; } h2 { margin-top: 32px; border-bottom: 2px solid var(--rule); } h3 { margin: 0 0 4px; font-size: 17px; } small { color: var(--soft); font-weight: 400; }
.inst { background: var(--card); border: 1px solid var(--rule); border-radius: 10px; padding: 14px 16px; margin: 14px 0; break-inside: avoid; }
.meta { font-size: 12.5px; color: var(--soft); word-break: break-all; } .lab { font-weight: 600; margin: 10px 0 2px; color: var(--soft); font-size: 13px; text-transform: uppercase; letter-spacing: .03em; }
.row { display: flex; gap: 16px; flex-wrap: wrap; } .q { flex: 1 1 360px; } .fig { flex: 0 1 320px; } .fig svg { width: 100%; height: auto; }
.ans { font-weight: 600; } .step { border-left: 3px solid var(--rule); padding-left: 10px; margin: 8px 0; } .sh { font-weight: 600; margin: 6px 0 2px; } .intro { color: var(--soft); }
.fb { color: var(--soft); font-size: 13.5px; } table { border-collapse: collapse; width: 100%; font-size: 13.5px; } td, th { border-bottom: 1px solid var(--rule); padding: 3px 6px; text-align: left; vertical-align: top; }
.ok { color: var(--ok); font-weight: 700; } .bad { color: var(--bad); font-weight: 700; } .decide { margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--rule); font-size: 13.5px; color: var(--soft); }
code { font-size: 12.5px; } details summary { cursor: pointer; font-weight: 600; margin-top: 8px; }
.qb-fig { color: var(--ink); } .qb-path, .qb-track { fill: none; stroke: currentColor; stroke-width: 2; stroke-dasharray: 5 4; opacity: .7; } .qb-ground { stroke: var(--soft); stroke-width: 2; }
.qb-arrow, .qb-uhead { fill: var(--accent); } .qb-p { fill: #e0861b; stroke: var(--card); stroke-width: 2; } .qb-plabel { font: 700 15px system-ui; fill: currentColor; } .qb-small { font: 12px system-ui; fill: var(--soft); }
.qb-centre { fill: var(--soft); } .qb-u { stroke: var(--accent); stroke-width: 2.5; } .qb-ulabel { font: italic 700 15px serif; fill: var(--accent); } .qb-arc { fill: none; stroke: var(--soft); stroke-width: 1.5; }
@media print { .inst { border-color: #999; } details > summary { list-style: none; } details:not([open]) > *:not(summary) { display: block; } }
</style></head><body><main>
<h1>Question-bank pilot: review sheet</h1>
<p>Every generated instance, as a student would meet it, with its answer, solving path, hints, worked steps, recognised wrong answers, assumptions and check results. Local preview only. Every template and instance is <b>in_review</b>; nothing here is approved or published. Generated by <code>experiments/qb/build_pool.js</code>; the independent reference is <code>experiments/qb/reference.py</code>.</p>
<p>Not claimed: that these questions match NCERT Exemplar difficulty (official and public references were read to compare skills and formats; no source wording or diagrams were reproduced), that they guarantee mastery, or that they meet NEET/JEE standards.</p>
${body}
</main></body></html>
`;
}

function stage2ReviewFiles(files) {
    // Historical review is pinned to its original versions, even after one retires.
    return Object.fromEntries(['xy_const', 'proj_constrained'].map(name => {
        const p = path.join(QB, 'instances', `phys11.mip.${name}.v1.json`);
        return [p, files[p] || fs.readFileSync(p, 'utf8')];
    }));
}

function main() {
    const check = process.argv.includes('--check');
    const { files, summary } = build();
    if (check) {
        const diff = Object.entries(files).filter(([p, s]) => !fs.existsSync(p) || fs.readFileSync(p, 'utf8') !== s).map(([p]) => path.relative(ROOT, p));
        if (diff.length) { console.error('Rebuilt pools differ from the files on disk:\n  ' + diff.join('\n  ')); process.exit(1); }
        console.log('Reproducible: rebuilding gives byte-identical pools.');
        return;
    }
    fs.mkdirSync(path.join(QB, 'instances'), { recursive: true });
    Object.entries(files).forEach(([p, s]) => fs.writeFileSync(p, s));
    let reference;
    try { reference = JSON.parse(execFileSync('python3', [path.join(__dirname, 'reference.py'), '--json'], { encoding: 'utf8' })); }
    catch (e) { reference = e.stdout ? JSON.parse(e.stdout) : { pools: [], failures: ['the reference did not run'] }; }
    fs.mkdirSync(path.join(QB, 'review'), { recursive: true });
    fs.writeFileSync(path.join(QB, 'review', 'review-sheet.html'), reviewSheet(files, reference));
    // the families added in Stage 2 on their own, so they can be reviewed without scrolling past the earlier ones
    const stage2 = stage2ReviewFiles(files);
    fs.writeFileSync(path.join(QB, 'review', 'review-sheet-stage2.html'), reviewSheet(stage2, reference)
        .replace('<h1>Question-bank pilot: review sheet</h1>', '<h1>Question-bank pilot: review sheet, Stage 2 families (XY-CONST, PROJ-CONSTRAINED)</h1>'));
    summary.forEach(s => console.log(`${s.template}: ${JSON.stringify(s.counts)}; hand cases ${s.hand_cases_ok ? 'ok' : 'FAIL'}; instance checks ${s.instance_checks_ok ? 'ok' : 'FAIL'}; pool checks ${s.pool_checks_ok ? 'ok' : 'FAIL'}; rejected seeds ${JSON.stringify(s.rejected_seeds)}`));
    console.log(`Independent reference: ${reference.failures.length ? reference.failures.length + ' disagreement(s)' : 'agrees with every instance and hand case'}`);
    reference.failures.forEach(f => console.log('  FAIL', f));
    if (reference.failures.length) process.exit(1);
}
if (require.main === module) main();
module.exports = { build, PLAN, stage2ReviewFiles };
