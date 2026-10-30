/* ==========================================================================
   Maths figure tools, Phase 3 (QXFigures pack). Load after figures-math2.js; same drawing kit and colour language.
   The written expression moves with the picture: when the rods swap, the numbers in "3 + 5" swap too.

     properties     why a + b = b + a (rods swap, the end does not move), a × b = b × a (the array turns), (a + b) + c =
                    a + (b + c) (the bracket slides, the total stays), a × (b + c) = a × b + a × c (the rectangle splits
                    and the "a ×" is copied to each part) and why a − b ≠ b − a (taking 7 from 3 runs past zero)
     decimal_place  a decimal as wholes, tenth strips, hundredth squares and thousandth slivers with its chart and its
                    tenths form (2.375 = 2375/1000); ×10 and ÷10 slide the digits past a point that never moves; two
                    decimals compared column by column after the missing zeros are filled in
     ratio_tape     sharing in a ratio with a tape diagram: equal blocks, the known amount spread over its blocks, then
                    every block filled
     double_line    a double number line for percentages and ratios: the same ÷ and × on both lines, step by step
   ========================================================================== */
(function (root) {
    'use strict';
    const inNode = typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined';
    const F = root.QXFigures || (inNode ? require('./figures.js') : null);
    if (!F || !F.math2 || !F.math2.kit) throw new Error('figures-math3.js needs figures-math2.js loaded first');
    const { esc, num, checkParams } = F.kit;
    const { C, clamp, lerp, tx, rect, line, svgWrap, chipRow } = F.math.kit;
    const { spans, ph, gcd, op2, PAIR, PAIRBG, POS, NEG } = F.math2.kit;
    const arc = v => 4 * v * (1 - v);
    const fmt = v => String(Math.round(v * 1000) / 1000).replace('-', '−');
    const COL = { a: ['#BFDBFE', '#2F5BB7'], b: ['#FDE7B0', '#B7791F'], c: ['#EDE9FE', '#7C3AED'] };

    /* ---------------------------------------------------------------- an expression whose pieces travel */
    // tokens {id, text, color, op}: laid out centred; between two layouts each token glides (with an optional arc),
    // a token only in the second grows out of the token named by its `from`
    function layoutTokens(list, size, W) {
        const ws = list.map(t => String(t.text).length * 0.56 * size + (t.op ? size * 0.5 : size * 0.16));
        let x = (W - ws.reduce((s, w) => s + w, 0)) / 2;
        return list.map((t, i) => { const o = Object.assign({}, t, { x: x + ws[i] / 2 }); x += ws[i]; return o; });
    }
    function tokens(A, B, u, y, size, W, arcs = {}) {
        const LA = layoutTokens(A, size, W), LB = layoutTokens(B, size, W);
        let g = '';
        const draw = (t, x, yy, o) => (o > 0.01 ? tx(x, yy, t.text, { size, anchor: 'middle', weight: 700, color: t.color || C.ink, opacity: o }) : '');
        LA.forEach(a => {
            const b = LB.find(q => q.id === a.id);
            if (b) g += draw(a, lerp(a.x, b.x, u), y - (arcs[a.id] || 0) * arc(u), 1);
            else g += draw(a, a.x, y, 1 - clamp(u * 2, 0, 1));
        });
        LB.forEach(b => {
            if (LA.some(q => q.id === b.id)) return;
            const src = b.from && LA.find(q => q.id === b.from);
            g += src ? draw(b, lerp(src.x, b.x, u), y - (arcs[b.id] || 40) * arc(u), clamp(u * 3, 0, 1)) : draw(b, b.x, y, clamp(u * 2 - 1, 0, 1));
        });
        return g;
    }
    const T = (id, text, color, op) => ({ id, text: String(text), color, op });
    // a rod of n unit cells
    function rod(x, y, n, u, col, o = 1, h = 30) {
        if (o <= 0.01 || n <= 0) return '';
        let g = rect(x, y, n * u, h, col[0], null);
        for (let k = 1; k < n; k++) g += line(x + k * u, y, x + k * u, y + h, col[1], 1, null);
        return `<g${op2(o)}>${g}${rect(x, y, n * u, h, 'none', col[1], 2)}${n * u > 22 ? tx(x + n * u / 2, y + h / 2 + 7, String(n), { size: 18, anchor: 'middle', weight: 700, color: col[1] }) : ''}</g>`;
    }
    const endMark = (x, y1, y2, label, o = 1) => `<g${op2(o)}>${line(x, y1, x, y2, C.bad, 2, '6 4')}${label ? tx(x, y2 + 20, label, { size: 17, anchor: 'middle', weight: 700, color: C.bad }) : ''}</g>`;

    /* ================================================================ properties */
    const PROP_END = { commutative_add: 3.4, commutative_mul: 3.4, associative_add: 4.6, distributive: 3.8, subtract: 4.6 };
    F.register('properties', {
        title: 'Why the number properties hold: rods, arrays and rectangles that move with the expression',
        use_when: 'Class 6–7 properties of whole numbers and integers, with no rule written. law: commutative_add (two rods '
            + 'swap; the end marker does not move), commutative_mul (an array turns a quarter turn: rows become columns), '
            + 'associative_add (a bracket slides from the first pair to the last pair; the total stays), distributive (an a by '
            + '(b + c) rectangle splits in two and "a ×" is copied to each part), subtract (a − b and b − a: taking more than '
            + 'there is runs past zero, so the order matters). The expression above moves with the picture.',
        subjects: ['Maths'],
        params: {
            law: { type: 'string', enum: Object.keys(PROP_END), required: true, desc: 'which property' },
            a: { type: 'number', min: 1, max: 12, required: true, desc: 'first number' },
            b: { type: 'number', min: 1, max: 12, required: true, desc: 'second number' },
            c: { type: 'number', min: 1, max: 9, desc: 'third number (associative_add, distributive)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'expression, model',
        example: { law: 'distributive', a: 4, b: 3, c: 5 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            if (![p.a, p.b, p.c].filter(v => v != null).every(Number.isInteger)) e.push('use whole numbers');
            if (/associative|distributive/.test(p.law) && p.c == null) e.push(`${p.law} needs c`);
            if (p.law === 'commutative_mul' && (p.a > 10 || p.b > 10)) e.push('commutative_mul: a and b up to 10');
            if (p.law === 'distributive' && p.a > 8) e.push('distributive: a up to 8');
            if (p.law === 'subtract' && p.a === p.b) e.push('subtract: use two different numbers');
            return e;
        },
        controls: p => [{ param: 'a', label: 'a', min: 1, max: p.law === 'commutative_mul' ? 10 : p.law === 'distributive' ? 8 : 12, step: 1 }, { param: 'b', label: 'b', min: 1, max: p.law === 'commutative_mul' ? 10 : 12, step: 1 }]
            .concat(p.c != null ? [{ param: 'c', label: 'c', min: 1, max: 9, step: 1 }] : []),
        animate: { param: 'at', end: p => (p.at == null ? 0 : PROP_END[p.law]), label: 't', scroll: true },
        compute(p) {
            const { a, b, c } = p;
            return { commutative_add: { left: a + b, right: b + a }, commutative_mul: { left: a * b, right: b * a }, associative_add: { left: a + b + c, right: a + (b + c) },
                distributive: { left: a * (b + c), right: a * b + a * c }, subtract: { left: a - b, right: b - a } }[p.law];
        },
        render(p, id, label) {
            const W = 640, live = p.at != null, t = live ? p.at : PROP_END[p.law], { a, b, c } = p;
            const ca = COL.a[1], cb = COL.b[1], cc = COL.c[1];
            let g = '', H = 320, say = '';
            if (p.law === 'commutative_add') {
                const u = Math.min(32, 500 / (a + b)), x0 = (W - (a + b) * u) / 2, y = 150, sw = ph(t, 0.8, 2.2);
                g += tokens([T('a', a, ca), T('p', '+', 0, 1), T('b', b, cb)], [T('b', b, cb), T('p', '+', 0, 1), T('a', a, ca)], sw, 64, 34, W, { b: 34, a: -18 });
                g += line(x0, y - 70, x0, y + 56, C.pencil, 1.5, '3 4');
                g += rod(lerp(x0, x0 + b * u, sw), y + 30 * arc(sw), a, u, COL.a) + rod(lerp(x0 + a * u, x0, sw), y - 70 * arc(sw), b, u, COL.b);
                g += endMark(x0 + (a + b) * u, y - 70, y + 56, String(a + b));
                if (t > 2.4) say = `${a} + ${b} = ${b} + ${a} = ${a + b}: the end did not move.`;
            } else if (p.law === 'commutative_mul') {
                const sw = ph(t, 0.8, 2.2), s = Math.min(26, 200 / Math.max(a, b)), cx = W / 2, cy = 200;
                g += tokens([T('a', a, ca), T('x', '×', 0, 1), T('b', b, cb)], [T('b', b, cb), T('x', '×', 0, 1), T('a', a, ca)], sw, 64, 34, W, { b: 34, a: -18 });
                let dots = '';
                for (let r = 0; r < a; r++) for (let k = 0; k < b; k++) {
                    const x = cx + (k - (b - 1) / 2) * s, y = cy + (r - (a - 1) / 2) * s;
                    dots += `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${num(s * 0.32, 1)}" style="fill:${r === 0 ? ca : C.ink}"/>`;
                }
                g += `<g transform="rotate(${num(90 * sw, 1)} ${cx} ${cy})">${dots}</g>`;
                g += tx(40, cy + 6, `${a} rows of ${b}`, { size: 18, weight: 700, color: C.pencil, opacity: 1 - clamp(sw * 2, 0, 1) }) + tx(40, cy + 6, `${b} rows of ${a}`, { size: 18, weight: 700, color: C.pencil, opacity: clamp(sw * 2 - 1, 0, 1) });
                H = 360;
                if (t > 2.4) say = `${a} × ${b} = ${b} × ${a} = ${a * b}: the same dots, turned.`;
            } else if (p.law === 'associative_add') {
                const n = a + b + c, u = Math.min(32, 500 / n), x0 = (W - n * u) / 2, y = 170;
                const g1 = ph(t, 0.6, 1.2), mv = ph(t, 2.2, 3.2);
                g += tokens([T('l', '(', 0, 1), T('a', a, ca), T('p1', '+', 0, 1), T('b', b, cb), T('r', ')', 0, 1), T('p2', '+', 0, 1), T('c', c, cc)],
                    [T('a', a, ca), T('p1', '+', 0, 1), T('l', '(', 0, 1), T('b', b, cb), T('p2', '+', 0, 1), T('c', c, cc), T('r', ')', 0, 1)], mv, 64, 34, W, { l: 26, r: 26 });
                g += rod(x0, y, a, u, COL.a) + rod(x0 + a * u, y, b, u, COL.b) + rod(x0 + (a + b) * u, y, c, u, COL.c);
                // the bracket: an outline round the first pair that slides to the last pair
                const xl = lerp(x0, x0 + a * u, mv), xr = lerp(x0 + (a + b) * u, x0 + n * u, mv);
                if (g1 > 0) g += rect(xl - 5, y - 9, xr - xl + 10, 48, 'none', C.ink, 2.4, ` rx="12"${op2(g1)}`);
                const lab1 = clamp(g1 - mv * 2, 0, 1), lab2 = clamp(mv * 2 - 1, 0, 1);
                g += tx((xl + xr) / 2, y - 20, `${a} + ${b} = ${a + b}`, { size: 18, anchor: 'middle', weight: 700, opacity: lab1 }) + tx((xl + xr) / 2, y - 20, `${b} + ${c} = ${b + c}`, { size: 18, anchor: 'middle', weight: 700, opacity: lab2 });
                g += endMark(x0 + n * u, y - 50, y + 66, String(n));
                if (t > 3.6) say = `(${a} + ${b}) + ${c} = ${a} + (${b} + ${c}) = ${n}: only the bracket moved.`;
            } else if (p.law === 'distributive') {
                const s = Math.min(30, 440 / (b + c + 1), 190 / a), wB = b * s, wC = c * s, gap = 34, sp = ph(t, 0.8, 1.9);
                const x0 = (W - (wB + wC + gap * sp)) / 2, y0 = 132;
                g += tokens([T('a', a, C.ink), T('x', '×', 0, 1), T('l', '(', 0, 1), T('b', b, cb), T('p', '+', 0, 1), T('c', c, cc), T('r', ')', 0, 1)],
                    [T('a', a, C.ink), T('x', '×', 0, 1), T('b', b, cb), T('p', '+', 0, 1), T('a2', a, C.ink, 0, 'a'), T('x2', '×', 0, 1), T('c', c, cc)].map(q => (q.id === 'a2' ? Object.assign(q, { from: 'a' }) : q.id === 'x2' ? Object.assign(q, { from: 'x' }) : q)), sp, 70, 34, W, { a2: 26, x2: 26 });
                const cells = (x, n, col) => { let q = ''; for (let r = 0; r < a; r++) for (let k = 0; k < n; k++) q += rect(x + k * s, y0 + r * s, s, s, col[0], col[1], 1); return q; };
                g += cells(x0, b, COL.b) + cells(x0 + wB + gap * sp, c, COL.c);
                g += tx(x0 - 12, y0 + a * s / 2 + 7, String(a), { size: 20, anchor: 'end', weight: 700 });
                const lo = ph(t, 1.9, 2.4);
                g += tx(x0 + wB / 2, y0 + a * s + 26, `${a} × ${b} = ${a * b}`, { size: 18, anchor: 'middle', weight: 700, color: cb, opacity: lo });
                g += tx(x0 + wB + gap * sp + wC / 2, y0 + a * s + 26, `${a} × ${c} = ${a * c}`, { size: 18, anchor: 'middle', weight: 700, color: cc, opacity: lo });
                H = y0 + a * s + 110;
                if (t > 2.6) say = `${a} × (${b} + ${c}) = ${a * b} + ${a * c} = ${a * (b + c)}`;
            } else {
                // a − b and b − a on one zero line: the second runs past zero
                const big = Math.max(a, b), small = Math.min(a, b), d = big - small, u = Math.min(30, 500 / (big + d)), z = (W - (big + d) * u) / 2 + d * u;
                const rows = [[a, b, 120], [b, a, 230]];
                g += line(z, 92, z, 280, C.ink, 2) + tx(z, 302, '0', { size: 18, anchor: 'middle', weight: 700 });
                rows.forEach(([x, y, ry], i) => {
                    const t0 = 0.8 + i * 1.8, take = clamp((t - t0) / 1.2, 0, 1) * y;
                    g += tx(24, ry + 22, `${x} − ${y}`, { size: 22, weight: 700 });
                    for (let k = 0; k < x; k++) {
                        const gone = k >= x - take, f = clamp(take - (x - 1 - k), 0, 1);
                        g += rect(z + k * u, ry, u, 30, gone ? NEG[0] : COL.a[0], gone ? NEG[1] : COL.a[1], 1, op2(1 - f * 0.85));
                    }
                    // what is still to be taken once the cells run out: owed, left of zero
                    const owe = Math.max(0, take - x);
                    for (let k = 0; k < Math.ceil(owe); k++) g += rect(z - (k + 1) * u, ry, u, 30, NEG[0], NEG[1], 1.4, ` stroke-dasharray="4 3"${op2(clamp(owe - k, 0, 1))}`);
                    if (t >= t0 + 1.3) g += tx(z + (x - y) * u / 2 + (x > y ? 0 : 0), ry - 10, `${x - y}`.replace('-', '−'), { size: 20, anchor: 'middle', weight: 700, color: x > y ? POS[1] : NEG[1] });
                });
                if (t > 4.0) say = `${a} − ${b} = ${a - b} but ${b} − ${a} = ${b - a}: the order matters.`.replace(/-(\d)/g, '−$1');
                H = 360;
            }
            if (say) g += tx(20, H - 26, say, { size: 19, weight: 700, color: C.good });
            return svgWrap(id, W, H, g, label || `${p.law} with ${a} and ${b}`);
        }
    });

    /* ================================================================ decimal_place */
    // each place keeps a colour: tens blue, ones green, tenths teal, hundredths purple, thousandths pink
    const DCOL = { 3: '#0F6B3A', 2: '#C2402F', 1: '#2F5BB7', 0: '#1F8A4C', '-1': '#0E7490', '-2': '#7C3AED', '-3': '#BE185D', '-4': '#9A3412', '-5': '#475569', '-6': '#475569' };
    const DFILL = { 0: '#BBF7D0', '-1': '#A5F3FC', '-2': '#DDD6FE', '-3': '#FBCFE8' };
    const DABBR = { 4: 'TTh', 3: 'Th', 2: 'H', 1: 'T', 0: 'O', '-1': 't', '-2': 'h', '-3': 'th', '-4': 'tth', '-5': 'hth', '-6': 'mth' };
    const DNAME = { 2: 'hundreds', 1: 'tens', 0: 'ones', '-1': 'tenths', '-2': 'hundredths', '-3': 'thousandths' };
    // 2.375 → {2: … } digits by place, without leading or trailing zeros
    function decDigits(n) {
        const [ip, fp = ''] = String(n).split('.'), out = {};
        String(Number(ip)).split('').forEach((d, i, arr) => { out[arr.length - 1 - i] = +d; });
        fp.split('').forEach((d, i) => { out[-1 - i] = +d; });
        if (Number(ip) === 0) delete out[0];
        Object.keys(out).forEach(k => { if (+k < 0 && !Object.keys(out).some(q => +q < +k && out[q])) if (!out[k]) delete out[k]; });
        return out;
    }
    const decPlaces = n => (String(n).split('.')[1] || '').length;
    const shiftEnd = p => 0.8 + Math.abs(p.shift) * 1.4 + 1.2;
    F.register('decimal_place', {
        title: 'Decimals: wholes, tenths, hundredths and thousandths; ×10 and ÷10 move the digits; comparing column by column',
        use_when: 'Class 6–7 decimals. By default: the number as blocks (a whole square is cut into 10 tenth strips and 100 '
            + 'hundredth squares, so a tenth is a strip and a hundredth a small square), its place chart, and its tenths form '
            + '(2.375 = 2 + 3/10 + 7/100 + 5/1000 = 2375/1000). shift k: × 10^k (or ÷ for negative k): the point stays still '
            + 'and the digits slide past it, zeros appearing where a place is left empty. vs: two decimals in one chart; the '
            + 'missing zeros are filled in, then the columns are compared from the left. Up to 99.999.',
        subjects: ['Maths'],
        params: {
            n: { type: 'number', min: 0, max: 99.999, required: true, desc: 'the decimal (up to 3 places)' },
            shift: { type: 'number', min: -3, max: 3, desc: 'multiply by 10 this many times (negative: divide)' },
            vs: { type: 'number', min: 0, max: 99.999, desc: 'a second decimal to compare with' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'blocks, chart, expanded, compare',
        example: { n: 2.375 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            if (decPlaces(p.n) > 3 || (p.vs != null && decPlaces(p.vs) > 3)) e.push('at most 3 decimal places');
            if (p.shift != null && !Number.isInteger(p.shift)) e.push('shift must be a whole number');
            return e;
        },
        controls: p => (p.shift != null ? [{ param: 'shift', label: 'multiply by 10 (times)', min: -3, max: 3, step: 1 }] : []),
        animate: { param: 'at', end: p => (p.at == null ? 0 : p.shift ? shiftEnd(p) : p.vs != null ? 5.4 : 4.4), label: 't', scroll: true },
        compute(p) {
            const dp = decPlaces(p.n), whole = Math.round(p.n * 10 ** dp);
            const out = { tenths_form: dp ? `${whole}/${10 ** dp}` : String(p.n) };
            if (p.shift) out.result = Number((p.n * 10 ** p.shift).toFixed(Math.max(0, dp - p.shift)));
            if (p.vs != null) out.sign = p.n > p.vs ? '>' : p.n < p.vs ? '<' : '=';
            return out;
        },
        render(p, id, label) {
            const W = 640, live = p.at != null;
            let g = '', H;
            if (p.shift) {
                // the point stays; the digits slide one column per ×10
                const k = p.shift, t = live ? p.at : shiftEnd(p), D = decDigits(p.n), places = Object.keys(D).map(Number);
                const hi = Math.max(0, ...places, ...places.map(q => q + k)), lo = Math.min(-1, ...places, ...places.map(q => q + k));
                const cols = hi - lo + 1, cw = Math.min(58, 560 / cols), x0 = (W - cols * cw) / 2, X = q => x0 + (hi - q) * cw + cw / 2, Y = 170;
                for (let q = hi; q >= lo; q--) g += rect(X(q) - cw / 2 + 2, 80, cw - 4, 30, '#FFFFFF', DCOL[q] || C.pencil, 1, ' rx="5"') + tx(X(q), 101, DABBR[q] || '', { size: 15, anchor: 'middle', weight: 700, color: DCOL[q] || C.pencil });
                const steps = clamp((t - 0.8) / 1.4, 0, Math.abs(k)), done = Math.floor(steps), u = ph(steps - done, 0.15, 0.85);
                const off = Math.sign(k) * (done + (done < Math.abs(k) ? u : 0));
                // the point: fixed between ones and tenths
                g += `<circle cx="${num(X(0) + cw / 2, 1)}" cy="${Y - 4}" r="5" style="fill:${C.bad}"/>`;
                places.forEach(q => { const qq = q + off, col = DCOL[Math.round(qq)] || C.ink; g += tx(X(qq), Y, String(D[q]), { size: 42, anchor: 'middle', weight: 700, color: col }); });
                // empty places between the digits and the point fill with 0 (a lone 0 in the ones place shows the start)
                const fin = places.map(q => q + k), endZ = ph(t, shiftEnd(p) - 1.0, shiftEnd(p) - 0.5), startZ = 1 - ph(t, 0.6, 0.9);
                const zeros = (ps, o) => { const top = Math.max(0, ...ps), bot = Math.min(...ps); for (let q = top; q >= Math.min(0, bot); q--) if (!ps.includes(q) && (q >= 0 || q > bot)) g += tx(X(q), Y, '0', { size: 42, anchor: 'middle', weight: 700, color: '#0E7490', opacity: o * 0.8 }); };
                zeros(places, startZ); zeros(fin, endZ);
                for (let i = 0; i < Math.abs(k); i++) { const o = ph(t, 0.8 + i * 1.4, 1.1 + i * 1.4); if (o > 0) g += tx(W / 2 + (i - (Math.abs(k) - 1) / 2) * 70, 60, k > 0 ? '×10' : '÷10', { size: 20, anchor: 'middle', weight: 700, color: C.bad, opacity: o }); }
                H = 300;
                if (t >= shiftEnd(p) - 0.5) g += tx(20, H - 40, `${p.n} ${k > 0 ? '×' : '÷'} ${10 ** Math.abs(k)} = ${this.compute(p).result}`, { size: 24, weight: 700, color: C.good });
                return svgWrap(id, W, H, g, label || `${p.n} times 10 to the ${k}`);
            }
            if (p.vs != null) {
                // two decimals, one chart: missing zeros come in, then the columns are compared from the left
                const t = live ? p.at : 5.4, A = decDigits(p.n), B = decDigits(p.vs);
                const all = [...Object.keys(A), ...Object.keys(B)].map(Number), hi = Math.max(0, ...all), lo = Math.min(-1, ...all);
                const cols = hi - lo + 1, cw = Math.min(64, 520 / (cols + 0.5)), x0 = (W - cols * cw) / 2 + 20, X = q => x0 + (hi - q) * cw + cw / 2, YA = 150, YB = 220;
                for (let q = hi; q >= lo; q--) g += rect(X(q) - cw / 2 + 2, 70, cw - 4, 30, '#FFFFFF', DCOL[q] || C.pencil, 1, ' rx="5"') + tx(X(q), 91, DABBR[q] || '', { size: 15, anchor: 'middle', weight: 700, color: DCOL[q] || C.pencil });
                g += `<circle cx="${num(X(0) + cw / 2, 1)}" cy="${YA - 4}" r="4.5" style="fill:${C.ink}"/><circle cx="${num(X(0) + cw / 2, 1)}" cy="${YB - 4}" r="4.5" style="fill:${C.ink}"/>`;
                const pad = ph(t, 0.6, 1.2), dig = (M, q) => (M[q] != null ? M[q] : q >= 0 && q <= Math.max(0, ...Object.keys(M).map(Number)) ? (q === 0 || Object.keys(M).some(r => +r > q) ? 0 : null) : null);
                let found = null;
                for (let q = hi; q >= lo; q--) { const da = dig(A, q) ?? 0, db = dig(B, q) ?? 0; if (da !== db) { found = q; break; } }
                const scanAt = q => 1.6 + (hi - q) * 0.6;
                for (let q = hi; q >= lo; q--) {
                    [[A, YA], [B, YB]].forEach(([M, y]) => {
                        const real = M[q] != null || (q === 0) || (q > 0 && Object.keys(M).some(r => +r > q));
                        const d = M[q] != null ? M[q] : 0;
                        if (!real && q > 0) return;
                        const ghost = M[q] == null && q < 0;
                        g += tx(X(q), y, String(d), { size: 40, anchor: 'middle', weight: 700, color: ghost ? '#0E7490' : DCOL[q] || C.ink, opacity: ghost ? pad * 0.75 : 1 });
                    });
                    const s0 = scanAt(q);
                    if (t >= s0 && (found == null || q >= found)) {
                        const hit = q === found, o = ph(t, s0, s0 + 0.3);
                        g += rect(X(q) - cw / 2 + 4, YA - 40, cw - 8, YB - YA + 54, hit ? 'none' : PAIRBG, hit ? C.bad : PAIR, hit ? 3 : 1.5, ` rx="10"${op2(o * (hit ? 1 : 0.6))}`);
                    }
                }
                H = 330;
                const sign = p.n > p.vs ? '>' : p.n < p.vs ? '<' : '=', tEnd = found == null ? scanAt(lo) + 0.6 : scanAt(found) + 0.6;
                if (t >= tEnd) g += tx(20, H - 40, `${p.n} ${sign} ${p.vs}`, { size: 26, weight: 700, color: C.good, opacity: ph(t, tEnd, tEnd + 0.4) });
                return svgWrap(id, W, H, g, label || `compare ${p.n} and ${p.vs}`);
            }
            // blocks, chart and tenths form
            const t = live ? p.at : 4.4, D = decDigits(p.n), ones = D[0] || 0, tens = D[1] || 0;
            const sq = Math.min(66, 520 / (ones + tens * 0.6 + 3.2)), Y0 = 74;
            let x = 30;
            const appear = q => (live ? ph(t, 0.5 + (1 - q) * 0.8, 1.0 + (1 - q) * 0.8) : 1);
            for (let k = 0; k < tens; k++) { g += `<g${op2(appear(1))}>${rect(x, Y0, sq * 0.5, sq, '#BFDBFE', DCOL[1], 1.5, ' rx="4"')}${tx(x + sq * 0.25, Y0 + sq / 2 + 6, '10', { size: 14, anchor: 'middle', weight: 700, color: DCOL[1] })}</g>`; x += sq * 0.6; }
            for (let k = 0; k < ones; k++) {
                // a whole: ten tenth strips, each of ten hundredth squares
                let s = rect(x, Y0, sq, sq, DFILL[0], DCOL[0], 1.6);
                for (let j = 1; j < 10; j++) s += line(x + j * sq / 10, Y0, x + j * sq / 10, Y0 + sq, DCOL[-1], 0.9, null) + line(x, Y0 + j * sq / 10, x + sq, Y0 + j * sq / 10, DCOL[-2], 0.4, null);
                g += `<g${op2(appear(0))}>${s}</g>`; x += sq + 6;
            }
            if (ones || tens) x += 8;
            const tenths = D[-1] || 0, hund = D[-2] || 0, thou = D[-3] || 0, u = sq / 10;
            for (let k = 0; k < tenths; k++) { let s = rect(x + k * (u + 2), Y0, u, sq, DFILL[-1], DCOL[-1], 1.2); for (let j = 1; j < 10; j++) s += line(x + k * (u + 2), Y0 + j * u, x + k * (u + 2) + u, Y0 + j * u, DCOL[-2], 0.4, null); g += `<g${op2(appear(-1))}>${s}</g>`; }
            x += tenths * (u + 2) + (tenths ? 10 : 0);
            for (let k = 0; k < hund; k++) g += `<g${op2(appear(-2))}>${rect(x + (k % 3) * (u + 2), Y0 + Math.floor(k / 3) * (u + 2), u, u, DFILL[-2], DCOL[-2], 1.2)}</g>`;
            x += (hund ? 3 * (u + 2) : 0) + (hund ? 10 : 0);
            for (let k = 0; k < thou; k++) g += `<g${op2(appear(-3))}>${rect(x, Y0 + k * 6, u, 3, DCOL[-3], null)}</g>`;
            // chart
            const places = Object.keys(D).map(Number), hi = Math.max(0, ...places), lo = Math.min(-1, ...places), cw = Math.min(96, 580 / (hi - lo + 1)), CY = Y0 + sq + 40;
            const cx0 = (W - (hi - lo + 1) * cw) / 2, CX = q => cx0 + (hi - q) * cw + cw / 2;
            for (let q = hi; q >= lo; q--) {
                g += rect(CX(q) - cw / 2 + 2, CY, cw - 4, 28, DFILL[q] || '#DBEAFE', DCOL[q], 1, ' rx="5"') + tx(CX(q), CY + 19, DNAME[q] || DABBR[q], { size: Math.min(14, cw / 6.4), anchor: 'middle', weight: 700, color: DCOL[q] });
                const d = D[q] != null ? D[q] : q === 0 ? 0 : (q < 0 && places.some(r => r < q)) || q > 0 ? 0 : null;
                if (d != null) g += tx(CX(q), CY + 70, String(d), { size: 38, anchor: 'middle', weight: 700, color: DCOL[q], opacity: appear(q) });
            }
            g += `<circle cx="${num(CX(0) + cw / 2, 1)}" cy="${CY + 64}" r="4.5" style="fill:${C.ink}"/>`;
            // the tenths form
            const dp = decPlaces(p.n), parts = [];
            places.sort((x1, x2) => x2 - x1).forEach(q => { if (!D[q]) return; if (parts.length) parts.push([' + ', C.ink]); parts.push([q >= 0 ? String(D[q] * 10 ** q) : `${D[q]}/${10 ** -q}`, DCOL[q]]); });
            const EY = CY + 120, eo = live ? ph(t, 3.2, 3.8) : 1;
            if (parts.length) g += spans(20, EY, [[`${p.n} = `, C.ink], ...parts, ...(dp ? [[` = ${Math.round(p.n * 10 ** dp)}/${10 ** dp}`, '#0E7490']] : [])], { size: 22, weight: 700, op: eo });
            H = EY + 40;
            return svgWrap(id, W, H, g, label || `${p.n} as wholes, tenths and hundredths`);
        }
    });

    /* ================================================================ ratio_tape */
    const RT_END = 5.4;
    F.register('ratio_tape', {
        title: 'Sharing in a ratio with a tape diagram: equal blocks, the known amount spread over its blocks, then all',
        use_when: 'Class 6–8 ratio and proportion. Two rows of equal blocks (a blocks and b blocks). The known amount '
            + '(the total, the first part, the second part, or the difference) is marked with a brace, split equally over '
            + 'the blocks it covers, and then every block gets the same value. Use for "share 60 in the ratio 2 : 3" style '
            + 'questions. Ratios are not reduced to decimals.',
        subjects: ['Maths'],
        params: {
            a: { type: 'number', min: 1, max: 12, required: true, desc: 'first part of the ratio' },
            b: { type: 'number', min: 1, max: 12, required: true, desc: 'second part of the ratio' },
            value: { type: 'number', min: 0, required: true, desc: 'the known amount' },
            known: { type: 'string', enum: ['total', 'first', 'second', 'difference'], desc: 'what the known amount is (default total)' },
            names: { type: 'string', desc: 'two names separated by a comma, e.g. "Asha,Ravi"' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'blocks, brace, values',
        example: { a: 2, b: 3, value: 60, names: 'Asha,Ravi' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && (!Number.isInteger(p.a) || !Number.isInteger(p.b))) e.push('a and b must be whole numbers');
            if (!e.length && p.known === 'difference' && p.a === p.b) e.push('difference needs a ≠ b');
            return e;
        },
        controls: () => [{ param: 'value', label: 'known amount', min: 0, max: 600, step: 1 }],
        animate: { param: 'at', end: p => (p.at == null ? 0 : RT_END), label: 't', scroll: true },
        compute(p) {
            const k = p.known || 'total', n = k === 'total' ? p.a + p.b : k === 'first' ? p.a : k === 'second' ? p.b : Math.abs(p.a - p.b), unit = p.value / n;
            return { unit, first: unit * p.a, second: unit * p.b, total: unit * (p.a + p.b) };
        },
        render(p, id, label) {
            const W = 640, H = 360, live = p.at != null, t = live ? p.at : RT_END, k = p.known || 'total', f = this.compute(p);
            const [nA, nB] = (p.names || 'first,second').split(',').map(s => s.trim());
            const w = Math.min(50, 400 / Math.max(p.a, p.b)), x0 = 130, YA = 110, YB = 180, h = 44;
            let g = tx(20, 40, `${p.a} : ${p.b}`, { size: 26, weight: 700 });
            const rowsO = ph(t, 0.3, 0.9);
            const covered = (row, j) => k === 'total' || (k === 'first' && row === 0) || (k === 'second' && row === 1) || (k === 'difference' && ((p.a > p.b && row === 0 && j >= p.b) || (p.b > p.a && row === 1 && j >= p.a)));
            [[p.a, YA, COL.a, nA, 0], [p.b, YB, COL.b, nB, 1]].forEach(([n, y, col, nm, row]) => {
                g += tx(x0 - 14, y + 29, nm, { size: 18, anchor: 'end', weight: 700, color: col[1], opacity: rowsO });
                for (let j = 0; j < n; j++) {
                    const lit = covered(row, j) && t >= 1.0 && t < 2.6;
                    g += rect(x0 + j * w, y, w, h, lit ? PAIRBG : col[0], col[1], 1.6, op2(rowsO));
                    const tj = covered(row, j) ? 2.4 : 3.4, o = ph(t, tj + j * 0.05, tj + j * 0.05 + 0.4);
                    if (o > 0) g += tx(x0 + j * w + w / 2, y + 29 - (1 - o) * 30, fmt(f.unit), { size: Math.min(18, w * 0.42), anchor: 'middle', weight: 700, color: col[1], opacity: o });
                }
            });
            // the brace over what is known
            const bo = ph(t, 1.0, 1.6);
            if (bo > 0) {
                let bx, by1, by2, horizontal = false, x1, x2, yb;
                if (k === 'total') { bx = x0 + Math.max(p.a, p.b) * w + 16; by1 = YA; by2 = YB + h; }
                else if (k === 'first' || k === 'second') { horizontal = true; x1 = x0; x2 = x0 + (k === 'first' ? p.a : p.b) * w; yb = k === 'first' ? YA - 12 : YB + h + 12; }
                else { horizontal = true; const longer = p.a > p.b ? 0 : 1; x1 = x0 + Math.min(p.a, p.b) * w; x2 = x0 + Math.max(p.a, p.b) * w; yb = longer === 0 ? YA - 12 : YB + h + 12; }
                if (!horizontal) g += `<path d="M${bx},${by1} q10,0 10,12 V${(by1 + by2) / 2 - 10} q0,10 10,10 q-10,0 -10,10 V${by2 - 12} q0,12 -10,12" style="fill:none;stroke:${PAIR}" stroke-width="2.4"${op2(bo)}/>` + tx(bx + 28, (by1 + by2) / 2 + 7, fmt(p.value), { size: 22, weight: 700, color: PAIR, opacity: bo });
                else { const up = yb < YA; g += `<path d="M${x1},${yb} ${up ? 'v-8' : 'v8'} H${x2} ${up ? 'v8' : 'v-8'}" style="fill:none;stroke:${PAIR}" stroke-width="2.4"${op2(bo)}/>` + tx((x1 + x2) / 2, yb + (up ? -16 : 28), fmt(p.value), { size: 20, anchor: 'middle', weight: 700, color: PAIR, opacity: bo }); }
            }
            const n = k === 'total' ? p.a + p.b : k === 'first' ? p.a : k === 'second' ? p.b : Math.abs(p.a - p.b);
            const so = ph(t, 1.8, 2.3) * (1 - ph(t, 4.2, 4.6));
            g += tx(20, H - 70, `${fmt(p.value)} ÷ ${n} block${n === 1 ? '' : 's'} = ${fmt(f.unit)} in each block`, { size: 19, weight: 700, color: PAIR, opacity: so });
            const eo = ph(t, 4.4, 5.0);
            if (eo > 0) {
                g += tx(x0 + p.a * w + (k === 'total' && p.a >= p.b ? 60 : 14), YA + 29, `= ${fmt(f.first)}`, { size: 20, weight: 700, color: COL.a[1], opacity: eo });
                g += tx(x0 + p.b * w + (k === 'total' && p.b >= p.a ? 60 : 14), YB + 29, `= ${fmt(f.second)}`, { size: 20, weight: 700, color: COL.b[1], opacity: eo });
                g += spans(20, H - 34, [[`${nA} `, C.ink], [`${p.a} × ${fmt(f.unit)} = ${fmt(f.first)}`, COL.a[1]], [`,  ${nB} `, C.ink], [`${p.b} × ${fmt(f.unit)} = ${fmt(f.second)}`, COL.b[1]]], { size: 19, weight: 700, op: eo });
            }
            return svgWrap(id, W, H, g, label || `${p.a} : ${p.b} tape diagram`);
        }
    });

    /* ================================================================ double_line */
    // the route from the known value to the target on the same line: ÷ to a common factor, then ×
    function dlRoute(k, target) {
        if (Number.isInteger(k) && Number.isInteger(target) && k > 0 && target > 0) {
            const g = gcd(k, target), out = [];
            if (k / g !== 1) out.push(['÷', k / g]);
            if (target / g !== 1) out.push(['×', target / g]);
            return out;
        }
        return [['÷', k], ['×', target]];
    }
    const DL_STEP = 1.6, dlEnd = p => 1.2 + dlRoute(p.on === 'top' ? p.a : p.b, p.target).length * DL_STEP + 1.0;
    F.register('double_line', {
        title: 'A double number line for percentages and ratios: the same ÷ and × on both lines',
        use_when: 'Class 7–8 percentages, unit rate and proportion. Two lines share their marks: top value a matches bottom '
            + 'value b (e.g. 80 marks ↔ 100 %). To reach the target, both lines take the same steps: ÷ down to a common '
            + 'factor, then × up (25 % of 80: ÷4 on both, so 25 % ↔ 20). on: which line the target is on (default bottom).',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            a: { type: 'number', min: 0, required: true, desc: 'known value on the top line' },
            b: { type: 'number', min: 0, required: true, desc: 'the value it matches on the bottom line' },
            target: { type: 'number', min: 0, required: true, desc: 'the value to find the partner of' },
            on: { type: 'string', enum: ['top', 'bottom'], desc: 'which line the target is on (default bottom)' },
            top: { type: 'string', desc: 'top line label (default the value units, e.g. "marks")' },
            bottom: { type: 'string', desc: 'bottom line label (default "%")' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'lines, steps, answer',
        example: { a: 80, b: 100, target: 25, top: 'marks', bottom: '%' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && (!(p.a > 0) || !(p.b > 0) || !(p.target > 0))) e.push('a, b and target must be more than 0');
            return e;
        },
        controls: () => [{ param: 'target', label: 'find the partner of', min: 1, max: 200, step: 1 }],
        animate: { param: 'at', end: p => (p.at == null ? 0 : dlEnd(p)), label: 't', scroll: true },
        compute(p) { const q = p.target / (p.on === 'top' ? p.a : p.b); return { answer: Math.round((p.on === 'top' ? p.b : p.a) * q * 1000) / 1000, steps: dlRoute(p.on === 'top' ? p.a : p.b, p.target).map(s => s.join('')) }; },
        render(p, id, label) {
            const W = 640, H = 372, live = p.at != null, t = live ? p.at : dlEnd(p), onTop = p.on === 'top';
            const k = onTop ? p.a : p.b, route = dlRoute(k, p.target), qT = p.target / k, span = Math.max(1, qT) * 1.08;
            const x0 = 50, X = q => x0 + q / span * 470, YT = 130, YB = 230;
            const tl = p.top || '', bl = p.bottom == null ? '%' : p.bottom;
            let g = '';
            [[YT, tl], [YB, bl]].forEach(([y, lab]) => { g += line(x0, y, 540, y, C.ink, 2) + `<path d="M546,${y} l-10,-6 v12 z" style="fill:${C.ink}"/>` + tx(554, y + 6, lab, { size: 16, color: C.pencil }); });
            const mark = (q, o, col = C.ink, big) => {
                if (o <= 0.01) return '';
                const x = X(q);
                return `<g${op2(o)}>${line(x, YT - 8, x, YT + 8, col, 2)}${line(x, YB - 8, x, YB + 8, col, 2)}${tx(x, YT - 16, fmt(p.a * q), { size: big ? 22 : 18, anchor: 'middle', weight: 700, color: col })}${tx(x, YB + 30, fmt(p.b * q), { size: big ? 22 : 18, anchor: 'middle', weight: 700, color: col })}</g>`;
            };
            g += mark(0, 1, C.pencil) + mark(1, ph(t, 0.3, 0.9), C.ink, true);
            g += line(X(1), YT + 10, X(1), YB - 10, C.faint, 1.5, '4 4');
            let q = 1;
            route.forEach(([op, v], i) => {
                const t0 = 1.2 + i * DL_STEP, nq = op === '÷' ? q / v : q * v, o = ph(t, t0, t0 + 0.6), last = i === route.length - 1;
                if (o > 0) {
                    // the same step drawn on both lines
                    const xa = X(q), xb = X(nq), mid = (xa + xb) / 2, lift = Math.min(40, 10 + Math.abs(xb - xa) * 0.2), col = op === '÷' ? '#7C3AED' : '#2F5BB7';
                    g += `<path d="M${num(xa, 1)},${YT - 40} Q${num(mid, 1)},${num(YT - 40 - lift, 1)} ${num(xb, 1)},${YT - 40}" style="fill:none;stroke:${col}" stroke-width="2"${op2(o)}/>` + tx(mid, YT - 46 - lift, `${op}${v}`, { size: 17, anchor: 'middle', weight: 700, color: col, opacity: o });
                    g += `<path d="M${num(xa, 1)},${YB + 42} Q${num(mid, 1)},${num(YB + 42 + lift, 1)} ${num(xb, 1)},${YB + 42}" style="fill:none;stroke:${col}" stroke-width="2"${op2(o)}/>` + tx(mid, YB + 60 + lift, `${op}${v}`, { size: 17, anchor: 'middle', weight: 700, color: col, opacity: o });
                    g += mark(nq, ph(t, t0 + 0.4, t0 + 0.9), last ? C.good : C.ink, last);
                }
                q = nq;
            });
            if (!route.length) g += mark(qT, 1, C.good, true);
            const tEnd = dlEnd(p) - 1.0;
            if (t >= tEnd) {
                const x = X(qT), o = ph(t, tEnd, tEnd + 0.4);
                g += rect(x - 34, YT - 40, 68, YB - YT + 82, 'none', PAIR, 2.4, ` rx="12"${op2(o)}`);
                const ans = this.compute(p).answer;
                g += tx(20, H - 20, onTop ? `${fmt(p.target)} ${tl} ↔ ${fmt(ans)} ${bl}` : `${fmt(p.target)} ${bl} ↔ ${fmt(ans)} ${tl}`, { size: 22, weight: 700, color: C.good, opacity: o });
            }
            return svgWrap(id, W, H, g, label || `double number line ${p.a} : ${p.b}`);
        }
    });

    F.math3 = { decDigits, dlRoute, layoutTokens };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
