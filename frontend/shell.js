/* ==========================================================================
   Q-Extract app shell
   Navigation chrome that sits around the page modules in app.js:
   theme, sidebar (collapse / mobile drawer), breadcrumbs, command palette,
   keyboard shortcuts, stacked toasts, model settings + quick switcher, and
   the Overview page. app.js calls QXShell.onTabActivated() on every page
   change; everything else here is self-contained.
   ========================================================================== */
(function () {
    'use strict';

    const API = (typeof API_BASE_URL !== 'undefined' ? API_BASE_URL : '');
    const $ = (sel, root = document) => root.querySelector(sel);
    const esc = (v) => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const store = {
        get(k, d = null) { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } },
        set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } },
    };

    // ------------------------------------------------------------------
    // Page registry (group, icon, shortcut) -- single source for nav chrome
    // ------------------------------------------------------------------
    const PAGES = [
        { tab: 'home-tab', group: 'Workspace', title: 'Overview', icon: 'fa-house', key: 'o', kw: 'home dashboard pipeline' },
        { tab: 'generate-tab', group: 'Create', title: 'Generate questions', icon: 'fa-wand-magic-sparkles', key: 'g', kw: 'ai textbook blueprint exemplar import neet jee' },
        { tab: 'wizard-tab', group: 'Create', title: 'Extract from papers', icon: 'fa-file-arrow-up', key: 'e', kw: 'wizard pdf scan ocr paper' },
        { tab: 'review-tab', group: 'Review', title: 'Review queue', icon: 'fa-list-check', key: 'r', kw: 'verify approve fix promote' },
        { tab: 'db-tab', group: 'Review', title: 'Question bank', icon: 'fa-database', key: 'b', kw: 'database explorer export search' },
        { tab: 'youtube-tab', group: 'Sources', title: 'Video ingest', icon: 'fa-youtube', brand: true, key: 'v', kw: 'youtube lecture transcript' },
        { tab: 'embedding-tab', group: 'Sources', title: 'Embeddings', icon: 'fa-vector-square', key: 'm', kw: 'pgvector chunk textbook' },
        { tab: 'analytics-tab', group: 'Insights', title: 'Usage & cost', icon: 'fa-chart-column', key: 'u', kw: 'analytics tokens cost' },
        { tab: 'settings-tab', group: 'System', title: 'Settings', icon: 'fa-gear', key: 's', kw: 'models api keys theme preferences' },
    ];
    const pageByTab = Object.fromEntries(PAGES.map(p => [p.tab, p]));

    // ------------------------------------------------------------------
    // Toasts (stacked). Also replaces blocking alert() with a toast.
    // ------------------------------------------------------------------
    let toastStack = null;
    function toast(message, type = 'info', ms) {
        if (!toastStack) {
            toastStack = document.createElement('div');
            toastStack.className = 'toast-stack';
            toastStack.setAttribute('role', 'status');
            toastStack.setAttribute('aria-live', 'polite');
            document.body.appendChild(toastStack);
        }
        type = type === 'danger' ? 'error' : type;
        const icon = { success: 'fa-circle-check', error: 'fa-circle-exclamation', warning: 'fa-triangle-exclamation' }[type] || 'fa-circle-info';
        const color = { success: 'var(--success)', error: 'var(--danger)', warning: 'var(--warning)' }[type] || 'var(--primary)';
        const el = document.createElement('div');
        el.className = `toast ${type}`;
        el.innerHTML = `<i class="fa-solid ${icon}" style="color:${color};margin-top:2px"></i><div class="toast-msg">${esc(message)}</div><button class="toast-close" aria-label="Dismiss"><i class="fa-solid fa-xmark"></i></button>`;
        const close = () => { el.style.opacity = '0'; setTimeout(() => el.remove(), 180); };
        el.querySelector('.toast-close').onclick = close;
        toastStack.appendChild(el);
        while (toastStack.children.length > 4) toastStack.firstChild.remove();
        setTimeout(close, ms || (type === 'error' ? 9000 : 4500));
        return el;
    }
    function inferType(msg) {
        const m = String(msg || '').toLowerCase();
        if (/(error|failed|fail|cannot|can't|invalid|missing|not found|denied|❌)/.test(m)) return 'error';
        if (/(warning|please|select|no questions|nothing)/.test(m)) return 'warning';
        if (/(success|saved|done|complete|✅|approved|promoted|exported|imported)/.test(m)) return 'success';
        return 'info';
    }
    window.alert = (msg) => { toast(msg, inferType(msg)); };

    // ------------------------------------------------------------------
    // Theme: system | light | dark (persisted)
    // ------------------------------------------------------------------
    const mq = window.matchMedia ? matchMedia('(prefers-color-scheme: dark)') : null;
    function applyTheme(pref) {
        const t = pref === 'system' ? (mq && mq.matches ? 'dark' : 'light') : pref;
        document.documentElement.setAttribute('data-theme', t);
        const btn = $('#theme-toggle');
        if (btn) btn.innerHTML = t === 'dark' ? '<i class="fa-solid fa-sun"></i>' : '<i class="fa-solid fa-moon"></i>';
        const sel = $('#pref-theme'); if (sel) sel.value = pref;
    }
    function setTheme(pref) { store.set('qx_theme', pref); applyTheme(pref); }
    function toggleTheme() {
        setTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
    }
    if (mq) mq.addEventListener?.('change', () => { if (store.get('qx_theme', 'system') === 'system') applyTheme('system'); });

    // ------------------------------------------------------------------
    // Sidebar: collapse (desktop) + drawer (mobile)
    // ------------------------------------------------------------------
    const container = () => $('#app-container');
    function setCollapsed(on) {
        container()?.classList.toggle('nav-collapsed', on);
        store.set('qx_nav_collapsed', on ? '1' : '0');
        const b = $('#nav-collapse-btn');
        if (b) {
            b.setAttribute('aria-expanded', String(!on));
            b.querySelector('i').className = on ? 'fa-solid fa-angles-right' : 'fa-solid fa-angles-left';
            b.title = on ? 'Expand sidebar ([)' : 'Collapse sidebar ([)';
        }
    }
    function setDrawer(open) { container()?.classList.toggle('nav-open', open); }

    // ------------------------------------------------------------------
    // Navigation
    // ------------------------------------------------------------------
    function go(tab) {
        if (window.QXActivateTab) window.QXActivateTab(tab);
        else document.querySelector(`.nav-btn[data-tab="${tab}"]`)?.click();
    }
    function onTabActivated(tab) {
        const page = pageByTab[tab];
        const bc = $('#breadcrumb');
        if (bc && page) {
            bc.innerHTML = page.tab === 'home-tab' ? '<span>Workspace</span>'
                : `<span>${esc(page.group)}</span><span class="sep">/</span><span>${esc(page.title)}</span>`;
        }
        document.title = `${page ? page.title + ' · ' : ''}Q-Extract AI`;
        store.set('qx_last_tab', tab);
        setDrawer(false);
        if (tab === 'home-tab') renderOverview();
        if (tab === 'settings-tab') renderModelSettings();
        $('#main')?.scrollIntoView?.({ block: 'start' });
    }

    // ------------------------------------------------------------------
    // Command palette
    // ------------------------------------------------------------------
    let palette, paletteItems = [], paletteIndex = 0;
    function actions() {
        return [
            { title: 'Toggle dark mode', icon: 'fa-circle-half-stroke', hint: 'Shift T', run: toggleTheme },
            { title: 'Switch models…', icon: 'fa-microchip', run: () => openModelPopover() },
            { title: 'Check verification batches', icon: 'fa-arrows-rotate', run: () => $('#check-batch-status-btn')?.click() },
            { title: 'Toggle sidebar', icon: 'fa-table-columns', hint: '[', run: () => setCollapsed(!container()?.classList.contains('nav-collapsed')) },
            { title: 'Keyboard shortcuts', icon: 'fa-keyboard', hint: '?', run: showShortcuts },
        ];
    }
    function buildPalette() {
        palette = document.createElement('div');
        palette.className = 'cmdk-overlay';
        palette.innerHTML = `
          <div class="cmdk" role="dialog" aria-modal="true" aria-label="Command palette">
            <div class="cmdk-input-row"><i class="fa-solid fa-magnifying-glass"></i>
              <input class="cmdk-input" type="text" placeholder="Jump to a page or run an action…" aria-label="Search" autocomplete="off" role="combobox" aria-expanded="true" aria-controls="cmdk-list"></div>
            <div class="cmdk-list" id="cmdk-list" role="listbox"></div>
            <div class="cmdk-footer"><span><kbd>↑</kbd> <kbd>↓</kbd> move</span><span><kbd>Enter</kbd> open</span><span><kbd>Esc</kbd> close</span></div>
          </div>`;
        document.body.appendChild(palette);
        palette.addEventListener('mousedown', (e) => { if (e.target === palette) closePalette(); });
        const input = palette.querySelector('.cmdk-input');
        input.addEventListener('input', () => renderPalette(input.value));
        input.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowDown') { e.preventDefault(); movePalette(1); }
            else if (e.key === 'ArrowUp') { e.preventDefault(); movePalette(-1); }
            else if (e.key === 'Enter') { e.preventDefault(); runPalette(paletteIndex); }
            else if (e.key === 'Escape') { closePalette(); }
        });
    }
    function renderPalette(q) {
        const query = (q || '').trim().toLowerCase();
        const match = (s) => !query || query.split(/\s+/).every(w => s.toLowerCase().includes(w));
        const pages = PAGES.filter(p => match(`${p.title} ${p.group} ${p.kw}`)).map(p => ({
            title: p.title, icon: p.icon, brand: p.brand, hint: `G ${p.key.toUpperCase()}`, section: 'Pages', run: () => go(p.tab),
        }));
        const acts = actions().filter(a => match(a.title)).map(a => ({ ...a, section: 'Actions' }));
        paletteItems = [...pages, ...acts];
        paletteIndex = 0;
        const list = palette.querySelector('.cmdk-list');
        if (!paletteItems.length) { list.innerHTML = '<div class="cmdk-empty">No matches</div>'; return; }
        let html = '', section = '';
        paletteItems.forEach((it, i) => {
            if (it.section !== section) { section = it.section; html += `<div class="cmdk-section">${section}</div>`; }
            html += `<div class="cmdk-item" role="option" id="cmdk-opt-${i}" data-i="${i}" aria-selected="${i === 0}">
                <i class="${it.brand ? 'fa-brands' : 'fa-solid'} ${it.icon}"></i><span>${esc(it.title)}</span>${it.hint ? `<span class="hint">${esc(it.hint)}</span>` : ''}</div>`;
        });
        list.innerHTML = html;
        list.querySelectorAll('.cmdk-item').forEach(el => {
            el.addEventListener('mousemove', () => selectPalette(+el.dataset.i));
            el.addEventListener('click', () => runPalette(+el.dataset.i));
        });
    }
    function selectPalette(i) {
        paletteIndex = i;
        palette.querySelectorAll('.cmdk-item').forEach(el => el.setAttribute('aria-selected', String(+el.dataset.i === i)));
        palette.querySelector(`#cmdk-opt-${i}`)?.scrollIntoView({ block: 'nearest' });
    }
    function movePalette(d) { if (paletteItems.length) selectPalette((paletteIndex + d + paletteItems.length) % paletteItems.length); }
    function runPalette(i) { const it = paletteItems[i]; if (!it) return; closePalette(); it.run(); }
    function openPalette() {
        if (!palette) buildPalette();
        palette.classList.add('open');
        const input = palette.querySelector('.cmdk-input');
        input.value = ''; renderPalette('');
        setTimeout(() => input.focus(), 0);
    }
    function closePalette() { palette?.classList.remove('open'); }

    // ------------------------------------------------------------------
    // Keyboard shortcuts
    // ------------------------------------------------------------------
    let gPending = 0;
    function isTyping(e) {
        const t = e.target;
        return t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
    }
    function showShortcuts() {
        let modal = $('#qx-shortcuts');
        if (!modal) {
            modal = document.createElement('div');
            modal.id = 'qx-shortcuts';
            modal.className = 'cmdk-overlay';
            const rows = PAGES.map(p => `<div><span>${esc(p.title)}</span><span><kbd>G</kbd> <kbd>${p.key.toUpperCase()}</kbd></span></div>`).join('');
            modal.innerHTML = `<div class="cmdk" role="dialog" aria-modal="true" aria-label="Keyboard shortcuts" style="padding:20px">
                <div class="section-title">Keyboard shortcuts</div>
                <div class="section-sub">Press <kbd>G</kbd> then a letter to jump to a page.</div>
                <div class="help-grid">${rows}
                  <div><span>Command palette</span><span><kbd>Ctrl</kbd> <kbd>K</kbd></span></div>
                  <div><span>Toggle sidebar</span><span><kbd>[</kbd></span></div>
                  <div><span>Toggle dark mode</span><span><kbd>Shift</kbd> <kbd>T</kbd></span></div>
                  <div><span>This help</span><span><kbd>?</kbd></span></div>
                </div></div>`;
            modal.addEventListener('mousedown', (e) => { if (e.target === modal) modal.classList.remove('open'); });
            document.body.appendChild(modal);
        }
        modal.classList.add('open');
    }
    function onKey(e) {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); palette?.classList.contains('open') ? closePalette() : openPalette(); return; }
        if (e.key === 'Escape') {
            closePalette(); $('#qx-shortcuts')?.classList.remove('open'); closeModelPopover(); setDrawer(false); return;
        }
        if (isTyping(e) || e.ctrlKey || e.metaKey || e.altKey) return;
        if (gPending && Date.now() - gPending < 1200) {
            gPending = 0;
            const p = PAGES.find(x => x.key === e.key.toLowerCase());
            if (p) { e.preventDefault(); go(p.tab); }
            return;
        }
        if (e.key === 'g') { gPending = Date.now(); return; }
        if (e.key === '?') { e.preventDefault(); showShortcuts(); return; }
        if (e.key === '[') { setCollapsed(!container()?.classList.contains('nav-collapsed')); return; }
        if (e.key === 'T' && e.shiftKey) { toggleTheme(); }
    }

    // ------------------------------------------------------------------
    // Models: settings page, quick switcher, page dropdown defaults
    // ------------------------------------------------------------------
    let modelSettings = null;
    const SELECT_TASK = {
        'gen-model-sel': 'generation', 'yti-model-select': 'generation',
        'model-select': 'extraction', 'step2-model-select': 'extraction', 'step4-model-select': 'extraction',
        'step4-crop-model-select': 'extraction', 'yt-boundary-model': 'video', 'fix-latex-model': 'autofix',
    };
    const QUICK_TASKS = ['generation', 'verification', 'extraction', 'autofix'];

    async function loadModelSettings(force) {
        if (modelSettings && !force) return modelSettings;
        const res = await fetch(`${API}/api/settings/models`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        modelSettings = await res.json();
        return modelSettings;
    }
    function modelLabel(id) {
        for (const list of Object.values(modelSettings?.catalog || {})) {
            const m = list.find(x => x.id === id); if (m) return m.label;
        }
        return id;
    }
    // Tasks that accept several providers (e.g. verification) get one <optgroup> per provider.
    const PROVIDER_LABELS = { meta: 'Meta Muse', deepseek: 'DeepSeek', openai: 'OpenAI', gemini: 'Gemini' };
    function taskProviders(task) { return task.providers?.length ? task.providers : [task.provider]; }
    function taskCatalog(task) { return taskProviders(task).flatMap(p => modelSettings.catalog[p] || []); }
    function modelOptions(task, current) {
        const opt = o => `<option value="${esc(o.id)}" title="${esc(o.note || o.id)}" ${o.id === current ? 'selected' : ''}>${esc(o.label)}${o.id === task.default ? ' · default' : ''}</option>`;
        const providers = taskProviders(task);
        let html = '';
        if (current && !taskCatalog(task).some(o => o.id === current)) html += opt({ id: current, label: current, note: 'custom' });
        html += providers.length > 1
            ? providers.map(p => `<optgroup label="${esc(PROVIDER_LABELS[p] || p)}">${(modelSettings.catalog[p] || []).map(opt).join('')}</optgroup>`).join('')
            : taskCatalog(task).map(opt).join('');
        return html + '<option value="__custom__">Custom model id…</option>';
    }
    async function saveModels(changes, quiet) {
        const res = await fetch(`${API}/api/settings/models`, {
            method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ tasks: changes }),
        });
        if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || `HTTP ${res.status}`);
        modelSettings = await res.json();
        applyPageDefaults(true);
        updateModelChip();
        if (!quiet) toast('Model settings saved', 'success');
    }
    function handleCustom(sel, task) {
        if (sel.value !== '__custom__') return true;
        const id = prompt(`Model id for "${task.label}"`, task.model);
        if (!id) { sel.value = task.model; return false; }
        const o = document.createElement('option'); o.value = id; o.textContent = id;
        sel.insertBefore(o, sel.firstChild); sel.value = id;
        return true;
    }

    async function renderModelSettings() {
        const root = $('#model-settings-root'); if (!root) return;
        try { await loadModelSettings(true); }
        catch (e) { root.innerHTML = `<div class="empty-note"><i class="fa-solid fa-plug-circle-xmark"></i><div>Could not load model settings (${esc(e.message)}). Is the backend running?</div></div>`; return; }
        const groups = {};
        modelSettings.tasks.forEach(t => (groups[t.group] = groups[t.group] || []).push(t));
        let html = '<table class="model-table"><thead><tr><th>Task</th><th>Model</th><th>Fallback</th></tr></thead><tbody>';
        for (const [g, tasks] of Object.entries(groups)) {
            html += `<tr><td colspan="3" style="background:var(--bg-subtle);font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--text-subtle)">${esc(g)}</td></tr>`;
            tasks.forEach(t => {
                const fbOpts = `<option value="" ${!t.fallback ? 'selected' : ''}>None</option>` +
                    taskCatalog(t).map(o => `<option value="${esc(o.id)}" ${o.id === t.fallback ? 'selected' : ''}>${esc(o.label)}</option>`).join('');
                html += `<tr data-task="${t.task}">
                    <td><div class="task-name">${esc(t.label)} <span class="provider-tag">${esc(t.provider)}</span></div><div class="task-help">${esc(t.help)}</div></td>
                    <td><select data-field="model" aria-label="${esc(t.label)} model">${modelOptions(t, t.model)}</select></td>
                    <td><select data-field="fallback" aria-label="${esc(t.label)} fallback">${fbOpts}</select></td></tr>`;
            });
        }
        html += `</tbody></table>
            <div class="settings-actions">
              <button class="btn btn-ghost btn-sm" id="models-reset">Reset to defaults</button>
              <button class="btn btn-primary btn-sm" id="models-save" disabled>Save changes</button>
            </div>`;
        root.innerHTML = html;
        const dirty = {};
        const saveBtn = $('#models-save');
        root.querySelectorAll('tr[data-task] select').forEach(sel => {
            sel.addEventListener('change', () => {
                const tr = sel.closest('tr'); const task = modelSettings.tasks.find(t => t.task === tr.dataset.task);
                if (!handleCustom(sel, task)) return;
                dirty[task.task] = dirty[task.task] || {};
                dirty[task.task][sel.dataset.field] = sel.value;
                tr.classList.add('changed');
                saveBtn.disabled = false;
            });
        });
        saveBtn.onclick = async () => {
            saveBtn.disabled = true;
            try { await saveModels(dirty); renderModelSettings(); }
            catch (e) { toast(`Could not save: ${e.message}`, 'error'); saveBtn.disabled = false; }
        };
        $('#models-reset').onclick = async () => {
            if (!confirm('Reset every task to its built-in default model?')) return;
            await fetch(`${API}/api/settings/models/reset`, { method: 'POST' });
            await loadModelSettings(true); applyPageDefaults(true); updateModelChip(); renderModelSettings();
            toast('Models reset to defaults', 'success');
        };
    }

    // Quick switcher popover from the header chip
    let popover;
    function closeModelPopover() { popover?.classList.remove('open'); $('#model-chip')?.setAttribute('aria-expanded', 'false'); }
    async function openModelPopover() {
        if (!popover) {
            popover = document.createElement('div');
            popover.className = 'popover'; popover.setAttribute('role', 'dialog'); popover.setAttribute('aria-label', 'Switch models');
            document.body.appendChild(popover);
            document.addEventListener('mousedown', (e) => {
                if (popover.classList.contains('open') && !popover.contains(e.target) && !$('#model-chip').contains(e.target)) closeModelPopover();
            });
        }
        try { await loadModelSettings(true); }
        catch (e) { toast('Could not load model settings. Is the backend running?', 'error'); return; }
        const rows = modelSettings.tasks.filter(t => QUICK_TASKS.includes(t.task)).map(t =>
            `<div class="row" data-task="${t.task}"><label for="qm-${t.task}">${esc(t.label)}</label><select id="qm-${t.task}">${modelOptions(t, t.model)}</select></div>`).join('');
        popover.innerHTML = `<h4>Models for this workspace</h4><div class="muted">Changes save instantly and apply to the next run.</div>${rows}
            <div class="actions"><span class="muted" style="margin:0">All ${modelSettings.tasks.length} tasks in Settings</span>
            <button class="btn btn-outline btn-xs" id="qm-all">All models <i class="fa-solid fa-arrow-right"></i></button></div>`;
        popover.querySelectorAll('select').forEach(sel => sel.addEventListener('change', async () => {
            const taskKey = sel.closest('.row').dataset.task;
            const task = modelSettings.tasks.find(t => t.task === taskKey);
            if (!handleCustom(sel, task)) return;
            try { await saveModels({ [taskKey]: { model: sel.value } }, true); toast(`${task.label} → ${modelLabel(sel.value)}`, 'success'); }
            catch (e) { toast(`Could not save: ${e.message}`, 'error'); }
        }));
        popover.querySelector('#qm-all').onclick = () => { closeModelPopover(); go('settings-tab'); };
        const r = $('#model-chip').getBoundingClientRect();
        popover.style.top = `${r.bottom + 8}px`;
        popover.style.left = `${Math.max(12, Math.min(window.innerWidth - 392, r.right - 380))}px`;
        popover.classList.add('open');
        $('#model-chip').setAttribute('aria-expanded', 'true');
        popover.querySelector('select')?.focus();
    }
    function updateModelChip() {
        const gen = modelSettings?.tasks.find(t => t.task === 'generation');
        const lbl = $('#model-chip-label');
        if (gen && lbl) lbl.textContent = modelLabel(gen.model);
    }

    // Pre-select each page dropdown with the saved default for its task.
    function applyPageDefaults(force) {
        if (!modelSettings) return;
        for (const [id, taskKey] of Object.entries(SELECT_TASK)) {
            const sel = document.getElementById(id);
            const task = modelSettings.tasks.find(t => t.task === taskKey);
            if (!sel || !task) continue;
            if (sel.dataset.userSet && !force) continue;
            if (!sel.dataset.qxBound) {
                sel.dataset.qxBound = '1';
                sel.addEventListener('change', () => { sel.dataset.userSet = '1'; });
            }
            let opt = [...sel.options].find(o => o.value === task.model);
            if (!opt) { opt = new Option(modelLabel(task.model), task.model); sel.insertBefore(opt, sel.firstChild); }
            [...sel.options].forEach(o => { o.textContent = o.textContent.replace(/ · default$/, ''); });
            opt.textContent += ' · default';
            if (!sel.dataset.userSet || force) { sel.value = task.model; delete sel.dataset.userSet; sel.dispatchEvent(new Event('change')); delete sel.dataset.userSet; }
            sel.title = `Default for "${task.label}" (Settings → Models). Change here to override this run only.`;
        }
    }

    // ------------------------------------------------------------------
    // Overview page
    // ------------------------------------------------------------------
    const fmt = (n) => (n === null || n === undefined) ? '—' : Number(n).toLocaleString();
    async function renderOverview() {
        const root = $('#overview-root'); if (!root) return;
        if (!root.dataset.rendered) root.innerHTML = '<p class="muted">Loading…</p>';
        let data;
        try {
            const res = await fetch(`${API}/api/overview`);
            data = await res.json();
        } catch (e) {
            root.innerHTML = `<div class="empty-note"><i class="fa-solid fa-plug-circle-xmark"></i><div>The backend is not reachable. Start it with <code>uvicorn backend.main:app --port 8000</code>.</div></div>`;
            return;
        }
        root.dataset.rendered = '1';
        const p = data.pipeline || {};
        const t = data.tokens || {};
        const needs = (p.failed || 0) + (p.needs_review || 0);
        const steps = [
            { n: p.pending, t: 'Awaiting verification', d: 'Staged, not yet checked', tab: 'review-tab' },
            { n: needs, t: 'Needs attention', d: 'Failed or flagged for review', tab: 'review-tab', attn: needs > 0 },
            { n: p.verified, t: 'Verified', d: 'Ready to promote', tab: 'review-tab' },
            { n: p.production, t: 'In production', d: 'Live question bank', tab: 'db-tab' },
            { n: p.staged, t: 'Staged total', d: 'All staged questions', tab: 'review-tab' },
        ];
        const topActions = Object.entries(t.by_action || {}).sort((a, b) => b[1] - a[1]).slice(0, 5);
        const models = (data.models || []).filter(m => QUICK_TASKS.includes(m.task));
        modelSettings = modelSettings || null;

        root.innerHTML = `
          ${data.pipeline_error ? `<div class="empty-note" style="margin-bottom:20px"><i class="fa-solid fa-database"></i><div><b>Question bank unavailable.</b> Supabase could not be reached (${esc(data.pipeline_error)}). Counts will appear once the connection works.</div></div>` : ''}
          <div class="section-title">Pipeline</div>
          <div class="section-sub">Every question moves left to right: staged → verified → production. Click a stage to open it.</div>
          <div class="pipeline" role="list">
            ${steps.map((s, i) => `<button class="pipeline-step ${s.attn ? 'attn' : ''}" role="listitem" data-tab="${s.tab}">
                <div class="step-no">Stage ${i + 1}</div><div class="n">${fmt(s.n)}</div><div class="t">${esc(s.t)}</div><div class="d">${esc(s.d)}</div></button>`).join('')}
          </div>

          <div class="page-grid cols-2" style="margin-top:28px">
            <div>
              <div class="section-title">Start something</div>
              <div class="section-sub">The four ways questions enter the bank.</div>
              <div class="page-grid cols-2">
                ${[
                    ['generate-tab', 'fa-wand-magic-sparkles', 'Generate from textbook', 'Exam-grade items written from a chapter, verified before they go live.'],
                    ['generate-tab', 'fa-book-open', 'Import NCERT Exemplar', 'Official items with official answers, converted to app formats.'],
                    ['wizard-tab', 'fa-file-arrow-up', 'Extract from a paper', 'Scan past papers page by page with a human check.'],
                    ['review-tab', 'fa-list-check', 'Work the review queue', needs ? `${fmt(needs)} question(s) need attention.` : 'Verify, fix and promote staged questions.'],
                ].map(([tab, ic, h, d]) => `<button class="card action-card" data-tab="${tab}"><div class="ic"><i class="fa-solid ${ic}"></i></div><div><h4>${esc(h)}</h4><p>${esc(d)}</p></div></button>`).join('')}
              </div>
            </div>
            <div class="page-grid">
              <div class="card">
                <div class="card-header" style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
                  <h3>Models in use</h3><button class="btn btn-ghost btn-xs" id="ov-switch-models">Switch <i class="fa-solid fa-chevron-down"></i></button>
                </div>
                ${models.map(m => `<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid var(--border-color);font-size:13px"><span class="muted">${esc(m.label)}</span><span style="font-weight:600">${esc(m.model)}</span></div>`).join('')}
              </div>
              <div class="card">
                <div class="card-header" style="margin-bottom:8px"><h3>Last 7 days</h3></div>
                <div class="page-grid cols-3" style="gap:12px">
                  <div><div class="muted" style="font-size:12px">Model calls</div><div style="font-size:22px;font-weight:700">${fmt(t.calls)}</div></div>
                  <div><div class="muted" style="font-size:12px">Input tokens</div><div style="font-size:22px;font-weight:700">${fmt(t.prompt)}</div></div>
                  <div><div class="muted" style="font-size:12px">Output tokens</div><div style="font-size:22px;font-weight:700">${fmt(t.output)}</div></div>
                </div>
                ${topActions.length ? `<div style="margin-top:12px">${topActions.map(([a, n]) => `<div style="display:flex;justify-content:space-between;font-size:12.5px;padding:4px 0"><span class="muted">${esc(a)}</span><span style="font-variant-numeric:tabular-nums">${fmt(n)}</span></div>`).join('')}</div>`
                  : '<p class="muted" style="font-size:13px;margin-top:10px">No model calls logged this week.</p>'}
              </div>
            </div>
          </div>`;
        root.querySelectorAll('[data-tab]').forEach(el => el.addEventListener('click', () => go(el.dataset.tab)));
        $('#ov-switch-models')?.addEventListener('click', openModelPopover);
    }

    // ------------------------------------------------------------------
    // Boot
    // ------------------------------------------------------------------
    function boot() {
        applyTheme(store.get('qx_theme', 'system'));
        setCollapsed(store.get('qx_nav_collapsed') === '1');

        $('#theme-toggle')?.addEventListener('click', toggleTheme);
        $('#pref-theme')?.addEventListener('change', (e) => setTheme(e.target.value));
        const startSel = $('#pref-start');
        if (startSel) { startSel.value = store.get('qx_start', 'home'); startSel.addEventListener('change', () => store.set('qx_start', startSel.value)); }
        $('#nav-collapse-btn')?.addEventListener('click', () => setCollapsed(!container().classList.contains('nav-collapsed')));
        $('#mobile-nav-btn')?.addEventListener('click', () => setDrawer(!container().classList.contains('nav-open')));
        container()?.addEventListener('click', (e) => { if (e.target === container()) setDrawer(false); });
        $('#cmdk-open')?.addEventListener('click', openPalette);
        $('#shortcuts-btn')?.addEventListener('click', showShortcuts);
        $('#model-chip')?.addEventListener('click', () => popover?.classList.contains('open') ? closeModelPopover() : openModelPopover());
        document.addEventListener('keydown', onKey);
        document.querySelectorAll('.settings-nav a').forEach(a => a.addEventListener('click', (e) => {
            e.preventDefault();
            document.querySelectorAll('.settings-nav a').forEach(x => x.classList.toggle('active', x === a));
            document.getElementById(a.dataset.target)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }));

        // Start page: deep link > preference > Overview
        const hashTab = (location.hash || '').replace('#', '');
        if (!hashTab) {
            const last = store.get('qx_last_tab');
            go(store.get('qx_start', 'home') === 'last' && last && pageByTab[last] ? last : 'home-tab');
        } else {
            onTabActivated(`${hashTab}-tab`);
        }

        loadModelSettings().then(() => { applyPageDefaults(false); updateModelChip(); }).catch(() => { /* backend offline: keep static options */ });
    }

    window.QXShell = { onTabActivated, toast, openPalette, openModelPopover, go, pages: PAGES };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
    else boot();
})();
