/* Check-solution player: one built spec (data/<id>.json, schema qx-solution 1.x) -> a scroll-driven worked solution.

   URL:  index.html?q=SECA_Q003  [&picked=2]  [&embed=1]  [&gate=0 (tests only)]
   Flow: question -> try-it-yourself gate (skippable) -> working. Each beat becomes active when it crosses the reading
         line; it then writes its formula in chunk by chunk and moves the sticky figure to its named state. Scrolling
         back re-applies the state of the beat you are reading. Narration never autoplays: every beat has a Listen
         button, and 'Narrate' (a tap) plays each new beat as you reach it.
   Host: same pattern as the notes page. Messages go to the Flutter WebView channel QXNotesHost or the parent frame:
         qx-solution:ready | :step {index,id} | :concept {video,at} | :done
*/
(function () {
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => [...r.querySelectorAll(s)];
    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const qp = new URLSearchParams(location.search);

    function tellHost(msg) {
        try { if (window.parent && window.parent !== window) window.parent.postMessage(msg, '*'); } catch (e) { /* ignore */ }
        try { if (window.QXNotesHost && window.QXNotesHost.postMessage) window.QXNotesHost.postMessage(JSON.stringify(msg)); } catch (e) { /* ignore */ }
    }

    /* ---------------------------------------------------------------- TeX */
    const km = (s, display) => window.katex
        ? katex.renderToString(s, { throwOnError: false, strict: 'ignore', displayMode: !!display })
        : `<code>${esc(s)}</code>`;
    // split a display formula at top-level '=' (outside braces and \left..\right) so it can be written in step by step
    function splitTex(s) {
        const out = [];
        let depth = 0, cur = '';
        for (let i = 0; i < s.length; i++) {
            const c = s[i];
            if (c === '\\') {
                const m = s.slice(i).match(/^\\(left|right)\b/);
                if (m) depth += m[1] === 'left' ? 1 : -1;
                const w = s.slice(i).match(/^\\([A-Za-z]+|.)/)[0];
                cur += w; i += w.length - 1; continue;
            }
            if (c === '{') depth++;
            if (c === '}') depth--;
            if (c === '=' && depth === 0 && cur.trim()) { out.push(cur); cur = ''; }
            cur += c;
        }
        if (cur.trim()) out.push(cur);
        return out;
    }
    const texBlock = (s, role, cls = '') =>
        `<div class="tex r-${role || 'ink'} ${cls}">${splitTex(s).map(c => `<span class="chunk">${km(c)}</span>`).join('')}</div>`;
    const inline = line => line.split('$').map((p, i) => i % 2 ? km(p) : esc(p)).join('');

    /* ---------------------------------------------------------------- audio (tap only) */
    const player = new Audio();
    player.preload = 'none';
    let playing = null;   // the button whose clip is playing
    const ICON = {
        play: '<svg viewBox="0 0 16 16"><path d="M4 2.5v11l9-5.5z"/></svg>',
        stop: '<svg viewBox="0 0 16 16"><rect x="3.5" y="3.5" width="9" height="9" rx="1"/></svg>',
        replay: '<svg viewBox="0 0 16 16"><path d="M8 2.5a5.5 5.5 0 1 1-5.2 3.7l1.4.5A4 4 0 1 0 8 4v2L4.8 3.2 8 .5z"/></svg>',
    };
    const fmt = s => s ? `0:${String(Math.round(s)).padStart(2, '0')}` : '';
    // AAC everywhere it decodes (phones); the Opus copy otherwise
    const AAC = (() => { try { return !!new Audio().canPlayType('audio/mp4; codecs="mp4a.40.2"'); } catch (e) { return false; } })();
    const srcOf = a => (!AAC && a.opus) ? a.opus : a.src;
    function listenBtn(a, voice) {
        if (!a) return `<button type="button" class="listen" disabled title="This step has no narration clip yet">No narration yet</button>`;
        return `<button type="button" class="listen" data-src="${esc(srcOf(a))}" data-secs="${a.secs || ''}" aria-label="Play narration${voice === 'alt' ? ' (second voice)' : ''}">`
            + `${ICON.play}<span class="l">Listen</span> <span class="t">${fmt(a.secs)}</span></button>`;
    }
    function setBtn(btn, mode) {
        if (!btn) return;
        btn.classList.toggle('playing', mode === 'stop');
        btn.innerHTML = ICON[mode] + `<span class="l">${{ play: 'Listen', stop: 'Stop', replay: 'Replay' }[mode]}</span> <span class="t">${fmt(+btn.dataset.secs)}</span>`;
    }
    function stopAudio(mode = 'replay') {
        if (!playing) return;
        player.pause();
        setBtn(playing, mode);
        playing = null;
    }
    function play(btn) {
        if (!btn || btn.disabled) return;
        if (playing === btn) { stopAudio('play'); return; }
        stopAudio(playing && playing.dataset.done ? 'replay' : 'play');   // the other clip stops; its button resets
        player.src = btn.dataset.src;
        playing = btn;
        setBtn(btn, 'stop');
        player.play().catch(() => { setBtn(btn, 'play'); playing = null; });
    }
    player.addEventListener('ended', () => { if (playing) { playing.dataset.done = '1'; setBtn(playing, 'replay'); playing = null; } });

    /* ---------------------------------------------------------------- render */
    let S, fig, cards = [], workBeats = [], active = -1, seenMax = -1, locked = true, narrate = false;

    function beatHtml(b, n) {
        const say = b.say ? `<p class="say">${esc(b.say)}</p>` : '';
        const L = listenBtn(b.audio, b.voice);
        const tex = b.tex ? texBlock(b.tex, b.tex_role || (b.kind === 'unknown' ? 'unknown' : 'ink')) : '';
        const note = b.note ? `<p class="note">${esc(b.note)}</p>` : '';
        switch (b.kind) {
            case 'plan': return `<div class="kind">Plan</div>${say}${tex}${L}`;
            case 'given': return `<div class="kind">Given</div>${say}${tex}${L}`;
            case 'unknown': return `<div class="kind">Find</div>${say}${tex}${L}`;
            case 'step': return `<div class="kind">Step ${n}</div>${say}${tex}${note}${L}`;
            case 'check': return `<div class="kind">Check</div>${say}${tex}${note}${L}`;
            case 'predict': return `<div class="kind">Predict first</div><p class="predict-ask">${esc(b.text)}</p>`
                + `<button type="button" class="btn show-reveal">I've thought about it. Show me</button>`
                + `<div class="reveal" hidden>${esc(b.reveal.text)}<p class="say">${esc(b.reveal.say)}</p>${listenBtn(b.reveal.audio)}</div>`
                + `<p class="say small" style="margin-top:10px">${esc(b.say)}</p>${L}`;
            case 'answer': return `<div class="kind">Answer</div>${optionsHtml(true)}${whyHtml()}${say}${L}`;
            case 'trap': return `<div class="kind">Common mistake</div><p class="text">${esc(b.text)}</p>${say}${L}`;
            case 'takeaway': return `<div class="kind">Remember</div><p class="text">${esc(b.text)}</p>${say}${L}`;
            case 'concept': {
                const c = S.concept || {};
                return `<div class="kind">If this still feels shaky</div>${say}`
                    + `<button type="button" class="btn concept-go" style="margin-top:10px">▶ Rewatch: ${esc(c.label)}${c.at ? ` · ${esc(S.meta.model || 'model')} video at ${esc(c.at)}` : ''}</button><br>${L}`;
            }
            case 'summary': return `<div class="kind">Full working</div>` + workBeats
                .filter(x => x.tex && ['given', 'unknown', 'step', 'check'].includes(x.kind))
                .map(x => texBlock(x.tex, x.tex_role || (x.kind === 'unknown' ? 'unknown' : 'ink'), 'written instant')).join('');
            default: return `${say}${tex}${L}`;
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
        return `<ul class="why">${rows.map(r => `<li class="${r.n === picked ? 'mine' : ''}"><b>(${r.n}) ${km(r.o.tex)}</b> ${r.n === picked ? '(your pick) ' : ''}${esc(r.o.why_wrong)}</li>`).join('')}</ul>`;
    }

    function render(app) {
        const beats = S.beats, gi = beats.findIndex(b => b.kind === 'gate');
        const pre = beats.slice(0, gi);
        workBeats = beats.slice(gi + 1);
        const intro = pre.find(b => b.kind === 'intro'), q = pre.find(b => b.kind === 'question');
        let stepN = 0;
        app.innerHTML = `
        <header class="sp-top"><div class="sp-chip">${esc(S.meta.chip)}</div>
            <button type="button" class="sp-narrate" aria-pressed="false" title="Play each step's narration as you reach it">${ICON.play} Narrate</button></header>
        <div class="sp">
          <div class="q-wrap">
            <h1 class="title">${esc(S.meta.title)}</h1>
            ${intro ? `<div class="card"><p class="say small">${esc(intro.say)}</p>${listenBtn(intro.audio)}</div>` : ''}
            <div class="card"><div class="kind">Question</div>
              <div class="stem">${S.question.stem.map(l => `<p>${inline(l)}</p>`).join('')}</div>
              ${optionsHtml(false)}${q ? listenBtn(q.audio) : ''}</div>
            <div class="card gate" id="gate"><div class="ring"><svg viewBox="0 0 64 64"><circle class="bg" cx="32" cy="32" r="27"/><circle class="fg" cx="32" cy="32" r="27"/></svg><b>${S.gate.seconds}</b></div>
              <div class="g-body"><p class="g-text">${esc(S.gate.text)}</p>
                <button type="button" class="btn link g-skip">Skip, show the working</button></div></div>
          </div>
          <section class="work" id="work" hidden>
            <div class="stage"><div class="fig" id="fig"></div>${S.figure && S.figure.caption ? `<div class="cap">${esc(S.figure.caption)}</div>` : ''}</div>
            <div><ol class="beats">${workBeats.map((b, i) => `<li class="card beat ahead k-${b.kind} ${b.kind === 'summary' ? 'summary' : ''}" data-i="${i}" id="b-${esc(b.id)}">${beatHtml(b, b.kind === 'step' ? ++stepN : 0)}</li>`).join('')}</ol>
            <div class="end-pad"></div></div>
          </section>
        </div>
        <button type="button" class="next" hidden>Next step ↓</button>`;
        cards = $$('.beat', app);
        if (S.figure) {
            fig = QXSolFig.create($('#fig', app), S.figure, (S.computed || {}).figure);
            fig.setLayers(['base'], true);
        } else $('.stage', app).hidden = true;
        wire(app);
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
        const b = st && !st.hidden ? st.getBoundingClientRect().bottom : 60;
        return b + (innerHeight - b) * 0.42;
    }
    function scrollToCard(i) {
        const c = cards[i];
        if (!c) return;
        const y = c.getBoundingClientRect().top - readingLine() + 24;
        window.scrollBy({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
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
    function write(k, animate) {
        const c = cards[k];
        c.classList.add('seen');
        $$('.tex:not(.written)', c).forEach(t => {
            if (!animate) { t.classList.add('instant', 'written'); return; }
            $$('.chunk', t).forEach((ch, j) => { ch.style.transitionDelay = `${j * 0.6}s`; });
            requestAnimationFrame(() => requestAnimationFrame(() => t.classList.add('written')));
        });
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
        if (i > seenMax) {
            for (let k = seenMax + 1; k <= i; k++) write(k, k === i);
            seenMax = i;
        }
        cards.forEach((c, k) => {
            c.classList.toggle('active', k === i);
            c.classList.toggle('past', k !== i && k <= seenMax);
            c.classList.toggle('ahead', k > seenMax);
        });
        // a predict beat you scrolled past reveals itself
        cards.forEach((c, k) => { if (k < i && workBeats[k].kind === 'predict') reveal(c, false); });
        if (fig) {
            const layers = i >= 0 ? figureStateAt(i) : null;
            fig.setLayers(layers || ['base'], !layers);
            if (i >= 0 && (workBeats[i].fig || {}).fx === 'pulse' && prev !== i) setTimeout(() => fig.pulse(), 250);
        }
        if (narrate && i >= 0 && i !== prev) {
            const btn = $(':scope > .listen:not(:disabled)', cards[i]);   // the beat's own clip, not a predict reveal
            if (btn) play(btn);
        }
        const nx = $('.next');
        nx.hidden = locked || i >= cards.length - 1;
        if (i >= 0) tellHost({ type: 'qx-solution:step', id: S.question_id, index: i, beat: workBeats[i].id });
        if (i === cards.length - 1) tellHost({ type: 'qx-solution:done', id: S.question_id });
    }
    function reveal(card, withAudio) {
        const r = $('.reveal', card), b = $('.show-reveal', card);
        if (!r || !r.hidden) return;
        r.hidden = false;
        if (b) b.hidden = true;
        if (withAudio && narrate) play($('.listen', r));
    }

    function wire(app) {
        app.addEventListener('click', e => {
            const l = e.target.closest('.listen');
            if (l) { play(l); return; }
            const sr = e.target.closest('.show-reveal');
            if (sr) { reveal(sr.closest('.beat'), true); return; }
            if (e.target.closest('.concept-go')) {
                const c = S.concept || {};
                tellHost({ type: 'qx-solution:concept', id: S.question_id, video: c.video, at: c.at, label: c.label });
                e.target.closest('.concept-go').textContent = `Opening the ${S.meta.model || 'model'} video at ${c.at} in the app…`;
                return;
            }
            const nb = e.target.closest('.sp-narrate');
            if (nb) {
                narrate = !narrate;
                nb.setAttribute('aria-pressed', String(narrate));
                if (narrate && active >= 0) play($(':scope > .listen:not(:disabled)', cards[active]));
                else stopAudio();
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
        if (S.schema !== 'qx-solution' || !/^1\./.test(S.schema_version)) {
            app.innerHTML = '<p class="sp sp-loading">This solution needs a newer version of the page.</p>';
            return;
        }
        document.title = `${S.meta.title} · Solution`;
        render(app);
        tellHost({ type: 'qx-solution:ready', id });
    }
    window.QXSolution = { splitTex };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
