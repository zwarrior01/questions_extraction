/* ==========================================================================
   Figure library (QXFigures): hand-drawn, parametric textbook figures.

   One file, no dependencies. Works in any page (notes, questions, the student
   site, a Flutter WebView) and in Node (backend checks a model's figure values
   before saving). An LLM picks a tool from catalog() and fills its params,
   like function calling; code validates the params and draws the figure, so
   the physics/geometry is correct by construction.

     QXFigures.catalog({subject})          → tool definitions for a prompt
     QXFigures.validate(tool, params)      → [] or a list of problems
     QXFigures.render(tool, params, {id})  → SVG string (throws on bad params)
     QXFigures.renderSafe(...)             → SVG string or a visible error box

   Colours come from CSS variables (--ink, --fig-v, --fig-a, --amber, --green,
   --red, --pencil, --fig-pos, --fig-neg, --sticky): load notes.css or
   figures.css. Parts carry data-figpart="<figure id>:<part>" for linking.
   ========================================================================== */
(function (root) {
    'use strict';
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const $ = (sel, r) => (r || document).querySelector(sel);

    /* ==========================================================================
       Figures: hand-drawn SVGs. Parts carry data-figpart="fig:part" so text
       and diagram light each other up.
       ========================================================================== */
    const P = pts => 'M' + pts.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' L');

    function defs(id) {
        const m = (name, color) => `<marker id="${id}-${name}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,1 L10,5 L0,9 z" style="fill:var(${color})"/></marker>`;
        // arrowheads for thick strokes (cycle arcs): fixed size, so they never balloon with stroke width
        const h = (name, color) => `<marker id="${id}-head-${name}" viewBox="0 0 10 10" refX="4" refY="5" markerUnits="userSpaceOnUse" markerWidth="20" markerHeight="20" orient="auto"><path d="M0,0 L10,5 L0,10 z" style="fill:var(${color})"/></marker>`;
        const cols = [['ink', '--ink'], ['v', '--fig-v'], ['a', '--fig-a'], ['amber', '--amber'], ['green', '--green'], ['pencil', '--pencil']];
        // each SVG carries its own hand-drawn filter, so it works on any page (identical duplicates are harmless)
        return `<defs><filter id="nb-rough" filterUnits="userSpaceOnUse" x="-40" y="-40" width="720" height="400"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="1" seed="3" result="noise"/><feDisplacementMap in="SourceGraphic" in2="noise" scale="2.2"/></filter>${cols.map(([n, c]) => m(n, c) + h(n, c)).join('')}</defs>`;
    }
    function axes(id, ox, oy, w, h, xl, yl, below = 0) {
        return `<g filter="url(#nb-rough)">
            <line class="axis" x1="${ox}" y1="${oy + below}" x2="${ox}" y2="${oy - h}" marker-end="url(#${id}-ink)"/>
            <line class="axis" x1="${ox}" y1="${oy}" x2="${ox + w}" y2="${oy}" marker-end="url(#${id}-ink)"/>
        </g>
        <text x="${ox + w - 2}" y="${oy + 24}" font-size="23" text-anchor="end">${xl}</text>
        <text x="${ox - 10}" y="${oy - h + 8}" font-size="23" text-anchor="end">${yl}</text>`;
    }
    const svg = (id, vb, body, label) =>
        `<svg data-fig="${id}" viewBox="${vb}" role="img" aria-label="${esc(label)}" font-family="Caveat, Kalam, cursive">${defs(id)}${body}</svg>`;

    const FIG = {
        'fig-vt-slope'(label) {
            const id = 'fig-vt-slope', ox = 60, oy = 262;
            const f = x => 240 - 200 * Math.pow((x - 60) / 460, 2);
            const pts = []; for (let x = 60; x <= 520; x += 10) pts.push([x, f(x)]);
            const x1 = 200, y1 = f(x1), x2 = 430, y2 = f(x2);
            const m = -400 * (x1 - 60) / (460 * 460);
            const ta = 105, tb = 345;
            return svg(id, '0 0 560 300', `
                ${axes(id, ox, oy, 480, 245, 't', 'v')}
                <path class="curve" filter="url(#nb-rough)" d="${P(pts)}"/>
                <g style="stroke:var(--pencil)" stroke-dasharray="4 5" stroke-width="1.4">
                    <line x1="${x1}" y1="${y1}" x2="${x1}" y2="${oy}"/><line x1="${x2}" y1="${y2}" x2="${x2}" y2="${oy}"/>
                </g>
                <text x="${x1}" y="${oy + 24}" font-size="21" text-anchor="middle">t₁</text>
                <text x="${x2}" y="${oy + 24}" font-size="21" text-anchor="middle">t₂</text>
                <g data-figpart="${id}:chord">
                    <line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" style="stroke:var(--amber)" stroke-width="2.6" filter="url(#nb-rough)"/>
                    <g style="stroke:var(--amber)" stroke-width="1.6" stroke-dasharray="6 5">
                        <line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y1}"/><line x1="${x2}" y1="${y1}" x2="${x2}" y2="${y2}"/>
                    </g>
                    <text x="${(x1 + x2) / 2}" y="${y1 + 24}" font-size="21" text-anchor="middle" style="fill:var(--amber)">Δt</text>
                    <text x="${x2 + 10}" y="${(y1 + y2) / 2 + 6}" font-size="21" style="fill:var(--amber)">Δv</text>
                    <text x="236" y="128" font-size="22" style="fill:var(--amber)">chord → average a</text>
                    <rect x="${x1}" y="${y2}" width="${x2 - x1}" height="${y1 - y2}" fill="transparent"/>
                </g>
                <g data-figpart="${id}:tangent">
                    <line x1="${ta}" y1="${y1 + m * (ta - x1)}" x2="${tb}" y2="${y1 + m * (tb - x1)}" style="stroke:var(--fig-a)" stroke-width="2.6" filter="url(#nb-rough)"/>
                    <text x="80" y="170" font-size="22" style="fill:var(--fig-a)">tangent →</text>
                    <text x="80" y="193" font-size="22" style="fill:var(--fig-a)">instantaneous a</text>
                </g>
                <circle cx="${x1}" cy="${y1}" r="5" style="fill:var(--ink)"/><circle cx="${x2}" cy="${y2}" r="5" style="fill:var(--ink)"/>
                <text x="500" y="44" font-size="21" text-anchor="end" style="fill:var(--pencil)">v–t curve</text>`, label);
        },

        'fig-signs'(label) {
            const id = 'fig-signs';
            const cases = [
                { part: 'same', v: 1, a: 1, cap: 'speeding up', sg: 'v +, a +' },
                { part: 'same', v: -1, a: -1, cap: 'speeding up', sg: 'v −, a −' },
                { part: 'opp', v: 1, a: -1, cap: 'slowing down', sg: 'v +, a −' },
                { part: 'opp', v: -1, a: 1, cap: 'slowing down', sg: 'v −, a +' }
            ];
            const body = cases.map((c, i) => {
                const x0 = (i % 2) * 280, y0 = 34 + Math.floor(i / 2) * 124;
                const cx = x0 + 140, gy = y0 + 80, by = gy - 15;
                const vx1 = cx + c.v * 20, vx2 = cx + c.v * 96;
                const ax1 = cx + c.a * 10, ax2 = cx + c.a * 70;
                const good = c.part === 'same';
                return `<g data-figpart="${id}:${c.part}">
                    <rect x="${x0 + 8}" y="${y0 - 4}" width="264" height="118" rx="14" fill="transparent" style="stroke:var(--rule)" stroke-width="1.5"/>
                    <line x1="${x0 + 26}" y1="${gy}" x2="${x0 + 254}" y2="${gy}" style="stroke:var(--pencil)" stroke-width="2" filter="url(#nb-rough)"/>
                    <circle cx="${cx}" cy="${by}" r="14" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.2" filter="url(#nb-rough)"/>
                    <line x1="${vx1}" y1="${by}" x2="${vx2}" y2="${by}" style="stroke:var(--fig-v)" stroke-width="3" marker-end="url(#${id}-v)"/>
                    <text x="${vx2 + c.v * 8}" y="${by + 7}" font-size="22" text-anchor="${c.v > 0 ? 'start' : 'end'}" style="fill:var(--fig-v)">v</text>
                    <line x1="${ax1}" y1="${by - 34}" x2="${ax2}" y2="${by - 34}" style="stroke:var(--fig-a)" stroke-width="3" marker-end="url(#${id}-a)"/>
                    <text x="${ax2 + c.a * 8}" y="${by - 27}" font-size="22" text-anchor="${c.a > 0 ? 'start' : 'end'}" style="fill:var(--fig-a)">a</text>
                    <text x="${cx}" y="${gy + 26}" font-size="21" text-anchor="middle" style="fill:var(${good ? '--green' : '--red'})">${c.cap}  (${c.sg})</text>
                </g>`;
            }).join('');
            return svg(id, '0 0 560 290', `<text x="12" y="20" font-size="19" style="fill:var(--pencil)">+ direction →</text>${body}`, label);
        },

        'fig-vt-shapes'(label) {
            const id = 'fig-vt-shapes';
            return svg(id, '0 0 560 232', `
                ${axes(id, 50, 196, 220, 168, 't', 'v')}
                ${axes(id, 322, 196, 220, 168, 't', 'a')}
                <text x="160" y="22" font-size="23" text-anchor="middle">v–t graph</text>
                <text x="432" y="22" font-size="23" text-anchor="middle">a–t graph</text>
                <g data-figpart="${id}:vt">
                    <line x1="52" y1="170" x2="250" y2="52" style="stroke:var(--fig-v)" stroke-width="3" filter="url(#nb-rough)"/>
                    <text x="176" y="150" font-size="22" style="fill:var(--fig-v)">straight, sloping</text>
                    <text x="176" y="172" font-size="20" style="fill:var(--pencil)">slope = a</text>
                </g>
                <g data-figpart="${id}:at">
                    <line x1="324" y1="104" x2="520" y2="104" style="stroke:var(--fig-a)" stroke-width="3" filter="url(#nb-rough)"/>
                    <text x="422" y="92" font-size="22" text-anchor="middle" style="fill:var(--fig-a)">flat: a = constant</text>
                </g>
                <text x="286" y="112" font-size="26" text-anchor="middle" style="fill:var(--pencil)">⇒</text>`, label);
        },

        'fig-xt-curves'(label) {
            const id = 'fig-xt-curves';
            const kinds = [
                { part: 'up', f: u => u * u, cap: '∪  a > 0' },
                { part: 'straight', f: u => u, cap: 'straight  a = 0' },
                { part: 'down', f: u => 2 * u - u * u, cap: '∩  a < 0' }
            ];
            const body = kinds.map((k, i) => {
                const ox = 36 + i * 196, oy = 178;
                const pts = []; for (let u = 0; u <= 1.0001; u += 0.05) pts.push([ox + 4 + u * 146, oy - 10 - 128 * k.f(u)]);
                return `${axes(id, ox, oy, 168, 160, 't', 'x')}
                    <g data-figpart="${id}:${k.part}">
                        <path class="curve" d="${P(pts)}" filter="url(#nb-rough)"/>
                        <text x="${ox + 84}" y="${oy + 40}" font-size="23" text-anchor="middle">${k.cap}</text>
                    </g>`;
            }).join('');
            return svg(id, '0 0 600 226', body, label);
        },

        'fig-area'(label) {
            const id = 'fig-area';
            const X = t => 60 + t * 75, Y = v => 150 - v * 20;
            let grid = '';
            // time ticks sit under the graph so they don't collide with the shaded areas
            for (let t = 1; t <= 6; t++) grid += `<line class="grid" x1="${X(t)}" y1="${Y(6.4)}" x2="${X(t)}" y2="${Y(-6.4)}"/><text x="${X(t)}" y="${Y(-6.4) + 22}" font-size="18" text-anchor="middle" style="fill:var(--pencil)">${t}</text>`;
            [-6, -4, -2, 2, 4, 6].forEach(v => { grid += `<line class="grid" x1="${X(0)}" y1="${Y(v)}" x2="${X(6.2)}" y2="${Y(v)}"/><text x="${X(0) - 8}" y="${Y(v) + 6}" font-size="18" text-anchor="end" style="fill:var(--pencil)">${v}</text>`; });
            return svg(id, '0 0 580 316', `
                ${grid}
                <g filter="url(#nb-rough)">
                    <line class="axis" x1="60" y1="286" x2="60" y2="14" marker-end="url(#${id}-ink)"/>
                    <line class="axis" x1="60" y1="150" x2="540" y2="150" marker-end="url(#${id}-ink)"/>
                </g>
                <text x="522" y="140" font-size="22">t (s)</text>
                <text x="52" y="14" font-size="22" text-anchor="end">v</text>
                <g data-figpart="${id}:pos"><path class="fa-pos" style="fill:var(--fig-pos);stroke:var(--green)" stroke-width="1.6"/>
                    <text class="fa-pos-l" x="${X(0.9)}" y="${Y(1.6)}" font-size="22" style="fill:var(--green)">+ forward</text></g>
                <g data-figpart="${id}:neg"><path class="fa-neg" style="fill:var(--fig-neg);stroke:var(--red)" stroke-width="1.6"/>
                    <text class="fa-neg-l" x="${X(4.1)}" y="${Y(-1.4)}" font-size="22" style="fill:var(--red)">− back</text></g>
                <line x1="${X(0)}" y1="${Y(6)}" x2="${X(6)}" y2="${Y(-6)}" class="curve" filter="url(#nb-rough)"/>
                <line class="fa-now" y1="${Y(6.4)}" y2="${Y(-6.4)}" style="stroke:var(--fig-v)" stroke-width="1.6" stroke-dasharray="5 5"/>
                <text x="${X(3)}" y="${Y(0) - 10}" font-size="19" text-anchor="middle" style="fill:var(--pencil)">stops</text>
                <text x="${X(0.3)}" y="${Y(6) - 4}" font-size="20" style="fill:var(--ink)">v = 6 − 2t</text>`, label) + `
                <div class="fig-area-ctl">
                    <label for="fa-range">Drag the time, t = <b class="fa-t">6.0</b> s</label>
                    <input type="range" id="fa-range" class="fa-range" min="0" max="6" step="0.1" value="6">
                    <div class="read"><span>Displacement <b class="fa-disp"></b></span><span>Distance <b class="fa-dist"></b></span></div>
                </div>`;
        }
    };

    function wireAreaFigure(root) {
        const box = $('.figure [data-fig="fig-area"]', root)?.closest('.figure');
        if (!box) return;
        const X = t => 60 + t * 75, Y = v => 150 - v * 20;
        const range = $('.fa-range', box);
        const update = () => {
            const T = +range.value, t1 = Math.min(T, 3);
            $('.fa-pos', box).setAttribute('d', t1 > 0 ? `M${X(0)},${Y(0)} L${X(0)},${Y(6)} L${X(t1)},${Y(6 - 2 * t1)} L${X(t1)},${Y(0)} Z` : '');
            $('.fa-neg', box).setAttribute('d', T > 3 ? `M${X(3)},${Y(0)} L${X(T)},${Y(6 - 2 * T)} L${X(T)},${Y(0)} Z` : '');
            $('.fa-pos-l', box).style.opacity = t1 > 0.8 ? 1 : 0;
            $('.fa-neg-l', box).style.opacity = T > 4 ? 1 : 0;
            const now = $('.fa-now', box); now.setAttribute('x1', X(T)); now.setAttribute('x2', X(T));
            const disp = 6 * T - T * T, dist = T <= 3 ? disp : 9 + (T - 3) * (T - 3);
            $('.fa-t', box).textContent = T.toFixed(1);
            $('.fa-disp', box).textContent = `${disp.toFixed(1)} m`;
            $('.fa-dist', box).textContent = `${dist.toFixed(1)} m`;
        };
        range.addEventListener('input', update);
        update();
    }

    /* ---------- plot specs: model-written figures ----------
       A figure can be a template above or a small JSON plot spec (see note_spec.md).
       Formulas are parsed by a tiny grammar, never eval'd: numbers, x, + - * / ^ ( ),
       sin cos tan exp sqrt abs log, pi.                                            */
    function compileFn(src) {
        const toks = String(src).replace(/\s+/g, '').match(/\d*\.?\d+(?:e[+-]?\d+)?|[a-z]+|[-+*/^()]/gi) || [];
        if (toks.join('') !== String(src).replace(/\s+/g, '')) throw new Error(`bad formula: ${src}`);
        const FN = { sin: Math.sin, cos: Math.cos, tan: Math.tan, exp: Math.exp, sqrt: Math.sqrt, abs: Math.abs, log: Math.log };
        let i = 0;
        const peek = () => toks[i], next = () => toks[i++];
        const expr = () => { let f = term(); while (peek() === '+' || peek() === '-') { const op = next(), a = f, b = term(); f = op === '+' ? x => a(x) + b(x) : x => a(x) - b(x); } return f; };
        const term = () => { let f = unary(); while (peek() === '*' || peek() === '/') { const op = next(), a = f, b = unary(); f = op === '*' ? x => a(x) * b(x) : x => a(x) / b(x); } return f; };
        const unary = () => { if (peek() === '-') { next(); const a = unary(); return x => -a(x); } if (peek() === '+') { next(); return unary(); } return power(); };
        const power = () => { const a = atom(); if (peek() === '^') { next(); const b = unary(); return x => Math.pow(a(x), b(x)); } return a; };
        const atom = () => {
            const t = next();
            if (t === '(') { const f = expr(); if (next() !== ')') throw new Error('missing )'); return f; }
            if (/^[\d.]/.test(t)) { const v = parseFloat(t); return () => v; }
            if (t === 'x' || t === 't') return x => x;
            if (t === 'pi') return () => Math.PI;
            if (FN[t] && peek() === '(') { next(); const f = expr(); if (next() !== ')') throw new Error('missing )'); return x => FN[t](f(x)); }
            throw new Error(`unexpected "${t}"`);
        };
        const f = expr();
        if (i !== toks.length) throw new Error(`unexpected "${toks[i]}"`);
        return f;
    }
    const PLOT_COLOR = { ink: '--ink', v: '--fig-v', a: '--fig-a', amber: '--amber', green: '--green', red: '--red', pos: '--fig-pos', neg: '--fig-neg' };
    function plotSpec(spec, label) {
        const id = spec.id || 'fig-plot';
        const xr = spec.x || { min: 0, max: 1 }, yr = spec.y || { min: 0, max: 1 };
        const L = 64, R = 516, T = 22, B = 262;
        const X = x => L + (x - xr.min) / ((xr.max - xr.min) || 1) * (R - L);
        const Y = y => B - (y - yr.min) / ((yr.max - yr.min) || 1) * (B - T);
        const ax = yr.min <= 0 && yr.max >= 0 ? Y(0) : B;      // time axis where y = 0
        const ay = xr.min <= 0 && xr.max >= 0 ? X(0) : L;
        const col = c => `var(${PLOT_COLOR[c] || '--ink'})`;
        let body = `<g filter="url(#nb-rough)">
            <line class="axis" x1="${ay}" y1="${B + 6}" x2="${ay}" y2="${T - 6}" marker-end="url(#${id}-ink)"/>
            <line class="axis" x1="${L - 6}" y1="${ax}" x2="${R + 16}" y2="${ax}" marker-end="url(#${id}-ink)"/></g>
            <text x="${R + 18}" y="${ax - 8}" font-size="22" text-anchor="end">${esc(xr.label || 'x')}</text>
            <text x="${ay - 10}" y="${T + 4}" font-size="22" text-anchor="end">${esc(yr.label || 'y')}</text>`;
        const items = Array.isArray(spec.items) ? spec.items : [];
        const drawn = items.map(it => {
            try {
                const part = `data-figpart="${esc(id)}:${esc(it.id || '')}"`;
                if (it.type === 'curve' || it.type === 'area') {
                    const f = compileFn(it.fn);
                    const a = it.type === 'area' ? +it.from : xr.min, b = it.type === 'area' ? +it.to : xr.max;
                    const pts = [];
                    for (let k = 0; k <= 80; k++) { const x = a + (b - a) * k / 80, y = f(x); if (isFinite(y) && y >= yr.min - 1e-9 && y <= yr.max + 1e-9) pts.push([X(x), Y(y)]); }
                    if (pts.length < 2) return '';
                    if (it.type === 'area') {
                        return `<g ${part}><path d="${P([[pts[0][0], ax], ...pts, [pts[pts.length - 1][0], ax]])} Z" style="fill:${col(it.color || 'pos')};stroke:none"/></g>`;
                    }
                    const end = pts[pts.length - 1];
                    return `<g ${part}><path class="curve" d="${P(pts)}" style="stroke:${col(it.color)}" filter="url(#nb-rough)"/>
                        ${it.label ? `<text x="${Math.min(end[0] + 6, 548)}" y="${end[1] + 6}" font-size="21" style="fill:${col(it.color)}">${esc(it.label)}</text>` : ''}</g>`;
                }
                if (it.type === 'line') {
                    const [x1, y1] = it.from, [x2, y2] = it.to;
                    return `<g ${part}><line x1="${X(x1)}" y1="${Y(y1)}" x2="${X(x2)}" y2="${Y(y2)}" style="stroke:${col(it.color)}" stroke-width="2.4" ${it.dashed ? 'stroke-dasharray="6 5"' : ''}/>
                        ${it.label ? `<text x="${(X(x1) + X(x2)) / 2}" y="${(Y(y1) + Y(y2)) / 2 - 8}" font-size="20" text-anchor="middle" style="fill:${col(it.color)}">${esc(it.label)}</text>` : ''}</g>`;
                }
                if (it.type === 'point') {
                    const [x, y] = it.at;
                    return `<g ${part}><circle cx="${X(x)}" cy="${Y(y)}" r="5" style="fill:${col(it.color)}"/>
                        ${it.label ? `<text x="${X(x) + 8}" y="${Y(y) - 10}" font-size="20" style="fill:${col(it.color)}">${esc(it.label)}</text>` : ''}</g>`;
                }
                if (it.type === 'text') {
                    const [x, y] = it.at;
                    return `<g ${part}><text x="${X(x)}" y="${Y(y)}" font-size="21" style="fill:${col(it.color)}">${esc(it.text)}</text></g>`;
                }
            } catch (e) { console.warn('[notes] plot item skipped', it, e.message); }
            return '';
        }).join('');
        return svg(id, '0 0 560 290', body + drawn, label);
    }


    /* ==========================================================================
       Parametric families. A model (or a question) passes values; the drawing is
       correct by construction. Every family: validate(params) → [errors],
       render(params, id, label) → svg string. Parts: data-figpart="<id>:<part>".
       ========================================================================== */
    const COLORS = { ink: '--ink', v: '--fig-v', a: '--fig-a', amber: '--amber', green: '--green', red: '--red', pencil: '--pencil', blue: '--fig-v' };
    const cvar = c => `var(${COLORS[c] || '--ink'})`;
    const MK = { ink: 'ink', v: 'v', blue: 'v', a: 'a', red: 'a', amber: 'amber', green: 'green', pencil: 'pencil' };
    const deg = d => d * Math.PI / 180;
    const num = (v, p = 2) => (Math.round(v * 10 ** p) / 10 ** p).toString();
    // "_x" in a label becomes a real subscript (handwriting fonts lack glyphs like ᵧ)
    const richText = s => esc(s).replace(/_(\w+)/g, '<tspan baseline-shift="sub" font-size="72%">$1</tspan>');
    const T = (x, y, s, o = {}) => {
        let anchor = o.anchor;
        // keep labels inside the 560-wide viewBox: flip the anchor near the edges
        if (x > 500 && anchor !== 'end') anchor = 'end';
        if (x < 60 && anchor !== 'start') anchor = 'start';
        return `<text x="${num(Math.max(6, Math.min(554, x)), 1)}" y="${num(Math.max(16, Math.min(314, y)), 1)}" font-size="${o.size || 21}"${anchor ? ` text-anchor="${anchor}"` : ''}${o.rotate != null ? ` transform="rotate(${num(o.rotate, 1)} ${num(x, 1)} ${num(y, 1)})"` : ''} style="fill:${o.color ? cvar(o.color) : 'var(--ink)'}">${richText(s)}</text>`;
    };
    const arrow = (id, x1, y1, x2, y2, color = 'ink', o = {}) =>
        `<line x1="${num(x1, 1)}" y1="${num(y1, 1)}" x2="${num(x2, 1)}" y2="${num(y2, 1)}" style="stroke:${cvar(color)}" stroke-width="${o.width || 2.8}"${o.dashed ? ' stroke-dasharray="7 5"' : ''} stroke-linecap="round" marker-end="url(#${id}-${MK[color] || 'ink'})"/>`;
    // put a label beside the point (x, y), pushed out along direction (dx, dy)
    const labelAt = (x, y, dx, dy, s, color, gap = 16, size = 21) => {
        const L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
        const lx = x + ux * gap, ly = y + uy * gap + 7;
        return T(lx, ly, s, { color, size, anchor: ux > 0.35 ? 'start' : ux < -0.35 ? 'end' : 'middle' });
    };

    // --- tiny schema checker shared by the families -----------------------------
    function checkParams(schema, p) {
        const errs = [];
        Object.entries(schema).forEach(([k, s]) => {
            const v = p[k];
            if (v == null) { if (s.required) errs.push(`${k} is required`); return; }
            if (s.type === 'number' && (typeof v !== 'number' || !isFinite(v))) return errs.push(`${k} must be a number`);
            if (s.type === 'number' && s.min != null && v < s.min) errs.push(`${k} must be ≥ ${s.min}`);
            if (s.type === 'number' && s.max != null && v > s.max) errs.push(`${k} must be ≤ ${s.max}`);
            if (s.type === 'string' && typeof v !== 'string') errs.push(`${k} must be text`);
            if (s.type === 'boolean' && typeof v !== 'boolean') errs.push(`${k} must be true/false`);
            if (s.type === 'array' && !Array.isArray(v)) errs.push(`${k} must be a list`);
            if (s.enum && !s.enum.includes(v)) errs.push(`${k} must be one of ${s.enum.join(', ')}`);
            if (s.type === 'array' && Array.isArray(v) && s.items && s.items.enum) v.forEach(x => { if (!s.items.enum.includes(x)) errs.push(`${k}: "${x}" is not one of ${s.items.enum.join(', ')}`); });
        });
        return errs;
    }

    const FAMILIES = {};

    /* ---- vectors: arrows from the origin or tip-to-tail, with components / resultant */
    FAMILIES.vectors = {
        title: 'Vectors on axes',
        use_when: 'Vector addition (triangle or parallelogram law), resolving a vector into x/y components, relative velocity, displacement on a plane.',
        subjects: ['Physics'],
        params: {
            vectors: { type: 'array', required: true, desc: 'list of {label, magnitude (>0), angle (degrees from +x, anticlockwise), color (ink|v|a|amber|green), from: "origin" | "tip:<label of an earlier vector>"}' },
            show_components: { type: 'boolean', desc: 'dashed x/y components for vectors drawn from the origin' },
            show_resultant: { type: 'boolean', desc: 'draw the resultant from the origin to the final tip (tip-to-tail) or the vector sum (all from origin)' },
            resultant_label: { type: 'string', desc: 'default "R"' },
            parallelogram: { type: 'boolean', desc: 'with exactly two vectors from the origin, draw the dashed parallelogram' },
            show_angles: { type: 'boolean', desc: 'arc and θ value for each vector from the origin' },
            unit: { type: 'string', desc: 'unit shown after magnitudes, e.g. "N" or "m/s"' }
        },
        parts: 'v-<label> for each vector, resultant, components, parallelogram',
        example: { vectors: [{ label: 'A', magnitude: 4, angle: 0, color: 'v' }, { label: 'B', magnitude: 3, angle: 60, color: 'a' }], show_resultant: true, parallelogram: true, show_angles: true },
        validate(p) {
            const errs = checkParams(this.params, p);
            (p.vectors || []).forEach((v, i) => {
                if (!v || typeof v !== 'object') return errs.push(`vectors[${i}] must be an object`);
                if (!v.label) errs.push(`vectors[${i}].label is required`);
                if (!(v.magnitude > 0)) errs.push(`vectors[${i}].magnitude must be > 0`);
                if (typeof v.angle !== 'number') errs.push(`vectors[${i}].angle must be a number (degrees)`);
                if (v.from && v.from !== 'origin' && !/^tip:/.test(v.from)) errs.push(`vectors[${i}].from must be "origin" or "tip:<label>"`);
                if (v.from && /^tip:/.test(v.from) && !(p.vectors || []).slice(0, i).some(w => w.label === v.from.slice(4))) errs.push(`vectors[${i}].from refers to an unknown earlier vector`);
            });
            if (!(p.vectors || []).length) errs.push('vectors must have at least one vector');
            if ((p.vectors || []).length > 6) errs.push('at most 6 vectors');
            return errs;
        },
        render(p, id, label) {
            const vs = [], tips = {};
            p.vectors.forEach(v => {
                const s = v.from && v.from.startsWith('tip:') ? tips[v.from.slice(4)] : [0, 0];
                const e = [s[0] + v.magnitude * Math.cos(deg(v.angle)), s[1] + v.magnitude * Math.sin(deg(v.angle))];
                tips[v.label] = e;
                vs.push({ v, s, e });
            });
            const chained = vs.some(x => x.s[0] !== 0 || x.s[1] !== 0);
            const R = chained ? vs[vs.length - 1].e : vs.reduce((a, x) => [a[0] + x.e[0], a[1] + x.e[1]], [0, 0]);
            const pts = [[0, 0], ...vs.map(x => x.e), ...(p.show_resultant ? [R] : [])];
            const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]);
            const minX = Math.min(0, ...xs), maxX = Math.max(0, ...xs), minY = Math.min(0, ...ys), maxY = Math.max(0, ...ys);
            const W = 440, H = 230, s = Math.min(W / ((maxX - minX) || 1), H / ((maxY - minY) || 1));
            const ox = 60 + (W - (maxX - minX) * s) / 2 - minX * s, oy = 30 + (H - (maxY - minY) * s) / 2 + maxY * s;
            const X = x => ox + x * s, Y = y => oy - y * s;
            const unit = p.unit ? ` ${p.unit}` : '';
            let body = `<g filter="url(#nb-rough)" style="stroke:var(--pencil)" stroke-width="1.4">
                <line x1="${num(Math.max(20, X(minX) - 30), 1)}" y1="${num(Y(0), 1)}" x2="${num(Math.min(540, X(maxX) + 30), 1)}" y2="${num(Y(0), 1)}" marker-end="url(#${id}-pencil)"/>
                <line x1="${num(X(0), 1)}" y1="${num(Math.min(300, Y(minY) + 30), 1)}" x2="${num(X(0), 1)}" y2="${num(Math.max(12, Y(maxY) - 20), 1)}" marker-end="url(#${id}-pencil)"/></g>
                ${T(Math.min(546, X(maxX) + 34), Y(0) + 6, 'x', { color: 'pencil', size: 19 })}${T(X(0) + 8, Math.max(20, Y(maxY) - 16), 'y', { color: 'pencil', size: 19 })}`;
            if (p.parallelogram && vs.length === 2 && !chained) {
                const [a, b] = vs;
                body += `<g data-figpart="${id}:parallelogram" style="stroke:var(--pencil)" stroke-width="1.6" stroke-dasharray="6 5">
                    <line x1="${num(X(a.e[0]), 1)}" y1="${num(Y(a.e[1]), 1)}" x2="${num(X(R[0]), 1)}" y2="${num(Y(R[1]), 1)}"/>
                    <line x1="${num(X(b.e[0]), 1)}" y1="${num(Y(b.e[1]), 1)}" x2="${num(X(R[0]), 1)}" y2="${num(Y(R[1]), 1)}"/></g>`;
            }
            if (p.show_components) {
                body += `<g data-figpart="${id}:components">` + vs.filter(x => x.s[0] === 0 && x.s[1] === 0).map(({ v, e }) => {
                    const col = v.color || 'ink';
                    const cx = v.magnitude * Math.cos(deg(v.angle)), cy = v.magnitude * Math.sin(deg(v.angle));
                    return `<line x1="${num(X(e[0]), 1)}" y1="${num(Y(e[1]), 1)}" x2="${num(X(e[0]), 1)}" y2="${num(Y(0), 1)}" style="stroke:${cvar(col)}" stroke-width="1.5" stroke-dasharray="5 4"/>
                        <line x1="${num(X(e[0]), 1)}" y1="${num(Y(e[1]), 1)}" x2="${num(X(0), 1)}" y2="${num(Y(e[1]), 1)}" style="stroke:${cvar(col)}" stroke-width="1.5" stroke-dasharray="5 4"/>
                        ${T(X(e[0] / 2), Y(0) + (cy >= 0 ? 22 : -10), `${v.label}_x = ${num(cx)}${unit}`, { color: col, size: 17, anchor: 'middle' })}
                        ${T(X(0) + (cx >= 0 ? -8 : 8), Y(e[1] / 2) + 5, `${v.label}_y = ${num(cy)}${unit}`, { color: col, size: 17, anchor: cx >= 0 ? 'end' : 'start' })}`;
                }).join('') + '</g>';
            }
            vs.forEach(({ v, s: a, e }) => {
                const col = v.color || 'ink';
                const mx = (X(a[0]) + X(e[0])) / 2, my = (Y(a[1]) + Y(e[1])) / 2;
                const nx = -(Y(e[1]) - Y(a[1])), ny = X(e[0]) - X(a[0]);          // normal (screen coords)
                const side = (nx * (mx - X(R[0] / 2)) + ny * (my - Y(R[1] / 2))) >= 0 ? 1 : -1;
                body += `<g data-figpart="${id}:v-${esc(v.label)}" filter="url(#nb-rough)">${arrow(id, X(a[0]), Y(a[1]), X(e[0]), Y(e[1]), col)}</g>
                    <g data-figpart="${id}:v-${esc(v.label)}">${labelAt(mx, my, side * nx, side * ny, `${v.label}${p.unit || p.show_magnitudes ? ` = ${num(v.magnitude)}${unit}` : ''}`, col, 14)}</g>`;
                if (p.show_angles && a[0] === 0 && a[1] === 0 && Math.abs(v.angle % 360) > 0.5) {
                    const r = 30, end = deg(v.angle);
                    const large = Math.abs(v.angle) > 180 ? 1 : 0, sweep = v.angle > 0 ? 0 : 1;
                    body += `<g data-figpart="${id}:v-${esc(v.label)}"><path d="M${num(X(0) + r, 1)},${num(Y(0), 1)} A${r},${r} 0 ${large} ${sweep} ${num(X(0) + r * Math.cos(end), 1)},${num(Y(0) - r * Math.sin(end), 1)}" style="stroke:${cvar(col)};fill:none" stroke-width="1.6"/>
                        ${T(X(0) + (r + 14) * Math.cos(end / 2), Y(0) - (r + 14) * Math.sin(end / 2) + 6, `${num(v.angle, 1)}°`, { color: col, size: 16, anchor: 'middle' })}</g>`;
                }
            });
            if (p.show_resultant) {
                const mag = Math.hypot(R[0], R[1]), ang = Math.atan2(R[1], R[0]) * 180 / Math.PI;
                body += `<g data-figpart="${id}:resultant"><g filter="url(#nb-rough)">${arrow(id, X(0), Y(0), X(R[0]), Y(R[1]), 'green', { width: 3.2 })}</g>
                    ${labelAt(X(R[0]), Y(R[1]), X(R[0]) > 380 ? -1 : 1, R[1] >= 0 ? -1 : 1, `${p.resultant_label || 'R'} = ${num(mag)}${unit}, ${num(ang, 1)}°`, 'green', 10, 19)}</g>`;
            }
            return svg(id, '0 0 560 320', body, label);
        }
    };

    /* ---- triangle: solve from SSS / SAS / ASA and draw with sides, angles, right-angle mark */
    FAMILIES.triangle = {
        title: 'Triangle (solved from given sides/angles)',
        use_when: 'Geometry and trigonometry, triangle law of vectors, resolving forces into a triangle, ray geometry. Give ONE set: {a,b,c} or {b,c,A} or {a,B,C}.',
        subjects: ['Physics', 'Mathematics'],
        params: {
            a: { type: 'number', min: 0.01, desc: 'side BC (opposite A)' }, b: { type: 'number', min: 0.01, desc: 'side CA (opposite B)' },
            c: { type: 'number', min: 0.01, desc: 'side AB (opposite C)' },
            A: { type: 'number', min: 0.5, max: 179, desc: 'angle at A in degrees' }, B: { type: 'number', min: 0.5, max: 179, desc: 'angle at B' },
            C: { type: 'number', min: 0.5, max: 179, desc: 'angle at C' },
            names: { type: 'object', desc: 'vertex names, e.g. {"A":"P","B":"Q","C":"R"}' },
            side_labels: { type: 'object', desc: 'override side text, e.g. {"a":"x"}; default is the length' },
            unit: { type: 'string', desc: 'e.g. "cm"' },
            show: { type: 'array', items: { enum: ['sides', 'angles'] }, desc: 'default ["sides","angles"]' }
        },
        parts: 'side-a, side-b, side-c, angle-A, angle-B, angle-C',
        example: { a: 5, b: 4, c: 3, unit: 'cm', show: ['sides', 'angles'] },
        solve(p) {
            let { a, b, c, A, B, C } = p;
            const has = k => typeof p[k] === 'number';
            const acos = x => Math.acos(Math.max(-1, Math.min(1, x))) * 180 / Math.PI;
            if (has('a') && has('b') && has('c')) {
                A = acos((b * b + c * c - a * a) / (2 * b * c)); B = acos((a * a + c * c - b * b) / (2 * a * c)); C = 180 - A - B;
            } else if (has('b') && has('c') && has('A')) {
                a = Math.sqrt(b * b + c * c - 2 * b * c * Math.cos(deg(A))); B = acos((a * a + c * c - b * b) / (2 * a * c)); C = 180 - A - B;
            } else if (has('a') && has('B') && has('C')) {
                A = 180 - B - C; b = a * Math.sin(deg(B)) / Math.sin(deg(A)); c = a * Math.sin(deg(C)) / Math.sin(deg(A));
            } else return null;
            return { a, b, c, A, B, C };
        },
        validate(p) {
            const errs = checkParams(this.params, p);
            const has = k => typeof p[k] === 'number';
            const sets = [has('a') && has('b') && has('c'), has('b') && has('c') && has('A'), has('a') && has('B') && has('C')];
            if (!sets.some(Boolean)) errs.push('give {a,b,c} or {b,c,A} or {a,B,C}');
            if (sets[0] && !(p.a < p.b + p.c && p.b < p.a + p.c && p.c < p.a + p.b)) errs.push('these sides cannot form a triangle (each side must be less than the sum of the other two)');
            if (sets[2] && p.B + p.C >= 180) errs.push('B + C must be less than 180°');
            return errs;
        },
        render(p, id, label) {
            const t = this.solve(p);
            const n = Object.assign({ A: 'A', B: 'B', C: 'C' }, p.names || {});
            const show = p.show || ['sides', 'angles'];
            const u = p.unit ? ` ${p.unit}` : '';
            // B at origin, C on +x, A above
            const P0 = { B: [0, 0], C: [t.a, 0], A: [t.c * Math.cos(deg(t.B)), t.c * Math.sin(deg(t.B))] };
            const xs = Object.values(P0).map(q => q[0]), ys = Object.values(P0).map(q => q[1]);
            const minX = Math.min(...xs), maxX = Math.max(...xs), maxY = Math.max(...ys);
            const s = Math.min(400 / ((maxX - minX) || 1), 220 / (maxY || 1));
            const ox = 80 + (400 - (maxX - minX) * s) / 2 - minX * s, oy = 275;
            const V = k => [ox + P0[k][0] * s, oy - P0[k][1] * s];
            const [A, B, C] = ['A', 'B', 'C'].map(V);
            const cen = [(A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3];
            const sideTxt = k => (p.side_labels && p.side_labels[k]) || `${num(t[k])}${u}`;
            const side = (k, P, Q) => {
                const m = [(P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2];
                return `<g data-figpart="${id}:side-${k}"><line x1="${num(P[0], 1)}" y1="${num(P[1], 1)}" x2="${num(Q[0], 1)}" y2="${num(Q[1], 1)}" class="curve" filter="url(#nb-rough)"/>
                    ${show.includes('sides') ? labelAt(m[0], m[1], m[0] - cen[0], m[1] - cen[1], sideTxt(k), 'v', 12, 19) : ''}</g>`;
            };
            const ang = (k, P, Q, R) => {                       // angle at P between PQ and PR
                const a1 = Math.atan2(Q[1] - P[1], Q[0] - P[0]), a2 = Math.atan2(R[1] - P[1], R[0] - P[0]);
                const val = t[k];
                const r = 26;
                let d = a2 - a1; while (d <= -Math.PI) d += 2 * Math.PI; while (d > Math.PI) d -= 2 * Math.PI;
                const mid = a1 + d / 2;
                const mark = Math.abs(val - 90) < 0.05
                    ? `<path d="M${num(P[0] + 16 * Math.cos(a1), 1)},${num(P[1] + 16 * Math.sin(a1), 1)} L${num(P[0] + 16 * Math.cos(a1) + 16 * Math.cos(a2), 1)},${num(P[1] + 16 * Math.sin(a1) + 16 * Math.sin(a2), 1)} L${num(P[0] + 16 * Math.cos(a2), 1)},${num(P[1] + 16 * Math.sin(a2), 1)}" style="stroke:var(--amber);fill:none" stroke-width="1.6"/>`
                    : `<path d="M${num(P[0] + r * Math.cos(a1), 1)},${num(P[1] + r * Math.sin(a1), 1)} A${r},${r} 0 0 ${d > 0 ? 1 : 0} ${num(P[0] + r * Math.cos(a2), 1)},${num(P[1] + r * Math.sin(a2), 1)}" style="stroke:var(--amber);fill:none" stroke-width="1.6"/>`;
                return `<g data-figpart="${id}:angle-${k}">${mark}${show.includes('angles') ? T(P[0] + (r + 20) * Math.cos(mid), P[1] + (r + 20) * Math.sin(mid) + 6, `${num(val, 1)}°`, { color: 'amber', size: 17, anchor: 'middle' }) : ''}</g>`;
            };
            const vname = (k, P) => labelAt(P[0], P[1], P[0] - cen[0], P[1] - cen[1], n[k], 'ink', 12, 22);
            const body = side('a', B, C) + side('b', C, A) + side('c', A, B) + ang('A', A, B, C) + ang('B', B, C, A) + ang('C', C, A, B)
                + vname('A', A) + vname('B', B) + vname('C', C);
            return svg(id, '0 0 560 320', body, label);
        }
    };

    /* ---- incline: block on an inclined plane, free-body forces always physically correct */
    FAMILIES.incline = {
        title: 'Block on an inclined plane (free-body diagram)',
        use_when: 'Forces on an incline: weight and its components, normal reaction, friction, an applied push/pull along the plane.',
        subjects: ['Physics'],
        params: {
            angle: { type: 'number', required: true, min: 5, max: 70, desc: 'incline angle θ in degrees' },
            forces: { type: 'array', items: { enum: ['weight', 'normal', 'friction', 'components', 'applied'] }, desc: 'default ["weight","normal","friction"]' },
            friction: { type: 'string', enum: ['up', 'down'], desc: 'friction direction along the slope (default "up": the block tends to slide down)' },
            applied: { type: 'string', enum: ['up', 'down'], desc: 'direction of the applied force along the slope' },
            labels: { type: 'object', desc: 'override text, e.g. {"weight":"W","applied":"F"}' },
            angle_label: { type: 'string', desc: 'default "θ"; use e.g. "30°"' }
        },
        parts: 'weight, normal, friction, components, applied, angle',
        example: { angle: 30, forces: ['weight', 'normal', 'friction', 'components'], friction: 'up' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const th = deg(p.angle), f = p.forces || ['weight', 'normal', 'friction'];
            const Lb = Object.assign({ weight: 'mg', normal: 'N', friction: 'f', applied: 'F', sin: 'mg sin θ', cos: 'mg cos θ' }, p.labels || {});
            const aL = p.angle_label || 'θ';
            const x0 = 50, y0 = 290, len = 470;
            const top = [x0 + len * Math.cos(th), y0 - len * Math.sin(th)];
            const up = [Math.cos(th), -Math.sin(th)];               // unit vector up the slope (screen)
            const nrm = [-Math.sin(th), -Math.cos(th)];             // outward normal (screen)
            const t = 0.52, base = [x0 + len * t * Math.cos(th), y0 - len * t * Math.sin(th)];
            const bw = 86, bh = 52;
            const c = [base[0] + nrm[0] * bh / 2, base[1] + nrm[1] * bh / 2];   // block centre
            const corner = (su, sn) => [c[0] + up[0] * su * bw / 2 + nrm[0] * sn * bh / 2, c[1] + up[1] * su * bw / 2 + nrm[1] * sn * bh / 2];
            const blk = [corner(-1, -1), corner(1, -1), corner(1, 1), corner(-1, 1)].map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' ');
            const L = 92;
            const end = (dir, k = 1) => [c[0] + dir[0] * L * k, c[1] + dir[1] * L * k];
            let body = `<g filter="url(#nb-rough)" style="stroke:var(--ink);fill:none" stroke-width="2.4">
                <line x1="${x0 - 20}" y1="${y0}" x2="${num(top[0] + 10, 1)}" y2="${y0}"/>
                <line x1="${x0}" y1="${y0}" x2="${num(top[0], 1)}" y2="${num(top[1], 1)}"/>
                <line x1="${num(top[0], 1)}" y1="${num(top[1], 1)}" x2="${num(top[0], 1)}" y2="${y0}" style="stroke:var(--pencil)" stroke-width="1.4" stroke-dasharray="4 5"/></g>
                <polygon points="${blk}" filter="url(#nb-rough)" style="stroke:var(--ink);fill:var(--sticky)" stroke-width="2.4"/>
                <circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="3.5" style="fill:var(--ink)"/>
                <g data-figpart="${id}:angle"><path d="M${x0 + 58},${y0} A58,58 0 0 0 ${num(x0 + 58 * Math.cos(th), 1)},${num(y0 - 58 * Math.sin(th), 1)}" style="stroke:var(--amber);fill:none" stroke-width="1.8"/>
                ${T(x0 + 74 * Math.cos(th / 2), y0 - 74 * Math.sin(th / 2) + 7, aL, { color: 'amber', size: 21, anchor: 'middle' })}</g>`;
            if (f.includes('weight')) {
                const e = end([0, 1], 1.15);
                body += `<g data-figpart="${id}:weight"><g filter="url(#nb-rough)">${arrow(id, c[0], c[1], e[0], e[1], 'a')}</g>${labelAt(e[0], e[1], 0.2, 1, Lb.weight, 'a', 10)}</g>`;
            }
            if (f.includes('components')) {
                // drawn lengths keep the true ratio sinθ : cosθ but never hide under the block
                const w = L * 1.15, k = Math.max(1, 70 / (w * Math.sin(th)));
                const es = [c[0] - up[0] * w * Math.sin(th) * k, c[1] - up[1] * w * Math.sin(th) * k], ec = [c[0] - nrm[0] * w * Math.cos(th) * k, c[1] - nrm[1] * w * Math.cos(th) * k];
                const r = 30, wa = Math.PI / 2, na = Math.atan2(-nrm[1], -nrm[0]);  // angle θ between mg (down) and the inward normal
                body += `<g data-figpart="${id}:components">${arrow(id, c[0], c[1], es[0], es[1], 'v', { dashed: true, width: 2.2 })}${arrow(id, c[0], c[1], ec[0], ec[1], 'v', { dashed: true, width: 2.2 })}
                    ${labelAt(es[0], es[1], -up[0] - nrm[0] * 1.2, -up[1] - nrm[1] * 1.2, Lb.sin, 'v', 12, 18)}${labelAt(ec[0], ec[1], up[0] * 0.9 - nrm[0], up[1] * 0.9 - nrm[1], Lb.cos, 'v', 12, 18)}
                    <path d="M${num(c[0] + r * Math.cos(na), 1)},${num(c[1] + r * Math.sin(na), 1)} A${r},${r} 0 0 1 ${num(c[0] + r * Math.cos(wa), 1)},${num(c[1] + r * Math.sin(wa), 1)}" style="stroke:var(--amber);fill:none" stroke-width="1.5"/>
                    ${T(c[0] + (r + 12) * Math.cos((na + wa) / 2), c[1] + (r + 12) * Math.sin((na + wa) / 2) + 6, aL, { color: 'amber', size: 17, anchor: 'middle' })}</g>`;
            }
            if (f.includes('normal')) {
                const e = end(nrm, 1.0);
                body += `<g data-figpart="${id}:normal"><g filter="url(#nb-rough)">${arrow(id, c[0], c[1], e[0], e[1], 'green')}</g>${labelAt(e[0], e[1], nrm[0], nrm[1], Lb.normal, 'green', 10)}</g>`;
            }
            const along = (dir, name, col) => {
                const d = dir === 'up' ? up : [-up[0], -up[1]];
                // friction acts at the contact surface; an applied push/pull at the block's centre line
                const lift = name === 'friction' ? 5 : bh / 2;
                const s0 = [base[0] + d[0] * bw / 2 + nrm[0] * lift, base[1] + d[1] * bw / 2 + nrm[1] * lift], e = [s0[0] + d[0] * L * 0.8, s0[1] + d[1] * L * 0.8];
                return `<g data-figpart="${id}:${name}"><g filter="url(#nb-rough)">${arrow(id, s0[0], s0[1], e[0], e[1], col)}</g>${labelAt(e[0], e[1], d[0] + nrm[0] * 0.8, d[1] + nrm[1] * 0.8, Lb[name], col, 10)}</g>`;
            };
            if (f.includes('friction')) body += along(p.friction || 'up', 'friction', 'amber');
            if (f.includes('applied')) body += along(p.applied || 'up', 'applied', 'ink');
            return svg(id, '0 0 560 320', body, label);
        }
    };

    /* ---- cycle: a process wheel (cell cycle, Krebs cycle, water/nitrogen cycle …) */
    FAMILIES.cycle = {
        title: 'Cycle wheel',
        use_when: 'Any repeating sequence of stages: cell cycle, Krebs cycle, Calvin cycle, water/carbon/nitrogen cycle, menstrual cycle, a thermodynamic cycle in words.',
        subjects: ['Biology', 'Chemistry', 'Physics'],
        params: {
            stages: { type: 'array', required: true, desc: 'in order: {id, label, sub (optional short line), weight (relative arc size, default 1), color (v|a|amber|green|ink)}' },
            clockwise: { type: 'boolean', desc: 'default true' },
            center: { type: 'string', desc: 'text in the middle, e.g. "Cell cycle"' },
            group: { type: 'object', desc: '{label, stages: [ids]}: an outer bracket arc, e.g. Interphase over G1, S, G2' },
            branch: { type: 'object', desc: '{from: stage id, id, label, sub, back: true if it can return}: an exit branch such as G0' }
        },
        parts: 'each stage id, the branch id, group',
        example: { stages: [{ id: 'g1', label: 'G₁ phase', weight: 4 }, { id: 's', label: 'S phase', sub: 'DNA synthesis', weight: 4 }, { id: 'g2', label: 'G₂ phase', weight: 3 }, { id: 'm', label: 'M phase', sub: 'mitosis + cytokinesis', weight: 1, color: 'a' }], center: 'Cell cycle', group: { label: 'Interphase', stages: ['g1', 's', 'g2'] }, branch: { from: 'g1', id: 'g0', label: 'G₀', sub: 'quiescent stage', back: true } },
        validate(p) {
            const errs = checkParams(this.params, p);
            const st = p.stages || [];
            if (st.length < 2 || st.length > 10) errs.push('stages must have 2–10 items');
            st.forEach((s, i) => { if (!s || !s.id || !s.label) errs.push(`stages[${i}] needs id and label`); });
            if (p.branch && !st.some(s => s.id === p.branch.from)) errs.push('branch.from must be a stage id');
            if (p.group && (p.group.stages || []).some(g => !st.some(s => s.id === g))) errs.push('group.stages must be stage ids');
            return errs;
        },
        render(p, id, label) {
            const cx = 235, cy = 162, r = 88, cw = p.clockwise !== false;
            const st = p.stages, tot = st.reduce((a, s) => a + (s.weight || 1), 0);
            const palette = ['v', 'green', 'amber', 'a', 'ink'];
            let a0 = -Math.PI / 2, body = '';
            const pt = (ang, rad) => [cx + rad * Math.cos(ang), cy + rad * Math.sin(ang)];
            const spans = {};
            st.forEach((s, i) => {
                const span = 2 * Math.PI * (s.weight || 1) / tot, gap = 0.05;
                const a1 = cw ? a0 + gap / 2 : a0 - gap / 2, a2 = cw ? a0 + span - gap / 2 : a0 - span + gap / 2;
                spans[s.id] = [a1, a2];
                const col = s.color || palette[i % palette.length];
                const [x1, y1] = pt(a1, r), [x2, y2] = pt(a2, r);
                const large = span - gap > Math.PI ? 1 : 0;
                const mid = (a1 + a2) / 2, [lx, ly0] = pt(mid, r + 28);
                const anchor = Math.cos(mid) > 0.3 ? 'start' : Math.cos(mid) < -0.3 ? 'end' : 'middle';
                const topish = Math.sin(mid) < -0.6, bottomish = Math.sin(mid) > 0.6;
                const ly = ly0 + (bottomish ? 12 : 0), subY = topish ? ly - 22 : ly + 20;
                body += `<g data-figpart="${id}:${esc(s.id)}"><path d="M${num(x1, 1)},${num(y1, 1)} A${r},${r} 0 ${large} ${cw ? 1 : 0} ${num(x2, 1)},${num(y2, 1)}" style="stroke:${cvar(col)};fill:none" stroke-width="13" stroke-linecap="butt" filter="url(#nb-rough)" marker-end="url(#${id}-head-${MK[col] || 'ink'})"/>
                    ${T(lx, ly, s.label, { anchor, size: 21, color: col === 'ink' ? null : col })}
                    ${s.sub ? T(lx, subY, s.sub, { anchor, size: 16, color: 'pencil' }) : ''}</g>`;
                a0 += cw ? span : -span;
            });
            if (p.center) body += T(cx, cy + 7, p.center, { anchor: 'middle', size: 24 });
            if (p.group && p.group.stages && p.group.stages.length) {
                const ids = p.group.stages, first = spans[ids[0]], last = spans[ids[ids.length - 1]];
                const g1 = first[0], g2 = last[1], rr = r - 24, [x1, y1] = pt(g1, rr), [x2, y2] = pt(g2, rr);
                const large = Math.abs(g2 - g1) > Math.PI ? 1 : 0, mid = (g1 + g2) / 2, [lx, ly] = pt(mid, rr - 22);
                body += `<g data-figpart="${id}:group"><path d="M${num(x1, 1)},${num(y1, 1)} A${rr},${rr} 0 ${large} ${cw ? 1 : 0} ${num(x2, 1)},${num(y2, 1)}" style="stroke:var(--pencil);fill:none" stroke-width="1.6" stroke-dasharray="5 5"/>
                    ${T(lx, ly + 6, p.group.label, { anchor: 'middle', size: 17, color: 'pencil' })}</g>`;
            }
            if (p.branch) {
                const [a1, a2] = spans[p.branch.from], mid = (a1 + a2) / 2;
                const [sx, sy] = pt(mid, r + 8);
                const bx = 470, by = Math.max(40, Math.min(290, sy + 40));
                body += `<g data-figpart="${id}:${esc(p.branch.id || 'branch')}"><path d="M${num(sx, 1)},${num(sy, 1)} C${num(sx + 60, 1)},${num(sy, 1)} ${bx - 90},${num(by, 1)} ${bx - 48},${num(by, 1)}" style="stroke:var(--pencil);fill:none" stroke-width="1.8" stroke-dasharray="6 5" marker-end="url(#${id}-pencil)"/>
                    ${p.branch.back ? `<path d="M${bx - 48},${num(by + 14, 1)} C${bx - 100},${num(by + 30, 1)} ${num(sx + 40, 1)},${num(sy + 30, 1)} ${num(sx + 6, 1)},${num(sy + 14, 1)}" style="stroke:var(--pencil);fill:none" stroke-width="1.4" stroke-dasharray="3 5" marker-end="url(#${id}-pencil)"/>` : ''}
                    <ellipse cx="${bx}" cy="${num(by, 1)}" rx="44" ry="24" filter="url(#nb-rough)" style="stroke:var(--ink);fill:var(--sticky)" stroke-width="2"/>
                    ${T(bx, by + 7, p.branch.label, { anchor: 'middle', size: 21 })}${p.branch.sub ? T(bx, by + 44, p.branch.sub, { anchor: 'middle', size: 16, color: 'pencil' }) : ''}</g>`;
            }
            return svg(id, '0 0 560 320', body, label);
        }
    };

    /* ---- line_motion: positions on a straight line (x-axis) and movements between them */
    FAMILIES.line_motion = {
        title: 'Motion along a straight line (positions and displacements on the x-axis)',
        use_when: 'Position, path length vs displacement, choosing an origin and positive direction, a trip out and back, relative positions of two bodies on a line.',
        subjects: ['Physics'],
        params: {
            points: { type: 'array', required: true, desc: 'marked positions: {label, x (number), note (optional short text below)}; the origin O at x = 0 is drawn automatically' },
            moves: { type: 'array', desc: 'arrows between positions, drawn in order: {from (x), to (x), label (e.g. "displacement +360 m"), color (v|a|green|amber|ink)}' },
            unit: { type: 'string', desc: 'unit for the scale, e.g. "m"' },
            origin_label: { type: 'string', desc: 'default "O"' }
        },
        parts: 'p-<point label>, m-<index of move, from 1>',
        example: { points: [{ label: 'P', x: 360 }, { label: 'Q', x: 240 }], moves: [{ from: 0, to: 360, label: 'O → P: +360 m', color: 'v' }, { from: 360, to: 240, label: 'P → Q: −120 m', color: 'a' }], unit: 'm' },
        validate(p) {
            const errs = checkParams(this.params, p);
            (p.points || []).forEach((q, i) => { if (!q || !q.label || typeof q.x !== 'number') errs.push(`points[${i}] needs label and numeric x`); });
            (p.moves || []).forEach((m, i) => { if (!m || typeof m.from !== 'number' || typeof m.to !== 'number') errs.push(`moves[${i}] needs numeric from and to`); });
            if ((p.moves || []).length > 6) errs.push('at most 6 moves');
            return errs;
        },
        render(p, id, label) {
            const xs = [0, ...(p.points || []).map(q => q.x), ...(p.moves || []).flatMap(m => [m.from, m.to])];
            let lo = Math.min(...xs), hi = Math.max(...xs);
            const pad = (hi - lo || 1) * 0.1; lo -= pad; hi += pad;
            const X = x => 40 + (x - lo) / (hi - lo) * 480, ay = 250;
            const u = p.unit ? ` ${p.unit}` : '';
            let body = `<g filter="url(#nb-rough)"><line class="axis" x1="24" y1="${ay}" x2="540" y2="${ay}" marker-end="url(#${id}-ink)"/></g>
                ${T(546, ay - 8, 'x', { size: 20, anchor: 'end' })}
                <line x1="${num(X(0), 1)}" y1="${ay - 8}" x2="${num(X(0), 1)}" y2="${ay + 8}" style="stroke:var(--ink)" stroke-width="2"/>
                ${T(X(0), ay + 28, p.origin_label || 'O', { anchor: 'middle', size: 21 })}${T(X(0), ay + 46, `0${u}`, { anchor: 'middle', size: 15, color: 'pencil' })}`;
            (p.points || []).forEach(q => {
                body += `<g data-figpart="${id}:p-${esc(q.label)}"><circle cx="${num(X(q.x), 1)}" cy="${ay}" r="5" style="fill:var(--ink)"/>
                    ${T(X(q.x), ay + 28, q.label, { anchor: 'middle', size: 21 })}${T(X(q.x), ay + 46, `${num(q.x)}${u}`, { anchor: 'middle', size: 15, color: 'pencil' })}
                    ${q.note ? T(X(q.x), ay + 64, q.note, { anchor: 'middle', size: 15, color: 'pencil' }) : ''}</g>`;
            });
            (p.moves || []).forEach((m, i) => {
                const y = ay - 40 - i * 36, col = m.color || (m.to >= m.from ? 'v' : 'a');
                body += `<g data-figpart="${id}:m-${i + 1}">
                    <line x1="${num(X(m.from), 1)}" y1="${ay}" x2="${num(X(m.from), 1)}" y2="${y}" style="stroke:var(--pencil)" stroke-width="1.2" stroke-dasharray="3 4"/>
                    <line x1="${num(X(m.to), 1)}" y1="${ay}" x2="${num(X(m.to), 1)}" y2="${y}" style="stroke:var(--pencil)" stroke-width="1.2" stroke-dasharray="3 4"/>
                    <g filter="url(#nb-rough)">${arrow(id, X(m.from), y, X(m.to), y, col)}</g>
                    ${m.label ? T((X(m.from) + X(m.to)) / 2, y - 8, m.label, { anchor: 'middle', size: 18, color: col }) : ''}</g>`;
            });
            return svg(id, '0 0 560 320', body, label);
        }
    };

    /* ---- graph: the plot format (formulas, lines, areas, points) */
    FAMILIES.graph = {
        title: 'Graph of functions (x–t, v–t, a–t, any y = f(x))',
        use_when: 'Any graph: motion graphs, areas under curves, chords and tangents, straight-line relations, sketching y = f(x).',
        subjects: ['Physics', 'Chemistry', 'Mathematics'],
        params: {
            x: { type: 'object', required: true, desc: '{label, min, max}' }, y: { type: 'object', required: true, desc: '{label, min, max}' },
            items: { type: 'array', required: true, desc: 'curve {id, fn: formula in x, color, label} | area {id, fn, from, to, color: pos|neg} | line {id, from:[x,y], to:[x,y], color, dashed, label} | point {id, at:[x,y], label} | text {id, at:[x,y], text}' }
        },
        parts: 'the id of each item',
        example: { x: { label: 't', min: 0, max: 6 }, y: { label: 'v', min: -6, max: 6 }, items: [{ id: 'line', type: 'curve', fn: '6 - 2*x', label: 'v = 6 − 2t' }, { id: 'pos', type: 'area', fn: '6 - 2*x', from: 0, to: 3, color: 'pos' }, { id: 'neg', type: 'area', fn: '6 - 2*x', from: 3, to: 6, color: 'neg' }] },
        validate(p) {
            const errs = checkParams(this.params, p);
            ['x', 'y'].forEach(k => { const r = p[k] || {}; if (!(typeof r.min === 'number' && typeof r.max === 'number' && r.max > r.min)) errs.push(`${k} needs numeric min < max`); });
            (p.items || []).forEach((it, i) => {
                if (!['curve', 'area', 'line', 'point', 'text'].includes(it.type)) errs.push(`items[${i}].type "${it.type}" is unknown`);
                if ((it.type === 'curve' || it.type === 'area') && it.fn) { try { compileFn(it.fn); } catch (e) { errs.push(`items[${i}].fn: ${e.message}`); } }
                if (it.type === 'area' && !(typeof it.from === 'number' && typeof it.to === 'number')) errs.push(`items[${i}] area needs numeric from/to`);
            });
            return errs;
        },
        render(p, id, label) { return plotSpec(Object.assign({}, p, { id }), label); }
    };

    /* the hand-tuned templates from the first notes, as zero-parameter tools */
    const TEMPLATE_INFO = {
        'fig-vt-slope': ['v–t curve with chord (average a) and tangent (instantaneous a)', 'chord, tangent'],
        'fig-signs': ['4 panels: velocity and acceleration arrows, same vs opposite direction', 'same, opp'],
        'fig-vt-shapes': ['constant acceleration: sloping v–t line next to a flat a–t line', 'vt, at'],
        'fig-xt-curves': ['three x–t graphs: curving up, straight, curving down', 'up, straight, down'],
        'fig-area': ['interactive v = 6 − 2t graph with a time slider; green area above, red below', 'pos, neg']
    };
    Object.entries(TEMPLATE_INFO).forEach(([name, [desc, parts]]) => {
        FAMILIES[name] = {
            title: desc, use_when: desc, subjects: ['Physics'], params: {}, parts, example: {}, fixed_id: true,
            validate() { return []; },
            render(p, id, label) { return FIG[name](label); }
        };
    });

    /* ==========================================================================
       Public API
       ========================================================================== */
    function validate(tool, params) {
        const fam = FAMILIES[tool];
        if (!fam) return [`unknown figure tool "${tool}"`];
        try { return fam.validate(params || {}); } catch (e) { return [`invalid params: ${e.message}`]; }
    }
    function render(tool, params, opts = {}) {
        const fam = FAMILIES[tool];
        if (!fam) throw new Error(`unknown figure tool "${tool}"`);
        const errs = validate(tool, params);
        if (errs.length) throw new Error(errs.join('; '));
        const id = fam.fixed_id ? tool : (opts.id || `fig-${tool}`);
        return fam.render(params || {}, id, opts.label || fam.title);
    }
    // for pages: never throws, shows what was wrong instead
    function renderSafe(tool, params, opts = {}) {
        try { return render(tool, params, opts); }
        catch (e) { return `<p class="fig-missing">Figure "${esc(tool)}" could not be drawn: ${esc(e.message)}</p>`; }
    }
    // what an LLM sees: one entry per tool, like function definitions
    function catalog(filter = {}) {
        return Object.entries(FAMILIES)
            .filter(([, f]) => !filter.subject || f.subjects.includes(filter.subject))
            .map(([name, f]) => ({
                tool: name, title: f.title, use_when: f.use_when, subjects: f.subjects, parts: f.parts,
                params: Object.fromEntries(Object.entries(f.params).map(([k, s]) => [k, `${s.type}${s.required ? ', required' : ''}${s.min != null ? `, ≥ ${s.min}` : ''}${s.max != null ? `, ≤ ${s.max}` : ''}${s.enum ? `, one of ${s.enum.join('|')}` : ''}${s.desc ? `: ${s.desc}` : ''}`])),
                example: f.example
            }));
    }

    const api = { catalog, validate, render, renderSafe, plotSpec, compileFn, templates: FIG, families: FAMILIES, wire: wireAreaFigure, esc };
    root.QXFigures = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
