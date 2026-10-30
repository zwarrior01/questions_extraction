/* Long division that keeps going past the decimal point, driven by a progress number (scroll on the solution page,
   Play in notes), the same way as eqmotion.js.

   Nothing is said about recurring decimals: it is seen. After the point every remainder gets its own colour and drops
   into a trail of chips at the top; the quotient digit it makes wears the same colour. When a remainder comes back,
   its two chips light up, an arrow loops back to the first one, the coloured digits that follow are seen to be the
   same again, and the bar is drawn over them while ghost copies trail away. A remainder of 0 turns green and the
   division stops.

   QXLongDiv.plan(a, b, {places: 8}) → {a, b, intQ, dec: [digits], cycle: {start, len} | null, steps, units}
   QXLongDiv.svg(plan, progress, opts) → svg string; progress runs 0 … plan.units.length
   QXLongDiv.recurring(n, d) → {int, pre, rep}: 7/3 → {int: '2', pre: '', rep: '3'}; 3/8 → {int: '0', pre: '375', rep: ''}
   Runs in the browser and in Node. */
(function (root) {
    'use strict';
    const C = { ink: '#22357A', pencil: '#6B6F7A', faint: '#B9C0CF', paper: '#FFF8DC', zero: '#0E7490', move: '#B7791F',
        stop: '#1F8A4C', hi: '#FDE7B0' };
    // remainder colours (no place-value meaning in this tool)
    const HUE = ['#C2402F', '#2F5BB7', '#1F8A4C', '#B7791F', '#7C3AED', '#0E7490', '#BE185D', '#4D7C0F', '#9A3412', '#475569'];
    const hue = r => HUE[(r - 1) % HUE.length];
    const FONT = "'STIX Two Text', 'Cambria Math', 'Times New Roman', serif";
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const lerp = (a, b, u) => a + (b - a) * u;
    const ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
    const ph = (u, a, b) => ease((u - a) / (b - a));
    const n1 = v => Math.round(v * 10) / 10;
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

    function recurring(n, d) {
        const int = Math.floor(n / d);
        let r = n % d, digits = '';
        const seen = new Map();
        while (r && !seen.has(r)) { seen.set(r, digits.length); r *= 10; digits += Math.floor(r / d); r %= d; }
        if (!r) return { int: String(int), pre: digits, rep: '' };
        const k = seen.get(r);
        return { int: String(int), pre: digits.slice(0, k), rep: digits.slice(k) };
    }

    /* ---------------------------------------------------------------- the working */
    function plan(a, b, opts = {}) {
        a = Math.round(a); b = Math.round(b);
        if (!(a >= 0 && b >= 1)) throw new Error('long division needs a ≥ 0 and b ≥ 1');
        const places = opts.places || 8, D = String(a).split('').map(Number), nInt = D.length, steps = [];
        let rem = 0, started = false, intQ = '';
        D.forEach((d, i) => {
            const cur = rem * 10 + d, q = Math.floor(cur / b);
            if (q > 0) started = true;
            if (started) { intQ += q; steps.push({ col: i, cur, q, sub: q * b, rem: cur - q * b, prev: rem, digit: d, dec: false }); }
            rem = cur - q * b;
        });
        const r0 = rem, dec = [], seen = new Map();
        let cycle = null;
        while (rem && dec.length < places) {
            seen.set(rem, dec.length);
            const cur = rem * 10, q = Math.floor(cur / b);
            steps.push({ col: nInt + 1 + dec.length, cur, q, sub: q * b, rem: cur - q * b, prev: rem, digit: 0, dec: true, j: dec.length });
            dec.push(q);
            rem = cur - q * b;
            if (rem && seen.has(rem)) { cycle = { start: seen.get(rem), len: dec.length - seen.get(rem) }; break; }
        }
        steps.forEach((s, k) => { s.k = k; s.first = k === 0; });
        const units = steps.filter(s => !s.dec).map(s => ({ kind: 'step', s }));
        if (dec.length) units.push({ kind: 'point' });
        steps.filter(s => s.dec).forEach(s => units.push({ kind: 'step', s }));
        units.push({ kind: cycle ? 'repeat' : rem ? 'more' : 'stop' });
        return { a, b, nInt, intQ: intQ || '0', r0, dec, cycle, steps, units, rem };
    }

    /* ---------------------------------------------------------------- drawing */
    const text = (x, y, s, o = {}) => (o.op != null && o.op <= 0.01 ? '' : `<text x="${n1(x)}" y="${n1(y)}" font-size="${n1(o.size || 28)}"${o.anchor ? ` text-anchor="${o.anchor}"` : ' text-anchor="middle"'}${o.weight ? ` font-weight="${o.weight}"` : ''}${o.italic ? ' font-style="italic"' : ''} style="fill:${o.color || C.ink}"${o.op != null && o.op < 1 ? ` opacity="${n1(o.op * 100) / 100}"` : ''}>${esc(s)}</text>`);
    const ln = (x1, y1, x2, y2, col, w = 2, op = 1, dash) => (op <= 0.01 ? '' : `<line x1="${n1(x1)}" y1="${n1(y1)}" x2="${n1(x2)}" y2="${n1(y2)}" style="stroke:${col}" stroke-width="${w}" stroke-linecap="round"${dash ? ` stroke-dasharray="${dash}"` : ''}${op < 1 ? ` opacity="${n1(op * 100) / 100}"` : ''}/>`);
    const box = (x, y, w, h, fill, stroke, op = 1, sw = 1.5) => (op <= 0.01 ? '' : `<rect x="${n1(x)}" y="${n1(y)}" width="${n1(w)}" height="${n1(h)}" rx="${n1(Math.min(w, h) * 0.3)}" style="fill:${fill};stroke:${stroke || 'none'}" stroke-width="${sw}"${op < 1 ? ` opacity="${n1(op * 100) / 100}"` : ''}/>`);

    function svg(P, progress, opts = {}) {
        const W = opts.width || 640, H = opts.height || Math.min(560, 258 + 32 * Math.min(2 * P.steps.length, 9) + 76), n = P.units.length, p = clamp(progress, 0, n);
        const ui = Math.min(Math.floor(p), n - 1), u = p >= n ? 1 : ease(clamp((p - ui - 0.12) / 0.76, 0, 1));
        const done = k => k < ui || p >= n, at = k => (k < ui || p >= n ? 1 : k === ui ? u : 0);
        const unitOf = s => P.units.findIndex(x => x.s === s), pointU = P.units.findIndex(x => x.kind === 'point');

        // columns: the digits of a, the point (narrow), then one column per zero brought down
        const nDec = P.dec.length, cols = P.nInt + (nDec ? 1 + nDec : 0), bw = String(P.b).length;
        const dw = Math.min(32, (W - 150 - bw * 18) / Math.max(cols, 4)), pw = dw * 0.45, size = dw * 0.9;
        const x0 = 40 + bw * size * 0.55 + 28;
        const cx = c => (c < P.nInt ? x0 + c * dw + dw / 2 : c === P.nInt ? x0 + P.nInt * dw + pw / 2 : x0 + P.nInt * dw + pw + (c - P.nInt - 1) * dw + dw / 2);
        const colsEnding = (c, len) => { const out = []; for (let x = c; out.length < len; x--) if (x !== P.nInt || !nDec) out.unshift(x); return out; };
        const right = cx(Math.max(cols - 1, P.nInt - 1)) + dw / 2;
        const qY = 162, dY = 214, RY = 258, RH = 32, bottom = H - 70;
        const rowY = r => RY + r * RH;

        let g = `<rect width="${W}" height="${H}" style="fill:${C.paper}"/>`;
        g += text(24, 30, `${P.a} ÷ ${P.b}`, { size: 22, anchor: 'start', weight: 700 });

        // pan: the newest row stays in view; rows that scroll above the dividend fade out
        const rowsUpTo = P.steps.reduce((m, s) => { const uk = unitOf(s), f = at(uk); return f > 0 ? Math.max(m, 2 * s.k + (f > 0.55 ? 1 : 0)) : m; }, 0);
        const pan = Math.max(0, rowY(rowsUpTo) - bottom);
        const rowOp = y => clamp((y - (dY + RH * 0.75)) / (RH * 0.35), 0, 1);

        // the division sign and the dividend; zeros appear as they are brought down
        g += text(x0 - 26, dY, String(P.b), { size, anchor: 'end', weight: 700 });
        g += `<path d="M${n1(x0 - 14)},${n1(dY + 10)} q${n1(size * 0.36)},${n1(-size * 0.8)} 0,${n1(-size * 1.6)} H${n1(right + 8)}" style="fill:none;stroke:${C.ink}" stroke-width="2"/>`;
        String(P.a).split('').forEach((d, i) => { g += text(cx(i), dY, d, { size, weight: 700 }); });
        if (nDec) {
            const pt = at(pointU);
            g += text(cx(P.nInt), dY + (1 - pt) * -30, '.', { size, weight: 700, color: C.zero, op: pt });
            P.steps.filter(s => s.dec).forEach(s => { const f = clamp(at(unitOf(s)) / 0.3, 0, 1); g += text(cx(s.col) + (1 - f) * 18, dY, '0', { size, weight: 700, color: C.zero, op: f }); });
        }

        // the quotient on top
        const qDigit = (c, d, col, op, sc = 1) => text(cx(c), qY - (sc - 1) * 10, String(d), { size: size * sc, weight: 700, color: col, op });
        const firstInt = P.steps.find(s => !s.dec);
        if (!firstInt && nDec) g += qDigit(P.nInt - 1, 0, C.ink, at(pointU));
        if (nDec) g += text(cx(P.nInt), qY, '.', { size, weight: 700, color: C.zero, op: at(pointU) });
        P.steps.forEach(s => {
            const f = at(unitOf(s)), show = ph(f, 0.3, 0.5);
            if (show <= 0) return;
            g += qDigit(s.col, s.q, s.dec ? hue(s.prev) : C.ink, show, 1 + 0.3 * Math.sin(show * Math.PI) * (f < 1 ? 1 : 0));
        });

        // the rows: (rem + brought digit), − product, and the remainder that starts the next row
        let rows = '';
        P.steps.forEach(s => {
            const uk = unitOf(s), f = at(uk);
            if (f <= 0) return;
            const curRow = 2 * s.k - 1, subRow = 2 * s.k, remRow = 2 * s.k + 1, live = uk === ui && p < n;
            if (!s.first) {
                // the brought-down digit drops from the dividend beside the remainder already written
                const y = rowY(curRow) - pan, c = colsEnding(s.col, String(s.cur).length).pop(), drop = ph(f, 0, 0.3);
                const yy = lerp(dY, y, drop);
                if (live && drop < 1) rows += ln(cx(c), dY + 8, cx(c), yy - size * 0.75, C.faint, 1.4, 1, '3 4');
                rows += text(cx(c), yy, String(s.digit), { size, weight: 700, color: s.dec ? C.zero : C.ink, op: drop < 1 ? 1 : rowOp(y) });
            }
            const sub = ph(f, 0.5, 0.75);
            if (sub > 0) {
                const y = rowY(subRow) - pan, cs = colsEnding(s.col, String(s.sub).length), op = rowOp(y) * sub;
                String(s.sub).split('').forEach((d, i) => { rows += text(cx(cs[i]), y, d, { size, color: C.pencil, op }); });
                rows += text(cx(cs[0]) - dw * 0.62, y, '−', { size, color: C.pencil, op });
                const span = colsEnding(s.col, Math.max(String(s.sub).length, String(s.cur).length));
                rows += ln(cx(span[0]) - dw * 0.7, y + 9, lerp(cx(span[0]) - dw * 0.7, cx(s.col) + dw * 0.45, sub), y + 9, C.pencil, 1.6, rowOp(y));
                // the arithmetic beside it, for the step being worked
                if (live) rows += text(right + 30, y, `${s.q} × ${P.b} = ${s.sub}`, { size: size * 0.62, anchor: 'start', color: C.pencil, op: sub * (1 - ph(f, 0.9, 1)) });
            }
            const rr = ph(f, 0.78, 1);
            if (rr > 0) {
                const y = rowY(remRow) - pan, cs = colsEnding(s.col, String(s.rem).length);
                const colr = s.dec || s === P.steps.filter(x => !x.dec).pop() ? (s.rem ? hue(s.rem) : C.stop) : C.ink;
                const lastInt = !s.dec && s.rem && nDec && s === P.steps.filter(x => !x.dec).pop();
                String(s.rem).split('').forEach((d, i) => { rows += text(cx(cs[i]), y, d, { size, weight: 700, color: s.dec || lastInt || !s.rem ? colr : C.ink, op: rowOp(y) * rr }); });
            }
        });
        g += rows;

        // the trail of remainders after the point: r0 first, then one chip per step
        if (nDec) {
            const chips = [P.r0].concat(P.steps.filter(s => s.dec).map(s => s.rem)), cw = 36, gap = 10, ty = 62;
            const chipU = [pointU].concat(P.steps.filter(s => s.dec).map(s => unitOf(s)));
            const chipX = i => 24 + i * (cw + gap);
            g += text(24, ty - 8, 'remainders', { size: 16, anchor: 'start', color: C.pencil });
            const yb = ty + 34;
            chips.forEach((r, i) => {
                const f = i === 0 ? ph(at(chipU[0]), 0.4, 1) : ph(at(chipU[i]), 0.8, 1);
                if (f <= 0) return;
                const col = r ? hue(r) : C.stop;
                g += box(chipX(i), ty + (1 - f) * 20, cw, 30, '#FFFFFF', col, f, 2);
                g += text(chipX(i) + cw / 2, ty + 22 + (1 - f) * 20, String(r), { size: 20, weight: 700, color: col, op: f });
                if (i < chips.length - 1 && at(chipU[i + 1]) > 0) g += text(chipX(i) + cw + gap / 2, ty + 20, '›', { size: 16, color: C.faint });
            });
            const last = P.units[n - 1], fu = at(n - 1);
            if (last.kind === 'repeat' && fu > 0) {
                // the remainder came back: both chips glow, an arrow loops back to the first one
                const iNew = chips.length - 1, iOld = P.cycle.start, glow = ph(fu, 0, 0.25), col = hue(chips[iNew]);
                [iOld, iNew].forEach(i => { g += box(chipX(i) - 4, ty - 4, cw + 8, 38, 'none', col, glow, 3.5); });
                const xa = chipX(iNew) + cw / 2, xb = chipX(iOld) + cw / 2, arc = ph(fu, 0.1, 0.4);
                if (arc > 0) {
                    // under the chips, so it never runs into the label
                    const mx = lerp(xa, xb, 0.5), low = yb + 22 + Math.min(10, (xa - xb) * 0.04);
                    g += `<path d="M${n1(xa)},${n1(yb)} Q${n1(mx)},${n1(low)} ${n1(xb)},${n1(yb)}" pathLength="1" style="fill:none;stroke:${col}" stroke-width="2.4" stroke-dasharray="1" stroke-dashoffset="${n1((1 - arc) * 100) / 100}"/>`;
                    if (arc > 0.95) g += `<path d="M${n1(xb)},${n1(yb)} l-5,9 l10,-1 z" style="fill:${col}"/>`;
                }
            } else if (last.kind === 'stop' && fu > 0) {
                const i = chips.length - 1;
                g += box(chipX(i) - 4, ty - 4, cw + 8, 38, 'none', C.stop, ph(fu, 0, 0.3), 3.5);
            }
        }

        // the end: the repeating digits get their bar and ghost copies run on; or the division just stops
        const last = P.units[n - 1], fu = at(n - 1);
        if (last.kind === 'repeat' && fu > 0) {
            const cyc = P.cycle, c0 = P.nInt + 1 + cyc.start, c1 = P.nInt + cyc.start + cyc.len, bar = ph(fu, 0.35, 0.7);
            g += ln(cx(c0) - dw * 0.38, qY - size * 0.82, lerp(cx(c0) - dw * 0.38, cx(c1) + dw * 0.38, bar), qY - size * 0.82, C.ink, 2.4, bar > 0 ? 1 : 0);
            const ghost = ph(fu, 0.3, 0.6) * (1 - ph(fu, 0.75, 1) * 0.6);
            for (let k = 0; k < Math.min(3, Math.max(2, 6 - cyc.len)) * cyc.len && k < 8; k++) {
                const d = P.dec[cyc.start + (k % cyc.len)], x = cx(c1) + dw * (k + 1);
                if (x > W - 20) break;
                g += text(x, qY, String(d), { size, weight: 700, color: hue(P.steps.find(s => s.dec && s.j === cyc.start + (k % cyc.len)).prev), op: ghost * (1 - k * 0.12) });
            }
        }
        if (last.kind === 'more' && fu > 0) g += text(cx(cols - 1) + dw, qY, '…', { size, color: C.pencil, op: fu });

        // the answer line
        if (fu > 0.6 || p >= n) {
            const op = ph(fu, 0.6, 1), y = H - 26;
            const intS = P.intQ, decS = P.dec.join(''), cyc = P.cycle;
            const lead = `${P.a} ÷ ${P.b} ${last.kind === 'more' ? '≈' : '='} `;
            let s = text(24, y, lead, { size: 24, anchor: 'start', op });
            const cw = 15, x1 = 24 + lead.length * 11.4;
            const ans = intS + (decS ? '.' + decS : '') + (last.kind === 'more' ? '…' : '');
            let xx = x1;
            const xAt = [];
            ans.split('').forEach(ch => { const w = ch === '.' ? cw * 0.5 : cw; xAt.push(xx + w / 2); s += text(xx + w / 2, y, ch, { size: 26, weight: 700, op, color: last.kind === 'stop' ? C.stop : C.ink }); xx += w; });
            if (cyc) { const i0 = intS.length + 1 + cyc.start, i1 = i0 + cyc.len - 1; s += ln(xAt[i0] - cw * 0.42, y - 22, xAt[i1] + cw * 0.42, y - 22, C.ink, 2.2, op); }
            g += s;
        }
        return `<svg viewBox="0 0 ${W} ${H}" class="ldm" role="img" aria-label="${esc(`${P.a} divided by ${P.b}`)}" font-family="${FONT}">${g}</svg>`;
    }

    const api = { plan, svg, recurring, hue, colors: C };
    root.QXLongDiv = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
