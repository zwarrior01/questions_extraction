/* Figure bank page: reads data/figures/index.json and each chapter's bank, draws every figure with QXFigures. */
document.addEventListener('DOMContentLoaded', async () => {
    const F = window.QXFigures, esc = F.esc;
    const $ = s => document.querySelector(s);
    const main = $('#fg-main'), rail = $('#fg-rail');
    const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } } };
    // view: "book" draws each figure as printed; "explore" draws its understanding version (f.explore) where it has one.
    // views: the cards switched on their own, by id
    const state = { mode: store.get('qx_fig_label_mode') || 'text', view: store.get('qx_fig_view') === 'explore' ? 'explore' : 'book', views: {}, q: '', cls: '', subj: '', origin: '' };
    let chapters = [];

    // sticky toolbar sits under the header, whatever height the header wraps to
    const bar = $('#fg-bar');
    const measure = () => document.documentElement.style.setProperty('--hdr', `${bar.offsetHeight}px`);
    measure();
    window.addEventListener('resize', measure);

    // ---- theme (same key as the notes and the main app) ----
    $('#fg-theme').addEventListener('click', () => {
        const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        store.set('qx_theme', next);
    });

    // ---- data ----
    const getJSON = async url => {   // a request that hangs (e.g. the server restarting) fails after 15 s instead of loading forever
        const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 15000);
        try {
            const r = await fetch(url, { cache: 'no-cache', signal: ctl.signal });
            if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
            return await r.json();
        } finally { clearTimeout(timer); }
    };
    try {
        // chemistry figures draw atoms from the element data
        if (F.chem && !F.chem.data()) { try { F.chem.setData(await getJSON('data/elements.json')); } catch (e) { /* chemistry figures show their own error */ } }
        const index = await getJSON('data/figures/index.json');
        chapters = await Promise.all((index.chapters || []).map(async c => {
            const bank = await getJSON(`data/figures/${encodeURIComponent(c.file)}`);
            return Object.assign({}, c, bank);
        }));
    } catch (e) {
        main.innerHTML = `<p class="fg-empty">Could not load the figure bank (${esc(e.name === 'AbortError' ? 'the server did not answer' : e.message)}). <button type="button" class="fg-btn" onclick="location.reload()">Try again</button><br><br>If the files are missing, build them with <code>python experiments/notes_gen/figure_bank.py</code>.</p>`;
        return;
    }
    const order = c => [c.class || '', c.subject || '', +c.chapter_number || 0];
    chapters.sort((a, b) => { const x = order(a), y = order(b); return x[0].localeCompare(y[0], undefined, { numeric: true }) || x[1].localeCompare(y[1]) || x[2] - y[2]; });

    const fill = (sel, values) => { values.forEach(v => sel.insertAdjacentHTML('beforeend', `<option value="${esc(v)}">${esc(v)}</option>`)); };
    fill($('#fg-class'), [...new Set(chapters.map(c => c.class).filter(Boolean))]);
    fill($('#fg-subject'), [...new Set(chapters.map(c => c.subject).filter(Boolean))].sort());
    chapters.forEach(c => $('#fg-jump').insertAdjacentHTML('beforeend', `<option value="ch-${esc(c.chapter_id)}">${esc(`${c.subject} · Ch ${c.chapter_number} ${c.chapter}`)}</option>`));

    // ---- rendering ----
    const labelled = tool => !!(F.families[tool] && F.families[tool].params && F.families[tool].params.label_mode);
    const safeId = s => String(s).replace(/[^\w-]/g, '-');
    const narrow = () => window.innerWidth < 700;
    const draw = (f, suffix) => {
        let params = labelled(f.tool) && state.mode !== 'text' ? Object.assign({}, f.params, { label_mode: state.mode }) : f.params;
        // phones: panels stack in one column so their labels stay readable
        if (f.tool === 'panels' && narrow() && suffix !== 'lg') params = Object.assign({}, params, { columns: 1 });
        // figures with sliders (physics tools) are live in the bank too; f.controls narrows or retunes them
        return (F.renderLive || F.renderSafe)(f.tool, params, { id: safeId(`${f.id}-${suffix}`), label: f.title || f.caption || f.tool, controls: f.controls });
    };
    // the figure as the card shows it now: the book's values, or its explore version (own values, maybe its own tool)
    const exploring = f => !!f.explore && (state.views[f.id] || state.view) === 'explore';
    const shown = f => exploring(f) ? Object.assign({}, f, { tool: f.explore.tool || f.tool, params: f.explore.params, controls: f.explore.controls }) : f;
    const isWide = svgText => {
        const m = /viewBox="0 0 ([\d.]+) ([\d.]+)"/.exec(svgText);
        return !!m && +m[1] >= 680 && +m[1] / +m[2] > 1.55;
    };
    const matches = (c, f) => {
        if (state.origin === 'explore' ? !f.explore : state.origin && f.origin !== state.origin) return false;
        if (!state.q) return true;
        const hay = [f.book_ref, f.title, f.caption, f.tool, f.section, c.chapter, c.subject, c.unit].join(' ').toLowerCase();
        return state.q.toLowerCase().split(/\s+/).filter(Boolean).every(w => hay.includes(w));
    };
    const visible = () => chapters
        .filter(c => (!state.cls || c.class === state.cls) && (!state.subj || c.subject === state.subj))
        .map(c => Object.assign({}, c, { shown: (c.figures || []).filter(f => matches(c, f)) }))
        .filter(c => c.shown.length);

    // book figures drawn once per label mode (some 3-D ones take seconds); re-renders (filters, Book/Explore) reuse them
    const drawnBook = new Map();
    // cards in book order on a 2-column grid: a card that would sit alone before a full-width figure takes the row too
    function grid(c, figs) {
        // the layout follows the book figure (or explore.wide, for an explore view that needs the full row), so switching a
        // card to Explore never reflows the grid
        const drawn = figs.map(f => {
            const key = `${f.id}|${state.mode}|${narrow()}`;
            const book = drawnBook.get(key) || drawnBook.set(key, draw(f, state.mode)).get(key);
            const svgText = exploring(f) ? draw(shown(f), state.mode) : book;
            return { f, svgText, wide: isWide(book) || f.tool === 'panels' || !!(f.explore && f.explore.wide) };
        });
        let col = 0;
        drawn.forEach((d, i) => {
            if (d.wide) { col = 0; return; }
            const next = drawn[i + 1];
            if (col === 0 && next && next.wide) d.solo = true;
            col = d.solo ? 0 : (col + 1) % 2;
        });
        return `<div class="fg-grid">${drawn.map(d => card(c, d.f, d)).join('')}</div>`;
    }

    function card(c, f, d) {
        const svgText = d.svgText, ex = exploring(f);
        const seg = f.explore ? `<span class="fg-seg" role="group" aria-label="Book figure or explore it">${['book', 'explore'].map(v =>
            `<button type="button" data-act="view" data-view="${v}" data-id="${esc(f.id)}" class="${(ex ? 'explore' : 'book') === v ? 'on' : ''}" aria-pressed="${(ex ? 'explore' : 'book') === v}">${v === 'book'
                ? '<i class="fa-solid fa-book-open" aria-hidden="true"></i> Book' : '<i class="fa-solid fa-hand-pointer" aria-hidden="true"></i> Explore'}</button>`).join('')}</span>` : '';
        const ref =f.book_ref || (f.origin === 'notes' ? `Notes ${f.section}` : f.origin === 'extra' ? 'Beyond the book' : f.id);
        const key = !ex && state.mode === 'numbers' && labelled(f.tool) && F.bio ? (() => { try { return F.bio.answerKey(f.tool, f.params, { id: safeId(`${f.id}-key`) }); } catch (e) { return []; } })() : [];
        const status = f.status === 'error'
            ? `<span class="fg-pill bad" title="${esc((f.errors || []).join('; '))}"><i class="fa-solid fa-triangle-exclamation" aria-hidden="true"></i> needs a fix</span>`
            : `<span class="fg-pill ok" title="Values checked by code; drawing reviewed"><i class="fa-solid fa-check" aria-hidden="true"></i> checked</span>`;
        return `<article class="fg-card${d.wide ? ' wide' : d.solo ? ' solo' : ''}" id="${esc(f.id)}" data-id="${esc(f.id)}">
            <div class="fg-card-top"><span class="fg-ref">${esc(ref)}</span>${f.section ? `<span class="fg-pill" title="Textbook section">§ ${esc(f.section)}</span>` : ''}
                ${f.origin === 'notes' && (f.used_in || []).length > 1 ? `<span class="fg-pill" title="Also used in">also ${esc(f.used_in.slice(1).join(', '))}</span>` : ''}<span class="spacer"></span>${seg}${status}
                <button type="button" class="fg-btn fg-icon" data-act="open" data-id="${esc(f.id)}" title="Enlarge" aria-label="Enlarge"><i class="fa-solid fa-up-right-and-down-left-from-center" aria-hidden="true"></i></button></div>
            <figure class="figure fg-figure">${svgText}</figure>
            <div class="fg-body">
                <h3>${esc(f.title || '')}</h3>
                ${f.caption && f.caption !== f.title ? `<p class="fg-cap">${esc(f.caption)}</p>` : ''}
                ${ex && f.explore.why ? `<p class="fg-why"><i class="fa-solid fa-lightbulb" aria-hidden="true"></i> ${esc(f.explore.why)}</p>` : ''}
                ${svgText.includes('fig-label') && state.mode === 'text' ? '<p class="fg-hint"><i class="fa-regular fa-hand-pointer" aria-hidden="true"></i> Tap or hover a label to highlight that part.</p>' : ''}
                ${f.status === 'error' ? `<p class="fg-err">${esc((f.errors || []).join('; '))}</p>` : ''}
                ${key.length ? `<details class="fg-key"><summary>Answer key</summary><ol>${key.map(k => `<li>${esc(k.text)}</li>`).join('')}</ol></details>` : ''}
                <div class="fg-foot"><code title="Figure tool">${esc(shown(f).tool)}</code><span class="spacer"></span>
                    <button type="button" class="fg-btn" data-act="svg" data-id="${esc(f.id)}" title="Download as an SVG file"><i class="fa-solid fa-download" aria-hidden="true"></i> SVG</button>
                    <button type="button" class="fg-btn" data-act="spec" data-id="${esc(f.id)}" title="Copy the tool and values (to reuse in a note or question)"><i class="fa-regular fa-copy" aria-hidden="true"></i> Values</button>
                    <button type="button" class="fg-btn" data-act="id" data-id="${esc(f.id)}" title="Copy the figure id"><i class="fa-solid fa-hashtag" aria-hidden="true"></i> Id</button>
                </div>
            </div></article>`;
    }

    function render() {
        const list = visible();
        const total = list.reduce((a, c) => a + c.shown.length, 0), all = chapters.reduce((a, c) => a + (c.figures || []).length, 0);
        $('#fg-count').textContent = total === all ? `${all} figures · ${chapters.length} chapters` : `${total} of ${all} figures`;
        if (!list.length) { main.innerHTML = '<p class="fg-empty">No figures match. Clear the search or filters.</p>'; rail.innerHTML = ''; return; }
        main.innerHTML = list.map(c => {
            const tb = c.shown.filter(f => f.origin === 'textbook'), ex = c.shown.filter(f => f.origin === 'extra'), nt = c.shown.filter(f => f.origin !== 'textbook' && f.origin !== 'extra');
            const errs = (c.figures || []).filter(f => f.status === 'error').length;
            return `<section class="fg-chapter" id="ch-${esc(c.chapter_id)}">
                <div class="fg-ch-head"><span class="eyebrow">${esc([c.class, c.subject, c.unit].filter(Boolean).join(' · '))}</span>
                    <h2><span class="num">Chapter ${esc(c.chapter_number)} ·</span> ${esc(c.chapter)}</h2>
                    <div class="meta">${c.textbook ? `<span class="fg-pill"><i class="fa-solid fa-book" aria-hidden="true"></i> ${c.textbook} from the textbook</span>` : ''}${c.extra ? `<span class="fg-pill"><i class="fa-solid fa-flask" aria-hidden="true"></i> ${c.extra} beyond the book</span>` : ''}${c.notes ? `<span class="fg-pill"><i class="fa-solid fa-note-sticky" aria-hidden="true"></i> ${c.notes} in notes</span>` : ''}${(c.figures || []).some(f => f.explore) ? `<span class="fg-pill" title="Figures with an Explore version: sliders, Play or taps, and why"><i class="fa-solid fa-hand-pointer" aria-hidden="true"></i> ${(c.figures || []).filter(f => f.explore).length} to explore</span>` : ''}${errs ? `<span class="fg-pill bad">${errs} need a fix</span>` : ''}</div></div>
                ${tb.length ? `<h3 class="fg-group-title">From the textbook${c.book ? ` · ${esc(c.book)}` : ''}</h3>${grid(c, tb)}` : ''}
                ${ex.length ? `<h3 class="fg-group-title">Beyond the book${c.extra_title ? ` · ${esc(c.extra_title)}` : ''}</h3>${grid(c, ex)}` : ''}
                ${nt.length ? `<h3 class="fg-group-title">Used in notes</h3>${grid(c, nt)}` : ''}
            </section>`;
        }).join('');
        // rail: class → subject → chapter
        let html = '<h2>Chapters</h2>', lastC = null, lastS = null;
        list.forEach(c => {
            if (c.class !== lastC) { html += `<div class="fg-rail-class">${esc(c.class || 'Other')}</div>`; lastC = c.class; lastS = null; }
            if (c.subject !== lastS) { html += `<div class="fg-rail-subj">${esc(c.subject || '')}</div>`; lastS = c.subject; }
            html += `<a href="#ch-${esc(c.chapter_id)}" data-ch="ch-${esc(c.chapter_id)}"><span>${esc(c.chapter_number)}. ${esc(c.chapter)}</span><span class="n">${c.shown.length}</span></a>`;
        });
        rail.innerHTML = html;
        if (F.wireLive) F.wireLive(main);
        watchChapters();
    }

    // highlight the chapter in view
    let io;
    function watchChapters() {
        if (io) io.disconnect();
        if (!('IntersectionObserver' in window)) return;
        io = new IntersectionObserver(es => {
            es.filter(e => e.isIntersecting).forEach(e => {
                rail.querySelectorAll('a').forEach(a => a.classList.toggle('on', a.dataset.ch === e.target.id));
            });
        }, { rootMargin: '-35% 0px -60% 0px' });
        document.querySelectorAll('.fg-chapter').forEach(s => io.observe(s));
    }

    // ---- actions ----
    const find = id => { for (const c of chapters) { const f = (c.figures || []).find(x => x.id === id); if (f) return [c, f]; } return [null, null]; };
    const flashBtn = (btn, text) => { const old = btn.innerHTML; btn.classList.add('done'); btn.innerHTML = `<i class="fa-solid fa-check" aria-hidden="true"></i> ${text}`; setTimeout(() => { btn.classList.remove('done'); btn.innerHTML = old; }, 1400); };
    const copy = async (text, btn, done) => {
        try { await navigator.clipboard.writeText(text); flashBtn(btn, done); }
        catch (e) { window.prompt('Copy:', text); }
    };
    // a standalone SVG: page colours (CSS variables) resolved to their current values, base styles inlined
    function standalone(svgText) {
        const cs = getComputedStyle(document.documentElement);
        const resolve = s => s.replace(/var\((--[\w-]+)(?:,\s*([^()]*))?\)/g, (m, name, fb) => cs.getPropertyValue(name).trim() || (fb || '').trim() || '#000');
        const style = `<style>text{font-family:Caveat,Kalam,cursive;fill:${resolve('var(--ink)')}}.axis{stroke:${resolve('var(--ink)')};stroke-width:2;fill:none}.curve{stroke:${resolve('var(--ink)')};stroke-width:2.6;fill:none;stroke-linecap:round}</style>`;
        return resolve(svgText).replace(/^<svg /, '<svg xmlns="http://www.w3.org/2000/svg" ').replace(/(<svg[^>]*>)/, `$1${style}`);
    }
    main.addEventListener('click', e => {
        const btn = e.target.closest('[data-act]');
        if (btn) {
            const [, f] = find(btn.dataset.id);
            if (!f) return;
            const s = shown(f);
            if (btn.dataset.act === 'view') switchCard(f, btn.dataset.view);
            else if (btn.dataset.act === 'open') openDialog(f.id);
            else if (btn.dataset.act === 'spec') copy(JSON.stringify({ figure_id: f.id, tool: s.tool, params: s.params, ...(exploring(f) ? { view: 'explore' } : {}) }, null, 2), btn, 'Copied');
            else if (btn.dataset.act === 'id') copy(f.id, btn, 'Copied');
            else if (btn.dataset.act === 'svg') {
                // the still figure (a live one would come wrapped in its sliders)
                const p = labelled(s.tool) && state.mode !== 'text' ? Object.assign({}, s.params, { label_mode: state.mode }) : s.params;
                const blob = new Blob([standalone(F.renderSafe(s.tool, p, { id: safeId(`${f.id}-dl`) }))], { type: 'image/svg+xml' });
                const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: `${f.id}${state.mode !== 'text' && labelled(f.tool) ? `-${state.mode}` : ''}.svg` });
                document.body.appendChild(a); a.click(); a.remove();
                setTimeout(() => URL.revokeObjectURL(a.href), 2000);
                flashBtn(btn, 'Saved');
            }
            return;
        }
    });
    // one card between Book and Explore: redrawn in place (same grid slot), the rest of the page untouched
    function switchCard(f, view) {
        state.views[f.id] = view;
        const el = document.getElementById(f.id);
        if (!el) return;
        const c = chapters.find(x => (x.figures || []).includes(f));
        const key = `${f.id}|${state.mode}|${narrow()}`;
        const svgText = exploring(f) ? draw(shown(f), state.mode) : drawnBook.get(key) || draw(f, state.mode);
        el.outerHTML = card(c, f, { svgText, wide: el.classList.contains('wide'), solo: el.classList.contains('solo') });
        const now = document.getElementById(f.id);
        if (F.wireLive) F.wireLive(now);
        const b = now.querySelector(`[data-act="view"][data-view="${view}"]`);
        if (b) b.focus();
    }
    const dlg = $('#fg-dialog');
    function openDialog(id) {
        const [c, f] = find(id);
        if (!f) return;
        $('#fg-dlg-title').textContent = `${f.book_ref || `Notes ${f.section}`} · ${f.title || ''}${exploring(f) ? ' · Explore' : ''}`;
        $('#fg-dlg-fig').innerHTML = draw(shown(f), 'lg');
        if (F.wireLive) F.wireLive($('#fg-dlg-fig'));
        $('#fg-dlg-cap').textContent = `${exploring(f) && f.explore.why ? `${f.explore.why}  ` : `${f.caption || ''}`}${c ? `  (${c.subject}, Chapter ${c.chapter_number})` : ''}`;
        if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    }
    $('#fg-dlg-close').addEventListener('click', () => dlg.close());
    // hover / tap a label or a part to highlight it (shared with the notes and questions)
    F.interact(main);
    F.interact($('#fg-dlg-fig'));
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });

    // ---- controls ----
    document.querySelectorAll('[data-mode]').forEach(b => {
        b.classList.toggle('on', b.dataset.mode === state.mode);
        b.addEventListener('click', () => {
            state.mode = b.dataset.mode;
            store.set('qx_fig_label_mode', state.mode);
            document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('on', x === b));
            render();
        });
    });
    // every figure with an Explore version at once (a card's own switch overrides it until the next change here)
    document.querySelectorAll('[data-view-all]').forEach(b => {
        b.classList.toggle('on', b.dataset.viewAll === state.view);
        b.addEventListener('click', () => {
            state.view = b.dataset.viewAll;
            state.views = {};
            store.set('qx_fig_view', state.view);
            document.querySelectorAll('[data-view-all]').forEach(x => x.classList.toggle('on', x === b));
            render();
        });
    });
    let t;
    $('#fg-q').addEventListener('input', e => { clearTimeout(t); t = setTimeout(() => { state.q = e.target.value.trim(); render(); }, 150); });
    $('#fg-class').addEventListener('change', e => { state.cls = e.target.value; render(); });
    $('#fg-subject').addEventListener('change', e => { state.subj = e.target.value; render(); });
    $('#fg-origin').addEventListener('change', e => { state.origin = e.target.value; render(); });
    $('#fg-jump').addEventListener('change', e => { const el = document.getElementById(e.target.value); if (el) el.scrollIntoView({ behavior: 'smooth' }); e.target.value = ''; });

    render();
    let wasNarrow = narrow();
    window.addEventListener('resize', () => { if (narrow() !== wasNarrow) { wasNarrow = narrow(); render(); } });
    // deep link: gallery.html#<figure id> or #ch-<chapter id>
    const target = decodeURIComponent(location.hash.slice(1));
    if (target) {
        const el = document.getElementById(target);
        if (el) {
            el.scrollIntoView();
            if (el.classList.contains('fg-card')) { el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 2200); }
        }
    }
});
