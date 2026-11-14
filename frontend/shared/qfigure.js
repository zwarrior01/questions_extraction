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
        'figures-bio-cell.js', 'figures-phys.js', 'figures-phys-ext.js', 'explainers-chem-data.js', 'chem-core.js', 'figures-chem.js'];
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
        .qxf .fig-missing{font:14px/1.4 system-ui,sans-serif;color:#C0392B;margin:0}`;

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
            ready = (window.QXFigures && QXFigures.catalog({}).length > 100 ? Promise.resolve()
                : FILES.reduce((p, f) => p.then(() => script(base + f)), Promise.resolve()))   // in order: each file extends the ones before it
                // the chemistry figures read the element data (atoms, configurations)
                .then(() => (window.QXFigures && QXFigures.chem && QXFigures.chem.setData && !api.elements
                    ? fetch(base + 'data/elements.json').then(r => r.json()).then(d => { QXFigures.chem.setData(d); api.elements = true; }).catch(() => {})
                    : null));
        }
        return ready;
    }

    // the figure as HTML (the library must be loaded: await QXQuestionFigure.load() first)
    function html(spec, opts = {}) {
        if (!spec || !spec.fig) return '';
        const art = QXFigures.renderSafe(spec.fig, spec.params || {}, { id: opts.id || 'qf' });
        const cap = spec.caption ? `<figcaption>${esc(spec.caption)}</figcaption>` : '';
        return `<figure class="qxf" data-qfig="${esc(spec.fig)}">${art}${cap}</figure>`;
    }

    async function mount(host, spec, opts) {
        await load();
        host.innerHTML = html(spec, opts);
        return host.firstElementChild;
    }

    const api = window.QXQuestionFigure = { load, html, mount, notes: '/notes/' };
})();
