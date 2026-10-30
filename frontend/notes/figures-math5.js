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
    const END = 5.4, endOf = c => (c === 'add_fractions' ? 6.6 : c === 'square_sum' ? 9.0 : END);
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
        animate: { param: 'at', end: p => (p.at == null ? 0 : endOf(p.case)), label: 't', scroll: true },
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
                    [[`(${a} + ${b})² = `, C.ink], [`${a}²`, A], [' + ', C.ink], [`2 × ${a} × ${b}`, P], [' + ', C.ink], [`${b}²`, B], [` = ${(a + b) ** 2}`, GOOD]], H, { cross: 4.6, right: [7.9, 8.3], tick: 8.3 });
                g += rect(x0, y0, sq, sq, '#FFFFFF', C.ink, 2);
                for (let k = 1; k < a + b; k++) g += line(x0 + k * S, y0, x0 + k * S, y0 + sq, C.faint, 0.8, null) + line(x0, y0 + k * S, x0 + sq, y0 + k * S, C.faint, 0.8, null);
                // the regions, in order: a², b², then (the fix) the two a × b rectangles
                const regs = [
                    { x: x0, y: y0, w: aw, h: aw, top: 'a', left: 'a', t0: 1.4, fill: ['#BFDBFE', A], lab: `${a}²` },
                    { x: x0 + aw, y: y0 + aw, w: sq - aw, h: sq - aw, top: 'b', left: 'b', t0: 2.9, fill: ['#FDE7B0', B], lab: `${b}²` },
                    { x: x0 + aw, y: y0, w: sq - aw, h: aw, top: 'b', left: 'a', t0: 5.2, fill: ['#EDE9FE', P], lab: String(a * b) },
                    { x: x0, y: y0 + aw, w: aw, h: sq - aw, top: 'a', left: 'b', t0: 6.6, fill: ['#EDE9FE', P], lab: String(a * b) }
                ];
                const M = F.math4.MEET, cur = regs.find(r0 => t >= r0.t0 && t < r0.t0 + M + 0.1);
                // the side pieces: a (blue) and b (orange) along the top and down the left; the current region's pieces glow
                const so = ph(t, 0.8, 1.3), lit = (side, which) => !!cur && cur[side] === which;
                const piece = (x, y, w, h, col, on) => rect(x, y, w, h, on ? col[1] : col[0], col[1], on ? 2.6 : 1.4, ' rx="3"');
                let sd = piece(x0, y0 - 20, aw, 14, ['#BFDBFE', A], lit('top', 'a')) + piece(x0 + aw, y0 - 20, sq - aw, 14, ['#FDE7B0', B], lit('top', 'b'))
                    + piece(x0 - 20, y0, 14, aw, ['#BFDBFE', A], lit('left', 'a')) + piece(x0 - 20, y0 + aw, 14, sq - aw, ['#FDE7B0', B], lit('left', 'b'));
                sd += tx(x0 + aw / 2, y0 - 26, String(a), { size: 17, anchor: 'middle', weight: 700, color: A }) + tx(x0 + aw + (sq - aw) / 2, y0 - 26, String(b), { size: 17, anchor: 'middle', weight: 700, color: B });
                sd += tx(x0 - 26, y0 + aw / 2 + 6, String(a), { size: 17, anchor: 'end', weight: 700, color: A }) + tx(x0 - 26, y0 + aw + (sq - aw) / 2 + 6, String(b), { size: 17, anchor: 'end', weight: 700, color: B });
                sd += tx(x0 + sq / 2, y0 - 46, `${a} + ${b}`, { size: 18, anchor: 'middle', weight: 700 }) + tx(x0 - 46, y0 + sq / 2 + 6, `${a} + ${b}`, { size: 18, anchor: 'end', weight: 700 });
                g += `<g${op2(so)}>${sd}</g>`;
                let mt = '';
                regs.forEach(r0 => {
                    const o = ph(t, r0.t0, r0.t0 + 0.5);
                    if (o > 0) g += rect(r0.x, r0.y, r0.w, r0.h, r0.fill[0], r0.fill[1], 2, op2(o));
                    // the region's top piece and left piece fly in, meet as "top × left" and become its value
                    const tv = r0.top === 'a' ? a : b, lv = r0.left === 'a' ? a : b, cx = r0.x + r0.w / 2, cy = r0.y + r0.h / 2;
                    mt += F.math4.meet(t, r0.t0 + 0.2, [cx, y0 - 26], [x0 - 26, cy], [cx, cy], String(tv), String(lv), tv === a && r0.top === 'a' ? A : B, r0.left === 'a' ? A : B, r0.lab, r0.fill[1], Math.max(14, Math.min(22, r0.h * 0.5, r0.w / 3.4)));
                });
                // after a² and b², two pieces are still empty: what the slip leaves out
                const hole = ph(t, 4.3, 4.7) * (1 - ph(t, 5.2, 5.5));
                [regs[2], regs[3]].forEach(r0 => { if (hole > 0) g += rect(r0.x + 3, r0.y + 3, r0.w - 6, r0.h - 6, 'none', BAD, 2.6, ` stroke-dasharray="6 4"${op2(hole)}`) + tx(r0.x + r0.w / 2, r0.y + r0.h / 2 + 6, 'missing', { size: 15, anchor: 'middle', weight: 700, color: BAD, opacity: hole }); });
                g += mt;
                if (hole > 0) g += tx(W / 2, y0 + sq + 34, `${(a + b) ** 2} small squares, not ${a * a + b * b}`, { size: 20, anchor: 'middle', weight: 700, color: BAD, opacity: hole });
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

    /* ================================================================ prime_proof */
    // proofs with prime chips: a number is the bag of its primes. Squaring copies the bag; a shared prime is a chip in
    // two bags at once
    const { chip, chipW, pcol, PAIR } = F.math2.kit;
    const primesOf = F.math2.primesOf, isPrime = F.math2.isPrime;
    const PP_END = { square_divides: 5.2, sqrt_irrational: 7.6 };
    F.register('prime_proof', {
        title: 'Proofs with prime chips: a prime that divides a² divides a; why √n is irrational',
        use_when: 'Class 10 Real Numbers (Theorem 1.2 and the irrationality proofs). square_divides (a, p): the primes of a '
            + 'are chips; a² is two copies of them, so a prime p of a² is one of the chips of a itself, and a prime that is not in a '
            + 'finds no match in a². sqrt_irrational (n prime): a and b are bags of primes with nothing in common; squaring '
            + 'and the theorem push n into the bag of a, then into the bag of b, and the "nothing in common" wall breaks.',
        subjects: ['Maths'],
        params: {
            show: { type: 'string', enum: ['square_divides', 'sqrt_irrational'], required: true, desc: 'which proof' },
            a: { type: 'number', min: 2, max: 999, desc: 'square_divides: the number a' },
            p: { type: 'number', min: 2, max: 97, desc: 'square_divides: a prime that divides a' },
            n: { type: 'number', min: 2, max: 13, desc: 'sqrt_irrational: the prime under the root' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'chips, bags, working',
        example: { show: 'sqrt_irrational', n: 2 },
        validate(q) {
            const e = checkParams(this.params, q);
            if (e.length) return e;
            if (q.show === 'square_divides') {
                if (!Number.isInteger(q.a) || q.p == null || !Number.isInteger(q.p)) return ['square_divides needs whole numbers a and p'];
                if (!isPrime(q.p) || q.a % q.p) e.push('p must be a prime that divides a');
                if (primesOf(q.a).length > 8) e.push('a has too many prime factors to draw (at most 8)');
            } else if (q.n == null || !isPrime(q.n)) e.push('sqrt_irrational needs a prime n');
            return e;
        },
        animate: { param: 'at', end: q => (q.at == null ? 0 : PP_END[q.show]), label: 't', scroll: true },
        compute(q) {
            if (q.show === 'square_divides') return { primes_of_a: primesOf(q.a), primes_of_a2: primesOf(q.a * q.a), p_divides_a: q.a % q.p === 0 };
            return { n: q.n, irrational: true };
        },
        render(q, id, label) {
            const W = 640, live = q.at != null, t = live ? q.at : PP_END[q.show];
            let g = '', H;
            if (q.show === 'square_divides') {
                // a's chips; two copies make a²; p in a² points back to a's own p; a prime not in a has nowhere to land
                const a = q.a, pr = q.p, ps = primesOf(a), gap = 8, r = Math.max(9, Math.min(16, (W - 190) / (2 * ps.length) / 2.5));
                const ws = ps.map(x => chipW(x, r)), rowW = ws.reduce((s2, w) => s2 + w + gap, -gap);
                const xsAt = x0 => { const out = []; ws.reduce((x, w) => { out.push(x + w / 2); return x + w + gap; }, x0); return out; };
                const YA = 92, Y2 = 230, xa = xsAt(W / 2 - rowW / 2), copyGap = 40, mid2 = W / 2 + 60, x2L = xsAt(mid2 - rowW - copyGap / 2), x2R = xsAt(mid2 + copyGap / 2);
                H = 400;
                g += tx(40, YA + 7, `a = ${a}`, { size: 22, weight: 700, color: A });
                ps.forEach((x, i) => { g += chip(xa[i], YA, x, 1, r, x === pr ? Math.sin(clamp((t - 2.2) / 1.0, 0, 1) * Math.PI) : 0); });
                const cp = ph(t, 0.6, 1.6);
                g += tx(40, Y2 - 36, `a² = ${a} × ${a} = ${a * a}`, { size: 22, weight: 700, color: A, opacity: cp });
                [x2L, x2R].forEach(xs => ps.forEach((x, i) => { g += chip(lerp(xa[i], xs[i], cp), lerp(YA, Y2, cp), x, cp > 0 ? 1 : 0, r, x === pr ? Math.sin(clamp((t - 2.0) / 1.0, 0, 1) * Math.PI) : 0); }));
                if (cp > 0.9) g += tx(mid2, Y2 + 7, '×', { size: 22, anchor: 'middle', weight: 700, opacity: ph(t, 1.4, 1.7) });
                // p in a² → back to the same chip of a
                const back = ph(t, 2.2, 2.8) * (1 - ph(t, 3.4, 3.7));
                if (back > 0) { const i = ps.indexOf(pr); [x2L, x2R].forEach(xs => { g += line(xs[i], Y2 - r - 4, xa[i], YA + r + 4, PAIR, 2.4, '5 4').replace('/>', `${op2(back)}/>`); }); }
                // a prime that is not in a: it looks for a match in a² and finds none
                const other = [2, 3, 5, 7, 11, 13, 17, 19].find(x => a % x !== 0);
                const lo = ph(t, 3.6, 4.0);
                if (lo > 0) g += chip(W / 2, Y2 + 70, other, lo, r) + mark(W / 2 + chipW(other, r) / 2 + 22, Y2 + 70, false, ph(t, 4.0, 4.3));
                g += spans(20, H - 44, [[`${pr}`, pcol(pr)], [` divides ${a * a}  →  `, C.ink], [`${pr}`, pcol(pr)], [` divides ${a}`, C.ink]], { size: 21, weight: 700, op: ph(t, 2.6, 3.0) });
                g += spans(20, H - 14, [[`${other}`, pcol(other)], [` does not divide ${a}  →  ${other} does not divide ${a * a}`, C.ink]], { size: 21, weight: 700, op: ph(t, 4.2, 4.6) });
                return svgWrap(id, W, H, g, label || `a prime that divides ${a}² divides ${a}`);
            }
            // √n: two bags of primes with a wall between; n is pushed into both
            const n = q.n, NC = P;
            H = 560;
            const bagA = [50, 92, 250, 120], bagB = [340, 92, 250, 120], wall = ph(t, 0.4, 0.9);
            const bag = ([x, y, w, h], col, lbl, o) => `<g${op2(o)}>${rect(x, y, w, h, '#FFFFFF', col, 2.4, ' rx="22"')}${tx(x + w / 2, y - 10, lbl, { size: 18, anchor: 'middle', weight: 700, color: col })}</g>`;
            g += bag(bagA, A, 'primes of a', wall) + bag(bagB, B, 'primes of b', wall);
            // unknown primes in each bag
            [bagA, bagB].forEach(([x, y]) => { [0, 1, 2].forEach(k => { g += `<g${op2(wall * 0.8)}><circle cx="${x + 46 + k * 52}" cy="${y + 78}" r="15" style="fill:#F3F4F6;stroke:#9CA3AF" stroke-width="2"/>${tx(x + 46 + k * 52, y + 84, '?', { size: 16, anchor: 'middle', weight: 700, color: '#6B7280' })}</g>`; }); });
            // the wall: a and b share no prime (lowest terms); it breaks at the end
            const broken = ph(t, 5.8, 6.2), wcol = broken > 0 ? BAD : C.pencil;
            g += line(W / 2, 84, W / 2, 222, wcol, 3 + broken * 2, '7 5').replace('/>', `${op2(wall)}/>`) + tx(W / 2, 244, 'nothing in common', { size: 14, anchor: 'middle', weight: 700, color: wcol, opacity: wall });
            // n arrives in the bag of a, then in the bag of b
            const inA = ph(t, 2.6, 3.2), inB = ph(t, 4.8, 5.4), from = [W / 2, 300];
            const nChip = (to, u, ring) => (u > 0 ? chip(lerp(from[0], to[0], u), lerp(from[1], to[1], u), n, 1, 16, ring) : '');
            g += nChip([bagA[0] + bagA[2] - 34, bagA[1] + 34], inA, broken + Math.sin(clamp((t - 3.0) / 0.8, 0, 1) * Math.PI));
            g += nChip([bagB[0] + 34, bagB[1] + 34], inB, broken + Math.sin(clamp((t - 5.2) / 0.8, 0, 1) * Math.PI));
            if (broken > 0) g += mark(W / 2, 64, false, broken);
            // the working, line by line
            const L = [
                [0.3, [['Suppose ', C.ink], [`√${n}`, NC], [' = ', C.ink], ['a', A], ['/', C.ink], ['b', B], [', with ', C.ink], ['a', A], [' and ', C.ink], ['b', B], [' sharing no prime.', C.ink]]],
                [1.4, [['Square: ', C.ink], [`${n}`, NC], [' × ', C.ink], ['b²', B], [' = ', C.ink], ['a²', A], [', so ', C.ink], [`${n}`, NC], [' divides ', C.ink], ['a²', A], ['.', C.ink]]],
                [2.4, [[`${n}`, NC], [' divides ', C.ink], ['a²', A], ['  →  ', C.ink], [`${n}`, NC], [' divides ', C.ink], ['a', A], ['  (Theorem 1.2)', C.pencil]]],
                [3.6, [['Write ', C.ink], ['a', A], [` = ${n} × c: `, C.ink], [`${n}`, NC], [' × ', C.ink], ['b²', B], [` = ${n * n} × c², so `, C.ink], ['b²', B], [` = ${n} × c².`, C.ink]]],
                [4.6, [['So ', C.ink], [`${n}`, NC], [' divides ', C.ink], ['b²', B], ['  →  ', C.ink], [`${n}`, NC], [' divides ', C.ink], ['b', B], ['.', C.ink]]],
                [5.8, [[`${n}`, NC], [' is a prime of both ', BAD], ['a', A], [' and ', BAD], ['b', B], [': impossible.', BAD]]],
                [6.6, [['So ', C.ink], [`√${n}`, NC], [' is irrational.', GOOD]]]
            ];
            L.forEach(([t0, parts], i) => { const o = ph(t, t0, t0 + 0.4); if (o > 0) g += spans(24, 296 + i * 36, parts, { size: 19, weight: 700, op: o * (i === L.length - 1 || t < (L[i + 1] || [99])[0] + 0.4 ? 1 : 0.78) }); });
            return svgWrap(id, W, H, g, label || `why √${n} is irrational`);
        }
    });

    /* ---- worked_steps: a worked example played step by step, like the solution page. The question sits on top and the
       steps appear in turn. A step may carry pictures (one spec or a list: {eq, solve, strategy, mixed, blocked} |
       {longdiv: [a, b], places} | {tool, params}), each with optional in / out:
         in    a number written in the question (or else in the step): a copy of it flies into the picture
         out   maths written in the step (its exact $…$ source, e.g. "2^5\\times3"): when the picture has worked it out,
               a copy flies from the picture into that place in the step, which shows it only once it lands
       so every number in the picture is seen coming from the written working and every answer going back to it.
       Words may hold $…$ maths. */
    const EQ = () => root.QXEqMotion || (inNode ? require('../shared/eqmotion.js') : null);
    const LD = () => root.QXLongDiv || (inNode ? require('../shared/longdiv.js') : null);
    // seconds: a words-only step, words before the pictures, a copy flying, an equation move, a long-division step
    const WS = { say: 1.4, lead: 0.6, fly: 0.9, eq: 1.6, ld: 1.4 };
    const escH = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    // a picture's in / out may be written as maths ($2^5\\times3$) like the notes' other maths: the dollars are dropped
    const bare = v => (v == null ? v : String(v).replace(/^\$+|\$+$/g, ''));
    const asList = m => (m == null ? [] : (Array.isArray(m) ? m : [m]).map(x => (x && typeof x === 'object' ? Object.assign({}, x, { in: bare(x.in), out: bare(x.out) }) : x)));
    // where sub first occurs in a maths source; a whole number never matches inside a longer one (96 is not in 1960)
    function findTex(src, sub) {
        const whole = /^\d+$/.test(sub);
        let at = src.indexOf(sub);
        while (at >= 0 && whole && (/\d/.test(src[at - 1] || '') || /\d/.test(src[at + sub.length] || ''))) at = src.indexOf(sub, at + 1);
        return at;
    }
    const hasTok = (text, tok) => findTex(String(text), String(tok)) >= 0;
    const texCache = new Map();
    // words with $…$ maths: KaTeX when the page has it, the source as plain text otherwise (the node checks). marks:
    // [[text, classes]]: the first occurrence of each is wrapped (\htmlClass in maths, a span in words)
    function wsText(s, marks = []) {
        const K = root.katex, key = `${s}\u0000${JSON.stringify(marks)}`;
        if (K && texCache.has(key)) return texCache.get(key);
        const left = marks.slice();
        const out = String(s).split(/(\$\$[^$]+\$\$|\$[^$]+\$)/).map(part => {
            const m = /^\$\$([^$]+)\$\$$/.exec(part) || /^\$([^$]+)\$$/.exec(part);
            if (!m) {
                let h = escH(part).replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
                left.forEach((mk, i) => {
                    if (!mk) return;
                    const re = new RegExp(`(^|[^\\d.])(${reEsc(escH(mk[0]))})(?![\\d.])`);
                    if (re.test(h)) { h = h.replace(re, `$1<span class="${mk[1]}">$2</span>`); left[i] = null; }
                });
                return h;
            }
            let src = m[1];
            left.forEach((mk, i) => {
                if (!mk) return;
                const at = findTex(src, mk[0]);
                if (at >= 0) { src = `${src.slice(0, at)}\\htmlClass{${mk[1]}}{${mk[0]}}${src.slice(at + mk[0].length)}`; left[i] = null; }
            });
            if (!K) return `<span class="ws-tex">${escH(src)}</span>`;
            try { return K.renderToString(src, { throwOnError: false, displayMode: part.startsWith('$$'), trust: c => c.command === '\\htmlClass', strict: false }); } catch (e) { return escH(m[1]); }
        }).join('');
        if (K) texCache.set(key, out);
        return out;
    }
    // one picture: how many seconds it plays and how to draw it at u (0 → 1)
    function wsPicture(spec, id) {
        if (spec.eq) {
            const E = EQ(), P = E.plan(spec.eq, { solve: spec.solve, strategy: spec.strategy, blocked: spec.blocked, mixed: spec.mixed }), n = Math.max(1, P.moves.length);
            return { sec: n * WS.eq, draw: u => E.svg(P, u * n) };
        }
        if (spec.longdiv) {
            const L = LD(), P = L.plan(spec.longdiv[0], spec.longdiv[1], { places: spec.places }), n = Math.max(1, P.units.length);
            return { sec: n * WS.ld, draw: u => L.svg(P, u * n) };
        }
        const fam = F.families[spec.tool], a = fam.animate, params = Object.assign({}, spec.params || {});
        let end = 0;
        try { end = a ? +a.end(Object.assign({}, params, { [a.param || 'at']: 0 })) || 0 : 0; } catch (e) { end = 0; }
        return { sec: Math.max(end, WS.say), draw: u => F.render(spec.tool, end > 0 ? Object.assign({}, params, { [a.param || 'at']: u * end }) : params, { id }) };
    }
    // the timeline: per step its words, then per picture: copy in, work, copy out
    function wsPlan(q, id) {
        let t = 0;
        const steps = (q.steps || []).map((s, k) => {
            const t0 = t, list = asList(s.maths), pics = [];
            t += list.length ? WS.lead : WS.say;
            list.forEach((spec, j) => {
                const p = { spec, k, j, pic: wsPicture(spec, `${id}-p${k}-${j}`), tIn: t, inQ: spec.in != null && q.problem != null && hasTok(q.problem, spec.in) };
                t += spec.in != null ? WS.fly : 0;
                p.tPlay = t;
                t += p.pic.sec;
                p.tOut = t;
                t += spec.out != null ? WS.fly : 0;
                p.tEnd = t;
                pics.push(p);
            });
            return { say: s.say, pics, t0, t1: t };
        });
        return { steps, pics: steps.flatMap(s => s.pics), end: t + 0.4 };
    }
    function wsMathsProblems(spec, i, say, problem) {
        const at = `step ${i + 1}`;
        if (spec == null || typeof spec !== 'object') return [`${at}: each picture must be an object`];
        const e = [];
        if (spec.in != null && !hasTok(problem || '', spec.in) && !hasTok(say, spec.in)) e.push(`${at}: in "${spec.in}" is written neither in the question nor in the step`);
        if (spec.out != null && (typeof spec.out !== 'string' || !say.includes(spec.out))) e.push(`${at}: out "${spec.out}" must be written exactly so in the step's words`);
        try {
            if (spec.eq) { if (typeof spec.eq !== 'string') return [`${at}: eq must be text`]; EQ().plan(spec.eq, { solve: spec.solve, strategy: spec.strategy, blocked: spec.blocked, mixed: spec.mixed }); return e; }
            if (spec.longdiv) return Array.isArray(spec.longdiv) && spec.longdiv.length === 2 && spec.longdiv.every(v => Number.isInteger(v) && v > 0) ? e : [`${at}: longdiv must be [a, b], two whole numbers`];
            if (spec.tool) {
                if (spec.tool === 'worked_steps') return [`${at}: a step cannot hold another worked_steps`];
                if (!F.families[spec.tool]) return [`${at}: no figure tool called "${spec.tool}"`];
                return e.concat(F.validate(spec.tool, spec.params || {}).map(x => `${at}: ${x}`));
            }
        } catch (x) { return [`${at}: ${x.message}`]; }
        return [`${at}: a picture needs eq, longdiv or tool`];
    }
    F.register('worked_steps', {
        title: 'A worked example played step by step: numbers copied from the question into a moving maths picture and the answers copied back',
        use_when: 'Any maths worked example or exercise solution: the question stays on top, the steps appear one at a time as the '
            + 'reader scrolls (or plays), and a step can carry pictures: an equation whose terms move across "=" ({eq, solve}), '
            + 'a long division ({longdiv: [a, b]}) or any maths figure tool ({tool, params}, e.g. factor_tree, hcf_lcm, '
            + 'prime_proof). With in/out the number flies from the question into the picture and the answer flies back into '
            + 'the step. In notes, an example block uses it through "play": one entry per step, null or a picture or a list.',
        subjects: ['Maths'],
        params: {
            problem: { type: 'string', desc: 'the question, shown on top (numbers fly from here)' },
            steps: { type: 'array', required: true, desc: 'list of {say: "words, may hold $…$ maths", maths?: picture or list of pictures; a picture is {eq, solve, …} | {longdiv: [a, b], places} | {tool, params}, each with optional in (a number in the question or the step) and out (maths written exactly so in say)}' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'question, steps, picture',
        example: { problem: 'Find the HCF of 6 and 20.', steps: [{ say: '$6=2\\times3$ and $20=2^2\\times5$.', maths: [{ tool: 'factor_tree', params: { n: 6 }, in: '6', out: '2\\times3' }, { tool: 'factor_tree', params: { n: 20 }, in: '20', out: '2^2\\times5' }] }, { say: 'The common prime 2 gives $\\operatorname{HCF}=2$.' }] },
        validate(q) {
            const e = checkParams(this.params, q);
            if (e.length) return e;
            if (!q.steps.length) return ['steps needs at least one step'];
            if (q.steps.length > 12) e.push('at most 12 steps');
            q.steps.forEach((s, i) => {
                if (!s || typeof s.say !== 'string' || !s.say.trim()) e.push(`step ${i + 1} needs words (say)`);
                else if (s.maths != null && (typeof s.maths !== 'object')) e.push(`step ${i + 1}: maths must be a picture or a list of pictures`);
                else asList(s.maths).forEach(spec => e.push(...wsMathsProblems(spec, i, s.say, q.problem)));
            });
            return e;
        },
        animate: { param: 'at', end: q => (q.at == null ? 0 : wsPlan(q, 'ws').end), label: 't', scroll: true },
        compute(q) { return { steps: q.steps.length, pictures: q.steps.reduce((n, s) => n + asList(s.maths).length, 0) }; },
        render(q, id, label) {
            const P = wsPlan(q, id), still = q.at == null, t = still ? P.end : q.at;
            // the picture on show: the latest one whose turn has come
            let pk = null;
            P.pics.forEach(p => { if (t >= p.tIn) pk = p; });
            // a number being copied in is lit where it is written; an answer is hidden until its copy lands, then lit
            const srcCls = p => `ws-src ws-s${p.k}-${p.j}${!still && t >= p.tIn && t < p.tPlay + 0.4 ? ' ws-on' : ''}`;
            const dstCls = p => `ws-dst ws-d${p.k}-${p.j}${!still && t < p.tOut + WS.fly * 0.85 ? ' ws-wait' : !still && t < p.tEnd + 1.2 ? ' ws-on' : ''}`;
            const qMarks = P.pics.filter(p => p.inQ).map(p => [String(p.spec.in), srcCls(p)]);
            const cur = P.steps.reduce((n, s, k) => (t >= s.t0 ? k : n), 0);
            const items = P.steps.map((s, k) => {
                // a step not reached yet takes no room; a finished step more than one behind the current one shrinks to one line
                const state = t >= s.t1 ? (k < cur - 1 && t < P.end - 0.4 ? 'done ws-old' : 'done') : t >= s.t0 ? 'now' : 'later', o = clamp((t - s.t0) / 0.4, 0, 1);
                const marks = [];
                s.pics.forEach(p => { if (p.spec.in != null && !p.inQ) marks.push([String(p.spec.in), srcCls(p)]); if (p.spec.out != null) marks.push([p.spec.out, dstCls(p)]); });
                return `<li class="ws-${state}"${state === 'later' ? '' : ` style="opacity:${(state === 'done' ? 0.62 : 0.25 + 0.75 * o).toFixed(2)}"`}>${wsText(s.say, marks)}</li>`;
            }).join('');
            let pic = '', fly = '';
            if (P.pics.length) {
                const u = pk ? clamp((t - pk.tPlay) / pk.pic.sec, 0, 1) : 0;
                pic = `<div class="ws-pic">${pk ? pk.pic.draw(u) : ''}</div>`;
                // the copy in flight: from where the number is written to the top of the picture, or from the bottom of
                // the picture (where the tools write their result) to its place in the step; the page places it (afterPaint)
                if (pk && !still && pk.spec.in != null && t < pk.tPlay) fly = [`.ws-s${pk.k}-${pk.j}`, 'pic-top', (t - pk.tIn) / WS.fly, pk.spec.in];
                else if (pk && !still && pk.spec.out != null && t >= pk.tOut && t < pk.tEnd) fly = ['pic-bottom', `.ws-d${pk.k}-${pk.j}`, (t - pk.tOut) / WS.fly, pk.spec.out];
                // the answer's last number helps find the line of the picture that wrote it
                if (fly) fly = `<span class="ws-fly" data-from="${escH(fly[0])}" data-to="${escH(fly[1])}" data-u="${clamp(fly[2], 0, 1).toFixed(3)}" data-hint="${escH((/(\d+)(?!.*\d)/.exec(fly[3]) || [])[1] || '')}">${wsText(`$${fly[3]}$`)}</span>`;
            }
            const head = q.problem ? `<p class="ws-q">${wsText(q.problem, qMarks)}</p>` : '';
            return `<div data-fig="${escH(id)}" class="fig-steps" role="group" aria-label="${escH(label)}">${head}<div class="ws-body"><ol class="ws-list">${items}</ol></div>${pic}${fly}</div>`;
        },
        // the copy in flight is placed between the two spots on the page, eased, and swells a little on the way
        afterPaint(el) {
            const fly = el.querySelector('.ws-fly'), box = el.querySelector('.fig-steps');
            if (!fly || !box) return;
            const pic = box.querySelector('.ws-pic'), B = box.getBoundingClientRect();
            const spot = sel => {
                if (sel === 'pic-top' || sel === 'pic-bottom') {
                    if (!pic) return null;
                    const r = pic.getBoundingClientRect(), d = Math.min(36, r.height * 0.12);
                    if (sel === 'pic-bottom') {
                        // the lowest written line with "=" (and the answer's last number, when one has it): the result
                        const lines = [...pic.querySelectorAll('text')].filter(x => x.textContent.includes('=')), hint = fly.dataset.hint;
                        const pick = (hint && lines.filter(x => x.textContent.includes(hint)).length ? lines.filter(x => x.textContent.includes(hint)) : lines)
                            .map(x => x.getBoundingClientRect()).filter(q => q.width > 0).sort((m, n) => n.bottom - m.bottom)[0];
                        if (pick) return [pick.left + pick.width / 2, pick.top + pick.height / 2];
                    }
                    return [r.left + r.width / 2, sel === 'pic-top' ? r.top + d : r.bottom - d];
                }
                const e = box.querySelector(sel);
                if (!e) return null;
                const r = e.getBoundingClientRect();
                return [r.left + r.width / 2, r.top + r.height / 2];
            };
            const a = spot(fly.dataset.from), b = spot(fly.dataset.to), u = +fly.dataset.u;
            if (!a || !b) { fly.style.display = 'none'; return; }
            const e = u < 0.5 ? 2 * u * u : 1 - Math.pow(2 - 2 * u, 2) / 2;
            fly.style.left = `${a[0] + (b[0] - a[0]) * e - B.left}px`;
            fly.style.top = `${a[1] + (b[1] - a[1]) * e - B.top}px`;
            fly.style.transform = `translate(-50%, -50%) scale(${(1 + 0.3 * Math.sin(Math.PI * u)).toFixed(3)})`;
        }
    });

    F.math5 = { CASES };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
