/* Question-bank pilot in the notes (local preview: notes-qb.html with the fixture data/chapters/qb-0c443508).

   A note block {type: 'qb_practice', template: '<id>@<version>', variant} becomes a practice card with "Guided practice"
   and "Fresh question on your own", opening the pilot activity (qb-solve.js) in a dialog.
   A block may add optional further practice, {more: [{template, variant}]}: a small card first, then a collapsed
   "More practice (optional)" list. Harder items (intermediate or advanced) say they are suggested after a guided
   question on the card, and "recommended next" once one is completed; they can always be opened directly.
   Controlled and reversible:
     - the pilot shows only with ?qb=1 in the address; without it every pilot block is hidden, so the page is the
       real notes exactly as they are today
     - if the pool or template cannot be loaded, the template fails validation, or no instance passes its checks now,
       the blocks are hidden the same way (the existing notes are the fallback) and a warning goes to the console
   notes.js is not changed: it draws the block as a paragraph, and this file replaces or hides that row after each
   render (the same approach as solve-notes.js). Attempts stay in this browser (qb-solve.js records). */
(function () {
    'use strict';
    const ON = new URLSearchParams(location.search).get('qb') === '1';
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const getJSON = async u => { const r = await fetch(u, { cache: 'no-store' }); if (!r.ok) throw new Error(`${r.status} ${u}`); return r.json(); };
    let blocks = {};            // block id → block
    const pools = {};           // 'id@version' → {template, instances} (only instances that pass their checks now)
    let ready = false, dialog = null, trigger = null;

    async function readBlocks() {
        const qp = new URLSearchParams(location.search), ch = qp.get('chapter');
        if (!ch) return;
        const base = `data/chapters/${encodeURIComponent(ch)}/`;
        const man = await getJSON(base + 'manifest.json');
        for (const t of man.topics.filter(x => x.status === 'ready')) {
            const note = await getJSON(base + t.file);
            [...(note.intro || []), ...note.subtopics.flatMap(s => s.blocks || [])].filter(b => b.type === 'qb_practice').forEach(b => {
                blocks[b.id] = b;
                (b.more || []).forEach((m, k) => { blocks[`${b.id}~${k}`] = { ...m, id: `${b.id}~${k}`, extra: true }; });
            });
        }
    }
    async function loadPools() {
        const QX = window.QXQB;
        for (const key of new Set(Object.values(blocks).map(b => b.template))) {
            const file = key.replace('@', '.v');
            const [tpl, pool] = await Promise.all([getJSON(`data/qb/templates/${file}.json`), getJSON(`data/qb/instances/${file}.json`)]);
            const errs = QX.validateTemplate(tpl);
            if (errs.length) { console.warn('[qb-notes] template left out, notes shown without it', key, errs); continue; }
            const ok = pool.instances.filter(i => QX.checkInstance(tpl, i).every(c => c.ok));
            if (!ok.length) { console.warn('[qb-notes] no instance passes its checks', key); continue; }
            pools[key] = { template: tpl, instances: ok };
        }
    }

    /* ---------- which instance: guided = the first of this variant this browser has not completed; fresh = the
       check that follows the latest guided attempt (another setting), else the first not yet seen ---------- */
    function pick(b, mode) {
        const pool = pools[b.template], list = pool.instances.filter(i => i.variant === b.variant || (mode === 'check' && i.template_id === pool.template.id));
        const recs = window.QXQBRecords.all();
        const done = new Set(recs.filter(r => r.kind === mode && r.status === 'completed').map(r => r.instance_id));
        if (mode === 'guided') {
            const open = recs.filter(r => r.kind === 'guided' && r.status === 'in_progress' && list.some(i => i.id === r.instance_id && i.variant === b.variant))[0];
            if (open) return { inst: pool.instances.find(i => i.id === open.instance_id) };
            return { inst: list.filter(i => i.variant === b.variant).find(i => !done.has(i.id)) || list.find(i => i.variant === b.variant) };
        }
        const lastGuided = recs.filter(r => r.kind === 'guided' && pool.instances.some(i => i.id === r.instance_id && i.variant === b.variant)).sort((x, y) => (x.started_at < y.started_at ? 1 : -1))[0];
        const seen = recs.map(r => r.instance_id);
        if (lastGuided) {
            const from = pool.instances.find(i => i.id === lastGuided.instance_id);
            const next = window.QXQB.freshFor(from, pool.instances, seen) || window.QXQB.freshFor(from, pool.instances, [from.id]);
            if (next) return { inst: next, fromRecord: lastGuided.record_id };
        }
        // no guided attempt yet: a fresh question of this block's own variant
        return { inst: pool.instances.filter(i => i.variant === b.variant).find(i => !seen.includes(i.id)) || pool.instances.find(i => i.variant === b.variant) };
    }
    function statusLine(b) {
        const pool = pools[b.template];
        const ids = new Set(pool.instances.filter(i => i.variant === b.variant || pool.template.kind === 'concept_choice').map(i => i.id));
        const recs = window.QXQBRecords.all().filter(r => ids.has(r.instance_id));
        const g = recs.filter(r => r.kind === 'guided' && r.status === 'completed').length;
        const c = recs.filter(r => r.kind === 'check' && r.first_attempt_correct !== null);
        return !recs.length ? '' : `Guided practice completed: ${g}. Fresh questions answered correctly at the first attempt, on your own: ${c.filter(r => r.first_attempt_correct).length} of ${c.length}.`;
    }

    function fillCard(row, b) {
        const main = row.querySelector('.main') || row;
        if (main.querySelector('.qbn-card')) {
            const s = main.querySelector('.qbn-status'); if (s) s.textContent = statusLine(b);
            const d = main.querySelector('.qbn-more');
            if (d) { const open = d.open; d.outerHTML = moreList(b); const n = main.querySelector('.qbn-more'); if (n) n.open = open; }
            return;
        }
        const pool = pools[b.template], t = pool.template, label = t.variants[b.variant].label;
        main.innerHTML = `<div class="qbn-card" data-qb-block="${esc(b.id)}">
            <div class="qbn-head"><span class="box-label"><i class="fa-solid fa-dumbbell" aria-hidden="true"></i> Pilot practice · ${esc(label.toLowerCase())}</span>
                <span class="qbn-origin">Generated from a reusable template · in review</span></div>
            ${b.scope ? `<p class="gd-sub">${esc(b.scope)}</p>` : ''}
            <p>${esc(t.title)}: ${esc(label.toLowerCase())}. Each question has its own values; a fresh question also changes the setting.</p>
            <div class="qbn-actions">
                <button type="button" class="btn" data-qbn="guided" data-block="${esc(b.id)}" aria-haspopup="dialog">Guided practice</button>
                <button type="button" class="btn ghost" data-qbn="check" data-block="${esc(b.id)}" aria-haspopup="dialog">Fresh question on your own</button>
            </div>
            <p class="qbn-status gd-sub" aria-live="polite">${esc(statusLine(b))}</p>${moreList(b)}</div>`;
    }
    const levelOf = (t, v) => (t.variants[v] || {}).level || t.level || 'foundational';
    function moreList(b) {
        const items = (b.more || []).map((m, k) => blocks[`${b.id}~${k}`]).filter(x => pools[x.template]);
        if (!items.length) return '';
        const ids = new Set(pools[b.template].instances.filter(i => i.variant === b.variant).map(i => i.id));
        const warmed = window.QXQBRecords.all().some(r => r.kind === 'guided' && r.status === 'completed' && ids.has(r.instance_id));
        const harder = items.some(x => levelOf(pools[x.template].template, x.variant) !== 'foundational');
        const note = !harder ? '' : warmed ? 'Further practice is recommended next.'
            : 'Further practice is suggested after a guided question above; you can start any of it now.';
        return `<details class="qbn-more"><summary>More practice (optional)</summary>${note ? `<p class="gd-sub qbn-note">${esc(note)}</p>` : ''}<ul>${items.map(x => {
            const t = pools[x.template].template, lv = levelOf(t, x.variant);
            return `<li><div><b>${esc(t.title)}</b>: ${esc(t.variants[x.variant].label.toLowerCase())} <span class="qbn-level">${esc(lv)}</span></div>
                <div class="qbn-actions"><button type="button" class="btn ghost" data-qbn="guided" data-block="${esc(x.id)}" aria-haspopup="dialog">Guided</button>
                <button type="button" class="btn ghost" data-qbn="check" data-block="${esc(x.id)}" aria-haspopup="dialog">On your own</button></div></li>`;
        }).join('')}</ul></details>`;
    }
    function upgrade() {
        Object.values(blocks).filter(b => !b.extra).forEach(b => {
            const row = document.getElementById(`blk-${b.id}`);
            if (!row) return;
            // the existing notes, unchanged (inline display, since the notes' CSS gives rows their own display)
            if (!ON || !ready || !pools[b.template]) { row.style.display = 'none'; row.setAttribute('aria-hidden', 'true'); return; }
            row.style.display = ''; row.removeAttribute('aria-hidden');
            fillCard(row, b);
        });
    }

    function ensureDialog() {
        if (dialog) return dialog;
        dialog = document.createElement('dialog');
        dialog.className = 'qbn-dialog';
        dialog.setAttribute('aria-label', 'Pilot practice');
        dialog.innerHTML = `<div class="qbn-bar"><span class="gd-sub">Pilot practice · in review · kept in this browser</span>
            <button type="button" class="btn ghost" data-qbn-close><i class="fa-solid fa-xmark" aria-hidden="true"></i> Back to notes</button></div><div id="qbn-app"></div>`;
        document.body.appendChild(dialog);
        dialog.addEventListener('close', () => { upgrade(); if (trigger && trigger.isConnected) trigger.focus(); });
        dialog.querySelector('[data-qbn-close]').addEventListener('click', () => dialog.close());
        return dialog;
    }
    function openActivity(b, mode, inst, fromRecord) {
        const d = ensureDialog(), app = d.querySelector('#qbn-app');
        app.innerHTML = '';
        const latest = window.QXQBRecords.latest(inst.id, mode);
        window.QXQBSolve.mount(app, inst, { mode, fromRecord, record: latest && latest.status === 'in_progress' ? latest : null,
            onFresh: (cur, rec) => {
                const pool = pools[b.template], seen = window.QXQBRecords.all().map(r => r.instance_id);
                const next = window.QXQB.freshFor(cur, pool.instances, seen) || window.QXQB.freshFor(cur, pool.instances, [cur.id]);
                if (next) openActivity(b, 'check', next, rec.record_id);
            } });
        if (!d.open) d.showModal();
        const t = app.querySelector('.gd-title'); if (t) { t.setAttribute('tabindex', '-1'); t.focus(); }
    }
    document.addEventListener('click', e => {
        const btn = e.target.closest('[data-qbn]');
        if (!btn || !ready) return;
        const b = blocks[btn.dataset.block], { inst, fromRecord } = pick(b, btn.dataset.qbn);
        if (!inst) return;
        trigger = btn;
        openActivity(b, btn.dataset.qbn, inst, fromRecord);
    });

    async function boot() {
        const page = document.getElementById('nb-page');
        if (!page) return;
        try { await readBlocks(); } catch (e) { console.warn('[qb-notes] no pilot blocks', e); }
        new MutationObserver(upgrade).observe(page, { childList: true, subtree: false });
        upgrade();   // hide first; show only once everything has loaded and passed its checks
        if (!ON || !Object.keys(blocks).length) return;
        try {
            if (!window.QXQB || !window.QXQBSolve) throw new Error('pilot scripts not loaded');
            await loadPools();
            ready = true;
        } catch (e) { console.warn('[qb-notes] pilot left out, notes shown without it', e); }
        upgrade();
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
