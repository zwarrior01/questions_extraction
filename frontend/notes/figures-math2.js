/* ==========================================================================
   Maths figure tools, Phase 2 (QXFigures pack). Load after figures-math.js: it reuses that file's drawing kit and the
   same colour language. As before, nothing states a rule: the picture moves so the reason can be seen.

     number_names   a large number with its commas, places, periods and name, Indian or international; the toggle slides
                    the commas and regroups the periods while the digits stay where they are
     integer_ops    adding and subtracting integers with + and − counters (a + and a − together make nothing, so they
                    vanish as a pair; to take away what is not there, pairs of nothing are added first), or as a walk on
                    the number line (subtracting turns the walker around; a negative number walks backwards)
     factor_tree    a number split into factors until only primes are left; every prime has its own colour, the primes
                    drop into a row and gather into powers
     hcf_lcm        the primes of two numbers in two overlapping circles: the shared ones meet in the middle (HCF), all
                    of them together make the LCM
     fraction_bar   fraction strips: equivalent fractions (every part cut into k), comparing and adding or subtracting by
                    cutting both strips into the same size of part
   ========================================================================== */
(function (root) {
    'use strict';
    const inNode = typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined';
    const F = root.QXFigures || (inNode ? require('./figures.js') : null);
    if (!F || !F.math || !F.math.kit) throw new Error('figures-math2.js needs figures-math.js loaded first');
    const { esc, num, checkParams } = F.kit;
    const { C, clamp, lerp, ease, tx, rect, line, svgWrap, chipRow, caption, itemAt, go, glide, last } = F.math.kit;
    const ph = (t, a, b) => ease((t - a) / (b - a));
    const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a || 1; };
    const lcm = (a, b) => a / gcd(a, b) * b;
    const PAIR = '#0E9F8E', PAIRBG = '#CCF2EC', POS = ['#BBF7D0', '#1F8A4C'], NEG = ['#FECACA', '#C2402F'];
    const op2 = v => (v < 1 ? ` opacity="${num(Math.max(0, v), 2)}"` : '');
    // a line of coloured pieces: [[text, colour], …] → one <text> with tspans
    const spans = (x, y, parts, o = {}) => `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${o.size || 20}"${o.anchor ? ` text-anchor="${o.anchor}"` : ''}${o.weight ? ` font-weight="${o.weight}"` : ''}${op2(o.op == null ? 1 : o.op)}>${parts.map(([t, c]) => `<tspan style="fill:${c || C.ink}">${esc(t)}</tspan>`).join('')}</text>`;
    // wrap coloured words into lines of about n characters
    function wrapParts(parts, n) {
        const lines = [[]];
        let len = 0;
        parts.forEach(([t, c]) => t.split(' ').filter(Boolean).forEach(w => {
            if (len && len + w.length + 1 > n) { lines.push([]); len = 0; }
            lines[lines.length - 1].push([(len ? ' ' : '') + w, c]); len += w.length + 1;
        }));
        return lines;
    }

    /* ================================================================ number_names */
    const W1 = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
    const W10 = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
    const w2 = n => (n < 20 ? W1[n] : W10[Math.floor(n / 10)] + (n % 10 ? '-' + W1[n % 10] : ''));
    const w3 = n => [Math.floor(n / 100) ? `${W1[Math.floor(n / 100)]} hundred` : '', n % 100 ? w2(n % 100) : ''].filter(Boolean).join(' ');
    const PER_COL = ['#1F8A4C', '#2F5BB7', '#C2402F', '#7C3AED'];
    const PER_FILL = ['#DCFCE7', '#DBEAFE', '#FEE2E2', '#EDE9FE'];
    const SYS = {
        indian: {
            name: 'Indian system', periods: ['ones', 'thousands', 'lakhs', 'crores'],
            period: i => (i < 3 ? 0 : Math.min(3, 1 + Math.floor((i - 3) / 2))), comma: i => i >= 3 && (i - 3) % 2 === 0,
            abbr: ['O', 'T', 'H', 'Th', 'TTh', 'L', 'TL', 'C', 'TC'],
            chunks: n => [[Math.floor(n / 1e7), 'crore', 3], [Math.floor(n / 1e5) % 100, 'lakh', 2], [Math.floor(n / 1e3) % 100, 'thousand', 1], [n % 1000, '', 0]]
        },
        international: {
            name: 'International system', periods: ['ones', 'thousands', 'millions', 'billions'],
            period: i => Math.min(3, Math.floor(i / 3)), comma: i => i >= 3 && i % 3 === 0,
            abbr: ['O', 'T', 'H', 'Th', 'TTh', 'HTh', 'M', 'TM', 'HM'],
            chunks: n => [[Math.floor(n / 1e9), 'billion', 3], [Math.floor(n / 1e6) % 1000, 'million', 2], [Math.floor(n / 1e3) % 1000, 'thousand', 1], [n % 1000, '', 0]]
        }
    };
    const nameParts = (n, sys) => (n === 0 ? [['zero', PER_COL[0]]] : SYS[sys].chunks(n).filter(([v]) => v).map(([v, w, k]) => [`${w3(v)}${w ? ' ' + w : ''} `, PER_COL[k]]));
    const withCommas = (n, sys) => { const s = String(n); let out = ''; for (let j = 0; j < s.length; j++) { const i = s.length - 1 - j; out += s[j]; if (i > 0 && SYS[sys].comma(i)) out += ','; } return out; };
    const NN_END = 3.2;
    F.register('number_names', {
        title: 'Large numbers: commas, places, periods and the number name, in the Indian or the international system',
        use_when: 'Class 6–8 large numbers. The digits stay put; the toggle (or Play) slides the commas to their places in '
            + 'the other system and regroups the periods (ones, thousands, lakhs, crores ↔ ones, thousands, millions), with '
            + 'each period in its own colour on the digits, the place chart, the brackets and the number name. 0 to 999,999,999.',
        subjects: ['Maths'],
        params: {
            n: { type: 'number', min: 0, max: 999999999, required: true, desc: 'the number' },
            system: { type: 'string', enum: ['indian', 'international'], desc: 'which system to show (default indian)' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${NN_END}): slides into the other system` }
        },
        parts: 'digits, chart, periods, name',
        example: { n: 123456789 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && !Number.isInteger(p.n)) e.push('n must be a whole number');
            return e;
        },
        controls: () => [{ param: 'n', label: 'the number', min: 0, max: 999999999, step: 1 }],
        animate: { param: 'at', end: p => (p.at != null ? NN_END : 0), label: 't', scroll: true },
        tappable: () => true,
        act(p, a) { const [k, v] = a.split(':'); return k === 'sys' ? Object.assign({}, p, { system: v, at: undefined }) : null; },
        compute(p) {
            return { indian: withCommas(p.n, 'indian'), international: withCommas(p.n, 'international'),
                indian_words: nameParts(p.n, 'indian').map(x => x[0]).join('').trim(), international_words: nameParts(p.n, 'international').map(x => x[0]).join('').trim() };
        },
        readout(p) { const f = this.compute(p); return [['Indian', `${f.indian}: ${f.indian_words}`], ['International', `${f.international}: ${f.international_words}`]]; },
        render(p, id, label) {
            const W = 640, H = 430, s = String(p.n), L = s.length, live = p.at != null;
            const m0 = p.system === 'international' ? 1 : 0;
            const mix = !live ? m0 : lerp(m0, 1 - m0, ph(p.at, 1, 2.4));
            const I = SYS.indian, N = SYS.international, oI = clamp(1 - 2 * mix, 0, 1), oN = clamp(2 * mix - 1, 0, 1);
            const dw = Math.min(54, (W - 70) / (L + 1.4)), gw = dw * 0.45, size = dw * 0.98;
            const gap = i => (i > 0 ? lerp(I.comma(i) ? gw : 0, N.comma(i) ? gw : 0, mix) : 0);
            let total = 0;
            for (let i = 0; i < L; i++) total += dw + gap(i);
            const xs = [], commas = [];
            let x = (W - total) / 2;
            for (let j = 0; j < L; j++) { const i = L - 1 - j; xs[i] = x + dw / 2; x += dw; if (gap(i) > 0.5) commas.push([x + gap(i) / 2, gap(i) / gw]); x += gap(i); }
            let g = '';
            const title = (o, sys) => tx(W / 2, 44, SYS[sys].name, { size: 24, anchor: 'middle', weight: 700, opacity: o });
            g += title(oI, 'indian') + title(oN, 'international');
            // digits, coloured by their period in each system (cross-fading as the periods regroup)
            const DY = 128;
            for (let i = 0; i < L; i++) {
                const ci = PER_COL[I.period(i)], cn = PER_COL[N.period(i)], d = s[L - 1 - i];
                if (ci === cn) g += tx(xs[i], DY, d, { size, anchor: 'middle', weight: 700, color: ci });
                else g += tx(xs[i], DY, d, { size, anchor: 'middle', weight: 700, color: ci, opacity: 1 - mix }) + tx(xs[i], DY, d, { size, anchor: 'middle', weight: 700, color: cn, opacity: mix });
            }
            commas.forEach(([cx, o]) => { g += tx(cx, DY + 4, ',', { size, anchor: 'middle', weight: 700, color: C.ink, opacity: o }); });
            // the place chart under the digits
            const CY = DY + 22, cw = dw - 4;
            for (let i = 0; i < L; i++) {
                [[I, oI], [N, oN]].forEach(([S, o]) => {
                    if (o <= 0.01) return;
                    const k = S.period(i);
                    g += `<g${op2(o)}>${rect(xs[i] - cw / 2, CY, cw, 30, PER_FILL[k], PER_COL[k], 1, ' rx="5"')}${tx(xs[i], CY + 21, S.abbr[i] || '', { size: Math.min(15, cw * 0.42), anchor: 'middle', weight: 700, color: PER_COL[k] })}</g>`;
                });
            }
            // period brackets and names
            const BY = CY + 48;
            [[I, oI], [N, oN]].forEach(([S, o]) => {
                if (o <= 0.01) return;
                for (let k = 0; k < 4; k++) {
                    const is = [...Array(L).keys()].filter(i => S.period(i) === k);
                    if (!is.length) continue;
                    const xl = xs[Math.max(...is)] - cw / 2, xr = xs[Math.min(...is)] + cw / 2, col = PER_COL[k];
                    g += `<g${op2(o)}><path d="M${num(xl, 1)},${BY - 6} v6 H${num(xr, 1)} v-6" style="fill:none;stroke:${col}" stroke-width="2"/>${tx((xl + xr) / 2, BY + 22, S.periods[k], { size: 18, anchor: 'middle', weight: 700, color: col })}</g>`;
                }
            });
            // the number name, each period's words in its colour
            const NY = BY + 74;
            [['indian', oI], ['international', oN]].forEach(([sys, o]) => {
                if (o <= 0.01) return;
                wrapParts(nameParts(p.n, sys), 52).forEach((ln, r) => { g += spans(W / 2, NY + r * 28, ln, { size: 21, anchor: 'middle', weight: 700, op: o }); });
            });
            // how the two systems meet, for the sizes this number reaches
            const facts = [[1e5, '1 lakh = 100 thousand'], [1e6, '10 lakh = 1 million'], [1e7, '1 crore = 10 million'], [1e8, '10 crore = 100 million']].filter(([v]) => p.n >= v).map(f => f[1]);
            if (facts.length) g += tx(W / 2, H - 58, facts.join('  ·  '), { size: 17, anchor: 'middle', color: C.pencil });
            g += chipRow(20, H - 40, [['sys:indian', 'Indian', mix < 0.5], ['sys:international', 'International', mix >= 0.5]]);
            return svgWrap(id, W, H, g, label || `${p.n} in words`);
        }
    });

    /* ================================================================ integer_ops */
    // counters: + on the top lane, − on the bottom lane, so a + and a − in one column are a pair that makes 0
    const IC = { col: k => 60 + k * 34, rowP: 104, rowN: 164, tray: 262, r: 13 };
    function intPlan(a, b, op) {
        const items = [], marks = { zp: [], pairs: [], take: [], phase: [] };
        const mk = (s, x, y, o = 1) => { const it = { s, kf: [[0, x, y, o]] }; items.push(it); return it; };
        const P = [], N = [];
        for (let k = 0; k < Math.abs(a); k++) (a > 0 ? P : N).push(mk(a > 0 ? 1 : -1, IC.col(k), a > 0 ? IC.rowP : IC.rowN));
        const pack = (t, t2) => { P.forEach((it, k) => glide(it, t, t2, IC.col(k), IC.rowP)); N.forEach((it, k) => glide(it, t, t2, IC.col(k), IC.rowN)); };
        let t = 0.8;
        const sb = Math.sign(b), nb = Math.abs(b);
        if (op === 'add' && nb) {
            const inc = [];
            for (let k = 0; k < nb; k++) { const it = mk(sb, IC.col(k), IC.tray, 0); go(it, t + k * 0.05, IC.col(k), IC.tray, 0); go(it, t + k * 0.05 + 0.4, IC.col(k), IC.tray, 1); inc.push(it); }
            marks.phase.push({ t0: t, t1: t + 0.8, say: 'bring' });
            t += 0.9;
            const arr = sb > 0 ? P : N;
            inc.forEach((it, k) => { glide(it, t + k * 0.06, t + k * 0.06 + 0.7, IC.col(arr.length), sb > 0 ? IC.rowP : IC.rowN); arr.push(it); });
            t += 0.8 + nb * 0.06;
            marks.phase.push({ t0: t - 0.8, t1: t, say: 'join' });
        } else if (nb) {
            const arr = sb > 0 ? P : N, need = nb - arr.length;
            if (need > 0) {
                // nothing is there to take away: add pairs that make 0
                const c0 = Math.max(P.length, N.length), mid = (IC.rowP + IC.rowN) / 2;
                for (let k = 0; k < need; k++) {
                    const c = IC.col(c0 + k), tp = mk(1, c, mid, 0), tn = mk(-1, c, mid, 0), tk = t + k * 0.12;
                    [tp, tn].forEach(it => { go(it, tk, c, mid, 0); go(it, tk + 0.3, c, mid, 1); it.zp = [tk, tk + 1.4]; });
                    glide(tp, tk + 0.3, tk + 0.9, c, IC.rowP); glide(tn, tk + 0.3, tk + 0.9, c, IC.rowN);
                    P.push(tp); N.push(tn);
                }
                marks.zp.push({ t0: t, t1: t + 1.0 + need * 0.12, n: need });
                t += 1.2 + need * 0.12;
            }
            // take away from the right-hand end
            const gone = arr.splice(arr.length - nb, nb);
            gone.forEach((it, k) => { const [x] = last(it).slice(1); glide(it, t + k * 0.05, t + k * 0.05 + 0.7, x, IC.tray); go(it, t + k * 0.05 + 1.2, x, IC.tray + 10, 0); it.taken = t; });
            marks.take.push({ t0: t, t1: t + 1.3, n: nb });
            t += 1.4;
            if (P.length || N.length) { pack(t, t + 0.6); t += 0.7; }
        }
        const np = Math.min(P.length, N.length);
        if (np) {
            pack(t, t + 0.6); t += 0.7;
            const pp = P.splice(0, np), nn = N.splice(0, np);
            [...pp, ...nn].forEach(it => { it.pair = [t, t + 1.1]; const [x, y] = last(it).slice(1); go(it, t + 0.6, x, (IC.rowP + IC.rowN) / 2 + (it.s > 0 ? -12 : 12), 1); go(it, t + 1.1, x, (IC.rowP + IC.rowN) / 2, 0); });
            marks.pairs.push({ t0: t, t1: t + 1.1, n: np });
            t += 1.3;
            pack(t, t + 0.6); t += 0.7;
        }
        return { items, marks, end: t + 0.6, r: op === 'add' ? a + b : a - b };
    }
    function counter(x, y, s, o = 1, ring = 0) {
        if (o <= 0.01) return '';
        const [f, k] = s > 0 ? POS : NEG;
        return `<g${op2(o)}>${ring > 0.01 ? `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${IC.r + 5}" style="fill:${PAIRBG};stroke:${PAIR}" stroke-width="2"${op2(ring)}/>` : ''}<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${IC.r}" style="fill:${f};stroke:${k}" stroke-width="2"/>${tx(x, y + 7, s > 0 ? '+' : '−', { size: 21, anchor: 'middle', weight: 700, color: k })}</g>`;
    }
    const signed = v => (v < 0 ? `(−${-v})` : String(v));
    const sCol = v => (v > 0 ? POS[1] : v < 0 ? NEG[1] : C.ink);
    function linePlanInt(a, b, op) {
        const turn = op === 'subtract', back = b < 0, nb = Math.abs(b);
        const t0 = 0.8, tTurn = turn ? 1.0 : 0, tw = t0 + tTurn + 0.3;
        return { turn, back, nb, t0, tTurn, tw, end: tw + nb * 0.55 + 1.0, dir: (turn ? -1 : 1) * (back ? -1 : 1) };
    }
    F.register('integer_ops', {
        title: 'Adding and subtracting integers with + and − counters, or as a walk on the number line',
        use_when: 'Class 6–7 integers. Counters: a + and a − together make 0, so they meet and vanish as a pair; to take '
            + 'away counters that are not there, pairs that make 0 appear first (this is why 2 − 5 and 3 − (−4) work). Line: '
            + 'the walker starts at the first number facing the + side; subtracting turns it around; a negative number makes '
            + 'it walk backwards, so subtracting a negative walks forwards. −12 to 12.',
        subjects: ['Maths'],
        params: {
            a: { type: 'number', min: -12, max: 12, required: true, desc: 'the first number' },
            b: { type: 'number', min: -12, max: 12, required: true, desc: 'the second number' },
            op: { type: 'string', enum: ['add', 'subtract'], required: true, desc: 'a + b or a − b' },
            view: { type: 'string', enum: ['counters', 'line'], desc: 'counters (default) or number line' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'counters, pairs, line, walker',
        example: { a: 3, b: -5, op: 'subtract' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && (!Number.isInteger(p.a) || !Number.isInteger(p.b))) e.push('a and b must be whole numbers');
            return e;
        },
        controls: () => [{ param: 'a', label: 'first number', min: -12, max: 12, step: 1 }, { param: 'b', label: 'second number', min: -12, max: 12, step: 1 }],
        animate: { param: 'at', end: p => (p.at == null ? 0 : (p.view === 'line' ? linePlanInt(p.a, p.b, p.op) : intPlan(p.a, p.b, p.op)).end), label: 't', scroll: true },
        tappable: () => true,
        act(p, a) { const [k, v] = a.split(':'); return k === 'view' || k === 'op' ? Object.assign({}, p, { [k]: v, at: undefined }) : null; },
        compute(p) { return { result: p.op === 'add' ? p.a + p.b : p.a - p.b }; },
        readout(p) { const r = this.compute(p).result; return [['answer', `${signed(p.a)} ${p.op === 'add' ? '+' : '−'} ${signed(p.b)} = ${r}`, 'good']]; },
        render(p, id, label) {
            const W = 640, H = 380, live = p.at != null, r = p.op === 'add' ? p.a + p.b : p.a - p.b, sym = p.op === 'add' ? ' + ' : ' − ';
            const head = (o = 1) => spans(20, 34, [[signed(p.a), sCol(p.a)], [sym, C.ink], [signed(p.b), sCol(p.b)]], { size: 26, weight: 700, op: o });
            let g = head(), say = '';
            if (p.view === 'line') {
                const pl = linePlanInt(p.a, p.b, p.op), t = live ? p.at : pl.end;
                const lo = Math.min(p.a, r, 0) - 2, hi = Math.max(p.a, r, 0) + 2, X = v => 40 + (v - lo) * (W - 80) / (hi - lo), LY = 200;
                g += line(30, LY, W - 30, LY, C.ink, 2);
                g += `<path d="M${W - 30},${LY} l-10,-6 v12 z" style="fill:${C.ink}"/><path d="M30,${LY} l10,-6 v12 z" style="fill:${C.ink}"/>`;
                for (let v = lo; v <= hi; v++) g += line(X(v), LY - 7, X(v), LY + 7, C.ink, 1.5) + tx(X(v), LY + 30, v < 0 ? `−${-v}` : String(v), { size: 16, anchor: 'middle', weight: v === 0 ? 700 : null, color: v < 0 ? NEG[1] : v > 0 ? POS[1] : C.ink });
                // hops so far
                const steps = clamp((t - pl.tw) / 0.55, 0, pl.nb);
                for (let k = 0; k < Math.ceil(steps); k++) {
                    const f = Math.min(1, steps - k), x1 = X(p.a + pl.dir * k), x2 = X(p.a + pl.dir * (k + f)), col = pl.dir > 0 ? POS[1] : NEG[1];
                    g += `<path d="M${num(x1, 1)},${LY - 4} Q${num((x1 + x2) / 2, 1)},${LY - 4 - 46 * f} ${num(x2, 1)},${LY - 4}" style="fill:none;stroke:${col}" stroke-width="2.4"/>`;
                }
                // the walker: a figure on top of the line, its arrow showing which way it faces
                const pos = p.a + pl.dir * steps, wx = X(pos), facing = pl.turn ? lerp(1, -1, ph(t, pl.t0, pl.t0 + pl.tTurn + 0.8)) : 1;
                const walking = t > pl.tw && steps < pl.nb, bob = walking ? Math.abs(Math.sin((t - pl.tw) * Math.PI / 0.55)) * 6 : 0;
                g += `<g transform="translate(${num(wx, 1)},${num(LY - 62 - bob, 1)})"><line x1="0" y1="0" x2="0" y2="52" style="stroke:${C.ink}" stroke-width="2.4"/><g transform="scale(${num(facing, 2)},1)"><path d="M-20,-11 H4 V-19 L24,0 L4,19 V11 H-20 Z" style="fill:#FDE7B0;stroke:#B7791F" stroke-width="2.4" stroke-linejoin="round"/></g></g>`;
                g += tx(X(p.a), LY + 56, 'start', { size: 17, anchor: 'middle', color: C.pencil });
                if (!live || t >= pl.end - 0.9) say = `${signed(p.a)}${sym}${signed(p.b)} = ${r}`;
                else if (t < pl.t0) say = `Start at ${p.a}, facing the + side.`;
                else if (pl.turn && t < pl.tw) say = 'Subtracting: turn around.';
                else say = `${pl.back ? 'A negative number: walk backwards' : 'Walk forwards'} ${pl.nb} step${pl.nb === 1 ? '' : 's'}.`;
                g += tx(20, H - 60, say, { size: 19, weight: 700, color: !live || t >= pl.end - 0.9 ? C.good : C.ink });
                g += chipRow(20, H - 36, [['view:counters', 'counters', false], ['view:line', 'number line', true]]);
                return svgWrap(id, W, H, g, label || `${p.a}${sym}${p.b} on the number line`);
            }
            const pl = intPlan(p.a, p.b, p.op), t = live ? p.at : pl.end;
            g += rect(30, 76, W - 60, 120, '#FFFDF5', C.faint, 1, ' rx="12"') + line(40, 134, W - 40, 134, C.faint, 1, '4 5');
            g += tx(W - 44, 96, '+ side', { size: 16, anchor: 'end', color: POS[1] }) + tx(W - 44, 188, '− side', { size: 16, anchor: 'end', color: NEG[1] });
            const zp = pl.marks.zp.find(m => t >= m.t0 && t < m.t1 + 0.4), pr = pl.marks.pairs.find(m => t >= m.t0 && t < m.t1 + 0.2), tk = pl.marks.take.find(m => t >= m.t0 - 0.1 && t < m.t1 + 0.3);
            if (tk || pl.marks.take.length) g += tx(30, IC.tray - 24, p.op === 'subtract' && pl.marks.take.length ? 'taken away' : '', { size: 17, color: C.pencil, opacity: tk ? 1 : 0 });
            if (p.op === 'add' && p.b) g += tx(30, IC.tray - 24, `bring ${signed(p.b)}`, { size: 17, color: C.pencil, opacity: clamp(1 - (t - pl.marks.phase[0].t1) / 0.6, 0, 1) });
            pl.items.forEach(it => {
                const q = itemAt(it, t);
                const ring = it.pair && t >= it.pair[0] ? Math.sin(clamp((t - it.pair[0]) / (it.pair[1] - it.pair[0]), 0, 1) * Math.PI) : it.zp && t >= it.zp[0] ? Math.sin(clamp((t - it.zp[0]) / (it.zp[1] - it.zp[0]), 0, 1) * Math.PI) : 0;
                g += counter(q[1], q[2], it.s, q[3], ring);
            });
            const done = !live || t >= pl.end - 0.5;
            if (done) say = '';
            else if (zp) say = `Nothing to take away yet: add ${zp.n} pair${zp.n === 1 ? '' : 's'} that make${zp.n === 1 ? 's' : ''} 0.`;
            else if (tk) say = `Take away ${signed(p.b)}.`;
            else if (pr) say = `A + and a − make 0: ${pr.n} pair${pr.n === 1 ? '' : 's'} vanish${pr.n === 1 ? 'es' : ''}.`;
            if (say) g += tx(20, H - 60, say, { size: 19, weight: 700 });
            else if (done) g += spans(20, H - 60, [[signed(p.a), sCol(p.a)], [sym, C.ink], [signed(p.b), sCol(p.b)], [' = ', C.ink], [String(r).replace('-', '−'), sCol(r)]], { size: 22, weight: 700 });
            g += chipRow(20, H - 36, [['view:counters', 'counters', true], ['view:line', 'number line', false]]);
            return svgWrap(id, W, H, g, label || `${p.a}${sym}${p.b} with counters`);
        }
    });

    /* ================================================================ factor_tree and hcf_lcm */
    // every prime keeps one colour in every maths tool that shows primes
    const PRIME_COL = { 2: '#2F5BB7', 3: '#C2402F', 5: '#1F8A4C', 7: '#B7791F', 11: '#7C3AED', 13: '#0E7490', 17: '#BE185D', 19: '#4D7C0F', 23: '#9A3412' };
    const pcol = q => PRIME_COL[q] || '#475569';
    const isPrime = n => { if (n < 2) return false; for (let d = 2; d * d <= n; d++) if (n % d === 0) return false; return true; };
    const primesOf = n => { const out = []; for (let d = 2; d * d <= n; d++) while (n % d === 0) { out.push(d); n /= d; } if (n > 1) out.push(n); return out; };
    // a prime's chip: a circle, stretched into a pill for primes with three or more digits
    const chipW = (q, r = 17) => Math.max(2 * r, String(q).length * r * 0.62 + 12);
    function chip(x, y, q, o = 1, r = 17, ring = 0) {
        if (o <= 0.01) return '';
        const c = pcol(q), w = chipW(q, r), fs = r * (q > 99 ? 0.85 : q > 9 ? 0.95 : 1.15);
        const shape = (pad, style, extra = '') => `<rect x="${num(x - w / 2 - pad, 1)}" y="${num(y - r - pad, 1)}" width="${num(w + 2 * pad, 1)}" height="${num(2 * r + 2 * pad, 1)}" rx="${num(r + pad, 1)}" style="${style}"${extra}/>`;
        return `<g${op2(o)}>${ring > 0.01 ? shape(6, `fill:${PAIRBG};stroke:${PAIR}`, ` stroke-width="2.4"${op2(ring)}`) : ''}${shape(0, `fill:#FFFFFF;stroke:${c}`, ' stroke-width="2.6"')}${tx(x, y + r * 0.36, String(q), { size: fs, anchor: 'middle', weight: 700, color: c })}</g>`;
    }
    // 2 × 2 × 3 → [[2, 2], [3, 1]]
    const powers = ps => { const out = []; ps.forEach(q => { const l = out[out.length - 1]; if (l && l[0] === q) l[1]++; else out.push([q, 1]); }); return out; };
    const SUP = { 1: '', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
    const sup = k => String(k).split('').map(d => '⁰¹²³⁴⁵⁶⁷⁸⁹'[+d]).join('');
    const powParts = ps => { const out = []; powers(ps).forEach(([q, k], i) => { if (i) out.push([' × ', C.ink]); out.push([`${q}${k === 1 ? '' : sup(k)}`, pcol(q)]); }); return out; };
    const prodParts = ps => { const out = []; ps.forEach((q, i) => { if (i) out.push([' × ', C.ink]); out.push([String(q), pcol(q)]); }); return out; };

    function factorTree(n, mode) {
        const build = v => {
            if (v < 4 || isPrime(v)) return { v, prime: isPrime(v) };
            let a = 1;
            if (mode === 'smallest') a = primesOf(v)[0];
            else for (let d = 2; d * d <= v; d++) if (v % d === 0) a = d;   // the split closest to a square
            return { v, kids: [build(a), build(v / a)] };
        };
        const T = build(n), leaves = [];
        let depth = 0;
        const walk = (t, d) => { t.d = d; depth = Math.max(depth, d); if (!t.kids) { leaves.push(t); return; } t.kids.forEach(k => walk(k, d + 1)); };
        walk(T, 0);
        return { T, leaves, depth, primes: primesOf(n) };
    }
    const FT_STEP = 1.0;
    F.register('factor_tree', {
        title: 'Factor tree: split a number until only primes are left, then gather the primes into powers',
        use_when: 'Class 6–7 prime factorisation (and the start of HCF and LCM). Each split writes the number as two factors; '
            + 'primes are ringed in their own colour (2 blue, 3 red, 5 green, 7 amber…) and stop. At the end the primes drop '
            + 'into one row, smallest first, and gather into powers. Tap "split another way": the tree changes, the primes do not.',
        subjects: ['Maths'],
        params: {
            n: { type: 'number', min: 2, max: 999999999, required: true, desc: 'the number (up to 999 999 999)' },
            split: { type: 'string', enum: ['balanced', 'smallest'], desc: 'first split near the square root (default) or by the smallest prime' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'tree, primes, powers',
        example: { n: 360 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && !Number.isInteger(p.n)) e.push('n must be a whole number');
            return e;
        },
        controls: p => [{ param: 'n', label: 'the number', min: 2, max: Math.max(9999, p.n || 0), step: 1 }],
        animate: { param: 'at', end: p => (p.at == null ? 0 : (factorTree(p.n, p.split).depth + 1) * FT_STEP + 3.4), label: 't', scroll: true },
        tappable: () => true,
        act(p, a) { return a === 'split' ? Object.assign({}, p, { split: p.split === 'smallest' ? 'balanced' : 'smallest', at: undefined }) : null; },
        compute(p) { const ps = primesOf(p.n); return { primes: ps, powers: powers(ps).map(([q, k]) => (k > 1 ? `${q}^${k}` : String(q))).join(' × '), prime: isPrime(p.n) }; },
        readout(p) { const ps = primesOf(p.n); return [['primes', `${p.n} = ${ps.join(' × ')}`], ['as powers', powers(ps).map(([q, k]) => `${q}${k === 1 ? '' : sup(k)}`).join(' × '), 'good']]; },
        render(p, id, label) {
            const W = 640, ft = factorTree(p.n, p.split), live = p.at != null;
            const LH = Math.min(72, 420 / (ft.depth + 1)), top = 46, rowY = top + ft.depth * LH + 76, H = rowY + 150;
            const t = live ? p.at : (ft.depth + 1) * FT_STEP + 3.4;
            // each leaf gets room for its chip (a big prime is a wide pill); everything shrinks to fit the width
            const lw = ft.leaves.map(l => Math.max(46, chipW(l.v, 18) + 12)), tot = lw.reduce((a, b) => a + b, 0), sc = Math.min(80 / Math.max(...lw) * 1.5, 1, (W - 40) / tot);
            const lr = Math.min(18, 18 * sc * 1.1);
            let li = 0, lx = (W - tot * sc) / 2;
            const place = n => { if (!n.kids) { n.x = lx + lw[li] * sc / 2; lx += lw[li++] * sc; return n.x; } n.x = (place(n.kids[0]) + place(n.kids[1])) / 2; return n.x; };
            place(ft.T);
            let g = '';
            const appear = d => 0.4 + d * FT_STEP;
            const draw = (n, par) => {
                const y = top + n.d * LH, o = live ? ph(t, appear(n.d), appear(n.d) + 0.5) : 1;
                if (o <= 0) return;
                const yy = par ? lerp(top + par.d * LH, y, o) : y, xx = par ? lerp(par.x, n.x, o) : n.x;
                if (par) g += line(par.x, top + par.d * LH + 12, xx, yy - 22, C.pencil, 1.8, null).replace('/>', `${op2(o)}/>`);
                if (n.prime) g += chip(xx, yy - 6, n.v, o, lr, live ? Math.sin(clamp((t - appear(n.d) - 0.4) / 0.6, 0, 1) * Math.PI) : 0);
                else g += tx(xx, yy, String(n.v), { size: String(n.v).length > 6 ? 21 : 26, anchor: 'middle', weight: 700, opacity: o });
                if (n.kids) n.kids.forEach(k => draw(k, n));
            };
            draw(ft.T, null);
            // the primes drop into one row, smallest first, then gather into powers
            const tRow = (ft.depth + 1) * FT_STEP + 0.3, ps = ft.primes, lead = 30 + (String(p.n).length + 2) * 13 + 22;
            // the row of primes: each chip's own width plus room for the × between
            const cws = ps.map(q => chipW(q, 16) + 18), cs = Math.min(1, (W - 20 - lead) / cws.reduce((a, b) => a + b, 0)), cx0 = [];
            cws.reduce((x, w) => { cx0.push(x + w * cs / 2); return x + w * cs; }, lead - 18 * cs);
            const rx = k => cx0[k], cw = 0;
            void cw;
            const sorted = ft.leaves.filter(l => l.prime).map(l => ({ q: l.v, x: l.x, y: top + l.d * LH - 6 })).sort((u, v) => u.q - v.q || u.x - v.x);
            if (t >= tRow && ps.length <= 14) {   // a very long row (2 × 2 × … 29 times) goes straight to powers
                g += tx(30, rowY + 8, `${p.n} =`, { size: 24, weight: 700, opacity: ph(t, tRow, tRow + 0.5) });
                sorted.forEach((c, k) => {
                    const u = ph(t, tRow + k * 0.08, tRow + k * 0.08 + 0.9);
                    g += chip(lerp(c.x, rx(k), u), lerp(c.y, rowY, u), c.q, 1, 16 * Math.max(0.7, cs));
                    if (k) g += tx((rx(k) + rx(k - 1)) / 2, rowY + 7, '×', { size: 26 * Math.max(0.75, cs), weight: 700, anchor: 'middle', opacity: ph(t, tRow + 0.9, tRow + 1.2) });
                });
            }
            const tPow = tRow + 1.6;
            if (t >= tPow) g += spans(ps.length <= 14 ? lead - 22 : 30, rowY + (ps.length <= 14 ? 62 : 8), [[ps.length <= 14 ? '= ' : `${p.n} = `, C.ink], ...powParts(ps)], { size: 28, weight: 700, op: ph(t, tPow, tPow + 0.6) });
            if (isPrime(p.n)) g += tx(30, H - 50, `${p.n} is prime: it cannot be split.`, { size: 18, weight: 700, color: C.good });
            g += chipRow(20, H - 36, [['split', 'split another way', false]]);
            return svgWrap(id, W, H, g, label || `factor tree of ${p.n}`);
        }
    });

    function vennPlan(a, b) {
        const A = primesOf(a), B = primesOf(b), used = B.map(() => false), shared = [], aOnly = [], bOnly = [];
        A.forEach((q, i) => { const j = B.findIndex((x, k) => x === q && !used[k]); if (j >= 0) { used[j] = true; shared.push({ q, ia: i, ib: j }); } else aOnly.push({ q, ia: i }); });
        B.forEach((q, j) => { if (!used[j]) bOnly.push({ q, ib: j }); });
        const tPair = 1.4, tRest = tPair + shared.length * 0.9 + 0.2, tH = tRest + 1.3, tL = tH + 1.6;
        return { A, B, shared, aOnly, bOnly, tPair, tRest, tH, tL, end: tL + 1.6, hcf: shared.reduce((m, s) => m * s.q, 1), lcm: lcm(a, b) };
    }
    // three numbers: each prime's copies go to the region of exactly the numbers that share them (all three, two, or
    // one); the middle region is the HCF, every chip together is the LCM
    const V3 = { abc: [320, 372], ab: [320, 262], ac: [250, 428], bc: [390, 428], a: [180, 300], b: [460, 300], c: [320, 530] };
    function venn3Plan(nums) {
        const P = nums.map(primesOf), qs = [...new Set(P.flat())].sort((x, y) => x - y), chips = [];
        const next = P.map(() => ({}));   // which row chip of each prime each number gives next
        const take = (i, q) => { const k = P[i].indexOf(q, next[i][q] == null ? 0 : next[i][q] + 1); next[i][q] = k; return k; };
        qs.forEach((q, qi) => {
            const e = P.map(list => list.filter(x => x === q).length), mn = Math.min(...e);
            const n = { abc: mn, ab: Math.min(e[0], e[1]) - mn, ac: Math.min(e[0], e[2]) - mn, bc: Math.min(e[1], e[2]) - mn };
            n.a = e[0] - mn - n.ab - n.ac; n.b = e[1] - mn - n.ab - n.bc; n.c = e[2] - mn - n.ac - n.bc;
            Object.keys(V3).forEach(reg => { for (let j = 0; j < n[reg]; j++) { const who = reg === 'abc' ? [0, 1, 2] : reg.split('').map(ch => 'abc'.indexOf(ch)); chips.push({ q, reg, qi, src: who.map(i => [i, take(i, q)]) }); } });
        });
        const tH = 1.3 + qs.length * 1.1 + 0.2, tL = tH + 1.5;
        const hcf = chips.filter(c => c.reg === 'abc').reduce((m, c) => m * c.q, 1), lcm3 = chips.reduce((m, c) => m * c.q, 1);
        return { P, qs, chips, tH, tL, end: tL + 1.6, hcf, lcm: lcm3 };
    }
    function venn3Render(p, id, label, F2) {
        const nums = [p.a, p.b, p.c], v = venn3Plan(nums), live = p.at != null, t = live ? p.at : v.end, W = 640, H = 700;
        const rowY = i => 58 + i * 38, rowX = k => 120 + k * 34, CC = [[245, 330], [395, 330], [320, 455]], R0 = 126;
        let g = '';
        const rowO = ph(t, 0.3, 0.9);
        nums.forEach((n, i) => { g += tx(30, rowY(i) + 7, `${n} =`, { size: 20, weight: 700, opacity: rowO }); v.P[i].forEach((q, k) => { g += chip(rowX(k), rowY(i), q, rowO * 0.35, 13); }); });
        // the circles, the middle (all three) tinted for the HCF, then everything tinted for the LCM
        const tint = ph(t, v.tH, v.tH + 0.5), all = ph(t, v.tL, v.tL + 0.5), cid = String(id).replace(/[^\w-]/g, '');
        g += `<defs><clipPath id="${cid}-ca"><circle cx="${CC[0][0]}" cy="${CC[0][1]}" r="${R0}"/></clipPath><clipPath id="${cid}-cb"><circle cx="${CC[1][0]}" cy="${CC[1][1]}" r="${R0}"/></clipPath></defs>`;
        CC.forEach(([x, y]) => { g += `<circle cx="${x}" cy="${y}" r="${R0}" style="fill:${all > 0 ? '#EDE9FE' : 'none'};stroke:${C.ink}" stroke-width="2"${all > 0 ? ` fill-opacity="${num(all * 0.55, 2)}"` : ''}/>`; });
        if (tint > 0) g += `<g clip-path="url(#${cid}-ca)"><g clip-path="url(#${cid}-cb)"><circle cx="${CC[2][0]}" cy="${CC[2][1]}" r="${R0}" style="fill:${PAIRBG};stroke:${PAIR}" stroke-width="2.4"${op2(tint)}/></g></g>`;
        [[150, 222], [490, 222], [320, 608]].forEach(([x, y], i) => { g += tx(x, y, String(nums[i]), { size: 21, anchor: 'middle', weight: 700 }); });
        // each region's chips sit in a small grid round its anchor
        const byReg = {};
        v.chips.forEach(c => { (byReg[c.reg] = byReg[c.reg] || []).push(c); });
        const slot = c => { const list = byReg[c.reg], k = list.indexOf(c), cols = list.length > 3 ? 2 : 1, rows = Math.ceil(list.length / cols); return [V3[c.reg][0] + ((k % cols) - (cols - 1) / 2) * 30, V3[c.reg][1] + (Math.floor(k / cols) - (rows - 1) / 2) * 30]; };
        v.chips.forEach(c => {
            const t0 = 1.3 + c.qi * 1.1, u = ph(t, t0 + 0.2, t0 + 0.8), glow = c.src.length > 1 ? Math.sin(clamp((t - t0) / 1.0, 0, 1) * Math.PI) : 0, [sx, sy] = slot(c);
            c.src.forEach(([i, k], j) => {
                const x = lerp(rowX(k), sx, u), y = lerp(rowY(i), sy, u);
                if (j && t >= t0 && u < 1) g += line(lerp(rowX(c.src[0][1]), sx, u), lerp(rowY(c.src[0][0]), sy, u), x, y, PAIR, 2, null);
                g += chip(x, y, c.q, rowO * (j ? 1 - ph(t, t0 + 0.7, t0 + 0.85) : 1), 13, glow);
            });
        });
        const prod = list => { const out = []; list.forEach((q, i) => { if (i) out.push([' × ', C.ink]); out.push([String(q), pcol(q)]); }); return out; };
        const mid = v.chips.filter(c => c.reg === 'abc').map(c => c.q);
        if (t >= v.tH) g += spans(20, H - 64, mid.length ? [['HCF = ', C.ink], ...prod(mid), ...(mid.length > 1 ? [[` = ${v.hcf}`, C.ink]] : []), ['   (the middle: in all three)', C.pencil]] : [['HCF = 1 (no prime in all three)', C.ink]], { size: 20, weight: 700, op: tint });
        if (t >= v.tL) g += spans(20, H - 30, [['LCM = ', C.ink], ...prod(v.chips.map(c => c.q)), ...(v.chips.length > 1 ? [[` = ${v.lcm}`, C.ink]] : [])], { size: 20, weight: 700, op: all });
        void F2;
        return svgWrap(id, W, H, g, label || `HCF and LCM of ${nums.join(', ')}`);
    }

    F.register('hcf_lcm', {
        title: 'HCF and LCM from prime factors in two overlapping circles',
        use_when: 'Class 6–7 HCF and LCM (and Class 10 fundamental theorem of arithmetic). Each number is written as its '
            + 'primes. Primes the two numbers share pair up, glow, and meet in the overlap; the rest go to their own side. The '
            + 'overlap multiplied is the HCF; everything in both circles multiplied is the LCM. 2 to 999. With c, three '
            + 'circles: each prime goes to the region of exactly the numbers that share it; the middle (all three) is the HCF.',
        subjects: ['Maths'],
        params: {
            a: { type: 'number', min: 2, max: 999, required: true, desc: 'first number' },
            b: { type: 'number', min: 2, max: 999, required: true, desc: 'second number' },
            c: { type: 'number', min: 2, max: 999, desc: 'a third number (three circles)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'rows, pairs, venn, hcf, lcm',
        example: { a: 84, b: 90 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!e.length && (!Number.isInteger(p.a) || !Number.isInteger(p.b) || (p.c != null && !Number.isInteger(p.c)))) e.push('the numbers must be whole numbers');
            return e;
        },
        controls: p => [{ param: 'a', label: 'first number', min: 2, max: 999, step: 1 }, { param: 'b', label: 'second number', min: 2, max: 999, step: 1 }].concat(p.c != null ? [{ param: 'c', label: 'third number', min: 2, max: 999, step: 1 }] : []),
        animate: { param: 'at', end: p => (p.at == null ? 0 : p.c != null ? venn3Plan([p.a, p.b, p.c]).end : vennPlan(p.a, p.b).end), label: 't', scroll: true },
        compute(p) { if (p.c != null) { const v = venn3Plan([p.a, p.b, p.c]); return { hcf: v.hcf, lcm: v.lcm, shared: v.chips.filter(c => c.reg === 'abc').map(c => c.q) }; } const v = vennPlan(p.a, p.b); return { hcf: v.hcf, lcm: v.lcm, shared: v.shared.map(s => s.q) }; },
        readout(p) { if (p.c != null) { const v = venn3Plan([p.a, p.b, p.c]); return [['HCF', String(v.hcf)], ['LCM', String(v.lcm)]]; } const v = vennPlan(p.a, p.b); return [['HCF', String(v.hcf)], ['LCM', String(v.lcm)], ['check', `${p.a} × ${p.b} = ${v.hcf} × ${v.lcm} = ${p.a * p.b}`, 'good']]; },
        render(p, id, label) {
            if (p.c != null) return venn3Render(p, id, label);
            const W = 640, H = 520, v = vennPlan(p.a, p.b), live = p.at != null, t = live ? p.at : v.end;
            const RA = 64, RB = 112, cw = 40, rowX = k => 120 + k * cw;
            const VY = 300, CL = 250, CR = 390, R = 128;
            let g = '';
            // the two circles
            const tint = ph(t, v.tH, v.tH + 0.5), all = ph(t, v.tL, v.tL + 0.5);
            g += `<circle cx="${CL}" cy="${VY}" r="${R}" style="fill:${all > 0 ? '#EDE9FE' : 'none'};stroke:${C.ink}" stroke-width="2"${all > 0 ? ` fill-opacity="${num(all * 0.7, 2)}"` : ''}/>`;
            g += `<circle cx="${CR}" cy="${VY}" r="${R}" style="fill:${all > 0 ? '#EDE9FE' : 'none'};stroke:${C.ink}" stroke-width="2"${all > 0 ? ` fill-opacity="${num(all * 0.7, 2)}"` : ''}/>`;
            if (tint > 0) g += `<path d="M${(CL + CR) / 2},${num(VY - Math.sqrt(R * R - ((CR - CL) / 2) ** 2), 1)} A${R},${R} 0 0 1 ${(CL + CR) / 2},${num(VY + Math.sqrt(R * R - ((CR - CL) / 2) ** 2), 1)} A${R},${R} 0 0 1 ${(CL + CR) / 2},${num(VY - Math.sqrt(R * R - ((CR - CL) / 2) ** 2), 1)} Z" style="fill:${PAIRBG};stroke:${PAIR}" stroke-width="2.4"${op2(tint)}/>`;
            g += tx(CL - 70, VY - R - 8, String(p.a), { size: 22, anchor: 'middle', weight: 700 }) + tx(CR + 70, VY - R - 8, String(p.b), { size: 22, anchor: 'middle', weight: 700 });
            // the rows of primes
            const rowO = ph(t, 0.3, 0.9);
            g += tx(30, RA + 8, `${p.a} =`, { size: 22, weight: 700, opacity: rowO }) + tx(30, RB + 8, `${p.b} =`, { size: 22, weight: 700, opacity: rowO });
            v.A.forEach((q, i) => { g += chip(rowX(i), RA, q, rowO * 0.35, 15); });
            v.B.forEach((q, j) => { g += chip(rowX(j), RB, q, rowO * 0.35, 15); });
            // where each chip ends: a small grid inside its region
            const slot = (cx, k, n) => { const cols = n > 4 ? 2 : 1, rows = Math.ceil(n / cols), c = k % cols, r = Math.floor(k / cols); return [cx + (c - (cols - 1) / 2) * 36, VY + (r - (rows - 1) / 2) * 38]; };
            const mid = (CL + CR) / 2;
            v.shared.forEach((sh, k) => {
                const t0 = v.tPair + k * 0.9, glow = Math.sin(clamp((t - t0) / 0.9, 0, 1) * Math.PI), u = ph(t, t0 + 0.3, t0 + 0.8), [sx, sy] = slot(mid, k, v.shared.length);
                const ax = lerp(rowX(sh.ia), sx, u), ay = lerp(RA, sy, u), bx = lerp(rowX(sh.ib), sx, u), by = lerp(RB, sy, u);
                if (t >= t0 && u < 1) g += line(ax, ay, bx, by, PAIR, 2.4, null);
                g += chip(bx, by, sh.q, rowO * (1 - ph(t, t0 + 0.7, t0 + 0.85)), 15, glow);
                g += chip(ax, ay, sh.q, rowO, 15, glow);
            });
            [[v.aOnly, 'ia', RA, CL - 72], [v.bOnly, 'ib', RB, CR + 72]].forEach(([list, key, ry, cx]) => list.forEach((c, k) => {
                const u = ph(t, v.tRest + k * 0.08, v.tRest + k * 0.08 + 0.9), [sx, sy] = slot(cx, k, list.length);
                g += chip(lerp(rowX(c[key]), sx, u), lerp(ry, sy, u), c.q, rowO, 15);
            }));
            const sh = v.shared.map(s => s.q);
            if (t >= v.tH) g += spans(30, H - 74, sh.length ? [['HCF = ', C.ink], ...prodParts(sh), ...(sh.length > 1 ? [[` = ${v.hcf}`, C.ink]] : [])] : [['HCF = 1 (no prime in both)', C.ink]], { size: 22, weight: 700, op: tint });
            if (t >= v.tL) g += spans(30, H - 38, [['LCM = ', C.ink], ...prodParts([...v.aOnly.map(c => c.q), ...sh, ...v.bOnly.map(c => c.q)]), ...(v.aOnly.length + sh.length + v.bOnly.length > 1 ? [[` = ${v.lcm}`, C.ink]] : [])], { size: 22, weight: 700, op: all });
            return svgWrap(id, W, H, g, label || `HCF and LCM of ${p.a} and ${p.b}`);
        }
    });

    /* ================================================================ fraction_bar */
    const FB = { x0: 70, w: 460, h: 42, A: ['#BFDBFE', '#2F5BB7'], B: ['#FDE7B0', '#B7791F'] };
    // a strip cut into `parts`, `shaded` of them filled; recut: every part also cut into m (dashed lines growing in)
    function strip(y, parts, shaded, col, o = {}) {
        const pw = FB.w / parts;
        let g = rect(FB.x0, y, FB.w, FB.h, '#FFFFFF', null);
        if (shaded > 0) g += rect(FB.x0, y, pw * Math.min(shaded, parts), FB.h, col[0], null);
        for (let k = 1; k < parts; k++) g += line(FB.x0 + k * pw, y, FB.x0 + k * pw, y + FB.h, C.ink, 1.6, null);
        if (o.m > 1 && o.u > 0) for (let k = 0; k < parts; k++) for (let j = 1; j < o.m; j++) { const x = FB.x0 + (k + j / o.m) * pw; g += line(x, y, x, y + FB.h * o.u, PAIR, 1.4, '4 3'); }
        g += rect(FB.x0, y, FB.w, FB.h, 'none', C.ink, 2);
        return g;
    }
    const fracLabel = (x, y, a, b, col = C.ink, o = 1, size = 22) => (o <= 0.01 ? '' : `<g${op2(o)}>${tx(x, y - 4, String(a), { size, anchor: 'middle', weight: 700, color: col })}${line(x - size * 0.6, y + 2, x + size * 0.6, y + 2, col, 2, null)}${tx(x, y + size + 2, String(b), { size, anchor: 'middle', weight: 700, color: col })}</g>`);
    function fbEnd(p) {
        if (p.mode === 'equivalent') return 0.6 + (p.k || 4) * 1.0 + 0.8;
        return p.mode === 'compare' ? 4.4 : 6.2;
    }
    F.register('fraction_bar', {
        title: 'Fraction strips: equivalent fractions, comparing, adding and subtracting by cutting into equal parts',
        use_when: 'Class 6–7 fractions. equivalent: a strip a/b and below it the same strip with every part cut into 2, 3, 4… '
            + '(rows appear one by one; the shaded part never changes length). compare / add / subtract: two strips a/b and '
            + 'c/d are both cut into parts of the same size (the LCM of b and d), so the parts can be counted against each other '
            + 'or slid onto one strip. Denominators up to 12.',
        subjects: ['Maths'],
        params: {
            a: { type: 'number', min: 0, max: 12, required: true, desc: 'first numerator' },
            b: { type: 'number', min: 1, max: 12, required: true, desc: 'first denominator' },
            c: { type: 'number', min: 0, max: 12, desc: 'second numerator (compare, add, subtract)' },
            d: { type: 'number', min: 1, max: 12, desc: 'second denominator' },
            mode: { type: 'string', enum: ['equivalent', 'compare', 'add', 'subtract'], required: true, desc: 'what to show' },
            k: { type: 'number', min: 2, max: 6, desc: 'equivalent: cut each part into up to k (default 4)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'strips, cuts, result',
        example: { a: 3, b: 4, c: 2, d: 3, mode: 'compare' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            if (![p.a, p.b, p.c, p.d].filter(v => v != null).every(Number.isInteger)) e.push('use whole numbers');
            if (p.a > p.b) e.push('a/b must be at most 1');
            if (p.mode !== 'equivalent') {
                if (p.c == null || p.d == null) e.push('compare, add and subtract need c and d');
                else if (p.c > p.d) e.push('c/d must be at most 1');
                else if (p.mode === 'subtract' && p.a * p.d < p.c * p.b) e.push('subtract needs a/b ≥ c/d');
            }
            return e;
        },
        controls: p => (p.mode === 'equivalent' ? [{ param: 'k', label: 'cut each part into up to', min: 2, max: 6, step: 1 }] : []),
        animate: { param: 'at', end: p => (p.at == null ? 0 : fbEnd(p)), label: 't', scroll: true },
        compute(p) {
            if (p.mode === 'equivalent') return { list: Array.from({ length: p.k || 4 }, (_, i) => `${p.a * (i + 1)}/${p.b * (i + 1)}` ) };
            const L = lcm(p.b, p.d), x = p.a * L / p.b, y = p.c * L / p.d;
            if (p.mode === 'compare') return { parts: L, first: x, second: y, sign: x > y ? '>' : x < y ? '<' : '=' };
            const n = p.mode === 'add' ? x + y : x - y, g = gcd(n, L);
            return { parts: L, result: `${n}/${L}`, simplest: n === 0 ? '0' : `${n / g}/${L / g}` };
        },
        render(p, id, label) {
            const W = 640, live = p.at != null, t = live ? p.at : fbEnd(p), LX = FB.x0 + FB.w + 52;
            let g = '', H;
            if (p.mode === 'equivalent') {
                const K = p.k || 4;
                H = 60 + K * 76 + 60;
                for (let m = 1; m <= K; m++) {
                    const t0 = 0.6 + (m - 1) * 1.0, o = m === 1 ? 1 : ph(t, t0, t0 + 0.4), y = 40 + (m - 1) * 76;
                    if (o <= 0) continue;
                    // the row is the first strip, copied down; then every part is cut into m
                    const u = m === 1 ? 1 : ph(t, t0 + 0.3, t0 + 0.9);
                    g += `<g${op2(o)}>${strip(y, p.b, p.a, FB.A, { m, u })}</g>`;
                    g += fracLabel(LX, y + 16, p.a * m, p.b * m, FB.A[1], u);
                }
                const edge = FB.x0 + FB.w * p.a / p.b, lastY = 40 + (K - 1) * 76 + FB.h;
                if (p.a > 0 && p.a < p.b) g += line(edge, 30, edge, lerp(30 + FB.h, lastY + 10, ph(t, 0.6, 0.6 + K * 1.0)), C.bad, 2, '6 4');
                g += tx(30, H - 24, 'The shaded part stays the same length: only the cuts change.', { size: 17, color: C.pencil, opacity: !live || t > 0.6 + K ? 1 : 0 });
                return svgWrap(id, W, H, g, label || `fractions equal to ${p.a}/${p.b}`);
            }
            const L = lcm(p.b, p.d), x = p.a * L / p.b, y = p.c * L / p.d, Y1 = 50, Y2 = 140, cut = ph(t, 0.8, 1.8);
            g += strip(Y1, p.b, p.a, FB.A, { m: L / p.b, u: cut }) + strip(Y2, p.d, p.c, FB.B, { m: L / p.d, u: cut });
            const swap = ph(t, 1.6, 2.2);
            g += fracLabel(LX, Y1 + 16, p.a, p.b, FB.A[1], 1 - swap) + fracLabel(LX, Y1 + 16, x, L, FB.A[1], swap);
            g += fracLabel(LX, Y2 + 16, p.c, p.d, FB.B[1], 1 - swap) + fracLabel(LX, Y2 + 16, y, L, FB.B[1], swap);
            const pw = FB.w / L;
            if (p.mode === 'compare') {
                H = 330;
                const o = ph(t, 2.4, 3.0), e1 = FB.x0 + x * pw, e2 = FB.x0 + y * pw;
                if (o > 0) {
                    g += line(e1, Y1 - 8, e1, Y2 + FB.h + 12, FB.A[1], 2, '6 4').replace('/>', `${op2(o)}/>`) + line(e2, Y1 - 8, e2, Y2 + FB.h + 12, FB.B[1], 2, '6 4').replace('/>', `${op2(o)}/>`);
                    if (x !== y) g += rect(Math.min(e1, e2), x > y ? Y1 : Y2, Math.abs(e1 - e2), FB.h, x > y ? FB.A[1] : FB.B[1], null, 1, ` fill-opacity="${num(0.35 * o, 2)}"`);
                }
                const sign = x > y ? '>' : x < y ? '<' : '=';
                if (t >= 3.0) g += spans(30, H - 50, [[`${p.a}/${p.b}`, FB.A[1]], [` ${sign} `, C.ink], [`${p.c}/${p.d}`, FB.B[1]], [`   (${x} ${sign} ${y} parts of ${L})`, C.pencil]], { size: 24, weight: 700, op: ph(t, 3.0, 3.5) });
                return svgWrap(id, W, H, g, label || `compare ${p.a}/${p.b} and ${p.c}/${p.d}`);
            }
            // add / subtract: the parts slide down onto one strip (a second whole strip if they overflow)
            const n = p.mode === 'add' ? x + y : x - y, RY = 250, RY2 = RY + 66, two = n > L;
            H = (two ? RY2 : RY) + FB.h + 120;
            g += rect(FB.x0, RY, FB.w, FB.h, '#FFFFFF', null);
            if (two) g += rect(FB.x0, RY2, FB.w, FB.h, '#FFFFFF', null);
            const cell = (k, col, fy, tx0, ty0, u, o = 1) => {
                const ex = FB.x0 + (k % L) * pw, ey = k >= L ? RY2 : RY;
                return rect(lerp(tx0, ex, u), lerp(ty0, ey, u), pw, FB.h, col[0], col[1], 1, op2(o));
            };
            const t1 = 2.4, t2 = 3.6;
            for (let k = 0; k < x; k++) { const u = ph(t, t1 + k * 0.02, t1 + k * 0.02 + 0.8); if (t >= t1) g += cell(k, FB.A, Y1, FB.x0 + k * pw, Y1, u); }
            if (p.mode === 'add') for (let k = 0; k < y; k++) { const u = ph(t, t2 + k * 0.02, t2 + k * 0.02 + 0.8); if (t >= t2) g += cell(x + k, FB.B, Y2, FB.x0 + k * pw, Y2, u); }
            else for (let k = 0; k < y; k++) {
                // the second fraction's parts land on the end of the first's and both fade away together
                const u = ph(t, t2 + k * 0.02, t2 + k * 0.02 + 0.8), fade = ph(t, t2 + 1.0, t2 + 1.6), xx = FB.x0 + (x - y + k) * pw;
                if (t >= t2) { g += rect(lerp(FB.x0 + k * pw, xx, u), lerp(Y2, RY, u), pw, FB.h, FB.B[0], FB.B[1], 1, op2(1 - fade)); }
                if (fade > 0) g += rect(xx, RY, pw, FB.h, '#FFFFFF', null, 1, op2(fade));
            }
            const lines = r => { let s2 = ''; for (let k = 1; k < L; k++) s2 += line(FB.x0 + k * pw, r, FB.x0 + k * pw, r + FB.h, C.ink, 0.8, null); return s2 + rect(FB.x0, r, FB.w, FB.h, 'none', C.ink, 2); };
            g += lines(RY) + (two ? lines(RY2) : '');
            const tEnd = t2 + 1.8;
            if (t >= tEnd) {
                const gg = gcd(n, L), o = ph(t, tEnd, tEnd + 0.5);
                g += fracLabel(LX, (two ? RY2 : RY) + 16, n, L, C.good, o);
                const parts = [[`${p.a}/${p.b}`, FB.A[1]], [p.mode === 'add' ? ' + ' : ' − ', C.ink], [`${p.c}/${p.d}`, FB.B[1]], [` = ${n}/${L}`, C.good]];
                if (gg > 1 && n) parts.push([` = ${n / gg}/${L / gg}`, C.good]);
                if (n / gg > L / gg && L / gg > 1) parts.push([` = ${Math.floor(n / L)} ${(n % L) / gg}/${L / gg}`, C.good]);
                g += spans(30, H - 50, parts, { size: 24, weight: 700, op: o });
            }
            return svgWrap(id, W, H, g, label || `${p.a}/${p.b} ${p.mode === 'add' ? '+' : '−'} ${p.c}/${p.d}`);
        }
    });

    F.math2 = { intPlan, linePlanInt, factorTree, vennPlan, venn3Plan, primesOf, isPrime, withCommas, nameParts,
        kit: { spans, wrapParts, ph, gcd, lcm, op2, chip, chipW, pcol, PAIR, PAIRBG, POS, NEG } };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
