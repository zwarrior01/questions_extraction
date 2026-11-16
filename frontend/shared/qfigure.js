/* A question's figure, drawn live by the notes' figure library (frontend/notes/figures*.js) from its values,
   the questions.figure_spec column: {fig, params, caption?}. Always on a white background, whatever the page's theme.

     <script src="/shared/qfigure.js"></script>
     await QXQuestionFigure.mount(host, {fig: 'anatomy', params: {...}, caption: '...'});

   It draws with QXFigures.render(): the question's own fixed values, no sliders, no readout, so the figure never
   gives the answer away (intake.py check refuses a figure_spec that shows the answer).
   The library loads once, on the first mount; QXQuestionFigure.notes is where it lives (default '/notes/'). */
(function () {
    'use strict';
    const FILES = ['figures.js', 'figures-bio.js', 'figures-bio-diversity.js', 'figures-bio-physiology.js', 'figures-bio-art.js',
        'figures-bio-cell.js', 'figures-phys.js', 'explainers-chem-data.js', 'chem-core.js', 'figures-chem.js'];
    const FONTS = 'https://fonts.googleapis.com/css2?family=Caveat:wght@500;700&family=Kalam:wght@400;700&display=swap';
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

    const loaded = {};
    const script = src => loaded[src] || (loaded[src] = new Promise((ok, no) => {
        const s = document.createElement('script');
        s.src = src; s.charset = 'utf-8'; s.onload = ok; s.onerror = () => no(new Error(`could not load ${src}`));
        document.head.appendChild(s);
    }));
    const style = href => {
        if (document.querySelector(`link[href="${href}"]`)) return;
        const l = document.createElement('link');
        l.rel = 'stylesheet'; l.href = href;
        document.head.appendChild(l);
    };
    // the white card: the light tokens of figures.css, pinned here so a dark page cannot recolour the figure
    const CSS = `.qxf{--ink:#22357A;--pencil:#6B6F7A;--paper:#FFFFFF;--sticky:#FFF4B8;--fig-v:#2B59C3;--fig-a:#D0442F;
        --amber:#A86A12;--green:#1E7B4E;--red:#C0392B;--fig-pos:rgba(30,150,90,.28);--fig-neg:rgba(210,60,50,.26);
        --marker-lit:rgba(255,190,40,.75);color-scheme:light;background:#fff;color:#1f2430;border-radius:10px;
        padding:10px 12px;margin:0}
        .qxf svg{display:block;width:100%;height:auto;max-height:70vh;margin:0 auto}
        .qxf figcaption{font:13px/1.4 system-ui,sans-serif;color:#555b66;text-align:center;margin-top:6px}
        .qxf .fig-missing{font:14px/1.4 system-ui,sans-serif;color:#C0392B;margin:0}
        .qxf .fig-live{font:15px/1.45 system-ui,sans-serif;color:#1f2430;--rule-strong:rgba(66,120,190,.28)}
        .qxf .fig-live input[type=range]{width:100%;accent-color:#2B59C3}
        /* the live panel (sliders, play, readout): the notes' rules, copied so a page without notes.css draws it */
.fig-live { max-width: 640px; }
.fig-live .fl-panel { margin-top: 6px; padding: 10px 12px 8px; border: 1px solid var(--rule-strong, rgba(66, 120, 190, .28)); border-radius: 10px;
    background: var(--paper-tint, rgba(66, 120, 190, .04)); font-family: var(--f-clean, Inter, system-ui, sans-serif); font-size: 13.5px; color: var(--ink); }
.fig-live .fl-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; color: var(--pencil); font-size: 12.5px; margin-bottom: 4px; }
.fig-live .fl-reset { border: 1px solid var(--rule-strong, rgba(66, 120, 190, .28)); background: transparent; color: var(--ink-soft, var(--ink)); border-radius: 999px;
    padding: 2px 10px; font: inherit; font-size: 12px; cursor: pointer; }
.fig-live .fl-reset:hover { background: var(--marker-lit, rgba(255, 220, 90, .35)); }
.fig-live .fl-ctls { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 4px 16px; }
.fig-live .fl-ctl { display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: 8px; min-height: 32px; }
.fig-live .fl-name { font-weight: 600; white-space: nowrap; }
.fig-live input[type=range] { width: 100%; min-width: 0; accent-color: var(--fig-v); height: 24px; }
.fig-live output { font-variant-numeric: tabular-nums; min-width: 52px; text-align: right; color: var(--fig-v); font-weight: 600; }
.fig-live .fl-out { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 2px 18px; margin: 8px 0 0; padding-top: 8px; border-top: 1px dashed var(--rule-strong, rgba(66, 120, 190, .28)); }
.fig-live .fl-out:empty { display: none; }
.fig-live .fl-row { display: flex; justify-content: space-between; gap: 10px; padding: 2px 0; }
.fig-live .fl-row dt { color: var(--pencil); }
.fig-live .fl-row dd { margin: 0; font-weight: 600; font-variant-numeric: tabular-nums; text-align: right; }
.fig-live .fl-good dd { color: var(--green); }
.fig-live .fl-bad dd { color: var(--red); }
.fig-live .fl-note dd { color: var(--amber); }
.fig-live .fl-play { display: grid; grid-template-columns: auto 1fr auto auto; align-items: center; gap: 10px; margin: 2px 0 8px; }
.fig-live .fl-go { display: inline-flex; align-items: center; gap: 6px; border: 0; border-radius: 999px; padding: 6px 14px; cursor: pointer;
    background: var(--fig-v); color: #fff; font: inherit; font-weight: 600; font-size: 13px; min-width: 92px; justify-content: center; }
.fig-live .fl-go:hover { filter: brightness(1.08); }
.fig-live .fl-go:focus-visible { outline: 2px solid var(--fig-v); outline-offset: 2px; }
.fig-live .fl-tout { min-width: 76px; }
.fig-live .fl-speed { border: 1px solid var(--rule-strong, rgba(66, 120, 190, .28)); border-radius: 8px; background: transparent; color: var(--ink);
    font: inherit; font-size: 12.5px; padding: 3px 4px; }
@media (max-width: 420px) { .fig-live .fl-play { grid-template-columns: auto 1fr auto; } .fig-live .fl-speed { grid-column: 1 / -1; justify-self: end; } }`;

    let ready = null;
    function load() {
        if (!ready) {
            const base = api.notes.replace(/\/?$/, '/');
            style(base + 'figures.css');
            style(FONTS);
            if (!document.getElementById('qxf-css')) {
                const s = document.createElement('style');
                s.id = 'qxf-css'; s.textContent = CSS;
                document.head.appendChild(s);
            }
            // a page that already has the library (the notes, the solution page) does not load it twice
            ready = window.QXFigures && QXFigures.catalog({}).length > 100 ? Promise.resolve()
                : FILES.reduce((p, f) => p.then(() => script(base + f)), Promise.resolve());   // in order: each file extends the ones before it
        }
        return ready;
    }

    // the figure as HTML (the library must be loaded: await QXQuestionFigure.load() first).
    // opts.live: with its sliders and readout (an exploration shown AFTER the question is settled, never before:
    // the readout may work out the answer); spec.controls may narrow the sliders.
    function html(spec, opts = {}) {
        if (!spec || !spec.fig) return '';
        const art = opts.live
            ? QXFigures.renderLive(spec.fig, spec.params || {}, { id: opts.id || 'qf', controls: spec.controls })
            : QXFigures.renderSafe(spec.fig, spec.params || {}, { id: opts.id || 'qf' });
        const cap = spec.caption ? `<figcaption>${esc(spec.caption)}</figcaption>` : '';
        return `<figure class="qxf" data-qfig="${esc(spec.fig)}">${art}${cap}</figure>`;
    }

    async function mount(host, spec, opts = {}) {
        await load();
        host.innerHTML = html(spec, opts);
        if (opts.live) QXFigures.wireLive(host);
        return host.firstElementChild;
    }

    const api = window.QXQuestionFigure = { load, html, mount, notes: '/notes/' };
})();
