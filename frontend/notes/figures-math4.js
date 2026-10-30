/* ==========================================================================
   Maths figure tools, Phase 4: algebra (QXFigures pack). Load after figures-math3.js. Algebra tiles: an x is a long
   purple tile, x² a big square, y a teal tile, 1 a small square; a negative tile is red with a dashed edge. A tile and
   its negative make nothing, so they vanish as a pair, the same as the + and − counters of integer_ops.

     algebra_tiles  collect: "3x + 2 − x + 4" as tiles; like tiles slide together (the terms of the expression move
                    with them), pairs that make 0 vanish, what is left is the simplified expression
                    expand: (px + q)(rx + s) as a rectangle with those sides; its tiles fill in by kind, and counting
                    each kind gives p·r x² + (p·s + q·r) x + q·s
                    factor: the tiles of x² + bx + c lie loose, then arrange themselves into a rectangle (x² in the
                    corner, the ones in an m by n block, the x tiles along the sides); its sides are the brackets
   ========================================================================== */
(function (root) {
    'use strict';
    const inNode = typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined';
    const F = root.QXFigures || (inNode ? require('./figures.js') : null);
    if (!F || !F.math3) throw new Error('figures-math4.js needs figures-math3.js loaded first');
    const { esc, num, checkParams } = F.kit;
    const { C, clamp, lerp, tx, rect, line, svgWrap } = F.math.kit;
    const { spans, ph, op2, PAIR, PAIRBG } = F.math2.kit;
    const { layoutTokens } = F.math3;
    // tile colours per kind; negatives are red with a dashed edge
    const K = { x2: ['#DDD6FE', '#7C3AED'], x: ['#EDE9FE', '#7C3AED'], y: ['#CCFBF1', '#0F766E'], '1': ['#FEF3C7', '#B7791F'] };
    const NEGC = ['#FECACA', '#C2402F'];
    const KORDER = ['x2', 'x', 'y', '1'];
    const symOf = k => (k === 'x2' ? 'x²' : k === '1' ? '' : k);

    /* ---------------------------------------------------------------- collect */
    // "3x + 2 − x + 4" → [{coef: 3, kind: 'x'}, {coef: 2, kind: '1'}, …]
    function parseTerms(expr) {
        const s = String(expr).replace(/\s+/g, '').replace(/−/g, '-').replace(/x\^2|x²/g, 'X');
        const parts = s.match(/[+-]?[^+-]+/g) || [];
        return parts.map(p => {
            const m = p.match(/^([+-]?)(\d*)([Xxy]?)$/);
            if (!m || (!m[2] && !m[3])) throw new Error(`cannot read the term "${p}"`);
            const coef = (m[1] === '-' ? -1 : 1) * (m[2] ? +m[2] : 1), kind = m[3] === 'X' ? 'x2' : m[3] || '1';
            return { coef, kind };
        });
    }
    const termText = (t, first) => {
        const a = Math.abs(t.coef), sign = t.coef < 0 ? '−' : first ? '' : '+';
        return { sign, body: `${a === 1 && t.kind !== '1' ? '' : a}${symOf(t.kind)}` };
    };
    function collectPlan(expr) {
        const terms = parseTerms(expr);
        const sum = {};
        terms.forEach(t => { sum[t.kind] = (sum[t.kind] || 0) + t.coef; });
        // tiles in reading order, then the target: grouped by kind (+ first, − under them)
        const tiles = [];
        terms.forEach((t, ti) => { for (let k = 0; k < Math.abs(t.coef); k++) tiles.push({ kind: t.kind, neg: t.coef < 0, term: ti }); });
        const kinds = KORDER.filter(k => terms.some(t => t.kind === k));
        const pairs = {};
        kinds.forEach(k => { const pos = tiles.filter(t => t.kind === k && !t.neg).length, neg = tiles.filter(t => t.kind === k && t.neg).length; pairs[k] = Math.min(pos, neg); });
        const result = kinds.filter(k => sum[k]).map(k => ({ coef: sum[k], kind: k }));
        return { terms, tiles, kinds, pairs, result, end: 5.2 };
    }
    const tileSize = k => (k === 'x2' ? [56, 56] : k === 'x' || k === 'y' ? [20, 56] : [20, 20]);
    function tileSvg(x, y, k, neg, o = 1, ring = 0) {
        if (o <= 0.01) return '';
        const [w, h] = tileSize(k), [f, s] = neg ? NEGC : K[k];
        return `<g${op2(o)}>${ring > 0.01 ? rect(x - 4, y - 4, w + 8, h + 8, PAIRBG, PAIR, 2, ` rx="6"${op2(ring)}`) : ''}${rect(x, y, w, h, f, s, 2, ` rx="3"${neg ? ' stroke-dasharray="4 3"' : ''}`)}${tx(x + w / 2, y + h / 2 + 5, (neg ? '−' : '') + (k === 'x2' ? 'x²' : k === '1' ? '1' : k), { size: k === '1' ? 13 : 16, anchor: 'middle', weight: 700, color: neg ? NEGC[1] : s })}</g>`;
    }
    function tokensFor(list) {
        const out = [];
        list.forEach((t, i) => { const tt = termText(t, i === 0); if (tt.sign) out.push({ id: `s${t.id}`, text: tt.sign, op: 1, color: t.coef < 0 ? NEGC[1] : C.ink }); out.push({ id: `t${t.id}`, text: tt.body, color: t.coef < 0 ? NEGC[1] : K[t.kind][1] }); });
        return out;
    }
    // the expression's terms glide to their new places; a sign that is not needed any more fades, a new one fades in
    function drawTokens(A, B, u, y, size, W) {
        const LA = layoutTokens(A, size, W), LB = layoutTokens(B, size, W);
        let g = '';
        LA.forEach(a => {
            const b = LB.find(q => q.id === a.id);
            if (b) g += tx(lerp(a.x, b.x, u), y - 16 * 4 * u * (1 - u) * (a.id.startsWith('t') ? 1 : 0.6), b.text, { size, anchor: 'middle', weight: 700, color: a.color });
            else g += tx(a.x, y, a.text, { size, anchor: 'middle', weight: 700, color: a.color, opacity: 1 - clamp(u * 2, 0, 1) });
        });
        LB.forEach(b => { if (!LA.some(q => q.id === b.id)) g += tx(b.x, y, b.text, { size, anchor: 'middle', weight: 700, color: b.color, opacity: clamp(u * 2 - 1, 0, 1) }); });
        return g;
    }

    /* ---------------------------------------------------------------- expand */
    function expandPlan(p, q, r, s) {
        return { x2: p * r, x: p * s + q * r, one: q * s, end: 5.4 };
    }
    const polyText = (a2, a1, a0) => {
        const out = [];
        [[a2, 'x²'], [a1, 'x'], [a0, '']].forEach(([c, v]) => { if (!c) return; out.push(`${out.length ? (c < 0 ? ' − ' : ' + ') : c < 0 ? '−' : ''}${Math.abs(c) === 1 && v ? '' : Math.abs(c)}${v}`); });
        return out.join('') || '0';
    };
    const lin = (a, b) => polyText(0, a, b);
    // x² + bx + c = (x + m)(x + n) with whole m ≤ n, or null
    const brackets = (m, n) => (m === 0 ? `x(${lin(1, n)})` : `(${lin(1, n)})(${lin(1, m)})`);
    function factorPair(b, c) {
        for (let m = 0; m * m <= c; m++) { const n = b - m; if (n >= m && m * n === c) return [m, n]; }
        return null;
    }

    F.register('algebra_tiles', {
        title: 'Algebra tiles: collecting like terms, and expanding brackets as the area of a rectangle',
        use_when: 'Class 7–9 algebra. collect: an expression in x, x², y and numbers ("3x + 2 − x + 4", "2x² + 3x − x² − 5 + 2") as '
            + 'tiles; tiles of one kind slide together while the terms of the expression move the same way; a tile and its '
            + 'negative vanish as a pair; what is left is the answer. expand: (px + q)(rx + s) as a rectangle px + q wide and '
            + 'rx + s tall, filled with x², x and 1 tiles; counting each kind gives the expanded expression.',
        subjects: ['Maths'],
        params: {
            mode: { type: 'string', enum: ['collect', 'expand', 'factor'], required: true, desc: 'what to show' },
            expr: { type: 'string', desc: 'collect: the expression' },
            p: { type: 'number', min: 0, max: 3, desc: 'expand: (px + q)(rx + s)' },
            q: { type: 'number', min: 0, max: 5, desc: 'expand' },
            r: { type: 'number', min: 0, max: 3, desc: 'expand' },
            s: { type: 'number', min: 0, max: 5, desc: 'expand' },
            b: { type: 'number', min: 0, max: 10, desc: 'factor: x² + bx + c' },
            c: { type: 'number', min: 0, max: 25, desc: 'factor' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'tiles, expression, rectangle',
        example: { mode: 'collect', expr: '3x + 2 - x + 4' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            if (p.mode === 'collect') {
                if (!p.expr) return ['collect needs expr'];
                try { const pl = collectPlan(p.expr); if (pl.tiles.length > 30) e.push('at most 30 tiles'); if (pl.tiles.filter(t => t.kind === 'x2').length > 6) e.push('at most 6 x² tiles'); }
                catch (err) { e.push(err.message); }
            } else if (p.mode === 'factor') {
                if (![p.b, p.c].every(v => v != null && Number.isInteger(v))) e.push('factor needs whole numbers b and c');
                else if (!factorPair(p.b, p.c)) e.push(`x² + ${p.b}x + ${p.c} does not make a rectangle with whole-number sides`);
            } else {
                if ([p.p, p.q, p.r, p.s].some(v => v == null || !Number.isInteger(v))) e.push('expand needs whole numbers p, q, r, s');
                else if (!(p.p || p.q) || !(p.r || p.s)) e.push('each bracket needs something in it');
            }
            return e;
        },
        controls: p => (p.mode === 'expand' ? [['p', 3], ['q', 5], ['r', 3], ['s', 5]].map(([k, m]) => ({ param: k, label: k, min: 0, max: m, step: 1 })) : []),
        animate: { param: 'at', end: p => (p.at == null ? 0 : p.mode === 'collect' ? 5.2 : p.mode === 'factor' ? 5.0 : 5.4), label: 't' },
        compute(p) {
            if (p.mode === 'collect') { const pl = collectPlan(p.expr); return { result: pl.result.map((t, i) => { const tt = termText(t, i === 0); return (i ? ` ${tt.sign} ` : tt.sign) + tt.body; }).join('') || '0' }; }
            if (p.mode === 'factor') { const [m, n] = factorPair(p.b, p.c); return { result: brackets(m, n), m, n }; }
            const e = expandPlan(p.p, p.q, p.r, p.s);
            return { result: polyText(e.x2, e.x, e.one) };
        },
        render(p, id, label) {
            const W = 640, live = p.at != null;
            let g = '', H;
            if (p.mode === 'collect') {
                const pl = collectPlan(p.expr), t = live ? p.at : pl.end;
                const mv = ph(t, 0.8, 2.0), pr = clamp((t - 2.4) / 1.2, 0, 1), close = ph(t, 3.6, 4.2), fin = ph(t, 4.4, 4.9);
                // the expression: terms in reading order → like terms side by side
                const T0 = pl.terms.map((tm, i) => Object.assign({ id: i }, tm)), T1 = pl.kinds.flatMap(k => T0.filter(tm => tm.kind === k));
                g += drawTokens(tokensFor(T0), tokensFor(T1), mv, 52, 30, W);
                // tiles: in reading order → one row per kind (+ on top, − under, column by column) → pairs vanish → close up
                const rows = pl.kinds, rowY = {};
                rows.forEach((k, i) => { rowY[k] = 196 + i * 112; });
                H = 196 + rows.length * 112 + 20;
                let x = 0;
                const start = pl.tiles.map(tl => { const [w] = tileSize(tl.kind); const at = x; x += w + 6; return at; });
                const sc = Math.min(1, (W - 60) / Math.max(1, x - 6)), count = {};
                pl.tiles.forEach((tl, i) => {
                    const k = tl.kind, [w, h] = tileSize(k), key = k + (tl.neg ? '-' : '+'), j = (count[key] = (count[key] || 0) + 1) - 1;
                    const sx = 30 + start[i] * sc, sy = 78 + (56 - h) / 2;
                    const gx = 150 + j * (w + 8), gy = tl.neg ? rowY[k] + 3 : rowY[k] - h - 3;
                    const cxs = 150 + (j - pl.pairs[k]) * (w + 8), cys = rowY[k] - h / 2;
                    let X = lerp(sx, gx, mv), Y = lerp(sy, gy, mv), o = 1, ring = 0;
                    if (j < pl.pairs[k]) { ring = Math.sin(pr * Math.PI); o = 1 - clamp((pr - 0.55) / 0.4, 0, 1); }
                    else if (close > 0) { X = lerp(gx, cxs, close); Y = lerp(gy, cys, close); }
                    g += tileSvg(X, Y, k, tl.neg, o, ring);
                });
                rows.forEach(k => { g += tx(30, rowY[k] + 6, k === 'x2' ? 'x² tiles' : k === '1' ? 'ones' : `${k} tiles`, { size: 18, color: K[k][1], weight: 700, opacity: ph(t, 1.6, 2.0) }); });
                const res = this.compute(p).result;
                if (fin > 0) g += spans(20, H - 24, [[`${String(p.expr).replace(/\^2/g, '²').replace(/-/g, '−')} = `, C.ink], [res, C.good]], { size: 24, weight: 700, op: fin });
                return svgWrap(id, W, H, g, label || `collect like terms in ${p.expr}`);
            }
            if (p.mode === 'factor') {
                // the loose tiles of x² + bx + c arrange themselves into an (x + n) by (x + m) rectangle
                const t = live ? p.at : 5.0, [m, n] = factorPair(p.b, p.c), fit = Math.min(2.2, 480 / (46 + n * 16), 260 / (46 + m * 16)), X = 46 * fit, U = 16 * fit;
                const wd = X + n * U, ht = X + m * U, x0 = (W - wd) / 2 + 16, y0 = 190;
                H = y0 + ht + 110;
                g += tx(W / 2, 46, polyText(1, p.b, p.c), { size: 30, anchor: 'middle', weight: 700 });
                // where each tile starts (one loose row) and where it ends in the rectangle
                const items = [{ k: 'x2', w: X, h: X, to: [x0, y0] }];
                for (let j = 0; j < n; j++) items.push({ k: 'x', w: U, h: X, to: [x0 + X + j * U, y0] });
                for (let j = 0; j < m; j++) items.push({ k: 'xh', w: X, h: U, to: [x0, y0 + X + j * U] });
                for (let a = 0; a < m; a++) for (let b2 = 0; b2 < n; b2++) items.push({ k: '1', w: U, h: U, to: [x0 + X + b2 * U, y0 + X + a * U] });
                const row = items.map(it => (it.k === 'xh' ? Object.assign({}, it, { w0: U, h0: X }) : Object.assign({}, it, { w0: it.w, h0: it.h })));
                let rx = 0;
                const sc0 = Math.min(1, (W - 50) / row.reduce((s2, it) => s2 + it.w0 * 0.55 + 4, 0));
                row.forEach(it => { it.from = [24 + rx, 78]; rx += it.w0 * 0.55 * sc0 + 4; });
                const when = it => (it.k === 'x2' ? 0.6 : it.k === '1' ? 1.4 : 2.4);
                row.forEach(it => {
                    const u = ph(t, when(it), when(it) + 0.8), kk = it.k === 'xh' ? 'x' : it.k;
                    const w = lerp(it.w0 * 0.55 * sc0, it.w, u), h = lerp(it.h0 * 0.55 * sc0, it.h, u);
                    g += rect(lerp(it.from[0], it.to[0], u), lerp(it.from[1], it.to[1], u), w, h, K[kk][0], K[kk][1], 1.5, ' rx="3"');
                    if (kk === 'x2' && u > 0.5) g += tx(it.to[0] + X / 2, it.to[1] + X / 2 + 6, 'x²', { size: 16, anchor: 'middle', weight: 700, color: K.x2[1], opacity: u });
                });
                // the sides: read off the rectangle
                const so = ph(t, 3.4, 3.9);
                if (so > 0) {
                    g += `<g${op2(so)}>${line(x0, y0 - 14, x0 + X, y0 - 14, K.x[1], 2.4)}${tx(x0 + X / 2, y0 - 22, 'x', { size: 20, anchor: 'middle', weight: 700, color: K.x[1] })}`
                        + (n ? `${line(x0 + X, y0 - 14, x0 + wd, y0 - 14, K['1'][1], 2.4)}${tx(x0 + X + n * U / 2, y0 - 22, String(n), { size: 20, anchor: 'middle', weight: 700, color: K['1'][1] })}` : '')
                        + `${line(x0 - 14, y0, x0 - 14, y0 + X, K.x[1], 2.4)}${tx(x0 - 22, y0 + X / 2 + 7, 'x', { size: 20, anchor: 'end', weight: 700, color: K.x[1] })}`
                        + (m ? `${line(x0 - 14, y0 + X, x0 - 14, y0 + ht, K['1'][1], 2.4)}${tx(x0 - 22, y0 + X + m * U / 2 + 7, String(m), { size: 20, anchor: 'end', weight: 700, color: K['1'][1] })}` : '') + '</g>';
                }
                g += rect(x0, y0, wd, ht, 'none', C.ink, 2.4, op2(ph(t, 3.0, 3.4)));
                const fo = ph(t, 4.2, 4.7);
                if (fo > 0) g += spans(20, H - 30, [[`${polyText(1, p.b, p.c)} = `, C.ink], [brackets(m, n), C.good]], { size: 24, weight: 700, op: fo });
                return svgWrap(id, W, H, g, label || `factorise ${polyText(1, p.b, p.c)}`);
            }
            // expand: the rectangle (px + q) wide, (rx + s) tall
            const t = live ? p.at : 5.4, e = expandPlan(p.p, p.q, p.r, p.s), fit = Math.min(2.4, 500 / Math.max(1, p.p * 46 + p.q * 16), 320 / Math.max(1, p.r * 46 + p.s * 16)), X = 46 * fit, U = 16 * fit;
            const wd = p.p * X + p.q * U, ht = p.r * X + p.s * U, x0 = (W - wd) / 2 + 20, y0 = 110;
            H = y0 + ht + 130;
            g += tx(W / 2, 46, `(${lin(p.p, p.q)})(${lin(p.r, p.s)})`, { size: 30, anchor: 'middle', weight: 700 });
            // the sides, as tiles: top edge px + q, left edge rx + s
            const side = ph(t, 0.3, 1.0);
            const edge = (n, along, horiz) => { let s2 = '', pos = 0; for (let k = 0; k < n.big; k++) { s2 += horiz ? rect(x0 + pos, y0 - 26, X, 16, K.x[0], K.x[1], 1.5, ' rx="3"') + tx(x0 + pos + X / 2, y0 - 13, 'x', { size: 12, anchor: 'middle', weight: 700, color: K.x[1] }) : rect(x0 - 26, y0 + pos, 16, X, K.x[0], K.x[1], 1.5, ' rx="3"') + tx(x0 - 18, y0 + pos + X / 2 + 4, 'x', { size: 12, anchor: 'middle', weight: 700, color: K.x[1] }); pos += X; } for (let k = 0; k < n.small; k++) { s2 += horiz ? rect(x0 + pos, y0 - 26, U, 16, K['1'][0], K['1'][1], 1.5, ' rx="2"') : rect(x0 - 26, y0 + pos, 16, U, K['1'][0], K['1'][1], 1.5, ' rx="2"'); pos += U; } void along; return s2; };
            g += `<g${op2(side)}>${edge({ big: p.p, small: p.q }, 0, true)}${edge({ big: p.r, small: p.s }, 0, false)}</g>`;
            // the inside fills by kind: x² first, then the x tiles, then the ones
            const cols = [...Array(p.p).fill('x'), ...Array(p.q).fill('1')], rowsK = [...Array(p.r).fill('x'), ...Array(p.s).fill('1')];
            let yy = y0;
            rowsK.forEach(rk => {
                let xx = x0;
                const h = rk === 'x' ? X : U;
                cols.forEach(ck => {
                    const w = ck === 'x' ? X : U, kind = ck === 'x' && rk === 'x' ? 'x2' : ck === '1' && rk === '1' ? '1' : 'x';
                    const t0 = kind === 'x2' ? 1.2 : kind === 'x' ? 2.0 : 2.8, o = ph(t, t0, t0 + 0.6);
                    if (o > 0) g += rect(xx + 1, yy + 1, w - 2, h - 2, K[kind][0], K[kind][1], 1.5, ` rx="3"${op2(o)}`);
                    if (o > 0 && kind === 'x2') g += tx(xx + w / 2, yy + h / 2 + 5, 'x²', { size: 14, anchor: 'middle', weight: 700, color: K.x2[1], opacity: o });
                    xx += w;
                });
                yy += h;
            });
            g += rect(x0, y0, wd, ht, 'none', C.ink, 2.4);
            // counting each kind
            const c1 = ph(t, 3.6, 4.1), c2 = ph(t, 4.4, 4.9);
            const parts = [];
            if (e.x2) parts.push([`x² tiles: ${e.x2}`, K.x2[1]]);
            if (e.x) parts.push([`${parts.length ? '\u00a0\u00a0·\u00a0\u00a0' : ''}x tiles: ${e.x}`, K.x[1]]);
            if (e.one) parts.push([`${parts.length ? '\u00a0\u00a0·\u00a0\u00a0' : ''}ones: ${e.one}`, K['1'][1]]);
            if (c1 > 0) g += spans(20, H - 62, parts, { size: 21, weight: 700, op: c1 });
            if (c2 > 0) g += spans(20, H - 24, [[`(${lin(p.p, p.q)})(${lin(p.r, p.s)}) = `, C.ink], [polyText(e.x2, e.x, e.one), C.good]], { size: 24, weight: 700, op: c2 });
            return svgWrap(id, W, H, g, label || `expand (${lin(p.p, p.q)})(${lin(p.r, p.s)})`);
        }
    });

    F.math4 = { parseTerms, collectPlan, expandPlan, polyText, factorPair };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
