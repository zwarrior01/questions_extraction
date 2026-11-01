/* Solution studio (v3): draws one solution spec as a silent, scroll-driven visual lesson.
 *
 * Spec (see experiments/solution_studio/SPEC.md):
 *   { id, subject, source, title, question, options?, answer?,
 *     q: { key: {sym?, name, value?, unit?, find?, part?} },     quantities; the key is the symbol (theta_1, R_2, v_max)
 *     figure?: {tool, params},                                   pinned picture from the figure library (QXFigures)
 *     steps: [ {kind: 'given' | 'find' | 'idea' | 'formula' | 'work' | 'answer' | 'text', title?, say?, math?, lines?,
 *               points?, compare?, fig?: {params?, light?: [parts]}} ] }
 * Text may hold maths between $...$ in the QXExpr language ("$v_1 = 20 "m/s"$").
 * prepare(spec) needs no page, so the same check runs in Node (experiments/solution_studio/check_examples.js). */
(function (root) {
    'use strict';
    const X = root.QXExpr || (typeof require === 'function' ? require('../shared/qxexpr.js') : null);

    const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const KIND_LABEL = { given: 'Given', find: 'Find', idea: 'Idea', formula: 'Formula', work: 'Work it out', answer: 'Answer', text: 'Explain' };

    /* ------------------------------------------------------------------ prepare: spec -> what to draw, plus the check */
    function prepare(spec) {
        const Q = spec.q || {};
        const colour = X.colourIndex(Q);
        const problems = [];
        let checked = 0;
        const scope = {};
        Object.keys(Q).forEach(k => {
            const q = Q[k];
            if (q.value != null && !q.find) { try { scope[k] = X.evaluate(X.valueAst(q)); } catch (e) { /* words, no number */ } }
        });
        const texOf = (src, opts = {}) => {
            try { return X.tex(src, Object.assign({ q: colour }, opts)); }
            catch (e) { problems.push(`${spec.id}: ${e.message}`); return `\\text{${String(src).replace(/[\\{}$&#%~^_]/g, '')}}`; }
        };
        const symTex = k => texOf(Q[k].sym || k);
        const valueTex = q => q.value == null ? '' : texOf(q.unit ? `${q.value} "${q.unit}"` : String(q.value), { q: null });

        const steps = (spec.steps || []).map((st, si) => {
            const out = { kind: st.kind, label: st.label || KIND_LABEL[st.kind] || st.kind, title: st.title || '', say: st.say || '',
                fig: st.fig || null, points: st.points || null, compare: st.compare || null, blocks: [] };
            if (st.kind === 'given' || st.kind === 'find') {
                const keys = st.keys || Object.keys(Q).filter(k => (st.kind === 'find') === !!Q[k].find && (st.kind === 'find' || Q[k].value != null || Q[k].name));
                out.facts = keys.map(k => {
                    const q = Q[k];
                    if (!q) { problems.push(`${spec.id} step ${si + 1}: no quantity ${k}`); return null; }
                    const left = symTex(k), right = st.kind === 'find' ? '\\,?' : (q.value != null ? ` = ${valueTex(q)}` : '');
                    return { key: k, c: colour[k], tex: left + right, what: q.name || '', part: q.part || null };
                }).filter(Boolean);
                if (!out.title) out.title = st.kind === 'given' ? 'What the question tells us' : 'What we need';
            }
            if (st.math) (Array.isArray(st.math) ? st.math : [st.math]).forEach(m => out.blocks.push({ t: 'math', tex: texOf(m) }));
            if (st.lines) {
                try {
                    const r = X.chain(st.lines, Q, { q: colour, scope });
                    Object.assign(scope, r.scope);
                    r.rows.forEach(row => { if (row.check) checked++; });
                    checked += r.verified || 0;
                    r.problems.forEach(p => problems.push(`${spec.id} step ${si + 1}: ${p}`));
                    out.blocks.push({ t: 'work', rows: r.rows, solo: r.rows.every(x => !x.lhs && !x.op) });
                } catch (e) { problems.push(`${spec.id} step ${si + 1}: ${e.message}`); }
            }
            // after the written lines: the maths tools (eqmotion, long division, any figure tool with Play), through QXMathMotion
            if (st.maths) (Array.isArray(st.maths) ? st.maths : [st.maths]).forEach(m => {
                const MM = root.QXMathMotion;
                if (MM && MM.check) MM.check(m).forEach(e => problems.push(`${spec.id} step ${si + 1} maths: ${e}`));
                out.blocks.push({ t: 'mq', spec: m });
            });
            return out;
        });
        // the answer: a find quantity's worked value must match what the answer step says
        steps.filter(s => s.kind === 'answer').forEach(() => {
            Object.keys(Q).filter(k => Q[k].find && Q[k].value != null).forEach(k => {
                const want = X.evaluate(X.valueAst(Q[k]));
                if (scope[k] == null) problems.push(`${spec.id}: the working never finds ${k}`);
                else if (Math.abs(scope[k] - want) > 0.006 * Math.max(1, Math.abs(want))) problems.push(`${spec.id}: the working gives ${k} = ${+(scope[k] / (Q[k].unit ? X.unitFactor(Q[k].unit) : 1)).toPrecision(6)} ${Q[k].unit || ''} but the answer says ${Q[k].value}`);
                else checked++;
            });
        });
        const chips = Object.keys(Q).filter(k => !Q[k].hide).map(k => ({ key: k, c: colour[k], sym: symTex(k), value: valueTex(Q[k]), find: !!Q[k].find, part: Q[k].part || null, name: Q[k].name || '' }));
        return { spec, steps, chips, colour, problems, checked, texOf };
    }

    // "words with $maths$ and **bold**" -> HTML (maths inline as TeX for KaTeX)
    function richText(s, texOf, katex) {
        return String(s).split(/(\$[^$]+\$)/g).map(part => {
            if (/^\$[^$]+\$$/.test(part)) {
                const t = texOf(part.slice(1, -1));
                return katex ? katex.renderToString(t, KOPTS(false)) : esc(t);
            }
            return esc(part).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        }).join('');
    }
    const KOPTS = display => ({ displayMode: display, throwOnError: false, strict: 'ignore', output: 'htmlAndMathml',
        trust: ctx => ctx.command === '\\htmlClass' || ctx.command === '\\htmlData' });

    /* ------------------------------------------------------------------ page */
    function mount(host, spec, deps) {
        const katex = deps.katex, F = deps.figures;
        const P = prepare(spec);
        const MM = root.QXMathMotion, PX = 120, pics = [];   // maths tool pictures (see mqHTML)
        const k = (t, display) => katex.renderToString(t, KOPTS(!!display));
        const rich = s => richText(s, P.texOf, katex);
        if (P.problems.length && typeof console !== 'undefined') console.warn('Solution check:', P.problems);

        const opts = spec.options ? `<ol class="options" type="A">${spec.options.map((o, i) =>
            `<li data-opt="${i}"><b>${'ABCDEFGH'[i]}</b><span>${rich(o)}</span></li>`).join('')}</ol>` : '';
        const hasFig = !!(spec.figure && F);
        host.innerHTML = `
            <section class="qcard" aria-labelledby="qt">
                <p class="eyebrow">${esc([spec.subject, spec.source].filter(Boolean).join(' · '))}</p>
                <h1 id="qt">${esc(spec.title)}</h1>
                <p class="qtext">${rich(spec.question)}</p>${opts}
            </section>
            <aside class="stage${hasFig ? '' : ' nofig'}" aria-label="Figure and quantities">
                <div class="stage-fig" id="fig"></div>
                <div class="stage-foot">
                    <div class="chips" role="list">${P.chips.map(c => `<button type="button" role="listitem" class="chip c${c.c}${c.find ? ' find' : ''}${c.find ? '' : ' known'}" data-key="${esc(c.key)}" title="${esc(c.name)}">${k(c.sym)}<span class="v">${c.find ? '' : (c.value ? k(c.value) : '')}</span></button>`).join('')}</div>
                    <button type="button" class="fold" id="fold" aria-expanded="true">Hide figure</button>
                </div>
            </aside>
            <ol class="steps">${P.steps.map((s, i) => stepHTML(s, i)).join('')}</ol>
            <p class="foot">${P.problems.length ? `<span class="verified bad">⚠ ${P.problems.length} line(s) failed the check</span>` : `<span class="verified">✓ ${P.checked} lines checked by putting the numbers back in</span>`}</p>`;

        /* a maths tool plays with the scroll: its picture holds still under the figure while the page scrolls PX per
           move, and scrolling back rewinds it (the wrapper is as tall as the picture plus that scroll) */
        function mqHTML(m) {
            const j = pics.length, sp = Object.assign({}, m, { _id: `sq${j}` });
            let E = null, art;
            try { E = MM.engine(sp); art = E.draw(0); } catch (e) { art = `<p class="mq-err">${esc(e.message)}</p>`; }
            pics.push({ E, p: -1 });
            return `<div class="mq" data-pic="${j}"><div class="mq-pin"><div class="mq-art">${art}</div>${m.caption ? `<p class="mq-cap">${rich(m.caption)}</p>` : ''}</div></div>`;
        }

        function stepHTML(s, i) {
            let body = '';
            if (s.say) body += `<p class="say">${rich(s.say)}</p>`;
            if (s.facts) body += `<div class="facts">${s.facts.map((f, j) => `<button type="button" class="fact c${f.c}" style="--i:${j}" data-key="${esc(f.key)}"><span class="m">${k(f.tex)}</span><span class="what">${esc(f.what)}</span></button>`).join('')}</div>`;
            s.blocks.forEach(b => {
                if (b.t === 'math') body += `<div class="math-block">${k(b.tex, true)}</div>`;
                if (b.t === 'mq') body += mqHTML(b.spec);
                if (b.t === 'work') body += `<div class="work${b.solo ? ' solo' : ''}">${b.rows.map((r, j) => `<div class="row r-${r.kind}${r.check && !r.check.ok ? ' check-bad' : ''}" style="--i:${j}">
                    ${b.solo ? '' : `<div class="lhs">${r.lhs ? k(r.lhs) : ''}</div><div class="op">${r.op ? k(r.op) : ''}</div>`}
                    <div class="rhs">${k(r.rhs, false)}</div>${r.note ? `<p class="note">${esc(r.note)}</p>` : ''}</div>`).join('')}</div>`;
            });
            if (s.points) body += `<ul class="points">${s.points.map(p => `<li>${rich(p)}</li>`).join('')}</ul>`;
            if (s.compare) body += `<div class="compare-wrap"><table class="compare"><thead><tr><th></th>${s.compare.cols.map(c => `<th scope="col">${rich(c)}</th>`).join('')}</tr></thead><tbody>${s.compare.rows.map(r => `<tr><th scope="row">${rich(r[0])}</th>${r.slice(1).map(c => `<td>${rich(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
            if (s.kind === 'answer' && s.answerMath) body += `<div class="answer-math">${k(s.answerMath, true)}</div>`;
            const moving = s.blocks.some(b => b.t === 'work' && b.rows.some(r => r.moves));
            return `<li class="step k-${esc(s.kind)}" data-i="${i}" id="s${i + 1}"${moving ? ' style="--gap:1150ms"' : ''}>
                <div class="step-head"><span class="num" aria-hidden="true">${i + 1}</span>
                <div class="step-title"><span class="kind">${esc(s.label)}</span>${s.title ? `<h2>${rich(s.title)}</h2>` : ''}</div></div>
                <div class="body">${body}</div></li>`;
        }

        /* figure: drawn once, redrawn only when a step changes its params; parts lit per step */
        const figBox = host.querySelector('#fig');
        let figKey = '';
        function drawFigure(stepFig) {
            if (!hasFig) return;
            const params = Object.assign({}, spec.figure.params, stepFig && stepFig.params);
            const key = JSON.stringify(params);
            if (key !== figKey) { figBox.innerHTML = F.renderSafe(spec.figure.tool, params, { id: 'sf' }); figKey = key; }
            light(stepFig && stepFig.light);
        }
        function light(parts) {
            const svg = figBox.querySelector('svg');
            if (!svg) return;
            svg.querySelectorAll('.lit, .lit-path').forEach(el => el.classList.remove('lit', 'lit-path'));
            (parts || []).forEach(p => svg.querySelectorAll(`[data-figpart="sf:${p}"]`).forEach(el => {
                el.classList.add('lit');
                el.querySelectorAll('[data-figpart]').forEach(d => d.classList.add('lit'));
                for (let a = el.parentElement; a && a !== svg; a = a.parentElement) a.classList.add('lit-path');
            }));
            svg.classList.toggle('has-lit', !!svg.querySelector('.lit'));
        }

        /* tapping a quantity: its chip, its symbols and values in the working, and its part of the figure light up */
        let focusKey = null;
        function focusQuantity(key) {
            focusKey = focusKey === key ? null : key;
            host.querySelectorAll('.chip, .fact').forEach(el => el.classList.toggle('on', el.dataset.key === focusKey));
            host.querySelectorAll('.qx-q.glow').forEach(el => el.classList.remove('glow'));
            if (focusKey) {
                const safe = focusKey.replace(/[^A-Za-z0-9_']/g, '').replace(/'/g, 'p');
                host.querySelectorAll(`[data-q="${safe}"] .qx-q, [data-q="${safe}"].qx-q`).forEach(el => el.classList.add('glow'));
                const c = P.chips.find(x => x.key === focusKey);
                light(c && c.part ? [c.part] : (current && current.fig && current.fig.light));
            } else light(current && current.fig && current.fig.light);
        }
        host.addEventListener('click', e => {
            const t = e.target.closest('[data-key]');
            if (t) focusQuantity(t.dataset.key);
        });
        const fold = host.querySelector('#fold');
        fold.addEventListener('click', () => {
            const st = host.querySelector('.stage'), closed = st.classList.toggle('closed');
            fold.textContent = closed ? 'Show figure' : 'Hide figure';
            fold.setAttribute('aria-expanded', String(!closed));
        });

        /* the step crossing the reading line becomes active: it plays once, the figure follows it */
        const stepEls = [...host.querySelectorAll('.steps > li.step')];
        let current = null, active = -1;
        function activate(i) {
            if (i === active || i < 0) return;
            active = i;
            const s = P.steps[i];
            current = s;
            stepEls.forEach((el, j) => { el.classList.toggle('active', j === i); el.classList.toggle('seen', j < i); });
            if (!stepEls[i].classList.contains('play')) play(stepEls[i]);
            // a find quantity shows its value on its chip once the answer is reached
            const done = P.steps.slice(0, i + 1).some(x => x.kind === 'answer');
            host.querySelectorAll('.chip.find').forEach(ch => {
                const q = spec.q[ch.dataset.key];
                ch.classList.toggle('known', done && q.value != null);
                ch.querySelector('.v').innerHTML = done && q.value != null ? k(X.tex(q.unit ? `${q.value} "${q.unit}"` : String(q.value))) : '';
            });
            if (spec.answer != null && s.kind === 'answer') host.querySelectorAll('.options li').forEach(li => li.classList.toggle('right', +li.dataset.opt === spec.answer));
            let fig = null;
            for (let j = i; j >= 0 && !fig; j--) fig = P.steps[j].fig;   // a step without its own figure keeps the last one
            drawFigure(fig);
            if (focusKey) focusQuantity(focusKey), focusQuantity(focusKey);
        }
        /* play a step: CSS runs the rows, morphs and strikes; each piece that crosses "=" or joins a fraction
           flies here from where it was in the line above (data-mvo -> data-mvi), and the place it left fades */
        const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
        function play(el) {
            if (el.getAnimations) el.getAnimations({ subtree: true }).forEach(a => { if (!(typeof CSSAnimation !== 'undefined' && a instanceof CSSAnimation)) a.cancel(); });   // flights from the last play
            el.classList.remove('play'); void el.offsetWidth; el.classList.add('play');
            if (still() || !el.animate) return;
            const gap = parseFloat(getComputedStyle(el).getPropertyValue('--gap')) || 420;
            // while pieces move, lines may draw outside their own box (a line that is too wide scrolls again after)
            const rowsN = el.querySelectorAll('.row').length;
            el.classList.add('flying');
            clearTimeout(el._flyEnd);
            el._flyEnd = setTimeout(() => el.classList.remove('flying'), rowsN * gap + 1600);
            el.querySelectorAll('[data-mvi]').forEach(to => {
                const from = el.querySelector(`[data-mvo="${to.dataset.mvi}"]`), row = to.closest('.row');
                if (!from || !row) return;
                const a = from.getBoundingClientRect(), b = to.getBoundingClientRect();
                const dx = a.left + a.width / 2 - (b.left + b.width / 2), dy = a.top + a.height / 2 - (b.top + b.height / 2);
                const delay = (parseFloat(row.style.getPropertyValue('--i')) || 0) * gap + 250;
                const turn = to.querySelector('.qx-turn') ? ' rotateX(180deg)' : '';   // a fraction turned upside down flips over as it flies
                to.animate([{ transform: `translate(${dx}px, ${dy}px)`, opacity: 0 }, { transform: `translate(${dx}px, ${dy}px)`, opacity: 1, offset: 0.06 },
                    { transform: `translate(${dx / 2}px, ${dy / 2}px)${turn}`, opacity: 1, offset: 0.5 }, { transform: 'none', opacity: 1 }],
                    { duration: turn ? 1100 : 850, delay, easing: 'cubic-bezier(.3, .7, .2, 1)', fill: 'backwards' });
                from.animate([{ opacity: 1 }, { opacity: .3 }], { duration: 400, delay, fill: 'forwards' });
            });
            el.querySelectorAll('.qx-gone').forEach(g => {
                const row = g.closest('.row');
                g.animate([{ opacity: 1 }, { opacity: .3 }], { duration: 400, delay: ((parseFloat(row.style.getPropertyValue('--i')) || 0) + 1) * gap + 250, fill: 'forwards' });
            });
        }

        // the reading line: just under the pinned figure on a phone, under the top bar on a wide screen
        function readTop() {
            const stage = host.querySelector('.stage'), bar = document.querySelector('.bar');
            const wide = matchMedia('(min-width: 960px)').matches, barB = bar ? bar.getBoundingClientRect().bottom : 0;
            if (wide || !stage || stage.hidden) return barB + 12;
            return Math.max(barB, stage.getBoundingClientRect().bottom) + 10;
        }
        function sizePics() {
            host.querySelectorAll('.mq').forEach(el => {
                const P = pics[+el.dataset.pic];
                if (!P || !P.E) return;
                el.style.height = `${el.querySelector('.mq-pin').offsetHeight + P.E.n * PX}px`;
            });
        }
        function scrubPics(top) {
            host.style.setProperty('--read-top', `${Math.round(top)}px`);
            host.querySelectorAll('.mq').forEach(el => {
                const P = pics[+el.dataset.pic];
                if (!P || !P.E) return;
                const p = still() ? P.E.n : Math.max(0, Math.min(P.E.n, (top - el.getBoundingClientRect().top) / PX));
                if (Math.abs(p - P.p) < 0.004) return;
                P.p = p;
                el.querySelector('.mq-art').innerHTML = P.E.draw(p);
            });
        }

        function pick() {
            scrubPics(readTop());
            const stage = host.querySelector('.stage');
            const wide = matchMedia('(min-width: 960px)').matches;
            const line = wide ? innerHeight * 0.4 : Math.min(innerHeight * 0.8, stage.getBoundingClientRect().bottom + 90);
            let best = 0;
            stepEls.forEach((el, j) => { if (el.getBoundingClientRect().top < line) best = j; });
            if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) best = stepEls.length - 1;
            activate(best);
        }
        let ticking = false;
        const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(() => { ticking = false; pick(); }); } };
        addEventListener('scroll', onScroll, { passive: true });
        addEventListener('resize', onScroll);
        // tap a step to make it the current one; tap the current one again to play it again
        stepEls.forEach((el, j) => el.addEventListener('click', e => {
            if (e.target.closest('[data-key]')) return;
            if (j === active) play(el); else activate(j);
        }));
        drawFigure(null);
        if (!hasFig && !P.chips.length) host.querySelector('.stage').hidden = true;
        sizePics();
        addEventListener('resize', sizePics);
        pick();
        return { prepared: P, destroy() { removeEventListener('scroll', onScroll); removeEventListener('resize', onScroll); removeEventListener('resize', sizePics); } };
    }

    const api = { prepare, mount, richText };
    root.QXStudio = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
