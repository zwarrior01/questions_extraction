/* ==========================================================================
   Maths figure tools (QXFigures pack), built class by class from Class 6. Load after figures.js and math-core.js.

   One colour language for every maths tool, every class: a place keeps its colour (ones green, tens blue, hundreds
   red, thousands dark green) on blocks, discs and digits alike, so a carry is a green group of ten turning into a blue
   rod. Shape carries place value too (cube, rod, flat, big cube; or a disc marked 1, 10, 100), so nothing depends on
   colour alone.

   Each tool shows one calculation three ways at once: objects (base-ten blocks or place-value discs), a picture
   (number line, area) and the written method, moving together as it plays. The written steps and captions come from
   the maths engine (math-core.js, QXMath), so notes, solutions and videos read the same working.

     place_value    a number as blocks or discs, a place-value chart, expanded form and its name; regroup a ten or a
                    hundred into ten of the next place down (the idea behind borrowing)
     add_sub        column addition and subtraction with blocks: ones combine, ten of them snap into a rod and carry;
                    a rod breaks into ten ones to borrow; or the same sum as jumps on an open number line
     multiply_model an array of dots (turn it: order does not matter; split it: the distributive property), or the area
                    model whose cells are coloured by place and become the rows of long multiplication
     share_divide   division as fair sharing with place-value discs, place by place: what cannot be shared is exchanged
                    for ten of the next place, which is exactly what long division writes down
     equation_steps solving an equation or simplifying a fraction by moving its pieces (shared/eqmotion.js)
     long_division  long division past the decimal point; remainders as coloured chips show when digits must repeat
                    (shared/longdiv.js)
   ========================================================================== */
(function (root) {
    'use strict';
    const inNode = typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined';
    const F = root.QXFigures || (inNode ? require('./figures.js') : null);
    const M = root.QXMath || (inNode ? require('./math-core.js') : null);
    if (!F || !F.register) throw new Error('figures-math.js needs figures.js loaded first');
    if (!M || !M.run) throw new Error('figures-math.js needs math-core.js loaded first');
    const { esc, num, checkParams } = F.kit;
    const sup = F.kit.superscripts || (t => t);   // 10⁻⁶, K⁻¹: raised digits (the handwriting font has no superscript glyphs)

    /* ---------------------------------------------------------------- the colour language and small drawing helpers */
    const C = { ink: '#22357A', pencil: '#6B6F7A', paper: '#FFF8DC', faint: '#E6DDC3', good: '#1E7B4E', bad: '#C0392B', hi: 'rgba(255,190,40,.38)', x: '#7A3FB3' };
    const PV = ['#1F8A4C', '#2F5BB7', '#C2402F', '#0F6B3A'];          // digits and outlines: ones, tens, hundreds, thousands
    const PVF = ['#BBF7D0', '#BFDBFE', '#FECACA', '#A7F3D0'];         // block and disc fills
    const PLACE = ['ones', 'tens', 'hundreds', 'thousands'];
    const PLACE1 = ['one', 'ten', 'hundred', 'thousand'];
    const HEAD = ['O', 'T', 'H', 'Th'];
    const FONT = 'Kalam, Caveat, cursive';
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const lerp = (a, b, u) => a + (b - a) * u;
    const ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
    const lu = (t, a, b) => clamp((t - a) / (b - a), 0, 1);
    const digitsOf = n => String(n).split('').reverse().map(Number);   // ones first
    const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
    const tx = (x, y, s, o = {}) => `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${o.size || 18}"${o.anchor ? ` text-anchor="${o.anchor}"` : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${o.color || C.ink}${o.opacity != null ? `;opacity:${num(o.opacity, 2)}` : ''}">${sup(esc(s))}</text>`;
    const rect = (x, y, w, h, fill, stroke, sw = 1, extra = '') => `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(Math.max(0, w), 1)}" height="${num(Math.max(0, h), 1)}" style="fill:${fill || 'none'}${stroke ? `;stroke:${stroke}` : ''}" stroke-width="${sw}"${extra}/>`;
    const line = (x1, y1, x2, y2, c = C.ink, w = 1.5, dash) => `<line x1="${num(x1, 1)}" y1="${num(y1, 1)}" x2="${num(x2, 1)}" y2="${num(y2, 1)}" style="stroke:${c}" stroke-width="${w}"${dash ? ` stroke-dasharray="${dash}"` : ''} stroke-linecap="round"/>`;
    const svgWrap = (id, W, H, body, label) => `<svg data-fig="${esc(id)}" class="fig-math" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}" font-family="${FONT}">${rect(0, 0, W, H, C.paper)}${body}</svg>`;
    // a number written with each digit in its place colour
    function colorNum(x, y, n, o = {}) {
        const s = String(n), size = o.size || 22, w = size * 0.58;
        let out = '';
        s.split('').forEach((d, i) => { const p = s.length - 1 - i; out += tx(x - (s.length - 1 - i) * w * (o.anchor === 'end' ? 1 : 0) + (o.anchor === 'end' ? 0 : i * w), y, d, { size, weight: 700, color: PV[Math.min(p, 3)], anchor: o.anchor === 'end' ? 'end' : null }); });
        return out;
    }
    function chipRow(x, y, list) {
        let s = '', xx = x;
        list.forEach(([act, t, on]) => {
            const w = t.length * 8 + 22;
            s += `<g data-act="${esc(act)}" tabindex="0" role="button" aria-label="${esc(t)}" style="cursor:pointer">${rect(xx, y, w, 28, on ? C.ink : C.paper, C.ink, 1.2, ' rx="14"')}${tx(xx + w / 2, y + 19, t, { size: 15, anchor: 'middle', color: on ? C.paper : C.ink, weight: on ? 700 : null })}</g>`;
            xx += w + 8;
        });
        return s;
    }
    // caption text wrapped to lines of about n characters
    function wrap(s, n = 74) {
        const out = []; let cur = '';
        String(s).split(' ').forEach(w => { if ((cur + ' ' + w).trim().length > n) { out.push(cur.trim()); cur = w; } else cur += ' ' + w; });
        if (cur.trim()) out.push(cur.trim());
        return out;
    }
    const caption = (x, y, s, o = {}) => wrap(s, o.n || 74).map((l, i) => tx(x, y + i * (o.lh || 21), l, { size: o.size || 15, weight: o.weight, color: o.color })).join('');
    // the engine's step for a place (its steps carry focus "c<place>")
    const stepFor = (rec, p) => (rec.steps.find(s => s.focus === `c${p}`) || {}).text || '';
    const roundTo = n => (n >= 100 ? Math.round(n / 100) * 100 : n >= 10 ? Math.round(n / 10) * 10 : n);
    const isWhole = v => Number.isInteger(v) && v >= 0;

    /* ---------------------------------------------------------------- base-ten blocks */
    // unit 7 px: a ten is a rod of 10 units, a hundred a 10 × 10 flat; a thousand is drawn as a cube
    const U = 7;
    function block(p, x, y, op = 1) {
        if (op <= 0.01) return '';
        const o = op < 1 ? ` opacity="${num(op, 2)}"` : '';
        if (p === 0) return `<g${o}>${rect(x, y, U, U, PVF[0], PV[0], 1)}</g>`;
        if (p === 1) {
            let s = rect(x, y, U, 10 * U, PVF[1], PV[1], 1);
            for (let i = 1; i < 10; i++) s += line(x, y + i * U, x + U, y + i * U, PV[1], 0.5);
            return `<g${o}>${s}</g>`;
        }
        if (p === 2) {
            let s = rect(x, y, 10 * U, 10 * U, PVF[2], PV[2], 1.2);
            for (let i = 1; i < 10; i++) s += line(x + i * U, y, x + i * U, y + 10 * U, PV[2], 0.4) + line(x, y + i * U, x + 10 * U, y + i * U, PV[2], 0.4);
            return `<g${o}>${s}</g>`;
        }
        const a = 6.5 * U, d = 2.6 * U;   // the thousand cube: front face, top and side
        return `<g${o}><path d="M${num(x, 1)},${num(y + d, 1)} l${num(d, 1)},${num(-d, 1)} h${num(a, 1)} l${num(-d, 1)},${num(d, 1)} Z" style="fill:#D1FAE5;stroke:${PV[3]}" stroke-width="1"/><path d="M${num(x + a, 1)},${num(y + d, 1)} l${num(d, 1)},${num(-d, 1)} v${num(a, 1)} l${num(-d, 1)},${num(d, 1)} Z" style="fill:#6EE7B7;stroke:${PV[3]}" stroke-width="1"/>${rect(x, y + d, a, a, PVF[3], PV[3], 1.2)}${tx(x + a / 2, y + d + a / 2 + 6, '1000', { size: 13, anchor: 'middle', weight: 700, color: PV[3] })}</g>`;
    }
    // a place-value disc: same size for every place, marked with its value
    function disc(p, x, y, r = 9, op = 1) {
        if (op <= 0.01) return '';
        const lab = ['1', '10', '100', '1000'][p];
        return `<g${op < 1 ? ` opacity="${num(op, 2)}"` : ''}><circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${r}" style="fill:${PVF[p]};stroke:${PV[p]}" stroke-width="1.3"/>${tx(x, y + r * 0.36, lab, { size: r * (p === 0 ? 1.1 : p === 1 ? 0.95 : 0.72), anchor: 'middle', weight: 700, color: PV[p] })}</g>`;
    }

    /* ---------------------------------------------------------------- moving things: items with keyframes */
    // an item is one block or disc; kf = [[t, x, y, opacity], ...]. Before its first keyframe it rests there; between
    // keyframes it glides (eased); after the last it stays.
    function itemAt(it, t) {
        const k = it.kf;
        if (t <= k[0][0]) return k[0];
        for (let i = 1; i < k.length; i++) {
            if (t < k[i][0]) { const u = ease((t - k[i - 1][0]) / Math.max(1e-6, k[i][0] - k[i - 1][0])); return [t, lerp(k[i - 1][1], k[i][1], u), lerp(k[i - 1][2], k[i][2], u), lerp(k[i - 1][3], k[i][3], u)]; }
        }
        return k[k.length - 1];
    }
    const pos = (it, t) => it.kf[it.kf.length - 1] && itemAt(it, t);
    const last = it => it.kf[it.kf.length - 1];
    const go = (it, t, x, y, op = 1) => { const l = last(it); if (t > l[0]) it.kf.push([t, l[1], l[2], l[3]]); it.kf.push([t, x, y, op].map((v, i) => (i === 0 ? Math.max(v, l[0]) : v))); return it; };
    // hold its current place until t, then glide to (x, y) by t2
    const glide = (it, t, t2, x, y, op) => { const l = last(it); if (t > l[0]) it.kf.push([t, l[1], l[2], l[3]]); it.kf.push([t2, x, y, op == null ? l[3] : op]); return it; };

    /* ================================================================ place_value */
    const PV_NAMES = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
    const TENS_W = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
    const two = n => (n < 20 ? PV_NAMES[n] : TENS_W[Math.floor(n / 10)] + (n % 10 ? '-' + PV_NAMES[n % 10] : ''));
    function words(n) {
        if (n === 0) return 'zero';
        const th = Math.floor(n / 1000), h = Math.floor(n / 100) % 10, r = n % 100;
        return [th ? `${two(th)} thousand` : '', h ? `${PV_NAMES[h]} hundred` : '', r ? two(r) : ''].filter(Boolean).join(' ');
    }
    const PLAY_PV = 6;
    F.register('place_value', {
        title: 'Place value: a number as blocks or discs, its chart, expanded form and name; regroup between places',
        use_when: 'Class 6 Number Play / Large Numbers (and the idea under every carry and borrow): what each digit of a number '
            + 'is worth, shown as base-ten blocks (proportional) or place-value discs (marked 1, 10, 100, 1000), a place-value '
            + 'chart, expanded form and the number name. Regroup: break tens into ones or hundreds into tens and see that the '
            + 'number does not change (4 tens 3 ones = 3 tens 13 ones). Play builds the number place by place.',
        subjects: ['Maths'],
        params: {
            n: { type: 'number', min: 0, max: 9999, required: true, desc: 'the number (0–9999)' },
            view: { type: 'string', enum: ['blocks', 'discs'], desc: 'objects: base-ten blocks (default) or discs' },
            break_tens: { type: 'number', min: 0, max: 9, desc: 'tens broken into ones (a slider)' },
            break_hundreds: { type: 'number', min: 0, max: 9, desc: 'hundreds broken into tens (a slider)' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${PLAY_PV}): the number is built place by place` }
        },
        parts: 'ones, tens, hundreds, thousands, chart, expanded',
        example: { n: 3478 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && !isWhole(p.n)) e.push('n must be a whole number');
            if (!e.length) {
                const d = digitsOf(p.n);
                if ((p.break_hundreds || 0) > (d[2] || 0)) e.push('break_hundreds is more than the hundreds there are');
                if ((p.break_tens || 0) > (d[1] || 0) + 10 * (p.break_hundreds || 0)) e.push('break_tens is more than the tens there are');
            }
            return e;
        },
        controls(p) {
            const d = digitsOf(p.n || 0), c = [{ param: 'n', label: 'the number', min: 0, max: 9999, step: 1 }];
            if (p.break_hundreds != null) c.push({ param: 'break_hundreds', label: 'break hundreds into tens', min: 0, max: d[2] || 0, step: 1 });
            if (p.break_tens != null) c.push({ param: 'break_tens', label: 'break tens into ones', min: 0, max: Math.min(9, (d[1] || 0) + 10 * (p.break_hundreds || 0)), step: 1 });
            return c;
        },
        animate: { param: 'at', end: p => (p.at != null ? PLAY_PV : 0), label: 't', scroll: true },
        tappable: () => true,
        act(p, a) { const [k, v] = a.split(':'); return k === 'view' ? Object.assign({}, p, { view: v }) : null; },
        compute(p) {
            const d = digitsOf(p.n), bh = Math.min(p.break_hundreds || 0, d[2] || 0), cnt = [d[0] || 0, d[1] || 0, d[2] || 0, d[3] || 0];
            cnt[2] -= bh; cnt[1] += 10 * bh;
            const bt = Math.min(p.break_tens || 0, cnt[1]); cnt[1] -= bt; cnt[0] += 10 * bt;
            return { n: p.n, counts: { thousands: cnt[3], hundreds: cnt[2], tens: cnt[1], ones: cnt[0] }, expanded: d.map((x, i) => x * 10 ** i).filter(Boolean).reverse(), words: words(p.n) };
        },
        readout(p) {
            const f = this.compute(p), c = f.counts, parts = [[c.thousands, 'thousand'], [c.hundreds, 'hundred'], [c.tens, 'ten'], [c.ones, 'one']].filter(([k]) => k);
            const rows = [['expanded form', f.expanded.join(' + ') || '0'], ['in words', f.words]];
            if (p.break_tens || p.break_hundreds) rows.push(['regrouped', `${parts.map(([k, w]) => plural(k, w)).join(' ')} = ${p.n} (same number)`, 'good']);
            return rows;
        },
        render(p, id, label) {
            const f = this.compute(p), live = p.at != null, t = live ? p.at : PLAY_PV, view = p.view || 'blocks', W = 640, H = 470;
            const cnt = [f.counts.ones, f.counts.tens, f.counts.hundreds, f.counts.thousands], d = digitsOf(p.n);
            const colX = [490, 320, 140, 20], colW = [140, 160, 170, 110];
            let s = '';
            // the mat: one column per place, headed in its colour
            [3, 2, 1, 0].forEach(q => { s += rect(colX[q], 40, colW[q], 200, q % 2 ? '#FBF6E6' : '#FFFDF5', C.faint, 1) + tx(colX[q] + colW[q] / 2, 30, PLACE[q], { size: 16, anchor: 'middle', weight: 700, color: PV[q] }); });
            const shown = q => (live ? clamp((t - (3 - q) * 1.1 - 0.3) / 0.8, 0, 1) : 1);   // thousands first
            [3, 2, 1, 0].forEach(q => {
                const n = cnt[q], op = shown(q);
                let g = '';
                for (let k = 0; k < n; k++) {
                    if (view === 'discs') {
                        const per = q === 0 || q === 1 ? 7 : 6, x = colX[q] + 18 + (k % per) * 21, y = 62 + Math.floor(k / per) * 21;
                        g += disc(q, x, y, 9);
                    } else if (q === 0) { const x = colX[0] + 12 + (k % 10) * 9 + (Math.floor(k / 10) % 2) * 0, y = 52 + Math.floor(k / 10) * 12; g += block(0, x, y); }
                    else if (q === 1) { const x = colX[1] + 8 + (k % 16) * 9, y = 52 + Math.floor(k / 16) * 78; g += block(1, x, y); }
                    else if (q === 2) { const x = colX[2] + 6 + (k % 10) * 11, y = 52 + Math.floor(k / 10) * 80; g += block(2, x, y); }
                    else g += block(3, colX[3] + 12 + (k % 2) * 8, 52 + k * 20);
                }
                s += `<g data-figpart="${id}:${PLACE[q]}" opacity="${num(op, 2)}">${g}</g>`;
            });
            // the chart: the counts per place (after regrouping), then the number
            const cy = 270;
            s += `<g data-figpart="${id}:chart">`;
            [3, 2, 1, 0].forEach(q => {
                s += rect(colX[q], cy, colW[q], 34, PVF[q], PV[q], 1) + tx(colX[q] + colW[q] / 2, cy + 23, HEAD[q], { size: 16, anchor: 'middle', weight: 700, color: PV[q] });
                s += rect(colX[q], cy + 34, colW[q], 50, '#FFFFFF', PV[q], 1) + tx(colX[q] + colW[q] / 2, cy + 70, shown(q) > 0.5 ? String(cnt[q]) : '', { size: 30, anchor: 'middle', weight: 700, color: PV[q] });
            });
            s += '</g>';
            const regrouped = cnt[0] > 9 || cnt[1] > 9 || cnt[2] > 9;
            const ex = d.map((x, i) => [x * 10 ** i, i]).filter(([v]) => v).reverse();
            let xx = 20;
            s += `<g data-figpart="${id}:expanded">${tx(20, 396, `${p.n} =`, { size: 22, weight: 700 })}`;
            xx = 20 + (String(p.n).length + 2) * 12.8;
            ex.forEach(([v, i], k) => { if (shown(i) > 0.5) { s += tx(xx, 396, (k ? '+ ' : '') + v, { size: 22, weight: 700, color: PV[i] }); } xx += (String(v).length + (k ? 2 : 0)) * 12.8 + 6; });
            s += '</g>';
            s += tx(20, 426, regrouped ? `${[3, 2, 1, 0].filter(q => cnt[q]).map(q => plural(cnt[q], PLACE1[q])).join(', ')}: still ${p.n}, only grouped differently.` : `In words: ${words(p.n)}.`, { size: 16, color: regrouped ? C.good : C.pencil, weight: regrouped ? 700 : null });
            s += chipRow(20, H - 36, [['view:blocks', 'blocks', view === 'blocks'], ['view:discs', 'discs', view === 'discs']]);
            return svgWrap(id, W, H, s, label || `Place value of ${p.n}`);
        }
    });

    /* ================================================================ add_sub */
    // the mat: one column per place; rows for the first number, the second, and the answer (two groups of ten deep)
    const AS = { colX: [490, 300, 118, 18], colW: [140, 182, 174, 92], rowA: 64, rowB: 154, rowR: 256 };
    function slot(p, k, top, grouped) {
        const X = AS.colX[p];
        if (p === 0) { const f = Math.floor(k / 10), j = k % 10; return [X + 12 + (j % 5) * 9, top + 8 + f * 30 + Math.floor(j / 5) * 9]; }
        if (p === 1) return grouped ? [X + 10 + (k % 10) * 10, top + 5 + Math.floor(k / 10) * 80] : [X + 4 + k * 9, top + 5];
        if (p === 2) return grouped ? [X + 4 + (k % 10) * 11, top + 5 + Math.floor(k / 10) * 80] : [X + 4 + k * 11, top + 5];
        return [X + 10 + k * 14, top + 12];
    }
    // ten of one place pressed together take the shape of one block of the next place
    function fused(p, j, top) {
        const X = AS.colX[p];
        if (p === 0) return [X + 12, top + 6 + j * U];
        if (p === 1) return [X + 10 + j * U, top + 5];
        return [X + 6 + j * 1.2, top + 5 - j * 1.2];
    }
    const anchorFor = (p, top) => (p === 0 ? [AS.colX[0] + 12, top + 6] : p === 1 ? [AS.colX[1] + 10, top + 5] : [AS.colX[2] + 8, top + 12]);
    // where a borrowed block lands and breaks: the free right side of its column
    const landAt = (p, top) => (p === 0 ? [AS.colX[0] + AS.colW[0] - 18, top + 4] : [AS.colX[1] + AS.colW[1] - 80, top + 5]);

    function addPlan(a, b) {
        const A = digitsOf(a), B = digitsOf(b), sum = a + b, places = String(sum).length, items = [], marks = { carry: [], digit: [], outline: [], win: [] };
        const mk = (p, x, y, op = 1) => { const it = { p, kf: [[0, x, y, op]] }; items.push(it); return it; };
        let t = 0.8, inbox = [];
        for (let p = 0; p < Math.min(places, 3); p++) {
            const res = inbox.slice(), t0 = t;
            for (let k = 0; k < (A[p] || 0); k++) { const it = mk(p, ...slot(p, k, AS.rowA, false)); glide(it, t0, t0 + 1.0, ...slot(p, res.length, AS.rowR, true)); res.push(it); }
            for (let k = 0; k < (B[p] || 0); k++) { const it = mk(p, ...slot(p, k, AS.rowB, false)); glide(it, t0 + 0.15, t0 + 1.15, ...slot(p, res.length, AS.rowR, true)); res.push(it); }
            t = t0 + 1.2;
            inbox = [];
            if (res.length >= 10) {
                const tg = t + 0.5;
                marks.outline.push({ p, t0: t, t1: tg + 0.6 });
                res.slice(0, 10).forEach((it, j) => { glide(it, tg, tg + 0.6, ...fused(p, j, AS.rowR)); go(it, tg + 1.0, ...fused(p, j, AS.rowR), 0); });
                const [ax, ay] = anchorFor(p, AS.rowR), nb = mk(p + 1, ax, ay, 0);
                go(nb, tg + 0.6, ax, ay, 0); go(nb, tg + 1.0, ax, ay, 1); glide(nb, tg + 1.0, tg + 1.9, ...slot(p + 1, 0, AS.rowR, true));
                res.slice(10).forEach((it, j) => glide(it, tg + 1.0, tg + 1.8, ...slot(p, j, AS.rowR, true)));
                inbox = [nb];
                marks.carry.push({ p: p + 1, t: tg + 1.2 });
                marks.digit.push({ p, d: res.length - 10, t: tg + 1.8 });
                t = tg + 2.1;
            } else { marks.digit.push({ p, d: res.length, t: t + 0.1 }); t += 0.5; }
            marks.win.push({ p, t0, t1: t });
        }
        if (places === 4) { marks.digit.push({ p: 3, d: 1, t: t + 0.2 }); marks.win.push({ p: 3, t0: t, t1: t + 0.8 }); t += 0.8; }
        return { items, marks, end: t + 1.0, places };
    }

    function subPlan(a, b) {
        const A = digitsOf(a), B = digitsOf(b), items = [], marks = { borrow: [], digit: [], win: [], ghost: [] }, top = [[], [], []];
        const mk = (p, x, y, op = 1) => { const it = { p, kf: [[0, x, y, op]] }; items.push(it); return it; };
        for (let p = 0; p < 3; p++) for (let k = 0; k < (A[p] || 0); k++) top[p].push(mk(p, ...slot(p, k, AS.rowA, false)));
        const diffLen = String(a - b).length;
        let t = 0.8;
        for (let p = 0; p < A.length; p++) {
            const nb = B[p] || 0, t0 = t;
            if (top[p].length < nb) {
                let k = p + 1;
                while (top[k].length === 0) k++;
                for (let j = k; j > p; j--) {
                    const it = top[j].pop(), [lx, ly] = landAt(j - 1, AS.rowA);
                    glide(it, t, t + 0.8, lx, ly); go(it, t + 1.1, lx, ly, 0);
                    marks.borrow.push({ p: j, d: top[j].length, t: t + 0.3 });
                    const kids = [];
                    for (let m = 0; m < 10; m++) {
                        const fx = j - 1 === 0 ? lx : lx + m * U, fy = j - 1 === 0 ? ly + m * U : ly;
                        const kid = mk(j - 1, fx, fy, 0); go(kid, t + 0.8, fx, fy, 0); go(kid, t + 1.1, fx, fy, 1);
                        glide(kid, t + 1.2, t + 1.8, ...slot(j - 1, top[j - 1].length + kids.length, AS.rowA, false)); kids.push(kid);
                    }
                    top[j - 1].push(...kids);
                    marks.borrow.push({ p: j - 1, d: top[j - 1].length, t: t + 1.3 });
                    t += 2.0;
                }
            }
            const keep = top[p].length - nb;
            top[p].slice(keep).forEach((it, m) => { glide(it, t, t + 0.8, ...slot(p, m, AS.rowB, false)); go(it, t + 1.3, ...slot(p, m, AS.rowB, false), 0); });
            if (nb) { marks.ghost.push({ p, t: t + 0.8 }); t += 1.4; }
            top[p].slice(0, keep).forEach((it, m) => glide(it, t, t + 0.7, ...slot(p, m, AS.rowR, true)));
            if (p < diffLen) marks.digit.push({ p, d: keep, t: t + 0.7 });
            top[p] = top[p].slice(0, keep);
            t += 0.9;
            marks.win.push({ p, t0, t1: t });
        }
        return { items, marks, end: t + 1.0, places: A.length };
    }

    const AS_W = 640, AS_H = 660;
    F.register('add_sub', {
        title: 'Addition and subtraction with base-ten blocks, the column method and an open number line',
        use_when: 'Class 6 (and revision for anyone): adding or subtracting whole numbers up to 999. Blocks: the ones of both '
            + 'numbers come together; when there are ten or more, ten of them press into one rod and move to the tens (the carry). '
            + 'Subtracting: when there are too few ones, a rod moves over and breaks into ten ones (the borrow), then the second '
            + 'number is taken away. The column method fills in digit by digit as the blocks move, with the engine\'s words for '
            + 'each place. The line view adds or takes away hundreds, tens and ones as jumps. Opens with an estimate.',
        subjects: ['Maths'],
        params: {
            op: { type: 'string', enum: ['add', 'subtract'], required: true },
            a: { type: 'number', min: 0, max: 999, required: true, desc: 'first number' },
            b: { type: 'number', min: 0, max: 999, required: true, desc: 'second number (subtract: not larger than a)' },
            view: { type: 'string', enum: ['blocks', 'line'], desc: 'blocks (default) or open number line' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'ones, tens, hundreds, carry, borrow, column, line, estimate',
        example: { op: 'add', a: 478, b: 356 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && (!isWhole(p.a) || !isWhole(p.b))) e.push('a and b must be whole numbers');
            if (!e.length && p.op === 'subtract' && p.b > p.a) e.push('to subtract, b must not be larger than a (negative answers come with integers)');
            return e;
        },
        controls: () => [{ param: 'a', label: 'first number', min: 0, max: 999, step: 1 }, { param: 'b', label: 'second number', min: 0, max: 999, step: 1 }],
        animate: { param: 'at', end: p => (p.at == null ? 0 : (p.view === 'line' ? linePlan(p).end : (p.op === 'add' ? addPlan(p.a, p.b) : subPlan(p.a, p.b)).end)), label: 't', scroll: true },
        tappable: () => true,
        act(p, a) {
            const [k, v] = a.split(':');
            if (k === 'view') return Object.assign({}, p, { view: v });
            if (k === 'op') return Object.assign({}, p, v === 'subtract' && p.b > p.a ? { op: v, a: p.b, b: p.a } : { op: v });
            return null;
        },
        compute(p) {
            const add = p.op === 'add', v = add ? p.a + p.b : p.a - p.b, ea = roundTo(p.a), eb = roundTo(p.b);
            return { op: p.op, a: p.a, b: p.b, answer: v, estimate: add ? ea + eb : ea - eb, estimate_text: `about ${ea} ${add ? '+' : '−'} ${eb} = ${add ? ea + eb : ea - eb}` };
        },
        readout(p) {
            const f = this.compute(p), add = p.op === 'add';
            return [['estimate first', f.estimate_text], ['exact', `${p.a} ${add ? '+' : '−'} ${p.b} = ${f.answer}`, 'good'],
                ['check', add ? `${f.answer} − ${p.b} = ${p.a}` : `${f.answer} + ${p.b} = ${p.a} (add back)`]];
        },
        render(p, id, label) {
            if (p.view === 'line') return renderLine(p, id, label);
            const add = p.op === 'add', live = p.at != null, plan = add ? addPlan(p.a, p.b) : subPlan(p.a, p.b), t = live ? p.at : plan.end, f = this.compute(p);
            const rec = M.run(add ? 'add' : 'subtract', add ? { numbers: [p.a, p.b] } : { a: p.a, b: p.b });
            let s = '';
            // the mat
            [3, 2, 1, 0].forEach(q => { s += rect(AS.colX[q], 40, AS.colW[q], 380, q % 2 ? '#FBF6E6' : '#FFFDF5', C.faint, 1) + tx(AS.colX[q] + AS.colW[q] / 2, 30, PLACE[q], { size: 15, anchor: 'middle', weight: 700, color: PV[q] }); });
            const cur = plan.marks.win.find(w => t >= w.t0 && t < w.t1);
            if (cur && cur.p < 3) s += rect(AS.colX[cur.p], 40, AS.colW[cur.p], 380, C.hi, null);
            s += line(10, AS.rowR - 8, AS_W - 10, AS.rowR - 8, C.ink, 1.4);
            [[p.a, AS.rowA], [p.b, AS.rowB]].forEach(([n, top], row) => digitsOf(n).forEach((d, q) => { if (!d || q > 2) return; const w = plan.marks.win.find(x => x.p === q), gone = live && w && t > w.t0 + 0.3 && (add || row === 0); if (!gone) s += tx(AS.colX[q] + AS.colW[q] - 6, top + 84, `${d}`, { size: 14, anchor: 'end', weight: 700, color: PV[q] }); }));
            s += colorNum(24, AS.rowA + 44, p.a, { size: 22 }) + tx(8, AS.rowB + 44, add ? '+' : '−', { size: 22, weight: 700 }) + colorNum(24, AS.rowB + 44, p.b, { size: 22 });
            if (!add) {   // what is taken away: dashed outlines of the second number
                digitsOf(p.b).forEach((n, q) => { for (let k = 0; k < n; k++) { const [x, y] = slot(q, k, AS.rowB, false), w = q === 2 ? 10 * U : U, h = q === 0 ? U : 10 * U; s += rect(x, y, w, h, q === 2 ? 'rgba(255,255,255,.5)' : 'none', PV[q], 1, ' stroke-dasharray="2 2"'); } });
            }
            // groups of ten in the answer row get a dashed frame while they wait to be pressed together
            (plan.marks.outline || []).forEach(o => { if (t >= o.t0 && t < o.t1) { const [x, y] = slot(o.p, 0, AS.rowR, true), w = o.p === 0 ? 45 : o.p === 1 ? 90 : 142, h = o.p === 0 ? 18 : 70; s += rect(x - 4, y - 4, w + 6, h + 8, 'none', C.ink, 1.6, ' stroke-dasharray="5 4" rx="5"') + tx(x + w + 6, y + 12, 'ten!', { size: 15, weight: 700 }); } });
            let blocks = '';
            plan.items.forEach(it => { const q = itemAt(it, t); blocks += block(it.p, q[1], q[2], q[3]); });
            s += `<g data-figpart="${id}:blocks">${blocks}</g>`;
            // the written method, filled in as the blocks move
            const cx0 = 420, dw = 34, y1 = 506, y2 = 546, yr = 596, digit = (q, y, d, o = {}) => tx(cx0 - q * dw, y, String(d), Object.assign({ size: 32, anchor: 'middle', weight: 700, color: PV[Math.min(q, 3)] }, o));
            s += `<g data-figpart="${id}:column">`;
            if (cur && cur.p < 4) s += rect(cx0 - cur.p * dw - 16, 448, 32, 160, C.hi, null, 1, ' rx="6"');
            digitsOf(p.a).forEach((d, q) => {
                const bm = (plan.marks.borrow || []).filter(m => m.p === q && t >= m.t);
                s += digit(q, y1, d, bm.length ? { opacity: 0.45 } : {});
                if (bm.length) s += line(cx0 - q * dw - 11, y1 - 5, cx0 - q * dw + 11, y1 - 21, C.bad, 2);
                bm.forEach((m, i) => { s += tx(cx0 - q * dw, y1 - 32 - i * 20, String(m.d), { size: 18, anchor: 'middle', weight: 700, color: i === bm.length - 1 ? PV[q] : C.pencil }); if (i < bm.length - 1) s += line(cx0 - q * dw - 9, y1 - 36 - i * 20, cx0 - q * dw + 9, y1 - 44 - i * 20, C.bad, 1.4); });
            });
            digitsOf(p.b).forEach((d, q) => { s += digit(q, y2, d); });
            s += tx(cx0 - plan.places * dw - 10, y2, add ? '+' : '−', { size: 30, anchor: 'middle', weight: 700 }) + line(cx0 - plan.places * dw - 24, y2 + 14, cx0 + 20, y2 + 14, C.ink, 2);
            (plan.marks.carry || []).forEach(m => { if (t >= m.t) s += tx(cx0 - m.p * dw, 470, '1', { size: 18, anchor: 'middle', weight: 700, color: PV[Math.min(m.p, 3)] }); });
            (plan.marks.digit || []).forEach(m => { if (t >= m.t) s += digit(m.p, yr, m.d); });
            s += '</g>';
            // what is happening, in the engine's words
            const done = t >= plan.end - 0.95;
            const say = !live && !done ? '' : cur ? stepFor(rec, cur.p) : done ? `${rec.summary}. The estimate was ${f.estimate_text.replace('about ', '')}: close, so the answer is sensible.` : `Estimate first: ${f.estimate_text}. Then work place by place, starting with the ones.`;
            s += caption(20, 628, say, { n: 76 });
            s += chipRow(470, 452, [['view:line', 'number line', false]]) + chipRow(470, 490, [['op:add', 'add', add], ['op:subtract', 'subtract', !add]]);
            return svgWrap(id, AS_W, AS_H + 20, s, label || `${p.a} ${add ? '+' : '−'} ${p.b}`);
        }
    });

    // the open number line: hundreds, then tens, then ones of the second number as jumps from the first
    function linePlan(p) {
        const add = p.op === 'add', B = digitsOf(p.b), jumps = [];
        let at = p.a;
        [2, 1, 0].forEach(q => { const v = (B[q] || 0) * 10 ** q; if (v) { const to = add ? at + v : at - v; jumps.push({ q, v, from: at, to }); at = to; } });
        return { jumps, end: 1.0 + jumps.length * 1.6 + 1.0 };
    }
    function renderLine(p, id, label) {
        const add = p.op === 'add', live = p.at != null, plan = linePlan(p), t = live ? p.at : plan.end, W = AS_W, H = 520;
        const ends = [p.a, add ? p.a + p.b : p.a - p.b], lo = Math.min(...ends), hi = Math.max(...ends), span = Math.max(10, hi - lo);
        const X = v => 50 + (v - lo) / span * (W - 100), y0 = 250;
        let s = line(30, y0, W - 30, y0, C.ink, 2);
        // ticks: hundreds (and tens when the span is small)
        const step = span > 300 ? 100 : span > 60 ? 10 : 1;
        for (let v = Math.ceil(lo / step) * step; v <= hi; v += step) s += line(X(v), y0 - 6, X(v), y0 + 6, C.pencil, 1);
        s += tx(X(p.a), y0 + 30, String(p.a), { size: 18, anchor: 'middle', weight: 700 }) + `<circle cx="${num(X(p.a), 1)}" cy="${y0}" r="6" style="fill:${C.ink}"/>`;
        let lines = '';
        plan.jumps.forEach((j, i) => {
            const t0 = 1.0 + i * 1.6, u = live ? ease(lu(t, t0, t0 + 1.1)) : 1;
            if (u <= 0) return;
            const x1 = X(j.from), x2 = X(j.to), h = 40 + 26 * (j.q), mx = lerp(x1, x2, u), top = y0 - h - 30;
            s += `<path d="M${num(x1, 1)},${y0} Q${num((x1 + x2) / 2, 1)},${num(top, 1)} ${num(x2, 1)},${y0}" style="fill:none;stroke:${PV[j.q]}" stroke-width="2.6" stroke-dasharray="${num(Math.abs(x2 - x1) * 1.6 * u, 1)} 9999"/>`;
            s += tx((x1 + x2) / 2, top + h * 0.35, `${add ? '+' : '−'}${j.v}`, { size: 18, anchor: 'middle', weight: 700, color: PV[j.q], opacity: u });
            if (u >= 1) s += `<circle cx="${num(x2, 1)}" cy="${y0}" r="5" style="fill:${PV[j.q]}"/>` + tx(x2, y0 + 30 + (i % 2) * 20, String(j.to), { size: 16, anchor: 'middle', weight: 700, color: PV[j.q] });
            else s += `<circle cx="${num(mx, 1)}" cy="${y0}" r="5" style="fill:${PV[j.q]}"/>`;
            if (u >= 1) lines += tx(40, 360 + i * 30, `${j.from} ${add ? '+' : '−'} ${j.v} = ${j.to}`, { size: 20, weight: 700, color: PV[j.q] });
        });
        s += `<g data-figpart="${id}:line">${lines}</g>`;
        const done = t >= plan.end - 0.9, f = add ? p.a + p.b : p.a - p.b;
        s += tx(20, 30, `${p.a} ${add ? '+' : '−'} ${p.b}: ${add ? 'add' : 'take away'} the hundreds, then the tens, then the ones`, { size: 17, weight: 700 });
        if (done) s += tx(40, 360 + plan.jumps.length * 30 + 12, `So ${p.a} ${add ? '+' : '−'} ${p.b} = ${f}`, { size: 22, weight: 700, color: C.good });
        s += chipRow(20, H - 40, [['view:blocks', 'blocks', false], ['view:line', 'number line', true]]) + chipRow(300, H - 40, [['op:add', 'add', add], ['op:subtract', 'subtract', !add]]);
        return svgWrap(id, W, H, s, label || `${p.a} ${add ? '+' : '−'} ${p.b} on a number line`);
    }

    /* ================================================================ multiply_model */
    const parts = n => digitsOf(n).map((d, i) => [d * 10 ** i, i]).filter(([v]) => v).reverse();   // 47 → [[40,1],[7,0]]
    function areaPlan(a, b) {
        const pa = parts(a), pb = parts(b), cells = [];
        pb.forEach(([vb, ib], r) => pa.forEach(([va, ia], c) => cells.push({ r, c, va, vb, ia, ib, v: va * vb, place: Math.min(ia + ib, 3) })));
        const t0 = 0.8, cellT = 1.2, rowsT = t0 + cells.length * cellT + 0.4;
        return { pa, pb, cells, t0, cellT, rowsT, end: rowsT + pb.length * 1.6 + 2.0 };
    }
    F.register('multiply_model', {
        title: 'Multiplication as an array or an area: turn it, split it, and see where the rows of long multiplication come from',
        use_when: 'Class 6 multiplication and its properties, and the same picture later for fractions, squares and algebraic '
            + 'identities. Array (up to 12 × 12): rows of dots counted in skips; turn it to see a × b = b × a; split it to see '
            + 'a × b = a₁ × b + a₂ × b (distributive). Area (up to 99 × 99): each side split by place value, each cell coloured '
            + 'by the place of its product (tens × tens give hundreds), the cells added, and each row of cells shown to be one '
            + 'row of the column method.',
        subjects: ['Maths'],
        params: {
            a: { type: 'number', min: 1, max: 99, required: true, desc: 'first number (across)' },
            b: { type: 'number', min: 1, max: 99, required: true, desc: 'second number (down)' },
            view: { type: 'string', enum: ['array', 'area'], desc: 'array (default when both ≤ 12) or area' },
            turned: { type: 'boolean', desc: 'array: turned a quarter turn (a tap)' },
            split: { type: 'number', min: 0, max: 98, desc: 'array: split the rows after this many (0 = no split; a slider)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'array, rows, split, cells, partials, column',
        example: { a: 47, b: 36, view: 'area' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && (!Number.isInteger(p.a) || !Number.isInteger(p.b))) e.push('a and b must be whole numbers');
            if (!e.length && this._view(p) === 'array' && (p.a > 12 || p.b > 12)) e.push('the array view is for numbers up to 12; use view "area"');
            if (!e.length && p.split && p.split >= p.b) e.push('split must be less than b (the number of rows)');
            return e;
        },
        _view: p => p.view || (p.a <= 12 && p.b <= 12 ? 'array' : 'area'),
        controls(p) {
            const arr = (p.view || (p.a <= 12 && p.b <= 12 ? 'array' : 'area')) === 'array';
            const c = [{ param: 'a', label: 'first number', min: 1, max: arr ? 12 : 99, step: 1 }, { param: 'b', label: 'second number', min: 1, max: arr ? 12 : 99, step: 1 }];
            if (arr && p.split != null) c.push({ param: 'split', label: 'split the rows after', min: 0, max: Math.max(1, (p.b || 2) - 1), step: 1 });
            return c;
        },
        animate: { param: 'at', end: p => { if (p.at == null) return 0; const v = p.view || (p.a <= 12 && p.b <= 12 ? 'array' : 'area'); return v === 'array' ? 1 + p.b * 0.7 + 1.5 : areaPlan(p.a, p.b).end; }, label: 't', scroll: true },
        tappable: () => true,
        act(p, a) {
            const [k, v] = a.split(':');
            if (k === 'turn') return Object.assign({}, p, { turned: !p.turned });
            if (k === 'view') return v === 'array' && (p.a > 12 || p.b > 12) ? null : Object.assign({}, p, { view: v });
            return null;
        },
        compute(p) { return { a: p.a, b: p.b, product: p.a * p.b, partial_products: parts(p.a).flatMap(([va]) => parts(p.b).map(([vb]) => [va, vb, va * vb])) }; },
        readout(p) {
            const v = this._view(p), pr = p.a * p.b;
            if (v === 'array') {
                const rows = [['product', `${p.b} rows of ${p.a} = ${p.a} × ${p.b} = ${pr}`]];
                if (p.turned) rows.push(['turned', `${p.a} rows of ${p.b}: the same ${pr} dots, so ${p.a} × ${p.b} = ${p.b} × ${p.a}`, 'good']);
                if (p.split) rows.push(['split', `${p.a} × ${p.split} + ${p.a} × ${p.b - p.split} = ${p.a * p.split} + ${p.a * (p.b - p.split)} = ${pr}`, 'good']);
                return rows;
            }
            const pl = areaPlan(p.a, p.b);
            return [['cells', pl.cells.map(c => `${c.va} × ${c.vb} = ${c.v}`).join(';  ')], ['add the cells', `${pl.cells.map(c => c.v).join(' + ')} = ${pr}`, 'good']];
        },
        render(p, id, label) { return this._view(p) === 'array' ? renderArray(p, id, label) : renderArea(p, id, label); }
    });
    function renderArray(p, id, label) {
        const live = p.at != null, W = 640, turned = !!p.turned;
        const rows = turned ? p.a : p.b, cols = turned ? p.b : p.a, t = live ? p.at : 99;
        const cell = Math.min(40, 520 / cols, 330 / rows), x0 = 60, y0 = 70, r = cell * 0.32, H = y0 + rows * cell + 150;
        let s = tx(20, 32, `${rows} rows of ${cols}`, { size: 20, weight: 700 }), dots = '';
        const split = !turned && p.split ? p.split : 0;
        for (let i = 0; i < rows; i++) {
            const u = live ? ease(lu(t, 0.8 + i * 0.7, 1.3 + i * 0.7)) : 1;
            if (u <= 0) continue;
            const col = split && i >= split ? '#F59E0B' : C.ink, gap = split && i >= split ? 14 : 0;
            for (let j = 0; j < cols; j++) dots += `<circle cx="${num(x0 + j * cell + cell / 2, 1)}" cy="${num(y0 + i * cell + cell / 2 + gap, 1)}" r="${num(r * u, 1)}" style="fill:${col}"/>`;
            s += tx(x0 + cols * cell + 12, y0 + i * cell + cell / 2 + 6 + gap, `${(i + 1) * cols}`, { size: 15, color: C.pencil, opacity: u });
        }
        s += `<g data-figpart="${id}:array">${dots}</g>`;
        if (split) s += line(x0 - 10, y0 + split * cell + 7, x0 + cols * cell + 6, y0 + split * cell + 7, C.bad, 2, '6 4') + tx(x0 - 14, y0 + split * cell / 2 + 6, String(split), { size: 16, anchor: 'end', weight: 700 }) + tx(x0 - 14, y0 + split * cell + (rows - split) * cell / 2 + 20, String(rows - split), { size: 16, anchor: 'end', weight: 700, color: '#B45309' });
        const done = !live || t > 1 + rows * 0.7;
        const yb = y0 + rows * cell + 50;
        if (done) {
            s += tx(20, yb, `${p.a} × ${p.b} = ${p.a * p.b}`, { size: 26, weight: 700, color: C.good });
            if (turned) s += tx(20, yb + 30, `Turned a quarter turn: ${p.a} rows of ${p.b}. Same dots, so ${p.b} × ${p.a} = ${p.a} × ${p.b}.`, { size: 16 });
            else if (split) s += tx(20, yb + 30, `Split: ${p.a} × ${split} + ${p.a} × ${p.b - split} = ${p.a * split} + ${p.a * (p.b - split)} = ${p.a * p.b}.`, { size: 16, color: '#B45309', weight: 700 });
            else s += tx(20, yb + 30, 'Count in skips down the rows. Tap “turn it” to see the order does not matter.', { size: 16, color: C.pencil });
        }
        s += chipRow(20, H - 40, [['turn', turned ? 'turn back' : 'turn it', turned], ['view:area', 'area model', false]]);
        return svgWrap(id, W, H, s, label || `${p.a} × ${p.b} as an array`);
    }
    function renderArea(p, id, label) {
        const live = p.at != null, pl = areaPlan(p.a, p.b), t = live ? p.at : pl.end, W = 640;
        const sc = Math.min(500 / p.a, 250 / p.b), x0 = 90, y0 = 60;
        const H = y0 + p.b * sc + 46 + Math.max(70 + pl.cells.length * 28, 170 + (pl.pb.length - 1) * 32) + 80;
        let s = '', xs = [x0], ys = [y0];
        pl.pa.forEach(([va]) => xs.push(xs[xs.length - 1] + va * sc));
        pl.pb.forEach(([vb]) => ys.push(ys[ys.length - 1] + vb * sc));
        // side labels: each number split by place value
        pl.pa.forEach(([va, ia], c) => { s += tx((xs[c] + xs[c + 1]) / 2, y0 - 12, String(va), { size: 18, anchor: 'middle', weight: 700, color: PV[ia] }); });
        pl.pb.forEach(([vb, ib], r) => { s += tx(x0 - 10, (ys[r] + ys[r + 1]) / 2 + 6, String(vb), { size: 18, anchor: 'end', weight: 700, color: PV[ib] }); });
        s += tx(20, 30, `${p.a} × ${p.b}: split both numbers into tens and ones`, { size: 17, weight: 700 });
        let cellsSvg = '';
        pl.cells.forEach((c, i) => {
            const x = xs[c.c], y = ys[c.r], w = c.va * sc, h = c.vb * sc, u = live ? ease(lu(t, pl.t0 + i * pl.cellT, pl.t0 + i * pl.cellT + 0.7)) : 1;
            cellsSvg += rect(x, y, w, h, u > 0 ? PVF[c.place] : '#FFFFFF', C.ink, 1.2);
            if (u > 0) {
                // the cell tiles into blocks: hundreds as 10 × 10 squares, tens as strips, ones as unit squares
                const gx = c.ia >= 1 ? 10 : 1, gy = c.ib >= 1 ? 10 : 1;
                let g = '';
                if (gx * sc >= 3) for (let k = gx; k < c.va; k += gx) g += line(x + k * sc, y, x + k * sc, y + h, PV[c.place], 0.6);
                if (gy * sc >= 3) for (let k = gy; k < c.vb; k += gy) g += line(x, y + k * sc, x + w, y + k * sc, PV[c.place], 0.6);
                cellsSvg += `<g opacity="${num(u, 2)}">${g}</g>`;
                if (w > 40 && h > 18) cellsSvg += tx(x + w / 2, y + h / 2 + 7, `${c.va}×${c.vb}`, { size: Math.min(18, h * 0.6), anchor: 'middle', weight: 700, color: PV[c.place], opacity: u });
            }
        });
        s += `<g data-figpart="${id}:cells">${cellsSvg}</g>`;
        // below: the cells added (partial products) on the left, the column method on the right
        const yA = y0 + p.b * sc + 46;
        let part = tx(20, yA, 'add the cells', { size: 15, color: C.pencil });
        pl.cells.forEach((c, i) => { if (!live || t >= pl.t0 + i * pl.cellT + 0.7) part += tx(20, yA + 30 + i * 28, `${c.va} × ${c.vb} = ${c.v}`, { size: 19, weight: 700, color: PV[c.place] }); });
        const sumShown = !live || t >= pl.rowsT;
        if (sumShown) part += line(20, yA + 18 + pl.cells.length * 28, 220, yA + 18 + pl.cells.length * 28, C.ink, 1.5) + tx(20, yA + 44 + pl.cells.length * 28, `total ${p.a * p.b}`, { size: 20, weight: 700, color: C.good });
        s += `<g data-figpart="${id}:partials">${part}</g>`;
        // the column method: one row per digit of b, each row = one row of cells
        const cx = 560, dw = 22;
        let col = tx(330, yA, 'the column method', { size: 15, color: C.pencil });
        const num2 = (n, y, colr) => String(n).split('').reverse().map((d, q) => tx(cx - q * dw, y, d, { size: 26, anchor: 'middle', weight: 700, color: colr || PV[Math.min(q, 3)] })).join('');
        col += num2(p.a, yA + 34) + num2(p.b, yA + 66) + tx(cx - 3.2 * dw, yA + 66, '×', { size: 24, anchor: 'middle', weight: 700 }) + line(cx - 4 * dw, yA + 76, cx + 14, yA + 76, C.ink, 2);
        let hiRow = -1;
        [...pl.pb].reverse().forEach(([vb], k) => {
            const r = pl.pb.length - 1 - k, t1 = pl.rowsT + k * 1.6;
            if (live && t < t1) return;
            if (live && t < t1 + 1.6) hiRow = r;
            const rowVal = p.a * vb;
            col += num2(rowVal, yA + 106 + k * 32) + tx(330, yA + 106 + k * 32, `${p.a} × ${vb}`, { size: 16, color: C.pencil });
        });
        const endRows = pl.rowsT + pl.pb.length * 1.6;
        if (pl.pb.length > 1 && (!live || t >= endRows)) col += line(cx - 4 * dw, yA + 116 + (pl.pb.length - 1) * 32, cx + 14, yA + 116 + (pl.pb.length - 1) * 32, C.ink, 2) + num2(p.a * p.b, yA + 146 + (pl.pb.length - 1) * 32);
        s += `<g data-figpart="${id}:column">${col}</g>`;
        if (hiRow >= 0) s += rect(xs[0] - 3, ys[hiRow] - 3, xs[xs.length - 1] - xs[0] + 6, ys[hiRow + 1] - ys[hiRow] + 6, 'none', '#F59E0B', 3.5, ' rx="4"');
        let say = '';
        if (live) {
            const ci = Math.floor((t - pl.t0) / pl.cellT);
            if (t < pl.t0) say = `${p.a} = ${pl.pa.map(x => x[0]).join(' + ')} and ${p.b} = ${pl.pb.map(x => x[0]).join(' + ')}, so the rectangle splits into ${pl.cells.length} cells.`;
            else if (ci < pl.cells.length) { const c = pl.cells[ci]; say = `${c.va} × ${c.vb} = ${c.v}: ${c.place === 2 ? `${c.v / 100} hundreds` : c.place === 1 ? `${c.v / 10} tens` : c.place === 3 ? `${c.v / 1000} thousands` : `${c.v} ones`}, so it is coloured as ${PLACE[c.place]}.`; }
            else if (hiRow >= 0) { const vb = pl.pb[hiRow][0]; say = `This row of cells is ${p.a} × ${vb} = ${p.a * vb}: exactly one row of the column method.`; }
            else say = `Both ways give ${p.a * p.b}. The column method is the area model written compactly.`;
        } else say = `Each row of cells is one row of the column method; adding all the cells gives ${p.a} × ${p.b} = ${p.a * p.b}.`;
        s += caption(20, H - 62, say, { n: 78 });
        s += chipRow(20, H - 36, [['view:array', 'array', false]].filter(() => p.a <= 12 && p.b <= 12));
        return svgWrap(id, W, H, s, label || `${p.a} × ${p.b} as an area`);
    }

    /* ================================================================ share_divide */
    function sharePlan(a, b) {
        const D = digitsOf(a), n = D.length, items = [], marks = { q: [], win: [], ex: [], left: [] };
        const mk = (p, x, y, op = 1) => { const it = { p, kf: [[0, x, y, op]] }; items.push(it); return it; };
        const cols = Math.min(b, 3), plateW = 200, plateH = 84;
        const L = { colX: [470, 320, 170, 20], poolY: 70, plate: k => [20 + (k % cols) * (plateW + 10), 270 + Math.floor(k / cols) * (plateH + 10)], plateW, plateH, rows: Math.ceil(b / 3) };
        const poolSlot = (p, k) => [L.colX[p] + 14 + (k % 7) * 20, L.poolY + 14 + Math.floor(k / 7) * 20];
        const plateSlot = (k, p, j) => { const [x, y] = L.plate(k); return [x + 12 + (2 - p) * 64 + (j % 3) * 17, y + 26 + Math.floor(j / 3) * 17]; };
        const pool = [[], [], [], []];
        for (let p = 0; p < n; p++) for (let k = 0; k < D[p]; k++) pool[p].push(mk(p, ...poolSlot(p, k)));
        let t = 0.8;
        const qd = [];
        for (let p = n - 1; p >= 0; p--) {
            const t0 = t, cnt = pool[p].length, q = Math.floor(cnt / b), give = q * b, dt = give ? Math.min(0.22, 2.0 / give) : 0;
            pool[p].slice(0, give).forEach((it, i) => { const k = i % b, j = Math.floor(i / b); glide(it, t + i * dt, t + i * dt + 0.6, ...plateSlot(k, p, j)); });
            t += give ? give * dt + 0.7 : 0.4;
            qd[p] = q;
            marks.q.push({ p, q, cnt, t });
            const left = pool[p].slice(give);
            left.forEach((it, i) => glide(it, t - 0.3, t + 0.3, ...poolSlot(p, i)));
            if (left.length) t += 0.4;
            pool[p] = [];
            if (left.length && p > 0) {   // exchange each leftover for ten of the next place
                marks.left.push({ p, n: left.length, t0: t, t1: t + 0.5 });
                const kids = [];
                left.forEach((it, i) => {
                    const [x, y] = last(it).slice(1);
                    go(it, t + 0.5, x, y, 1); go(it, t + 1.0, x, y, 0);
                    for (let m = 0; m < 10; m++) { const kid = mk(p - 1, x, y, 0); go(kid, t + 0.5, x, y, 0); go(kid, t + 1.0, x, y, 1); kids.push(kid); }
                });
                kids.forEach((kid, i) => glide(kid, t + 1.0, t + 1.8, ...poolSlot(p - 1, pool[p - 1].length + i)));
                pool[p - 1].push(...kids);
                marks.ex.push({ p, n: left.length, t: t + 0.5 });
                t += 2.0;
            } else if (left.length) marks.left.push({ p, n: left.length, t0: t, t1: 1e9 });
            marks.win.push({ p, t0, t1: t });
        }
        return { items, marks, end: t + 1.2, L, q: Math.floor(a / b), r: a % b, n };
    }
    F.register('share_divide', {
        title: 'Division as fair sharing with place-value discs, place by place, beside long division',
        use_when: 'Class 6 division with remainders, and the meaning of every line of long division. The dividend is laid out as '
            + 'discs (100, 10, 1) and shared equally among the groups, hundreds first. What cannot be shared is exchanged for ten '
            + 'discs of the next place (the "bring down" step). The leftover ones are the remainder. Long division fills in beside '
            + 'it: each quotient digit is the number of discs each group got. Dividend up to 999, divisor 2 to 9.',
        subjects: ['Maths'],
        params: {
            a: { type: 'number', min: 1, max: 999, required: true, desc: 'dividend' },
            b: { type: 'number', min: 2, max: 9, required: true, desc: 'divisor: the number of equal groups' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'pool, groups, exchange, quotient, remainder, longdiv',
        example: { a: 156, b: 4 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && (!Number.isInteger(p.a) || !Number.isInteger(p.b))) e.push('a and b must be whole numbers');
            return e;
        },
        controls: () => [{ param: 'a', label: 'share this many', min: 1, max: 999, step: 1 }, { param: 'b', label: 'among this many groups', min: 2, max: 9, step: 1 }],
        animate: { param: 'at', end: p => (p.at == null ? 0 : sharePlan(p.a, p.b).end), label: 't', scroll: true },
        compute(p) { return { a: p.a, b: p.b, quotient: Math.floor(p.a / p.b), remainder: p.a % p.b }; },
        readout(p) {
            const q = Math.floor(p.a / p.b), r = p.a % p.b;
            return [['each group gets', String(q)], ['left over', `${r}${r ? ' (the remainder, less than ' + p.b + ')' : ''}`], ['check', `${p.b} × ${q}${r ? ` + ${r}` : ''} = ${p.a}`, 'good']];
        },
        render(p, id, label) {
            const live = p.at != null, pl = sharePlan(p.a, p.b), t = live ? p.at : pl.end, L = pl.L, W = 640;
            const ldY = 270 + L.rows * (L.plateH + 10) + 20, H = ldY + 250;
            let s = tx(20, 30, `Share ${p.a} equally among ${p.b} groups`, { size: 19, weight: 700 });
            [2, 1, 0].forEach(q => { s += rect(L.colX[q], 50, 146, 190, '#FFFDF5', C.faint, 1) + tx(L.colX[q] + 73, 66 - 20, '', {}) + tx(L.colX[q] + 140, 236, PLACE[q], { size: 13, anchor: 'end', color: PV[q], weight: 700 }); });
            s += tx(L.colX[3] + 60, 140, 'to share', { size: 16, anchor: 'middle', color: C.pencil });
            const cur = pl.marks.win.find(w => t >= w.t0 && t < w.t1);
            if (cur) s += rect(L.colX[cur.p], 50, 146, 190, C.hi, null);
            for (let k = 0; k < p.b; k++) { const [x, y] = L.plate(k); s += rect(x, y, L.plateW, L.plateH, '#FFFFFF', C.ink, 1.2, ' rx="10"') + tx(x + 8, y + 16, `group ${k + 1}`, { size: 12, color: C.pencil }); }
            let ds = '';
            pl.items.forEach(it => { const q = itemAt(it, t); ds += disc(it.p, q[1], q[2], 8, q[3]); });
            s += `<g data-figpart="${id}:groups">${ds}</g>`;
            pl.marks.ex.forEach(m => { if (t >= m.t && t < m.t + 1.4) s += tx(L.colX[m.p] + 73, 225, `${m.n} × ${10 ** m.p} → ${m.n * 10} × ${10 ** (m.p - 1)}`, { size: 14, anchor: 'middle', weight: 700, color: C.bad }); });
            // long division, quotient on top, written as the sharing goes
            const D = String(p.a).split('').map(Number), n = D.length, cx = 300, dw = 26, top = ldY + 40;
            let ld = tx(20, ldY + 10, 'long division', { size: 15, color: C.pencil });
            ld += tx(cx - 24, top + 40, String(p.b), { size: 26, anchor: 'end', weight: 700 }) + `<path d="M${cx - 14},${top + 50} q10,-22 0,-44 h${n * dw + 16}" style="fill:none;stroke:${C.ink}" stroke-width="2"/>`;
            D.forEach((d, i) => { ld += tx(cx + 6 + i * dw, top + 40, String(d), { size: 26, anchor: 'middle', weight: 700, color: PV[n - 1 - i] }); });
            let started = false, rowY = top + 72, remShown = 0, rem = 0;
            for (let i = 0; i < n; i++) {
                const p_ = n - 1 - i, m = pl.marks.q.find(x => x.p === p_);
                const cntHere = rem * 10 + D[i];
                if (!m || (live && t < m.t)) break;
                if (m.q > 0) started = true;
                if (started) ld += tx(cx + 6 + i * dw, top - 2, String(m.q), { size: 26, anchor: 'middle', weight: 700, color: PV[p_] });
                if (started) {
                    const used = m.q * p.b, left = cntHere - used;
                    ld += tx(cx + 6 + i * dw + 8, rowY, `−${used}`, { size: 20, anchor: 'end', weight: 700, color: C.pencil }) + line(cx - 20 + i * dw - 10, rowY + 6, cx + 18 + i * dw, rowY + 6, C.pencil, 1.2);
                    ld += i < n - 1 ? `<text x="${num(cx + 6 + i * dw + 8 + dw, 1)}" y="${num(rowY + 26, 1)}" font-size="20" text-anchor="end" font-weight="700"><tspan style="fill:${PV[p_]}">${left || ''}</tspan><tspan style="fill:${PV[p_ - 1]}">${D[i + 1]}</tspan></text>`
                        : tx(cx + 6 + i * dw + 8, rowY + 26, String(left), { size: 20, anchor: 'end', weight: 700, color: C.bad });
                    rowY += 52;
                }
                rem = cntHere - m.q * p.b; remShown = i;
            }
            s += `<g data-figpart="${id}:longdiv">${ld}</g>`;
            const done = t >= pl.end - 1.1;
            let say;
            if (!live || done) say = `Each group gets ${pl.q}${pl.r ? ` and ${pl.r} ${pl.r === 1 ? 'is' : 'are'} left over (the remainder)` : ', nothing left over'}. Check: ${p.b} × ${pl.q}${pl.r ? ` + ${pl.r}` : ''} = ${p.a}.`;
            else if (cur) {
                const m = pl.marks.q.find(x => x.p === cur.p), place = PLACE[cur.p];
                say = m.q ? `${m.cnt} ${place} shared among ${p.b}: ${m.q} each (${p.b} × ${m.q} = ${m.q * p.b}), ${m.cnt - m.q * p.b} left.` : `${m.cnt} ${place} cannot be shared among ${p.b}: each gets 0 ${place}.`;
                if (m.cnt - m.q * p.b && cur.p > 0) say += ` Exchange ${m.cnt - m.q * p.b} ${place} for ${(m.cnt - m.q * p.b) * 10} ${PLACE[cur.p - 1]}.`;
            } else say = 'Share the biggest discs first: hundreds, then tens, then ones.';
            s += caption(20, H - 34, say, { n: 76 });
            return svgWrap(id, W, H, s, label || `${p.a} ÷ ${p.b} by sharing`);
        }
    });

    /* ================================================================ equation_steps */
    // the equation-motion engine (frontend/shared/eqmotion.js) as a figure for notes: Play moves each piece across "="
    // exactly as scrolling does on the solution page. 1.6 s of play per move.
    const EQ = () => root.QXEqMotion || (inNode ? require('../shared/eqmotion.js') : null);
    const EQ_SEC = 1.6;
    F.register('equation_steps', {
        title: 'Solving an equation or simplifying a fraction by moving its pieces',
        use_when: 'Class 6–8 equations and rearranging any formula (v = u + at for t): a term crosses "=" and its sign turns '
            + 'into its partner as it passes; a factor crosses as ÷ with a fraction bar unrolling under the whole other side; '
            + 'with blocked: true, a factor first tries to leave while another term still holds it, and snaps back. No rule is '
            + 'written: the motion shows it. Numbers are worked out as soon as a side is all numbers. A fraction alone '
            + '("12/18", "6ab/3b", "(2+3)/2") is simplified: shared factors light up in one colour and cancel, a number cracks '
            + 'into factors when needed, a factor inside a sum is held back. strategy "decimal" never cancels 10, 100 or 1000 '
            + 'below the bar: it scales the bottom up to one and writes the decimal (2/10 → 0.2, 3/4 → 75/100 → 0.75). An '
            + 'improper fraction first becomes a mixed number: the top breaks into copies of the bottom, each copy over the '
            + 'bottom cancels to 1, and only the proper part is turned into a decimal (7/3 → 2⅓ → 2 + 0.3̄ → 2.3̄). mixed: true '
            + 'stops at the mixed number in a fraction question.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            equation: { type: 'string', required: true, desc: 'e.g. "x + 7 = 12", "ab + c = d", "v = u + at", or a fraction "12/18"' },
            strategy: { type: 'string', enum: ['fraction', 'decimal'], desc: 'how numbers are simplified (default fraction)' },
            solve: { type: 'string', desc: 'the letter to find (default x)' },
            blocked: { type: 'boolean', desc: 'show a factor trying to leave too early' },
            mixed: { type: 'boolean', desc: 'end an improper fraction as a mixed number (fraction questions)' },
            at: { type: 'number', min: 0, desc: `Play time, s (${EQ_SEC} s per move)` }
        },
        parts: 'equation',
        example: { equation: 'ab + c = d', solve: 'a', blocked: true },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length) { try { if (!EQ()) e.push('needs shared/eqmotion.js loaded'); else EQ().plan(p.equation, { solve: p.solve, blocked: p.blocked, strategy: p.strategy, mixed: p.mixed }); } catch (err) { e.push(err.message); } }
            return e;
        },
        animate: { param: 'at', end: p => (p.at == null ? 0 : EQ().plan(p.equation, { solve: p.solve, blocked: p.blocked, strategy: p.strategy, mixed: p.mixed }).moves.length * EQ_SEC), label: 't', scroll: true },
        compute(p) { const P = EQ().plan(p.equation, { solve: p.solve, blocked: p.blocked, strategy: p.strategy, mixed: p.mixed }); return { moves: P.moves.map(m => m.kind), steps: P.states.length }; },
        render(p, id, label) {
            const P = EQ().plan(p.equation, { solve: p.solve, blocked: p.blocked, strategy: p.strategy, mixed: p.mixed });
            const prog = p.at == null ? P.moves.length : p.at / EQ_SEC;
            return EQ().svg(P, prog).replace('<svg ', `<svg data-fig="${esc(id)}" aria-label="${esc(label || p.equation)}" `).replace(' aria-label="equation"', '');
        }
    });

    /* ================================================================ long_division */
    // long division past the point (frontend/shared/longdiv.js): remainders as coloured chips, a repeat loops back and
    // the bar is drawn. 1.4 s of play per step.
    const LD = () => root.QXLongDiv || (inNode ? require('../shared/longdiv.js') : null);
    const LD_SEC = 1.4;
    F.register('long_division', {
        title: 'Long division past the decimal point: watch the remainders come back',
        use_when: 'Class 7–9 decimals and rational numbers: a fraction or a division written as a decimal (3 ÷ 8 = 0.375, '
            + '7 ÷ 3 = 2.3̄, 1 ÷ 7 = 0.1̄42857̄). Zeros appear after the point as they are brought down. Every remainder after the '
            + 'point is a coloured chip in a trail, and the quotient digit it makes has the same colour; when a remainder comes '
            + 'back, the two chips light up and an arrow loops back, the bar is drawn over the digits that will repeat and ghost '
            + 'copies run on. A remainder of 0 turns green and the division stops. Dividend up to 9999, divisor 2 to 99.',
        subjects: ['Maths'],
        params: {
            a: { type: 'number', min: 0, max: 9999, required: true, desc: 'dividend (the top of the fraction)' },
            b: { type: 'number', min: 2, max: 99, required: true, desc: 'divisor (the bottom)' },
            places: { type: 'number', min: 1, max: 10, desc: 'most digits after the point (default 8)' },
            at: { type: 'number', min: 0, desc: `Play time, s (${LD_SEC} s per step)` }
        },
        parts: 'division',
        example: { a: 1, b: 7 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && (!Number.isInteger(p.a) || !Number.isInteger(p.b))) e.push('a and b must be whole numbers');
            if (!e.length && !LD()) e.push('needs shared/longdiv.js loaded');
            return e;
        },
        controls: () => [{ param: 'a', label: 'divide', min: 0, max: 9999, step: 1 }, { param: 'b', label: 'by', min: 2, max: 99, step: 1 }],
        animate: { param: 'at', end: p => (p.at == null ? 0 : LD().plan(p.a, p.b, { places: p.places }).units.length * LD_SEC), label: 't', scroll: true },
        compute(p) {
            const P = LD().plan(p.a, p.b, { places: p.places }), r = LD().recurring(p.a, p.b);
            return { whole: P.intQ, digits: P.dec.join(''), repeats: r.rep, before_repeat: r.pre, stops: !r.rep };
        },
        readout(p) {
            const r = LD().recurring(p.a, p.b), d = r.pre + r.rep;
            return [['answer', `${r.int}${d ? '.' + r.pre + (r.rep ? `(${r.rep}) repeating` : '') : ''}`], ['check', `${p.b} × ${r.int}${d ? '.' + d : ''}${r.rep ? '…' : ''} ${r.rep ? '≈' : '='} ${p.a}`, 'good']];
        },
        render(p, id, label) {
            const P = LD().plan(p.a, p.b, { places: p.places });
            const prog = p.at == null ? P.units.length : p.at / LD_SEC;
            return LD().svg(P, prog).replace('<svg ', `<svg data-fig="${esc(id)}" `).replace(/ aria-label="[^"]*"/, ` aria-label="${esc(label || `${p.a} ÷ ${p.b}`)}"`);
        }
    });

    F.math = { words, digitsOf, PV, PVF, plans: { addPlan, subPlan, sharePlan, areaPlan, linePlan },
        // the drawing kit, for the later maths packs (figures-math2.js)
        kit: { C, PV, PVF, FONT, clamp, lerp, ease, lu, tx, rect, line, svgWrap, colorNum, chipRow, wrap, caption, itemAt, go, glide, last } };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
