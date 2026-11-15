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
    // vars: named numbers the formula may use (a graph's sliders), read when the function runs
    function compileFn(src, vars) {
        const toks = String(src).replace(/\s+/g, '').match(/\d*\.?\d+(?:e[+-]?\d+)?|[a-z][a-z0-9_]*|[-+*/^()]/gi) || [];
        if (toks.join('') !== String(src).replace(/\s+/g, '')) throw new Error(`bad formula: ${src}`);
        const FN = { sin: Math.sin, cos: Math.cos, tan: Math.tan, exp: Math.exp, sqrt: Math.sqrt, abs: Math.abs, log: Math.log, ln: Math.log, lg: Math.log10 };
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
            if (vars && Object.prototype.hasOwnProperty.call(vars, t)) return () => +vars[t];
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
        const id = spec.id || 'fig-plot', vars = spec.vars || {};
        const val = v => (typeof v === 'string' && Object.prototype.hasOwnProperty.call(vars, v) ? +vars[v] : +v);   // a number or a slider's name
        const xr = spec.x || { min: 0, max: 1 }, yr = spec.y || { min: 0, max: 1 };
        // data graphs (x.ticks / y.ticks given): numbered scales, optional grid, axis titles along the axes
        const scaled = xr.ticks > 0 || yr.ticks > 0;
        const L = scaled ? 92 : 64, R = 516, T = 22, B = scaled ? 236 : 262, H = scaled ? 300 : 290;
        const X = x => L + (x - xr.min) / ((xr.max - xr.min) || 1) * (R - L);
        const Y = y => B - (y - yr.min) / ((yr.max - yr.min) || 1) * (B - T);
        const ax = yr.min <= 0 && yr.max >= 0 ? Y(0) : B;      // time axis where y = 0
        const ay = xr.min <= 0 && xr.max >= 0 ? X(0) : L;
        const FALL = { '--ink': '#22357A', '--fig-v': '#2B59C3', '--fig-a': '#C0392B', '--amber': '#A86A12', '--green': '#1E7B4E', '--red': '#C0392B', '--fig-pos': 'rgba(30,123,78,.22)', '--fig-neg': 'rgba(192,57,43,.22)' };
        const col = c => (PLOT_COLOR[c] ? `var(${PLOT_COLOR[c]}, ${FALL[PLOT_COLOR[c]]})` : /^#[0-9a-f]{3,8}$|^rgba?\(/i.test(c || '') ? c : 'var(--ink, #22357A)');
        const place = labelPlacer(560, H);
        const steps = (r) => {
            const out = [];
            if (!(r.ticks > 0) || (r.max - r.min) / r.ticks > 40) return out;
            for (let v = Math.ceil(r.min / r.ticks) * r.ticks; v <= r.max + 1e-9; v += r.ticks) out.push(+v.toFixed(6));
            return out;
        };
        let body = '';
        if (scaled) {
            const xs = steps(xr), ys = steps(yr);
            if (spec.grid) {
                body += `<g style="stroke:var(--pencil)" stroke-width="0.8" opacity="0.35">${xs.map(v => `<line x1="${num(X(v), 1)}" y1="${T}" x2="${num(X(v), 1)}" y2="${B}"/>`).join('')}${ys.map(v => `<line x1="${L}" y1="${num(Y(v), 1)}" x2="${R}" y2="${num(Y(v), 1)}"/>`).join('')}</g>`;
            }
            body += xs.map(v => `<line x1="${num(X(v), 1)}" y1="${ax}" x2="${num(X(v), 1)}" y2="${ax + 6}" style="stroke:var(--ink)" stroke-width="1.4"/><text x="${num(X(v), 1)}" y="${ax + 24}" font-size="17" text-anchor="middle" style="fill:var(--pencil)">${num(v)}</text>`).join('');
            body += ys.map(v => (v === 0 && xs.includes(0) && ax === B) ? '' : `<line x1="${ay - 6}" y1="${num(Y(v), 1)}" x2="${ay}" y2="${num(Y(v), 1)}" style="stroke:var(--ink)" stroke-width="1.4"/><text x="${ay - 10}" y="${num(Y(v) + 6, 1)}" font-size="17" text-anchor="end" style="fill:var(--pencil)">${num(v)}</text>`).join('');
            xs.forEach(v => place.box(textBox(X(v), ax + 24, 'middle', num(v), 17)));
            ys.forEach(v => place.box(textBox(ay - 10, Y(v) + 6, 'end', num(v), 17)));
        }
        // data graphs are read off their scale, so they stay crisp (no hand-drawn wobble)
        const rough = scaled ? '' : ' filter="url(#nb-rough)"', top = scaled ? T - 16 : T - 6;
        body += `<g${rough}>
            <line class="axis" x1="${ay}" y1="${B + 6}" x2="${ay}" y2="${top}" marker-end="url(#${id}-ink)"/>
            <line class="axis" x1="${L - 6}" y1="${ax}" x2="${R + 16}" y2="${ax}" marker-end="url(#${id}-ink)"/></g>`;
        if (scaled) {
            // long titles shrink to fit their axis (handwriting glyphs ≈ 0.46 em wide)
            const fit = (s, room) => num(Math.max(13, Math.min(20, room / (visibleText(s).length * 0.46))), 1);
            body += `<text x="${(L + R) / 2}" y="${B + 54}" font-size="${fit(xr.label || 'x', R - L)}" text-anchor="middle">${richText(xr.label || 'x')}</text>
                <text x="${L - 58}" y="${(T + B) / 2}" font-size="${fit(yr.label || 'y', B - T + 20)}" text-anchor="middle" transform="rotate(-90 ${L - 58} ${(T + B) / 2})">${richText(yr.label || 'y')}</text>`;
        } else {
            // a short y title sits at the top of the axis; a long one runs up beside it (so it is never cut off)
            const yl = yr.label || 'y', longY = visibleText(yl).length > 6;
            body += `<text x="${R + 18}" y="${ax - 8}" font-size="22" text-anchor="end">${richText(xr.label || 'x')}</text>`
                + (longY ? `<text x="${ay - 24}" y="${(T + B) / 2}" font-size="${num(Math.max(14, Math.min(20, (B - T) / (visibleText(yl).length * 0.46))), 1)}" text-anchor="middle" transform="rotate(-90 ${ay - 24} ${(T + B) / 2})">${richText(yl)}</text>`
                    : `<text x="${ay - 10}" y="${T + 4}" font-size="22" text-anchor="end">${richText(yl)}</text>`);
            place.box(textBox(R + 18, ax - 8, 'end', xr.label || 'x', 22));
            if (!longY) place.box(textBox(ay - 10, T + 4, 'end', yl, 22));
        }
        const items = Array.isArray(spec.items) ? spec.items : [];

        // pass 1: geometry of every item (so labels can avoid all of it)
        place.segment(ay, B + 6, ay, top);
        place.segment(L - 6, ax, R + 16, ax);
        const geo = items.map(it => {
            try {
                if (it.type === 'curve' || it.type === 'area') {
                    const f = compileFn(it.fn, vars);
                    const a = it.type === 'area' ? val(it.from) : it.from != null ? val(it.from) : xr.min, b = it.type === 'area' ? val(it.to) : it.to != null ? val(it.to) : xr.max;
                    const pts = [];
                    for (let k = 0; k <= 80; k++) { const x = a + (b - a) * k / 80, y = f(x); if (isFinite(y) && y >= yr.min - 1e-9 && y <= yr.max + 1e-9) pts.push([X(x), Y(y)]); }
                    if (pts.length < 2) return null;
                    if (it.type === 'curve') pts.slice(1).forEach((q, k) => place.segment(pts[k][0], pts[k][1], q[0], q[1]));
                    return { it, pts };
                }
                if (it.type === 'line') {
                    const p1 = [X(val(it.from[0])), Y(val(it.from[1]))], p2 = [X(val(it.to[0])), Y(val(it.to[1]))];
                    place.segment(p1[0], p1[1], p2[0], p2[1]);
                    return { it, p1, p2 };
                }
                if (it.type === 'points') {          // data points (a book's or an experiment's readings)
                    const ps = (it.data || []).map(q => [X(val(q[0])), Y(val(q[1]))]);
                    ps.forEach(q => place.box([q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6]));
                    return { it, ps, p: ps[ps.length - 1] };
                }
                if (it.type === 'chord') {           // the straight line between two points of a curve (average rate)
                    const f = compileFn(it.fn, vars), a = val(it.from), b = val(it.to), p1 = [X(a), Y(f(a))], p2 = [X(b), Y(f(b))];
                    if (![...p1, ...p2].every(isFinite)) return null;
                    place.segment(p1[0], p1[1], p2[0], p2[1]);
                    return { it, p1, p2, m: (f(b) - f(a)) / (b - a), p: p2 };
                }
                if (it.type === 'marker' || it.type === 'tangent') {     // a point riding on a curve, or the tangent there
                    const f = compileFn(it.fn, vars), x0 = val(it.at), y0 = f(x0);
                    if (!isFinite(y0)) return null;
                    const h = (xr.max - xr.min) * 1e-4, m = (f(x0 + h) - f(x0 - h)) / (2 * h), sp = it.span != null ? val(it.span) : (xr.max - xr.min) * 0.18;
                    const p = [X(x0), Y(y0)], p1 = [X(x0 - sp), Y(y0 - m * sp)], p2 = [X(x0 + sp), Y(y0 + m * sp)];
                    place.box([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8]);
                    return { it, p, p1, p2, x0, y0, m };
                }
                if (it.type === 'bars') {            // grouped bars: groups [{label, values}], series [{label, color}]
                    const G = it.groups || [], n = G.length, S = it.series || [], k = Math.max(1, S.length), slot = (R - L) / Math.max(1, n), bw = slot * 0.7 / k;
                    const rects = [];
                    G.forEach((g, gi) => (g.values || []).forEach((v, si) => { const x = L + gi * slot + slot * 0.15 + si * bw, y = Y(val(v)); rects.push({ x, y, w: bw - 2, h: Y(Math.max(yr.min, 0)) - y, c: (S[si] || {}).color || ['v', 'amber', 'green', 'a'][si % 4], v: val(v), gi }); }));
                    rects.forEach(r => place.box([r.x, r.y, r.x + r.w, r.y + r.h]));
                    return { it, rects, slot, n };
                }
                if (it.type === 'point') {
                    const p = [X(val(it.at[0])), Y(val(it.at[1]))];
                    place.box([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7]);
                    return { it, p };
                }
                if (it.type === 'text') return { it, p: [X(val(it.at[0])), Y(val(it.at[1]))] };
            } catch (e) { console.warn('[notes] plot item skipped', it, e.message); }
            return null;
        });

        // pass 2: labels, most specific first (points, then lines, then curves), each where it collides least
        const labels = {};
        const order = ['point', 'marker', 'tangent', 'chord', 'points', 'text', 'line', 'curve'];
        geo.map((g, i) => [g, i]).filter(([g]) => g && (g.it.label || g.it.type === 'text'))
            .sort((a, b) => order.indexOf(a[0].it.type) - order.indexOf(b[0].it.type))
            .forEach(([g, i]) => {
                const it = g.it, size = it.type === 'curve' || it.type === 'text' ? 21 : 20;
                if (it.type === 'text') {   // placed by the author: keep it, but let others avoid it
                    labels[i] = { x: g.p[0], y: g.p[1], anchor: 'start', s: it.text, size };
                    place.box(textBox(g.p[0], g.p[1], 'start', it.text, size));
                    return;
                }
                if (it.type === 'bars') return;
                let anchors;
                if (it.type === 'point' || it.type === 'marker' || it.type === 'points') anchors = [g.p];
                else if (it.type === 'tangent') anchors = [g.p2, g.p1];
                else if (it.type === 'chord') anchors = [[(g.p1[0] + g.p2[0]) / 2, (g.p1[1] + g.p2[1]) / 2], g.p2];
                else if (it.type === 'line') anchors = [0.82, 0.18, 0.65, 0.35, 0.5].map(t => [g.p1[0] + (g.p2[0] - g.p1[0]) * t, g.p1[1] + (g.p2[1] - g.p1[1]) * t]);
                else anchors = [1, 0.9, 0.8, 0.65].map(t => g.pts[Math.round((g.pts.length - 1) * t)]);
                const lt = it.type === 'marker' && it.show !== false ? `${it.label}${it.label ? ': ' : ''}(${num(g.x0, it.digits != null ? it.digits : 2)}, ${num(g.y0, it.digits != null ? it.digits : 2)})` : (it.type === 'tangent' || it.type === 'chord') && it.slope !== false ? `${it.label}${it.label ? ': ' : ''}slope ${num(g.m, it.digits != null ? it.digits : 3)}` : it.label;
                labels[i] = place.label(anchors, lt, size, ['point', 'marker', 'points'].includes(it.type) ? 10 : 8);
            });

        const drawn = geo.map((g, i) => {
            if (!g) return '';
            const it = g.it, part = `data-figpart="${esc(id)}:${esc(it.id || '')}"`, lb = labels[i];
            const text = lb ? `<text x="${num(lb.x, 1)}" y="${num(lb.y, 1)}" font-size="${lb.size}" text-anchor="${lb.anchor}" style="fill:${col(it.color)}">${richText(lb.s)}</text>` : '';
            if (it.type === 'area') {
                return `<g ${part}><path d="${P([[g.pts[0][0], ax], ...g.pts, [g.pts[g.pts.length - 1][0], ax]])} Z" style="fill:${col(it.color || 'pos')};stroke:none"/></g>`;
            }
            if (it.type === 'curve') return `<g ${part}><path class="curve" d="${P(g.pts)}" style="fill:none;stroke:${col(it.color)}"${rough}/>${text}</g>`;
            if (it.type === 'line') {
                return `<g ${part}><line x1="${g.p1[0]}" y1="${g.p1[1]}" x2="${g.p2[0]}" y2="${g.p2[1]}" style="stroke:${col(it.color)}" stroke-width="2.4" ${it.dashed ? 'stroke-dasharray="6 5"' : ''}/>${text}</g>`;
            }
            if (it.type === 'point') return `<g ${part}><circle cx="${g.p[0]}" cy="${g.p[1]}" r="5" style="fill:${col(it.color)}"/>${text}</g>`;
            if (it.type === 'points') return `<g ${part}>${g.ps.map(q => `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="5" style="fill:${col(it.color || 'v')};stroke:var(--ink)" stroke-width="0.8"/>`).join('')}${text}</g>`;
            if (it.type === 'marker') return `<g ${part}>${it.guides === false ? '' : `<line x1="${num(g.p[0], 1)}" y1="${num(g.p[1], 1)}" x2="${num(g.p[0], 1)}" y2="${ax}" style="stroke:${col(it.color || 'amber')}" stroke-width="1.4" stroke-dasharray="4 4"/><line x1="${num(g.p[0], 1)}" y1="${num(g.p[1], 1)}" x2="${ay}" y2="${num(g.p[1], 1)}" style="stroke:${col(it.color || 'amber')}" stroke-width="1.4" stroke-dasharray="4 4"/>`}<circle cx="${num(g.p[0], 1)}" cy="${num(g.p[1], 1)}" r="7" style="fill:${col(it.color || 'amber')}"/>${text}</g>`;
            if (it.type === 'chord') return `<g ${part}><line x1="${num(g.p1[0], 1)}" y1="${num(g.p1[1], 1)}" x2="${num(g.p2[0], 1)}" y2="${num(g.p2[1], 1)}" style="stroke:${col(it.color || 'green')}" stroke-width="2" stroke-dasharray="7 4"/><circle cx="${num(g.p1[0], 1)}" cy="${num(g.p1[1], 1)}" r="4" style="fill:${col(it.color || 'green')}"/><circle cx="${num(g.p2[0], 1)}" cy="${num(g.p2[1], 1)}" r="4" style="fill:${col(it.color || 'green')}"/>${text}</g>`;
            if (it.type === 'tangent') return `<g ${part}><line x1="${num(g.p1[0], 1)}" y1="${num(g.p1[1], 1)}" x2="${num(g.p2[0], 1)}" y2="${num(g.p2[1], 1)}" style="stroke:${col(it.color || 'red')}" stroke-width="2.2"/><circle cx="${num(g.p[0], 1)}" cy="${num(g.p[1], 1)}" r="5" style="fill:${col(it.color || 'red')}"/>${text}</g>`;
            if (it.type === 'bars') return `<g ${part}>${g.rects.map(r => `<rect x="${num(r.x, 1)}" y="${num(r.y, 1)}" width="${num(r.w, 1)}" height="${num(Math.max(0, r.h), 1)}" style="fill:${col(r.c)};stroke:var(--ink)" stroke-width="0.8"/>`).join('')}${(it.groups || []).map((gr, gi) => `<text x="${num(L + gi * g.slot + g.slot / 2, 1)}" y="${ax + 22}" font-size="16" text-anchor="middle">${richText(gr.label || '')}</text>`).join('')}${(it.series || []).map((se, si) => `<rect x="${R - 120}" y="${T + si * 22}" width="14" height="14" style="fill:${col(se.color || ['v', 'amber', 'green', 'a'][si % 4])}"/><text x="${R - 100}" y="${T + 12 + si * 22}" font-size="15">${richText(se.label || '')}</text>`).join('')}</g>`;
            if (it.type === 'text') return `<g ${part}>${text}</g>`;
            return '';
        }).join('');
        return svg(id, `0 0 560 ${H}`, body + drawn, label);
    }

    /* Label placement: try positions around each anchor and keep the one that stays inside the figure and collides
       least with drawn lines, points and earlier labels. Widths are estimated for the handwriting font. */
    function textBox(x, y, anchor, s, size) {
        const w = visibleText(s).length * size * 0.46 + 4, x0 = anchor === 'start' ? x : anchor === 'end' ? x - w : x - w / 2;
        return [x0, y - size * 0.78, x0 + w, y + size * 0.22];
    }
    function labelPlacer(W, H) {
        const segs = [], boxes = [];
        const overlap = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
        const hits = (s, b) => {   // does segment s cross box b (sampled every ~3 px)
            const n = Math.max(2, Math.ceil(Math.hypot(s[2] - s[0], s[3] - s[1]) / 3));
            for (let k = 0; k <= n; k++) {
                const x = s[0] + (s[2] - s[0]) * k / n, y = s[1] + (s[3] - s[1]) * k / n;
                if (x > b[0] && x < b[2] && y > b[1] && y < b[3]) return true;
            }
            return false;
        };
        return {
            segment(x1, y1, x2, y2) { segs.push([x1, y1, x2, y2]); },
            box(b) { boxes.push(b); },
            label(anchors, s, size, gap) {
                let best = null;
                anchors.forEach((a, ai) => {
                    const d = gap, h = size * 0.35;
                    [[d, -d, 'start'], [-d, -d, 'end'], [d, d + size * 0.7, 'start'], [-d, d + size * 0.7, 'end'],
                     [0, -d - 4, 'middle'], [0, d + size, 'middle'], [d + 2, h, 'start'], [-d - 2, h, 'end']].forEach(([dx, dy, anchor], ci) => {
                        const x = a[0] + dx, y = a[1] + dy, b = textBox(x, y, anchor, s, size);
                        const out = Math.max(0, -b[0]) + Math.max(0, b[2] - W) + Math.max(0, -b[1]) + Math.max(0, b[3] - H);
                        let cost = out * 60 + ai * 3 + ci;
                        boxes.forEach(o => { cost += overlap(b, o) * 4; });
                        segs.forEach(sg => { if (hits(sg, b)) cost += 90; });
                        if (!best || cost < best.cost) best = { cost, x, y, anchor, b };
                    });
                });
                boxes.push(best.b);
                return { x: best.x, y: best.y, anchor: best.anchor, s, size };
            }
        };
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
    /* Labels. Plain text keeps the old "_x" → subscript shorthand; $...$ is LaTeX, drawn as SVG tspans in the same
       handwriting font (KaTeX can't render inside an SVG <text>): sub/superscripts, \frac, \sqrt, \vec/\hat/\bar,
       Greek letters, arrows and relations, \text/\mathrm/\mathbf. Explicit dy instead of baseline-shift: handwriting
       fonts drop a baseline-shifted subscript too far; the zero-width tspan after it brings the baseline back. */
    const ZW = '​';
    const SUBSCRIPT = `<tspan dy="0.36em" font-size="72%">$1</tspan><tspan dy="-0.26em">${ZW}</tspan>`;
    const TEX_SYM = {
        alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', epsilon: 'ε', varepsilon: 'ε', zeta: 'ζ', eta: 'η', theta: 'θ', vartheta: 'ϑ',
        iota: 'ι', kappa: 'κ', lambda: 'λ', mu: 'μ', nu: 'ν', xi: 'ξ', pi: 'π', rho: 'ρ', sigma: 'σ', tau: 'τ', upsilon: 'υ',
        phi: 'φ', varphi: 'φ', chi: 'χ', psi: 'ψ', omega: 'ω', Gamma: 'Γ', Delta: 'Δ', Theta: 'Θ', Lambda: 'Λ', Xi: 'Ξ', Pi: 'Π',
        Sigma: 'Σ', Phi: 'Φ', Psi: 'Ψ', Omega: 'Ω', times: '×', cdot: '·', pm: '±', mp: '∓', div: '÷', to: '→', rightarrow: '→',
        longrightarrow: '⟶', leftarrow: '←', Rightarrow: '⇒', implies: '⇒', Leftarrow: '⇐', leftrightarrow: '↔', rightleftharpoons: '⇌',
        uparrow: '↑', downarrow: '↓', propto: '∝', infty: '∞', le: '≤', leq: '≤', ge: '≥', geq: '≥', ne: '≠', neq: '≠', approx: '≈',
        sim: '∼', simeq: '≃', equiv: '≡', circ: '∘', degree: '°', partial: '∂', nabla: '∇', int: '∫', oint: '∮', sum: 'Σ', prod: 'Π',
        ldots: '…', cdots: '⋯', dots: '…', angle: '∠', perp: '⊥', parallel: '∥', therefore: '∴', because: '∵', hbar: 'ħ', ell: 'ℓ',
        prime: '′', lvert: '|', rvert: '|', vert: '|', lVert: '‖', rVert: '‖', langle: '⟨', rangle: '⟩', lbrace: '{', rbrace: '}',
        quad: ' ', qquad: '  ', ',': ' ', ';': ' ', ':': ' ', ' ': ' ', '!': '', '%': '%', '{': '{',
        '}': '}', '_': '_', '#': '#', '&': '&', '$': '$', '|': '‖', sin: 'sin', cos: 'cos', tan: 'tan', cot: 'cot', sec: 'sec',
        csc: 'csc', log: 'log', ln: 'ln', exp: 'exp', lim: 'lim', max: 'max', min: 'min'
    };
    const TEX_DROP = new Set(['left', 'right', 'big', 'Big', 'bigl', 'bigr', 'Bigl', 'Bigr', 'displaystyle', 'textstyle', 'limits', 'nolimits']);
    const TEX_ACCENT = { vec: '⃗', overrightarrow: '⃗', hat: '̂', widehat: '̂', bar: '̄', overline: '̄', dot: '̇', ddot: '̈', tilde: '̃' };
    const TEX_FONT = { text: 0, textrm: 0, mathrm: 0, mathit: 0, textit: 0, mathsf: 0, operatorname: 0, mathbf: 1, textbf: 1, boldsymbol: 1, bm: 1 };
    const TEX_SPACED = new Set(['times', 'cdot', 'pm', 'mp', 'div', 'to', 'rightarrow', 'longrightarrow', 'leftarrow', 'Rightarrow', 'implies',
        'Leftarrow', 'leftrightarrow', 'rightleftharpoons', 'propto', 'le', 'leq', 'ge', 'geq', 'ne', 'neq', 'approx', 'sim', 'simeq', 'equiv', 'quad', 'qquad']);
    const TEX_VULGAR = { '1/2': '½', '1/3': '⅓', '2/3': '⅔', '1/4': '¼', '3/4': '¾' };

    function texToSvg(src) {
        let i = 0;
        const lit = t => ({ svg: esc(t), text: t });
        const cat = ps => ({ svg: ps.map(p => p.svg).join(''), text: ps.map(p => p.text).join('') });
        const wrap = r => (r.text.length > 1 && /[+\-−\s/×·=]/.test(r.text)) ? { svg: `(${r.svg})`, text: `(${r.text})` } : r;
        const shifted = (r, sup) => ({
            svg: (sup ? '<tspan dy="-0.45em" font-size="70%">' : '<tspan dy="0.3em" font-size="70%">') + r.svg + '</tspan>'
                + `<tspan dy="${sup ? '0.315' : '-0.21'}em">${ZW}</tspan>`,
            text: r.text
        });
        const arg = () => {
            while (src[i] === ' ') i++;
            if (src[i] === '{') { i++; const r = seq('}'); i++; return r; }
            return atom();
        };
        function seq(end) {
            const ps = [];
            while (i < src.length && src[i] !== end) ps.push(atom());
            return cat(ps);
        }
        function atom() {
            const c = src[i];
            if (c === undefined) return lit('');   // "\frac" or "^" at the very end: nothing left to read
            if (c === '{') { i++; const r = seq('}'); i++; return r; }
            if (c === '}') { i++; return lit(''); }
            if (c === '^' || c === '_') {
                i++;
                const degree = c === '^' && /^\s*(\\circ\b|\{\s*\\circ\s*\})/.exec(src.slice(i));
                if (degree) { i += degree[0].length; return lit('°'); }
                return shifted(arg(), c === '^');
            }
            if (c === '\\') {
                const m = /^\\([A-Za-z]+|[\s\S])/.exec(src.slice(i)) || ['\\', ''];
                i += m[0].length;
                const name = m[1];
                // like TeX, a space after a command word is not printed (\Delta x → Δx); operators keep the source spacing
                if (/^[A-Za-z]+$/.test(name) && !TEX_SPACED.has(name)) while (src[i] === ' ') i++;
                if (TEX_DROP.has(name)) return lit('');
                if (Object.prototype.hasOwnProperty.call(TEX_SYM, name)) return lit(TEX_SYM[name]);
                if (name === 'frac' || name === 'dfrac' || name === 'tfrac') {
                    const a = arg(), b = arg(), v = TEX_VULGAR[`${a.text}/${b.text}`];
                    if (v) return lit(v);
                    const x = wrap(a), y = wrap(b);
                    return { svg: `${x.svg}/${y.svg}`, text: `${x.text}/${y.text}` };
                }
                if (name === 'sqrt') {
                    if (src[i] === '[') i = (src.indexOf(']', i) + 1) || src.length;
                    const r = arg(), x = r.text.length > 1 ? { svg: `(${r.svg})`, text: `(${r.text})` } : r;
                    return { svg: '√' + x.svg, text: '√' + x.text };
                }
                if (name in TEX_ACCENT) {
                    const r = arg();
                    return { svg: r.svg + TEX_ACCENT[name], text: r.text + TEX_ACCENT[name] };
                }
                if (name in TEX_FONT) {
                    const r = arg();
                    return TEX_FONT[name] ? { svg: `<tspan font-weight="700">${r.svg}</tspan>`, text: r.text } : r;
                }
                return lit(name);
            }
            i++;
            if (c === '~') return lit(' ');
            if (c === '-') return lit('−');
            if (c === "'") return lit('′');
            return lit(c);
        }
        return seq(undefined);
    }
    const MATH_SPLIT = /(\$\$[^$]+\$\$|\$[^$]+\$)/;
    const unwrapMath = seg => seg.replace(/^\$\$?|\$\$?$/g, '');
    function richText(s) {
        return String(s == null ? '' : s).split(MATH_SPLIT)
            .map((seg, k) => k % 2 ? texToSvg(unwrapMath(seg)).svg : esc(seg).replace(/_(\w+)/g, SUBSCRIPT)).join('');
    }
    // what a label shows: for width estimates and part ids
    function visibleText(s) {
        return String(s == null ? '' : s).split(MATH_SPLIT)
            .map((seg, k) => k % 2 ? texToSvg(unwrapMath(seg)).text : seg.replace(/_(\w+)/g, '$1')).join('');
    }
    // a figure part id from a label: plain ids stay as they were, LaTeX labels use their visible letters
    const partKey = s => /^[\w-]+$/.test(String(s)) ? String(s) : (visibleText(s).normalize('NFKD').replace(/[^\w-]+/g, '') || 'x');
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
                body += `<g data-figpart="${id}:v-${esc(partKey(v.label))}" filter="url(#nb-rough)">${arrow(id, X(a[0]), Y(a[1]), X(e[0]), Y(e[1]), col)}</g>
                    <g data-figpart="${id}:v-${esc(partKey(v.label))}">${labelAt(mx, my, side * nx, side * ny, `${v.label}${p.unit || p.show_magnitudes ? ` = ${num(v.magnitude)}${unit}` : ''}`, col, 14)}</g>`;
                if (p.show_angles && a[0] === 0 && a[1] === 0 && Math.abs(v.angle % 360) > 0.5) {
                    const r = 30, end = deg(v.angle);
                    const large = Math.abs(v.angle) > 180 ? 1 : 0, sweep = v.angle > 0 ? 0 : 1;
                    body += `<g data-figpart="${id}:v-${esc(partKey(v.label))}"><path d="M${num(X(0) + r, 1)},${num(Y(0), 1)} A${r},${r} 0 ${large} ${sweep} ${num(X(0) + r * Math.cos(end), 1)},${num(Y(0) - r * Math.sin(end), 1)}" style="stroke:${cvar(col)};fill:none" stroke-width="1.6"/>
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
                body += `<g data-figpart="${id}:p-${esc(partKey(q.label))}"><circle cx="${num(X(q.x), 1)}" cy="${ay}" r="5" style="fill:var(--ink)"/>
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
        title: 'Graph of functions and data (any subject): curves, data points, bars, a moving point, tangents, sliders',
        use_when: 'Any graph: motion graphs, areas under curves, chords and tangents, straight-line relations, sketching y = f(x), '
            + 'experimental data with a best-fit line, bar charts. Live: name numbers in vars and use them in the formulas, give '
            + 'sliders for them (the curves move), play: {var, from, to, seconds} animates one, a marker rides on a curve at x = a var, '
            + 'a tangent shows the slope there.',
        subjects: ['Physics', 'Chemistry', 'Mathematics', 'Biology'],
        params: {
            x: { type: 'object', required: true, desc: '{label, min, max, ticks (optional step for a numbered scale, e.g. 20)}' }, y: { type: 'object', required: true, desc: '{label, min, max, ticks}' },
            grid: { type: 'boolean', desc: 'graph-paper grid at the ticks (data graphs from a book or experiment)' },
            items: { type: 'array', required: true, desc: 'curve {id, fn, color, label, from?, to?} | area {id, fn, from, to, color: pos|neg} | line {id, from:[x,y], to:[x,y], color, dashed, label} | point {id, at:[x,y], label} | points {id, data:[[x,y],…], color, label} | marker {id, fn, at, label, digits, guides} | tangent {id, fn, at, span, label, digits} | chord {id, fn, from, to, label} | bars {id, groups:[{label, values}], series:[{label, color}]} | text {id, at:[x,y], text}. Colours: ink v a amber green red pos neg or #hex. Any number may be a var name.' },
            vars: { type: 'object', desc: 'named numbers used in formulas and positions, e.g. {"k": 0.5, "T": 300}' },
            sliders: { type: 'array', desc: 'sliders for vars: [{var, label, min, max, step, unit}]' },
            play: { type: 'object', desc: '{var, from, to, seconds}: Play moves that var from → to' },
            readout: { type: 'array', desc: 'rows worked out live: [{label, fn (in the vars, no x), unit, digits}] or [{label, marker: item id}] / [{label, tangent: item id}]' },
            at: { type: 'number', min: 0, desc: 'Play time, s (with play)' }
        },
        parts: 'the id of each item',
        example: { x: { label: 't', min: 0, max: 6 }, y: { label: 'v', min: -6, max: 6 }, items: [{ id: 'line', type: 'curve', fn: '6 - 2*x', label: 'v = 6 − 2t' }, { id: 'pos', type: 'area', fn: '6 - 2*x', from: 0, to: 3, color: 'pos' }, { id: 'neg', type: 'area', fn: '6 - 2*x', from: 3, to: 6, color: 'neg' }] },
        validate(p) {
            const errs = checkParams(this.params, p), vars = p.vars || {};
            ['x', 'y'].forEach(k => { const r = p[k] || {}; if (!(typeof r.min === 'number' && typeof r.max === 'number' && r.max > r.min)) errs.push(`${k} needs numeric min < max`); });
            (p.items || []).forEach((it, i) => {
                if (!['curve', 'area', 'line', 'point', 'points', 'marker', 'tangent', 'chord', 'bars', 'text'].includes(it.type)) errs.push(`items[${i}].type "${it.type}" is unknown`);
                if (['curve', 'area', 'marker', 'tangent', 'chord'].includes(it.type)) { if (!it.fn) errs.push(`items[${i}] needs fn`); else { try { compileFn(it.fn, vars); } catch (e) { errs.push(`items[${i}].fn: ${e.message}`); } } }
                if (it.type === 'area' && it.from == null) errs.push(`items[${i}] area needs from/to`);
                if ((it.type === 'marker' || it.type === 'tangent') && it.at == null) errs.push(`items[${i}] needs at`);
            });
            (p.sliders || []).forEach((sl, i) => { if (!sl || !(sl.var in vars)) errs.push(`sliders[${i}].var must name one of vars`); });
            if (p.play && !(p.play.var in vars)) errs.push('play.var must name one of vars');
            return errs;
        },
        controls(p) { return (p.sliders || []).map(sl => ({ param: `vars.${sl.var}`, label: sl.label || sl.var, min: sl.min, max: sl.max, step: sl.step || (sl.max - sl.min) / 100, unit: sl.unit, digits: sl.digits })); },
        animate: { param: 'at', end: p => (p.play && p.at != null ? +p.play.seconds || 5 : 0), label: 't' },
        readout(p) {
            const vars = this._vars(p), rows = [];
            (p.readout || []).forEach(r => {
                try {
                    if (r.fn) rows.push([r.label, `${num(compileFn(r.fn, vars)(0), r.digits != null ? r.digits : 3)}${r.unit ? ` ${r.unit}` : ''}`]);
                    const it = (p.items || []).find(q => q.id === (r.marker || r.tangent));
                    if (it) { const f = compileFn(it.fn, vars), x0 = typeof it.at === 'string' ? +vars[it.at] : +it.at, h = Math.abs((p.x.max - p.x.min) * 1e-4) || 1e-6;
                        rows.push([r.label, r.tangent ? `slope ${num((f(x0 + h) - f(x0 - h)) / (2 * h), r.digits != null ? r.digits : 3)}${r.unit ? ` ${r.unit}` : ''}` : `${num(f(x0), r.digits != null ? r.digits : 3)}${r.unit ? ` ${r.unit}` : ''}`]); }
                } catch (e) { /* a row that cannot be worked out is left out */ }
            });
            return rows;
        },
        _vars(p) {
            const vars = Object.assign({}, p.vars || {});
            if (p.play && p.at != null) { const u = Math.max(0, Math.min(1, p.at / (+p.play.seconds || 5))); vars[p.play.var] = p.play.from + (p.play.to - p.play.from) * u; }
            return vars;
        },
        render(p, id, label) { return plotSpec(Object.assign({}, p, { id, vars: this._vars(p) }), label); }
    };

    /* ---- table: a data table drawn as a figure (so questions and notes can show the book's tables too) */
    FAMILIES.table = {
        title: 'Data table',
        use_when: 'A table of values from the book or a question: readings, comparisons, partial pressures, observations. "\\n" in a cell breaks the line, "_" makes a subscript (O_2), *Homo sapiens* is italic.',
        subjects: ['Physics', 'Chemistry', 'Mathematics', 'Biology', 'Social Science'],
        params: {
            columns: { type: 'array', required: true, desc: 'header cells, left to right' },
            rows: { type: 'array', required: true, desc: 'list of rows; each row is a list of cells (text or numbers), as many as columns' },
            title: { type: 'string', desc: 'optional heading drawn above the table' },
            first_column_bold: { type: 'boolean', desc: 'the first column names the rows' }
        },
        parts: 'row-<n> (from 1), head',
        example: { columns: ['Gas', 'Alveoli', 'Tissues'], rows: [['O_2', 104, 40], ['CO_2', 40, 45]], first_column_bold: true },
        validate(p) {
            const errs = checkParams(this.params, p);
            const n = (p.columns || []).length;
            if (n < 1 || n > 8) errs.push('columns must have 1–8 cells');
            if (!(p.rows || []).length || p.rows.length > 20) errs.push('rows must have 1–20 rows');
            (p.rows || []).forEach((r, i) => { if (!Array.isArray(r) || r.length !== n) errs.push(`rows[${i}] must have ${n} cells`); });
            return errs;
        },
        render(p, id, label) {
            const size = 18, lh = size * 1.18, padX = 12, padY = 8;
            const lines = c => String(c == null ? '' : c).split('\n');
            const wid = s => visibleText(String(s).replace(/\*([^*]+)\*/g, '$1')).length * size * 0.47;
            // *Homo sapiens* → italic (scientific names)
            const rich = l => String(l).split(/\*([^*]+)\*/).map((t, k) => k % 2 ? `<tspan font-style="italic">${richText(t)}</tspan>` : richText(t)).join('');
            const cw = p.columns.map((c, j) => Math.max(...[c, ...p.rows.map(r => r[j])].flatMap(lines).map(wid), 24) + 2 * padX);
            const hh = Math.max(...p.columns.map(c => lines(c).length)) * lh + 2 * padY;
            const rh = p.rows.map(r => Math.max(...r.map(c => lines(c).length)) * lh + 2 * padY);
            const top = p.title ? 38 : 6, left = 6, Wt = cw.reduce((a, b) => a + b, 0), Ht = hh + rh.reduce((a, b) => a + b, 0);
            const xs = cw.reduce((a, w) => (a.push(a[a.length - 1] + w), a), [left]);
            const cell = (c, x, y, w, h, o = {}) => {
                const ls = lines(c), y0 = y + (h - ls.length * lh) / 2 + size * 0.86;
                return `<text x="${num(x + w / 2, 1)}" y="${num(y0, 1)}" font-size="${size}" text-anchor="middle"${o.bold ? ' font-weight="700"' : ''} style="fill:var(--ink)">${ls.map((l, i) => `<tspan x="${num(x + w / 2, 1)}"${i ? ` dy="${num(lh, 1)}"` : ''}>${rich(l)}</tspan>`).join('')}</text>`;
            };
            let body = p.title ? `<text x="${num(left + Wt / 2, 1)}" y="24" font-size="20" font-weight="700" text-anchor="middle" style="fill:var(--ink)">${richText(p.title)}</text>` : '';
            body += `<g data-figpart="${id}:head"><rect x="${left}" y="${top}" width="${num(Wt, 1)}" height="${num(hh, 1)}" style="fill:var(--sticky-amber, #FCEBCB)"/>${p.columns.map((c, j) => cell(c, xs[j], top, cw[j], hh, { bold: true })).join('')}</g>`;
            let y = top + hh;
            p.rows.forEach((r, i) => {
                body += `<g data-figpart="${id}:row-${i + 1}">${i % 2 ? `<rect x="${left}" y="${num(y, 1)}" width="${num(Wt, 1)}" height="${num(rh[i], 1)}" style="fill:var(--sticky-gray, #EEF0F3)" opacity="0.6"/>` : ''}${r.map((c, j) => cell(c, xs[j], y, cw[j], rh[i], { bold: p.first_column_bold && j === 0 })).join('')}</g>`;
                y += rh[i];
            });
            let grid = `<rect x="${left}" y="${top}" width="${num(Wt, 1)}" height="${num(Ht, 1)}" style="fill:none;stroke:var(--ink)" stroke-width="1.6"/>`;
            xs.slice(1, -1).forEach(x => { grid += `<line x1="${num(x, 1)}" y1="${top}" x2="${num(x, 1)}" y2="${num(top + Ht, 1)}" style="stroke:var(--pencil)" stroke-width="1"/>`; });
            let yy = top + hh;
            grid += `<line x1="${left}" y1="${num(yy, 1)}" x2="${num(left + Wt, 1)}" y2="${num(yy, 1)}" style="stroke:var(--ink)" stroke-width="1.4"/>`;
            rh.slice(0, -1).forEach(h => { yy += h; grid += `<line x1="${left}" y1="${num(yy, 1)}" x2="${num(left + Wt, 1)}" y2="${num(yy, 1)}" style="stroke:var(--pencil)" stroke-width="1"/>`; });
            return svg(id, `0 0 ${num(Wt + 12, 0)} ${num(top + Ht + 8, 0)}`, body + grid, label);
        }
    };

    // how long each panel plays (0 for a still one)
    const panelEnds = p => (p.panels || []).map(q => { const a = (FAMILIES[q.tool] || {}).animate; try { return a ? +a.end(q.params || {}) || 0 : 0; } catch (e) { return 0; } });
    /* ---- panels: several figures in one, lettered (a), (b), … — each panel is any other tool with its own values */
    FAMILIES.panels = {
        title: 'Several figures side by side, lettered (a), (b), (c)',
        use_when: 'A textbook figure made of parts (a), (b), (c): four protists, three fungi, a virus and a phage. Each panel is any figure tool with its own values; numbered labels restart in each panel.',
        subjects: ['Biology', 'Physics', 'Chemistry', 'Mathematics', 'Social Science'],
        params: {
            panels: { type: 'array', required: true, desc: '2–6 panels: {tool, params, caption} (caption: e.g. "*Euglena*"; *…* is italic)' },
            columns: { type: 'number', min: 1, max: 4, desc: 'panels per row (default 2; a short last row is centred)' },
            letters: { type: 'boolean', desc: 'prefix captions with (a), (b), … (default true)' },
            label_mode: { type: 'string', enum: ['text', 'numbers', 'blank'], desc: 'passed to every labelled panel' },
            sequence: { type: 'boolean', desc: 'when played, the panels play one after another, (a) then (b) … (default: all together)' },
            at: { type: 'number', min: 0, desc: 'time when played, s: passed to every panel that can play (set by Play)' }
        },
        // panels play together when any of them can (one clock, as long as the longest), or one after another
        animate: {
            param: 'at',
            end: p => { const e = panelEnds(p); return p.sequence ? e.reduce((a, b) => a + b, 0) : Math.max(0, ...e); }
        },
        parts: 'each panel\'s own parts',
        example: { panels: [{ tool: 'triangle', params: { a: 5, b: 4, c: 3 }, caption: 'right-angled' }, { tool: 'triangle', params: { a: 6, b: 6, c: 6 }, caption: 'equilateral' }] },
        validate(p) {
            const errs = checkParams(this.params, p);
            const ps = p.panels || [];
            if (ps.length < 2 || ps.length > 6) errs.push('panels must have 2–6 panels');
            ps.forEach((q, i) => {
                if (!q || !q.tool) return errs.push(`panels[${i}] needs a tool`);
                if (q.tool === 'panels') return errs.push(`panels[${i}]: panels cannot be nested`);
                validate(q.tool, q.params || {}).forEach(e => errs.push(`panels[${i}] (${q.tool}): ${e}`));
            });
            return errs;
        },
        render(p, id, label) {
            const ps = p.panels, cols = Math.min(ps.length, p.columns || 2);
            const CW = 520, GAP = 26, CAP = 40;
            const letter = i => String.fromCharCode(97 + i);
            const starts = panelEnds(p).reduce((o, e) => (o.push(o[o.length - 1] + e), o), [0]);
            const kids = ps.map((q, i) => {
                const fam = FAMILIES[q.tool];
                let params = p.label_mode && fam.params.label_mode ? Object.assign({}, q.params, { label_mode: p.label_mode }) : q.params;
                if (p.at != null && fam.animate) params = Object.assign({}, params, { [fam.animate.param || 'at']: p.sequence ? Math.max(0, p.at - starts[i]) : p.at });
                const s = render(q.tool, params || {}, { id: `${id}-${letter(i)}`, label: q.caption || fam.title });
                const m = /viewBox="0 0 ([\d.]+) ([\d.]+)"/.exec(s);
                const w = m ? +m[1] : 560, h = m ? +m[2] : 320, k = CW / w;
                return { s, w: CW, h: h * k, bio: /class="fig-bio"/.test(s) };
            });
            const rows = [];
            for (let i = 0; i < kids.length; i += cols) rows.push(kids.slice(i, i + cols));
            let y = 0, body = '';
            rows.forEach((row, r) => {
                const rh = Math.max(...row.map(k => k.h));
                const shift = (cols - row.length) * (CW + GAP) / 2;      // centre a short last row
                row.forEach((k, c) => {
                    const i = r * cols + c, x = shift + c * (CW + GAP), q = ps[i];
                    // the panel keeps its own viewBox; placing it is only a nested <svg> with a position and size
                    const placed = k.s.replace(/^<svg /, `<svg x="${num(x, 1)}" y="${num(y + (rh - k.h) / 2, 1)}" width="${num(k.w, 1)}" height="${num(k.h, 1)}" `)
                        .replace(/<metadata data-answer-key="([^"]*)">/, `<metadata data-answer-key="$1" data-panel="${letter(i)}">`);
                    const cap = `${p.letters === false ? '' : `(${letter(i)}) `}${q.caption || ''}`.trim();
                    const capSvg = esc(cap).replace(/\*([^*]+)\*/g, '<tspan font-style="italic">$1</tspan>');
                    body += placed + (cap ? `<text x="${num(x + CW / 2, 1)}" y="${num(y + rh + 28, 1)}" font-size="21" text-anchor="middle" style="fill:var(--ink)">${capSvg}</text>` : '');
                });
                y += rh + CAP + (r < rows.length - 1 ? GAP : 0);
            });
            const W = cols * CW + (cols - 1) * GAP;
            return `<svg data-fig="${esc(id)}" class="fig-panels" viewBox="0 0 ${num(W, 0)} ${num(y, 0)}" role="img" aria-label="${esc(label)}" font-family="${kids.some(k => k.bio) ? 'Kalam, Caveat, cursive' : 'Caveat, Kalam, cursive'}">${body}</svg>`;
        }
    };

    /* ---- concept_tree: a classification chart (boxes joined by elbow lines, as books draw them). To understand it:
       tap a box for what puts a thing there (its test, from the chapter) and the chapter's examples; or a sorting quiz
       where the student taps the box a substance belongs in and, when wrong, gets the question to ask at the branch
       where the choice went astray. Presets carry the chapter's own tree, tests and examples. */
    const TREE_PRESETS = {
        // NCERT Chemistry 11, Ch 1, §1.2.2 and Fig 1.2; every test and example is from the text of §1.2
        matter: {
            root: {
                id: 'matter', label: 'Matter', test: 'Anything which has mass and occupies space.',
                question: 'Are all its particles the same in chemical nature?',
                examples: ['book', 'pen', 'water', 'air', 'living beings'],
                children: [
                    { id: 'mixtures', label: 'Mixtures', test: 'Particles of two or more pure substances, present in any ratio, so the composition is variable. The components can be separated by physical methods (hand-picking, filtration, crystallisation, distillation).',
                      question: 'Is its composition uniform throughout?', examples: ['sugar solution', 'air', 'tea'],
                      children: [
                          { id: 'homogeneous', label: 'Homogeneous Mixtures', test: 'The components mix completely: their particles are spread evenly, so the composition is the same throughout.', examples: ['sugar solution', 'air'] },
                          { id: 'heterogeneous', label: 'Heterogeneous Mixtures', test: 'The composition is not uniform throughout, and sometimes the different components can be seen.', examples: ['salt and sugar', 'grains and pulses with stones'] }
                      ] },
                    { id: 'pure', label: 'Pure Substances', test: 'All the particles are the same in chemical nature, so the composition is fixed.',
                      question: 'Are its particles made of only one type of atom?', examples: ['copper', 'silver', 'gold', 'water', 'glucose'],
                      children: [
                          { id: 'elements', label: 'Elements', test: 'Particles of only one type of atom: single atoms (sodium, copper) or molecules of two or more like atoms (H₂, N₂, O₂).', examples: ['sodium', 'copper', 'silver', 'hydrogen', 'oxygen'] },
                          { id: 'compounds', label: 'Compounds', test: 'Atoms of different elements joined in a fixed, definite ratio. Only chemical methods can separate them, and the compound\'s properties differ from its elements\'.', examples: ['water', 'ammonia', 'carbon dioxide', 'sugar'] }
                      ] }
                ]
            },
            quiz: [
                { name: 'sugar solution', answer: 'homogeneous', why: 'the sugar spreads evenly through the water: every drop is the same' },
                { name: 'salt and sugar', answer: 'heterogeneous', why: 'two kinds of crystals lie side by side; the mix is not the same everywhere' },
                { name: 'copper', answer: 'elements', why: 'its particles are copper atoms, one type of atom only' },
                { name: 'water', answer: 'compounds', why: 'every molecule is H₂O: hydrogen and oxygen in a fixed 2 : 1 ratio, split only by chemical methods' },
                { name: 'air', answer: 'homogeneous', why: 'its gases mix completely, so its composition is uniform throughout' },
                { name: 'oxygen gas', answer: 'elements', why: 'O₂ molecules have two atoms, but both are oxygen: one type of atom' },
                { name: 'glucose', answer: 'compounds', why: 'carbon, hydrogen and oxygen in a fixed ratio; physical methods cannot separate them' },
                { name: 'grains and pulses with stones', answer: 'heterogeneous', why: 'the parts can be seen and picked out by hand' },
                { name: 'carbon dioxide', answer: 'compounds', why: 'one carbon atom and two oxygen atoms in every molecule' },
                { name: 'sodium', answer: 'elements', why: 'its particles are sodium atoms' },
                { name: 'ammonia', answer: 'compounds', why: 'nitrogen and hydrogen combined in a fixed ratio (NH₃)' }
            ]
        }
    };
    function wrapWords(s, max) {
        const out = [];
        String(s || '').split('\n').forEach(par => {
            let cur = '';
            par.split(/\s+/).filter(Boolean).forEach(w => { if (cur && (cur + ' ' + w).length > max) { out.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w; });
            out.push(cur);
        });
        return out;
    }
    // the tree with every node's place: leaves side by side (a wider gap between families), parents over their children
    function treeOf(p) {
        const pre = p.preset ? TREE_PRESETS[p.preset] : null;
        const root = p.root || (pre && pre.root), quiz = p.items || (pre && pre.quiz) || [];
        const nodes = [], byId = {};
        const FS = 17, LH = 20;
        const walk = (n, depth, parent) => {
            const id = String(n.id || partKey(n.label));
            const lines = String(n.label).includes('\n') ? String(n.label).split('\n') : wrapWords(n.label, 16);
            const w = Math.max(84, Math.max(...lines.map(l => visibleText(l).length)) * FS * 0.54 + 26), h = lines.length * LH + 18;
            const m = { n, id, depth, parent, lines, w, h, kids: [] };
            nodes.push(m);
            if (byId[id]) m.dup = true;
            byId[id] = m;
            (n.children || []).forEach(c => m.kids.push(walk(c, depth + 1, m)));
            return m;
        };
        const top = walk(root, 0, null);
        const leaves = nodes.filter(m => !m.kids.length);
        let cursor = 0;
        leaves.forEach((m, i) => {
            const gap = i ? (leaves[i - 1].parent === m.parent ? 18 : 46) : 0;
            m.x = cursor + gap + m.w / 2; cursor = m.x + m.w / 2;
        });
        const centre = m => { if (m.kids.length) { m.kids.forEach(centre); m.x = (m.kids[0].x + m.kids[m.kids.length - 1].x) / 2; } };
        centre(top);
        // a wide parent can overlap its neighbour on the same row: push everything to its right along
        const depthMax = Math.max(...nodes.map(m => m.depth));
        const subtree = m => [m, ...m.kids.flatMap(subtree)];
        for (let pass = 0; pass < 20; pass++) {
            let moved = false;
            for (let d = 0; d <= depthMax; d++) {
                const row = nodes.filter(m => m.depth === d).sort((a, b) => a.x - b.x);
                row.slice(1).forEach((m, i) => {
                    const need = row[i].x + row[i].w / 2 + 24 - (m.x - m.w / 2);
                    if (need > 0.5) {
                        const first = leaves.indexOf(subtree(m).filter(k => !k.kids.length)[0]);
                        leaves.slice(first).forEach(k => { k.x += need; });
                        centre(top);
                        moved = true;
                    }
                });
            }
            if (!moved) break;
        }
        const minX = Math.min(...nodes.map(m => m.x - m.w / 2)), maxX = Math.max(...nodes.map(m => m.x + m.w / 2));
        const rowH = Math.max(...nodes.map(m => m.h)) + 56, W = Math.max(560, maxX - minX + 40), off = (W - (maxX - minX)) / 2 - minX;
        nodes.forEach(m => { m.x += off; m.y = 20 + m.depth * rowH; });
        const pathTo = id => { const out = []; for (let m = byId[id]; m; m = m.parent) out.unshift(m); return out; };
        return { top, nodes, byId, leaves, quiz, W, H: 20 + depthMax * rowH + Math.max(...nodes.map(m => m.h)) + 16, pathTo, FS, LH };
    }
    // the hint after a wrong tap: the question to ask where the right and the tapped boxes part ways
    function treeHint(t, item, tapped) {
        const a = t.pathTo(item.answer), b = t.pathTo(tapped), mine = t.byId[tapped];
        if (a.includes(mine)) return `Yes, ${item.name} is in ${visibleText(mine.n.label).toLowerCase()}. Go one box further down: ${mine.n.question || 'which of these fits?'}`;
        let i = 0;
        while (i < a.length && i < b.length && a[i] === b[i]) i++;
        const fork = a[i - 1];
        return `Not ${visibleText(mine.n.label).toLowerCase()}: ${mine.n.test || ''} Ask at "${visibleText(fork.n.label)}": ${fork.n.question || 'which branch fits?'}`;
    }
    FAMILIES.concept_tree = {
        title: 'Classification chart (concept tree): tap a box, or sort substances into it',
        use_when: 'Any textbook classification chart drawn as boxes joined by lines: matter into mixtures and pure substances '
            + '(NCERT Chem 11 Fig 1.2, preset "matter"), kinds of numbers, forces, tissues. To understand it: tap a box for '
            + 'its test and the chapter\'s examples (explore), or a quiz where the student taps the box a substance belongs '
            + 'in and gets the question to ask at the branch where they went wrong.',
        subjects: ['Chemistry', 'Physics', 'Biology', 'Mathematics', 'Social Science'],
        params: {
            preset: { type: 'string', enum: Object.keys(TREE_PRESETS), desc: 'a chapter\'s own tree with its tests, examples and quiz' },
            root: { type: 'object', desc: 'or your own tree: {id, label, test, question, examples: [...], children: [...]}; label may contain \\n' },
            items: { type: 'array', desc: 'quiz items {name, answer: <node id>, why} (default: the preset\'s)' },
            selected: { type: 'string', desc: 'explore: the box whose test and examples are shown (a tap)' },
            quiz: { type: 'boolean', desc: 'the sorting quiz: tap the box where the substance belongs' },
            quiz_at: { type: 'number', min: 0, desc: 'quiz: which item (0 = first)' },
            picked: { type: 'string', desc: 'quiz: the right box, once found' },
            wrong: { type: 'array', desc: 'quiz: wrong taps on this item' },
            score: { type: 'number', min: 0, desc: 'quiz: items right at the first tap' },
            tried: { type: 'number', min: 0, desc: 'quiz: items finished' }
        },
        parts: 'node-<id> for each box (with its line to the parent)',
        example: { preset: 'matter' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (p.root != null && (typeof p.root !== 'object' || Array.isArray(p.root))) errs.push('root must be an object');
            if (errs.length) return errs;
            if (!p.root && !p.preset) return ['give a preset or a root'];
            const bad = [];
            const check = (n, d) => {
                if (!n || typeof n !== 'object' || !n.label) return bad.push('every node needs a label');
                if (d > 4) return bad.push('at most 5 levels');
                if (n.children != null && !Array.isArray(n.children)) return bad.push(`${n.label}: children must be a list`);
                (n.children || []).forEach(c => check(c, d + 1));
            };
            check(p.root || TREE_PRESETS[p.preset].root, 0);
            if (bad.length) return bad;
            const t = treeOf(p);
            if (t.nodes.some(m => m.dup)) errs.push('node ids must be unique');
            if (t.leaves.length > 9) errs.push('at most 9 boxes in the bottom row');
            if (p.selected != null && !t.byId[p.selected]) errs.push(`selected: no box "${p.selected}"`);
            t.quiz.forEach((q, i) => { if (!q || !q.name || !t.byId[q.answer]) errs.push(`items[${i}] needs a name and an answer that is a box id`); });
            if (p.quiz && !t.quiz.length) errs.push('the quiz needs items');
            if (p.quiz_at != null && (!Number.isInteger(p.quiz_at) || p.quiz_at >= t.quiz.length)) errs.push(`quiz_at must be a whole number below ${t.quiz.length}`);
            if (p.picked != null && !t.byId[p.picked]) errs.push(`picked: no box "${p.picked}"`);
            (p.wrong || []).forEach(w => { if (!t.byId[w]) errs.push(`wrong: no box "${w}"`); });
            return errs;
        },
        act(p, action) {
            const t = treeOf(p);
            if (action === 'next' && p.quiz) return Object.assign({}, p, { quiz_at: ((p.quiz_at || 0) + 1) % t.quiz.length, picked: null, wrong: [] });
            const m = /^node:(.+)$/.exec(action || '');
            if (!m || !t.byId[m[1]]) return null;
            if (!p.quiz) return Object.assign({}, p, { selected: p.selected === m[1] ? null : m[1] });
            if (p.picked) return null;
            const item = t.quiz[p.quiz_at || 0], wrong = p.wrong || [];
            if (m[1] === item.answer) return Object.assign({}, p, { picked: m[1], score: (p.score || 0) + (wrong.length ? 0 : 1), tried: (p.tried || 0) + 1 });
            return Object.assign({}, p, { wrong: wrong.includes(m[1]) ? wrong : wrong.concat([m[1]]) });
        },
        compute(p) {
            const t = treeOf(p);
            const out = { boxes: t.nodes.map(m => ({ id: m.id, label: visibleText(m.n.label).replace(/\n/g, ' '), level: m.depth, parent: m.parent ? m.parent.id : null })) };
            if (p.selected) { const s = t.byId[p.selected]; Object.assign(out, { selected: s.id, path: t.pathTo(s.id).map(m => m.id), test: s.n.test || null, examples: s.n.examples || [] }); }
            if (p.quiz) {
                const item = t.quiz[p.quiz_at || 0], wrong = p.wrong || [];
                Object.assign(out, { item: item.name, answer: item.answer, picked: p.picked || null, right: p.picked === item.answer,
                    hint: !p.picked && wrong.length ? treeHint(t, item, wrong[wrong.length - 1]) : null, why: p.picked ? item.why : null,
                    score: p.score || 0, tried: p.tried || 0, of: t.quiz.length });
            }
            return out;
        },
        readout(p) {
            const c = this.compute(p);
            if (p.quiz) return [['sort', c.item], ['score', `${c.score} right first time, of ${c.tried}`], ['now', c.right ? 'right: tap Next' : c.hint ? 'try again (hint below the chart)' : 'tap a box', c.right ? 'good' : c.hint ? 'bad' : undefined]];
            if (c.selected) return [['box', c.path.map(id => visibleText(treeOf(p).byId[id].n.label).replace(/\n/g, ' ')).join(' → ')]];
            return [['tap', 'a box to see what puts a thing there']];
        },
        render(p, id, label) {
            const t = treeOf(p), FS = t.FS, LH = t.LH;
            const item = p.quiz ? t.quiz[p.quiz_at || 0] : null, wrong = p.wrong || [];
            const lit = new Set(p.selected ? t.pathTo(p.selected).map(m => m.id) : p.picked ? t.pathTo(p.picked).map(m => m.id) : []);
            const GOOD = 'var(--green, #1E7B4E)', BAD = 'var(--red, #C0392B)', LIT = 'var(--amber, #A86A12)';
            let s = `<defs><linearGradient id="${id}-box" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF3F8"/><stop offset="0.55" stop-color="#FAD3E4"/><stop offset="1" stop-color="#F0B1CC"/></linearGradient>`
                + `<linearGradient id="${id}-good" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F1FBF5"/><stop offset="1" stop-color="#BFE6CF"/></linearGradient>`
                + `<linearGradient id="${id}-bad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF4F2"/><stop offset="1" stop-color="#F3C1BA"/></linearGradient></defs>`;
            // elbow lines: down from the parent, along, down into each child
            t.nodes.filter(m => m.kids.length).forEach(m => {
                const yb = m.y + m.h, yc = m.kids[0].y, ym = (yb + yc) / 2, xs = m.kids.map(k => k.x);
                s += `<g style="stroke:var(--ink, #22357A);fill:none" stroke-width="1.5"><path d="M${num(m.x, 1)},${num(yb, 1)} V${num(ym, 1)} M${num(Math.min(...xs), 1)},${num(ym, 1)} H${num(Math.max(...xs), 1)}"/></g>`;
                m.kids.forEach(k => {
                    const on = lit.has(k.id) && lit.has(m.id);
                    s += `<g data-figpart="${esc(id)}:node-${esc(k.id)}"><path d="M${num(k.x, 1)},${num(ym, 1)} V${num(k.y, 1)}${on ? ` M${num(m.x, 1)},${num(ym, 1)} H${num(k.x, 1)}` : ''}" style="stroke:${on ? LIT : 'var(--ink, #22357A)'};fill:none" stroke-width="${on ? 3 : 1.5}"/></g>`;
                });
                if (lit.has(m.id) && m.kids.some(k => lit.has(k.id))) s += `<path d="M${num(m.x, 1)},${num(yb, 1)} V${num(ym, 1)}" style="stroke:${LIT};fill:none" stroke-width="3"/>`;
            });
            t.nodes.forEach(m => {
                const x0 = m.x - m.w / 2, isLit = lit.has(m.id), isSel = p.selected === m.id;
                const right = p.quiz && p.picked === m.id, isWrong = p.quiz && !p.picked && wrong.includes(m.id);
                const fill = right ? `url(#${id}-good)` : isWrong ? `url(#${id}-bad)` : `url(#${id}-box)`;
                const stroke = right ? GOOD : isWrong ? BAD : isSel ? LIT : '#7A2550';
                const act = ` data-act="node:${esc(m.id)}" tabindex="0" role="button" aria-label="${esc(visibleText(m.n.label).replace(/\n/g, ' '))}" style="cursor:pointer"`;
                s += `<g data-figpart="${esc(id)}:node-${esc(m.id)}"${act}>`
                    + `<rect x="${num(x0 + 3, 1)}" y="${num(m.y + 4, 1)}" width="${num(m.w, 1)}" height="${m.h}" rx="3" style="fill:rgba(60,20,40,.16)"/>`
                    + `<rect x="${num(x0, 1)}" y="${m.y}" width="${num(m.w, 1)}" height="${m.h}" rx="3" style="fill:${fill};stroke:${stroke}" stroke-width="${isSel || right || isWrong ? 3 : isLit ? 2.2 : 1.4}"/>`
                    + `<text x="${num(m.x, 1)}" y="${num(m.y + 9 + FS * 0.92, 1)}" font-size="${FS}" font-weight="700" text-anchor="middle" style="fill:#2A1420">`
                    + m.lines.map((l, i) => `<tspan x="${num(m.x, 1)}"${i ? ` dy="${LH}"` : ''}>${richText(l)}</tspan>`).join('') + '</text></g>';
            });
            // below the chart: the tapped box explained, or the quiz card
            let y = t.H + 6, panel = '';
            const W = t.W, put = (txt, o = {}) => {
                wrapWords(txt, o.chars || Math.floor((W - 48) / ((o.size || 16) * 0.5))).forEach(ln => {
                    panel += `<text x="${o.x || 24}" y="${num(y + (o.size || 16), 1)}" font-size="${o.size || 16}"${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${o.color || 'var(--ink, #22357A)'}">${richText(ln)}</text>`;
                    y += (o.size || 16) * 1.3;
                });
                y += 4;
            };
            const chips = (list, col) => {
                let x = 24, cy = y + 4;
                list.forEach(e => {
                    const w = visibleText(e).length * 15 * 0.5 + 22;
                    if (x + w > W - 20) { x = 24; cy += 32; }
                    panel += `<rect x="${num(x, 1)}" y="${num(cy, 1)}" width="${num(w, 1)}" height="25" rx="12.5" style="fill:#FFF7FB;stroke:${col}" stroke-width="1.3"/><text x="${num(x + w / 2, 1)}" y="${num(cy + 17.5, 1)}" font-size="15" text-anchor="middle" style="fill:var(--ink, #22357A)">${richText(e)}</text>`;
                    x += w + 8;
                });
                y = cy + 36;
            };
            if (p.quiz) {
                const c = this.compute(p);
                panel += `<rect x="12" y="${num(y, 1)}" width="${num(W - 24, 1)}" height="__H__" rx="10" style="fill:var(--sticky, #FFF8DC);stroke:var(--pencil, #6B6F7A)" stroke-width="1"/>`;
                const top = y; y += 8;
                put(`Sort this (${(p.quiz_at || 0) + 1} of ${c.of}): ${item.name}`, { size: 19, weight: 700 });
                if (c.right) put(`✓ ${visibleText(t.byId[c.answer].n.label).replace(/\n/g, ' ')}: ${item.why}.`, { color: GOOD, weight: 700 });
                else if (c.hint) put(c.hint, { color: BAD });
                else put('Tap the box where it belongs.', { color: 'var(--pencil, #6B6F7A)' });
                put(`Right first time: ${c.score} of ${c.tried}`, { size: 14, color: 'var(--pencil, #6B6F7A)' });
                if (c.right) {
                    panel += `<g data-act="next" tabindex="0" role="button" aria-label="next substance" style="cursor:pointer"><rect x="${num(W - 130, 1)}" y="${num(y - 30, 1)}" width="100" height="30" rx="15" style="fill:${GOOD}"/><text x="${num(W - 80, 1)}" y="${num(y - 9, 1)}" font-size="16" font-weight="700" text-anchor="middle" style="fill:#fff">Next ▸</text></g>`;
                }
                y += 6;
                panel = panel.replace('__H__', num(y - top, 1));
                y += 8;
            } else if (p.selected) {
                const sel = t.byId[p.selected];
                put(t.pathTo(sel.id).map(m => visibleText(m.n.label).replace(/\n/g, ' ')).join('  →  '), { size: 18, weight: 700, color: LIT });
                if (sel.n.test) put(sel.n.test);
                if (sel.n.question && sel.kids.length) put(`To go further down, ask: ${sel.n.question}`, { color: 'var(--pencil, #6B6F7A)' });
                if ((sel.n.examples || []).length) { put('Examples in the chapter:', { size: 14, color: 'var(--pencil, #6B6F7A)' }); y -= 6; chips(sel.n.examples, '#7A2550'); }
            }
            return `<svg data-fig="${esc(id)}" class="fig-tree" viewBox="0 0 ${num(W, 0)} ${num(Math.max(t.H, y + 4), 0)}" role="img" aria-label="${esc(label)}" font-family="Kalam, Caveat, cursive">${s}${panel}</svg>`;
        }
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
    /* ==========================================================================
       Live figures. A family may declare
         controls: [{param, label, min, max, step, unit}]   sliders shown in the notes; param is a path into the
                   values ('theta', 'forces.0.points.1.1'); paths: [...] moves several values together;
                   controls(params) may also be a function of the values (a slider's range can depend on them)
         readout(params) → [[label, value, tone?], ...]      numbers worked out from the current values
       renderLive() returns the figure with its sliders as HTML (a figure without controls is returned as it is);
       wireLive(root) makes every live figure inside root respond. A question draws the same tool and values with
       render(): its own fixed numbers, no sliders and no readout, so the figure never gives the answer away.
       A figure in a note or the bank can narrow or retune its sliders: controls: ['theta', {param: 'd', max: 20}].
       A slider may name its values (names: ['real', 'aufbau guess'], from min upwards) to choose between modes.
       Presentation (2026-11-15): a family or a note block may also give
         presets: [{label, values: {param: v, ...}}]   chips above the sliders that jump to a named case ("Edge",
                   "Towards the hinge"); the chosen chip stays lit until a slider moves
         cards: true   the readout drawn as big coloured numbers (tone = the quantity's colour: blue, green, red,
                   amber, good), the way a teacher writes the answer large on the board
       A family may also declare
         act(params, action) → params   parts drawn with data-act="<action>" (and tabindex="0") respond to a tap, a
                   click or Enter: the figure is redrawn with the returned values (e.g. place an electron in a box).
                   tappable(params) → boolean (optional): whether these values draw anything to tap (the panel's
                   "tap the figure" hint shows only then).
       A family may also declare
         animate: {param, end(params) → seconds, label}   the figure plays in time: Play / Pause, a time scrubber and a
                   speed choice; each frame renders the same tool with params[param] = the time (seconds of motion,
                   played in real time at 1×). Without that param the tool draws its still, textbook figure, so a
                   question (render, no param) never moves. A note block can switch it off: animate: false.
                   With scroll: true the time also follows the page: the figure stays pinned on screen while the page
                   scrolls SCROLL_PX per second of motion, so reading on plays it; Play or the scrubber take over
                   until "Follow scroll" is tapped again.
         afterPaint(el, params)   called after each frame is drawn on the page, for placing what needs the laid-out
                   page (worked_steps moves a copied number between the words and the picture)
       ========================================================================== */
    const getPath = (o, path) => String(path).split('.').reduce((a, k) => (a == null ? a : a[k]), o);
    function setPath(o, path, v) {
        const out = JSON.parse(JSON.stringify(o)), keys = String(path).split('.');
        let a = out;
        for (const k of keys.slice(0, -1)) { if (a[k] == null) return out; a = a[k]; }
        a[keys[keys.length - 1]] = v;
        return out;
    }
    const stepDigits = s => { const t = String(s || 1); return t.includes('.') ? t.split('.')[1].length : 0; };
    function liveControls(tool, params, only) {
        const fam = FAMILIES[tool];
        if (!fam || !fam.controls) return [];
        const all = typeof fam.controls === 'function' ? fam.controls(params || {}) : fam.controls;
        let list = all;
        if (Array.isArray(only)) {
            list = only.map(c => typeof c === 'string' ? all.find(x => x.param === c)
                : Object.assign({}, all.find(x => x.param === c.param) || {}, c)).filter(Boolean);
        }
        return list.filter(c => c && c.param != null && c.min != null && c.max != null && typeof getPath(params || {}, c.param) === 'number');
    }
    function readoutRows(tool, params) {
        const fam = FAMILIES[tool];
        if (!fam || typeof fam.readout !== 'function') return [];
        try { return fam.readout(params || {}) || []; } catch (e) { return []; }
    }
    const readoutHtml = rows => rows.map(([k, v, tone]) =>
        `<div class="fl-row${tone ? ` fl-${esc(tone)}` : ''}"><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('');
    const livePresets = (tool, opts) => (Array.isArray(opts.presets) ? opts.presets : (FAMILIES[tool] || {}).presets || [])
        .filter(q => q && q.label && q.values && typeof q.values === 'object');
    const ctlValue = (c, v) => (c.names && c.names[Math.round(v - (c.min || 0))] != null ? c.names[Math.round(v - (c.min || 0))]
        : `${num(v, c.digits != null ? c.digits : stepDigits(c.step))}${c.unit ? ` ${c.unit}` : ''}`);
    function liveAnim(tool, params) {
        const a = (FAMILIES[tool] || {}).animate;
        if (!a) return null;
        let end = 0;
        try { end = +a.end(params || {}) || 0; } catch (e) { end = 0; }
        return end > 0 ? { param: a.param || 'at', end, label: a.label || 't', scroll: !!a.scroll } : null;
    }
    const SCROLL_PX = 130;   // page scrolled per second of motion for a scroll-driven figure (animate.scroll)
    const timeText = (an, t) => `${an.label} = ${(Math.round(t * 100) / 100).toFixed(2)} s`;
    function renderLive(tool, params, opts = {}) {
        const art = renderSafe(tool, params, opts);
        const ctl = opts.interactive === false ? [] : liveControls(tool, params, opts.controls);
        const an = opts.interactive === false || opts.animate === false ? null : liveAnim(tool, params);
        const fm = FAMILIES[tool] || {}, acts = opts.interactive !== false && typeof fm.act === 'function' && (typeof fm.tappable !== 'function' || !!fm.tappable(params || {}));
        if (!ctl.length && !an && !acts) return art;
        const pre = opts.interactive === false ? [] : livePresets(tool, opts), cards = opts.cards != null ? !!opts.cards : !!fm.cards;
        const chips = pre.length ? `<div class="fl-presets" role="group" aria-label="cases">${pre.map((q, i) =>
            `<button type="button" class="fl-preset" data-preset="${i}" aria-pressed="false">${esc(q.label)}</button>`).join('')}</div>` : '';
        const sliders = ctl.map(c => {
            const v = getPath(params, c.param);
            return `<label class="fl-ctl"><span class="fl-name">${esc(c.label || c.param)}</span>
                <input type="range" min="${c.min}" max="${c.max}" step="${c.step || 1}" value="${v}" data-param="${esc(c.param)}"${c.paths ? ` data-paths="${esc(c.paths.join(' '))}"` : ''} aria-label="${esc(c.label || c.param)}">
                <output>${esc(ctlValue(c, v))}</output></label>`;
        }).join('');
        const state = { tool, params, opts: { id: opts.id, label: opts.label }, controls: ctl, anim: an, presets: pre };
        const play = an ? `<div class="fl-play"><button type="button" class="fl-go" aria-label="Play"><i class="fa-solid fa-play" aria-hidden="true"></i><span>Play</span></button>
                <input type="range" class="fl-time" min="0" max="${num(an.end, 3)}" step="0.01" value="0" aria-label="time">
                <output class="fl-tout">${esc(timeText(an, 0))}</output>
                <select class="fl-speed" aria-label="speed"><option value="0.25">¼×</option><option value="0.5">½×</option><option value="1" selected>1×</option><option value="2">2×</option></select>${an.scroll ? `
                <button type="button" class="fl-follow" aria-pressed="true"><i class="fa-solid fa-computer-mouse" aria-hidden="true"></i><span>Follow scroll</span></button>` : ''}</div>` : '';
        const head = ctl.length ? 'Try it: change the numbers' + (acts ? ' or tap the figure' : '') + (an ? (an.scroll ? ', then scroll or play' : ', then play') : '')
            : acts ? 'Try it: tap the figure' + (an ? ', or play' : '') : an && an.scroll ? 'Scroll to play it, or press Play' : 'Watch it move';
        return `<div class="fig-live" data-live="${esc(JSON.stringify(state))}"><div class="fl-art">${art}</div>
            <div class="fl-panel"><div class="fl-head"><span><i class="fa-solid fa-${an ? 'film' : 'sliders'}" aria-hidden="true"></i> ${head}</span>
                <button type="button" class="fl-reset">Reset</button></div>
                ${play}${chips}<div class="fl-ctls">${sliders}</div><dl class="fl-out${cards ? ' fl-cards' : ''}">${readoutHtml(readoutRows(tool, params))}</dl></div></div>`;
    }
    function wireLive(root) {
        if (!root || !root.querySelectorAll) return;
        root.querySelectorAll('.fig-live').forEach(box => {
            if (box.dataset.wired === '1') return;
            box.dataset.wired = '1';
            let st;
            try { st = JSON.parse(box.dataset.live); } catch (e) { return; }
            const base = st.params;
            let params = base, frame = 0;
            const fam0 = FAMILIES[st.tool] || {};
            const paint = () => {
                const art = box.querySelector('.fl-art');
                art.innerHTML = renderSafe(st.tool, params, st.opts);
                box.querySelector('.fl-out').innerHTML = readoutHtml(readoutRows(st.tool, params));
                if (typeof fam0.afterPaint === 'function') { try { fam0.afterPaint(art, params); } catch (e) { /* a placement only */ } }
            };
            const draw = () => { cancelAnimationFrame(frame); frame = requestAnimationFrame(paint); };
            // animation: params[an.param] is the time shown; playing advances it in real time × speed
            const an = st.anim, go = box.querySelector('.fl-go'), bar = box.querySelector('.fl-time'), tout = box.querySelector('.fl-tout');
            let t = null, end = an ? an.end : 0, playing = false, last = 0, loop = 0;
            const setTime = v => {
                t = v;
                if (v == null) { params = Object.assign({}, params); delete params[an.param]; } else params = setPath(params, an.param, v);
                bar.value = v || 0;
                tout.textContent = timeText(an, v || 0);
                const hint = box.querySelector('.fl-hint');
                if (hint) {
                    hint.querySelector('i').style.width = `${Math.round(100 * (v || 0) / (end || 1))}%`;
                    hint.lastElementChild.textContent = (v || 0) >= end ? 'Done: keep reading' : 'Keep scrolling to play';
                }
            };
            const setPlaying = on => {
                playing = on;
                go.innerHTML = `<i class="fa-solid fa-${on ? 'pause' : 'play'}" aria-hidden="true"></i><span>${on ? 'Pause' : t != null && t >= end ? 'Replay' : 'Play'}</span>`;
                go.setAttribute('aria-label', on ? 'Pause' : 'Play');
                box.classList.toggle('fl-playing', on);
            };
            const stop = () => { setPlaying(false); cancelAnimationFrame(loop); };
            const tick = now => {
                if (!playing) return;
                const speed = +box.querySelector('.fl-speed').value || 1;
                setTime(Math.min(end, (t || 0) + Math.min(0.1, (now - last) / 1000) * speed));
                last = now;
                paint();
                if (t >= end) { setPlaying(false); return; }
                loop = requestAnimationFrame(tick);
            };
            const newEnd = () => {
                const a = liveAnim(st.tool, params);
                end = a ? a.end : 0;
                bar.max = num(end, 3);
                if (t != null && t > end) setTime(end);
                sizeTrack();
            };
            if (an) {
                go.addEventListener('click', () => {
                    if (playing) return stop();
                    setFollow(false);
                    if (t == null || t >= end) setTime(0);
                    setPlaying(true);
                    last = performance.now();
                    loop = requestAnimationFrame(tick);
                });
                bar.addEventListener('input', () => { setFollow(false); setTime(+bar.value); stop(); draw(); });
            }
            // scroll: true: the figure is pinned below the page's sticky bars inside a taller track, and the time follows
            // the scroll through that track (SCROLL_PX of page per second of motion) until Play or the scrubber take
            // over; "Follow scroll" hands it back. Under the figure a thin bar shows how far it has played. Outside a track (a
            // docked copy) the scroll has no say.
            const follow = an && an.scroll ? box.querySelector('.fl-follow') : null;
            let following = !!follow, pend = 0, track = null;
            function setFollow(on) {
                if (!follow) return;
                following = on;
                follow.setAttribute('aria-pressed', on ? 'true' : 'false');
            }
            const stickTop = () => document.querySelectorAll('.nb-bar, .topic-bar').length
                ? Math.max(0, ...[...document.querySelectorAll('.nb-bar, .topic-bar')].filter(e => /sticky|fixed/.test(getComputedStyle(e).position))
                    .map(e => e.getBoundingClientRect().bottom)) + 8 : 8;
            function sizeTrack() {
                if (!track) return;
                const top = stickTop();
                track.style.setProperty('--fl-top', `${top}px`);
                track.style.setProperty('--fl-room', `${Math.max(200, (window.innerHeight || 600) - top - 16)}px`);
                track.style.height = `${track.firstElementChild.getBoundingClientRect().height + end * SCROLL_PX}px`;
            }
            if (follow && !box.closest('.fig-dock')) {
                const art = box.querySelector('.fl-art');
                track = document.createElement('div');
                track.className = 'fl-track';
                track.innerHTML = '<div class="fl-pin"><div class="fl-hint" aria-hidden="true"><b><i></i></b><span>Keep scrolling to play</span></div></div>';
                art.before(track);
                track.firstElementChild.prepend(art);
            }
            const fromScroll = () => {
                pend = 0;
                if (!box.isConnected) { document.removeEventListener('scroll', onScroll, true); window.removeEventListener('resize', onResize); return; }
                if (!following || playing || !track) return;
                const r = track.getBoundingClientRect(), h = track.firstElementChild.getBoundingClientRect().height;
                if (!r.height || r.height <= h) return;
                const p = Math.max(0, Math.min(1, (stickTop() - r.top) / (r.height - h)));
                const v = Math.round(p * end * 100) / 100;
                if (v === t) return;
                setTime(v);
                setPlaying(false);
                paint();
            };
            function onScroll() { if (!pend) pend = requestAnimationFrame(fromScroll); }
            function onResize() { sizeTrack(); onScroll(); }
            if (follow) {
                sizeTrack();
                document.addEventListener('scroll', onScroll, { passive: true, capture: true });
                window.addEventListener('resize', onResize);
                follow.addEventListener('click', () => { stop(); setFollow(!following); onScroll(); });
                onScroll();
            }
            // presets: a chip sets several values at once and moves their sliders
            const lightPreset = i => box.querySelectorAll('.fl-preset').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.preset === i)));
            box.addEventListener('click', e => {
                const b = e.target.closest('.fl-preset');
                if (!b || !st.presets) return;
                const q = st.presets[+b.dataset.preset];
                if (!q) return;
                Object.entries(q.values).forEach(([pth, v]) => { params = setPath(params, pth, v); });
                box.querySelectorAll('input[data-param]').forEach(r => {
                    const v = getPath(params, r.dataset.param);
                    if (typeof v === 'number') { r.value = v; r.nextElementSibling.textContent = ctlValue(st.controls.find(x => x.param === r.dataset.param) || {}, v); }
                });
                lightPreset(+b.dataset.preset);
                if (an) newEnd();
                draw();
            });
            box.addEventListener('input', e => {
                const r = e.target.closest('input[data-param]');
                if (!r) return;
                lightPreset(-1);
                const v = +r.value, paths = r.dataset.paths ? r.dataset.paths.split(' ') : [r.dataset.param];
                paths.forEach(pth => { params = setPath(params, pth, v); });
                const c = st.controls.find(x => x.param === r.dataset.param) || {};
                r.nextElementSibling.textContent = ctlValue(c, v);
                if (an) newEnd();
                draw();
            });
            // a figure may act on a tap: parts drawn with data-act="<action>" call the family's act(params, action) → params
            const fam = FAMILIES[st.tool];
            if (fam && typeof fam.act === 'function') {
                const doAct = (el, fromKey) => {
                    let next;
                    try { next = fam.act(params, el.getAttribute('data-act')); } catch (e) { return; }
                    if (!next || validate(st.tool, next).length) return;
                    params = next;
                    if (an) newEnd();
                    // a tap may change a value that also has a slider: move the slider to it
                    box.querySelectorAll('input[data-param]').forEach(r => {
                        const v = getPath(params, r.dataset.param);
                        if (typeof v === 'number' && +r.value !== v) { r.value = v; r.nextElementSibling.textContent = ctlValue(st.controls.find(x => x.param === r.dataset.param) || {}, v); }
                    });
                    paint();
                    const again = fromKey && box.querySelector(`.fl-art [data-act="${typeof CSS !== 'undefined' && CSS.escape ? CSS.escape(el.getAttribute('data-act')) : el.getAttribute('data-act')}"]`);
                    if (again && again.focus) again.focus();
                };
                box.querySelector('.fl-art').addEventListener('click', e => { const el = e.target.closest('[data-act]'); if (el) { e.stopPropagation(); doAct(el); } });
                box.querySelector('.fl-art').addEventListener('keydown', e => {
                    const el = e.target.closest && e.target.closest('[data-act]');
                    if (el && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); doAct(el, true); }
                });
            }
            box.querySelector('.fl-reset').addEventListener('click', () => {
                if (an) { stop(); t = null; end = an.end; bar.max = num(end, 3); bar.value = 0; tout.textContent = timeText(an, 0); setPlaying(false); }
                params = base;
                lightPreset(-1);
                box.querySelectorAll('input[data-param]').forEach(r => {
                    const c = st.controls.find(x => x.param === r.dataset.param) || {}, v = getPath(base, r.dataset.param);
                    r.value = v;
                    r.nextElementSibling.textContent = ctlValue(c, v);
                });
                draw();
                if (follow) { setFollow(true); onScroll(); }
            });
        });
    }

    function catalog(filter = {}) {
        return Object.entries(FAMILIES)
            .filter(([, f]) => !filter.subject || f.subjects.includes(filter.subject))
            .map(([name, f]) => ({
                tool: name, title: f.title, use_when: f.use_when, subjects: f.subjects, parts: f.parts,
                params: Object.fromEntries(Object.entries(f.params).map(([k, s]) => [k, `${s.type}${s.required ? ', required' : ''}${s.min != null ? `, ≥ ${s.min}` : ''}${s.max != null ? `, ≤ ${s.max}` : ''}${s.enum ? `, one of ${s.enum.join('|')}` : ''}${s.desc ? `: ${s.desc}` : ''}`])),
                example: f.example,
                ...(f.compute || f.readout ? { computes: 'compute(tool, params) returns the numbers it works out' } : {}),
                ...(f.controls ? { sliders: (typeof f.controls === 'function' ? f.controls(f.example || {}) : f.controls).map(c => c.param) } : {})
            }));
    }

    /* Part highlighting: a label and its part share data-figpart="<figure id>:<part>". Lighting one lights both,
       plus anything drawn inside it; everything else in the figure fades (CSS: .has-lit, .lit, .lit-path). */
    function setLit(svgEl, fp) {
        svgEl.querySelectorAll('.lit, .lit-path').forEach(el => el.classList.remove('lit', 'lit-path'));
        if (fp) {
            const sel = `[data-figpart="${typeof CSS !== 'undefined' && CSS.escape ? CSS.escape(fp) : fp}"]`;
            svgEl.querySelectorAll(sel).forEach(el => {
                el.classList.add('lit');
                el.querySelectorAll('[data-figpart]').forEach(d => d.classList.add('lit'));
                for (let a = el.parentElement; a && a !== svgEl; a = a.parentElement) a.classList.add('lit-path');
            });
        }
        svgEl.classList.toggle('has-lit', !!fp && !!svgEl.querySelector('.lit'));
    }
    // hover, keyboard focus and tap (phones) inside `container`: tap a label or a part to pin it, tap elsewhere to clear
    function interact(container) {
        let pinned = null;
        const partOf = t => t && t.closest && t.closest('svg[data-fig] [data-figpart]');
        const svgOf = p => p.closest('svg[data-fig]');
        const clearAll = () => container.querySelectorAll('svg.has-lit').forEach(s => setLit(s, null));
        container.addEventListener('mouseover', e => { const p = partOf(e.target); if (p && !pinned) setLit(svgOf(p), p.dataset.figpart); });
        container.addEventListener('mouseout', e => {
            const p = partOf(e.target);
            if (p && !pinned && !(e.relatedTarget && svgOf(p).contains(e.relatedTarget) && partOf(e.relatedTarget))) setLit(svgOf(p), null);
        });
        container.addEventListener('click', e => {
            const p = partOf(e.target);
            if (!p) { if (pinned) { pinned = null; clearAll(); } return; }
            e.stopPropagation();
            const fp = p.dataset.figpart;
            clearAll();
            if (pinned === fp) { pinned = null; return; }
            pinned = fp;
            setLit(svgOf(p), fp);
        });
        document.addEventListener('click', e => { if (pinned && !container.contains(e.target)) { pinned = null; clearAll(); } });
    }

    // subject packs (figures-bio.js, …) add their tools here; they share the helpers below so every figure looks alike
    function register(name, fam) {
        if (!name || !fam || typeof fam.render !== 'function' || typeof fam.validate !== 'function') {
            throw new Error('register(name, {title, use_when, subjects, params, parts, example, validate, render})');
        }
        FAMILIES[name] = Object.assign({ subjects: [], params: {}, parts: '', example: {} }, fam);
    }
    const kit = { esc, num, deg, cvar, P, richText, visibleText, texToSvg, partKey, checkParams, textBox, labelPlacer, compileFn, defs, svg, T, arrow, labelAt, axes, MK, COLORS };

    /* What a figure works out, as data (for an LLM writing the explanation, and for checks): a family's own
       compute(params), else its readout rows as {label: value}. The figure and the text then use the same numbers. */
    function compute(tool, params) {
        const fam = FAMILIES[tool];
        if (!fam) throw new Error(`unknown figure tool "${tool}"`);
        const errs = validate(tool, params);
        if (errs.length) throw new Error(errs.join('; '));
        if (typeof fam.compute === 'function') return fam.compute(params || {});
        return Object.fromEntries(readoutRows(tool, params).map(([k, v]) => [k, v]));
    }
    /* ==========================================================================
       Science shared by the physics and chemistry packs (QXFigures.sci): constants, the colour of a wavelength and
       the hydrogen-like wave functions. Figures compute from these, never from numbers read off a book's drawing.
       ========================================================================== */
    const sci = (function () {
        // CODATA 2018 (SI exact where marked); lengths in m unless named
        const K = {
            h: 6.62607015e-34,          // J s (exact)
            c: 299792458,               // m/s (exact)
            e: 1.602176634e-19,         // C (exact)
            kB: 1.380649e-23,           // J/K (exact)
            NA: 6.02214076e23,          // 1/mol (exact)
            me: 9.1093837015e-31,       // kg
            mp: 1.67262192369e-27,      // kg
            eps0: 8.8541878128e-12,     // F/m
            a0: 5.29177210903e-11,      // Bohr radius, m
            Rinf: 10973731.568160,      // Rydberg constant, 1/m
            sigma: 5.670374419e-8,      // Stefan–Boltzmann, W m⁻² K⁻⁴
            bWien: 2.897771955e-3       // Wien displacement, m K
        };
        K.RH = K.Rinf / (1 + K.me / K.mp);              // hydrogen (reduced mass): 1.09678 × 10⁷ m⁻¹
        K.u = 1.66053906660e-27;                          // atomic mass unit, kg
        // nucleus masses of the hydrogen-like species (atomic mass − Z electrons; binding energy negligible here)
        K.nucleus = { 1: K.mp, 2: 4.001506179127 * K.u, 3: 7.0160034366 * K.u - 3 * K.me, 4: 9.0121831 * K.u - 4 * K.me, 5: 11.0093054 * K.u - 5 * K.me };
        K.RZ = Z => K.Rinf / (1 + K.me / (K.nucleus[Z] || K.mp));   // Rydberg constant with that nucleus' reduced mass
        K.a0_nm = K.a0 * 1e9;
        K.eV = K.e;                                       // J per eV
        K.RH_J = K.h * K.c * K.RH;                        // 2.17869 × 10⁻¹⁸ J (NCERT prints 2.18 × 10⁻¹⁸ J)
        K.RH_eV = K.RH_J / K.e;                           // 13.598 eV

        /* ---- colour of light of one wavelength (nm), as a screen can show it.
           Hue from the CIE 1931 2° colour-matching functions (Wyman, Sloan & Shirley 2013 multi-lobe fit) → linear
           sRGB; out-of-gamut negatives clipped, the brightest channel scaled to 1, then dimmed towards the ends of
           vision (380–420 nm and 645–780 nm) the way the eye's response falls off. Beyond 650 nm the hue of 650 nm is
           kept (the fit's tail turns green there; real deep red stays red). null outside 380–780 nm. */
        const g = (x, mu, s1, s2) => { const t = (x - mu) / (x < mu ? s1 : s2); return Math.exp(-0.5 * t * t); };
        function cie(nm) {
            return [1.056 * g(nm, 599.8, 37.9, 31.0) + 0.362 * g(nm, 442.0, 16.0, 26.7) - 0.065 * g(nm, 501.1, 20.4, 26.2),
                0.821 * g(nm, 568.8, 46.9, 40.5) + 0.286 * g(nm, 530.9, 16.3, 31.1),
                1.217 * g(nm, 437.0, 11.8, 36.0) + 0.681 * g(nm, 459.0, 26.0, 13.8)];
        }
        const gammaEnc = u => (u <= 0.0031308 ? 12.92 * u : 1.055 * Math.pow(u, 1 / 2.4) - 0.055);
        function wavelengthRGB(nm) {
            if (!(nm >= 380 && nm <= 780)) return null;
            // the fit's red tail runs too green past ~650 nm (its ȳ lobe is too wide there); deep red keeps 650 nm's hue
            const [X, Y, Z] = cie(Math.min(nm, 650));
            let rgb = [3.2406 * X - 1.5372 * Y - 0.4986 * Z, -0.9689 * X + 1.8758 * Y + 0.0415 * Z, 0.0557 * X - 0.2040 * Y + 1.0570 * Z]
                .map(v => Math.max(0, v));
            const mx = Math.max(...rgb) || 1;
            const fade = nm < 420 ? 0.3 + 0.7 * (nm - 380) / 40 : nm > 645 ? 0.3 + 0.7 * (780 - nm) / 135 : 1;
            rgb = rgb.map(v => gammaEnc(v / mx * fade));
            return rgb;
        }
        const hex = rgb => '#' + rgb.map(v => Math.round(Math.max(0, Math.min(1, v)) * 255).toString(16).padStart(2, '0')).join('');
        const wavelengthColour = (nm, outside = null) => { const c = wavelengthRGB(nm); return c ? hex(c) : outside; };
        // refractive index of standard air (IAU / Morton 2000), to turn vacuum wavelengths into the air values books print
        function airWavelength(nmVac) {
            if (nmVac < 200) return nmVac;
            const s2 = Math.pow(1000 / nmVac, 2);
            return nmVac / (1 + 8.34254e-5 + 2.406147e-2 / (130 - s2) + 1.5998e-4 / (38.9 - s2));
        }

        /* ---- hydrogen-like atom (nucleus charge Z, one electron). Lengths in Bohr radii a0 unless named.
           ψ(n, l, m) = R_nl(r) · Y(θ, φ) with REAL spherical harmonics, named as chemists do (px, dxy, dz2 …). */
        const fact = n => { let f = 1; for (let i = 2; i <= n; i++) f *= i; return f; };
        function laguerre(k, a, x) {                       // generalised Laguerre L_k^a(x)
            if (k === 0) return 1;
            let L0 = 1, L1 = 1 + a - x;
            for (let i = 1; i < k; i++) { const L2 = ((2 * i + 1 + a - x) * L1 - (i + a) * L0) / (i + 1); L0 = L1; L1 = L2; }
            return L1;
        }
        function R(n, l, r, Z = 1) {                       // radial function, a0^(-3/2)
            const rho = 2 * Z * r / n;
            const norm = Math.sqrt(Math.pow(2 * Z / n, 3) * fact(n - l - 1) / (2 * n * fact(n + l)));
            return norm * Math.exp(-rho / 2) * Math.pow(rho, l) * laguerre(n - l - 1, 2 * l + 1, rho);
        }
        const PI = Math.PI, sq = Math.sqrt;
        // real spherical harmonics as functions of the unit vector (x, y, z); the name sets l
        const YLM = {
            s: [0, () => 1 / (2 * sq(PI))],
            px: [1, (x) => sq(3 / (4 * PI)) * x], py: [1, (x, y) => sq(3 / (4 * PI)) * y], pz: [1, (x, y, z) => sq(3 / (4 * PI)) * z],
            dxy: [2, (x, y) => 0.5 * sq(15 / PI) * x * y], dyz: [2, (x, y, z) => 0.5 * sq(15 / PI) * y * z],
            dxz: [2, (x, y, z) => 0.5 * sq(15 / PI) * x * z], 'dx2-y2': [2, (x, y) => 0.25 * sq(15 / PI) * (x * x - y * y)],
            dz2: [2, (x, y, z) => 0.25 * sq(5 / PI) * (3 * z * z - 1)],
            fz3: [3, (x, y, z) => 0.25 * sq(7 / PI) * z * (5 * z * z - 3)],
            fxz2: [3, (x, y, z) => 0.25 * sq(21 / (2 * PI)) * x * (5 * z * z - 1)],
            fyz2: [3, (x, y, z) => 0.25 * sq(21 / (2 * PI)) * y * (5 * z * z - 1)],
            fxyz: [3, (x, y, z) => 0.5 * sq(105 / PI) * x * y * z],
            'fz(x2-y2)': [3, (x, y, z) => 0.25 * sq(105 / PI) * z * (x * x - y * y)],
            'fx(x2-3y2)': [3, (x, y) => 0.25 * sq(35 / (2 * PI)) * x * (x * x - 3 * y * y)],
            'fy(3x2-y2)': [3, (x, y) => 0.25 * sq(35 / (2 * PI)) * y * (3 * x * x - y * y)]
        };
        const L_OF = { s: 0, p: 1, d: 2, f: 3 };
        // "2px", "3dz2", "1s" → {n, l, shape}; throws on an orbital that does not exist (2d, 1p …)
        function parseOrbital(name) {
            const m = /^([1-7])(s|p[xyz]|d(?:xy|yz|xz|x2-y2|z2)|f(?:z3|xz2|yz2|xyz|z\(x2-y2\)|x\(x2-3y2\)|y\(3x2-y2\)))$/.exec(String(name || '').replace(/[²]/g, '2').replace(/\s/g, ''));
            if (!m) throw new Error(`unknown orbital "${name}"`);
            const n = +m[1], shape = m[2], l = L_OF[shape[0]];
            if (l >= n) throw new Error(`there is no ${n}${shape[0]} orbital (l must be less than n)`);
            return { n, l, shape };
        }
        function Y(shape, x, y, z) {                        // (x, y, z) need not be unit length
            const r = Math.hypot(x, y, z);
            if (!r) return shape === 's' ? YLM.s[1]() : 0;
            return YLM[shape][1](x / r, y / r, z / r);
        }
        function psi(orb, x, y, z, Z = 1) {                 // a0^(-3/2) at a point (x, y, z) in a0
            const o = typeof orb === 'string' ? parseOrbital(orb) : orb;
            return R(o.n, o.l, Math.hypot(x, y, z), Z) * Y(o.shape, x, y, z);
        }
        // radii (a0) where R_nl changes sign: the radial nodes, n − l − 1 of them
        function radialNodes(n, l, Z = 1) {
            const k = n - l - 1, out = [];
            if (!k) return out;
            const f = rho => laguerre(k, 2 * l + 1, rho), step = 0.01, top = 4 * n * n;
            let a = step, fa = f(a);
            for (let b = 2 * step; b < top && out.length < k; b += step) {
                const fb = f(b);
                if (fa * fb < 0) {
                    let lo = b - step, hi = b;
                    for (let i = 0; i < 60; i++) { const mid = (lo + hi) / 2; if (f(lo) * f(mid) <= 0) hi = mid; else lo = mid; }
                    out.push((lo + hi) / 2 * n / (2 * Z));
                }
                a = b; fa = fb;
            }
            return out;
        }
        // energy of level n, J and eV (hydrogen reduced-mass Rydberg; scales as Z²)
        const energy = (n, Z = 1) => { const J = -K.h * K.c * K.RZ(Z) * Z * Z / (n * n); return { J, eV: J / K.e }; };
        // a jump between two levels: photon wavelength (vacuum and air, nm), frequency, wavenumber and energy
        function transition(nHigh, nLow, Z = 1) {
            const wn = K.RZ(Z) * Z * Z * (1 / (nLow * nLow) - 1 / (nHigh * nHigh));   // 1/m, with the nucleus' reduced mass
            const nm = 1e9 / wn;
            return { wavenumber_per_m: wn, wavelength_nm: nm, wavelength_air_nm: airWavelength(nm), frequency_hz: K.c * wn,
                energy_J: K.h * K.c * wn, energy_eV: K.h * K.c * wn / K.e };
        }
        const SERIES = { 1: 'Lyman', 2: 'Balmer', 3: 'Paschen', 4: 'Brackett', 5: 'Pfund', 6: 'Humphreys' };
        /* ---- Planck's law and the colour of a hot body */
        const planck = (lambda_m, T) => 2 * K.h * K.c * K.c / Math.pow(lambda_m, 5) / (Math.exp(K.h * K.c / (lambda_m * K.kB * T)) - 1);   // W sr⁻¹ m⁻³
        const rayleighJeans = (lambda_m, T) => 2 * K.c * K.kB * T / Math.pow(lambda_m, 4);
        // the glow as the eye sees it: Planck's spectrum weighted by the CIE functions, to sRGB, brightest channel = 1
        function blackbodyRGB(T) {
            let X = 0, Y = 0, Z = 0;
            for (let nm = 380; nm <= 780; nm += 5) { const b = planck(nm * 1e-9, T), [x, y, z] = cie(nm); X += b * x; Y += b * y; Z += b * z; }
            let rgb = [3.2406 * X - 1.5372 * Y - 0.4986 * Z, -0.9689 * X + 1.8758 * Y + 0.0415 * Z, 0.0557 * X - 0.2040 * Y + 1.0570 * Z].map(v => Math.max(0, v));
            const mx = Math.max(...rgb) || 1;
            return rgb.map(v => gammaEnc(v / mx));
        }
        return {
            K, wavelengthRGB, wavelengthColour, airWavelength, planck, rayleighJeans, blackbodyRGB, hex,
            H: { R, Y, psi, parseOrbital, radialNodes, energy, transition, laguerre, SERIES, shapes: Object.keys(YLM) }
        };
    })();

    /* ==========================================================================
       Portraits of scientists: public-domain photographs only, each with its source and licence (checked on Wikimedia
       Commons; record in experiments/notes_gen/chem/sources/portraits_ch2.json). Files: data/portraits/<key>.jpg.
       ========================================================================== */
    const PORTRAITS = {
        planck: { name: 'Max Planck', years: '1858–1947', w: 500, h: 621, file: 'Max Planck 1933.jpg', licence: 'Public domain (PD-anon-70-EU)', by: 'unknown photographer, 1933' },
        einstein: { name: 'Albert Einstein', years: '1879–1955', w: 500, h: 657, file: 'Einstein 1921 by F Schmutzer - restoration.jpg', licence: 'Public domain (PD-old-95)', by: 'Ferdinand Schmutzer, 1921 (restored by Adam Cuerden)' },
        bohr: { name: 'Niels Bohr', years: '1885–1962', w: 500, h: 703, file: 'Niels Bohr.jpg', licence: 'Public domain (PD Sweden, PD US expired)', by: 'AB Lagrelius & Westphal, c. 1922' },
        debroglie: { name: 'Louis de Broglie', years: '1892–1987', w: 300, h: 381, file: 'Broglie Big.jpg', licence: 'Public domain (PD old)', by: 'unknown photographer, 1929' },
        heisenberg: { name: 'Werner Heisenberg', years: '1901–1976', w: 500, h: 738, file: 'Heisenberg 10.jpg', licence: 'Public domain (PD old)', by: 'unknown photographer, c. 1927' },
        schrodinger: { name: 'Erwin Schrödinger', years: '1887–1961', w: 280, h: 396, file: 'Erwin Schrödinger (1933).jpg', licence: 'Public domain (PD Sweden)', by: 'Nobel Foundation, 1933' },
        // NCERT Chem 11 Ch 1 (record: experiments/notes_gen/chem/sources/portraits_ch1.json)
        lavoisier: { name: 'Antoine Lavoisier', years: '1743–1794', w: 500, h: 577, file: 'David - Portrait of Monsieur Lavoisier (cropped).jpg', licence: 'Public domain (PD-old-100)', by: 'Jacques-Louis David, 1788 (detail)' },
        proust: { name: 'Joseph Proust', years: '1754–1826', w: 264, h: 308, file: 'Portret van Louis Joseph Proust, RP-P-1910-6627.jpg', licence: 'CC0 (Rijksmuseum)', by: 'engraving, Rijksmuseum RP-P-1910-6627 (cropped)' },
        gaylussac: { name: 'Joseph Louis Gay-Lussac', years: '1778–1850', w: 500, h: 652, file: 'Joseph Louis Gay-Lussac.jpg', licence: 'Public domain (PD old)', by: 'unknown artist, 1848' },
        avogadro: { name: 'Amedeo Avogadro', years: '1776–1856', w: 500, h: 604, file: 'Amadeo Avogadro.png', licence: 'Public domain (PD old)', by: 'unknown artist, before 1856' },
        dalton: { name: 'John Dalton', years: '1766–1844', w: 500, h: 617, file: 'John Dalton by Charles Turner.jpg', licence: 'Public domain (PD-old-100)', by: 'Charles Turner after James Lonsdale, 1834' },
        // NCERT Chem 11 Ch 6 (record: experiments/notes_gen/chem/sources/portraits_ch6.json)
        faraday: { name: 'Michael Faraday', years: '1791–1867', w: 500, h: 647, file: 'M Faraday Th Phillips oil 1842.jpg', licence: 'Public domain (PD-old-100)', by: 'Thomas Phillips, oil, 1842' },
        arrhenius: { name: 'Svante Arrhenius', years: '1859–1927', w: 479, h: 600, file: 'Arrhenius2.jpg', licence: 'Public domain (PD-old)', by: 'photogravure, Meisenbach Riffarth & Co., Leipzig, 1909' }
    };
    FAMILIES.portrait = {
        title: 'Portrait of a scientist (public-domain photograph with its credit)',
        use_when: 'The side boxes about scientists (NCERT Chem 11 Ch 1: Lavoisier, Proust, Gay-Lussac, Avogadro, Dalton; Ch 2: Planck, Einstein, Bohr, de Broglie, Heisenberg, Schrödinger; Ch 6: Faraday, Arrhenius).',
        subjects: ['Chemistry', 'Physics'],
        params: {
            person: { type: 'string', required: true, enum: Object.keys(PORTRAITS), desc: 'who' },
            credit: { type: 'boolean', desc: 'false hides the source line under the picture (keep it on in the notes)' }
        },
        parts: 'photo',
        example: { person: 'bohr' },
        validate(p) { return checkParams(this.params, p); },
        compute(p) { const r = PORTRAITS[p.person]; return Object.assign({ src: `data/portraits/${p.person}.jpg`, source: `https://commons.wikimedia.org/wiki/File:${r.file.replace(/ /g, '_')}` }, r); },
        render(p, id, label) {
            const r = PORTRAITS[p.person], W = 300, ih = Math.round(W * r.h / r.w), H = ih + (p.credit === false ? 40 : 74);
            return `<svg data-fig="${esc(id)}" class="fig-portrait" viewBox="0 0 ${W} ${H}" style="max-width:300px;margin:0 auto;display:block" role="img" aria-label="${esc(label || `${r.name} (${r.years})`)}" font-family="Caveat, Kalam, cursive">`
                + `<g data-figpart="${esc(id)}:photo"><image href="data/portraits/${esc(p.person)}.jpg" x="0" y="0" width="${W}" height="${ih}" preserveAspectRatio="xMidYMid slice"/>`
                + `<rect x="0.5" y="0.5" width="${W - 1}" height="${ih - 1}" style="fill:none;stroke:var(--ink)" stroke-width="1"/></g>`
                // a long name shrinks to fit the picture's width (bold handwriting ≈ 0.58 em a letter)
                + `<text x="${W / 2}" y="${ih + 28}" font-size="${num(Math.min(22, (W - 8) / ((r.name.length + r.years.length + 3) * 0.58)), 1)}" font-weight="700" text-anchor="middle" style="fill:var(--ink)">${esc(r.name)} (${esc(r.years)})</text>`
                + (p.credit === false ? '' : `<text x="${W / 2}" y="${ih + 50}" font-size="11" text-anchor="middle" style="fill:var(--pencil)">${esc(r.by)}</text><text x="${W / 2}" y="${ih + 64}" font-size="11" text-anchor="middle" style="fill:var(--pencil)">${esc(r.licence.replace(/ \(.*\)$/, ''))}, via Wikimedia Commons</text>`)
                + '</svg>';
        }
    };

    /* ==========================================================================
       Shaded drawing shared by the packs (QXFigures.paint): balls lit from the upper left (atoms, particles), and
       glassware drawn in three layers (back glass, then whatever is inside, then the front glass with its shine), so
       contents sit inside the glass. Every gradient id starts with the figure id, so two figures never clash.
       ========================================================================== */
    const paint = (function () {
        const rgb = h => { const m = /^#?([\da-f]{2})([\da-f]{2})([\da-f]{2})$/i.exec(h); return m ? [1, 2, 3].map(i => parseInt(m[i], 16)) : [128, 128, 128]; };
        const hexOf = c => '#' + c.map(v => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('');
        const mix = (a, b, t) => { const x = rgb(a), y = rgb(b); return hexOf(x.map((v, i) => v + (y[i] - v) * t)); };
        const lum = h => { const [r, g, b] = rgb(h); return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255; };
        // a ball's gradient: a soft highlight, the colour, a darker rim (very light colours get a grey rim so they show)
        const ballDef = (gid, hex) => {
            const rim = lum(hex) > 0.85 ? '#9AA0A8' : mix(hex, '#000000', 0.45);
            return `<radialGradient id="${gid}" cx="36%" cy="32%" r="68%"><stop offset="0" stop-color="${mix(hex, '#FFFFFF', 0.75)}"/><stop offset="0.45" stop-color="${hex}"/><stop offset="1" stop-color="${rim}"/></radialGradient>`;
        };
        const ball = (gid, x, y, r, o = {}) => `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${num(r, 2)}" style="fill:url(#${gid})${o.stroke ? `;stroke:${o.stroke}` : ''}"${o.stroke ? ` stroke-width="${o.sw || 0.8}"` : ''}${o.extra || ''}/>`;
        const glassDefs = id => `<linearGradient id="${id}-gl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9FC3DD" stop-opacity=".55"/><stop offset="0.16" stop-color="#FFFFFF" stop-opacity=".35"/><stop offset="0.3" stop-color="#DDEEF8" stop-opacity=".12"/><stop offset="0.8" stop-color="#CFE3F1" stop-opacity=".22"/><stop offset="1" stop-color="#8FB6D3" stop-opacity=".6"/></linearGradient>`
            + `<linearGradient id="${id}-glback" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E4F0F8"/><stop offset="1" stop-color="#F4F9FC"/></linearGradient>`;
        const EDGE = '#5F86A3';
        /* a cylindrical beaker seen slightly from above: rim ellipse at top (x, y), width w, height h, with a spout on the
           left. back/front wrap the contents; inner gives the inside for filling: {x0, x1, top, bottom, ry} */
        function beaker(id, x, y, w, h, o = {}) {
            const ry = w * 0.1, x1 = x + w, yb = y + h;
            const side = `M${num(x, 1)},${num(y, 1)} V${num(yb, 1)} A${num(w / 2, 1)},${num(ry, 1)} 0 0 0 ${num(x1, 1)},${num(yb, 1)} V${num(y, 1)}`;
            const back = `<path d="${side} A${num(w / 2, 1)},${num(ry, 1)} 0 0 0 ${num(x, 1)},${num(y, 1)} Z" style="fill:url(#${id}-glback)"/>`
                + `<path d="M${num(x, 1)},${num(y, 1)} A${num(w / 2, 1)},${num(ry, 1)} 0 0 1 ${num(x1, 1)},${num(y, 1)}" style="fill:none;stroke:${EDGE}" stroke-width="1.3" opacity=".7"/>`;
            let front = `<path d="${side} A${num(w / 2, 1)},${num(ry, 1)} 0 0 1 ${num(x, 1)},${num(y, 1)} Z" style="fill:url(#${id}-gl);stroke:${EDGE}" stroke-width="1.7"/>`
                + `<path d="M${num(x + w * 0.1, 1)},${num(y + h * 0.12, 1)} V${num(yb - h * 0.08, 1)}" style="stroke:#FFFFFF;stroke-linecap:round" stroke-width="${num(w * 0.05, 1)}" opacity=".7"/>`
                + `<path d="M${num(x - 2, 1)},${num(y - 1, 1)} q-8,-3 -9,-9" style="fill:none;stroke:${EDGE};stroke-linecap:round" stroke-width="1.8"/>`;
            if (o.marks) for (let k = 1; k <= o.marks; k++) { const yy = yb - k * h / (o.marks + 1); front += `<path d="M${num(x1 - w * 0.22, 1)},${num(yy, 1)} H${num(x1 - w * 0.06, 1)}" style="stroke:${EDGE}" stroke-width="1.2"/>`; }
            return { back, front, inner: { x0: x + 3, x1: x1 - 3, top: y + ry, bottom: yb + ry * 0.6, ry } };
        }
        // a liquid inside a beaker up to height `level` (px above the inside bottom): side, the bottom curve and a surface ellipse
        function beakerLiquid(b, x, w, h, level, fill, surf) {
            const ry = b.inner.ry, yb = b.inner.bottom - ry * 0.6, ys = yb - level, xa = x + 2.5, xb = x + w - 2.5;
            return `<path d="M${num(xa, 1)},${num(ys, 1)} V${num(yb, 1)} A${num((xb - xa) / 2, 1)},${num(ry, 1)} 0 0 0 ${num(xb, 1)},${num(yb, 1)} V${num(ys, 1)} Z" style="fill:${fill}"/>`
                + `<ellipse cx="${num((xa + xb) / 2, 1)}" cy="${num(ys, 1)}" rx="${num((xb - xa) / 2, 1)}" ry="${num(ry, 1)}" style="fill:${surf || fill};stroke:rgba(40,90,140,.35)" stroke-width="1"/>`;
        }
        /* a round-bottom flask: neck from the top (cx, y) of width nw and length nl, bulb of radius R; inside(x, y) tells
           whether a point lies in the bulb or neck; o.stopper puts a rubber stopper in the neck */
        function flask(id, cx, y, R, nw, nl, o = {}) {
            const cy = y + nl + R * 0.92, hw = nw / 2, a = Math.asin(Math.min(0.99, hw / R)), yj = cy - R * Math.cos(a);
            const d = `M${num(cx - hw, 1)},${num(y, 1)} V${num(yj, 1)} A${num(R, 1)},${num(R, 1)} 0 1 0 ${num(cx + hw, 1)},${num(yj, 1)} V${num(y, 1)}`;
            const back = `<path d="${d} Z" style="fill:url(#${id}-glback)"/>`;
            let front = `<path d="${d}" style="fill:url(#${id}-gl);stroke:${EDGE}" stroke-width="1.7"/>`
                + `<path d="M${num(cx - R * 0.62, 1)},${num(cy - R * 0.25, 1)} A${num(R * 0.7, 1)},${num(R * 0.7, 1)} 0 0 1 ${num(cx - R * 0.2, 1)},${num(cy - R * 0.68, 1)}" style="fill:none;stroke:#FFFFFF;stroke-linecap:round" stroke-width="${num(R * 0.08, 1)}" opacity=".75"/>`
                + `<ellipse cx="${num(cx, 1)}" cy="${num(y, 1)}" rx="${num(hw + 2, 1)}" ry="2.6" style="fill:none;stroke:${EDGE}" stroke-width="1.6"/>`;
            if (o.stopper) {
                const sh = Math.min(26, nl * 0.4);
                front += `<path d="M${num(cx - hw - 3, 1)},${num(y - sh * 0.45, 1)} L${num(cx + hw + 3, 1)},${num(y - sh * 0.45, 1)} L${num(cx + hw - 1, 1)},${num(y + sh * 0.55, 1)} L${num(cx - hw + 1, 1)},${num(y + sh * 0.55, 1)} Z" style="fill:#3B3F46;stroke:#1E2024" stroke-width="1"/>`
                    + `<ellipse cx="${num(cx, 1)}" cy="${num(y - sh * 0.45, 1)}" rx="${num(hw + 3, 1)}" ry="3" style="fill:#5A5F68"/>`;
            }
            const inside = (px, py, m = 0) => (Math.hypot(px - cx, py - cy) < R - m) || (py > y + (o.stopper ? 16 : 4) && py < yj + 4 && Math.abs(px - cx) < hw - m);
            return { back, front, inside, cx, cy, R, top: y };
        }
        // small seeded random numbers, so a drawing is the same every time it is drawn
        const rand = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
        return { rgb, hexOf, mix, lum, ballDef, ball, glassDefs, beaker, beakerLiquid, flask, rand, EDGE };
    })();

    const api = { catalog, validate, render, compute, renderSafe, renderLive, wireLive, liveControls, readout: readoutRows, plotSpec, compileFn, templates: FIG, families: FAMILIES, wire: wireAreaFigure, esc, register, kit, setLit, interact, sci, paint };
    root.QXFigures = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
