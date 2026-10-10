/* "Solve it" view: draws what solve-build.js makes. Three ways into one question, then Reflect.
     Watch        every step shown, each decision as "Ask yourself: …" with its answer
     Solve along  the student makes the decisions (at most QXSolve.ASK_BUDGET); mechanical steps are shown
     Try one      numericals: the same question with new numbers (engine-made); theory: the exam MCQ. Hints on demand.
     Reflect      after answering: confidence vs result, the step that went wrong (derived, not guessed), "which step
                  decided it?", and a pattern card the student can keep in My methods.
   QXSolveView.mount(el, item, {lookup})   lookup(id) → another item (for "same method as the worked example")
   QXSolveView.renderMethods(el)           the saved pattern cards */
(function () {
    'use strict';
    // Stored flows can be rendered without loading the calculation/build engine.
    const S = window.QXSolve || { MOVE_NAMES: {}, plainText: x => String(x) }, X = window.QXExplain;
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const fixTex = s => String(s).replace(/\\text\{([^}]*)²\}/g, '\\text{$1}^{2}');
    const inl = s => esc(fixTex(s == null ? '' : s)).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/(^|[\s(“])\*([^*\s][^*]*)\*/g, '$1<i>$2</i>');
    const math = el => {
        if (typeof window.renderMathInElement !== 'function') return;
        window.renderMathInElement(el, { delimiters: [{ left: '$$', right: '$$', display: true }, { left: '$', right: '$', display: false }], throwOnError: false, trust: true, strict: 'ignore' });
    };
    const store = {
        get(k, d) { try { const v = localStorage.getItem('qxsolve.' + k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
        set(k, v) { try { localStorage.setItem('qxsolve.' + k, JSON.stringify(v)); } catch (e) { /* private mode: not kept */ } }
    };
    const L = 'ABCDE';
    const NAMES = S.MOVE_NAMES;

    /* ---------- shared pieces ---------- */
    function problemHTML(item) {
        const text = item.problem, marks = [];
        (item.given || []).forEach((g, i) => {
            if (!g.from) return;
            // a generated question's phrase carries LaTeX; the stored question text is plain
            const from = text.includes(g.from) ? g.from : S.plainText(g.from);
            const at = text.indexOf(from);
            if (at >= 0 && !marks.some(m => at < m.end && at + from.length > m.at)) marks.push({ at, end: at + from.length, g: i });
        });
        marks.sort((a, b) => a.at - b.at);
        let out = '', pos = 0;
        marks.forEach(m => { out += inl(text.slice(pos, m.at)) + `<span class="sv-ph" data-g="${m.g}">${inl(text.slice(m.at, m.end))}</span>`; pos = m.end; });
        out += inl(text.slice(pos));
        let extra = '';
        if (item.kind === 'assertion_reason') extra = `<div class="sv-ar"><p><b>Assertion (A):</b> ${inl(item.assertion)}</p><p><b>Reason (R):</b> ${inl(item.reason)}</p></div>`;
        if (item.kind === 'statements') extra = `<ol class="sv-stmts" type="i">${item.statements.map(s => `<li>${inl(s.text)}</li>`).join('')}</ol>`;
        return `<p class="sv-problem">${out}</p>${extra}`;
    }
    function askHTML(ask, id, turn = 'Your turn') {
        if (ask.type === 'value_match') return `<div class="sv-ask sv-value-match" data-ask="${id}"><label><span>${inl(ask.prompt)}</span><select data-value-match aria-label="${esc(ask.accessible_label)}"><option value="">Choose a value</option>${ask.choices.map((text,k)=>`<option value="${k}">${esc(text.replace(/\^2/g,'²').replace(/\^3/g,'³'))}</option>`).join('')}</select></label><p class="sv-fb" aria-live="polite"></p></div>`;
        if (ask.type === 'numeric') return `<div class="sv-ask" data-ask="${id}"><p class="sv-q"><span class="sv-turn">${turn}</span> ${inl(ask.prompt)}</p><div class="sv-number-row"><input class="sv-number" type="text" inputmode="decimal" aria-label="${esc(ask.prompt)}" autocomplete="off"><span>${esc(ask.unit || '')}</span><button type="button" class="sv-btn" data-number-check>Check</button></div><p class="sv-fb" aria-live="polite"></p>${hintHTML(ask)}</div>`;
        return `<div class="sv-ask" data-ask="${id}"><p class="sv-q"><span class="sv-turn">${turn}</span> ${inl(ask.prompt)}</p>
            <div class="sv-choices">${ask.choices.map((c, k) => `<button type="button" class="sv-choice" data-k="${k}"${ask.multi ? ' aria-pressed="false"' : ''}>${inl(c)}</button>`).join('')}</div>${ask.multi ? '<button type="button" class="sv-btn" data-multi-check>Check selection</button>' : ''}
            <p class="sv-fb" aria-live="polite"></p>${hintHTML(ask)}</div>`;
    }
    function hintHTML(ask) {
        return ask.hints && ask.hints.length ? '<button type="button" class="sv-btn ghost" data-ask-hint>Hint</button><div class="sv-ask-hints" aria-live="polite"></div>' : '';
    }
    function wireHints(box, ask) {
        let used = 0;
        box.addEventListener('click', e => {
            const b = e.target.closest('[data-ask-hint]');
            if (!b || box.classList.contains('solved')) return;
            const hints = ask.hints || [];
            if (used >= hints.length) return;
            box.querySelector('.sv-ask-hints').insertAdjacentHTML('beforeend', `<p>${inl(hints[used++])}</p>`);
            b.disabled = used >= hints.length; math(box);
        });
        return () => used;
    }
    // Shared numeric entry for stored practice flows and independent questions.
    // Converts units and compares supplied answers; it does not solve physics.
    const unitKey = s => String(s || '').trim().toLowerCase().replace(/²/g, '^2').replace(/⁻¹/g, '^-1').replace(/\s+/g, '').replace(/\*\*/g, '^');
    const entryUnits = {
        '': ['1', 1], '1': ['1', 1],
        m: ['length', 1], metre: ['length', 1], metres: ['length', 1], meter: ['length', 1], meters: ['length', 1], km: ['length', 1000], cm: ['length', .01], mm: ['length', .001],
        s: ['time', 1], sec: ['time', 1], seconds: ['time', 1], ms: ['time', .001], min: ['time', 60], h: ['time', 3600],
        'm/s': ['speed', 1], 'km/h': ['speed', 1 / 3.6], 'cm/s': ['speed', .01],
        'm/s^2': ['acceleration', 1], 'cm/s^2': ['acceleration', .01],
        n: ['force', 1], kn: ['force', 1000], deg: ['angle', 1], '°': ['angle', 1],
        'rad/s': ['angular_speed', 1], 's^-1': ['angular_speed', 1], 'm^-1': ['inverse_length', 1], '1/m': ['inverse_length', 1]
    };
    function parseNumberEntry(raw, unit = '') {
        const text = String(raw).trim().replace(/[−–]/g, '-');
        const token = '[+-]?(?:[\\d,]+(?:\\.\\d*)?|\\.\\d+)(?:e[+-]?\\d+)?';
        const match = text.match(new RegExp('^(' + token + ')(?:\\s*/\\s*(' + token + '))?\\s*([^\\d]*.*)?$', 'i'));
        if (!match) return {error: 'format'};
        const number = s => {
            if (!s.includes(',')) return Number(s);
            if (!/^[+-]?(?:\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3})(?:\.\d*)?(?:e[+-]?\d+)?$/i.test(s)) return NaN;
            return Number(s.replace(/,/g, ''));
        };
        const numerator = number(match[1]), denominator = match[2] ? number(match[2]) : 1;
        if (!Number.isFinite(numerator) || !Number.isFinite(denominator) || denominator === 0) return {error: 'format'};
        const expected = entryUnits[unitKey(unit)], written = (match[3] || '').trim();
        if (!expected) return {error: 'setting'};
        const supplied = written ? entryUnits[unitKey(written)] : expected;
        if (!supplied || supplied[0] !== expected[0]) return {error: 'unit'};
        const value = numerator / denominator * supplied[1] / expected[1];
        return Number.isFinite(value) ? {value} : {error: 'format'};
    }
    function gradeNumber(raw, ask, mode = 'guided') {
        if (!Number.isFinite(ask.expected) || !Number.isInteger(ask.dp) || ask.dp < 0 || ask.dp > 8) return {outcome: 'retry', reason: 'setting'};
        const parsed = parseNumberEntry(raw, ask.unit);
        if (parsed.error) return {outcome: 'retry', reason: parsed.error};
        const x = parsed.value, expected = ask.expected, rounded = n => Number(n.toFixed(ask.dp));
        const pct = expected === 0 ? null : Math.abs(x - expected) / Math.abs(expected) * 100;
        const detail = {value: x, percentage_difference: pct};
        if (rounded(x) === rounded(expected)) return {...detail, outcome: 'correct', reason: 'value'};
        if (expected !== 0 && x !== 0 && Math.sign(x) !== Math.sign(expected)) return {...detail, outcome: 'retry', reason: 'sign'};
        const mistake = (ask.mistakes || []).find(m => {
            if (!Number.isFinite(m.value)) return false;
            const delta = Math.abs(x - m.value), distance = Math.abs(m.value - expected);
            const margin = Math.min(Math.max(.5 * 10 ** -ask.dp, Math.abs(m.value) * .001), distance / 2);
            return delta <= margin + 1e-10 && delta < Math.abs(x - expected);
        });
        if (mistake) return {...detail, outcome: 'retry', reason: 'mistake', mistake};
        if (mode === 'guided') {
            const nearZero = Math.abs(expected) <= (ask.near_zero_below || 0);
            const close = nearZero ? Number.isFinite(ask.absolute_tolerance) && Math.abs(x - expected) <= ask.absolute_tolerance
                : ask.practice_percent > 0 && pct !== null && pct <= ask.practice_percent + 1e-9;
            if (close) return {...detail, outcome: 'close', reason: 'practice_tolerance'};
        }
        return {...detail, outcome: 'retry', reason: 'value'};
    }
    function wireNumber(box, ask, onRight) {
        let tries = 0;
        const history = [];
        const hintCount = wireHints(box, ask), input = box.querySelector('.sv-number'), fb = box.querySelector('.sv-fb');
        const finish = (outcome, raw, result = {}) => {
            box.classList.add('solved'); input.disabled = true; box.querySelector('[data-number-check]').disabled = true;
            onRight(outcome === 'correct' && tries === 0 && hintCount() === 0, {type: 'numeric', target: ask.target, outcome, entered: raw, expected: ask.expected, misses: tries, hints: hintCount(), history, ...result});
        };
        const check = () => {
            if (box.classList.contains('solved')) return;
            const raw = input.value.trim(), unit = ask.unit || '';
            const result = gradeNumber(raw, ask);
            history.push({entered: raw, outcome: result.outcome, reason: result.reason, value: result.value, percentage_difference: result.percentage_difference});
            if (result.outcome !== 'retry') {
                fb.className='sv-fb ok';
                fb.textContent = result.outcome === 'close' ? `Close enough to continue${result.percentage_difference === null ? '' : ' (' + result.percentage_difference.toFixed(1) + '% difference)'}. Use the reference value ${ask.expected.toFixed(ask.dp)} ${unit} from here.` : 'Correct.';
                finish(result.outcome, raw, {reason: result.reason, percentage_difference: result.percentage_difference});
            } else {
                tries++;fb.className='sv-fb bad';
                const messages = {setting: 'This step has an invalid answer setting.', format: 'Enter a number or fraction, with an optional compatible unit.', unit: 'Check the unit: this step needs ' + unit + '.', sign: 'Check the sign as well as the size.', value: 'Not yet. Check the substitution or ask for a hint.'};
                fb.innerHTML = result.reason === 'mistake' ? `Not yet. This is close to what this possible mistake gives: $${inl(result.mistake.working)}$. Check whether that was your method.` : inl(messages[result.reason]);
                if (tries >= 2 && result.reason !== 'setting') fb.insertAdjacentHTML('beforeend', ' <button type="button" class="sv-link" data-number-show>Show me</button>');
                math(fb);
            }
        };
        box.addEventListener('click',e=>{
            if(e.target.closest('[data-number-check]'))check();
            if(e.target.closest('[data-number-show]') && !box.classList.contains('solved')) {
                input.value = ask.expected.toFixed(ask.dp); fb.className = 'sv-fb'; fb.textContent = 'Shown. Follow the worked calculation below.';
                finish('shown', history.at(-1)?.entered || '', {reason: 'worked_step'});
            }
        });
        input.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();check();}});
    }
    function selfAsk(ask) { if (ask.type === 'numeric') return `<p class="sv-self">${inl(ask.prompt)} <b>${ask.expected.toFixed(ask.dp)} ${esc(ask.unit || '')}</b></p>`; return `<p class="sv-self"><span class="sv-selfl">Ask yourself</span> ${inl(ask.prompt)} <b class="sv-self-a">${inl((ask.multi ? ask.answer.map(k=>ask.choices[k]) : [ask.choices[ask.answer]]).join(' · '))}</b></p>`; }
    // one asked decision: right → onRight(firstTry); wrong → its reason; two misses → "Show me"
    function wireAsk(box, ask, onRight) {
        if (ask.type === 'numeric') return wireNumber(box, ask, onRight);
        if (ask.type === 'value_match') {
            const select=box.querySelector('[data-value-match]'),fb=box.querySelector('.sv-fb'),history=[];
            let misses=0;
            const finish=shown=>{
                box.classList.add('solved');select.disabled=true;select.value=String(ask.answer);
                fb.className='sv-fb ok';fb.textContent=shown?'Shown.':'✓';
                onRight(!shown&&misses===0,{type:'choice',target:ask.target,outcome:shown?'shown':'correct',misses,hints:0,history});
            };
            select.addEventListener('change',()=>{
                if(box.classList.contains('solved')||select.value==='')return;
                const entered=Number(select.value),correct=entered===ask.answer;
                history.push({entered,outcome:correct?'correct':'retry'});
                if(correct)finish(false);
                else{misses++;fb.className='sv-fb bad';fb.innerHTML='Try another value.'+(misses>=2?' <button type="button" class="sv-link" data-value-show>Show me</button>':'');}
            });
            box.addEventListener('click',e=>{if(e.target.closest('[data-value-show]')&&!box.classList.contains('solved'))finish(true);});
            return;
        }
        if (ask.multi === true) {
            const hints = wireHints(box, ask), selected = new Set(), history = []; let misses = 0;
            const fb = box.querySelector('.sv-fb');
            const finish = shown => {
                box.classList.add('solved'); box.querySelectorAll('button').forEach(b=>b.disabled=true);
                box.querySelectorAll('.sv-choice').forEach(b=>{b.classList.toggle('right',ask.answer.includes(Number(b.dataset.k)));});
                fb.className='sv-fb ok'; fb.textContent=shown?'Shown. Read the reasoning below.':'Correct selection.';
                onRight(!shown && misses===0 && hints()===0,{type:'multi_choice',target:ask.target,outcome:shown?'shown':'correct',misses,hints:hints(),history});
            };
            box.addEventListener('click',e=>{
                if(box.classList.contains('solved'))return;
                const b=e.target.closest('.sv-choice');
                if(b){const k=Number(b.dataset.k);selected.has(k)?selected.delete(k):selected.add(k);b.setAttribute('aria-pressed',String(selected.has(k)));return;}
                if(e.target.closest('[data-multi-show]')){finish(true);return;}
                if(!e.target.closest('[data-multi-check]'))return;
                const entered=[...selected].sort((a,b)=>a-b),ok=entered.length===ask.answer.length&&entered.every(k=>ask.answer.includes(k));
                history.push({entered,outcome:ok?'correct':'retry'});
                if(ok)finish(false);else{misses++;fb.className='sv-fb bad';fb.innerHTML='Not yet. Reconsider the whole selection.'+(misses>=2?' <button type="button" class="sv-link" data-multi-show>Show me</button>':'');}
            });
            return;
        }
        const hintCount = wireHints(box, ask);
        let tries = 0; const history = [];
        const fb = box.querySelector('.sv-fb');
        box.addEventListener('click', e => {
            const b = e.target.closest('.sv-choice');
            if (b && !b.disabled && !box.classList.contains('solved')) {
                const k = +b.dataset.k;
                history.push({entered:k,outcome:k===ask.answer||(ask.also||[]).includes(k)?'correct':'retry'});
                if (k === ask.answer || (ask.also || []).includes(k)) {
                    b.classList.add('right'); box.classList.add('solved');
                    box.querySelectorAll('.sv-choice').forEach(x => { x.disabled = true; });
                    fb.className = 'sv-fb ok'; fb.innerHTML = tries ? 'Right.' : 'Right, first time.';
                    onRight(tries === 0 && hintCount() === 0, {type:'choice',target:ask.target,outcome:'correct',misses:tries,hints:hintCount(),history});
                } else {
                    tries++;
                    b.classList.add('wrong'); b.disabled = true;
                    fb.className = 'sv-fb bad';
                    fb.innerHTML = inl((ask.why || [])[k] || 'Not this one. Try again.') + (tries >= 2 ? ' <button type="button" class="sv-link" data-showme>Show me</button>' : '');
                    math(fb);
                }
            } else if (e.target.closest('[data-showme]')) {
                box.querySelector(`.sv-choice[data-k="${ask.answer}"]`).classList.add('right');
                box.classList.add('solved');
                box.querySelectorAll('.sv-choice').forEach(x => { x.disabled = true; });
                fb.className = 'sv-fb'; fb.textContent = 'Shown.';
                onRight(false, {type:'choice',target:ask.target,outcome:'shown',misses:tries,hints:hintCount(),history});
            }
        });
    }
    function bar(n) {
        return `<div class="sv-bar"><span class="sv-count" aria-live="polite"></span><span class="sv-grow"></span>
            <button type="button" class="sv-btn ghost" data-all>Show all</button><button type="button" class="sv-btn" data-next>Next step →</button></div>`;
    }

    /* ---------- numerical walkthrough ---------- */
    // a phrase copied from inside \( … \) is maths without delimiters
    const quote = s => { s = String(s).replace(/\\\(([\s\S]*?)\\\)/g, (a, x) => `$${x.trim()}$`); return /\\[a-zA-Z,]/.test(s) && !/\$/.test(s) ? `$${s}$` : s; };
    function moveBody(m, i, moves) {
        switch (m.kind) {
            case 'situation': return `<p>${inl(m.ask.choices[m.ask.answer])}</p>`;
            case 'plan': return `${m.route ? `<p class="sv-sub">Route ${esc(m.route)}.</p>` : ''}<div class="sv-plan">${m.map.map((st, k) => `${k ? `<div class="sv-plan-arrow">↓ ${inl(st.needs.filter(n => n.from).map(n => `$${n.label}$`).join(', ') || 'then')} from stage ${k}</div>` : ''}
                <div class="sv-plan-stage"><span class="sv-plan-n">Stage ${k + 1}</span> find $${st.label}$ with $${st.latex}$
                ${st.say ? `<span class="sv-plan-say">${inl(st.say)}</span>` : ''}
                <div class="sv-needs">${st.needs.map(n => `<span class="sv-need${n.from ? ' from' : ''}">$${n.label}$ ${n.from ? `← ${n.from}` : '✓'}</span>`).join('')}</div></div>`).join('')}</div>`;
            case 'given': return `<table class="sv-given">${m.rows.map(r => `<tr class="${r.hidden ? 'hidden-given' : ''}" data-row-g="${r.g}">
                    <td class="sv-sym">$\\htmlClass{sv sv-${r.sym}}{${r.label}}$</td><td class="sv-val">${inl(r.value)}</td>
                    <td class="sv-from">${r.from ? `“${inl(quote(r.from))}”${r.hidden ? ' <span class="sv-hid">hidden in the words</span>' : ''}` : ''}</td></tr>`).join('')}
                <tr class="sv-findrow"><td class="sv-sym">$${m.find.label}$</td><td class="sv-val">= ?</td><td class="sv-from">to find: ${esc(m.find.what)}${m.find.unit ? ` (in ${esc(m.find.unit)})` : ''}</td></tr></table>`;
            case 'units': return `<p>Put everything in <b>${esc(m.system)}</b> before the formula.</p>${m.convs.map(c => `<div class="sv-conv">${X ? X.render('unit_chain', c.chain, { inline: inl }) : `${esc(c.from)} = ${esc(c.value)}`}</div>`).join('')}`;
            case 'relation': return m.same ? `<p>Same relation as before: $${m.latex}$.</p>` : `<div class="sv-rel">$$${m.latex}$$</div><p class="sv-sub">${inl(m.name.charAt(0).toUpperCase() + m.name.slice(1))}.${m.ask && m.ask.reason ? ' ' + inl(m.ask.reason) : ''}</p>${m.rearranged ? `<p>Rearranged for the unknown: $${m.rearranged}$</p>` : ''}`;
            case 'unit_result': {
                const sub = moves.slice(i + 1).find(x => x.kind === 'substitute');
                return `<p>$${sub ? sub.units : ''}$</p><p class="sv-sub">Units multiply and divide like numbers: a unit on top cancels the same unit below.</p>`;
            }
            case 'substitute': return `<p class="sv-line">$${m.lhs} = ${m.tex}$</p>${m.units ? `<p class="sv-units"><span class="sv-lab">Units</span> $${m.units}$</p>` : ''}${m.unit_note ? `<p class="sv-units"><span class="sv-lab">Units</span> ${inl(m.unit_note)}</p>` : ''}`;
            case 'match': return `<table class="sv-given sv-match">${m.rows.map(r => `<tr class="${r.target ? 'sv-findrow' : r.hidden ? 'hidden-given' : ''}"><td class="sv-from">${r.target ? 'to find' : `“${inl(quote(r.from))}”`}</td><td class="sv-sym">$${r.label}$</td><td class="sv-val">${r.target ? '= ?' : `= ${inl(r.value)}`}</td></tr>`).join('')}</table>`;
            case 'board': return `<p class="sv-legend"><span class="sv-bk">known</span> <span class="sv-bt">wanted</span> <span class="sv-bu">not known yet</span></p>
                <ul class="sv-board">${m.rows.map(r => `<li class="${r.chosen ? 'chosen' : ''}${r.ready ? ' ready' : ''}">$${r.tex}$ <span class="sv-bnote">${r.chosen ? 'pick this: one unknown' : r.other ? 'one unknown, but another situation' : r.ready ? (r.useful ? 'one unknown: also works' : 'one unknown, but not needed') : `${r.open} unknowns`}</span></li>`).join('')}</ul>${m.say ? `<p class="sv-sub">${inl(m.say)}</p>` : ''}`;
            case 'work': return `${m.say ? `<p class="sv-sub">${inl(m.say)}</p>` : ''}${m.lines.map(l => `<p class="sv-line">$${l}$</p>`).join('')}`;
            case 'compute': return `<p class="sv-line">$${m.lhs} = ${m.result}$</p>${m.keep_exact ? `<p class="sv-tip">${inl(m.keep_exact)}</p>` : ''}
                ${m.engine && m.engine.length ? `<details class="sv-how"><summary>How the engine did it</summary><ol>${m.engine.map(t => `<li>${inl(t)}</li>`).join('')}</ol></details>` : ''}`;
            case 'check': return `<p>${inl(m.ask.choices[m.ask.answer])}</p>`;
            case 'combine': return `${m.say ? `<p class="sv-sub">${inl(m.say.charAt(0).toUpperCase() + m.say.slice(1))}:</p>` : ''}<p class="sv-line">${inl(m.text)}</p>`;
            case 'equations': return `<div class="sv-eqs">${m.eqs.map(e => `<p class="sv-eq"><span class="sv-eqn">(${e.n})</span> <span class="sv-sub">${esc(e.case)}:</span> $${e.sub}$ <span class="sv-arrow">⇒</span> $${e.line}$</p>`).join('')}</div>`;
            case 'eliminate': return `<ol class="sv-elim">${m.steps.map(t => `<li>${inl(t)}</li>`).join('')}</ol><p class="sv-line">$${m.result}$</p>`;
            case 'answer': return `<div class="sv-answer">${inl(m.text)}</div>${m.note ? `<p class="sv-sub">${inl(m.note)}</p>` : ''}`;
            case 'insight': return `<div class="sv-insight">${inl(m.text)}</div>`;
        }
        return '';
    }
    function walk(stage, item, built, mode, done, opts = {}) {
        const moves = built.moves, asks = {};
        const askOf = m => m.kind === 'given' ? (m.asks.find(a => a.key) || m.asks[0] || {}).ask : m.ask;
        const html = moves.map((m, i) => {
            const multi = m.kind === 'match' && m.rows && m.rows.length;
            const ask = multi ? { multi: m.rows.map(r => r.ask) } : askOf(m), asked = mode === 'along' && m.asked && ask;
            if (asked) asks[i] = ask;
            // Watch poses each decision as a question to ask yourself; the step below answers it
            const selfs = mode === 'watch' ? (m.kind === 'given' ? m.asks.map(a => a.ask) : multi ? [] : ask && m.kind !== 'compute' ? [ask] : []).map(a => `<p class="sv-self"><span class="sv-selfl">Ask yourself</span> ${inl(a.prompt)}</p>`).join('') : '';
            return `<section class="sv-move k-${m.kind}${asked ? ' asking' : ''}" data-i="${i}" hidden>
                <div class="sv-tag">${esc(m.tag)}${asked ? '<i class="sv-dot" title="you decide"></i>' : ''}</div>
                <div class="sv-main">${asked ? (multi ? `<div class="sv-match-asks">${m.rows.map((r, j) => askHTML(r.ask, `${i}-${j}`, m.valueMatching ? '' : j ? 'And' : 'Read it')).join('')}</div>` : askHTML(ask, i, m.kind === 'given' ? 'Read it' : 'Your turn')) : ''}${selfs}
                    <div class="sv-body"${asked && m.kind !== 'given' ? ' hidden' : ''}>${moveBody(m, i, moves)}</div></div></section>`;
        }).join('');
        stage.innerHTML = fixTex(`<div class="sv-walk ${mode}">${html}</div>${bar(moves.length)}<div class="sv-after"></div>`);
        const secs = [...stage.querySelectorAll('.sv-move')], next = stage.querySelector('[data-next]'), count = stage.querySelector('.sv-count');
        const all = stage.querySelector('[data-all]');
        let i = -1, firstTry = 0, nAsked = Object.keys(asks).length;
        const responses = [];
        const ready = k => !asks[k] || secs[k].classList.contains('solved');
        const lightPhrases = sec => sec.querySelectorAll('[data-row-g]').forEach(r => {
            if (r.classList.contains('hidden-given') && sec.classList.contains('asking') && !sec.classList.contains('solved')) return;
            const ph = item.problemEl && item.problemEl.querySelector(`.sv-ph[data-g="${r.dataset.rowG}"]`);
            if (ph) ph.classList.add('lit', r.classList.contains('hidden-given') ? 'hid' : 'plain');
        });
        const show = () => {
            const sec = secs[i];
            sec.hidden = false; sec.classList.add('now');
            secs.forEach((s, k) => { if (k !== i) s.classList.remove('now'); });
            lightPhrases(sec);
            const ok = ready(i);
            next.disabled = !ok;
            next.hidden = i === secs.length - 1;
            all.hidden = mode === 'along' || i === secs.length - 1;
            count.textContent = `Step ${i + 1} of ${secs.length}${asks[i] && !ok ? ' · your turn' : ''}`;
            if (i === secs.length - 1 && ok) finish();
            sec.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
        };
        const finish = () => {
            const after = stage.querySelector('.sv-after');
            if (after.dataset.done) return;
            after.dataset.done = '1';
            stage.querySelector('.sv-bar').classList.add('done');
            if (opts.end === false) { if (done) done({ firstTry, nAsked, missed: secs.filter(x => x.classList.contains('missed')).map(x => moves[+x.dataset.i].kind), responses }); return; }
            after.innerHTML = `<div class="sv-end">${mode === 'along' ? `<p><b>${firstTry} of ${nAsked}</b> decisions right first time.${nAsked > firstTry ? ' The ones you missed are marked in red.' : ''}</p>` : ''}
                ${item.pattern ? `<p class="sv-pattern-mini"><b>The method in one line:</b> when ${inl(item.pattern.when)} → ${inl(item.pattern.do)}</p>` : ''}
                <div class="sv-row"><button type="button" class="sv-btn" data-go="try">${item.kind === 'numerical' ? 'Try one with new numbers →' : 'Try it as an exam question →'}</button>
                ${mode === 'watch' ? '<button type="button" class="sv-btn ghost" data-go="along">Solve along</button>' : ''}</div></div>`;
            math(after);
            if (done) done({ firstTry, nAsked });
        };
        Object.entries(asks).forEach(([k, ask]) => {
            const sec = secs[k];
            const solved = (first, detail) => {
                if (detail) responses.push({step:Number(k), ...detail});
                if (first) firstTry++; else sec.classList.add('missed');
                sec.classList.add('solved');
                const body = sec.querySelector('.sv-body'); body.hidden = false;
                lightPhrases(sec);
                if (+k === i) show();
            };
            if (!Array.isArray(ask.multi)) return wireAsk(sec.querySelector('.sv-ask'), ask, solved);
            // match the givens: every row answered → the step is done (right first time only if every row was)
            const boxes = [...sec.querySelectorAll('.sv-ask')];
            let left = boxes.length, clean = true;
            boxes.forEach((box, j) => wireAsk(box, ask.multi[j], (first, detail) => { if(detail) responses.push({step:Number(k),row:j,...detail}); if (!first) clean = false; if (--left === 0) solved(clean); }));
        });
        next.addEventListener('click', () => { if (i < secs.length - 1 && ready(i)) { i++; show(); } });
        all.addEventListener('click', () => { while (i < secs.length - 1 && ready(i)) { i++; show(); } });
        math(stage);
        i = 0; show();
    }

    /* ---------- theory walkthroughs ---------- */
    // built: {answer, options, ar?, counts?, item?}; from S.build or from a stored flow. opts.end === false → done(result), no end panel
    function theoryWalk(stage, item, built, mode, done, opts = {}) {
        item = built.item || item;
        const watch = mode === 'watch';
        const ROMAN = 'i ii iii iv v vi vii viii'.split(' ');
        const judgeRow = (k, name, text, truth, why, fix, yes, no) => `<div class="sv-jrow${text ? ' stmt' : ''}${watch ? ' judged ' + (truth ? 'yes' : 'no') : ''}" data-m="${k}"><span class="sv-jname">${name ? `<b>${inl(name)}</b> ` : ''}${text ? inl(text) : ''}</span>
            <span class="sv-jbtns"><button type="button" class="sv-yn" data-v="1">${yes}</button><button type="button" class="sv-yn" data-v="0">${no}</button></span>
            <span class="sv-jwhy"${watch ? '' : ' hidden'}>${inl(why || '')}${fix ? `<span class="sv-fix"><b>Fix:</b> ${inl(fix)}</span>` : ''}</span></div>`;
        const cue = item.cue ? `<section class="sv-move k-cue" data-step="cue"><div class="sv-tag">Decode</div><div class="sv-main">
            ${watch ? `${selfAsk(item.cue)}` : askHTML(item.cue, 'cue', 'First')}</div></section>` : '';
        const later = item.cue && !watch ? 'hidden' : '';
        const note = item.note ? `<p class="sv-note">${inl(item.note)}</p>` : '';
        let body = '', rows = [];
        if (item.kind === 'eliminate') {
            rows = item.members;
            const optText = k => item.option_text ? inl(item.option_text[k]) : item.options[k].map(inl).join(' and ');
            const struckAt = k => !item.options[k].every(n => item.members.find(m => m.name === n).verdict) || (item.strike_missing && k !== built.answer);
            const yes = item.variant === 'match' ? 'Pair' : item.variant === 'statements' ? 'True' : 'Yes', no = item.variant === 'match' ? 'No pair' : item.variant === 'statements' ? 'False' : 'No';
            body = `<section class="sv-move k-members" data-step="members" ${later}><div class="sv-tag">${item.variant === 'match' ? 'Judge each pair' : item.variant === 'statements' ? 'Judge each statement' : 'Judge each item'}</div><div class="sv-main">
                    <p class="sv-q">${inl(item.member_prompt || (item.variant === 'match' ? 'Does this pair go together?' : item.variant === 'statements' ? 'True or false?' : 'Is it right?'))} <span class="sv-sub">${watch ? '' : 'Each answer strikes options; stop when one is left.'}</span></p>
                    <div class="sv-judge">${item.members.map((m, k) => judgeRow(k, m.name, m.text, m.verdict, m.why, m.fix, yes, no)).join('')}</div></div></section>
                <section class="sv-move k-options" data-step="options" ${watch ? '' : 'hidden'}><div class="sv-tag">Strike options</div><div class="sv-main">
                    <p class="sv-sub">${inl(item.method || (item.variant === 'match' ? 'A wrong pair sinks every option that has it; a right pair sinks every option that pairs that row differently.' : 'A wrong one sinks every option that has it.'))}</p>
                    <ol class="sv-opts" type="A">${item.options.map((o, k) => `<li data-o="${k}" class="${watch && struckAt(k) ? 'struck' : ''}${watch && k === built.answer ? ' win' : ''}">${optText(k)}</li>`).join('')}</ol>
                    <div class="sv-result"${watch ? '' : ' hidden'}><div class="sv-answer">Answer: (${L[built.answer]}) ${inl(built.options[built.answer])}</div>${note}</div></div></section>`;
        } else if (item.kind === 'statements') {
            rows = item.statements;
            body = `<section class="sv-move k-statements" data-step="statements" ${later}><div class="sv-tag">Judge each statement</div><div class="sv-main">
                    <div class="sv-judge">${item.statements.map((s, k) => judgeRow(k, `(${ROMAN[k]})`, s.text, s.verdict, s.why, s.fix, 'True', 'False')).join('')}</div></div></section>
                <section class="sv-move k-count" data-step="count" ${watch ? '' : 'hidden'}><div class="sv-tag">Count</div><div class="sv-main">
                    <div class="sv-answer">${item.statements.filter(s => s.verdict).length} correct → (${L[built.answer]}) ${inl(built.options[built.answer])}</div>${note}</div></section>`;
        } else if (item.kind === 'pick_one') {
            rows = item.judged;
            body = `<section class="sv-move k-statements" data-step="statements" ${later}><div class="sv-tag">Judge each option</div><div class="sv-main">
                    <p class="sv-q">True or false, each on its own. <span class="sv-sub">Decide what is asked only at the end.</span></p>
                    <div class="sv-judge">${item.options.map((o, k) => judgeRow(k, `(${L[k]})`, o, item.judged[k].verdict, item.judged[k].why, item.judged[k].fix, 'True', 'False')).join('')}</div></div></section>
                <section class="sv-move k-pick" data-step="pick" ${watch ? '' : 'hidden'}><div class="sv-tag">Pick</div><div class="sv-main">
                    <p class="sv-sub">It asks for the ${item.want ? 'correct' : '<b>incorrect</b>'} one: the only ${item.want ? 'true' : 'false'} statement.</p>
                    <div class="sv-answer">Answer: (${L[built.answer]}) ${inl(built.options[built.answer])}</div>${note}</div></section>`;
        } else if (item.kind === 'assertion_reason') {
            const gate = (k, label, text, truth, why) => `<section class="sv-move k-gate" data-step="${k}" ${watch || k === 'gate_a' ? '' : 'hidden'}><div class="sv-tag">${label}</div><div class="sv-main">
                    <p class="sv-q">${inl(text)}</p>${watch ? `<p class="sv-self"><span class="sv-selfl">Ask yourself</span> True or false? <b class="sv-self-a">${truth ? 'True' : 'False'}</b></p>` : `<div class="sv-choices tf" data-truth="${truth ? 1 : 0}"><button type="button" class="sv-choice" data-v="1">True</button><button type="button" class="sv-choice" data-v="0">False</button></div>`}
                    <p class="sv-jwhy"${watch ? '' : ' hidden'}>${inl(why)}</p></div></section>`;
            body = gate('gate_a', 'Is A true?', `**A:** ${item.assertion}`, item.a_true, item.why.a) + gate('gate_r', 'Is R true?', `**R:** ${item.reason}`, item.r_true, item.why.r);
            if (item.a_true && item.r_true) {
                const sentence = `${item.assertion.replace(/\.$/, '')}, **because** ${item.reason.charAt(0).toLowerCase()}${item.reason.slice(1)}`;
                body += `<section class="sv-move k-gate" data-step="link" ${watch ? '' : 'hidden'}><div class="sv-tag">A because R?</div><div class="sv-main">
                    <p class="sv-sub">Both are true. Now read them as one sentence:</p><p class="sv-because">${inl(sentence)}</p>
                    ${watch ? `<p class="sv-self"><span class="sv-selfl">Ask yourself</span> Does R explain A? <b class="sv-self-a">${item.explains ? 'Yes' : 'No'}</b></p>` : `<div class="sv-choices tf" data-truth="${item.explains ? 1 : 0}"><button type="button" class="sv-choice" data-v="1">Yes, R explains A</button><button type="button" class="sv-choice" data-v="0">No, R does not explain A</button></div>`}
                    <p class="sv-jwhy"${watch ? '' : ' hidden'}>${inl(item.why.link)}</p></div></section>`;
            }
            const cls = k => built.ar ? built.ar[k] : k;
            body += `<section class="sv-move k-options" data-step="options" ${watch ? '' : 'hidden'}><div class="sv-tag">Option</div><div class="sv-main">
                <table class="sv-artable"><tr><th></th><th>A</th><th>R</th><th>R explains A</th></tr>${built.options.map((o, k) => { const g = S.arGates(cls(k)); return `<tr class="${k === built.answer ? 'win' : ''}"><td>(${k + 1}) ${esc(o)}</td><td>${g[0] ? 'T' : 'F'}</td><td>${g[1] ? 'T' : 'F'}</td><td>${g[2] == null ? '–' : g[2] ? 'yes' : 'no'}</td></tr>`; }).join('')}</table>
                <div class="sv-answer">Answer: (${built.answer + 1}) ${esc(built.options[built.answer])}</div>${note}</div></section>`;
        } else if (item.kind === 'chain') {
            const cards = [...item.links.map((l, k) => ({ text: l.text, k, trap: false })), ...(item.traps || []).map((t, k) => ({ text: t.text, k, trap: true, why: t.why }))];
            const order = S.shuffle(cards, S.seeded(item.id)).map(o => o.x);
            body = `<section class="sv-move k-chain" data-step="chain"><div class="sv-tag">Build the chain</div><div class="sv-main">
                ${watch ? '' : `<p class="sv-q">Tap the steps in order, cause first. <span class="sv-sub">One card does not belong.</span></p>`}
                <ol class="sv-chain">${watch ? item.links.map(l => `<li>${inl(l.text)}</li>`).join('') : ''}</ol>
                ${watch ? (item.traps || []).map(t => `<div class="sv-trap"><s>${inl(t.text)}</s> ${inl(t.why)}</div>`).join('') : `<div class="sv-pool">${order.map(c => `<button type="button" class="sv-card-btn" data-trap="${c.trap ? 1 : 0}" data-k="${c.k}">${inl(c.text)}</button>`).join('')}</div><p class="sv-fb" aria-live="polite"></p>`}
                </div></section>
                <section class="sv-move k-write" data-step="write" ${watch ? '' : 'hidden'}><div class="sv-tag">Write it</div><div class="sv-main">
                <div class="sv-model">${inl(item.model_answer)}</div><p class="sv-sub">The bold words are the ones an examiner looks for.</p>${note}</div></section>`;
        }
        stage.innerHTML = `<div class="sv-walk ${mode}">${cue}${body}</div><div class="sv-after"></div>`;
        let firstTry = 0, nAsked = 0;
        const missed = [];
        const score = (ok, move) => { nAsked++; if (ok) firstTry++; else if (!missed.includes(move)) missed.push(move); };
        const after = stage.querySelector('.sv-after');
        const finish = () => {
            if (after.dataset.done) return;
            after.dataset.done = '1';
            if (opts.end === false) { if (done) done({ firstTry, nAsked, missed }); return; }
            after.innerHTML = `<div class="sv-end">${!watch ? `<p><b>${firstTry} of ${nAsked}</b> judgements right first time.</p>` : ''}
                ${item.pattern ? `<p class="sv-pattern-mini"><b>The method in one line:</b> when ${inl(item.pattern.when)} → ${inl(item.pattern.do)}</p>` : ''}
                <div class="sv-row"><button type="button" class="sv-btn" data-go="try">${item.kind === 'chain' ? 'Write it yourself →' : 'Try it as an exam question →'}</button>
                ${watch ? '<button type="button" class="sv-btn ghost" data-go="along">Solve along</button>' : ''}</div></div>`;
            math(after);
            if (done) done({ firstTry, nAsked });
        };
        const open = step => { const s = stage.querySelector(`[data-step="${step}"]`); if (s) { s.hidden = false; math(s); s.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } };
        math(stage);
        if (watch) { finish(); return; }
        const first = { eliminate: 'members', statements: 'statements', pick_one: 'statements', assertion_reason: 'gate_a', chain: 'chain' }[item.kind];
        if (item.cue) wireAsk(stage.querySelector('[data-ask="cue"]'), item.cue, ft => { score(ft, 'cue'); open(first); });
        // eliminate: every judgement strikes options; rows that no live option uses are not needed any more
        const lis = () => [...stage.querySelectorAll('.sv-opts li')];
        const alive = () => lis().filter(li => !li.classList.contains('struck')).map(li => +li.dataset.o);
        const strike = (k, truth) => {
            const name = item.members[k].name;
            lis().forEach(li => { const o = item.options[+li.dataset.o]; if (truth ? item.strike_missing && !o.includes(name) : o.includes(name)) li.classList.add('struck'); });
            const live = alive();
            stage.querySelectorAll('.sv-jrow:not(.judged)').forEach(r => {
                const n = item.members[+r.dataset.m].name;
                if (live.length <= 1 || !live.some(o => item.options[o].includes(n))) { r.classList.add('judged', 'skipped'); r.querySelector('.sv-jwhy').hidden = false; r.querySelector('.sv-jwhy').insertAdjacentHTML('afterbegin', '<i class="sv-skip">Not needed: no option left depends on it. </i>'); }
            });
        };
        // yes/no judgements (members, statements, pick_one options)
        stage.querySelectorAll('.sv-jrow').forEach(row => {
            row.addEventListener('click', e => {
                const b = e.target.closest('.sv-yn');
                if (!b || row.classList.contains('judged')) return;
                const k = +row.dataset.m, truth = !!rows[k].verdict, said = b.dataset.v === '1';
                row.classList.add('judged', truth ? 'yes' : 'no', said === truth ? 'got' : 'missed');
                score(said === truth, item.kind === 'eliminate' ? 'members' : 'statements');
                b.classList.add(said === truth ? 'right' : 'wrong');
                row.querySelector('.sv-jwhy').hidden = false;
                if (item.kind === 'eliminate') { open('options'); strike(k, truth); }
                if ([...stage.querySelectorAll('.sv-jrow')].every(r => r.classList.contains('judged'))) {
                    if (item.kind === 'eliminate') { lis().forEach(li => li.classList.toggle('struck', +li.dataset.o !== built.answer)); stage.querySelector(`.sv-opts li[data-o="${built.answer}"]`).classList.add('win'); stage.querySelector('.sv-result').hidden = false; math(stage.querySelector('.sv-result')); }
                    else open(item.kind === 'pick_one' ? 'pick' : 'count');
                    finish();
                }
                math(row);
            });
        });
        // true/false gates (assertion–reason)
        const gates = [...stage.querySelectorAll('.k-gate')];
        gates.forEach((g, gi) => {
            g.addEventListener('click', e => {
                const b = e.target.closest('.sv-choice'), box = g.querySelector('.tf');
                if (!b || box.classList.contains('done')) return;
                const right = b.dataset.v === box.dataset.truth;
                box.classList.add('done'); b.classList.add(right ? 'right' : 'wrong');
                if (!right) box.querySelector(`[data-v="${box.dataset.truth}"]`).classList.add('right');
                score(right, g.dataset.step);
                g.classList.add(right ? 'got' : 'missed');
                g.querySelector('.sv-jwhy').hidden = false; math(g);
                if (gates[gi + 1]) open(gates[gi + 1].dataset.step); else { open('options'); finish(); }
            });
        });
        // chain: tap in order; a trap card explains itself and is struck out
        const chain = stage.querySelector('.sv-chain'), fb = stage.querySelector('.k-chain .sv-fb');
        if (chain && item.kind === 'chain') {
            let nextK = 0;
            stage.querySelector('.sv-pool').addEventListener('click', e => {
                const c = e.target.closest('.sv-card-btn');
                if (!c || c.disabled) return;
                if (c.dataset.trap === '1') {
                    c.disabled = true; c.classList.add('trap');
                    fb.className = 'sv-fb bad'; fb.innerHTML = `<b>Trap.</b> ${inl(item.traps[+c.dataset.k].why)}`; math(fb);
                    if (!missed.includes('trap')) missed.push('trap');
                    return;
                }
                if (+c.dataset.k === nextK) {
                    const li = document.createElement('li'); li.innerHTML = c.innerHTML; chain.appendChild(li);
                    c.remove(); nextK++; fb.className = 'sv-fb ok'; fb.textContent = nextK === item.links.length ? 'Chain complete.' : 'Yes. What follows from that?';
                    score(!c.classList.contains('was-wrong'), 'chain');
                    if (nextK === item.links.length) { stage.querySelectorAll('.sv-card-btn').forEach(x => { x.disabled = true; x.classList.add('trap'); }); open('write'); finish(); }
                } else {
                    c.classList.remove('shake'); void c.offsetWidth; c.classList.add('shake', 'was-wrong');
                    fb.className = 'sv-fb bad'; fb.textContent = +c.dataset.k > nextK ? 'Not yet: something has to happen before this.' : 'That came earlier.';
                }
            });
        }
    }

    /* ---------- try one / exam question ---------- */
    const CONF = [['guess', 'Guessing'], ['fair', 'Fairly sure'], ['sure', 'Sure']];
    function hintsFor(item, built) {
        if (item.kind === 'numerical') {
            const h = [], givenMoves = built.moves.filter(m => m.kind === 'given');
            const hidden = givenMoves.flatMap(m => m.asks.map(a => `“${a.ask && item.given[a.g] ? item.given[a.g].from : ''}” → ${a.ask.choices[a.ask.answer]}`));
            const sit = built.moves.find(m => m.kind === 'situation');
            h.push({ move: 'given', text: (sit ? `${sit.ask.choices[sit.ask.answer]}. ` : '') + (hidden.length ? `Hidden in the words: ${hidden.join('; ')}.` : `Given: ${givenMoves[0].rows.map(r => `$${r.label}$ = ${r.value}`).join(', ')}; find $${givenMoves[0].find.label}$.`) });
            const rels = built.moves.filter(m => m.kind === 'relation' && !m.same);
            const units = built.moves.find(m => m.kind === 'units');
            h.push({ move: 'relation', text: `${built.moves.some(m => m.kind === 'plan') ? `Two stages: ${built.moves.find(m => m.kind === 'plan').map.map(s => `find $${s.label}$`).join(', then ')}. ` : ''}Use $${rels.map(r => r.latex).join('$, $')}$.${units ? ` First change ${units.convs.map(c => `${c.from} to ${c.to}`).join(', ')}.` : ''}` });
            const subs = built.moves.filter(m => m.kind === 'substitute'), sub = subs[subs.length - 1];
            h.push({ move: 'substitute', text: `$${sub.lhs} = ${sub.tex}$` });
            return h;
        }
        item = built.item || item;
        const first = item.cue ? item.cue.choices[item.cue.answer] : null;
        if (item.kind === 'pick_one') {
            const odd = item.judged[built.answer];
            return [{ move: 'cue', text: `It asks for the ${item.want ? 'correct' : 'incorrect'} one.` }, { move: 'statements', text: 'Mark each option true or false on its own; only then pick.' }, { move: 'statements', text: `${L[built.answer]}: ${odd.fix || odd.why}` }];
        }
        if (item.kind === 'eliminate') {
            const bad = item.members.find(m => !m.verdict);
            return [{ move: 'cue', text: first ? `It means: ${first}.` : item.member_prompt }, { move: 'members', text: item.method }, { move: 'members', text: `${bad.name}: ${bad.why}` }];
        }
        if (item.kind === 'statements') {
            const bad = item.statements.find(s => !s.verdict);
            return [{ move: 'cue', text: first ? `Look for ${first}.` : 'Judge each statement on its own.' }, { move: 'statements', text: item.pattern.do }, { move: 'statements', text: `“${bad.text}” is false. ${bad.fix}` }];
        }
        if (item.kind === 'assertion_reason') return [{ move: 'gate_a', text: item.why.a }, { move: 'gate_r', text: item.why.r }, { move: 'link', text: 'Read it as one sentence: “A, because R.” Does the because hold?' }];
        return [{ move: 'chain', text: `Start here: ${item.links[0].text}` }, { move: 'chain', text: `Name the law: ${item.pattern.do}` }, { move: 'trap', text: item.traps && item.traps[0] ? `Avoid: “${item.traps[0].text}”` : '' }];
    }

    function tryOne(stage, item, built, ctx) {
        let problem, choices, answer, tryItem = item, tryBuilt = built, label;
        if (item.kind === 'numerical' && item.practice) {
            choices = S.practiceChoices(item); answer = item.correct; problem = problemHTML(item);
            label = item.where;
        } else if (item.kind === 'numerical') {
            // "Another one" must be another question: nearby seeds can make the same change of numbers
            let t;
            for (let k = 0; k < 8; k++) {
                ctx.seed = (ctx.seed || 0) + 1;
                t = S.twin(item, ctx.seed);
                if (!t.problem || t.problem !== ctx.lastTwin) break;
            }
            if (t.problem) ctx.lastTwin = t.problem;
            if (!t.problem) { stage.innerHTML = `<p class="sv-sub">No new-number version for this one (${esc(t.reason)}).</p>`; return; }
            tryItem = t.item; tryBuilt = S.build(t.item);
            choices = t.choices; answer = t.answer; problem = `<p class="sv-problem">${inl(t.problem)}</p>`;
            label = `Same question, new numbers <span class="sv-changed">${t.changed.map(esc).join(', ')}</span>`;
        } else if (item.kind === 'chain') {
            return writeIt(stage, item, built, ctx);
        } else {
            choices = built.options.map((o, k) => ({ text: o, right: k === built.answer }));
            answer = built.answer; problem = problemHTML(item);
            label = 'Exam question';
        }
        const hints = hintsFor(tryItem, tryBuilt);
        let used = 0, conf = null;
        stage.innerHTML = `<div class="sv-try"><p class="sv-kicker">${label}</p>${item.kind === 'numerical' && !item.practice ? problem : ''}
            <div class="sv-conf"><span>How sure will you be?</span>${CONF.map(([k, t]) => `<button type="button" class="sv-pill" data-conf="${k}">${t}</button>`).join('')}</div>
            <div class="sv-choices opts">${choices.map((c, k) => `<button type="button" class="sv-choice opt" data-k="${k}"><span class="sv-l">${item.kind === 'assertion_reason' ? k + 1 : L[k]}</span> ${inl(c.text)}</button>`).join('')}</div>
            <div class="sv-hints"></div>
            <div class="sv-row"><button type="button" class="sv-btn ghost" data-hint>Hint (0 of ${hints.length})</button></div>
            <div class="sv-out" aria-live="polite"></div><div class="sv-reflect-slot"></div></div>`;
        const box = stage.querySelector('.sv-try'), out = box.querySelector('.sv-out');
        box.addEventListener('click', e => {
            const p = e.target.closest('[data-conf]');
            if (p) { conf = p.dataset.conf; box.querySelectorAll('[data-conf]').forEach(x => x.classList.toggle('on', x === p)); return; }
            if (e.target.closest('[data-hint]')) {
                if (used >= hints.length || box.classList.contains('answered')) return;
                const h = hints[used++];
                box.querySelector('.sv-hints').insertAdjacentHTML('beforeend', `<p class="sv-hint"><span class="sv-lab">Hint ${used}</span> ${inl(h.text)}</p>`);
                e.target.closest('[data-hint]').textContent = used < hints.length ? `Hint (${used} of ${hints.length})` : 'No more hints';
                math(box.querySelector('.sv-hints'));
                return;
            }
            const b = e.target.closest('.sv-choice.opt');
            if (!b || box.classList.contains('answered')) return;
            const k = +b.dataset.k;
            box.classList.add('answered');
            box.querySelectorAll('.sv-choice.opt').forEach(x => { x.disabled = true; });
            box.querySelector(`.sv-choice.opt[data-k="${answer}"]`).classList.add('right');
            const diag = S.diagnose(item, built, k, choices);
            if (!diag.right) b.classList.add('wrong');
            out.innerHTML = diag.right ? `<div class="sv-msg ok">Right.</div>` : `<div class="sv-msg bad"><b>Not quite.</b> ${inl(diag.why || '')}</div>`;
            // a new-numbers question gets its own worked answer, built from its own numbers (never the stored record's)
            if (tryItem !== item) out.insertAdjacentHTML('beforeend', twinWorked(tryBuilt));
            out.insertAdjacentHTML('beforeend', `<div class="sv-row"><button type="button" class="sv-btn" data-reflect>Reflect</button>${item.kind === 'numerical' && !item.practice ? '<button type="button" class="sv-btn ghost" data-again>Another one</button>' : ''}</div>`);
            math(out);
            out.querySelector('[data-reflect]').addEventListener('click', ev => {
                ev.currentTarget.disabled = true;
                // a twin's pattern card is the one checked against its numbers (twinTexts); the id stays the stored question's
                reflect(box.querySelector('.sv-reflect-slot'), { item: tryItem !== item ? { ...item, pattern: tryItem.pattern } : item, built: tryBuilt, right: diag.right, diag, conf, hints: hints.slice(0, used), pick: k, lookup: ctx.lookup });
            });
            const again = out.querySelector('[data-again]');
            if (again) again.addEventListener('click', () => tryOne(stage, item, built, ctx));
        });
        math(stage);
    }

    function twinWorked(b) {
        const subs = (b.moves || []).filter(m => m.kind === 'substitute'), sub = subs[subs.length - 1];
        const ans = (b.moves || []).find(m => m.kind === 'answer');
        const ins = (b.moves || []).find(m => m.kind === 'insight');
        if (!ans) return '';
        return `<div class="sv-worked" data-twin-worked><span class="sv-lab">Worked answer</span>
            ${sub ? `<p>$${sub.lhs} = ${sub.tex}$</p>` : ''}<div class="sv-answer">${inl(ans.text)}</div>${ans.note ? `<p class="sv-sub">${inl(ans.note)}</p>` : ''}
            ${ins ? `<div class="sv-insight">${inl(ins.text)}</div>` : ''}</div>`;
    }

    function writeIt(stage, item, built, ctx) {
        const hints = hintsFor(item, built);
        stage.innerHTML = `<div class="sv-try"><p class="sv-kicker">Write the answer as you would in the exam</p>
            <textarea class="sv-text" rows="5" placeholder="Explain in 3–4 lines…" aria-label="Your answer"></textarea>
            <div class="sv-row"><button type="button" class="sv-btn" data-check>Check my answer</button></div>
            <div class="sv-out" aria-live="polite"></div><div class="sv-reflect-slot"></div></div>`;
        const ta = stage.querySelector('.sv-text'), out = stage.querySelector('.sv-out');
        try { ta.value = store.get(`draft.${item.id}`, ''); } catch (e) { /* ignore */ }
        ta.addEventListener('input', () => store.set(`draft.${item.id}`, ta.value));
        stage.querySelector('[data-check]').addEventListener('click', () => {
            const t = ta.value.toLowerCase();
            if (t.trim().length < 15) { out.innerHTML = '<div class="sv-msg bad">Write a few lines first.</div>'; return; }
            const hits = item.keywords.map(k => ({ word: k.word, ok: k.any.some(a => t.includes(a.toLowerCase())) }));
            const trap = (item.traps || []).find(tr => /push(es|ed)? (him|her|the passenger|them)? ?backward/.test(t) && !/no (backward )?force|not pushed/.test(t));
            const n = hits.filter(h => h.ok).length;
            out.innerHTML = `<div class="sv-msg ${n === hits.length && !trap ? 'ok' : 'bad'}"><b>${n} of ${hits.length}</b> key ideas found.</div>
                <ul class="sv-keys">${hits.map(h => `<li class="${h.ok ? 'ok' : 'no'}">${h.ok ? '✓' : '✗'} ${esc(h.word)}</li>`).join('')}</ul>
                ${trap ? `<div class="sv-msg bad"><b>Careful:</b> ${inl(trap.why)}</div>` : ''}
                <div class="sv-model">${inl(item.model_answer)}</div>
                <div class="sv-row"><button type="button" class="sv-btn" data-reflect>Reflect</button></div>`;
            math(out);
            out.querySelector('[data-reflect]').addEventListener('click', ev => {
                ev.currentTarget.disabled = true;
                const miss = hits.filter(h => !h.ok);
                reflect(stage.querySelector('.sv-reflect-slot'), { item, built, right: !miss.length && !trap, conf: null, hints: [],
                    diag: { right: !miss.length, move: trap ? 'trap' : miss.length ? 'chain' : null, why: miss.length ? `Missing: ${miss.map(m => m.word).join(', ')}.` : '' }, lookup: ctx.lookup });
            });
        });
    }

    /* ---------- reflect ---------- */
    function reflect(slot, r) {
        const { item, built, right, diag, conf, hints } = r;
        const cal = !conf ? (right ? 'Right.' : 'Not this time.')
            : conf === 'sure' ? (right ? '<b>Sure and right.</b> This method is yours now.' : '<b>Sure but wrong.</b> The most useful kind of mistake: something you believe needs fixing. Look at the red step.')
            : conf === 'fair' ? (right ? '<b>Fairly sure and right.</b> One more try with new numbers will make it automatic.' : '<b>Fairly sure, but wrong.</b> Check the red step, then try one more.')
            : right ? '<b>Right, but a guess.</b> Read the pattern card below aloud once; it will stick.' : '<b>A guess, and wrong.</b> Go through the worked example once with Solve along, then try again.';
        const hintMoves = hints.map(h => h.move);
        const sk = built.skeleton.filter(s => s.kind !== 'answer');
        const chip = s => `<span class="sv-chip ${diag && diag.move === s.kind ? 'bad' : hintMoves.includes(s.kind) ? 'hint' : right ? 'ok' : ''}">${esc(s.name)}</span>`;
        const mirror = item.mirrors && r.lookup ? r.lookup(item.mirrors) : null;
        const mirrorBuilt = mirror ? S.build(mirror) : null;
        // which step decided it: the key move among three others
        const rnd = S.seeded(item.id + ':key');
        const keyName = NAMES[item.key_move] || item.key_move;
        const others = sk.filter(s => s.kind !== item.key_move && !['substitute', 'compute', 'count', 'write'].includes(s.kind)).map(s => s.name);
        const opts = S.shuffle([keyName, ...others.slice(0, 3)], rnd).map(o => o.x);
        const keyAsk = { prompt: 'Which step decided this question?', choices: opts, answer: opts.indexOf(keyName), why: opts.map(() => `In this question the deciding step is “${keyName}”.`) };
        const fooled = item.kind === 'statements' && diag && !diag.right;
        const saved = store.get('methods', []).some(m => m.id === item.id);
        slot.innerHTML = `<div class="sv-reflect"><h4>Reflect</h4>
            <p class="sv-cal">${cal}${hints.length ? ` You used ${hints.length} hint${hints.length > 1 ? 's' : ''}.` : ''}</p>
            ${diag && !diag.right && diag.why ? `<p class="sv-diag"><span class="sv-lab">Where it slipped</span> ${inl(diag.why)}</p>` : ''}
            <div class="sv-path"><span class="sv-path-l">Your path</span>${sk.map(chip).join('<span class="sv-arrow">→</span>')}</div>
            ${mirrorBuilt ? `<div class="sv-path mirror"><span class="sv-path-l">Worked example</span>${mirrorBuilt.skeleton.filter(s => s.kind !== 'answer').map(s => `<span class="sv-chip">${esc(s.name)}</span>`).join('<span class="sv-arrow">→</span>')}</div>
                <p class="sv-sub">Same moves as the worked example “${esc(mirror.title)}”: you just used that method on a new question.</p>` : ''}
            <p class="sv-legend"><i class="ok"></i>done <i class="hint"></i>with a hint <i class="bad"></i>where it slipped</p>
            ${fooled ? `<div class="sv-fooled"><p class="sv-q">Which statement fooled you? Tap it.</p>${item.statements.map((s, k) => `<button type="button" class="sv-choice" data-st="${k}">${inl(s.text)}</button>`).join('')}<p class="sv-fb"></p></div>` : ''}
            ${askHTML(keyAsk, 'key', 'Think')}
            ${item.pattern ? `<div class="sv-pattern"><span class="sv-pattern-l">Pattern card</span><p><b>When</b> ${inl(item.pattern.when)}<br><b>→</b> ${inl(item.pattern.do)}</p>
                <button type="button" class="sv-btn ghost" data-save ${saved ? 'disabled' : ''}>${saved ? 'In My methods' : 'Save to My methods'}</button></div>` : ''}</div>`;
        wireAsk(slot.querySelector('[data-ask="key"]'), keyAsk, () => {
            const fb = slot.querySelector('[data-ask="key"] .sv-fb');
            fb.innerHTML += item.pattern ? ` ${inl(`When ${item.pattern.when}: ${item.pattern.do}.`)}` : '';
            math(fb);
        });
        const fd = slot.querySelector('.sv-fooled');
        if (fd) fd.addEventListener('click', e => {
            const b = e.target.closest('[data-st]'); if (!b) return;
            const s = item.statements[+b.dataset.st], fb = fd.querySelector('.sv-fb');
            fb.className = 'sv-fb ' + (s.verdict ? 'bad' : 'ok');
            fb.innerHTML = s.verdict ? 'That one is actually true. Look for a swapped word in another.' : `Yes, that is false. ${inl(s.fix)}`;
            b.classList.add(s.verdict ? 'wrong' : 'right'); math(fb);
        });
        const sv = slot.querySelector('[data-save]');
        if (sv) sv.addEventListener('click', () => {
            const list = store.get('methods', []);
            if (!list.some(m => m.id === item.id)) list.push({ id: item.id, title: item.title, when: item.pattern.when, do: item.pattern.do, at: Date.now() });
            store.set('methods', list);
            sv.disabled = true; sv.textContent = 'In My methods';
            document.dispatchEvent(new CustomEvent('qxsolve:methods'));
        });
        math(slot);
        slot.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }

    function renderMethods(el) {
        const list = store.get('methods', []);
        el.innerHTML = list.length ? `<div class="sv-methods">${list.map(m => `<div class="sv-mcard"><span class="sv-pattern-l">${esc(m.title)}</span><p><b>When</b> ${inl(m.when)}<br><b>→</b> ${inl(m.do)}</p></div>`).join('')}</div>
            <button type="button" class="sv-btn ghost" data-clear-methods>Clear</button>`
            : '<p class="sv-sub">Nothing saved yet. After a Try, Reflect lets you keep the pattern card here.</p>';
        const c = el.querySelector('[data-clear-methods]');
        if (c) c.addEventListener('click', () => { store.set('methods', []); renderMethods(el); });
        math(el);
    }

    /* ---------- mount ---------- */
    function mount(el, item, opts = {}) {
        if (!S.build) throw new Error('Use walkFlow for a stored flow, or load solve-build.js before mount.');
        const built = S.build(item);
        const ctx = { lookup: opts.lookup, seed: 0 };
        const practice = item.practice;
        const modes = practice ? [['try', 'Answer it']] : [['watch', 'Watch'], ['along', 'Solve along'], ['try', item.kind === 'numerical' ? 'Try one' : item.kind === 'chain' ? 'Write it' : 'Try it']];
        el.innerHTML = `<article class="sv-card">
            <header class="sv-head"><span class="sv-where">${esc(item.where || '')}</span><span class="sv-level">${esc(item.level || '')}</span></header>
            <h3 class="sv-title">${esc(item.title || '')}</h3>
            <div class="sv-q-wrap">${problemHTML(item)}</div>
            ${built.ok ? '' : `<p class="sv-msg bad">This item does not check out: ${built.errors.map(esc).join('; ')}</p>`}
            <div class="sv-modes" role="tablist">${modes.map(([k, t]) => `<button type="button" class="sv-mode" data-mode="${k}" role="tab">${t}</button>`).join('')}</div>
            <div class="sv-stage"></div></article>`;
        item.problemEl = el.querySelector('.sv-q-wrap');
        const stage = el.querySelector('.sv-stage');
        const go = mode => {
            el.querySelectorAll('.sv-mode').forEach(b => b.classList.toggle('on', b.dataset.mode === mode));
            item.problemEl.querySelectorAll('.sv-ph').forEach(p => p.classList.remove('lit', 'hid', 'plain'));
            if (!built.ok) return;
            if (mode === 'try') tryOne(stage, item, built, ctx);
            else if (item.kind === 'numerical') walk(stage, item, built, mode);
            else theoryWalk(stage, item, built, mode);
        };
        el.addEventListener('click', e => {
            const m = e.target.closest('[data-mode]') || e.target.closest('[data-go]');
            if (m) go(m.dataset.mode || m.dataset.go);
        });
        math(el);
        go(opts.mode || (practice ? 'try' : 'along'));
        return { built, go };
    }

    // a stored flow (from the DB) drawn without rebuilding: view = {id, kind, problem, given, pattern}
    // numericals store their moves; theory stores {answer, options, ar?, counts?, item} (verdicts + reasons, read off the bank row)
    function walkFlow(stage, view, flow, mode, done, opts) {
        if (flow.theory) return theoryWalk(stage, { ...view, ...flow.theory.item }, flow.theory, mode, done, opts);
        return walk(stage, view, { moves: flow.moves }, mode, done, opts);
    }

    window.QXSolveView = { mount, renderMethods, walkFlow, problemHTML, reflect, inl, math, esc, hintsFor, twinWorked, parseNumberEntry, gradeNumber };
})();
