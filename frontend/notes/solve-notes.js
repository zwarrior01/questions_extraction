/* "Solve with me" in the notes (prototype: notes-guided.html with the local fixture data/chapters/guided-70e43fcc).

   A note block {type: 'guided_practice', plan: <question id>, origin} becomes a practice card in the note, after the
   worked example it belongs with: the question, its ordinary worked solution (closed until asked for) and
   "Solve with me", which opens the existing guided activity (solve-guided.js, QXGuided.mount) in ONE solving panel:
     wide screens (≥ 1000 px)   beside the notes (a non-modal dialog); the notes column narrows and the line being
                                read keeps its place on screen
     phones and tablets         a full-screen view (a modal dialog); the notes stay where they were underneath
   Nothing opens on top of the panel: its confirmations are inline. Closing keeps the activity exactly as it is and
   reopening continues it; the state is also kept in this browser (localStorage, with the notes' other practice data,
   so the notes' "Clear my practice data" clears it), and a reload resumes.
   notes.js is not changed: it draws the block as a plain paragraph, and this file fills that row after each render
   (a real version would be a block type in notes.js). Static: it reads JSON files and writes nothing to a server. */
(function () {
    'use strict';
    const WIDE = window.matchMedia('(min-width: 1000px)');
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const math = el => { if (window.renderMathInElement) window.renderMathInElement(el, { delimiters: [{ left: '$', right: '$', display: false }], throwOnError: false }); };
    // in the notes' own storage (notes.js: 'qxnotes.v0.' + key), so "Clear my practice data" clears it too
    const KEY = id => `qxnotes.v0.guided.${id}`;
    try { Object.keys(localStorage).filter(k => k.startsWith('qx_guided.')).forEach(k => localStorage.removeItem(k)); } catch (e) { /* earlier prototype key */ }
    const loadState = id => { try { return JSON.parse(localStorage.getItem(KEY(id)) || 'null'); } catch (e) { return null; } };
    const keepState = (id, st) => { try { localStorage.setItem(KEY(id), JSON.stringify(st)); } catch (e) { /* this browser keeps nothing */ } };

    const plans = {};   // question id → Promise of its plan
    const getPlan = id => plans[id] || (plans[id] = fetch(`data/solve/guided/${id}.json`).then(r => { if (!r.ok) throw new Error(`no plan (${r.status})`); return r.json(); }));
    let blocks = {};    // block id → block, from the note this page shows
    const open = { id: null, inst: {}, trigger: null, modal: false, pushed: false, ignorePop: false };
    let panel = null;

    /* ---------- the note's guided blocks (the same files notes.js reads in chapter mode with ?src=files) ---------- */
    async function readBlocks() {
        const qp = new URLSearchParams(location.search), ch = qp.get('chapter');
        if (!ch) return;
        const base = `data/chapters/${encodeURIComponent(ch)}/`;
        const man = await (await fetch(base + 'manifest.json', { cache: 'no-store' })).json();
        const want = qp.get('topic') || (location.hash.match(/topic=([\d.]+)/) || [])[1];
        const topics = man.topics.filter(t => t.status === 'ready');
        const files = (topics.find(t => t.number === want) ? topics.filter(t => t.number === want) : topics).map(t => t.file);
        for (const f of files) {
            const note = await (await fetch(base + f, { cache: 'no-store' })).json();
            [...(note.intro || []), ...note.subtopics.flatMap(s => s.blocks || [])].filter(b => b.type === 'guided_practice').forEach(b => { blocks[b.id] = b; });
        }
    }

    /* ---------- the practice card in the note ---------- */
    // a saved attempt is mounted (out of sight) before its card is drawn, so the card can say where the student is
    const statusOf = id => (open.inst[id] ? open.inst[id].progress() : { started: false });
    function cardButtons(id) {
        const p = statusOf(id);
        const label = !p.started ? 'Solve with me' : p.finished ? 'Review my solution' : 'Continue solving';
        const where = !p.started || p.of == null ? '' : p.finished ? 'Solved. Your attempt is kept in this browser.'
            : p.review ? 'You were reading the worked solution.' : `You are on step ${p.step} of ${p.of}: ${p.label}.`;
        return { label, where };
    }
    async function fillCard(row, b) {
        const main = row.querySelector('.main');
        if (!main || main.querySelector('.gp-card')) return;
        let plan;
        try { plan = await getPlan(b.plan); } catch (e) { return; }   // the paragraph notes.js drew stays
        if (main.querySelector('.gp-card')) return;
        const C = QXGuided.compute(plan), T = t => QXGuided.fill(t, C.ctx), R = plan.review;
        if (!open.inst[b.plan] && loadState(b.plan)) mountInto(plan);
        const { label, where } = cardButtons(b.plan);
        main.innerHTML = `<div class="gp-card" data-plan="${esc(b.plan)}">
                <div class="gp-head"><span class="box-label"><i class="fa-solid fa-dumbbell" aria-hidden="true"></i> Additional practice</span>
                    <span class="gp-origin">${esc(b.origin || 'From the question bank, not a textbook example')}</span></div>
                <p class="prob">${esc(plan.source.question_text)}</p>
                <div class="gp-actions">
                    <button type="button" class="btn gp-solve" data-gp-solve="${esc(b.plan)}" aria-haspopup="dialog">${esc(label)}</button>
                    <button type="button" class="btn ghost" data-gp-worked aria-expanded="false" aria-controls="gp-w-${esc(b.id)}">Worked solution</button>
                </div>
                <p class="gp-where" aria-live="polite">${esc(where)}</p>
                <div class="gp-worked" id="gp-w-${esc(b.id)}" hidden>
                    <ol>${R.steps.map(x => `<li><b>${esc(x.title)}.</b> ${T(x.text)}</li>`).join('')}</ol>
                    <p><b>Answer:</b> $a = ${QXGuided.fmt(C.ctx.a)}\\ \\text{m/s}^2$ (to two decimal places, as in the answer options).</p>
                </div>
            </div>`;
        math(main);
    }
    function refreshCard(id) {
        document.querySelectorAll(`.gp-card[data-plan="${CSS.escape(id)}"]`).forEach(card => {
            const { label, where } = cardButtons(id);
            card.querySelector('.gp-solve').textContent = label;
            const w = card.querySelector('.gp-where');
            if (w.textContent !== where) w.textContent = where;
        });
    }
    function upgrade() {
        // "Clear my practice data" removed a saved attempt: forget the mounted one too (and close it if open)
        Object.keys(open.inst).forEach(id => {
            if (loadState(id)) return;
            if (open.id === id) closePanel();
            delete open.inst[id];
            if (panel) panel.querySelector('#gs-app').innerHTML = '';
        });
        Object.values(blocks).forEach(b => { const row = document.getElementById(`blk-${b.id}`); if (row) fillCard(row, b); });
    }

    /* ---------- the solving panel: one element, shown beside the notes or full screen ---------- */
    function ensurePanel() {
        if (panel) return panel;
        panel = document.createElement('dialog');
        panel.className = 'gs-panel';
        panel.setAttribute('aria-labelledby', 'gs-title');
        panel.innerHTML = `<div class="gs-head">
                <div class="gs-head-t"><span class="gs-eyebrow">Solve with me · practice</span><h2 class="gs-title" id="gs-title"></h2></div>
                <button type="button" class="gs-close" data-gs-close><i class="fa-solid fa-xmark" aria-hidden="true"></i><span>Back to notes</span></button>
            </div>
            <div class="gs-body"><div class="gd" id="gs-app"></div></div>`;
        document.body.appendChild(panel);
        panel.querySelector('[data-gs-close]').addEventListener('click', () => closePanel());
        // full screen (modal): Escape arrives as "cancel"; beside the notes: as a key press inside the panel
        panel.addEventListener('cancel', e => { e.preventDefault(); closePanel(); });
        panel.addEventListener('keydown', e => { if (e.key === 'Escape' && !open.modal) { e.preventDefault(); closePanel(); } });
        return panel;
    }
    function mountInto(plan) {
        const id = plan.id, el = ensurePanel().querySelector('#gs-app');
        if (open.inst[id]) return open.inst[id];
        el.innerHTML = '';
        open.inst[id] = QXGuided.mount(el, plan, { embedded: true, state: loadState(id), onChange: st => { keepState(id, st); if (open.inst[id]) refreshCard(id); } });
        panel.querySelector('#gs-title').textContent = plan.title;
        refreshCard(id);
        return open.inst[id];
    }
    // keep the reading line where it is while the notes column changes width
    function keepPlace(el, change) {
        const top = el ? el.getBoundingClientRect().top : null, html = document.documentElement;
        html.style.overflowAnchor = 'none';   // the browser's own scroll anchoring would correct a second time
        change();
        if (el && el.isConnected) { const moved = el.getBoundingClientRect().top - top; if (Math.abs(moved) > 1) window.scrollBy({ top: moved, behavior: 'instant' }); }
        requestAnimationFrame(() => requestAnimationFrame(() => { html.style.overflowAnchor = ''; }));
    }
    function present() {
        const bar = document.querySelector('.nb-bar');
        document.documentElement.style.setProperty('--gs-top', `${bar && getComputedStyle(bar).position === 'sticky' ? Math.ceil(bar.getBoundingClientRect().bottom) : 0}px`);
        open.modal = !WIDE.matches;
        panel.classList.toggle('at-side', !open.modal);
        panel.classList.toggle('at-full', open.modal);
        document.body.classList.toggle('gs-side', !open.modal);
        document.body.classList.toggle('gs-modal', open.modal);
        if (open.modal) panel.showModal(); else panel.show();
    }
    async function openPanel(id, trigger) {
        const plan = await getPlan(id);
        const inst = mountInto(plan);
        open.id = id; open.trigger = trigger;
        const card = trigger && trigger.closest('.gp-card');
        document.body.classList.add('gs-open');
        keepPlace(card, present);
        // an entry for the open panel, so Back closes it; while it exists the browser must not restore an older
        // scroll position when that entry is left (the notes keep their place by keepPlace instead)
        if (!history.state || !history.state.gs) { history.scrollRestoration = 'manual'; history.pushState({ gs: id }, ''); open.pushed = true; }
        inst.focus();
    }
    function closePanel(fromHistory) {
        if (!panel || !panel.open) return;
        const card = open.trigger && open.trigger.isConnected ? open.trigger.closest('.gp-card') : document.querySelector(`.gp-card[data-plan="${CSS.escape(open.id)}"]`);
        keepPlace(card, () => {
            panel.close();
            document.body.classList.remove('gs-open', 'gs-side', 'gs-modal');
        });
        const back = card && card.querySelector('.gp-solve');
        if (back) back.focus({ preventScroll: true });
        refreshCard(open.id);
        open.id = null;
        if (!fromHistory && open.pushed && history.state && history.state.gs) { open.ignorePop = true; history.back(); }
        open.pushed = false;
    }
    // phone "back" closes the full-screen view instead of leaving the notes
    window.addEventListener('popstate', () => {
        if (open.ignorePop) open.ignorePop = false;
        else if (panel && panel.open) { open.pushed = false; closePanel(true); }
        if (!(history.state && history.state.gs)) history.scrollRestoration = 'auto';
    });
    // turning a tablet or resizing a window: the same panel, shown the other way
    WIDE.addEventListener('change', () => {
        if (!panel || !panel.open) return;
        const had = document.activeElement;
        panel.close();
        present();
        if (had && panel.contains(had)) had.focus({ preventScroll: true });
    });

    document.addEventListener('click', e => {
        const solve = e.target.closest('[data-gp-solve]');
        if (solve) return openPanel(solve.dataset.gpSolve, solve);
        const w = e.target.closest('[data-gp-worked]');
        if (w) {
            const box = document.getElementById(w.getAttribute('aria-controls')), show = box.hidden;
            box.hidden = !show;
            w.setAttribute('aria-expanded', String(show));
            w.textContent = show ? 'Hide worked solution' : 'Worked solution';
        }
    });

    async function boot() {
        if (!window.QXGuided) return;
        try { await readBlocks(); } catch (e) { console.warn('[solve-notes] no guided blocks', e); return; }
        const page = document.getElementById('nb-page');
        if (!page) return;
        new MutationObserver(upgrade).observe(page, { childList: true });
        upgrade();
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
