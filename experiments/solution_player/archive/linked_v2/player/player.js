/* Check-solution player: one built spec (data/<id>.json, schema qx-solution 2.x) -> a scroll-driven written solution.

   URL:  index.html?q=SECA_Q003  [&picked=2]  [&embed=1]  [&gate=0 (tests only)]
   Flow: question -> try-it-yourself gate (skippable) -> working. Each beat becomes active when it crosses the reading
         line; the sticky figure moves to the beat's state, then each line is written in: first its reason ('why'),
         then the formula piece by piece. Every quantity in a formula is linked: while a piece is written, its
         quantities light up in the figure and in the Given chips, and the readout under the figure says what they
         are. Tap any symbol, piece, chip or part of the figure to light the others up. No audio.
   Host: same pattern as the notes page. Messages go to the Flutter WebView channel QXNotesHost or the parent frame:
         qx-solution:ready | :step {index,id} | :concept {video,at} | :done
*/
(function () {
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => [...r.querySelectorAll(s)];
    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const qp = new URLSearchParams(location.search);
    const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const PIECE_MS = 850, WHY_MS = 650;

    function tellHost(msg) {
        try { if (window.parent && window.parent !== window) window.parent.postMessage(msg, '*'); } catch (e) { /* ignore */ }
        try { if (window.QXNotesHost && window.QXNotesHost.postMessage) window.QXNotesHost.postMessage(JSON.stringify(msg)); } catch (e) { /* ignore */ }
    }

    /* ---------------------------------------------------------------- TeX */
    // \htmlData{q=name}{...} (written by the build) becomes <span data-q="name">, which is what links a symbol
    const km = (s, display) => window.katex
        ? katex.renderToString(s, { throwOnError: false, strict: 'ignore', displayMode: !!display, trust: c => c.command === '\\htmlData' })
        : `<code>${esc(s)}</code>`;
    const inline = line => String(line || '').split('$').map((p, i) => i % 2 ? km(p) : esc(p)).join('');

    /* ---------------------------------------------------------------- state */
    let S, Q, LINES, fig, cards = [], workBeats = [], active = -1, seenMax = -1, locked = true, timers = [];
    const qsOf = el => (el.dataset.qs || '').split(' ').filter(Boolean);

    function decorate(root) {
        $$('[data-q]', root).forEach(n => {
            const d = Q[n.dataset.q];
            if (d) n.classList.add('q', 'q-' + d.role);
        });
    }

    /* ---------------------------------------------------------------- render */
    function linesHtml(id, instant) {
        return (LINES[id] || []).map(ln => `<div class="ln r-${ln.role} ${instant ? 'in' : ''}">`
            + (ln.why ? `<p class="why">${inline(ln.why)}</p>` : '')
            + `<div class="tex">${ln.chunks.map(c => `<span class="chunk ${instant ? 'in instant' : ''}" data-qs="${esc(c.q.join(' '))}">${km('\\displaystyle ' + c.tex)}</span>`).join('')}</div></div>`).join('');
    }
    const KIND = { plan: 'Plan', given: 'Given', unknown: 'Find', predict: 'Think first', check: 'Check', answer: 'Answer',
        trap: 'Common mistake', takeaway: 'Remember', concept: 'If this still feels shaky', summary: 'Full working' };

    function beatHtml(b, n) {
        const head = `<div class="kind">${b.kind === 'step' ? `Step ${n}` : KIND[b.kind] || ''}${b.title && b.kind !== 'unknown' ? ` · <span>${esc(b.title)}</span>` : ''}</div>`;
        const text = b.text ? `<p class="text">${inline(b.text)}</p>` : '';
        switch (b.kind) {
            case 'predict': return head + `<p class="text">${inline(b.text)}</p>`
                + `<div class="picks">${b.options.map((o, i) => `<button type="button" class="pick" data-i="${i}">${esc(o)}</button>`).join('')}</div>`
                + `<div class="reveal" hidden>${inline(b.reveal)}</div>`;
            case 'answer': return head + optionsHtml(true) + whyHtml();
            case 'concept': {
                const c = S.concept || {};
                return head + text + `<button type="button" class="btn concept-go">▶ ${esc(c.label)}${c.at ? ` · ${esc(S.meta.model || 'model')} video at ${esc(c.at)}` : ''}</button>`;
            }
            case 'summary': return head + workBeats.filter(x => LINES[x.id] && x.kind !== 'unknown')
                .map(x => `<div class="sum-row">${linesHtml(x.id, true).replace(/<p class="why">.*?<\/p>/g, '')}</div>`).join('');
            default: return head + text + linesHtml(b.id, false);
        }
    }
    function optionsHtml(withKey) {
        const picked = +qp.get('picked') || 0;
        return `<ol class="opts">${S.question.options.map((o, i) => {
            const n = i + 1, key = withKey && n === S.question.answer;
            const tag = key ? 'answer' : n === picked ? 'your pick' : '';
            return `<li class="${key ? 'key' : ''} ${n === picked ? 'picked' : ''}"><span class="n">(${n})</span>${km(o.tex)}${tag ? `<span class="tag">${tag}</span>` : ''}</li>`;
        }).join('')}</ol>`;
    }
    function whyHtml() {
        const picked = +qp.get('picked') || 0;
        const rows = S.question.options.map((o, i) => ({ n: i + 1, o })).filter(r => r.o.why_wrong);
        rows.sort((a, b) => (b.n === picked) - (a.n === picked));
        return `<ul class="whys">${rows.map(r => `<li class="${r.n === picked ? 'mine' : ''}"><b>(${r.n}) ${km(r.o.tex)}</b> ${r.n === picked ? '(your pick) ' : ''}${esc(r.o.why_wrong)}</li>`).join('')}</ul>`;
    }
    // one chip per given value: quantities with the same value share it ('F_1 = F_2 = F')
    function chipsHtml() {
        const groups = new Map();
        Object.entries(Q).filter(([, d]) => d.role === 'given').forEach(([name, d]) => {
            const k = d.value || name;
            groups.set(k, [...(groups.get(k) || []), name]);
        });
        return [...groups.entries()].map(([val, names]) => {
            const syms = names.map(n => `\\htmlData{q=${n}}{${Q[n].sym}}`).join(' = ');
            return `<button type="button" class="chip" data-qs="${esc(names.join(' '))}">${km(syms + (val !== Q[names[0]].sym ? ' = ' + val : ''))}</button>`;
        }).join('')
            + `<span class="chip find"><b>Find</b> ${km(S.computed.find)}</span>`;
    }

    function render(app) {
        const beats = S.beats, gi = beats.findIndex(b => b.kind === 'gate');
        workBeats = beats.slice(gi + 1);
        let stepN = 0;
        app.innerHTML = `
        <header class="sp-top"><div class="sp-chip">${esc(S.meta.chip)}</div></header>
        <div class="sp">
          <div class="q-wrap">
            <h1 class="title">${esc(S.meta.title)}</h1>
            <div class="card"><div class="kind">Question</div>
              <div class="stem">${S.question.stem.map(l => `<p>${inline(l)}</p>`).join('')}</div>
              ${optionsHtml(false)}</div>
            <div class="card gate" id="gate"><div class="ring"><svg viewBox="0 0 64 64"><circle class="bg" cx="32" cy="32" r="27"/><circle class="fg" cx="32" cy="32" r="27"/></svg><b>${S.gate.seconds}</b></div>
              <div class="g-body"><p class="g-text">${esc(S.gate.text)}</p>
                <button type="button" class="btn link g-skip">Skip, show the working</button></div></div>
          </div>
          <section class="work" id="work" hidden>
            <div class="stage">
              <div class="fig" id="fig"></div>
              <div class="readout" id="readout" aria-live="polite"></div>
              <div class="chips" id="chips">${chipsHtml()}</div>
            </div>
            <div><ol class="beats">${workBeats.map((b, i) => `<li class="card beat ahead k-${b.kind}" data-i="${i}" id="b-${esc(b.id)}">${beatHtml(b, b.kind === 'step' ? ++stepN : 0)}</li>`).join('')}</ol>
            <div class="end-pad"></div></div>
          </section>
        </div>
        <button type="button" class="next" hidden>Next step ↓</button>`;
        decorate(app);
        cards = $$('.beat', app);
        if (S.figure) {
            fig = QXSolFig.create($('#fig', app), S.figure, (S.computed || {}).figure);
            fig.setLayers(['base'], true);
            fig.onPick(q => { focus([q], { from: 'fig' }); ping(q); });
        } else $('#fig', app).hidden = true;
        readout([]);
        wire(app);
    }

    /* ---------------------------------------------------------------- linking */
    function readout(qs) {
        const r = $('#readout');
        if (!r) return;
        const known = qs.filter(q => Q[q]);
        if (!known.length) {
            r.innerHTML = `<span class="cap">${esc((S.figure && S.figure.caption) || '')}</span>`;
            return;
        }
        const one = q => {
            const d = Q[q], val = d.value && d.value !== d.sym ? ` = ${d.value}` : '';
            return `<span class="ro" data-q="${esc(q)}">${km(`\\htmlData{q=${q}}{${d.sym}${val}}`)}</span>`;
        };
        r.innerHTML = known.length === 1
            ? `${one(known[0])} <span class="w">${esc(Q[known[0]].label)}</span>`
            : known.slice(0, 4).map(one).join('<span class="sep">·</span>');
        decorate(r);
    }
    // light up these quantities everywhere: figure parts, chips, symbols in the active card, the readout
    function focus(qs, opt = {}) {
        const on = new Set(qs);
        if (fig) fig.focus(qs);
        $$('.chip[data-qs]').forEach(n => n.classList.toggle('hl', qsOf(n).some(q => on.has(q))));
        $$('.beat [data-q].hl').forEach(n => n.classList.remove('hl'));
        const card = cards[active];
        if (card && opt.from !== 'none') $$('[data-q]', card).forEach(n => n.classList.toggle('hl', on.has(n.dataset.q)));
        $$('.chunk.cur').forEach(c => c.classList.remove('cur'));
        if (opt.chunk) opt.chunk.classList.add('cur');
        readout(qs);
    }
    // a short flash on the symbols for q in the active card (after a tap in the figure or the chips)
    function ping(q) {
        const card = cards[active];
        if (!card) return;
        $$(`[data-q="${q}"]`, card).forEach(n => { n.classList.remove('ping'); void n.offsetWidth; n.classList.add('ping'); });
    }

    /* ---------------------------------------------------------------- gate */
    function gate(app) {
        const g = $('#gate', app), fg = $('.fg', g), num = $('.ring b', g), secs = S.gate.seconds, C = 2 * Math.PI * 27;
        fg.style.strokeDasharray = C;
        let t0 = null, raf = null;
        const tick = t => {
            if (t0 === null) t0 = t;
            const left = Math.max(0, secs - (t - t0) / 1000);
            fg.style.strokeDashoffset = C * (1 - left / secs);
            num.textContent = Math.ceil(left);
            if (left > 0 && locked) raf = requestAnimationFrame(tick); else if (locked) unlock(false);
        };
        const start = () => { if (raf === null && locked) raf = requestAnimationFrame(tick); };
        if ('IntersectionObserver' in window) {
            const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { start(); io.disconnect(); } }, { threshold: 0.6 });
            io.observe(g);
        } else start();
        $('.g-skip', g).addEventListener('click', () => unlock(true));
        if (qp.get('gate') === '0') unlock(false);
    }
    function unlock(scroll) {
        if (!locked) return;
        locked = false;
        const g = $('#gate');
        g.classList.add('done');
        $('.g-text', g).textContent = 'Now compare with the working below.';
        $('.ring b', g).textContent = '✓';
        const sk = $('.g-skip', g);
        sk.className = 'btn primary g-go'; sk.textContent = 'Show the working ↓';
        sk.replaceWith(sk.cloneNode(true));
        $('.g-go', g).addEventListener('click', () => goTo(0));
        $('#work').hidden = false;
        $('.next').hidden = false;
        if (scroll) goTo(0); else onScroll();
    }

    /* ---------------------------------------------------------------- scroll engine */
    function readingLine() {
        if (innerWidth >= 900) return innerHeight * 0.55;
        const st = $('.stage');
        const b = st ? st.getBoundingClientRect().bottom : 60;
        return b + (innerHeight - b) * 0.42;
    }
    function scrollToCard(i) {
        const c = cards[i];
        if (!c) return;
        const y = c.getBoundingClientRect().top - readingLine() + 24;
        window.scrollBy({ top: y, behavior: REDUCED ? 'auto' : 'smooth' });
    }
    // Next / Show the working: activate the target at once, then scroll; scroll tracking waits for the scroll to end
    let pinUntil = 0;
    function goTo(i) {
        i = Math.max(0, Math.min(i, cards.length - 1));
        activate(i);
        pinUntil = performance.now() + 1500;
        scrollToCard(i);
    }
    addEventListener('scrollend', () => { pinUntil = 0; });
    let ticking = false;
    function onScroll() {
        if (ticking || locked || performance.now() < pinUntil) return;
        ticking = true;
        requestAnimationFrame(() => {
            ticking = false;
            const line = readingLine();
            let i = -1;
            cards.forEach((c, k) => { if (c.getBoundingClientRect().top < line) i = k; });
            // at the very bottom, the last card counts as reached even if it never crosses the line
            if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) i = cards.length - 1;
            if (i !== active) activate(i);
        });
    }

    // write a beat in: each line's reason, then its pieces one by one, lighting up what each piece is about
    function finishWriting() {
        timers.forEach(clearTimeout);
        timers = [];
        $$('.beat .ln:not(.in), .beat .chunk:not(.in)').forEach(n => {
            if (+n.closest('.beat').dataset.i <= seenMax) n.classList.add('in', 'instant');
        });
    }
    function write(k, animate) {
        const c = cards[k];
        c.classList.add('seen');
        if (!animate || REDUCED) {
            $$('.ln, .chunk', c).forEach(n => n.classList.add('in', 'instant'));
            return;
        }
        let t = 250;
        $$('.ln', c).forEach(ln => {
            timers.push(setTimeout(() => ln.classList.add('in'), t));
            if ($('.why', ln)) t += WHY_MS;
            $$('.chunk', ln).forEach(ch => {
                timers.push(setTimeout(() => {
                    ch.classList.add('in');
                    const qs = qsOf(ch);
                    if (qs.length && k === active) focus(qs, { chunk: ch });
                }, t));
                t += PIECE_MS;
            });
            t += 200;
        });
    }
    // what a written beat points at when you come back to it: its last piece that names a quantity
    function restingFocus(k) {
        const ch = $$('.chunk', cards[k]).filter(c => qsOf(c).length).pop();
        focus(ch ? qsOf(ch) : [], { chunk: ch });
    }
    function figureStateAt(i) {
        for (let k = i; k >= 0; k--) {
            const st = (workBeats[k].fig || {}).state;
            if (st) return S.figure.states[st];
        }
        return null;
    }
    function activate(i) {
        const prev = active;
        active = i;
        finishWriting();
        if (fig) {
            const layers = i >= 0 ? figureStateAt(i) : null;
            fig.setLayers(layers || ['base'], !layers);
            if (i >= 0 && (workBeats[i].fig || {}).fx === 'pulse' && prev !== i) setTimeout(() => fig.pulse(), 250);
        }
        cards.forEach((c, k) => {
            c.classList.toggle('active', k === i);
            c.classList.toggle('past', k !== i && k <= Math.max(seenMax, i));
            c.classList.toggle('ahead', k > Math.max(seenMax, i));
        });
        if (i > seenMax) {
            for (let k = seenMax + 1; k <= i; k++) write(k, k === i);
            seenMax = i;
            focus([]);
        } else if (i >= 0) restingFocus(i);
        // a predict beat you scrolled past reveals itself
        cards.forEach((c, k) => { if (k < i && workBeats[k].kind === 'predict') reveal(c, null); });
        const nx = $('.next');
        nx.hidden = locked || i >= cards.length - 1;
        if (i >= 0) tellHost({ type: 'qx-solution:step', id: S.question_id, index: i, beat: workBeats[i].id });
        if (i === cards.length - 1) tellHost({ type: 'qx-solution:done', id: S.question_id });
    }
    function reveal(card, chosen) {
        const r = $('.reveal', card);
        if (!r || !r.hidden) return;
        const right = (S.computed.predict || {})[card.id.slice(2)];
        $$('.pick', card).forEach((b, j) => {
            b.disabled = true;
            b.classList.toggle('right', j === right);
            b.classList.toggle('wrong', j === chosen && j !== right);
        });
        r.hidden = false;
    }

    function wire(app) {
        app.addEventListener('click', e => {
            const pick = e.target.closest('.pick');
            if (pick) { reveal(pick.closest('.beat'), +pick.dataset.i); return; }
            if (e.target.closest('.concept-go')) {
                const c = S.concept || {};
                tellHost({ type: 'qx-solution:concept', id: S.question_id, video: c.video, at: c.at, label: c.label });
                e.target.closest('.concept-go').textContent = `Opening the ${S.meta.model || 'model'} video at ${c.at} in the app…`;
                return;
            }
            // a tapped symbol (in a formula, chip or the readout) lights up just that quantity
            const sym = e.target.closest('[data-q]');
            if (sym && !e.target.closest('#fig')) {
                const card = sym.closest('.beat');
                if (card && +card.dataset.i !== active && !card.classList.contains('ahead')) activate(+card.dataset.i);
                focus([sym.dataset.q], { chunk: sym.closest('.chunk') });
                ping(sym.dataset.q);
                return;
            }
            const chip = e.target.closest('.chip[data-qs]');
            if (chip) { focus(qsOf(chip)); qsOf(chip).forEach(ping); return; }
            // a tapped piece lights up everything it names
            const ch = e.target.closest('.chunk.in');
            if (ch && qsOf(ch).length) {
                const card = ch.closest('.beat');
                if (card && +card.dataset.i !== active) activate(+card.dataset.i);
                focus(qsOf(ch), { chunk: ch });
            }
        });
        $('.next').addEventListener('click', () => goTo(active + 1));
        addEventListener('scroll', onScroll, { passive: true });
        addEventListener('resize', onScroll);
        gate(app);
    }

    /* ---------------------------------------------------------------- boot */
    async function boot() {
        const app = $('#app');
        if (qp.get('embed') === '1') document.body.classList.add('embed');
        const id = qp.get('q') || 'SECA_Q003';
        if (!/^[A-Z]{4}_Q\d{3}$/.test(id)) { app.innerHTML = '<p class="sp sp-loading">Unknown question.</p>'; return; }
        try {
            const r = await fetch(`data/${id}.json`);
            if (!r.ok) throw new Error(r.status);
            S = await r.json();
        } catch (e) {
            app.innerHTML = '<p class="sp sp-loading">There is no worked solution for this question yet.</p>';
            tellHost({ type: 'qx-solution:missing', id });
            return;
        }
        if (S.schema !== 'qx-solution' || !/^2\./.test(S.schema_version) || !S.computed) {
            app.innerHTML = '<p class="sp sp-loading">This solution needs a different version of the page.</p>';
            return;
        }
        Q = S.computed.quantities;
        LINES = S.computed.lines;
        document.title = `${S.meta.title} · Solution`;
        render(app);
        tellHost({ type: 'qx-solution:ready', id });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
