/* ==========================================================================
   Maths figure tools, Phase 5: the mistake doctor (QXFigures pack). Load after figures-math4.js.

   A common wrong step is written out the way a student writes it, then tested with something you can see, and the
   right step passes the same test. No rule is written: the picture shows why the slip fails. The parts of the working
   carry the colours of the parts of the picture they stand for.

     mistake   case:
       transpose_sign    x + a = b  →  x = b + a        a balance: put the answer back in and it tips
       cancel_sum        (a × x + b)/a  →  x + b        the bottom divided only one term: the balance tips
       add_fractions     a/b + c/d  →  (a + c)/(b + d)  fraction strips: the "sum" is shorter than one part alone
       decimal_length    0.45 > 0.5 ("45 is more")      bars of hundredths: the shorter decimal is the longer bar
       square_sum        (a + b)² = a² + b²             the square of side a + b: two a × b pieces are missing
       decimal_multiply  0.3 × 0.2 = 0.6                a hundred square: the overlap is only 6 small squares
       subtract_negative a − (−b) = a − b               the arrow for b is flipped twice, so it points forward
   ========================================================================== */
(function (root) {
    'use strict';
    const inNode = typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined';
    const F = root.QXFigures || (inNode ? require('./figures.js') : null);
    if (!F || !F.math4) throw new Error('figures-math5.js needs figures-math4.js loaded first');
    const { num, checkParams } = F.kit;
    const { C, clamp, lerp, tx, rect, line, svgWrap } = F.math.kit;
    const { spans, ph, op2, gcd } = F.math2.kit;
    const BAD = '#C2402F', GOOD = '#1F8A4C', A = '#2F5BB7', B = '#B7791F', P = '#7C3AED';
    const fmt = v => String(Math.round(v * 1000) / 1000).replace('-', '−');
    const END = 5.4, endOf = c => (c === 'add_fractions' ? 6.6 : c === 'square_sum' ? 7.0 : END);
    // the beats every case shares: the slip is written, it is tested, it fails (✗), the right step passes (✓)
    const T = { wrong: [0.2, 0.8], test: [1.2, 2.6], cross: 2.6, right: [3.2, 3.8], fix: [3.6, 4.8], tick: 4.6 };

    const mark = (x, y, ok, o) => (o <= 0.01 ? '' : `<g${op2(o)}><circle cx="${x}" cy="${y}" r="15" style="fill:${ok ? GOOD : BAD}"/>${ok
        ? `<path d="M${x - 7},${y} l5,5 l9,-10" style="fill:none;stroke:#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`
        : `<path d="M${x - 6},${y - 6} l12,12 M${x + 6},${y - 6} l-12,12" style="stroke:#FFFFFF" stroke-width="3" stroke-linecap="round"/>`}</g>`);
    // the written slip at the top (struck through once it has failed) and the right step at the bottom
    function frame(t, wrongParts, rightParts, H, o = {}) {
        let g = '';
        const wo = ph(t, ...T.wrong), ro = ph(t, ...(o.right || T.right)), cross = o.cross || T.cross, x = ph(t, cross, cross + 0.4), tick = o.tick || T.tick;
        g += mark(30, 40, false, x) + spans(56, 48, wrongParts, { size: 24, weight: 700, op: wo });
        void cross;
        if (x > 0) g += line(56, 41, lerp(56, 56 + wrongParts.reduce((s, [w]) => s + w.length, 0) * 11.2, x), 41, BAD, 2.4);
        g += mark(30, H - 34, true, ph(t, tick, tick + 0.3)) + spans(56, H - 26, rightParts, { size: 24, weight: 700, op: ro });
        return g;
    }
    // a balance: the side that weighs more goes down
    function balance(cx, cy, left, right, tilt, col) {
        const a = tilt * 13 * Math.PI / 180, L = 165, dx = Math.cos(a) * L, dy = Math.sin(a) * L;
        // a pan widens to fit its label
        const pan = (x, y, label) => { const w = Math.max(120, label.length * 9.6 + 22); return `${line(x, y, x - 46, y + 46, C.pencil, 1.4)}${line(x, y, x + 46, y + 46, C.pencil, 1.4)}${rect(x - w / 2, y + 46, w, 34, '#FFFFFF', col, 2, ' rx="8"')}${tx(x, y + 69, label, { size: 17, anchor: 'middle', weight: 700, color: col })}`; };
        return `<g>${line(cx, cy, cx, cy + 120, C.ink, 3)}<path d="M${cx - 30},${cy + 124} h60 l-8,-8 h-44 z" style="fill:${C.ink}"/>`
            + `${line(cx - dx, cy + dy, cx + dx, cy - dy, col, 4)}<circle cx="${cx}" cy="${cy}" r="6" style="fill:${C.ink}"/>`
            + pan(cx - dx, cy + dy, left) + pan(cx + dx, cy - dy, right) + '</g>';
    }
    const bounce = u => { u = clamp(u, 0, 1); return 1 - Math.pow(1 - u, 3) * Math.cos(u * Math.PI * 2); };

    const CASES = {
        transpose_sign: { needs: ['a', 'b'], example: { a: 7, b: 12 } },
        cancel_sum: { needs: ['a', 'b'], example: { a: 2, b: 6 } },
        add_fractions: { needs: ['a', 'b', 'c', 'd'], example: { a: 1, b: 2, c: 1, d: 3 } },
        decimal_length: { needs: ['a', 'b'], example: { a: 0.45, b: 0.5 } },
        square_sum: { needs: ['a', 'b'], example: { a: 3, b: 2 } },
        decimal_multiply: { needs: ['a', 'b'], example: { a: 0.3, b: 0.2 } },
        subtract_negative: { needs: ['a', 'b'], example: { a: 3, b: 4 } }
    };
    const decs = v => (String(v).split('.')[1] || '').length;

    F.register('mistake', {
        title: 'Mistake doctor: a common wrong step, tested with a picture, next to the right one',
        use_when: 'Any class, as a "common mistake" figure: the slip is written the way students write it, a picture tests it '
            + '(a balance that tips when the answer is put back in; fraction strips; bars of hundredths; the square of a + b; a '
            + 'hundred square; an arrow flipped twice), the slip is struck out, and the right step passes the same test. Cases: '
            + Object.keys(CASES).join(', ') + '.',
        subjects: ['Maths'],
        params: {
            case: { type: 'string', enum: Object.keys(CASES), required: true, desc: 'which mistake' },
            a: { type: 'number', desc: 'first number of the case' },
            b: { type: 'number', desc: 'second number' },
            c: { type: 'number', desc: 'third number (add_fractions)' },
            d: { type: 'number', desc: 'fourth number (add_fractions)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'slip, test, fix',
        example: { case: 'add_fractions', a: 1, b: 2, c: 1, d: 3 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            const cs = CASES[p.case], miss = cs.needs.filter(k => p[k] == null);
            if (miss.length) return [`${p.case} needs ${miss.join(', ')}`];
            const { a, b, c, d } = p, whole = v => Number.isInteger(v);
            if (p.case === 'transpose_sign' && !(whole(a) && whole(b) && a > 0 && a <= 20 && b >= 0 && b <= 40)) e.push('transpose_sign: whole a 1–20, b 0–40');
            if (p.case === 'cancel_sum' && !(whole(a) && whole(b) && a >= 2 && a <= 9 && b >= 1 && b <= 20)) e.push('cancel_sum: whole a 2–9, b 1–20');
            if (p.case === 'add_fractions' && !([a, b, c, d].every(whole) && b >= 2 && d >= 2 && b <= 12 && d <= 12 && a >= 1 && c >= 1 && a < b && c < d)) e.push('add_fractions: proper fractions a/b and c/d, bottoms 2–12');
            if (p.case === 'decimal_length' && !(a > 0 && b > 0 && a < 1 && b < 1 && decs(a) > decs(b) && decs(a) <= 3 && a < b)) e.push('decimal_length: a has more decimal places than b but is smaller, both below 1 (e.g. 0.45 and 0.5)');
            if (p.case === 'square_sum' && !(whole(a) && whole(b) && a >= 1 && b >= 1 && a + b <= 12)) e.push('square_sum: whole a, b ≥ 1 with a + b ≤ 12');
            if (p.case === 'decimal_multiply' && !(a > 0 && b > 0 && a < 1 && b < 1 && decs(a) === 1 && decs(b) === 1)) e.push('decimal_multiply: a and b are tenths, 0.1–0.9');
            if (p.case === 'subtract_negative' && !(whole(a) && whole(b) && Math.abs(a) <= 8 && b >= 1 && b <= 8)) e.push('subtract_negative: whole a −8–8, b 1–8');
            return e;
        },
        animate: { param: 'at', end: p => (p.at == null ? 0 : endOf(p.case)), label: 't' },
        compute(p) {
            const { a, b, c, d } = p;
            switch (p.case) {
                case 'transpose_sign': return { wrong: b + a, right: b - a };
                case 'cancel_sum': return { wrong: `x + ${b}`, right: b % a ? `x + ${b}/${a}` : `x + ${b / a}` };
                case 'add_fractions': { const n = a * d + c * b, m = b * d, g = gcd(n, m); return { wrong: `${a + c}/${b + d}`, right: `${n / g}/${m / g}` }; }
                case 'decimal_length': return { wrong: `${a} > ${b}`, right: `${b} > ${a}` };
                case 'square_sum': return { wrong: a * a + b * b, right: (a + b) ** 2, missing: 2 * a * b };
                case 'decimal_multiply': return { wrong: Math.round(a * b * 1000) / 100, right: Math.round(a * b * 100) / 100 };
                default: return { wrong: a - b, right: a + b };
            }
        },
        render(p, id, label) {
            const W = 640, live = p.at != null, t = live ? p.at : endOf(p.case), { a, b, c, d } = p;
            const test = ph(t, ...T.test), fix = ph(t, ...T.fix);
            let g = '', H = 400;
            if (p.case === 'transpose_sign') {
                // x + a = b: the +a crosses and must turn into −a. Test: put the answer back into x + a
                const xw = b + a, xr = b - a;
                g += frame(t, [[`x `, C.ink], [`+ ${a}`, B], [` = ${b}   →   x = ${b} `, C.ink], [`+ ${a}`, BAD]], [[`x `, C.ink], [`+ ${a}`, B], [` = ${b}   →   x = ${b} `, C.ink], [`− ${a}`, GOOD], [` = ${xr}`, GOOD]], H);
                const x = fix > 0 ? xr : xw, L = x + a, tilt = fix > 0 ? lerp(Math.sign(xw + a - b), 0, fix) : Math.sign(L - b) * bounce(test);
                g += tx(W / 2, 96, `put x = ${x} back into x + ${a}`, { size: 17, anchor: 'middle', color: C.pencil, opacity: Math.max(test > 0 ? 1 : 0, 0) });
                if (test > 0) g += balance(W / 2, 170, `${x} + ${a} = ${L}`, `${b}`, tilt, fix > 0.5 ? GOOD : test > 0.3 ? BAD : C.ink);
            } else if (p.case === 'cancel_sum') {
                // (a·x + b)/a: the bottom divides the whole top, not just the a·x
                const x = 2, v = (a * x + b) / a, wrongV = x + b, rightT = b % a ? `${b}/${a}` : String(b / a);
                g += frame(t, [[`(${a}x + `, C.ink], [`${b}`, BAD], [`) ÷ ${a}  →  x + `, C.ink], [`${b}`, BAD]], [[`(${a}x + ${b}) ÷ ${a}  →  x + `, C.ink], [rightT, GOOD]], H);
                g += tx(W / 2, 96, `try x = ${x}`, { size: 17, anchor: 'middle', color: C.pencil, opacity: test > 0 ? 1 : 0 });
                const rv = fix > 0 ? `${x} + ${fmt(b / a)} = ${fmt(v)}` : `${x} + ${b} = ${wrongV}`;
                const tilt = fix > 0 ? lerp(Math.sign(v - wrongV), 0, fix) : Math.sign(v - wrongV) * bounce(test);
                if (test > 0) g += balance(W / 2, 170, `(${a} × ${x} + ${b}) ÷ ${a} = ${fmt(v)}`, rv, tilt, fix > 0.5 ? GOOD : test > 0.3 ? BAD : C.ink);
            } else if (p.case === 'add_fractions') {
                // strips: a/b (blue), c/d (orange); the "sum" (a+c)/(b+d) (red) is shorter than a/b alone. The fix is the
                // fraction-strip method: cut both strips into parts of one size (the LCM of the bottoms), then count
                const U = 240, x0 = 90, rs = this.compute(p), L = b * d / gcd(b, d), na = a * L / b, nc = c * L / d, n = na + nc;
                const cutU = ph(t, 3.5, 4.2), lab = ph(t, 4.0, 4.4), slide = ph(t, 4.6, 5.5), sumO = ph(t, 5.5, 5.9);
                g += frame(t, [[`${a}/${b}`, A], [' + ', C.ink], [`${c}/${d}`, B], [' = ', C.ink], [`${a + c}/${b + d}`, BAD]],
                    [[`${a}/${b} + ${c}/${d} = `, C.ink], [`${na}/${L}`, A], [' + ', C.ink], [`${nc}/${L}`, B], [' = ', C.ink], [`${n}/${L}`, GOOD], ...(rs.right !== `${n}/${L}` ? [[` = ${rs.right}`, GOOD]] : [])], H, { right: [5.5, 5.9], tick: 5.9 });
                const strip = (y, num0, den, col, fill, o = 1) => {
                    if (o <= 0.01) return '';
                    let s2 = rect(x0, y, U, 32, '#FFFFFF', C.faint, 1);
                    for (let k = 1; k < den; k++) s2 += line(x0 + k * U / den, y, x0 + k * U / den, y + 32, C.faint, 1, null);
                    return `<g${op2(o)}>${s2}${rect(x0, y, U * num0 / den, 32, fill, col, 2)}</g>`;
                };
                // the new cuts: every part split into L / bottom smaller parts, dashed lines growing down
                const recut = (y, den) => { let s2 = ''; if (cutU <= 0) return s2; for (let k = 1; k < L; k++) if ((k * den) % L) s2 += line(x0 + k * U / L, y, x0 + k * U / L, y + 32 * cutU, '#0E9F8E', 1.6, '4 3'); return s2; };
                const so = ph(t, 0.4, 1.0), lbl = (y, oldT, newT, col, o) => tx(x0 - 12, y, oldT, { size: 18, anchor: 'end', weight: 700, color: col, opacity: o * (1 - lab) }) + tx(x0 - 12, y, newT, { size: 18, anchor: 'end', weight: 700, color: col, opacity: o * lab });
                g += lbl(128, `${a}/${b}`, `${na}/${L}`, A, so) + strip(106, a, b, A, '#BFDBFE', so) + recut(106, b);
                g += lbl(178, `${c}/${d}`, `${nc}/${L}`, B, so * (1 - slide)) + strip(156, c, d, B, '#FDE7B0', so * (1 - slide * 0.85)) + recut(156, d);
                const wrongO = test * (1 - cutU);
                g += tx(x0 - 12, 228, `${a + c}/${b + d}`, { size: 18, anchor: 'end', weight: 700, color: BAD, opacity: wrongO }) + strip(206, a + c, b + d, BAD, '#FECACA', wrongO);
                // the "sum" ends before a/b does: a gap that should not be there
                const gx1 = x0 + U * (a + c) / (b + d), gx2 = x0 + U * a / b, go = ph(t, 1.9, 2.3) * (1 - cutU);
                if (go > 0 && gx2 > gx1) g += rect(gx1, 206, gx2 - gx1, 32, 'none', BAD, 2.4, ` stroke-dasharray="5 4"${op2(go)}`) + line(gx2, 100, gx2, 244, BAD, 1.8, '4 4').replace('/>', `${op2(go)}/>`);
                // the orange parts, now the same size as the blue ones, slide onto the end and are counted
                if (slide > 0) {
                    const pw = U / L, X0 = lerp(x0, x0 + na * pw, slide), Y0 = lerp(156, 106, slide);
                    for (let k = 0; k < nc; k++) g += rect(X0 + k * pw, Y0, pw, 32, '#FDE7B0', B, 1.6);
                    if (n > L) g += rect(x0 + U, 106, U, 32, 'none', C.faint, 1, ' stroke-dasharray="4 3"');
                }
                if (sumO > 0) g += tx(x0 + U * Math.max(1, n / L) + 12, 128, `${na} + ${nc} = ${n} parts of ${L}`, { size: 17, weight: 700, color: GOOD, opacity: sumO });
            } else if (p.case === 'decimal_length') {
                // bars from 0 to 1: the decimal with more digits is the shorter bar
                const U = 460, x0 = 90, so = ph(t, 1.2, 2.0);
                const da = String(a).split('.')[1], db = String(b).split('.')[1], pad = db + '0'.repeat(da.length - db.length);
                g += frame(t, [[`${a}`, A], [' > ', BAD], [`${b}`, B], [`   (${da} is more than ${db})`, C.pencil]], [[`${b}`, B], [' > ', GOOD], [`${a}`, A], ['   (', C.pencil], [pad, B], [' is more than ', C.pencil], [da, A], [')', C.pencil]], H);
                g += line(x0, 120, x0, 250, C.ink, 1.5) + line(x0 + U, 120, x0 + U, 250, C.ink, 1.5, '4 4') + tx(x0, 272, '0', { size: 16, anchor: 'middle' }) + tx(x0 + U, 272, '1', { size: 16, anchor: 'middle' });
                for (let k = 1; k < 10; k++) g += line(x0 + k * U / 10, 248, x0 + k * U / 10, 256, C.pencil, 1);
                g += tx(x0 - 10, 162, String(a), { size: 18, anchor: 'end', weight: 700, color: A }) + rect(x0, 140, U * a * so, 34, '#BFDBFE', A, 2);
                g += tx(x0 - 10, 222, String(b), { size: 18, anchor: 'end', weight: 700, color: B }) + rect(x0, 200, U * b * so, 34, '#FDE7B0', B, 2);
                const lo = ph(t, 2.2, 2.6);
                if (lo > 0) g += rect(x0 + U * a, 200, U * (b - a), 34, 'none', BAD, 2.4, ` stroke-dasharray="5 4"${op2(lo)}`) + line(x0 + U * a, 130, x0 + U * a, 240, BAD, 1.8, '4 4').replace('/>', `${op2(lo)}/>`);
            } else if (p.case === 'square_sum') {
                // the square of side a + b, with a and b marked along the top and down the left. Each region fills from
                // the two edge pieces it is made of (they light up, and the product is written): a × a = a², b × b = b².
                // The slip stops there and leaves two holes; the fix fills them the same way: b × a and a × b
                const S = Math.min(200 / (a + b), 34), x0 = W / 2 - (a + b) * S / 2 + 20, y0 = 120, sq = (a + b) * S, aw = a * S;
                H = y0 + sq + 128;
                g += frame(t, [[`(${a} + ${b})² = `, C.ink], [`${a}²`, A], [' + ', C.ink], [`${b}²`, B], [` = ${a * a + b * b}`, BAD]],
                    [[`(${a} + ${b})² = `, C.ink], [`${a}²`, A], [' + ', C.ink], [`2 × ${a} × ${b}`, P], [' + ', C.ink], [`${b}²`, B], [` = ${(a + b) ** 2}`, GOOD]], H, { cross: 3.5, right: [5.8, 6.2], tick: 6.2 });
                g += rect(x0, y0, sq, sq, '#FFFFFF', C.ink, 2);
                for (let k = 1; k < a + b; k++) g += line(x0 + k * S, y0, x0 + k * S, y0 + sq, C.faint, 0.8, null) + line(x0, y0 + k * S, x0 + sq, y0 + k * S, C.faint, 0.8, null);
                // the regions, in order: a², b², then (the fix) the two a × b rectangles
                const regs = [
                    { x: x0, y: y0, w: aw, h: aw, top: 'a', left: 'a', t0: 1.5, fill: ['#BFDBFE', A], text: `${a} × ${a} = ${a}² = ${a * a}`, lab: `${a}²` },
                    { x: x0 + aw, y: y0 + aw, w: sq - aw, h: sq - aw, top: 'b', left: 'b', t0: 2.4, fill: ['#FDE7B0', B], text: `${b} × ${b} = ${b}² = ${b * b}`, lab: `${b}²` },
                    { x: x0 + aw, y: y0, w: sq - aw, h: aw, top: 'b', left: 'a', t0: 4.0, fill: ['#EDE9FE', P], text: `${b} × ${a} = ${a * b}`, lab: `${b} × ${a}` },
                    { x: x0, y: y0 + aw, w: aw, h: sq - aw, top: 'a', left: 'b', t0: 4.9, fill: ['#EDE9FE', P], text: `${a} × ${b} = ${a * b}`, lab: `${a} × ${b}` }
                ];
                const cur = regs.find(r0 => t >= r0.t0 && t < r0.t0 + 0.85);
                // the side pieces: a (blue) and b (orange) along the top and down the left; the current region's pieces glow
                const so = ph(t, 0.8, 1.3), lit = (side, which) => !!cur && cur[side] === which;
                const piece = (x, y, w, h, col, on) => rect(x, y, w, h, on ? col[1] : col[0], col[1], on ? 2.6 : 1.4, ' rx="3"');
                let sd = piece(x0, y0 - 20, aw, 14, ['#BFDBFE', A], lit('top', 'a')) + piece(x0 + aw, y0 - 20, sq - aw, 14, ['#FDE7B0', B], lit('top', 'b'))
                    + piece(x0 - 20, y0, 14, aw, ['#BFDBFE', A], lit('left', 'a')) + piece(x0 - 20, y0 + aw, 14, sq - aw, ['#FDE7B0', B], lit('left', 'b'));
                sd += tx(x0 + aw / 2, y0 - 26, String(a), { size: 17, anchor: 'middle', weight: 700, color: A }) + tx(x0 + aw + (sq - aw) / 2, y0 - 26, String(b), { size: 17, anchor: 'middle', weight: 700, color: B });
                sd += tx(x0 - 26, y0 + aw / 2 + 6, String(a), { size: 17, anchor: 'end', weight: 700, color: A }) + tx(x0 - 26, y0 + aw + (sq - aw) / 2 + 6, String(b), { size: 17, anchor: 'end', weight: 700, color: B });
                sd += tx(x0 + sq / 2, y0 - 46, `${a} + ${b}`, { size: 18, anchor: 'middle', weight: 700 }) + tx(x0 - 46, y0 + sq / 2 + 6, `${a} + ${b}`, { size: 18, anchor: 'end', weight: 700 });
                g += `<g${op2(so)}>${sd}</g>`;
                regs.forEach((r0, i) => {
                    const o = ph(t, r0.t0, r0.t0 + 0.5) * (i >= 2 ? 1 : 1);
                    if (o > 0) g += rect(r0.x, r0.y, r0.w, r0.h, r0.fill[0], r0.fill[1], 2, op2(o)) + tx(r0.x + r0.w / 2, r0.y + r0.h / 2 + 7, r0.lab, { size: Math.min(20, r0.w / (r0.lab.length * 0.55)), anchor: 'middle', weight: 700, color: r0.fill[1], opacity: ph(t, r0.t0 + 0.4, r0.t0 + 0.8) });
                });
                // after a² and b², two pieces are still empty: what the slip leaves out
                const hole = ph(t, 3.1, 3.5) * (1 - ph(t, 4.0, 4.3));
                [regs[2], regs[3]].forEach(r0 => { if (hole > 0) g += rect(r0.x + 3, r0.y + 3, r0.w - 6, r0.h - 6, 'none', BAD, 2.6, ` stroke-dasharray="6 4"${op2(hole)}`) + tx(r0.x + r0.w / 2, r0.y + r0.h / 2 + 6, 'missing', { size: 15, anchor: 'middle', weight: 700, color: BAD, opacity: hole }); });
                // while a region fills: which two pieces make it
                if (cur) g += tx(W / 2, y0 + sq + 34, cur.text, { size: 21, anchor: 'middle', weight: 700, color: cur.fill[1], opacity: ph(t, cur.t0, cur.t0 + 0.3) });
                else if (hole > 0) g += tx(W / 2, y0 + sq + 34, `${(a + b) ** 2} small squares, not ${a * a + b * b}`, { size: 20, anchor: 'middle', weight: 700, color: BAD, opacity: hole });
            } else if (p.case === 'decimal_multiply') {
                // a hundred square: a of the columns (blue) and b of the rows (orange) overlap in a·b·100 small squares
                const S = 22, x0 = 150, y0 = 96, ca = Math.round(a * 10), rb = Math.round(b * 10), wrongCells = Math.round(a * b * 1000);
                H = y0 + 10 * S + 110;
                g += frame(t, [[`${a}`, A], [' × ', C.ink], [`${b}`, B], [` = ${this.compute(p).wrong}`, BAD]], [[`${a}`, A], [' × ', C.ink], [`${b}`, B], [` = ${this.compute(p).right}`, GOOD], ['  (', C.pencil], [`${ca * rb}`, P], [' of 100 squares)', C.pencil]], H);
                const so = ph(t, 0.6, 1.4);
                for (let r = 0; r < 10; r++) for (let k = 0; k < 10; k++) {
                    const inA = k < ca, inB = r < rb, fill = inA && inB ? '#DDD6FE' : inA ? '#DBEAFE' : inB ? '#FEF3C7' : '#FFFFFF';
                    g += rect(x0 + k * S, y0 + r * S, S, S, so > 0.5 ? fill : '#FFFFFF', C.faint, 0.8);
                }
                g += rect(x0, y0, 10 * S, 10 * S, 'none', C.ink, 2) + rect(x0, y0, ca * S, rb * S, 'none', P, 3, op2(so));
                g += tx(x0 + ca * S / 2, y0 - 8, String(a), { size: 17, anchor: 'middle', weight: 700, color: A, opacity: so }) + tx(x0 - 8, y0 + rb * S / 2 + 6, String(b), { size: 17, anchor: 'end', weight: 700, color: B, opacity: so });
                // what 0.6 would be: 60 small squares, far more than the overlap
                const wo = ph(t, 1.8, 2.4) * (1 - fix);
                if (wo > 0) { const fullRows = Math.floor(wrongCells / 10), rest = wrongCells % 10; g += `<path d="M${x0},${y0} h${10 * S} v${fullRows * S} h${-(10 - rest) * S} v${rest ? S : 0} h${-rest * S} z" style="fill:none;stroke:${BAD}" stroke-width="2.6" stroke-dasharray="6 4"${op2(wo)}/>` + tx(x0 + 10 * S + 14, y0 + fullRows * S / 2 + 6, `${this.compute(p).wrong} would be ${wrongCells} squares`, { size: 16, weight: 700, color: BAD, opacity: wo }); }
                if (fix > 0) g += tx(x0 + 10 * S + 14, y0 + rb * S / 2 + 6, `${ca * rb} squares = ${this.compute(p).right}`, { size: 16, weight: 700, color: GOOD, opacity: fix });
            } else {
                // a − (−b): the arrow for b flips at each minus, twice, so it ends up pointing forward
                const lo = Math.min(a - b, 0) - 1, hi = Math.max(a + b, 0) + 1, X = v => 60 + (v - lo) * 520 / (hi - lo), LY = 250;
                g += frame(t, [[`${a} − `, C.ink], [`(−${b})`, B], [` = ${a} − ${b} = ${a - b}`.replace(/-(\d)/g, '−$1'), BAD]], [[`${a} − `, C.ink], [`(−${b})`, B], [` = ${a} + ${b} = ${a + b}`.replace(/-(\d)/g, '−$1'), GOOD]], H);
                g += line(40, LY, 600, LY, C.ink, 2);
                for (let v = lo; v <= hi; v++) g += line(X(v), LY - 6, X(v), LY + 6, C.ink, 1.4) + tx(X(v), LY + 26, String(v).replace('-', '−'), { size: 15, anchor: 'middle', weight: v === 0 ? 700 : null });
                // the arrow for b: drawn, flipped by the inner minus, flipped again by the outer minus
                const f1 = ph(t, 1.2, 1.8), f2 = ph(t, 3.2, 3.8), dir = Math.cos(Math.PI * (f1 + f2)), len = b * 520 / (hi - lo);
                const ax = W / 2, ay = 130;
                g += tx(ax, 96, f1 < 0.5 ? `${b}` : f2 < 0.5 ? `−${b}` : `−(−${b})`, { size: 20, anchor: 'middle', weight: 700, color: B });
                g += `<g transform="translate(${ax},${ay}) scale(${num(dir, 3)},1)">${line(-len / 2, 0, len / 2, 0, B, 4)}<path d="M${len / 2 + 8},0 l-14,-8 v16 z" style="fill:${B}"/></g>`;
                // where the slip lands, and where the arrow really takes you
                const wl = ph(t, 2.0, 2.5) * (1 - fix);
                if (wl > 0) g += `<path d="M${X(a)},${LY - 8} Q${(X(a) + X(a - b)) / 2},${LY - 60} ${X(a - b)},${LY - 8}" style="fill:none;stroke:${BAD}" stroke-width="2.6" stroke-dasharray="6 4"${op2(wl)}/>` + mark(X(a - b), LY - 40, false, wl * 0.9);
                if (fix > 0) g += `<path d="M${X(a)},${LY - 8} Q${(X(a) + X(a + b)) / 2},${LY - 70} ${X(a + b)},${LY - 8}" style="fill:none;stroke:${GOOD}" stroke-width="3"${op2(fix)}/>`;
                g += `<circle cx="${X(a)}" cy="${LY}" r="6" style="fill:${C.ink}"/>`;
            }
            return svgWrap(id, W, H, g, label || `common mistake: ${p.case.replace(/_/g, ' ')}`);
        }
    });

    F.math5 = { CASES };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
