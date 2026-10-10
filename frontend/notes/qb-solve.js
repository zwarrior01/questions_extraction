/* Question-bank pilot: the student's activity for one instance (local preview; nothing is sent to a server).

   QXQBSolve.mount(el, inst, {mode, fromRecord, onFresh, onRecord})
     mode 'guided'  the instance's own steps, one at a time. Choice parts ask for the relation (or direction); number
                    parts ask for a value. Hints, then a worked step, appear only when the student asks; each is counted.
     mode 'check'   a fresh question on its own: only the final answer(s) (inst.check_parts), no hints or steps on
                    screen. The first submission is recorded as the independent attempt. Help appears only when asked
                    for ("I'd like help"), and from then on the attempt counts as assisted.
   Records (QXQBRecords, localStorage 'qxqb.v1.records') are one per attempt and carry the exact instance id, template id
   and version, variant, context and seed, so an attempt reopens on the same instance. Guided and check attempts are
   separate records; a check started from a guided attempt names it (from_record). No model is called (llm_calls 0).

   Feedback on a wrong number only says it MATCHES a possible mistake, unless the student's own choice of relation in
   this attempt confirms it ("Earlier you chose u cos θ …"). Choice feedback is about the option the student picked. */
(function () {
    'use strict';
    const QX = window.QXQB;
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const math = el => { if (el && window.renderMathInElement) window.renderMathInElement(el, { delimiters: [{ left: '$', right: '$', display: false }], throwOnError: false }); return el; };
    const now = () => new Date().toISOString();
    const unitTxt = u => ({ 'm/s^2': 'm/s²' }[u] || u);

    /* ---------- records: one per attempt, in this browser only ---------- */
    const KEY = 'qxqb.v1.records', STATE = 'qxqb.v1.state.';
    const Records = {
        all() { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { return []; } },
        put(rec) { try { const all = Records.all().filter(r => r.record_id !== rec.record_id); all.push(rec); localStorage.setItem(KEY, JSON.stringify(all)); } catch (e) { /* not kept */ } },
        get(id) { return Records.all().find(r => r.record_id === id) || null; },
        latest(instanceId, kind) { return Records.all().filter(r => r.instance_id === instanceId && r.kind === kind).sort((a, b) => (a.started_at < b.started_at ? 1 : -1))[0] || null; },
        state(recId) { try { return JSON.parse(localStorage.getItem(STATE + recId) || 'null'); } catch (e) { return null; } },
        keepState(recId, st) { try { localStorage.setItem(STATE + recId, JSON.stringify(st)); } catch (e) { /* not kept */ } },
        clear() { try { Object.keys(localStorage).filter(k => k.startsWith('qxqb.v1.')).forEach(k => localStorage.removeItem(k)); } catch (e) { /* nothing */ } },
        export() { return { schema: 'qx-qb-records/v1', exported_at: now(), note: 'Local preview pilot records from one browser.', records: Records.all() }; }
    };
    const newId = () => (window.crypto && crypto.randomUUID ? crypto.randomUUID() : `r${Date.now()}${Math.random().toString(16).slice(2)}`);

    function newRecord(inst, mode, fromRecord) {
        return { schema: 'qx-qb-record/v1', record_id: newId(), kind: mode, instance_id: inst.id, template_id: inst.template_id,
            template_version: inst.template_version, variant: inst.variant, context: inst.context, seed: inst.seed, engine: inst.engine,
            from_record: fromRecord || null, started_at: now(), finished_at: null, status: 'in_progress', outcome: null,
            first_attempt_correct: null, help_requested: false, steps_opened: false, close_parts: 0, exact_independent_success: null,
            judge: 'qb-judge/2', parts: {}, llm_calls: 0, llm_tokens: 0 };
    }

    /* ---------- the parts this mode shows ---------- */
    const allParts = inst => inst.steps.flatMap(s => s.parts.map(p => ({ step: s, part: p, pid: p.kind === 'number' ? p.id : p.id })));
    const checkParts = inst => allParts(inst).filter(x => inst.check_parts.includes(x.pid));

    function mount(el, inst, opts = {}) {
        const mode = opts.mode === 'check' ? 'check' : 'guided';
        let rec = opts.record && opts.record.instance_id === inst.id && opts.record.kind === mode ? opts.record : newRecord(inst, mode, opts.fromRecord);
        let st = Records.state(rec.record_id) || { i: 0, part: 0, view: mode === 'check' ? 'check' : 'task', fb: {}, typed: {}, hintsShown: {}, workedShown: {}, picked: {}, done: {}, own: {} };
        st.own = st.own || {};   // the student's own values for steps that ended "close" (target → value), for follow-through
        // per part: help used (hints, worked), every result in order, and how it ended; "close" sits beside the help
        // counts, never in place of them, and never counts as right first time
        const P = pid => (rec.parts[pid] = rec.parts[pid] || { misses: 0, hints: 0, worked: false, first_try: null, first_result: null, results: [], close: false, close_reason: null, close_pct: null, chosen: [], slips: [], unrecognised: [], done: false });
        const save = () => { Records.put(rec); Records.keepState(rec.record_id, st); if (opts.onRecord) opts.onRecord(rec); };
        const fig = inst.figure ? QX.renderFigure(inst.figure, figLabel(inst)) : '';

        el.classList.add('gd', 'qb');
        el.innerHTML = `
            <header class="gd-head qb-head">
                <p class="qb-mode ${mode}">${mode === 'check' ? 'Fresh question · on your own' : 'Guided practice · step by step'}</p>
                <h2 class="gd-title">${esc(inst.title)}</h2>
                <p class="qb-tag">Pilot question, in review${inst.level ? ` · ${esc(inst.level)}` : ''} · ${esc(inst.context_label)} · <code>${esc(inst.id.split(':').slice(1).join(':'))}</code></p>
            </header>
            <ol class="gd-progress" id="qb-progress" aria-label="Progress"${mode === 'check' ? ' hidden' : ''}></ol>
            <section class="gd-q" aria-labelledby="qb-q-h"><h3 class="gd-h" id="qb-q-h">Question</h3>
                <div class="qb-qrow"><div class="gd-qtext">${esc(inst.question.stem)} <b>${esc(askFor(inst, mode))}</b></div>${fig ? `<div class="qb-figbox">${fig}</div>` : ''}</div>
                ${inst.worklines ? `<ol class="qb-lines" aria-label="The student's worked solution">${inst.worklines.map((l, k) => `<li><span class="qb-lineno">Line ${k + 1}</span> ${esc(l)}</li>`).join('')}</ol>` : ''}
                ${inst.reflection ? `<div class="qb-reflection"><label for="qb-explanation"><b>Explain in your own words (optional)</b><p>${esc(inst.reflection.prompt)}</p></label><textarea id="qb-explanation" rows="3" placeholder="Write your explanation before checking the answer.">${esc((rec.reflection || {}).text || '')}</textarea><p class="gd-sub">Saved in this browser. You will compare it with key points after solving; this text is not automatically graded.</p></div>` : ''}</section>
            <section class="gd-task" id="qb-task" tabindex="-1" aria-live="polite"></section>`;
        const $ = id => el.querySelector('#' + id);
        math(el.querySelector('.gd-q'));

        /* ---------- shared pieces ---------- */
        function optionHTML(p, o, pid, disabled) {
            // A fresh-question selection is neutral until checked. Guided choices are judged on click.
            const multi = !!p.multi, sel = multi ? (st.picked[pid] || []).includes(o.id) : st.picked[pid] === o.id;
            const judged = !!st.fb[pid] || !!st.done[pid];
            const picked = sel, state = multi ? (sel ? (st.done[pid] ? ' right' : ' sel') : '')
                : picked ? (judged ? (o.correct ? ' right' : ' wrong') : ' sel') : '';
            const icon = o.vector !== undefined ? QX.directionIcon(o.vector) : '';
            return `<button type="button" class="qb-opt${state}" data-opt="${esc(o.id)}" data-pid="${esc(pid)}" aria-pressed="${picked}"${disabled ? ' disabled' : ''}>${icon}<span>${o.tex ? esc(o.tex) : esc(o.text)}</span></button>`;
        }
        function numberHTML(p, pid, disabled) {
            const v = st.typed[pid] != null ? st.typed[pid] : '';
            return `<form class="gd-num${disabled ? ' done' : ''}" data-pid="${esc(pid)}" novalidate>
                <label class="gd-numlab" for="qb-in-${esc(pid.replace(/\W/g, '_'))}">$${esc(p.answer_tex)}$</label>
                <input id="qb-in-${esc(pid.replace(/\W/g, '_'))}" class="gd-in" type="text" inputmode="decimal" autocomplete="off" spellcheck="false" value="${esc(v)}"${disabled ? ' disabled' : ''}>
                <span class="gd-unit">${esc(unitTxt(p.unit))}</span>
                ${disabled ? '<span class="gd-tick" aria-label="correct">✓</span>' : st.view === 'task' ? '<button type="submit" class="gd-btn">Check</button>' : ''}
            </form>`;
        }
        const fbHTML = pid => { const f = st.fb[pid]; return f ? `<div class="gd-fb ${f.ok ? 'ok' : 'bad'}" role="status">${f.html}</div>` : ''; };
        function helpHTML(p, pid) {
            const hints = p.hints || [], shown = st.hintsShown[pid] || 0, worked = st.workedShown[pid];
            let out = hints.slice(0, shown).map((h, k) => `<div class="gd-hint"><span class="gd-tag">Hint ${k + 1}</span> ${esc(h)}</div>`).join('');
            if (worked) out += `<div class="gd-worked"><span class="gd-tag">${p.kind === 'number' ? 'Worked step' : 'Explanation'}</span>${(p.worked || []).map(w => `<p>${esc(w)}</p>`).join('')}</div>`;
            if (st.done[pid]) return out;
            const more = shown < hints.length && !worked;
            out += `<div class="gd-help" role="group" aria-label="Help">${more ? `<button type="button" class="gd-btn quiet" data-act="hint" data-pid="${esc(pid)}">${shown ? 'Another hint' : 'Hint'}</button>` : ''}
                ${!worked ? `<button type="button" class="gd-btn quiet" data-act="worked" data-pid="${esc(pid)}">${p.kind === 'number' ? 'Show this step' : 'Show the answer and why'}</button>` : ''}</div>`;
            return out;
        }

        /* ---------- guided: one step, its parts in order ---------- */
        function drawProgress() {
            if (mode !== 'guided' && !st.stepsMode) return;
            $('qb-progress').hidden = false;
            $('qb-progress').innerHTML = inst.steps.map((s, k) => {
                const done = s.parts.every(p => st.done[p.id]), nowS = st.view === 'task' && k === st.i;
                const helped = s.parts.some(p => (rec.parts[p.id] || {}).worked);
                return `<li class="${done ? (helped ? 'done helped' : 'done') : nowS ? 'now' : ''}"${nowS ? ' aria-current="step"' : ''}><span class="gd-pn" aria-hidden="true">${done ? '✓' : k + 1}</span><span class="gd-pl">${esc(s.label)}</span></li>`;
            }).join('');
        }
        function drawTask(focus) {
            const s = inst.steps[st.i], box = $('qb-task');
            const visible = s.parts.filter((p, k) => k <= st.part || st.done[p.id]);
            const allDone = s.parts.every(p => st.done[p.id]);
            const cur = s.parts[Math.min(st.part, s.parts.length - 1)];
            const found = inst.steps.slice(0, st.i + 1).flatMap(x => x.parts).filter(p => p.kind === 'number' && st.done[p.id]);
            const strip = found.length ? `<p class="qb-strip"><span class="gd-tag">Values so far</span> ${found.map(p => `$${qtyName(p)} = ${show(p, p.value)}$ ${esc(unitTxt(p.unit))}${(rec.parts[p.id] || {}).close ? ` <span class="gd-sub">(corrected; you entered ${esc(String(Number((st.own[p.target] != null ? st.own[p.target] : 0).toPrecision(10))))})</span>` : ''}`).join(' · ')}</p>` : '';
            box.innerHTML = `${strip}<p class="gd-stepno">Step ${st.i + 1} of ${inst.steps.length}${st.stepsMode ? ' · steps opened from the fresh question' : ''}</p>
                <h3 class="gd-task-title" id="qb-task-title" tabindex="-1">${esc(s.title || s.label)}</h3>
                ${s.intro ? `<p class="gd-intro">${esc(s.intro)}</p>` : ''}
                ${visible.map(p => `<div class="qb-part" data-part="${esc(p.id)}">${p.kind === 'choice'
                    ? `${p.prompt !== s.title ? `<p class="qb-prompt">${esc(p.prompt)}</p>` : ''}<div class="qb-opts" role="group" aria-label="${esc(p.prompt.replace(/\$/g, ''))}">${p.options.map(o => optionHTML(p, o, p.id, st.done[p.id])).join('')}</div>${p.multi && !st.done[p.id] ? `<div class="gd-row"><button type="button" class="gd-btn" data-act="check-multi" data-pid="${esc(p.id)}">Check my selection</button></div>` : ''}`
                    : numberHTML(p, p.id, st.done[p.id])}${fbHTML(p.id)}${p === cur || !st.done[p.id] ? helpHTML(p, p.id) : ''}</div>`).join('')}
                ${allDone || (cur && st.workedShown[cur.id] && !st.done[cur.id]) ? `<div class="gd-row"><button type="button" class="gd-btn" data-act="next">${allDone ? (st.i === inst.steps.length - 1 ? 'See the full solution' : 'Next step') : 'Use the worked step and go on'}</button></div>` : ''}`;
            math(box); drawProgress(); save();
            if (focus === 'title') $('qb-task-title').focus();
            else if (focus === 'input') { const i = box.querySelector('.gd-in:not(:disabled)'); if (i) i.focus(); }
            else if (focus === 'next') { const b = box.querySelector('[data-act="next"]'); if (b) b.focus(); }
        }

        /* ---------- check: the final answer(s) only ---------- */
        function drawCheck(focus) {
            const box = $('qb-task'), parts = checkParts(inst);
            const allDone = parts.every(x => st.done[x.pid]);
            box.innerHTML = `<p class="gd-intro qb-note">${rec.help_requested ? 'Help is on: this attempt now counts as assisted.' : 'No hints are shown. Your first answer is recorded as your own attempt; you can still ask for help.'}</p>
                ${parts.map(({ step, part, pid }) => `<div class="qb-part" data-part="${esc(pid)}">${part.kind === 'choice'
                    ? `<p class="qb-prompt">${esc(part.rule === 'calculated_mcq' ? part.prompt : step.title || part.prompt)}</p><div class="qb-opts" role="group" aria-label="${esc((part.rule === 'calculated_mcq' ? part.prompt : step.title || part.prompt).replace(/\$/g, ''))}">${part.options.map(o => optionHTML(part, o, pid, st.done[pid])).join('')}</div>`
                    : numberHTML(part, pid, st.done[pid])}${fbHTML(pid)}${rec.help_requested && !st.done[pid] ? helpHTML(part, pid) : ''}</div>`).join('')}
                <div class="gd-row wrap">
                    ${allDone ? '<button type="button" class="gd-btn" data-act="finish">See the full solution</button>'
                        : `<button type="button" class="gd-btn" data-act="submit">${rec.first_attempt_correct === null ? 'Check my answer' : 'Check again'}</button>`}
                    ${!allDone && !rec.help_requested ? '<button type="button" class="gd-btn ghost" data-act="help">I\'d like help</button>' : ''}
                    ${!allDone && rec.help_requested ? '<button type="button" class="gd-btn ghost" data-act="open-steps">Show me the steps</button>' : ''}
                </div>`;
            math(box); save();
            if (focus === 'input') { const i = box.querySelector('.gd-in:not(:disabled), .qb-opt:not(:disabled)'); if (i) i.focus(); }
        }

        /* ---------- the full solution and the attempt summary ---------- */
        function drawReview(focus) {
            const box = $('qb-task'); $('qb-progress').hidden = true;
            const r = inst.review;
            const lines = mode === 'check' ? checkSummary() : guidedSummary();
            box.innerHTML = `<p class="gd-stepno">Finished</p><h3 class="gd-task-title" id="qb-task-title" tabindex="-1">The full solution</h3>
                <div class="gd-answer"><span class="gd-tag">Answer</span> ${esc(r.answer_line)}</div>
                <p class="gd-intro">${esc(r.summary)}</p>
                ${inst.reflection ? `<section class="qb-reflection-review"><h4 class="gd-h3">Review your explanation</h4><p>${esc((rec.reflection || {}).text || 'No written explanation was entered.')}</p><p class="gd-sub">Check the points your explanation covers. This is your self-review and is separate from answer correctness.</p>${inst.reflection.points.map((p,k)=>`<label class="qb-reflection-point"><input type="checkbox" data-reflection-point="${k}" ${((rec.reflection || {}).covered || []).includes(k) ? 'checked' : ''}> ${esc(p)}</label>`).join('')}</section>` : ''}
                ${r.worked ? `<ol class="gd-sol">${r.worked.map(w => `<li>${esc(w)}</li>`).join('')}</ol>` : ''}
                ${(r.alternatives || []).map(a => `<details class="gd-more"><summary>Another valid way: ${esc(a.label)}</summary><ol class="gd-sol">${a.worked.map(w => `<li>${esc(w)}</li>`).join('')}</ol></details>`).join('')}
                <details class="gd-more"><summary>Assumptions</summary><ul>${inst.assumptions.map(a => `<li>${esc(a)}</li>`).join('')}</ul></details>
                <h4 class="gd-h3">Your attempt</h4><ul class="gd-summary">${lines}</ul>
                <div class="gd-row wrap">
                    ${opts.onFresh ? `<button type="button" class="gd-btn" data-act="fresh">${mode === 'check' ? 'Another fresh question' : 'Try a fresh question on your own'}</button>` : ''}
                    <button type="button" class="gd-btn ghost" data-act="again">Start this one again</button>
                </div>`;
            math(box); save();
            if (focus) $('qb-task-title').focus();
        }
        function guidedSummary() {
            return inst.steps.map(s => {
                const ps = s.parts.map(p => rec.parts[p.id] || {});
                const help = ps.some(x => x.worked) ? 'worked step shown' : ps.some(x => x.hints) ? `${ps.reduce((n, x) => n + (x.hints || 0), 0)} hint(s)` : ps.some(x => x.misses) ? 'on your own, after a retry' : ps.some(x => x.close) ? 'on your own' : 'on your own, first try';
                const close = ps.filter(x => x.close).map(x => `close (${pctText(x.close_pct)} off), not exact`);
                return `<li class="${ps.some(x => x.worked) ? 'helped' : ps.some(x => x.hints || x.close) ? 'hinted' : 'solo'}"><span>${esc(s.label)}</span><span>${esc([help, ...close].join('; '))}</span></li>`;
            }).join('') + `<li><span>Outcome</span><span>${esc({ independent: 'completed without help', hinted: 'completed with hints', worked: 'completed with worked steps' }[rec.outcome] || '')}${rec.close_parts ? esc(`; ${rec.close_parts} answer${rec.close_parts > 1 ? 's' : ''} close rather than exact`) : ''}</span></li>`;
        }
        function checkSummary() {
            return `<li class="${rec.first_attempt_correct ? 'solo' : 'hinted'}"><span>First attempt (no help)</span><span>${rec.first_attempt_correct ? 'correct' : rec.first_attempt_correct === false ? 'not correct' : 'not made: help was asked for first'}</span></li>
                <li><span>Outcome</span><span>${esc({ first_attempt_success: 'correct on the first attempt, on your own', success_after_retry: 'correct after another try, without help', success_with_help: 'correct with help (assisted)' }[rec.outcome] || '')}</span></li>`;
        }

        /* ---------- judging ---------- */
        // a slip the student's own earlier choice confirms: they picked the option with that slip in this attempt
        const confirmedBy = mistakeId => {
            for (const s of inst.steps) for (const p of s.parts) {
                if (p.kind !== 'choice') continue;
                const o = p.options.find(z => z.slip === mistakeId && (rec.parts[p.id] || { chosen: [] }).chosen.includes(z.id));
                if (o) return o;
            }
            return null;
        };
        // what the page shows for a value: to the step's decimal places, or exactly
        const show = (p, v) => (p.precision.dp != null ? QX.round(v, p.precision.dp).toFixed(p.precision.dp) : String(QX.round(v, 6)));
        const pctText = pct => (pct < 0.1 ? 'less than 0.1%' : `${String(Number(pct.toFixed(1)))}%`);
        const qtyName = p => esc(p.answer_tex.replace(/\s*=\s*$/, ''));
        function judgeNumberPart(p, pid, input) {
            // guided practice may have a practice tolerance; a fresh question (and steps opened from it) never does
            const judgeMode = mode === 'check' ? 'check' : 'guided';
            const cv = mode === 'guided' && Object.keys(st.own).length ? QX.carriedValue(inst, p, st.own) : null;
            const j = QX.judgeNumber(p, input, { mode: judgeMode, carried: cv == null ? [] : [{ value: cv, own: { ...st.own } }] });
            const r = P(pid), u = esc(unitTxt(p.unit));
            st.typed[pid] = input;
            const say = (ok, html) => { st.fb[pid] = { ok, html }; return ok; };
            if (j.outcome === 'invalid') return say(false, 'This step cannot be checked (a template error has been noted). Use "Show this step" to go on.');
            if (j.kind === 'empty') return say(false, 'Enter a number first.');
            if (j.kind === 'unreadable') return say(false, `That could not be read as a number. Enter just the number, for example <b>12.5</b> or <b>1,000</b>; the unit (${u}) is already shown.`);
            r.results.push({ outcome: j.outcome, reason: j.reason, pct: j.pct != null && isFinite(j.pct) ? Number(j.pct.toFixed(3)) : null });
            if (r.results.length > 30) r.results.shift();
            if (r.first_result === null) { r.first_result = j.outcome; r.first_try = j.outcome === 'correct'; }
            const exp = `${show(p, p.value)} ${u}`, shown = esc(String(Number(j.x != null ? j.x.toPrecision(10) : 0)));
            if (j.outcome === 'correct') {
                r.done = true; st.done[pid] = true;
                return say(true, j.kind === 'accepted' ? `Correct. ${esc(j.alt.say)}` : j.rounded ? `Correct: it rounds to ${exp}.` : 'Correct.');
            }
            if (j.outcome === 'close') {
                // close enough to continue: the step is done, the corrected value is shown and used from here
                r.done = true; st.done[pid] = true; r.close = true; r.close_reason = j.reason; r.close_pct = Number(j.pct.toFixed(3));
                st.own[p.target] = j.x;
                const tail = ` We'll use $${qtyName(p)} = ${show(p, p.value)}$ ${u} from here.`;
                if (j.reason === 'carried') {
                    const mine = Object.entries(j.carried.own).map(([k, v]) => `${esc(k)} = ${esc(String(Number(v.toPrecision(10))))}`).join(', ');
                    return say(true, `<b>Close enough to continue.</b> Your answer matches the right relation applied to your earlier value (${mine}). With the corrected value the expected answer is ${exp}; yours differs by ${pctText(j.pct)}.${tail}`);
                }
                if (j.reason === 'precision') return say(true, `<b>Close enough to continue.</b> The expected answer is ${exp}, to ${p.precision.dp} decimal places; you gave ${shown}, which has fewer decimal places than asked (it differs by ${pctText(j.pct)}).${tail}`);
                return say(true, `<b>Close enough to continue.</b> The expected answer is ${exp}; yours differs by ${pctText(j.pct)}. We can't see your working, so check whether the difference comes from rounding or from a step.${tail}`);
            }
            // needs another attempt: hints stay available, none is shown automatically
            r.misses++;
            const lead = `<b>Not yet: ${shown} ${u}.</b> `;
            if (j.reason === 'unit') return say(false, `That unit is ${esc(j.unit)}; this answer is in ${u}.`);
            if (j.reason === 'precision') return say(false, `<b>Not precise enough: ${shown} ${u}.</b> ${p.precision.dp != null ? `Give it to ${p.precision.dp} decimal places, as the question asks.` : 'This value comes out exactly; enter it without rounding.'}`);
            if (j.reason === 'mistake') {
                r.slips.push(j.mistake.id);
                const c = confirmedBy(j.mistake.id);
                if (c) return say(false, `${lead}Earlier you chose ${esc(c.tex || c.text)}, and this is the value that relation gives. ${esc(j.mistake.say)}`);
                if (j.nearer) return say(false, `${lead}This is nearer to the value of a possible mistake than to the expected answer: ${esc(j.mistake.say)} <span class="gd-sub">That may not be what you did; if not, a hint may help.</span>`);
                return say(false, `${lead}This value matches a possible mistake: ${esc(j.mistake.say)} <span class="gd-sub">That may not be what you did; if not, a hint may help.</span>`);
            }
            if (j.reason === 'sign') return say(false, `${lead}${p.signed && p.sign_say ? esc(p.sign_say) : 'The size is right, but the sign is not: this answer is a size, which is never negative.'}`);
            r.unrecognised.push(String(input).slice(0, 40));
            const tol = p.tolerance && (p.tolerance.modes || []).includes(judgeMode) ? p.tolerance : null;
            if (tol) return say(false, `${lead}That is ${pctText(j.pct)} from the expected answer, outside the ${tol.percent}% practice range. Check your working, or ask for a hint.`);
            return say(false, `${lead}This doesn't match a mistake we can recognise, so we can't tell where it went wrong. Check your working${mode === 'guided' || rec.help_requested ? ', or ask for a hint' : ''}.`);
        }
        function judgeChoicePart(p, pid, optId) {
            const j = QX.judgeChoice(p, optId), r = P(pid);
            if (j.kind === 'empty') { st.fb[pid] = { ok: false, html: p.multi ? 'Select at least one option.' : 'Choose one.' }; return false; }
            st.picked[pid] = optId;
            r.chosen.push(optId);
            if (r.first_try === null) r.first_try = j.kind === 'right';
            if (j.kind === 'right') { r.done = true; st.done[pid] = true; st.fb[pid] = { ok: true, html: p.multi ? 'Yes: exactly the right set.' : 'Yes.' }; return true; }
            r.misses++;
            if (p.multi) {   // say why each wrongly selected option fails, and how many right ones were left out (not which)
                const why = j.options.map(o => `<li>${esc(o.tex || o.text)}: ${esc(o.say || '')}</li>`).join('');
                st.fb[pid] = { ok: false, html: `<b>Not quite.</b>${why ? `<ul>${why}</ul>` : ''}${j.missing.length ? ` ${j.missing.length === 1 ? 'One more option is' : `${j.missing.length} more options are`} also possible.` : ''}` };
                return false;
            }
            if (j.option.slip) r.slips.push(j.option.slip);
            st.fb[pid] = { ok: false, html: `<b>Not this one.</b> ${esc(j.option.say || '')}` };
            return false;
        }

        /* ---------- outcomes ---------- */
        function finishGuided() {
            const ps = Object.values(rec.parts);
            rec.outcome = ps.some(x => x.worked) ? 'worked' : ps.some(x => x.hints) ? 'hinted' : 'independent';   // help used
            rec.close_parts = ps.filter(x => x.close).length;                                                       // beside it
            rec.exact_independent_success = rec.outcome === 'independent' && rec.close_parts === 0;
            rec.status = 'completed'; rec.finished_at = now();
        }
        function finishCheck() {
            rec.outcome = rec.first_attempt_correct ? 'first_attempt_success' : rec.help_requested || rec.steps_opened ? 'success_with_help' : 'success_after_retry';
            rec.status = 'completed'; rec.finished_at = now();
        }

        el.addEventListener('input', e => {
            if (e.target.id !== 'qb-explanation') return;
            rec.reflection = { ...(rec.reflection || {}), text:e.target.value, assessment:'self_review_only' }; save();
        });
        el.addEventListener('change', e => {
            if (!e.target.hasAttribute('data-reflection-point')) return;
            const covered=new Set((rec.reflection || {}).covered || []), k=Number(e.target.dataset.reflectionPoint);
            e.target.checked ? covered.add(k) : covered.delete(k);
            rec.reflection={...(rec.reflection || {}),covered:[...covered],assessment:'self_review_only'}; save();
        });
        el.addEventListener('click', e => {
            const b = e.target.closest('button'); if (!b || b.disabled) return;
            const pid = b.dataset.pid;
            if (b.dataset.opt) {
                const p = allParts(inst).find(x => x.pid === pid).part;
                if (p.multi) {   // toggle; judged on "Check my selection" (or "Check my answer" in a fresh question)
                    const cur = new Set(st.picked[pid] || []);
                    cur.has(b.dataset.opt) ? cur.delete(b.dataset.opt) : cur.add(b.dataset.opt);
                    st.picked[pid] = [...cur]; st.fb[pid] = null;
                    return st.view === 'check' ? drawCheck() : drawTask();
                }
                if (mode === 'check' && st.view === 'check') { st.picked[pid] = b.dataset.opt; st.fb[pid] = null; return drawCheck(); }   // chosen; judged on "Check my answer"
                const ok = judgeChoicePart(p, pid, b.dataset.opt);
                if (ok) { const s = inst.steps[st.i]; if (st.part < s.parts.length - 1) st.part++; }
                return drawTask(ok ? 'input' : null);
            }
            const s = inst.steps[st.i];
            switch (b.dataset.act) {
                case 'check-multi': {
                    const p = allParts(inst).find(x => x.pid === pid).part;
                    const ok = judgeChoicePart(p, pid, st.picked[pid] || []);
                    if (ok) { const s2 = inst.steps[st.i]; if (st.part < s2.parts.length - 1) st.part++; }
                    return drawTask(ok ? 'next' : null);
                }
                case 'hint': { const r = P(pid); st.hintsShown[pid] = (st.hintsShown[pid] || 0) + 1; r.hints++; return st.view === 'check' ? drawCheck() : drawTask(); }
                case 'worked': {
                    const r = P(pid), part = allParts(inst).find(x => x.pid === pid).part;
                    st.workedShown[pid] = true; r.worked = true;
                    if (part.kind === 'choice') { st.picked[pid] = part.options.find(o => o.correct).id; st.done[pid] = true; r.done = true; if (st.view === 'task' && st.part < s.parts.length - 1) st.part++; }
                    return st.view === 'check' ? drawCheck() : drawTask('next');
                }
                case 'next': {
                    const cur = s.parts[st.part];
                    if (cur && !st.done[cur.id]) { st.done[cur.id] = true; P(cur.id).done = true; if (cur.kind === 'number') st.typed[cur.id] = String(QX.round(cur.value, cur.precision.dp != null ? cur.precision.dp : 6)); if (st.part < s.parts.length - 1) { st.part++; return drawTask('input'); } }
                    if (!s.parts.every(p => st.done[p.id])) return drawTask('input');
                    if (st.i < inst.steps.length - 1) { st.i++; st.part = 0; return drawTask('title'); }
                    if (mode === 'guided') finishGuided(); else finishCheck();
                    st.view = 'review'; return drawReview(true);
                }
                case 'submit': {
                    const parts = checkParts(inst);
                    const results = parts.map(({ part, pid: id }) => {
                        if (st.done[id]) return true;
                        if (part.kind === 'choice') return st.picked[id] ? judgeChoicePart(part, id, st.picked[id]) : (st.fb[id] = { ok: false, html: 'Choose one first.' }, false);
                        const input = el.querySelector(`form[data-pid="${CSS.escape(id)}"] input`).value;
                        return judgeNumberPart(part, id, input);
                    });
                    // A wrong first response counts even when other boxes are blank. Empty/unreadable inputs do not.
                    // Use the recorded first results, never the corrected values on a later submission.
                    if (rec.first_attempt_correct === null && !rec.help_requested) {
                        const firstResults = parts.map(({ pid: id }) => (rec.parts[id] || {}).first_try);
                        if (firstResults.some(result => result === false)) rec.first_attempt_correct = false;
                        else if (firstResults.every(result => result === true)) rec.first_attempt_correct = true;
                    }
                    if (results.every(Boolean)) { finishCheck(); }
                    return drawCheck('input');
                }
                // help before any answer: there is no independent attempt (first_attempt_correct stays null)
                case 'help': rec.help_requested = true; return drawCheck();
                case 'open-steps':
                    rec.steps_opened = true; rec.help_requested = true; st.stepsMode = true; st.view = 'task'; st.i = 0; st.part = 0;
                    return drawTask('title');
                case 'finish': st.view = 'review'; return drawReview(true);
                case 'fresh': return opts.onFresh && opts.onFresh(inst, rec);
                case 'again': {
                    rec = newRecord(inst, mode, rec.from_record);
                    st = { i: 0, part: 0, view: mode === 'check' ? 'check' : 'task', fb: {}, typed: {}, hintsShown: {}, workedShown: {}, picked: {}, done: {}, own: {} };
                    return draw('title');
                }
            }
        });
        el.addEventListener('submit', e => {
            e.preventDefault();
            const f = e.target.closest('form[data-pid]'); if (!f || mode === 'check' && st.view === 'check') return;
            const pid = f.dataset.pid, p = allParts(inst).find(x => x.pid === pid).part;
            const ok = judgeNumberPart(p, pid, f.querySelector('input').value);
            if (ok) { const s = inst.steps[st.i]; if (st.part < s.parts.length - 1) st.part++; }
            drawTask(ok ? 'next' : 'input');
        });
        el.addEventListener('keydown', e => {   // Enter in a fresh-question box checks the answer(s)
            if (e.key === 'Enter' && e.target.matches('.gd-in') && st.view === 'check') { e.preventDefault(); const b = el.querySelector('[data-act="submit"]'); if (b) b.click(); }
        });

        function draw(focus) { if (st.view === 'review') drawReview(focus); else if (st.view === 'check') drawCheck(focus); else drawTask(focus); }
        draw();
        return { record: () => rec, focus() { const t = el.querySelector('#qb-task-title, .gd-in, .qb-opt'); if (t) t.focus(); } };
    }

    // a conceptual fresh check asks only some of the guided questions: say so, rather than the full three-part ask
    const askFor = (inst, mode) => (mode === 'check' && inst.kind === 'concept_choice'
        ? `At P, answer the ${inst.check_parts.length === 2 ? 'two questions' : 'question'} below.` : inst.question.ask);

    function figLabel(inst) {
        const f = inst.figure;
        const labels = { vectors:'Vector diagram with the stated axes and directions.', river:'River crossing diagram showing the banks and current.', component_grid:'A vector from the origin to an endpoint with labelled coordinates in metres.', route_grid:'The route through labelled coordinates, in metres.', velocity_graph:'Vertical velocity in metres per second versus elapsed time in seconds.' };
        if (labels[f.type]) return labels[f.type];
        if (f.type === 'launch') return 'A launch from level ground: the launch velocity u at an angle θ above the horizontal, and the path back down to the same level.';
        if (f.type === 'projectile_point') return `The path of a ball thrown to the ${f.travel}, from level ground. Arrowheads show the direction of travel. P is marked ${inst.question.stem.match(/P marks its position ([^.]*)/)[1]}.`;
        return f.type === 'ucm_point' ? `A circular track seen from above, with its centre marked. The car moves ${f.sense}; arrowheads show the direction of travel. P marks the car's position.` : 'Diagram for the stated question.';
    }

    window.QXQBRecords = Records;
    window.QXQBSolve = { mount };
})();
