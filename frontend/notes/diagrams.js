/* Diagram lab: Muse vs GPT-6 Luna drawing textbook figures (raw SVG vs compact specs). Read-only page. */
(() => {
    'use strict';
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const usd = v => v == null ? '–' : `$${(+v).toFixed(v < 0.001 ? 5 : 4)}`;
    const MODEL_LABEL = { muse: 'Muse 1.3 contributor', luna: 'GPT-6 Luna' };

    async function json(url) { const r = await fetch(url, { cache: 'no-store' }); if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.json(); }
    async function text(url) { const r = await fetch(url, { cache: 'no-store' }); if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.text(); }

    // model-written markup: parse, strip anything active, keep only the <svg>
    function cleanSvg(src) {
        const doc = new DOMParser().parseFromString(src || '', 'image/svg+xml');
        const svg = doc.documentElement;
        if (!svg || svg.nodeName.toLowerCase() !== 'svg' || doc.querySelector('parsererror')) return null;
        $$('script, foreignObject, image, iframe, use[href^="http"]', svg).forEach(n => n.remove());
        [svg, ...svg.querySelectorAll('*')].forEach(el => [...el.attributes].forEach(a => {
            if (/^on/i.test(a.name) || (/href$/i.test(a.name) && !a.value.startsWith('#'))) el.removeAttribute(a.name);
        }));
        svg.removeAttribute('width'); svg.removeAttribute('height');
        return svg.outerHTML;
    }

    function stat(r) {
        if (!r) return '<div class="dl-stat">not run</div>';
        if (!r.ok) return `<div class="dl-stat bad">failed: ${esc(r.error || 'empty output')}</div>`;
        return `<div class="dl-stat"><span>${r.output_tokens?.toLocaleString()} out${r.reasoning_tokens ? ` (${r.reasoning_tokens.toLocaleString()} thinking)` : ''}</span>
            <span>${usd(r.usd)}</span><span>${r.seconds}s</span>${r.svg_bytes ? `<span>${(r.svg_bytes / 1024).toFixed(1)} KB svg</span>` : ''}${r.chars ? `<span>${r.chars} chars</span>` : ''}</div>`;
    }
    function reviewBox(rv) {
        if (!rv) return '';
        return `<div class="dl-review s${rv.score}"><b>${'★'.repeat(rv.score)}${'☆'.repeat(5 - rv.score)}</b> ${esc(rv.note)}</div>`;
    }
    function partsBar(task, r) {
        const got = new Set(r && r.parts_tagged || []);
        return `<div class="dl-parts">${task.parts.map(p => `<button type="button" class="chip ${got.has(p) ? '' : 'chip-slip'}" data-hl="${esc(task.id)}:${esc(p)}" title="${got.has(p) ? 'hover to highlight' : 'not tagged in this SVG'}">${esc(p)}</button>`).join('')}</div>`;
    }

    async function svgCell(task, tag, results, review) {
        const r = results.find(x => x.model_tag === tag && x.task === task.id);
        let art = '<p class="dl-empty">no drawing</p>';
        if (r && r.ok) {
            try { art = cleanSvg(await text(`data/diagrams/${r.file}`)) || '<p class="dl-empty">not valid SVG</p>'; }
            catch (e) { art = `<p class="dl-empty">${esc(e.message)}</p>`; }
        }
        return `<div class="dl-cell" data-scope="${esc(task.id)}-${tag}"><h4>${esc(MODEL_LABEL[tag] || tag)}</h4>
            <figure class="figure dl-fig">${art}</figure>${partsBar(task, r)}${stat(r)}${reviewBox(review[`${tag}:${task.id}`])}</div>`;
    }

    async function compactCell(task, tag, results, review) {
        const r = results.find(x => x.model_tag === tag && x.task === task.id);
        let art = '<p class="dl-empty">no output</p>', src = '';
        if (r && r.ok) {
            try {
                src = await text(`data/diagrams/${r.file}`);
                if (task.kind === 'plot') {
                    const spec = JSON.parse(src.slice(src.indexOf('{'), src.lastIndexOf('}') + 1));
                    art = window.QXNotes.plotSpec(spec, task.title);
                } else if (task.kind === 'smiles') {
                    const map = JSON.parse(src.slice(src.indexOf('{'), src.lastIndexOf('}') + 1));
                    art = `<div class="dl-mols">${Object.entries(map).map(([name, smi], i) =>
                        `<div class="dl-mol"><svg class="smi" data-smiles="${esc(smi)}" id="smi-${tag}-${i}" viewBox="0 0 220 170"></svg><div><b>${esc(name)}</b><br><code>${esc(smi)}</code></div></div>`).join('')}</div>`;
                } else if (task.kind === 'mermaid') {
                    art = `<div class="dl-mermaid" data-mermaid="${esc(src)}"></div>`;
                }
            } catch (e) { art = `<p class="dl-empty">could not draw: ${esc(e.message)}</p>`; }
        }
        return `<div class="dl-cell"><h4>${esc(MODEL_LABEL[tag] || tag)}</h4><figure class="figure dl-fig">${art}</figure>
            ${src ? `<details class="dl-src"><summary>what the model wrote (${src.length} chars)</summary><pre>${esc(src)}</pre></details>` : ''}
            ${stat(r)}${reviewBox(review[`${tag}:${task.id}`])}</div>`;
    }

    function totals(index) {
        const rows = Object.keys(index.models).map(tag => {
            const svg = index.results.filter(r => r.model_tag === tag && r.kind === 'svg' && r.ok);
            const cmp = index.results.filter(r => r.model_tag === tag && r.kind !== 'svg' && r.ok);
            const avg = (a, k) => a.length ? a.reduce((s, r) => s + (r[k] || 0), 0) / a.length : 0;
            return `<tr><th>${esc(MODEL_LABEL[tag] || tag)}<br><small>${esc(index.models[tag].model)} · ${esc(JSON.stringify(index.models[tag].settings))}</small></th>
                <td>${svg.length}/${index.svg_tasks.length}</td><td>${Math.round(avg(svg, 'output_tokens')).toLocaleString()}</td><td>${usd(avg(svg, 'usd'))}</td><td>${avg(svg, 'seconds').toFixed(0)}s</td>
                <td>${Math.round(avg(cmp, 'output_tokens')).toLocaleString()}</td><td>${usd(avg(cmp, 'usd'))}</td></tr>`;
        }).join('');
        return `<div class="dl-table-wrap"><table class="dl-table"><thead><tr><th>Model</th><th>SVGs drawn</th><th>avg output tokens / SVG</th><th>avg cost / SVG</th><th>avg time</th><th>avg output tokens / compact spec</th><th>avg cost / spec</th></tr></thead><tbody>${rows}</tbody></table></div>`;
    }

    async function render() {
        const page = $('#dl-page');
        let index, review = {};
        try { index = await json('data/diagrams/index.json'); }
        catch (e) { page.innerHTML = `<p class="nb-loading">No diagram results yet (${esc(e.message)}). Run experiments/notes_gen/diagram_experiment.py.</p>`; return; }
        try { review = await json('data/diagrams/review.json'); } catch (e) { /* not reviewed yet */ }
        const tags = Object.keys(index.models);
        const svgSections = [];
        for (const t of index.svg_tasks) {
            const cells = [];
            for (const tag of tags) cells.push(await svgCell(t, tag, index.results, review));
            if (t.id === 'phy-easy' && window.QXNotes && window.QXNotes.FIG['fig-vt-slope']) {
                cells.push(`<div class="dl-cell"><h4>Our template (drawn once by Claude, reused)</h4><figure class="figure dl-fig">${window.QXNotes.FIG['fig-vt-slope']('v–t chord and tangent')}</figure>
                    <div class="dl-stat"><span>0 tokens per use</span><span>$0 per use</span></div>${reviewBox(review['template:phy-easy'])}</div>`);
            }
            svgSections.push(`<section class="dl-task"><div class="dl-task-head"><h3>${esc(t.title)}</h3><span class="pill">${esc(t.subject)}</span><span class="pill ${t.level === 'tough' ? 's-revise' : 's-strong'}">${esc(t.level)}</span></div>
                <details class="dl-brief"><summary>What the model was asked to draw</summary><p>${esc(t.brief)}</p></details>
                <div class="dl-grid">${cells.join('')}</div></section>`);
        }
        const cmpSections = [];
        for (const t of index.compact_tasks) {
            const cells = [];
            for (const tag of tags) cells.push(await compactCell(t, tag, index.results, review));
            cmpSections.push(`<section class="dl-task"><div class="dl-task-head"><h3>${esc(t.title)}</h3><span class="pill">${esc(t.subject)}</span><span class="pill">${esc(t.kind)}</span></div><div class="dl-grid">${cells.join('')}</div></section>`);
        }
        page.innerHTML = `<div class="dl-intro"><h1>Diagram lab</h1>
            <p>The same six textbook figures (physics, chemistry, biology × easy and tough) drawn by two cheap models as raw SVG, and three figures written as <b>compact specs</b> that a library draws: our plot format for graphs, SMILES for molecules, Mermaid for process cycles. Hover a part name under a drawing to see whether the model tagged it for linking. Stars are Claude's review.</p>
            ${totals(index)}</div>
            <h2 class="dl-h2">1. Raw SVG written by the model</h2>${svgSections.join('')}
            <h2 class="dl-h2">2. Compact specs drawn by a library</h2>${cmpSections.join('')}`;
        drawLibraries();
    }

    function drawLibraries() {
        const dark = document.documentElement.getAttribute('data-theme') === 'dark';
        if (window.SmilesDrawer) {
            $$('svg.smi').forEach(el => {
                const drawer = new window.SmilesDrawer.SvgDrawer({ width: 220, height: 170, bondThickness: 1.2, fontSizeLarge: 7, fontSizeSmall: 5 });
                window.SmilesDrawer.parse(el.dataset.smiles, tree => drawer.draw(tree, el, dark ? 'dark' : 'light'),
                    () => { el.outerHTML = '<p class="dl-empty">invalid SMILES</p>'; });
            });
        }
        if (window.mermaid) {
            window.mermaid.initialize({ startOnLoad: false, theme: dark ? 'dark' : 'neutral', fontFamily: 'Caveat, cursive', fontSize: 18, securityLevel: 'strict' });
            $$('.dl-mermaid').forEach(async (el, i) => {
                try { const { svg } = await window.mermaid.render(`mmd-${i}-${Date.now()}`, el.dataset.mermaid); el.innerHTML = svg; }
                catch (e) { el.innerHTML = `<p class="dl-empty">Mermaid error: ${esc(e.message || e)}</p>`; }
            });
        }
    }

    // hover a part name → light that part in the drawing next to it
    document.addEventListener('mouseover', e => {
        const b = e.target.closest('[data-hl]');
        if (!b) return;
        const cell = b.closest('.dl-cell');
        $$('.lit', cell).forEach(x => x.classList.remove('lit'));
        const hits = $$(`[data-figpart="${b.dataset.hl}"]`, cell);
        hits.forEach(x => x.classList.add('lit'));
        const s = $('svg', cell); if (s) s.classList.toggle('has-lit', hits.length > 0);
    });
    document.addEventListener('mouseout', e => {
        const b = e.target.closest('[data-hl]');
        if (!b) return;
        const cell = b.closest('.dl-cell');
        $$('.lit', cell).forEach(x => x.classList.remove('lit'));
        const s = $('svg', cell); if (s) s.classList.remove('has-lit');
    });
    $('#ctl-theme').addEventListener('click', () => {
        const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', cur);
        try { localStorage.setItem('qx_theme', cur); } catch (e) { /* ignore */ }
        render();
    });
    document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', render) : render();
})();
