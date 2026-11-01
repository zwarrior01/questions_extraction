/* Check-solution player: one built spec (data/<id>.json, schema qx-solution 3.x) -> a scroll-driven written solution.

   Lives in frontend/solution/ and is served like frontend/notes/. The app opens it in a web view:
   URL:  /solution/index.html?q=SECA_Q003  [&picked=2]  [&embed=1]  [&theme=dark]  [&gate=0 (tests only)]
   Data: GET /api/solutions/<id>.json (published rows of question_solutions), else data/<id>.json next to the page;
         both are what experiments/solution_player/tools/solspec.py build writes (never by hand).
   Page: question -> try-it-yourself gate (skippable) -> Given/Find -> (think first) -> numbered steps on a rail ->
         answer -> mistake / remember -> full working (folded).
   Scroll: the block that crosses the reading line becomes active, and the sticky figure shows what that point of
         the solution has used (the build decides the layers). Inside a step, scrolling reveals it piece by piece
         (reason, then each part of the formula; one piece per STEP_PX, folding back when you scroll up) while the
         step stays pinned under the figure. The newest piece lights up what it names in the figure, and the line
         under the figure says what that is. Tap any symbol, piece or part of the figure to link them. 'Next' moves
         one piece at a time.
   Theory: a 3.2 spec (any theory question: MCQ, statements, assertion-reason, match, true/false, written) uses the
         same page and scroll, with no figure. Each step is a list of explanation tools (tools.js: flowchart, cycle,
         compare, ...), and every beat of a tool is one scroll stop. A step too tall to pin under the top bar scrolls
         normally instead ('free'), and each of its tools plays its beats as it passes the reading line.
   Linked maths: a maths block may name `in` (a number written in the step, the Asked line or the question) and `out`
         (its answer exactly as written in a text line of the same step). A copy of `in` flies into the picture before
         it works, and a copy of `out` flies back into its place in the line, which stays blank until it lands
         (shared/mathmotion.js plays it; link() below marks the two places).
   Mounting: QXSolution.mount(host, spec, {inline: true}) plays a built 3.2 spec inside another page (a worked example
         in the notes): no top bar, gate or Next button; the stage pins under the host page's sticky bars; several can
         live on one page. The solution page itself mounts its one spec with page chrome (body data-page="solution").
   Host: same pattern as the notes page. Messages go to the Flutter WebView channel QXNotesHost or the parent frame:
         qx-solution:ready | :step {index,id} | :concept {video,at} | :done   (page only)
*/
(function () {
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => [...r.querySelectorAll(s)];
    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const STEP_PX = 64;   // scroll distance per revealed piece of a step

    function tellHost(msg) {
        try { if (window.parent && window.parent !== window) window.parent.postMessage(msg, '*'); } catch (e) { /* ignore */ }
        try { if (window.QXNotesHost && window.QXNotesHost.postMessage) window.QXNotesHost.postMessage(JSON.stringify(msg)); } catch (e) { /* ignore */ }
    }

    /* ---------------------------------------------------------------- TeX */
    // \htmlData{q=name}{...} (written by the build) becomes <span data-q="name">: that is the link to the figure;
    // \htmlClass{mq-src ...}{...} marks where a linked maths block takes its number from or puts its answer
    const km = (s, display) => window.katex
        ? katex.renderToString(s, { throwOnError: false, strict: 'ignore', displayMode: !!display, trust: c => c.command === '\\htmlData' || c.command === '\\htmlClass' })
        : `<code>${esc(s)}</code>`;
    const inline = t => String(t || '').split('$').map((p, i) => i % 2 ? km(p) : esc(p)).join('');

    /* ---------------------------------------------------------------- linked maths: mark the two places */
    const bareTex = v => (v == null ? v : String(v).replace(/^\$+|\$+$/g, ''));
    // where sub first occurs in a source; a whole number never matches inside a longer one (96 is not in 1960)
    function findIn(src, sub, last) {
        const whole = /^\d+$/.test(sub), ok = at => !(whole && (/\d/.test(src[at - 1] || '') || /\d/.test(src[at + sub.length] || '')));
        let at = src.indexOf(sub), found = -1;
        while (at >= 0) { if (ok(at)) { found = at; if (!last) break; } at = src.indexOf(sub, at + 1); }
        return found;
    }
    // wrap the first occurrence of tok in a "$…$" source line with \htmlClass{cls}: inside maths as it is, in words as
    // a small piece of maths; returns the new line, or null when tok is not there
    function markLine(line, tok, cls, mathsOnly, last) {
        const parts = String(line).split('$'), order = parts.map((_, i) => i);
        if (last) order.reverse();
        for (const i of order) {
            const isMath = i % 2 === 1;
            if (mathsOnly && !isMath) continue;
            const at = findIn(parts[i], tok, last);
            if (at < 0) continue;
            const wrapped = `\\htmlClass{${cls}}{${tok}}`;
            parts[i] = isMath ? parts[i].slice(0, at) + wrapped + parts[i].slice(at + tok.length)
                : `${parts[i].slice(0, at)}$${wrapped}$${parts[i].slice(at + tok.length)}`;
            return parts.join('$');
        }
        return null;
    }
    // every maths block with in/out: its answer's place in a text line of its step (only before the block), and its
    // number in a line of the step before it, else the Asked line, else the question
    let linkN = 0;
    function link(S) {
        (S.steps || []).forEach(st => (st.blocks || []).forEach((b, j) => {
            if (b.tool !== 'maths' || !b.data || (b.data.in == null && b.data.out == null)) return;
            const k = ++linkN, d = b.data, before = st.blocks.slice(0, j).filter(x => x.tool === 'text');
            const mark = (tok, cls, mathsOnly, sources, last) => {
                for (const [obj, key, idx] of sources) {
                    const line = idx == null ? obj[key] : obj[key][idx];
                    const nl = line == null ? null : markLine(line, tok, cls, mathsOnly, last);
                    if (nl != null) { if (idx == null) obj[key] = nl; else obj[key][idx] = nl; return true; }
                }
                return false;
            };
            const lines = before.flatMap(x => x.data.lines.map((_, i) => [x.data, 'lines', i]));
            if (d.out != null && mark(bareTex(d.out), `mq-dst mqd-${k}`, true, lines)) d._dst = `mqd-${k}`;
            if (d.in != null) {
                // the number to take is the newest one written: the last occurrence in the nearest line above the block, so a
                // value that appears twice (0/AB = 0) is taken from the result, never from the expression it came from
                const srcs = [...lines.slice().reverse(), [S, 'ask'], ...(S.question.stem || []).map((_, i) => [S.question, 'stem', i])];
                if (mark(bareTex(d.in), `mq-src mqs-${k}`, false, srcs, true)) d._src = `mqs-${k}`;
            }
        }));
    }

    /* ---------------------------------------------------------------- one mounted solution */
    function mount(root, spec, opts = {}) {
        const page = !opts.inline;
        const qp = page ? new URLSearchParams(location.search) : new URLSearchParams();
        const S = JSON.parse(JSON.stringify(spec)), C = S.computed, Q = C.quantities, T = S.schema_version === '3.2';
        link(S);
        let fig, blocks = [], active = -1, locked = page;
        const qsOf = el => (el.dataset.qs || '').split(' ').filter(Boolean);
        const id = name => (page ? ` id="${name}"` : '');
        const embedded = () => root.classList.contains('embed');

        function decorate(r) {
            $$('[data-q]', r).forEach(n => { const d = Q[n.dataset.q]; if (d) n.classList.add('q', 'q-' + d.role); });
        }

        /* ------------------------------------------------------------ render */
        const pieces = (chunks, done) => chunks.map(c =>
            `<span class="pc${done ? ' in' : ''}" data-qs="${esc(c.q.join(' '))}">${km('\\displaystyle ' + c.tex)}</span>`).join('');
        // a step's lines: the reason, then the formula; moves (substitute, cancel) come from the shared tool. A line may
        // instead be a maths tool ({maths: {eq: "3x = 7", …}}): its picture moves with the scroll (shared/mathmotion.js)
        const linesHtml = lines => lines.map(ln =>
            (ln.why ? `<p class="why">${inline(ln.why)}</p>` : '') + (ln.maths ? QXMathMotion.html(ln.maths) : QXMoves.eqHtml(ln.chunks, km))).join('');

        /* ------------------------------------------------------------ theory (schema 3.2, T set): explanation tools */
        const tinline = t => QXTools.inline(t);   // also links [[part|words]] to the pinned figure
        function questionHtml() {
            const q = S.question, picked = +qp.get('picked'), o = q.options || [];
            const pick = (i, body) => `<li class="${picked === i + 1 ? 'picked' : ''}"><span>(${i + 1})</span><span class="ot">${body}</span></li>`;
            const long = o.some(x => x.text.length > 28) ? ' long' : '';
            const opts = o.length ? `<ol class="opts${long}">${o.map((x, i) => pick(i, tinline(x.text))).join('')}</ol>` : '';
            const img = (q.image ? `<img class="qimg" src="${esc(q.image)}" alt="Figure for the question">` : '') + (q.figure ? `<div class="qfig">${QXTools.figureHtml(q.figure)}</div>` : '');
            if (q.type === 'true_false') return img + `<ol class="opts">${['True', 'False'].map((t, i) => pick(i, t)).join('')}</ol>`;
            const c = q.columns, col = (t, xs) => `<div><span class="lbl">${esc(t)}</span><ol>${xs.map(x => `<li><b>${esc(x.id)}</b><span>${tinline(x.text)}</span></li>`).join('')}</ol></div>`;
            return img + (c ? `<div class="cols">${col(c.left_title || 'Column I', c.left)}${col(c.right_title || 'Column II', c.right)}</div>` : '') + opts;
        }
        function askHtml() {
            return `<section class="blk given" data-fig="given">
                <div class="gf"><span class="lbl">Asked</span><span class="gv ask">${tinline(S.ask)}</span></div>
                ${S.plan ? `<p class="plan">${tinline(S.plan)}</p>` : ''}</section>`;
        }
        function toolsAnswerHtml() {
            const picked = +qp.get('picked') || 0, q = S.question, A = S.answer;
            const head = lbl => `<section class="blk answer" data-fig="final"${id('answer')}><span class="lbl">${lbl}</span>`;
            const note = A.note ? `<p class="sub">${esc(A.note_label || 'Note')}</p><p class="corr">${tinline(A.note)}</p>` : '';
            if (A.model) return head('Model answer · write it like this') + `<ol class="model">${A.model.map(t => `<li>${tinline(t)}</li>`).join('')}</ol>${note}</section>`;
            if (q.type === 'true_false') {
                const key = q.answer ? 1 : 2;
                return head('Answer') + `<div class="ans txt">${esc(A.value)}${picked ? `<span class="opt">${picked === key ? 'your pick ✓' : 'not your pick'}</span>` : ''}</div>${note}</section>`;
            }
            if (!q.options) return head('Answer') + `<div class="ans txt">${tinline(A.value)}</div>${note}</section>`;
            const key = q.answer;
            const rows = q.options.map((o, i) => ({ n: i + 1, o })).filter(r => r.o.why_wrong);
            rows.sort((a, b) => (b.n === picked) - (a.n === picked));
            return head('Answer') + `<div class="ans txt">${tinline(q.options[key - 1].text)}<span class="opt">option (${key})${picked === key ? ' · your pick ✓' : ''}</span></div>${note}
                ${rows.length ? `<p class="sub">Why not the others</p><ul class="whys">${rows.map(r => `<li class="${r.n === picked ? 'mine' : ''}">
                    <b>(${r.n})</b> ${tinline(r.o.text)}${r.n === picked ? ' <em>your pick</em>' : ''}<p class="wt">${tinline(r.o.why_wrong)}</p></li>`).join('')}</ul>` : ''}</section>`;
        }
        const toolsFullHtml = () => `<details class="full"><summary>All the steps in one place</summary>${S.steps.map(st =>
            `<div class="fw"><b>${esc(st.title)}</b>${QXTools.blocksHtml(st.blocks, { static: true })}</div>`).join('')}</details>`;

        function givenHtml() {
            return `<section class="blk given" data-fig="given">
                <div class="gf"><span class="lbl">Given</span>${C.given.map(g => `<span class="gv" data-qs="${esc(g.q.join(' '))}">${km(g.tex)}</span>`).join('')}</div>
                <div class="gf"><span class="lbl">Find</span><span class="gv find">${km(C.find)}</span></div>
                ${S.plan ? `<p class="plan">${inline(S.plan)}</p>` : ''}</section>`;
        }
        function thinkHtml() {
            const t = S.think;
            return t ? `<section class="blk think" data-fig="given"><span class="lbl">Think first</span><p class="ask">${inline(t.ask)}</p>
                <div class="picks">${t.options.map((o, i) => `<button type="button" class="pick" data-i="${i}">${esc(o)}</button>`).join('')}</div>
                <p class="reveal" hidden>${inline(t.reveal)}</p></section>` : '';
        }
        function stepsHtml() {
            let n = 0;
            return `<ol class="rail">${S.steps.map((st, i) => {
                const check = st.kind === 'check';
                return `<li class="blk step${check ? ' chk' : ''}" data-fig="step" data-step="${i}"${id(`s${i + 1}`)}><div class="stick">
                    <span class="dot">${check ? '✓' : ++n}</span>
                    <h3>${esc(st.title)}</h3>
                    <div class="body">${T ? QXTools.blocksHtml(st.blocks) : linesHtml(C.steps[i].lines)}</div></div></li>`;
            }).join('')}</ol>`;
        }
        function answerHtml() {
            if (T) return toolsAnswerHtml();
            const picked = +qp.get('picked') || 0, key = S.question.answer;
            const rows = S.question.options.map((o, i) => ({ n: i + 1, o })).filter(r => r.o.why_wrong);
            rows.sort((a, b) => (b.n === picked) - (a.n === picked));
            return `<section class="blk answer" data-fig="final"${id('answer')}><span class="lbl">Answer</span>
                <div class="ans">${km('\\displaystyle ' + C.answer_line)}<span class="opt">option (${key})${picked === key ? ' · your pick ✓' : ''}</span></div>
                ${rows.length ? `<p class="sub">Why not the others</p><ul class="whys">${rows.map(r => `<li class="${r.n === picked ? 'mine' : ''}">
                    <b>(${r.n})</b> ${km(r.o.tex)}${r.n === picked ? ' <em>your pick</em>' : ''}<p class="wt">${esc(r.o.why_wrong)}</p></li>`).join('')}</ul>` : ''}</section>`;
        }
        function endHtml() {
            const c = S.concept;
            return `<section class="blk end" data-fig="final">
                ${S.mistake ? `<div class="note bad"><span class="lbl">Common mistake</span><p>${(T ? QXTools.inline : inline)(S.mistake)}</p></div>` : ''}
                ${S.remember ? `<div class="note good"><span class="lbl">Remember</span><p>${(T ? QXTools.inline : inline)(S.remember)}</p></div>` : ''}
                ${c && page ? `<button type="button" class="concept-go">▶ Still unsure? Rewatch “${esc(c.label)}”${c.at ? ` · ${esc(S.meta.model || 'model')} video ${esc(c.at)}` : ''}</button>` : ''}
                ${T ? toolsFullHtml() : `<details class="full"><summary>Full working</summary>${S.steps.map((st, i) => `<div class="fw">${C.steps[i].lines.map(ln => (ln.maths ? QXMathMotion.html(ln.maths, { still: true }) : `<div class="eq">${pieces(ln.chunks, true)}</div>`)).join('')}</div>`).join('')}</details>`}
                </section>`;
        }
        const qOpts = () => (T ? questionHtml() : `<ol class="opts">${S.question.options.map((o, i) => `<li class="${+qp.get('picked') === i + 1 ? 'picked' : ''}"><span>(${i + 1})</span>${km(o.tex)}</li>`).join('')}</ol>`);

        function render() {
            root.classList.add('qx-sol');
            root.classList.toggle('inline', !page);
            const top = page ? `<header class="top"><span class="chip">${esc(S.meta.chip)}</span><span class="prog"${id('prog')}></span><i class="bar"${id('bar')}></i></header>` : '';
            const gateHtml = page ? `<section class="gate"${id('gate')}><div class="ring"><svg viewBox="0 0 40 40"><circle class="bg" cx="20" cy="20" r="17"/><circle class="fg" cx="20" cy="20" r="17"/></svg><b>${(S.gate || {}).seconds || 8}</b></div>
                  <p class="g-text">${esc((S.gate || {}).text || 'Try it yourself first.')}</p><button type="button" class="g-btn">Skip</button></section>` : '';
            root.innerHTML = `${top}
            <main class="page">
              <div class="intro">
                ${page ? `<h1>${esc(S.meta.title)}</h1>` : ''}
                <section class="qcard"><div class="stem">${S.question.stem.map(l => `<p>${inline(l)}</p>`).join('')}</div>${qOpts()}</section>
                ${gateHtml}
              </div>
              <div class="work"${id('work')}${page ? ' hidden' : ''}>
                <div class="stage"><div class="fig"${id('fig')}></div><div class="tip"${id('tip')}></div></div>
                <div class="flow">${T ? askHtml() : givenHtml()}${thinkHtml()}${stepsHtml()}${answerHtml()}${endHtml()}<div class="pad"></div></div>
              </div>
            </main>
            ${page ? '<button type="button" class="back" hidden>↑ Back</button><button type="button" class="next" hidden>Next ↓</button>' : ''}`;
            decorate(root);
            QXMoves.decorate(root);
            blocks = $$('.blk', root);
            blocks.filter(b => b.classList.contains('step')).forEach(b => {
                b._units = $$('.body .why, .body .pc, .body .mv, .body .bt, .body .mu', b);   // the scroll stops, in reading order
                b._units.forEach(u => { u._tool = u.closest('.tool'); if (u._tool) u._k = $$('.bt', u._tool).indexOf(u); });
                QXMathMotion.bind(b, b._units);
                b.dataset.shown = '0';
                // scroll room: one stop per piece. A spacer, not padding: a sticky element cannot travel into its parent's padding
                const room = document.createElement('div');
                room.className = 'room';
                room.style.height = `${(b._units.length - 1) * STEP_PX}px`;
                b.appendChild(room);
                b._room = room;
            });
            if (T && S.figure && window.QXTools) {   // theory: a figure of the notes' library, pinned like a numerical's
                fig = QXTools.stage($('.fig', root), S, { jump: partJump });
                $('.stage', root).classList.add('has-sfig');
            } else if (S.figure) {
                fig = QXSolFig.create($('.fig', root), S.figure, C.figure);
                fig.setLayers(layersFor(null));
                fig.onPick(q => { focus([q]); ping(q); });
            } else {
                $('.stage', root).hidden = true;
                if (T) $('.work', root).classList.add('solo');
            }
            tip([]);
            progress();
            wire();
        }

        /* ------------------------------------------------------------ figure + links */
        function layersFor(b) {
            const L = C.layers;
            if (!L) return ['axes', 'curve', 'points', 'regions'];
            if (!b || b.dataset.fig === 'given') return L.given;
            if (b.dataset.fig === 'step') return L.steps[+b.dataset.step];
            return L.final;
        }
        // on the step that reveals the answer, the answer labels wait for its last piece
        function showLayers(b) {
            if (!fig) return;
            if (T) { fig.step(b && b.dataset.fig === 'step' ? +b.dataset.step : null); partsLight(b); return; }
            let ls = layersFor(b);
            if (b && b._units && +b.dataset.step === C.reveal_step && +b.dataset.shown < b._units.length)
                ls = ls.filter(l => !((C.layers || {}).answer || []).includes(l));
            fig.setLayers(ls);
        }
        function tip(qs) {
            const t = $('.tip', root);
            if (!t) return;
            const known = qs.filter(q => Q[q]);
            if (!known.length) { t.innerHTML = `<span class="cap">${esc((S.figure && S.figure.caption) || '')}</span>`; return; }
            const one = q => { const d = Q[q]; return km(`\\htmlData{q=${q}}{${d.sym}${d.value && d.value !== d.sym ? ' = ' + d.value : ''}}`); };
            t.innerHTML = known.length === 1 ? `${one(known[0])}<span class="w">${esc(Q[known[0]].label)}</span>`
                : known.slice(0, 4).map(one).join('<span class="sep">·</span>');
            decorate(t);
        }
        // light these quantities up everywhere: figure parts, symbols in the active block, the line under the figure
        function focus(qs, piece, blk) {
            const on = new Set(qs);
            if (fig) fig.focus(qs);
            $$('.flow .hl', root).forEach(n => n.classList.remove('hl'));
            const b = blk || blocks[active];
            if (b) $$('[data-q]', b).forEach(n => n.classList.toggle('hl', on.has(n.dataset.q)));
            $$('.gv[data-qs]', root).forEach(n => n.classList.toggle('hl', qsOf(n).some(q => on.has(q))));
            if (piece) piece.classList.add('hl');
            tip(qs);
        }
        function ping(q) {
            const b = blocks[active];
            if (b) $$(`[data-q="${q}"]`, b).forEach(n => { n.classList.remove('ping'); void n.offsetWidth; n.classList.add('ping'); });
        }

        /* ------------------------------------------------------------ gate (page only) */
        function gate() {
            const g = $('.gate', root), fg = $('.fg', g), num = $('.ring b', g), secs = (S.gate || {}).seconds || 8, CIRC = 2 * Math.PI * 17;
            fg.style.strokeDasharray = CIRC;
            let t0 = null, raf = null;
            const tick = t => {
                if (!locked) return;
                if (t0 === null) t0 = t;
                const left = Math.max(0, secs - (t - t0) / 1000);
                fg.style.strokeDashoffset = CIRC * (1 - left / secs);
                num.textContent = Math.ceil(left);
                if (left > 0 && locked) raf = requestAnimationFrame(tick); else if (locked) unlock(false);
            };
            const start = () => { if (raf === null && locked) raf = requestAnimationFrame(tick); };
            if ('IntersectionObserver' in window) {
                const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { start(); io.disconnect(); } }, { threshold: 0.6 });
                io.observe(g);
            } else start();
            $('.g-btn', g).addEventListener('click', () => (locked ? unlock(true) : goTo(0)));
            if (qp.get('gate') === '0') unlock(false);
        }
        function unlock(scroll) {
            if (!locked) return;
            locked = false;
            const g = $('.gate', root);
            g.classList.add('done');
            $('.g-text', g).textContent = 'Now check your working.';
            $('.ring b', g).textContent = '✓';
            $('.g-btn', g).textContent = 'Show ↓';
            $('.work', root).hidden = false;
            $('.next', root).hidden = false;
            $('.back', root).hidden = false;
            setStick();
            if (scroll) goTo(0); else onScroll();
        }

        /* ------------------------------------------------------------ scroll */
        // the top of the free screen: below the page's top bar, or inside another page below its sticky bars
        function barBottom() {
            if (page) return embedded() ? 0 : 44;
            const bars = $$(opts.bars || '.nb-bar, .topic-bar').filter(e => /sticky|fixed/.test(getComputedStyle(e).position));
            return bars.length ? Math.max(0, ...bars.map(e => e.getBoundingClientRect().bottom)) : 0;
        }
        const wide = () => page && innerWidth >= 900;
        function readingLine() {
            if (wide()) return innerHeight * 0.5;
            if (T && fig) {   // theory with a pinned figure: measure from where the stage sticks, so 'Next' lands in one go
                const b = barBottom() + $('.stage', root).offsetHeight;
                return b + (innerHeight - b) * 0.38;
            }
            const st = $('.stage', root);
            const b = st && !st.hidden ? st.getBoundingClientRect().bottom : barBottom() + 16;
            return b + (innerHeight - b) * 0.38;
        }
        // where a stepping-through step pins: just under the sticky figure (phone) or near the top (wide screens)
        function setStick() {
            const st = $('.stage', root);
            const bar = barBottom();
            const steps = blocks.filter(b => b._units);
            // a step taller than three quarters of the screen cannot pin whatever the figure does (it scrolls), so it does not count
            const tallest = () => Math.max(0, ...steps.map(b => { const k = $('.stick', b); return k && k.offsetHeight <= innerHeight * 0.75 ? k.offsetHeight : 0; }));
            const topOf = () => wide() || !st || st.hidden ? bar + 32 : bar + st.offsetHeight + 10;
            // a step that does not fit under the full-size question figure: shrink that figure to a strip first
            root.classList.remove('tight', 'tighter');
            const tooTall = () => !wide() && st && !st.hidden && tallest() > innerHeight - topOf() - 40;
            if (tooTall()) root.classList.add('tight');
            if (tooTall()) root.classList.add('tighter');   // still too tall: a thinner strip, which you can tap to enlarge
            const top = topOf();
            root.style.setProperty('--stick', top + 'px');
            root.style.setProperty('--bar', bar + 'px');
            // a step pins only if it still fits; a taller one scrolls normally
            steps.forEach(b => {
                const free = $('.stick', b).offsetHeight > innerHeight - top - 40;
                b.classList.toggle('free', free);
                b._room.style.height = `${free ? 0 : (b._units.length - 1) * STEP_PX}px`;
            });
        }
        let pinUntil = 0;
        const smooth = () => (REDUCED ? 'auto' : 'smooth');
        // the step that first names a figure part with [[part|words]]; stay where we are when the current step already names it
        function partJump(part) {
            const names = st => { const j = JSON.stringify(st); return j.includes('[[' + part + '|') || j.includes('[[' + part + ']]'); };
            const cur = blocks[active];
            if (cur && cur.dataset.fig === 'step' && names(S.steps[+cur.dataset.step])) return;
            const i = S.steps.findIndex(names), b = blocks.find(x => x.dataset.fig === 'step' && +x.dataset.step === i);
            if (b) goTo(blocks.indexOf(b));
        }
        function goTo(i) {
            i = Math.max(0, Math.min(i, blocks.length - 1));
            activate(i);
            pinUntil = performance.now() + 1500;
            scrollBy({ top: blocks[i].getBoundingClientRect().top - readingLine() + 4, behavior: smooth() });
        }
        // Next: inside a step, scroll just far enough to reveal its next piece; after its last piece, go to the next block
        function next() {
            const b = blocks[active];
            if (b && b._units) {
                const shown = +b.dataset.shown;
                if (shown < b._units.length) {
                    if (b.classList.contains('free')) {
                        const u = b._units.find(x => !x.classList.contains('in'));
                        scrollBy({ top: Math.max(1, u._tool.getBoundingClientRect().top + u._k * STEP_PX + 4 - readingLine()), behavior: smooth() });
                        return;
                    }
                    const p = readingLine() - b.getBoundingClientRect().top;
                    scrollBy({ top: Math.max(1, shown * STEP_PX + 4 - p), behavior: smooth() });
                    return;
                }
            }
            goTo(active + 1);
        }
        let ticking = false;
        function onScroll() {
            if (ticking || locked) return;
            if (!root.isConnected) { unwire(); return; }
            ticking = true;
            requestAnimationFrame(() => {
                ticking = false;
                const line = readingLine();
                if (performance.now() >= pinUntil) {
                    let i = -1;
                    blocks.forEach((b, k) => { if (b.getBoundingClientRect().top < line) i = k; });
                    if (page && innerHeight + scrollY >= document.documentElement.scrollHeight - 2) i = blocks.length - 1;
                    if (i !== active) activate(i);
                }
                scrub(line);
            });
        }
        const onEnd = () => { pinUntil = 0; onScroll(); };
        const onResize = () => { setStick(); onScroll(); };

        // a step shows as many pieces as you have scrolled past: one more every STEP_PX, one fewer when you scroll back.
        // The newest piece decides what lights up in the figure.
        function scrub(line) {
            blocks.forEach(b => {
                if (!b._units) return;
                if (b.classList.contains('free')) return scrubFree(b, line);
                const p = line - b.getBoundingClientRect().top;
                QXMathMotion.scrub(b, p, STEP_PX);   // maths pictures follow the scroll smoothly, between stops too
                const n = p < 0 ? 0 : Math.min(b._units.length, Math.floor(p / STEP_PX) + 1);
                if (n === +b.dataset.shown) return;
                b._units.forEach((u, j) => u.classList.toggle('in', j < n));
                b.dataset.shown = String(n);
                QXMoves.sync(b, b._units[n - 1]);
                if (T) QXTools.sync(b);
                if (b === blocks[active]) { showLayers(b); rest(b); }
            });
        }
        // a free step: each tool shows one more beat for every STEP_PX its top has passed the reading line
        function scrubFree(b, line) {
            new Set(b._units.map(u => u._tool)).forEach(t => { if (t) QXMathMotion.scrubTool(t, line - t.getBoundingClientRect().top, STEP_PX); });
            b._units.forEach(u => {
                const p = line - u._tool.getBoundingClientRect().top;
                u.classList.toggle('in', p >= 0 && u._k < Math.floor(p / STEP_PX) + 1);
            });
            const n = b._units.filter(u => u.classList.contains('in')).length;
            if (n === +b.dataset.shown) return;
            b.dataset.shown = String(n);
            QXTools.sync(b);
            if (b === blocks[active]) partsLight(b);
        }
        // theory with a pinned figure: the newest beat on screen lights the parts its words name
        function partsLight(b) {
            if (!T || !fig) return;
            const u = b && b._units ? b._units.filter(x => x.classList.contains('in')).pop() : null;
            const ws = u ? [...u.querySelectorAll('.fl')] : [];
            fig.light([...new Set(ws.map(w => w.dataset.part))], u);
        }
        function rest(b) {
            const p = b._units ? b._units.filter(u => u.classList.contains('in') && qsOf(u).length).pop() : null;
            focus(p ? qsOf(p) : [], p);
        }
        function progress() {
            if (!page) return;
            const steps = blocks.filter(b => b.classList.contains('step') && !b.classList.contains('chk'));
            const b = blocks[active];
            let label = '';
            if (locked) label = 'Question';
            else if (!b || b.classList.contains('given') || b.classList.contains('think')) label = T ? 'Asked' : 'Given';
            else if (b.classList.contains('step')) label = b.classList.contains('chk') ? 'Check' : `Step ${steps.indexOf(b) + 1} of ${steps.length}`;
            else label = 'Answer';
            $('.prog', root).textContent = label;
            $('.top .bar', root).style.transform = `scaleX(${locked ? 0 : Math.max(0, active + 1) / blocks.length})`;
        }
        function activate(i) {
            active = i;
            const b = blocks[i];
            showLayers(b);
            blocks.forEach((x, k) => {
                x.classList.toggle('active', k === i);
                x.classList.toggle('past', k < i);
            });
            if (b) rest(b); else focus([]);
            blocks.forEach((x, k) => { if (k < i && x.classList.contains('think')) reveal(x, null); });
            if (page) {
                $('.next', root).hidden = locked || i >= blocks.length - 1;
                progress();
                if (i >= 0) tellHost({ type: 'qx-solution:step', id: S.question_id, index: i, beat: b.id || b.className.split(' ')[1] });
                if (i === blocks.length - 1) tellHost({ type: 'qx-solution:done', id: S.question_id });
            }
        }
        function reveal(b, chosen) {
            const r = $('.reveal', b);
            if (!r || !r.hidden) return;
            $$('.pick', b).forEach((p, j) => {
                p.disabled = true;
                p.classList.toggle('right', j === C.think_right);
                p.classList.toggle('wrong', j === chosen && j !== C.think_right);
            });
            r.hidden = false;
        }

        function onClick(e) {
            const pick = e.target.closest('.pick');
            if (pick) { reveal(pick.closest('.think'), +pick.dataset.i); return; }
            if (e.target.closest('.concept-go')) {
                const c = S.concept || {};
                tellHost({ type: 'qx-solution:concept', id: S.question_id, video: c.video, at: c.at, label: c.label });
                e.target.closest('.concept-go').textContent = `Opening the ${S.meta.model || 'model'} video at ${c.at}…`;
                return;
            }
            if (e.target.closest('.fig')) return;
            const blk = e.target.closest('.blk');
            const sym = e.target.closest('[data-q]');
            const unit = e.target.closest('.pc.in, .gv[data-qs]');
            if (!blk || (!sym && !unit)) return;
            if (sym) { focus([sym.dataset.q], sym.closest('.pc'), blk); ping(sym.dataset.q); }
            else focus(qsOf(unit), unit.classList.contains('pc') ? unit : null, blk);
        }
        function wire() {
            root.addEventListener('click', onClick);
            addEventListener('scroll', onScroll, { passive: true });
            addEventListener('scrollend', onEnd);
            addEventListener('resize', onResize);
            if (page) {
                $('.next', root).addEventListener('click', next);
                $('.back', root).addEventListener('click', () => goTo(Math.max(0, active - 1)));
                gate();
            } else {
                setStick();
                onScroll();
            }
        }
        function unwire() {
            removeEventListener('scroll', onScroll);
            removeEventListener('scrollend', onEnd);
            removeEventListener('resize', onResize);
        }

        if (page && qp.get('embed') === '1') root.classList.add('embed');
        render();
        return { readingLine, remeasure: onResize, destroy: unwire, root };
    }

    /* ---------------------------------------------------------------- loading */
    // a spec can be played once the scripts its tools need are loaded (the figure library, chem-core, the maths tools)
    async function ready(S, notesBase) {
        if (S.schema_version === '3.2') await QXTools.ready(S).catch(() => {});
        await QXMathMotion.ready(mathsSpecs(S), notesBase || (window.QXTools && QXTools.notes) || '../notes/').catch(() => {});
    }
    // every maths spec in a solution: numerical lines {maths} and theory blocks {tool: 'maths'}
    const mathsSpecs = s => (s.steps || []).flatMap(st => [...(st.lines || []).map(l => l.maths), ...(st.blocks || []).filter(b => b.tool === 'maths').map(b => b.data)]).filter(Boolean);
    const playable = S => !!S && S.schema === 'qx-solution' && /^3\./.test(S.schema_version) && !!S.computed;

    /* ---------------------------------------------------------------- the solution page */
    // published solutions come from the database through the API (like the notes); a built file next to the page is
    // the fallback for local review and for short ids not yet in the database
    async function load(qid) {
        for (const url of [`/api/solutions/${encodeURIComponent(qid)}.json`, `data/${encodeURIComponent(qid)}.json`]) {
            try {
                const r = await fetch(url);
                if (r.ok && (r.headers.get('content-type') || '').includes('json')) return await r.json();
            } catch (e) { /* try the next source */ }
        }
        throw new Error('no solution');
    }
    async function boot() {
        const app = $('#app'), qp = new URLSearchParams(location.search);
        if (qp.get('embed') === '1') document.body.classList.add('embed');
        // q = the question's DB id, its source key (AAK_..._SECA_Q003) or the short id (SECA_Q003)
        const qid = qp.get('q') || 'SECA_Q003';
        if (!/^[A-Za-z0-9_-]{3,80}$/.test(qid)) { app.innerHTML = '<p class="msg">Unknown question.</p>'; return; }
        let S;
        try {
            S = await load(qid);
        } catch (e) {
            app.innerHTML = '<p class="msg">There is no worked solution for this question yet.</p>';
            tellHost({ type: 'qx-solution:missing', id: qid });
            return;
        }
        if (!playable(S)) {
            app.innerHTML = '<p class="msg">This solution needs a different version of the page.</p>';
            return;
        }
        await ready(S);
        document.title = `${S.meta.title} · Solution`;
        const inst = mount(app, S);
        window.QXSolution.readingLine = inst.readingLine;   // for the browser test
        tellHost({ type: 'qx-solution:ready', id: qid });
    }
    window.QXSolution = { mount, ready, playable, STEP_PX, readingLine: () => 0 };
    // only the solution page boots itself (body data-page="solution"); other pages mount specs they hold
    const start = () => { if (document.body && document.body.dataset.page === 'solution') boot(); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
