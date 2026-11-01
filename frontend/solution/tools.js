/* Explanation tools for theory solutions (schema qx-solution 3.2). Kept to a few:

     text        a short explanation, one line per idea
     compare     a table: two or three things side by side, point by point
     venn        two circles: only A, only B, both
     flowchart   boxes and arrows (chains and yes/no decisions), colour-coded groups with a key; a box with more to
                 say opens when tapped ("Expand all" opens every box)
     reaction    a chemical equation: formulas with their names, the condition over the arrow, the type of reaction,
                 and "Check the balance" (atoms on each side, counted by chem-core.js)
     maths       a calculation that moves as you scroll: an equation solved piece by piece (terms cross "=", factors
                 cancel), a long division past the point, or any maths figure tool played over the scroll

   A figure is not a tool: like a numerical, a solution pins ONE figure (spec.figure: any tool of the notes' figure
   library, QXFigures) in the sticky stage while the steps scroll, and a step may change its params (step.figure).
   Words in any text link to the figure's parts: [[nucleus|the round body]] or [[nucleus]]. The newest beat lights
   the parts it names; tapping a word or a part lights both. stage() draws it; the player drives it.

   The formats (and examples) are in experiments/solution_player/explain_tools/<tool>.json; the build checks every
   block against them, figures with QXFigures.validate and equations with chem-core, so a renderer trusts its data.

   Beats: the parts of a tool that appear one at a time as you scroll (or tap Next) carry class 'bt'; a part that
   must appear with a beat carries 'bt2' and the same data-g. The page toggles 'in' on the .bt; sync() copies it to
   the .bt2. A tool with class 'static' shows everything at once.

   ready(spec or blocks) loads the figure library and chem-core from the notes (QXTools.notes, default '../notes/')
   only when a figure or a reaction is used. Call it before html().
*/
(function () {
    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const km = (s, display) => window.katex
        ? katex.renderToString(s, { throwOnError: false, strict: 'ignore', displayMode: !!display, trust: c => c.command === '\\htmlClass' })
        : `<code>${esc(s)}</code>`;
    // [[part|words]] links words to a part of the pinned figure ([[part]] shows the part's name)
    const links = t => t.replace(/\[\[([a-z0-9_-]+)(?:\|([^\]]+))?\]\]/g, (m, p, w) => `<span class="fl" data-part="${p}" tabindex="0">${w || p.replace(/[_-]/g, ' ')}</span>`);
    const inline = t => String(t ?? '').split('$').map((p, i) => i % 2 ? km(p) : links(esc(p))).join('');
    const lbl = (t, cls = '') => `<span class="tl-lbl ${cls}">${esc(t)}</span>`;
    const li = xs => xs.map(x => `<li>${inline(x)}</li>`).join('');
    const COLORS = ['c1', 'c2', 'c3'];
    let uid = 0;
    const R = {};

    R.text = d => d.lines.map(l => `<p class="bt tx-l">${inline(l)}</p>`).join('');
    // maths: an equation, a long division or a maths figure that moves with the scroll (shared/mathmotion.js); one
    // move per three beats
    R.maths = d => QXMathMotion.html(d, { beat: true });

    R.compare = d => `<div class="cmp" style="--n:${d.columns.length}"><div class="cmp-h">${d.columns.map((c, i) => `<b class="${COLORS[i % 3]}">${inline(c)}</b>`).join('')}</div>
        ${d.rows.map(r => `<div class="bt cmp-r"><span class="cmp-a">${inline(r.aspect)}</span>${r.values.map(v => `<span class="cmp-v">${inline(v)}</span>`).join('')}</div>`).join('')}</div>`;

    R.venn = d => {
        const grp = (k, g, title, cls) => `<div class="bt vn-g ${cls}" data-g="${k}">${lbl(title)}<ul>${li(g.items)}</ul></div>`;
        return `<svg class="vn" viewBox="0 0 300 150" role="img" aria-label="${esc(d.left.title)} and ${esc(d.right.title)}: what they share and what is only theirs">
            <circle class="vn-c c1 bt2" data-g="l" cx="118" cy="75" r="64"/><circle class="vn-c c2 bt2" data-g="r" cx="182" cy="75" r="64"/>
            <path class="vn-both bt2" data-g="b" d="M150 18.7A64 64 0 0 1 150 131.3A64 64 0 0 1 150 18.7z"/>
            <text class="vn-t" x="88" y="79">${esc(d.left.title)}</text><text class="vn-t" x="212" y="79">${esc(d.right.title)}</text><text class="vn-t s" x="150" y="79">Both</text></svg>
            <div class="vn-l">${grp('l', d.left, 'Only ' + d.left.title, 'c1')}${grp('r', d.right, 'Only ' + d.right.title, 'c2')}${grp('b', d.both, 'Both', 'c3')}</div>`;
    };

    /* ---------------------------------------------------------------- flowchart */
    // the flow is followed from the first box, downwards. At a decision the branch that carries on goes down; the
    // other is drawn beside it (an end box, or a jump to a box drawn elsewhere). A box's colour is its group's.
    R.flowchart = d => {
        const N = Object.fromEntries(d.nodes.map(n => [n.id, n])), placed = new Set();
        const G = Object.fromEntries((d.groups || []).map(g => [g.id, g]));
        const col = n => (G[n.group] ? ` k-${G[n.group].color}` : '');
        const box = n => {
            const body = `<span class="fc-t">${inline(n.text)}</span>`;
            if (!n.detail) return `<div class="fc-n fc-${n.type || 'step'}${col(n)}">${body}</div>`;
            return `<button type="button" class="fc-n fc-${n.type || 'step'}${col(n)} fc-x" aria-expanded="false">${body}<i class="fc-i" aria-hidden="true"></i>
                <span class="fc-d">${inline(n.detail)}</span></button>`;
        };
        const side = (word, inner) => `<div class="bt fc-side"><span class="fc-br">${esc(word)}</span>${inner}</div>`;
        const jump = t => `<span class="fc-go">↪ ${inline(t.text)}</span>`;
        let html = '', cur = d.nodes[0], arrow = null;
        while (cur) {
            placed.add(cur.id);
            html += `<div class="bt fc-s">${arrow !== null ? `<div class="fc-ar">${arrow ? `<span>${esc(arrow)}</span>` : ''}</div>` : ''}${box(cur)}</div>`;
            let nxt = null;
            arrow = null;
            if (cur.type === 'decision') {
                const br = [{ t: N[cur.yes], w: cur.yes_label || 'Yes' }, { t: N[cur.no], w: cur.no_label || 'No' }];
                const open = br.filter(b => !placed.has(b.t.id));
                const down = open.find(b => b.t.type !== 'end') || open[open.length - 1];
                br.filter(b => b !== down).forEach(b => {
                    if (b.t.type === 'end' && !placed.has(b.t.id)) { placed.add(b.t.id); html += side(b.w, box(b.t)); }
                    else html += side(b.w, jump(b.t));
                });
                if (down) { nxt = down.t; arrow = down.w; }
            } else if (cur.next) {
                const t = N[cur.next];
                if (placed.has(t.id)) html += side(cur.label || 'then', jump(t)); else { nxt = t; arrow = cur.label || ''; }
            }
            cur = nxt || d.nodes.find(n => !placed.has(n.id));   // the build makes every box reachable; this only keeps none from being lost
        }
        const key = d.groups ? `<div class="fc-key">${d.groups.map(g => `<span class="k-${g.color}">${inline(g.label)}</span>`).join('')}</div>` : '';
        const all = d.nodes.some(n => n.detail) ? '<button type="button" class="fc-all" aria-pressed="false">Expand all</button>' : '';
        return `${key || all ? `<div class="fc-top">${key}${all}</div>` : ''}<div class="fc">${html}</div>`;
    };

    /* ---------------------------------------------------------------- reaction */
    // "2H2O(l)" → coefficient, formula with subscripts and charge, state; "CuSO4.5H2O" → CuSO₄·5H₂O; "CO2↑" keeps its arrow
    const ARROW = /\s*(<=>|->)\s*/;
    function species(s) {
        const m = String(s).trim().match(/^(\d+(?:\/\d+)?)?\s*(.+?)\s*(\((?:s|l|g|aq)\))?\s*([↑↓])?$/);
        let f = m[2], charge = '';
        const c = f.match(/\^(\d*)([+-])$/);
        if (c) { charge = `<sup>${c[1]}${c[2] === '-' ? '−' : '+'}</sup>`; f = f.slice(0, c.index); }
        const body = f.split(/[.·]/).map((p, k) => {
            const lead = k ? (p.match(/^\d+/) || [''])[0] : '';
            return lead + esc(p.slice(lead.length)).replace(/([A-Za-z)\]])(\d+)/g, '$1<sub>$2</sub>');
        }).join('·');
        return { coef: m[1] || '', html: body + charge, state: m[3] || '', gas: m[4] || '' };
    }
    const bare = s => s.trim().replace(/^\d+(?:\/\d+)?\s*/, '').replace(/\s*[↑↓]$/, '').replace(/\s*\((?:s|l|g|aq)\)$/, '');
    function balance(eq) {
        const C = window.QXChemCore;
        if (!C) return '';
        let e;
        try { e = C.equation(eq.replace(/<=>/, '->').replace(/[↑↓]/g, '')); } catch (x) { return ''; }
        const co = e.species.map(s => (s.coef ? s.coef.n / s.coef.d : 1));
        const side = (k, sd) => e.species.reduce((a, s, j) => a + (s.side === sd ? (s.atoms[k] || 0) * co[j] : 0), 0);
        const rows = e.keys.map(k => [k === '+' ? 'Charge' : k, side(k, 0), side(k, 1)]);
        return `<details class="rx-b"><summary>Check the balance</summary><table><thead><tr><th>Atom</th><th>Left</th><th>Right</th><th></th></tr></thead>
            <tbody>${rows.map(([k, a, b]) => `<tr><td>${esc(k)}</td><td>${a}</td><td>${b}</td><td>${a === b ? '✓' : '✗'}</td></tr>`).join('')}</tbody></table></details>`;
    }
    R.reaction = d => {
        const [lhs, arrow, rhs] = d.equation.split(ARROW);
        const names = d.names || {};
        const sp = (side, cls) => side.split(/\s+\+\s+/).map(s => {
            const x = species(s), name = names[bare(s)];
            return `<span class="rx-s ${cls}"><span class="rx-f">${x.coef ? `<b class="rx-co">${esc(x.coef)}</b>` : ''}${x.html}${x.state ? `<small class="rx-st">${esc(x.state)}</small>` : ''}${x.gas}</span>${name ? `<small>${esc(name)}</small>` : ''}</span>`;
        }).join('<span class="rx-p">+</span>');
        return `<div class="rx"><span class="bt rx-g">${sp(lhs, 'r')}</span>
            <span class="bt rx-ar${arrow === '<=>' ? ' eqm' : ''}"><small>${d.over ? inline(d.over) : '&nbsp;'}</small><i></i><small>${d.under ? inline(d.under) : '&nbsp;'}</small></span>
            <span class="bt rx-g">${sp(rhs, 'p')}</span></div>
            ${d.type || d.notes ? `<div class="bt rx-t">${d.type ? `<span class="rx-type">${inline(d.type)}</span>` : ''}${(d.notes || []).map(t => `<p>${inline(t)}</p>`).join('')}</div>` : ''}
            ${balance(d.equation)}`;
    };

    /* ---------------------------------------------------------------- the pinned figure (the notes' figure library) */
    // a figure fits its frame; Enlarge opens it full screen, where its small labels can be read
    const zoom = '<button type="button" class="sf-zoom">⤢ Enlarge</button>';
    const draw = (f, id) => (window.QXFigures ? QXFigures.renderSafe(f.fig, f.params || {}, { id }) : '<p class="fig-missing">The figure library did not load.</p>');
    // stage(host, spec): the figure of spec.figure in the sticky stage. step(i) shows step i's version (its params
    // merged over the base), light(parts) lights those parts and the words that name them.
    function stage(host, S, opts) {
        const id = 'stage-fig', jump = (opts && opts.jump) || (() => {});
        let shown = null, lit = [], tapped = 0;
        const paramsFor = i => Object.assign({}, S.figure.params || {}, ((S.steps[i] || {}).figure || {}).params || {});
        function step(i) {
            const key = i == null ? 'base' : JSON.stringify(paramsFor(i));
            if (key === shown) return;
            shown = key;
            const art = S.figure.image ? `<img src="${esc(S.figure.image)}" alt="${esc(S.figure.alt || 'Figure for the question')}">`
                : draw({ fig: S.figure.fig, params: i == null ? S.figure.params : paramsFor(i) }, id);
            const GK = { theta: 'θ', alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', omega: 'ω', phi: 'φ', mu: 'μ', pi: 'π', tau: 'τ', lambda: 'λ', sigma: 'σ', rho: 'ρ', Delta: 'Δ' };
            const sub = s => esc(s).replace(/\\([A-Za-z]+)/g, (m, g) => GK[g] || g).replace(/_vec$/, '<sup>→</sup>').replace(/_(\w+)/, '<sub>$1</sub>');
            const legend = (S.legend || []).length ? `<div class="sf-legend">${S.legend.map(l => `<button type="button" class="sf-chip" data-part="${esc(l.part)}"><i style="background:${esc(l.colour)}"></i>${sub(l.label)}</button>`).join('')}</div>` : '';
            host.innerHTML = `<div class="sf-art sf-stage">${art}</div>${zoom}${legend}`;
            host.classList.toggle('has-legend', !!legend);
            light(lit);
        }
        // a tap holds its parts lit for a moment, so a small scroll right after it does not undo it
        function light(parts, from, tap) {
            if (tap) tapped = performance.now();
            else if (performance.now() - tapped < 1200) return;
            lit = parts || [];
            const svg = host.querySelector('svg');
            if (svg) {
                svg.querySelectorAll('[data-figpart]').forEach(n => n.classList.toggle('lit', lit.includes(n.dataset.figpart.split(':').pop())));
                svg.classList.toggle('has-lit', lit.length > 0);
            }
            document.querySelectorAll('.fl').forEach(n => n.classList.toggle('on', lit.includes(n.dataset.part) && (!from || from.contains(n))));
            host.querySelectorAll('.sf-chip').forEach(n => n.classList.toggle('on', lit.includes(n.dataset.part)));
        }
        // tapping a part of the figure, or its chip in the legend, lights it and its words, and goes to the step that names it
        host.addEventListener('click', e => {
            const c = e.target.closest('.sf-chip'), p = c ? null : e.target.closest('[data-figpart]');
            const part = c ? c.dataset.part : p ? p.dataset.figpart.split(':').pop() : null;
            if (part) { light([part], null, true); jump(part); }
        });
        current = { step, light, focus() {}, setLayers() {} };
        step(null);
        return current;
    }
    let current = null;
    // the question's own figure (e.g. numbered parts to identify)
    const figureHtml = f => `<div class="sf q-fig"><div class="sf-art">${draw(f, `qf-${f.fig}`)}</div>${zoom}</div>`;
    function enlarge(btn) {
        const art = btn.parentElement.querySelector('.sf-art');
        const ov = document.createElement('div');
        ov.className = 'sf-ov';
        ov.setAttribute('role', 'dialog');
        ov.setAttribute('aria-modal', 'true');
        ov.setAttribute('aria-label', 'Figure, enlarged');
        ov.innerHTML = `<div class="sf-ov-bar"><span>Scroll or pinch to look closer</span><button type="button" class="sf-ov-x">Close ✕</button></div><div class="sf-ov-art">${art.innerHTML}</div>`;
        const close = () => { ov.remove(); document.documentElement.classList.remove('sf-lock'); removeEventListener('keydown', onKey); btn.focus(); };
        const onKey = e => { if (e.key === 'Escape') close(); };
        ov.querySelector('.sf-ov-x').addEventListener('click', close);
        addEventListener('keydown', onKey);
        document.body.appendChild(ov);
        document.documentElement.classList.add('sf-lock');
        ov.querySelector('.sf-ov-x').focus();
    }

    /* ---------------------------------------------------------------- loading */
    const FIG_FILES = ['figures.js', 'figures-bio.js', 'figures-bio-diversity.js', 'figures-bio-physiology.js', 'figures-bio-art.js',
        'figures-bio-cell.js', 'figures-phys.js', 'explainers-chem-data.js', 'chem-core.js', 'figures-chem.js'];
    const CHEM_FILES = ['explainers-chem-data.js', 'chem-core.js'];
    const loaded = {};
    const script = src => loaded[src] || (loaded[src] = new Promise((ok, no) => {
        const s = document.createElement('script');
        s.src = src; s.charset = 'utf-8'; s.onload = ok; s.onerror = () => no(new Error(src));
        document.head.appendChild(s);
    }));
    const style = href => {
        if (document.querySelector(`link[href="${href}"]`)) return;
        const l = document.createElement('link');
        l.rel = 'stylesheet'; l.href = href;
        document.head.appendChild(l);
    };
    async function ready(x) {
        const s = JSON.stringify(x || {});
        const fig = /"tool":"figure"/.test(s) || /"figure":\{/.test(s), chem = /"tool":"reaction"/.test(s);
        const base = window.QXTools.notes;
        if (fig) {
            style(base + 'figures.css');
            style('https://fonts.googleapis.com/css2?family=Caveat:wght@500;700&family=Kalam:wght@400;700&display=swap');
        }
        for (const f of fig ? FIG_FILES : chem ? CHEM_FILES : []) await script(base + f);   // in order: each file extends the ones before it
    }

    /* ---------------------------------------------------------------- api */
    function html(b, opts = {}) {
        const r = R[b.tool];
        if (!r) {
            console.error(`QXTools: no renderer for tool '${b.tool}'`);
            return `<div class="tool tool-missing">No explanation tool called “${esc(b.tool)}”.</div>`;
        }
        const t = b.data.title ? `<p class="tool-title">${inline(b.data.title)}</p>` : '';
        const body = b.tool === 'maths' && opts.static ? QXMathMotion.html(b.data, { still: true }) : r(b.data);
        return `<div class="tool tool-${b.tool}${opts.static ? ' static' : ''}">${t}${body}</div>`;
    }
    const blocksHtml = (bs, opts) => bs.map(b => html(b, opts)).join('');
    function sync(root) {
        root.querySelectorAll('.tool').forEach(t => t.querySelectorAll('.bt2').forEach(x => {
            const p = t.querySelector(`.bt[data-g="${x.dataset.g}"]`);
            x.classList.toggle('in', !!p && p.classList.contains('in'));
        }));
    }
    // a page that pins its steps measures them again when a box opens (player.js listens to resize)
    const remeasure = () => dispatchEvent(new Event('resize'));
    document.addEventListener('click', e => {
        const z = e.target.closest('.sf-zoom');
        if (z) { enlarge(z); return; }
        const w = e.target.closest('.fl');
        if (w && current) { current.light([w.dataset.part], null, true); return; }
        const x = e.target.closest('.fc-x');
        if (x) {
            x.setAttribute('aria-expanded', String(x.getAttribute('aria-expanded') !== 'true'));
            remeasure();
            return;
        }
        const all = e.target.closest('.fc-all');
        if (all) {
            const open = all.getAttribute('aria-pressed') !== 'true';
            all.setAttribute('aria-pressed', String(open));
            all.textContent = open ? 'Collapse all' : 'Expand all';
            all.closest('.tool').querySelectorAll('.fc-x').forEach(b => b.setAttribute('aria-expanded', String(open)));
            remeasure();
        }
    });
    document.addEventListener('toggle', e => { if (e.target.classList && e.target.classList.contains('rx-b')) remeasure(); }, true);
    document.addEventListener('keydown', e => { const w = e.target.closest && e.target.closest('.fl'); if (w && (e.key === 'Enter' || e.key === ' ') && current) { e.preventDefault(); current.light([w.dataset.part], null, true); } });
    window.QXTools = { html, blocksHtml, figureHtml, stage, ready, sync, names: Object.keys(R), notes: '../notes/', inline, km, esc };
})();
