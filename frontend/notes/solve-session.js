/* Practice session for one method family, driven by stored flows (local JSON DB via experiments/solve_db/server.py).
     1 Worked example   the student walks its flow; every step is a choice, the stored answer guides (wrong → why, retry)
     2 Practice MCQs    question + options only, graded by the server
     3 Wrong answer  →  this question's own flow, the same steps as the example
     4 Check            one more question of the same method (a sibling the student has not seen) — got the flow or not
   Nothing is computed here: flows, answers and diagnoses come from the DB. */
(function () {
    'use strict';
    const V = window.QXSolveView, $ = id => document.getElementById(id);
    const { inl, esc, math } = V;
    const API = location.port === '8016' ? '' : 'http://localhost:8016';
    const store = {
        get(k, d) { try { return localStorage.getItem('qxsolve.' + k) || d; } catch (e) { return d; } },
        set(k, v) { try { localStorage.setItem('qxsolve.' + k, v); } catch (e) { /* not kept */ } }
    };
    const student = store.get('student', 'local-student-1');
    const session = (crypto.randomUUID && crypto.randomUUID()) || String(Date.now());
    const timings = [];

    async function api(path, body) {
        const t = performance.now();
        const res = await fetch(API + '/api/solve/' + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {});
        const data = await res.json();
        const server = (res.headers.get('Server-Timing') || '').match(/dur=([\d.]+)/);
        timings.push({ path: (body ? 'POST ' : 'GET ') + path.split('?')[0], total: performance.now() - t, server: server ? +server[1] : null, kb: JSON.stringify(data).length / 1024 });
        renderTimings();
        if (!res.ok) throw new Error(data.error || res.status);
        return data;
    }
    function renderTimings() {
        const el = $('timings');
        if (!el) return;
        const avg = timings.reduce((n, t) => n + t.total, 0) / timings.length;
        el.innerHTML = `<summary>API: ${timings.length} calls, average ${avg.toFixed(0)} ms</summary><table>${timings.slice(-12).reverse().map(t =>
            `<tr><td>${esc(t.path)}</td><td>${t.total.toFixed(0)} ms</td><td>server ${t.server == null ? '–' : t.server.toFixed(1) + ' ms'}</td><td>${t.kb.toFixed(1)} KB</td></tr>`).join('')}</table>`;
    }

    /* ---------- shared bits ---------- */
    const CONF = [['guess', 'Guessing'], ['fair', 'Fairly sure'], ['sure', 'Sure']];
    function card(cls, html) {
        const el = document.createElement('section');
        el.className = 'ps-card ' + cls;
        el.innerHTML = html;
        $('flowline').appendChild(el);
        math(el);
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
        return el;
    }
    // a flow drawn from the DB: the question with its phrases, then the stored moves, always "Solve along"
    function runFlow(host, view, flow) {
        return new Promise(resolve => {
            host.insertAdjacentHTML('beforeend', `<div class="sv-card ps-flow"><div class="sv-q-wrap">${V.problemHTML({ problem: view.problem, given: view.given })}</div><div class="sv-stage"></div></div>`);
            const box = host.lastElementChild;
            view.problemEl = box.querySelector('.sv-q-wrap');
            math(box);
            V.walkFlow(box.querySelector('.sv-stage'), view, flow, 'along', resolve, { end: false });
        });
    }
    // a plain exam MCQ: question and options only; the server grades it
    function mcq(host, q, mode) {
        return new Promise(resolve => {
            host.insertAdjacentHTML('beforeend', `<div class="ps-mcq"><p class="sv-problem">${inl(q.problem_text)}</p>
                <div class="sv-conf"><span>How sure will you be?</span>${CONF.map(([k, t]) => `<button type="button" class="sv-pill" data-conf="${k}">${t}</button>`).join('')}</div>
                <div class="sv-choices opts">${q.options_text.map((o, k) => `<button type="button" class="sv-choice opt" data-k="${k}"><span class="sv-l">${'ABCD'[k]}</span> ${inl(o)}</button>`).join('')}</div>
                <div class="sv-out" aria-live="polite"></div></div>`);
            const box = host.lastElementChild, t0 = performance.now();
            let conf = null, busy = false;
            math(box);
            box.addEventListener('click', async e => {
                const p = e.target.closest('[data-conf]');
                if (p) { conf = p.dataset.conf; box.querySelectorAll('[data-conf]').forEach(x => x.classList.toggle('on', x === p)); return; }
                const b = e.target.closest('.sv-choice.opt');
                if (!b || busy || box.classList.contains('answered')) return;
                busy = true;
                const r = await api('answer', { student, session, question_id: q.question_id, picked: +b.dataset.k, mode, confidence: conf, ms: Math.round(performance.now() - t0) });
                box.classList.add('answered');
                box.querySelectorAll('.sv-choice.opt').forEach(x => { x.disabled = true; });
                box.querySelector(`[data-k="${r.correct_index}"]`).classList.add('right');
                if (!r.correct) b.classList.add('wrong');
                resolve({ ...r, conf });
            });
        });
    }
    // numericals store the slip as "forgot the 2 in 2as"; theory stores the whole sentence
    const slipText = (kind, slip) => !slip ? '' : kind === 'numerical' ? `This is what you get if you ${slip}.` : slip;
    const calib = (r) => !r.conf ? '' : r.correct ? (r.conf === 'guess' ? ' A guess that worked: the flow below would make it sure.' : '')
        : r.conf === 'sure' ? ' You were sure: the most useful mistake to fix.' : '';

    /* ---------- the session ---------- */
    const results = [];
    async function start(method) {
        $('pick').hidden = true;
        $('flowline').innerHTML = '';
        results.length = 0;
        const s = await api(`session?method=${encodeURIComponent(method)}`);
        const ex = s.example;
        // 1 worked example
        const exCard = card('ps-example', `<p class="ps-kicker">Step 1 · Worked example <span class="sv-level">${esc(ex.level)}</span></p>
            <h3 class="sv-title">${esc(ex.title)}</h3><p class="sv-sub">Follow the flow. At each step pick what comes next; the saved answer guides you if you miss.</p>`);
        const exRun = await runFlow(exCard, { id: ex.example_key, kind: ex.kind || 'numerical', problem: ex.problem_text, given: ex.given, pattern: ex.pattern }, ex.flow);
        await api('flow', { student, session, example_key: ex.example_key, method_key: s.method_key, mode: 'example', asked: exRun.nAsked, first_try: exRun.firstTry, missed: exRun.missed });
        exCard.insertAdjacentHTML('beforeend', `<div class="sv-end"><p><b>${exRun.firstTry} of ${exRun.nAsked}</b> steps right first time.</p>
            ${ex.pattern ? `<p class="sv-pattern-mini"><b>The method:</b> when ${inl(ex.pattern.when)} → ${inl(ex.pattern.do)}</p>` : ''}
            <div class="sv-row"><button type="button" class="sv-btn" data-go>Practice questions →</button></div></div>`);
        math(exCard);
        await new Promise(r => exCard.querySelector('[data-go]').addEventListener('click', e => { e.currentTarget.disabled = true; r(); }, { once: true }));

        // 2 practice
        const queue = [...s.practice], used = new Set();
        let n = 0;
        while (queue.length) {
            const id = queue.shift();
            if (used.has(id)) continue;
            used.add(id);
            n++;
            const q = await api(`question?id=${id}`);
            const c = card('ps-practice', `<p class="ps-kicker">Practice ${n}</p>`);
            const r = await mcq(c, q, 'practice');
            const out = c.querySelector('.sv-out');
            const res = { question: q.problem_text, practice: r.correct, flow: null, check: null };
            results.push(res);
            if (r.correct) {
                out.innerHTML = `<div class="sv-msg ok">Right.${calib(r)}</div>`;
                if (queue.length) await nextButton(c, 'Next question →');
                continue;
            }
            // 3 wrong → the same flow on this question
            out.innerHTML = `<div class="sv-msg bad"><b>Not quite.</b> ${r.slip ? inl(slipText(q.kind, r.slip)) : 'No known slip gives that option.'}${calib(r)}
                <br>Let's go through this question with the same steps as the worked example.</div>`;
            math(out);
            // the flow carries the answers, so the server sends it only now that this question is answered
            const fl = await api(`flow?id=${q.question_id}&student=${encodeURIComponent(student)}`);
            const fr = await runFlow(c, { id: q.question_id, kind: fl.kind, problem: q.problem_text, given: fl.given }, fl.flow);
            res.flow = `${fr.firstTry}/${fr.nAsked}`;
            await api('flow', { student, session, question_id: q.question_id, method_key: q.method_key, mode: 'flow', asked: fr.nAsked, first_try: fr.firstTry, missed: fr.missed });
            // 4 check with a sibling
            const chk = await api(`check?method=${encodeURIComponent(q.method_key)}&student=${encodeURIComponent(student)}&exclude=${[...used].join(',')}&like=${encodeURIComponent(q.signature)}`);
            if (chk.none) {
                c.insertAdjacentHTML('beforeend', `<div class="sv-msg">No other question of this method is left to check with. (In the app: a new-numbers version.)</div>`);
                continue;
            }
            used.add(chk.question_id);
            const qi = queue.indexOf(chk.question_id);
            if (qi >= 0) queue.splice(qi, 1);
            c.insertAdjacentHTML('beforeend', `<p class="ps-kicker ps-check">Check: one more like it</p>`);
            const r2 = await mcq(c, chk, 'check');
            res.check = r2.correct;
            const out2 = c.lastElementChild.querySelector('.sv-out');
            out2.innerHTML = r2.correct ? `<div class="sv-msg ok"><b>You've got the flow.</b> Same method, new question, right first time.</div>`
                : `<div class="sv-msg bad"><b>Not yet.</b> ${r2.slip ? inl(slipText(chk.kind, r2.slip)) : ''} This method is marked for review: the worked example comes back next session.</div>`;
            math(out2);
            if (queue.length) await nextButton(c, 'Next question →');
        }
        summary(ex);
    }
    function nextButton(c, label) {
        c.insertAdjacentHTML('beforeend', `<div class="sv-row"><button type="button" class="sv-btn">${label}</button></div>`);
        const b = c.lastElementChild.querySelector('button');
        return new Promise(r => b.addEventListener('click', () => { b.disabled = true; r(); }, { once: true }));
    }
    async function summary(ex) {
        const p = await api(`progress?student=${encodeURIComponent(student)}`);
        const right = results.filter(r => r.practice).length;
        card('ps-summary', `<p class="ps-kicker">Session summary</p>
            <p><b>${right} of ${results.length}</b> practice questions right first time.</p>
            <table class="ps-table"><tr><th>Question</th><th>First answer</th><th>Flow</th><th>Check</th></tr>${results.map(r => `<tr>
                <td>${inl(r.question.length > 70 ? r.question.slice(0, 70) + '…' : r.question)}</td><td>${r.practice ? '✓' : '✗'}</td>
                <td>${r.flow ? `walked (${r.flow} first time)` : '–'}</td><td>${r.check == null ? '–' : r.check ? '✓ got it' : '✗ review'}</td></tr>`).join('')}</table>
            ${ex.pattern ? `<div class="sv-pattern"><span class="sv-pattern-l">Pattern card</span><p><b>When</b> ${inl(ex.pattern.when)}<br><b>→</b> ${inl(ex.pattern.do)}</p></div>` : ''}
            <details class="ps-raw"><summary>All of this student's attempts so far (from the local DB)</summary><pre>${esc(JSON.stringify(p, null, 1))}</pre></details>
            <div class="sv-row"><button type="button" class="sv-btn ghost" onclick="location.reload()">Another method</button></div>`);
    }

    async function init() {
        $('student').textContent = student;
        try {
            const methods = await api('methods');
            const groups = [...new Set(methods.map(m => m.group))];
            $('pick').innerHTML = `<p class="sv-sub">Pick a method. Each has a worked example in the notes and practice questions from the bank.</p>
                ${groups.map(g => `<p class="ps-kicker">${esc(g)}</p><div class="ps-methods">${methods.filter(m => m.group === g).map(m => `<button type="button" class="ps-method" data-m="${esc(m.method_key)}"><b>${esc(m.title)}</b>
                <span>${esc(m.level)} · ${m.practice} practice question${m.practice === 1 ? '' : 's'}</span><code>${esc(m.method_key)}</code></button>`).join('')}</div>`).join('')}`;
            $('pick').addEventListener('click', e => { const b = e.target.closest('[data-m]'); if (b) start(b.dataset.m).catch(err => card('', `<p class="sv-msg bad">${esc(err.message)}</p>`)); });
        } catch (e) {
            $('pick').innerHTML = `<p class="sv-msg bad">The local DB server is not running. Start it with <code>python experiments/solve_db/server.py</code> (${esc(e.message)}).</p>`;
        }
    }
    document.addEventListener('DOMContentLoaded', init);
})();
