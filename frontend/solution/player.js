/* Check-solution page: one built spec (data/<id>.json, schema qx-solution 3.x) -> a scroll-driven written solution.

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
   Host: same pattern as the notes page. Messages go to the Flutter WebView channel QXNotesHost or the parent frame:
         qx-solution:ready | :step {index,id} | :concept {video,at} | :done
*/
(function () {
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => [...r.querySelectorAll(s)];
    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const qp = new URLSearchParams(location.search);
    const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const STEP_PX = 64;   // scroll distance per revealed piece of a step

    function tellHost(msg) {
        try { if (window.parent && window.parent !== window) window.parent.postMessage(msg, '*'); } catch (e) { /* ignore */ }
        try { if (window.QXNotesHost && window.QXNotesHost.postMessage) window.QXNotesHost.postMessage(JSON.stringify(msg)); } catch (e) { /* ignore */ }
    }

    /* ---------------------------------------------------------------- TeX */
    // \htmlData{q=name}{...} (written by the build) becomes <span data-q="name">: that is the link to the figure
    const km = (s, display) => window.katex
        ? katex.renderToString(s, { throwOnError: false, strict: 'ignore', displayMode: !!display, trust: c => c.command === '\\htmlData' })
        : `<code>${esc(s)}</code>`;
    const inline = t => String(t || '').split('$').map((p, i) => i % 2 ? km(p) : esc(p)).join('');

    /* ---------------------------------------------------------------- state */
    let S, C, Q, T, fig, blocks = [], active = -1, locked = true;
    const qsOf = el => (el.dataset.qs || '').split(' ').filter(Boolean);

    function decorate(root) {
        $$('[data-q]', root).forEach(n => { const d = Q[n.dataset.q]; if (d) n.classList.add('q', 'q-' + d.role); });
    }

    /* ---------------------------------------------------------------- render */
    const pieces = (chunks, done) => chunks.map(c =>
        `<span class="pc${done ? ' in' : ''}" data-qs="${esc(c.q.join(' '))}">${km('\\displaystyle ' + c.tex)}</span>`).join('');
    // a step's lines: the reason, then the formula; moves (substitute, cancel) come from the shared tool. A line may
    // instead be a maths tool ({maths: {eq: "3x = 7", …}}): its picture moves with the scroll (shared/mathmotion.js)
    const linesHtml = lines => lines.map(ln =>
        (ln.why ? `<p class="why">${inline(ln.why)}</p>` : '') + (ln.maths ? QXMathMotion.html(ln.maths) : QXMoves.eqHtml(ln.chunks, km))).join('');

    /* ---------------------------------------------------------------- theory (schema 3.2, T set): explanation tools */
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
        const head = lbl => `<section class="blk answer" data-fig="final" id="answer"><span class="lbl">${lbl}</span>`;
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
            return `<li class="blk step${check ? ' check' : ''}" data-fig="step" data-step="${i}" id="s${i + 1}"><div class="stick">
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
        return `<section class="blk answer" data-fig="final" id="answer"><span class="lbl">Answer</span>
            <div class="ans">${km('\\displaystyle ' + C.answer_line)}<span class="opt">option (${key})${picked === key ? ' · your pick ✓' : ''}</span></div>
            ${rows.length ? `<p class="sub">Why not the others</p><ul class="whys">${rows.map(r => `<li class="${r.n === picked ? 'mine' : ''}">
                <b>(${r.n})</b> ${km(r.o.tex)}${r.n === picked ? ' <em>your pick</em>' : ''}<p class="wt">${esc(r.o.why_wrong)}</p></li>`).join('')}</ul>` : ''}</section>`;
    }
    function endHtml() {
        const c = S.concept;
        return `<section class="blk end" data-fig="final">
            ${S.mistake ? `<div class="note bad"><span class="lbl">Common mistake</span><p>${(T ? QXTools.inline : inline)(S.mistake)}</p></div>` : ''}
            ${S.remember ? `<div class="note good"><span class="lbl">Remember</span><p>${(T ? QXTools.inline : inline)(S.remember)}</p></div>` : ''}
            ${c ? `<button type="button" class="concept-go">▶ Still unsure? Rewatch “${esc(c.label)}”${c.at ? ` · ${esc(S.meta.model || 'model')} video ${esc(c.at)}` : ''}</button>` : ''}
            ${T ? toolsFullHtml() : `<details class="full"><summary>Full working</summary>${S.steps.map((st, i) => `<div class="fw">${C.steps[i].lines.map(ln => (ln.maths ? QXMathMotion.html(ln.maths, { still: true }) : `<div class="eq">${pieces(ln.chunks, true)}</div>`)).join('')}</div>`).join('')}</details>`}
            </section>`;
    }

    function render(app) {
        app.innerHTML = `
        <header class="top"><span class="chip">${esc(S.meta.chip)}</span><span class="prog" id="prog"></span><i class="bar" id="bar"></i></header>
        <main class="page">
          <div class="intro">
            <h1>${esc(S.meta.title)}</h1>
            <section class="qcard"><div class="stem">${S.question.stem.map(l => `<p>${inline(l)}</p>`).join('')}</div>
              ${T ? questionHtml() : `<ol class="opts">${S.question.options.map((o, i) => `<li class="${+qp.get('picked') === i + 1 ? 'picked' : ''}"><span>(${i + 1})</span>${km(o.tex)}</li>`).join('')}</ol>`}</section>
            <section class="gate" id="gate"><div class="ring"><svg viewBox="0 0 40 40"><circle class="bg" cx="20" cy="20" r="17"/><circle class="fg" cx="20" cy="20" r="17"/></svg><b>${(S.gate || {}).seconds || 8}</b></div>
              <p class="g-text">${esc((S.gate || {}).text || 'Try it yourself first.')}</p><button type="button" class="g-btn">Skip</button></section>
          </div>
          <div class="work" id="work" hidden>
            <div class="stage"><div class="fig" id="fig"></div><div class="tip" id="tip"></div></div>
            <div class="flow">${T ? askHtml() : givenHtml()}${thinkHtml()}${stepsHtml()}${answerHtml()}${endHtml()}<div class="pad"></div></div>
          </div>
        </main>
        <button type="button" class="next" hidden>Next ↓</button>`;
        decorate(app);
        QXMoves.decorate(app);
        blocks = $$('.blk', app);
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
            fig = QXTools.stage($('#fig', app), S);
            $('.stage', app).classList.add('has-sfig');
        } else if (S.figure) {
            fig = QXSolFig.create($('#fig', app), S.figure, C.figure);
            fig.setLayers(layersFor(null));
            fig.onPick(q => { focus([q]); ping(q); });
        } else {
            $('.stage', app).hidden = true;
            if (T) $('#work', app).classList.add('solo');
        }
        tip([]);
        progress();
        wire(app);
    }

    /* ---------------------------------------------------------------- figure + links */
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
        const t = $('#tip');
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
        $$('.flow .hl').forEach(n => n.classList.remove('hl'));
        const b = blk || blocks[active];
        if (b) $$('[data-q]', b).forEach(n => n.classList.toggle('hl', on.has(n.dataset.q)));
        $$('.gv[data-qs]').forEach(n => n.classList.toggle('hl', qsOf(n).some(q => on.has(q))));
        if (piece) piece.classList.add('hl');
        tip(qs);
    }
    function ping(q) {
        const b = blocks[active];
        if (b) $$(`[data-q="${q}"]`, b).forEach(n => { n.classList.remove('ping'); void n.offsetWidth; n.classList.add('ping'); });
    }

    /* ---------------------------------------------------------------- gate */
    function gate() {
        const g = $('#gate'), fg = $('.fg', g), num = $('.ring b', g), secs = (S.gate || {}).seconds || 8, CIRC = 2 * Math.PI * 17;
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
        const g = $('#gate');
        g.classList.add('done');
        $('.g-text', g).textContent = 'Now check your working.';
        $('.ring b', g).textContent = '✓';
        $('.g-btn', g).textContent = 'Show ↓';
        $('#work').hidden = false;
        $('.next').hidden = false;
        setStick();
        if (scroll) goTo(0); else onScroll();
    }

    /* ---------------------------------------------------------------- scroll */
    function readingLine() {
        if (innerWidth >= 900) return innerHeight * 0.5;
        if (T && fig) {   // theory with a pinned figure: measure from where the stage sticks, so 'Next' lands in one go
            const b = (document.body.classList.contains('embed') ? 0 : 44) + $('.stage').offsetHeight;
            return b + (innerHeight - b) * 0.38;
        }
        const st = $('.stage');
        const b = st && !st.hidden ? st.getBoundingClientRect().bottom : 60;
        return b + (innerHeight - b) * 0.38;
    }
    // where a stepping-through step pins: just under the sticky figure (phone) or near the top (wide screens)
    function setStick() {
        const st = $('.stage');
        const bar = document.body.classList.contains('embed') ? 0 : 44;   // in the app the top bar is not sticky
        const top = innerWidth >= 900 || !st || st.hidden ? bar + 32 : bar + st.offsetHeight + 10;
        document.documentElement.style.setProperty('--stick', top + 'px');
        // theory: a step pins only if it fits under the top bar; a taller one scrolls normally
        if (T) blocks.forEach(b => {
            if (!b._units) return;
            const free = $('.stick', b).offsetHeight > innerHeight - top - 40;
            b.classList.toggle('free', free);
            b._room.style.height = `${free ? 0 : (b._units.length - 1) * STEP_PX}px`;
        });
    }
    let pinUntil = 0;
    const smooth = () => (REDUCED ? 'auto' : 'smooth');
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
    addEventListener('scrollend', () => { pinUntil = 0; onScroll(); });
    let ticking = false;
    function onScroll() {
        if (ticking || locked) return;
        ticking = true;
        requestAnimationFrame(() => {
            ticking = false;
            const line = readingLine();
            if (performance.now() >= pinUntil) {
                let i = -1;
                blocks.forEach((b, k) => { if (b.getBoundingClientRect().top < line) i = k; });
                if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) i = blocks.length - 1;
                if (i !== active) activate(i);
            }
            scrub(line);
        });
    }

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
        const steps = blocks.filter(b => b.classList.contains('step') && !b.classList.contains('check'));
        const b = blocks[active];
        let label = '';
        if (locked) label = 'Question';
        else if (!b || b.classList.contains('given') || b.classList.contains('think')) label = T ? 'Asked' : 'Given';
        else if (b.classList.contains('step')) label = b.classList.contains('check') ? 'Check' : `Step ${steps.indexOf(b) + 1} of ${steps.length}`;
        else label = 'Answer';
        $('#prog').textContent = label;
        $('#bar').style.transform = `scaleX(${locked ? 0 : Math.max(0, active + 1) / blocks.length})`;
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
        $('.next').hidden = locked || i >= blocks.length - 1;
        progress();
        if (i >= 0) tellHost({ type: 'qx-solution:step', id: S.question_id, index: i, beat: b.id || b.className.split(' ')[1] });
        if (i === blocks.length - 1) tellHost({ type: 'qx-solution:done', id: S.question_id });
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

    function wire(app) {
        app.addEventListener('click', e => {
            const pick = e.target.closest('.pick');
            if (pick) { reveal(pick.closest('.think'), +pick.dataset.i); return; }
            if (e.target.closest('.concept-go')) {
                const c = S.concept || {};
                tellHost({ type: 'qx-solution:concept', id: S.question_id, video: c.video, at: c.at, label: c.label });
                e.target.closest('.concept-go').textContent = `Opening the ${S.meta.model || 'model'} video at ${c.at}…`;
                return;
            }
            if (e.target.closest('#fig')) return;
            const blk = e.target.closest('.blk');
            const sym = e.target.closest('[data-q]');
            const unit = e.target.closest('.pc.in, .gv[data-qs]');
            if (!blk || (!sym && !unit)) return;
            if (sym) { focus([sym.dataset.q], sym.closest('.pc'), blk); ping(sym.dataset.q); }
            else focus(qsOf(unit), unit.classList.contains('pc') ? unit : null, blk);
        });
        $('.next').addEventListener('click', next);
        addEventListener('scroll', onScroll, { passive: true });
        addEventListener('resize', () => { setStick(); onScroll(); });
        gate();
    }

    /* ---------------------------------------------------------------- boot */
    // published solutions come from the database through the API (like the notes); a built file next to the page is
    // the fallback for local review and for short ids not yet in the database
    async function load(id) {
        for (const url of [`/api/solutions/${encodeURIComponent(id)}.json`, `data/${encodeURIComponent(id)}.json`]) {
            try {
                const r = await fetch(url);
                if (r.ok && (r.headers.get('content-type') || '').includes('json')) return await r.json();
            } catch (e) { /* try the next source */ }
        }
        throw new Error('no solution');
    }
    async function boot() {
        const app = $('#app');
        if (qp.get('embed') === '1') document.body.classList.add('embed');
        // q = the question's DB id, its source key (AAK_..._SECA_Q003) or the short id (SECA_Q003)
        const id = qp.get('q') || 'SECA_Q003';
        if (!/^[A-Za-z0-9_-]{3,80}$/.test(id)) { app.innerHTML = '<p class="msg">Unknown question.</p>'; return; }
        try {
            S = await load(id);
        } catch (e) {
            app.innerHTML = '<p class="msg">There is no worked solution for this question yet.</p>';
            tellHost({ type: 'qx-solution:missing', id });
            return;
        }
        if (S.schema !== 'qx-solution' || !/^3\./.test(S.schema_version) || !S.computed) {
            app.innerHTML = '<p class="msg">This solution needs a different version of the page.</p>';
            return;
        }
        C = S.computed;
        Q = C.quantities;
        T = S.schema_version === '3.2';
        if (T) await QXTools.ready(S).catch(() => {});   // the figure library or chem-core, only when this solution uses them
        await QXMathMotion.ready(mathsSpecs(S), (window.QXTools && QXTools.notes) || '../notes/').catch(() => {});   // the notes' maths figure tools, only if a step uses one
        document.title = `${S.meta.title} · Solution`;
        render(app);
        tellHost({ type: 'qx-solution:ready', id });
    }
    // every maths spec in a solution: numerical lines {maths} and theory blocks {tool: 'maths'}
    const mathsSpecs = s => (s.steps || []).flatMap(st => [...(st.lines || []).map(l => l.maths), ...(st.blocks || []).filter(b => b.tool === 'maths').map(b => b.data)]).filter(Boolean);
    window.QXSolution = { readingLine, STEP_PX };   // for the browser test
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
