/* Solution studio (v3): draws one solution spec as a silent, scroll-driven visual lesson.
 *
 * Spec (see experiments/solution_studio/SPEC.md):
 *   { id, subject, source, title, question, options?, answer? (0-based option index, or a list of them),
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
        const scope = {}, shown = {};   // shown: the rounded value each found quantity was written as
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
                    Object.assign(scope, r.scope); Object.assign(shown, r.shown);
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
                const want = X.evaluate(X.valueAst(Q[k])), got = shown[k] != null ? shown[k] : scope[k];   // the rounded value the working wrote
                if (got == null) problems.push(`${spec.id}: the working never finds ${k}`);
                else if (Math.abs(got - want) > 0.006 * Math.max(1, Math.abs(want))) problems.push(`${spec.id}: the working gives ${k} = ${+(got / (Q[k].unit ? X.unitFactor(Q[k].unit) : 1)).toPrecision(6)} ${Q[k].unit || ''} but the answer says ${Q[k].value}`);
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
                if (b.t === 'work') body += `<div class="wtrack"><div class="work${b.solo ? ' solo' : ''}">${b.rows.map((r, j) => `<div class="row r-${r.kind}${r.check && !r.check.ok ? ' check-bad' : ''}" style="--i:${j}">
                    ${b.solo ? '' : `<div class="lhs">${r.lhs ? k(r.lhs) : ''}</div><div class="op">${r.op ? k(r.op) : ''}</div>`}
                    <div class="rhs">${k(r.rhs, false)}</div>${r.note ? `<p class="note">${esc(r.note)}</p>` : ''}</div>`).join('')}</div></div>`;
            });
            if (s.points) body += `<ul class="points">${s.points.map(p => `<li>${rich(p)}</li>`).join('')}</ul>`;
            if (s.compare) body += `<div class="compare-wrap"><table class="compare"><thead><tr><th></th>${s.compare.cols.map(c => `<th scope="col">${rich(c)}</th>`).join('')}</tr></thead><tbody>${s.compare.rows.map(r => `<tr><th scope="row">${rich(r[0])}</th>${r.slice(1).map(c => `<td>${rich(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
            if (s.kind === 'answer' && s.answerMath) body += `<div class="answer-math">${k(s.answerMath, true)}</div>`;
            return `<li class="step k-${esc(s.kind)}" data-i="${i}" id="s${i + 1}">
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
            setTimeout(resize, 300);   // after the figure folds: more or less room for the working to hold still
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
            // a find quantity shows its value on its chip once the answer is reached
            const done = P.steps.slice(0, i + 1).some(x => x.kind === 'answer');
            host.querySelectorAll('.chip.find').forEach(ch => {
                const q = spec.q[ch.dataset.key];
                ch.classList.toggle('known', done && q.value != null);
                ch.querySelector('.v').innerHTML = done && q.value != null ? k(X.tex(q.unit ? `${q.value} "${q.unit}"` : String(q.value))) : '';
            });
            if (spec.answer != null && s.kind === 'answer') host.querySelectorAll('.options li').forEach(li => li.classList.toggle('right', [].concat(spec.answer).includes(+li.dataset.opt)));   // answer: an index, or a list for more than one right option
            let fig = null;
            for (let j = i; j >= 0 && !fig; j--) fig = P.steps[j].fig;   // a step without its own figure keeps the last one
            drawFigure(fig);
            if (focusKey) focusQuantity(focusKey), focusQuantity(focusKey);
        }
        /* The working follows the scroll. A work block holds still under the figure while each of its lines takes RANGE px of
           scroll: the line comes in, its values drop into place, an old piece shrinks into its result, a term flies to its
           new place, a pair is struck out. Its amber mark stays while it is the newest line and fades as the next one comes.
           Every movement is a paused animation whose time is set from the scroll, so scrolling back plays it backwards. */
        const RANGE = 110, T = 1000;   // px of scroll per line; one line's animations run over T (in) and T more (settle)
        const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches || !document.body.animate;
        const tracks = [...host.querySelectorAll('.wtrack')].map(el => ({ el, work: el.querySelector('.work'), rows: [...el.querySelectorAll('.row')], anims: null, pinned: false }));
        function rowAnims(tr) {
            const A = tr.rows.map(() => []);
            const add = (i, el, keys) => { const a = el.animate(keys, { duration: 2 * T, fill: 'both', easing: 'linear' }); a.pause(); A[i].push(a); };
            const box = r => [r.left + r.width / 2, r.top + r.height / 2];
            // measure in the finished layout first: an animation applies its first frame as soon as it exists
            const wide = el => { el.style.width = 'max-content'; const w = el.getBoundingClientRect().width; el.style.width = ''; return w; };
            const morphs = tr.rows.map(row => [...row.querySelectorAll('.qx-morph')].map(m => {
                const f = m.querySelector(':scope > .qx-from'), t = m.querySelector(':scope > .qx-to');
                return f && t ? { f, t, fw: wide(f), tw: t.getBoundingClientRect().width } : null;
            }).filter(Boolean));
            const flights = tr.rows.map(row => [...row.querySelectorAll('[data-mvi]')].map(to => {
                const from = tr.work.querySelector(`[data-mvo="${to.dataset.mvi}"]`);
                if (!from) return null;
                const [ax, ay] = box(from.getBoundingClientRect()), [bx, by] = box(to.getBoundingClientRect());
                return { to, from, dx: ax - bx, dy: ay - by, turn: !!to.querySelector('.qx-turn') };
            }).filter(Boolean));
            tr.rows.forEach((row, i) => {
                [...row.children].forEach(c => add(i, c, [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none', offset: 0.18 }, { opacity: 1, transform: 'none' }]));
                row.querySelectorAll('.qx-val').forEach(v => add(i, v, [{ opacity: 0, transform: 'translateY(-16px)' }, { opacity: 0, transform: 'translateY(-16px)', offset: 0.08 },
                    { opacity: 1, transform: 'none', offset: 0.3 }, { opacity: 1, transform: 'none' }]));
                // the old piece is written out in full, then closes up while its result opens in the same place
                morphs[i].forEach(({ f, t, fw, tw }) => {
                    add(i, f, [{ opacity: 1, width: `${fw}px` }, { opacity: 1, width: `${fw}px`, offset: 0.24 }, { opacity: 0, width: '0px', offset: 0.4 }, { opacity: 0, width: '0px' }]);
                    add(i, t, [{ opacity: 0, width: '0px', clipPath: 'inset(-1em 0)' }, { opacity: 0, width: '0px', clipPath: 'inset(-1em 0)', offset: 0.28 },
                        { opacity: 1, width: `${tw}px`, clipPath: 'inset(-1em 0)', offset: 0.42 }, { opacity: 1, width: `${tw}px`, clipPath: 'inset(-1em -8px)', offset: 0.43 }, { opacity: 1, width: `${tw}px`, clipPath: 'inset(-1em -8px)' }]);
                });
                row.querySelectorAll('.qx-new').forEach(n => add(i, n, [{ backgroundColor: 'transparent', boxShadow: '0 0 0 0 transparent' }, { backgroundColor: 'transparent', boxShadow: '0 0 0 0 transparent', offset: 0.3 },
                    { backgroundColor: 'var(--change)', boxShadow: '0 0 0 3px var(--change)', offset: 0.45 }, { backgroundColor: 'var(--change)', boxShadow: '0 0 0 3px var(--change)', offset: 0.6 },
                    { backgroundColor: 'transparent', boxShadow: '0 0 0 0 transparent', offset: 0.95 }, { backgroundColor: 'transparent', boxShadow: '0 0 0 0 transparent' }]));
                row.querySelectorAll('.qx-cancel').forEach(c => {
                    add(i, c, [{ backgroundColor: 'transparent' }, { backgroundColor: 'var(--accent-soft)', offset: 0.12 }, { backgroundColor: 'var(--accent-soft)', offset: 0.42 }, { backgroundColor: 'transparent', offset: 0.6 }, { backgroundColor: 'transparent' }]);
                    const line = c.querySelector('svg line');
                    if (line) add(i, line, [{ strokeDasharray: '90', strokeDashoffset: '90' }, { strokeDasharray: '90', strokeDashoffset: '90', offset: 0.2 }, { strokeDasharray: '90', strokeDashoffset: '0', offset: 0.42 }, { strokeDasharray: '90', strokeDashoffset: '0' }]);
                });
                /* a piece that moves: only one copy is ever on screen. It leaves its old place as the flier takes over there
                   (a fraction being turned over goes edge-on, and comes back as the turned one), flies on a backing so it
                   reads cleanly over the lines it crosses, and only after it lands does the old copy come back, dimmed. */
                flights[i].forEach(({ to, from, dx, dy, turn }) => {
                    const at = `translate(${dx}px, ${dy}px)`, lift = '0 0 0 3px var(--surface), 0 6px 14px -6px rgba(20, 33, 59, .45)';
                    const on = { backgroundColor: 'var(--surface)', boxShadow: lift }, off = { backgroundColor: 'transparent', boxShadow: '0 0 0 0 transparent' };
                    const go = turn ? 0.16 : 0.08;   // when it sets off
                    add(i, to, [{ opacity: 0, transform: `${at}${turn ? ' rotateX(90deg)' : ''}`, ...off }, { opacity: 0, transform: `${at}${turn ? ' rotateX(90deg)' : ''}`, ...off, offset: turn ? 0.1 : 0.06 },
                        { opacity: 1, transform: `${at} rotateX(0deg)`, ...on, offset: go }, { opacity: 1, transform: 'translate(0px, 0px) rotateX(0deg)', ...on, offset: 0.4 },
                        { opacity: 1, transform: 'none', ...off, offset: 0.46 }, { opacity: 1, transform: 'none', ...off }]);
                    add(i, from, [{ opacity: 1, transform: 'none' }, { opacity: 1, transform: 'none', offset: 0.04 },
                        { opacity: turn ? 1 : 0, transform: turn ? 'rotateX(90deg)' : 'none', offset: turn ? 0.1 : 0.06 }, { opacity: 0, transform: 'none', offset: turn ? 0.101 : 0.061 },
                        { opacity: 0, transform: 'none', offset: 0.42 }, { opacity: 0.3, transform: 'none', offset: 0.5 }, { opacity: 0.3, transform: 'none' }]);
                });
                if (i > 0) tr.rows[i - 1].querySelectorAll('.qx-gone').forEach(g => add(i, g, [{ opacity: 1 }, { opacity: 1, offset: 0.1 }, { opacity: 0.3, offset: 0.3 }, { opacity: 0.3 }]));
            });
            return A;
        }
        // size each track: a block that fits below the reading line holds still while its lines come in
        function sizeTracks(top) {
            const room = innerHeight - top - 24;
            tracks.forEach(tr => {
                if (tr.anims) tr.anims.flat().forEach(a => a.cancel());
                tr.anims = null;
                tr.el.style.height = '';
                const h = tr.work.offsetHeight;
                tr.pinned = h <= room && tr.rows.length > 1;
                tr.el.classList.toggle('pinned', tr.pinned);
                if (tr.pinned) tr.el.style.height = `${h + (tr.rows.length - 1) * RANGE}px`;
            });
        }
        function scrubRows(top) {
            const reveal = Math.max(top + 60, innerHeight * 0.78);   // a block too tall to hold still: its lines come in as they pass here
            tracks.forEach(tr => {
                if (still()) { tr.rows.forEach(r => r.classList.remove('wait')); return; }
                if (!tr.anims) { tr.el.classList.add('flying'); tr.anims = rowAnims(tr); tr.cur = tr.rows.map(() => 0); }
                const base = tr.pinned ? (top + 8 - tr.el.getBoundingClientRect().top) / RANGE + 1 : null;
                // at the very bottom of the page there is no more scroll to give: a block on screen shows all its lines
                const atEnd = innerHeight + scrollY >= document.documentElement.scrollHeight - 4 && tr.el.getBoundingClientRect().top < innerHeight;
                tr.want = tr.rows.map((row, i) => {
                    // a row is display: contents (no box of its own), so read its first cell
                    const raw = tr.pinned ? base - i : (reveal - row.firstElementChild.getBoundingClientRect().top) / RANGE;
                    const p = atEnd ? Math.max(1, raw) : raw;
                    // once scrolled to, a line's moves run to the end (T); the amber settling after it follows the scroll
                    return p <= 0.05 ? 0 : Math.max(1, Math.min(2, p)) * T;
                });
            });
            runClock();
        }
        /* The scroll decides how far the working has got; a clock carries each move through at its own pace, so a piece
           never stops half way across another line when the reader pauses. Scrolling back runs the moves backwards. */
        const SPEED = T / 650, PIC_SPEED = 1 / 700;   // a line's moves take about 0.65 s; a picture's move about 0.7 s
        let clockOn = false, lastT = 0;
        function tick(now) {
            const dt = Math.min(64, now - lastT); lastT = now;
            let busy = false;
            const toward = (cur, want, v) => { const d = want - cur; return Math.abs(d) <= v * dt ? want : cur + Math.sign(d) * v * dt; };
            tracks.forEach(tr => {
                if (!tr.anims || !tr.want) return;
                tr.anims.forEach((A, i) => {
                    if (tr.cur[i] === tr.want[i]) return;
                    tr.cur[i] = toward(tr.cur[i], tr.want[i], SPEED);
                    A.forEach(a => { a.currentTime = tr.cur[i]; });
                    if (tr.cur[i] !== tr.want[i]) busy = true;
                });
            });
            host.querySelectorAll('.mq').forEach(el => {
                const P = pics[+el.dataset.pic];
                if (!P || !P.E || P.want === undefined || P.p === P.want) return;
                P.p = toward(P.p, P.want, PIC_SPEED * Math.max(1, Math.abs(P.want - P.p)));   // several moves behind: catch up faster
                el.querySelector('.mq-art').innerHTML = P.E.draw(P.p);
                if (P.p !== P.want) busy = true;
            });
            if (busy) requestAnimationFrame(tick); else clockOn = false;
        }
        function runClock() { if (!clockOn) { clockOn = true; lastT = performance.now(); requestAnimationFrame(tick); } }

        // the reading line: just under the pinned figure on a phone, under the top bar on a wide screen
        function readTop() {
            const stage = host.querySelector('.stage'), bar = document.querySelector('.bar');
            const wide = matchMedia('(min-width: 960px)').matches, barB = bar ? bar.getBoundingClientRect().bottom : 0;
            if (wide || !stage || stage.hidden) return barB + 12;
            return Math.max(barB, stage.getBoundingClientRect().bottom) + 10;
        }
        // the reading line once the figure has stuck to the top: the room a work block gets to hold still in
        function stuckTop() {
            const stage = host.querySelector('.stage'), bar = document.querySelector('.bar');
            const barB = bar ? bar.getBoundingClientRect().bottom : 0;
            if (matchMedia('(min-width: 960px)').matches || !stage || stage.hidden) return barB + 12;
            return Math.max(barB, parseFloat(getComputedStyle(stage).top) + stage.offsetHeight) + 10;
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
                if (still()) { if (P.p !== P.E.n) { P.p = P.want = P.E.n; el.querySelector('.mq-art').innerHTML = P.E.draw(P.p); } return; }
                // scrolled a little into a move: that whole move plays (on the clock), never a frame frozen half way
                if (P.p < 0) { P.p = 0; el.querySelector('.mq-art').innerHTML = P.E.draw(0); }   // first sight: the starting picture
                const raw = Math.max(0, Math.min(P.E.n, (top - el.getBoundingClientRect().top) / PX));
                P.want = Math.min(P.E.n, Math.floor(raw) + (raw % 1 > 0.15 ? 1 : 0));
            });
            runClock();
        }

        function pick() {
            const top = readTop();
            scrubPics(top);
            scrubRows(top);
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
        // tap a step to make it the current one (its figure parts light up)
        stepEls.forEach((el, j) => el.addEventListener('click', e => { if (!e.target.closest('[data-key]')) activate(j); }));
        drawFigure(null);
        if (!hasFig && !P.chips.length) host.querySelector('.stage').hidden = true;
        // options side by side only while every one fits its half; otherwise one under another
        const fitOptions = () => host.querySelectorAll('.options').forEach(ol => {
            ol.classList.remove('one-col');
            if ([...ol.querySelectorAll('li > span')].some(sp => sp.scrollWidth > sp.clientWidth + 1)) ol.classList.add('one-col');
        });
        const resize = () => { fitOptions(); sizePics(); sizeTracks(stuckTop()); onScroll(); };
        resize();
        addEventListener('resize', resize);
        pick();
        return { prepared: P, destroy() { removeEventListener('scroll', onScroll); removeEventListener('resize', onScroll); removeEventListener('resize', resize); } };
    }

    const api = { prepare, mount, richText };
    root.QXStudio = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
