/* Tool gallery: every explanation tool (data/tools.json, written by tools/blocks.py catalog) on its own, with its
   examples from different classes, a player for its beats, and the JSON block an author writes for it.

   QXGallery.mount(el, { link: id => href })   // link: where a question that uses the tool opens
   Used by tools.html (and the review copy).
*/
(function () {
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => [...r.querySelectorAll(s)];
    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;

    async function json(url) {
        const r = await fetch(url);
        if (!r.ok) throw new Error(url);
        return r.json();
    }

    // which questions use which tool (from the built solutions next to the page)
    async function usage() {
        const out = {};
        try {
            const ids = (await json('data/index.json')).questions;
            const specs = await Promise.all(ids.map(id => json(`data/${id}.json`).catch(() => null)));
            specs.filter(s => s && s.schema_version === '3.2').forEach(s =>
                (s.computed.tools || []).forEach(t => (out[t] = out[t] || []).push({ id: s.question_id, title: s.meta.title, type: s.question.type })));
        } catch (e) { /* the gallery works without it */ }
        return out;
    }

    const TYPE = { mcq: 'MCQ', one_word: 'One word', statements: 'Statements', assertion_reason: 'Assertion–reason', match: 'Match', true_false: 'True / false', open: 'Written answer' };

    function card(t, used, link) {
        const ex = t.examples;
        return `<article class="gx" id="tool-${t.name}">
            <header><h2>${esc(t.label)}</h2><code>${esc(t.name)}</code></header>
            <p class="gx-what">${esc(t.what)}</p>
            <p class="gx-use"><b>Use it for</b> ${esc(t.use_when)}</p>
            ${ex.length > 1 ? `<div class="gx-ex" role="tablist">${ex.map((e, i) => `<button type="button" role="tab" aria-selected="${!i}" data-i="${i}">Class ${e.class} · ${esc(e.subject)}</button>`).join('')}</div>` : ''}
            <p class="gx-topic"></p>
            <div class="gx-demo"></div>
            <div class="gx-ctl"><button type="button" class="gx-play">▶ Play</button><button type="button" class="gx-next">Next beat</button><button type="button" class="gx-all">Show all</button>
              <span class="gx-count"></span></div>
            <p class="gx-beats">Appears ${esc(t.beats)}.</p>
            <details class="gx-json"><summary>The JSON block an author writes</summary><pre></pre></details>
            ${used && used.length ? `<p class="gx-used"><b>Used in</b> ${used.map(u => `<a href="${esc(link(u.id))}">${esc(u.title)} <small>${esc(TYPE[u.type] || u.type)}</small></a>`).join('')}</p>` : ''}
        </article>`;
    }

    function wire(el, t) {
        let i = 0, k = 0, timer = null;
        const demo = $('.gx-demo', el), count = $('.gx-count', el);
        const units = () => $$('.bt', demo);
        const show = n => {
            k = Math.max(0, Math.min(n, units().length));
            units().forEach((u, j) => u.classList.toggle('in', j < k));
            QXTools.sync(demo);
            count.textContent = `beat ${k} of ${units().length}`;
        };
        const stop = () => { clearInterval(timer); timer = null; $('.gx-play', el).textContent = '▶ Play'; };
        const load = n => {
            stop();
            i = n;
            const e = t.examples[i];
            $('.gx-topic', el).textContent = `Class ${e.class} · ${e.subject} · ${e.topic}`;
            demo.innerHTML = QXTools.html({ tool: t.name, data: e.data });
            $('pre', el).textContent = JSON.stringify({ tool: t.name, data: e.data }, null, 2);
            $$('.gx-ex button', el).forEach(b => b.setAttribute('aria-selected', String(+b.dataset.i === i)));
            show(units().length);   // start with the whole tool in view; Play shows how it builds up
        };
        $$('.gx-ex button', el).forEach(b => b.addEventListener('click', () => load(+b.dataset.i)));
        $('.gx-next', el).addEventListener('click', () => { stop(); show(k >= units().length ? 1 : k + 1); });
        $('.gx-all', el).addEventListener('click', () => { stop(); show(units().length); });
        $('.gx-play', el).addEventListener('click', () => {
            if (timer) return stop();
            show(0);
            if (REDUCED) return show(units().length);
            $('.gx-play', el).textContent = '❚❚ Pause';
            timer = setInterval(() => { if (k >= units().length) stop(); else show(k + 1); }, 900);
        });
        load(0);
    }

    async function mount(root, opts = {}) {
        const link = opts.link || (id => `index.html?q=${encodeURIComponent(id)}`);
        let cat;
        try { cat = await json('data/tools.json'); } catch (e) { root.innerHTML = '<p class="msg">The tool catalog is missing: run tools/blocks.py catalog.</p>'; return; }
        await QXTools.ready(cat.tools.map(t => ({ tool: t.name }))).catch(() => {});   // the figure library and chem-core, for the figure and reaction examples
        // the notes' maths figure tools, for a maths example that plays one ({tool: 'factor_tree', …})
        if (window.QXMathMotion) await QXMathMotion.ready(cat.tools.filter(t => t.name === 'maths').flatMap(t => t.examples.map(e => e.data)), QXTools.notes).catch(() => {});
        const used = await usage();
        const by = g => cat.tools.filter(t => t.group === g);
        const GROUP = { Explain: 'Explain', Compare: 'Compare', Process: 'Show a process', Chemistry: 'Chemistry', Figures: 'Figures and labelled diagrams' };
        root.innerHTML = `<header class="gx-top">
            <h1>Explanation tools</h1>
            <p>${cat.tools.length} simple tools to explain a theory question, for classes 6 to 12. A solution is a few steps; each step uses whichever tools explain it best. </p>
            <p class="gx-fig"><b>Figures</b> work like the numericals: a question pins one figure from the notes' figure library (labelled cells and organs, the taxonomic hierarchy, binomial names, cycles, graphs, apparatus …) above its steps while you scroll, and words in the steps written <code>[[part|words]]</code> light up that part. A step can change the figure (numbers → names). ${(opts.figDemo ? `<a href="${esc(opts.figDemo)}">See it on a labelled question</a>` : '')}</p>
            <nav aria-label="Tools">${cat.groups.filter(g => by(g).length).map(g => `<div><span>${esc(GROUP[g] || g)}</span>${by(g).map(t => `<a href="#tool-${t.name}">${esc(t.label)}</a>`).join('')}</div>`).join('')}</nav>
          </header>
          ${cat.groups.filter(g => by(g).length).map(g => `<section class="gx-g"><h2 class="gx-gh">${esc(GROUP[g] || g)}</h2>${by(g).map(t => card(t, used[t.name], link)).join('')}</section>`).join('')}`;
        cat.tools.forEach(t => wire($(`#tool-${t.name}`, root), t));
        // an in-page link must not change location.hash where the hash picks the page (review copy): scroll instead
        root.addEventListener('click', e => {
            const a = e.target.closest('a[href^="#tool-"]');
            if (!a) return;
            e.preventDefault();
            $(a.getAttribute('href'), root).scrollIntoView({ behavior: REDUCED ? 'auto' : 'smooth' });
        });
    }
    window.QXGallery = { mount };
})();
