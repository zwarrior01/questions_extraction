/* ==========================================================================
   Science arithmetic (QXFigures pack) for the numbers of physics and chemistry: powers of ten, decimals that must line up,
   squares and roots. Load after figures-geom.js (same drawing kit and colour language as the maths tools). All arithmetic
   is exact (whole-number digits, no floating point), so a picture never shows 5.829999.

     sci_notation   a number as a × 10ⁿ (the point slides, one place per count, and the count is the power); products and
                    quotients (multiply the numbers, add or subtract the powers, then tidy so the number is between 1 and
                    10); sums and differences (give both the same power of ten first, then add the numbers)
     decimal_column a sum or difference of decimals in a column: the points sit under each other, missing places are filled
                    with 0, carries and borrows are written, and the answer's point drops straight down
     root_square    n² as an area (whole² + 2 × whole × part + part²), and √n squeezed between two squares digit by digit
   ========================================================================== */
(function (root) {
    'use strict';
    const inNode = typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined';
    const F = root.QXFigures || (inNode ? require('./figures.js') : null);
    if (!F || !F.math2 || !F.math2.kit) throw new Error('figures-sci.js needs the maths packs loaded first');
    const { esc, num, checkParams } = F.kit;
    const { C, clamp, lerp, ease, tx, rect, line, svgWrap, caption } = F.math.kit;
    const { ph, op2 } = F.math2.kit;
    const MINUS = '−';
    const NUMC = '#2F5BB7', POWC = '#B7791F', RESC = '#1E7B4E', BADC = '#C2402F', PURC = '#7C3AED';
    const sg = v => String(v).replace('-', MINUS);
    const SUPD = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '-': '⁻' };
    const sup = v => String(v).split('').map(c => SUPD[c] || c).join('');

    /* ---------------------------------------------------------------- exact decimals: {i: BigInt digits, dp: places} */
    const P10 = k => 10n ** BigInt(k);
    function norm(d) { while (d.dp > 0 && d.i % 10n === 0n) { d.i /= 10n; d.dp--; } return d; }
    function dec(str) {
        const m = /^(\d+)(?:\.(\d+))?$/.exec(String(str).trim());
        if (!m) throw new Error(`"${str}" is not a plain decimal number`);
        const f = m[2] || '';
        return norm({ i: BigInt(m[1] + f), dp: f.length });
    }
    function decStr(d) {
        const s = d.i.toString().padStart(d.dp + 1, '0');
        return d.dp ? `${s.slice(0, -d.dp)}.${s.slice(-d.dp)}` : s;
    }
    const mulD = (a, b) => norm({ i: a.i * b.i, dp: a.dp + b.dp });
    const alignD = (a, b) => { const dp = Math.max(a.dp, b.dp); return [a.i * P10(dp - a.dp), b.i * P10(dp - b.dp), dp]; };
    const cmpD = (a, b) => { const [x, y] = alignD(a, b); return x < y ? -1 : x > y ? 1 : 0; };
    const addD = (a, b) => { const [x, y, dp] = alignD(a, b); return norm({ i: x + y, dp }); };
    const subD = (a, b) => { const [x, y, dp] = alignD(a, b); return norm({ i: x - y, dp }); };
    // a ÷ b rounded (half up) to `places` places; exact says nothing was lost
    function divD(a, b, places) {
        const n = a.i * P10(places + b.dp), d = b.i * P10(a.dp), q = (2n * n + d) / (2n * d);
        return { d: norm({ i: q, dp: places }), exact: (n % d) === 0n };
    }
    const shiftD = (d, k) => (k >= 0 ? (d.dp >= k ? norm({ i: d.i, dp: d.dp - k }) : { i: d.i * P10(k - d.dp), dp: 0 }) : norm({ i: d.i, dp: d.dp - k }));
    const isZeroD = d => d.i === 0n;

    /* standard form: mantissa m (a decimal) and exponent e */
    function parseSci(str) {
        const m = /^(\d+(?:\.\d+)?)(?:[eE]([+-]?\d+))?$/.exec(String(str).trim());
        if (!m) throw new Error(`"${str}" is not a number like 5.2e3`);
        const sci = { m: dec(m[1]), e: m[2] ? parseInt(m[2], 10) : 0 };
        if (isZeroD(sci.m)) throw new Error('zero has no standard form');
        return sci;
    }
    // m × 10^e with m between 1 and 10
    function normSci(s) {
        const D = s.m.i.toString(), lead = D.length - 1 - s.m.dp;
        return { m: dec(D[0] + (D.length > 1 ? '.' + D.slice(1) : '')), e: s.e + lead };
    }
    const sciText = s => `${decStr(s.m)} × 10^${s.e}`;
    const isStd = s => { const v = normSci(s); return decStr(v.m) === decStr(s.m) && v.e === s.e; };

    /* ---------------------------------------------------------------- tokens that glide between stages */
    const SZ = 38;
    const T = (id, text, o = {}) => ({ id, text: String(text), col: o.col || C.ink, sz: o.sz || 1, dy: o.dy || 0, gap: o.gap == null ? 0.16 : o.gap, from: o.from, w: o.w });
    const Pw = (id, e, o = {}) => T(id, sg(e), Object.assign({ col: POWC, sz: 0.62, dy: -0.5, gap: 0.12 }, o));
    const Ten = (id, o = {}) => T(id, '10', Object.assign({ col: POWC, gap: 0.02 }, o));
    const Op = (id, s, o = {}) => T(id, s, Object.assign({ gap: 0.3 }, o));
    function layoutTok(list, W, size) {
        const ws = list.map(t => (t.w != null ? t.w : String(t.text).length * 0.56) * size * t.sz + t.gap * size);
        const tot = ws.reduce((a, b) => a + b, 0) - (list.length ? list[list.length - 1].gap * size : 0);
        let x = (W - tot) / 2;
        return list.map((t, i) => { const o = Object.assign({}, t, { x: x + (ws[i] - t.gap * size) / 2 }); x += ws[i]; return o; });
    }
    function glideTok(A, B, u, W, y, size) {
        const LA = layoutTok(A, W, size), LB = layoutTok(B, W, size), e = ease(u);
        const draw = (t, x, yy, sz, o) => (o > 0.01 ? tx(x, yy, t.text, { size: sz, anchor: 'middle', weight: 700, color: t.col, opacity: o }) : '');
        let g = '';
        LA.forEach(a => {
            const b = LB.find(q => q.id === a.id);
            if (b) g += draw(b, lerp(a.x, b.x, e), y + lerp(a.dy, b.dy, e) * size, size * lerp(a.sz, b.sz, e), 1);
            else g += draw(a, a.x, y + a.dy * size, size * a.sz, 1 - clamp(u * 2.2, 0, 1));
        });
        LB.forEach(b => {
            if (LA.some(q => q.id === b.id)) return;
            const src = b.from && LA.find(q => q.id === b.from);
            g += src ? draw(b, lerp(src.x, b.x, e), y + lerp(src.dy, b.dy, e) * size, size * lerp(src.sz, b.sz, e), clamp(u * 2.4 - 0.2, 0, 1))
                : draw(b, b.x, y + b.dy * size, size * b.sz, clamp(u * 2 - 1, 0, 1));
        });
        return g;
    }
    const sayLines = (s, n = 58) => { const out = []; let cur = ''; String(s).split(' ').forEach(w => { if (cur && cur.length + w.length + 1 > n) { out.push(cur); cur = ''; } cur += (cur ? ' ' : '') + w; }); if (cur) out.push(cur); return out; };
    // stages: [{tokens, say}] ; each takes MOVE s to arrive and HOLD s to read
    const MOVE = 1.0, HOLD = 1.3, T0 = 0.5;
    const stageEnd = n => T0 + (n - 1) * (MOVE + HOLD) + MOVE + HOLD;
    function drawStages(stages, t, W, y, size, H) {
        const n = stages.length;
        let k = clamp(Math.floor((t - T0) / (MOVE + HOLD)), -1, n - 1), g = '', u = 1;
        if (t < T0) { k = 0; u = 0; }
        let from = k, to = k;
        if (k >= 0 && k < n - 1) { const local = t - T0 - k * (MOVE + HOLD); if (local > HOLD) { to = k + 1; u = (local - HOLD) / MOVE; } }
        if (t < T0) { from = 0; to = 0; }
        g += glideTok(stages[from].tokens, stages[to].tokens, to === from ? 1 : u, W, y, size);
        const shown = u >= 0.5 ? to : from, sl = sayLines(stages[shown].say || '');
        sl.forEach((l, i) => { g += tx(30, y + 70 + i * 24, l, { size: 17, color: C.pencil, opacity: to === from ? 1 : (u >= 0.5 ? ph(u, 0.5, 1) : 1 - ph(u, 0, 0.5)) }); });
        return g;
    }

    /* ================================================================ sci_notation */
    const OPS = { mul: '×', div: '÷', add: '+', sub: MINUS };
    function sciPlan(p) {
        const a = parseSci(p.a), b = parseSci(p.b), op = p.op, places = p.places != null ? p.places : 3;
        const mc = NUMC;
        const S = [];
        const bracket = (id, c) => T(id, c, { gap: 0.05 });
        const numTok = (id, d) => T(id, decStr(d), { col: mc, gap: 0.06 });
        const note = {};
        if (op === 'mul' || op === 'div') {
            const mulop = op === 'mul', sym = OPS[op], res = {};
            let M, exact = true;
            if (mulop) M = mulD(a.m, b.m); else { const r = divD(a.m, b.m, places); M = r.d; exact = r.exact; }
            const E = mulop ? a.e + b.e : a.e - b.e;
            res.m = M; res.e = E; res.exact = exact;
            const approx = exact ? '=' : '≈';
            S.push({
                tokens: [T('Ao', '(', { gap: 0 }), numTok('Am', a.m), T('Ax', '×', { gap: 0.2 }), Ten('At'), Pw('Ae', a.e), T('Ac', ')', { gap: 0.2 }), Op('op', sym), T('Bo', '(', { gap: 0 }), numTok('Bm', b.m), T('Bx', '×'), Ten('Bt'), Pw('Be', b.e), T('Bc', ')')],
                say: `${decStr(a.m)} × 10${sup(a.e)} ${sym} ${decStr(b.m)} × 10${sup(b.e)}: two numbers in standard form.`
            });
            S.push({
                tokens: [T('Ao', '(', { gap: 0 }), numTok('Am', a.m), Op('op', sym, { gap: 0.25 }), numTok('Bm', b.m), T('Ac', ')', { gap: 0.2 }), T('Bx', '×', { gap: 0.3 }), T('Bo', '(', { gap: 0 }), Ten('At'), Pw('Ae', a.e), Op('op2', sym, { gap: 0.25, from: 'op' }), Ten('Bt'), Pw('Be', b.e), T('Bc', ')')],
                say: 'Bring the two plain numbers together, and the two powers of ten together.'
            });
            const s2 = { tokens: [numTok('P', M), T('Bx', '×'), Ten('At'), Pw('Ae', E)], say: '' };
            s2.tokens[0].from = 'Am';
            s2.say = mulop
                ? `Multiply the numbers: ${decStr(a.m)} × ${decStr(b.m)} = ${decStr(M)}. Add the powers: ${sg(a.e)} + ${b.e < 0 ? '(' + sg(b.e) + ')' : b.e} = ${sg(E)}, so 10${sup(a.e)} × 10${sup(b.e)} = 10${sup(E)}.`
                : `Divide the numbers: ${decStr(a.m)} ÷ ${decStr(b.m)} ${approx} ${decStr(M)}${exact ? '' : ` (to ${places} places)`}. Subtract the powers: ${sg(a.e)} − ${b.e < 0 ? '(' + sg(b.e) + ')' : b.e} = ${sg(E)}, so 10${sup(a.e)} ÷ 10${sup(b.e)} = 10${sup(E)}.`;            S.push(s2);
            const n2 = normSci({ m: M, e: E });
            if (decStr(n2.m) !== decStr(M) || n2.e !== E) {
                res.m = n2.m; res.e = n2.e;
                const shift = n2.e - E;
                S.push({
                    tokens: [numTok('P', n2.m), T('Bx', '×'), Ten('At'), Pw('Ae', n2.e)],
                    say: `${decStr(M)} is not between 1 and 10. Move the point ${Math.abs(shift)} place${Math.abs(shift) === 1 ? '' : 's'} ${shift > 0 ? 'left' : 'right'}, which ${shift > 0 ? 'adds' : 'subtracts'} ${Math.abs(shift)} ${shift > 0 ? 'to' : 'from'} the power: ${decStr(n2.m)} × 10${sup(n2.e)}.`
                });
            }
            return { stages: S, result: res };
        }
        // add / sub: the same power of ten first
        const target = Math.max(a.e, b.e), moveA = a.e < target, moveB = b.e < target;
        const aM = moveA ? shiftD(a.m, a.e - target) : a.m, bM = moveB ? shiftD(b.m, b.e - target) : b.m;
        const sym = OPS[op];
        if (op === 'sub' && cmpD(mulD(aM, dec('1')), bM) < 0) throw new Error('the first number must be the larger one');
        const sum = op === 'add' ? addD(aM, bM) : subD(aM, bM);
        S.push({
            tokens: [numTok('Am', a.m), T('Ax', '×', { gap: 0.2 }), Ten('At'), Pw('Ae', a.e), Op('op', sym), numTok('Bm', b.m), T('Bx', '×'), Ten('Bt'), Pw('Be', b.e)],
            say: `${decStr(a.m)} × 10${sup(a.e)} ${sym} ${decStr(b.m)} × 10${sup(b.e)}: the powers of ten are different, so the numbers cannot be ${op === 'add' ? 'added' : 'subtracted'} yet.`
        });
        if (moveA || moveB) {
            const k = moveA ? target - a.e : target - b.e, who = moveA ? 'first' : 'second', oldM = moveA ? a.m : b.m, newM = moveA ? aM : bM;
            const t1 = [numTok('Am', moveA ? aM : a.m), T('Ax', '×', { gap: 0.2 }), Ten('At'), Pw('Ae', target), Op('op', sym), numTok('Bm', moveB ? bM : b.m), T('Bx', '×'), Ten('Bt'), Pw('Be', target)];
            S.push({ tokens: t1, say: `Give both the power 10${sup(target)}. The ${who} number goes up ${k} power${k === 1 ? '' : 's'} of ten, so its number moves the point ${k} place${k === 1 ? '' : 's'} left: ${decStr(oldM)} → ${decStr(newM)}.` });
        }
        const resS = { m: sum, e: target };
        S.push({
            tokens: [T('Ao', '(', { gap: 0 }), numTok('Am', moveA ? aM : a.m), Op('op', sym, { gap: 0.25 }), numTok('Bm', moveB ? bM : b.m), T('Ac', ')', { gap: 0.2 }), T('Ax', '×', { gap: 0.2 }), Ten('At'), Pw('Ae', target)],
            say: `Same power of ten, so take it outside: (${decStr(moveA ? aM : a.m)} ${sym} ${decStr(moveB ? bM : b.m)}) × 10${sup(target)}.`
        });
        S.push({ tokens: [numTok('P', sum), T('Ax', '×', { gap: 0.2 }), Ten('At'), Pw('Ae', target)], say: `${decStr(moveA ? aM : a.m)} ${sym} ${decStr(moveB ? bM : b.m)} = ${decStr(sum)}.` });
        S[S.length - 1].tokens[0].from = 'Am';
        const n2 = normSci(resS);
        if (decStr(n2.m) !== decStr(sum) || n2.e !== target) {
            const shift = n2.e - target;
            S.push({ tokens: [numTok('P', n2.m), T('Ax', '×', { gap: 0.2 }), Ten('At'), Pw('Ae', n2.e)], say: `${decStr(sum)} is not between 1 and 10. Move the point ${Math.abs(shift)} place${Math.abs(shift) === 1 ? '' : 's'} ${shift > 0 ? 'left' : 'right'}, which ${shift > 0 ? 'adds' : 'subtracts'} ${Math.abs(shift)} ${shift > 0 ? 'to' : 'from'} the power: ${decStr(n2.m)} × 10${sup(n2.e)}.` });
            resS.m = n2.m; resS.e = n2.e;
        }
        resS.exact = true;
        return { stages: S, result: resS };
    }

    // writing n as m × 10^k : digits, a point that slides
    function writePlan(nStr) {
        const m = /^(\d*)(?:\.(\d+))?$/.exec(String(nStr).trim());
        if (!m || (!m[1] && !m[2])) throw new Error(`"${nStr}" is not a plain number like 602300000000000000000000 or 0.0000058`);
        const ip = m[1] || '0', fp = m[2] || '';
        const digits = (ip + fp).split(''), pointAt = ip.length;           // point sits before digits[pointAt]
        const first = digits.findIndex(d => d !== '0');
        if (first < 0) throw new Error('zero has no standard form');
        const last = digits.length - 1 - [...digits].reverse().findIndex(d => d !== '0');
        const target = first + 1, moves = target - pointAt;          // + : right, − : left
        const exp = -moves;
        const mant = digits[first] + (last > first ? '.' + digits.slice(first + 1, last + 1).join('') : '');
        return { digits, pointAt, first, last, target, moves, exp, mant };
    }
    const WR_STEP = k => Math.min(0.6, 5 / Math.max(1, k));
    const writeEnd = w => 1.0 + Math.abs(w.moves) * WR_STEP(Math.abs(w.moves)) + 1.0 + 1.6;
    function sciLine(x, y, mant, e, size, o = {}) {
        // mantissa × 10 with the exponent raised, left to right from x (or centred)
        const wM = mant.length * 0.56 * size, wX = 1.1 * size, w10 = 1.12 * size, eT = sg(e), wE = eT.length * 0.56 * size * 0.62;
        const tot = wM + wX + w10 + wE;
        let x0 = o.anchor === 'middle' ? x - tot / 2 : x;
        let g = tx(x0 + wM / 2, y, mant, { size, anchor: 'middle', weight: 700, color: NUMC, opacity: o.opacity });
        x0 += wM;
        g += tx(x0 + wX / 2, y, '×', { size, anchor: 'middle', weight: 700, opacity: o.opacity });
        x0 += wX;
        g += tx(x0 + w10 / 2, y, '10', { size, anchor: 'middle', weight: 700, color: POWC, opacity: o.opacity });
        x0 += w10;
        g += tx(x0 + wE / 2, y - 0.5 * size, eT, { size: size * 0.62, anchor: 'middle', weight: 700, color: POWC, opacity: o.opacity });
        return g;
    }

    F.register('sci_notation', {
        title: 'Powers of ten: a number as a × 10ⁿ, products, quotients, sums and differences in standard form',
        use_when: 'Physics and chemistry numbers such as 6.023 × 10²³, 1.6 × 10⁻¹⁹ or 5.83 × 10⁻⁶. By default (only n): a long number '
            + 'written as a × 10ⁿ: the point slides one place at a time to just after the first non-zero digit, and the places it '
            + 'moved are the power (right = negative, left = positive). With op: mul or div: multiply or divide the numbers, '
            + 'add or subtract the powers, then tidy so the number is between 1 and 10. With op: add or sub: both numbers get the '
            + 'same power of ten first, then the numbers are added or subtracted. Numbers are written like "5.2e3" or "3e-4". '
            + 'Use it for Avogadro-sized and atomic-sized numbers, ppm, charge, energy and wavelength calculations.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            n: { type: 'string', desc: 'write mode: a plain number as digits, e.g. "0.0000058" or "602300000000000000000000"' },
            op: { type: 'string', enum: ['mul', 'div', 'add', 'sub'], desc: 'a calculation with two standard-form numbers' },
            a: { type: 'string', desc: 'first number, e.g. "5.2e3" (mantissa e power); a plain "7" is 7 × 10⁰' },
            b: { type: 'string', desc: 'second number, e.g. "3e-4"' },
            places: { type: 'number', min: 0, max: 6, desc: 'div: decimal places kept when the mantissas do not divide exactly (default 3)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'number, point, power, result',
        example: { n: '0.0000058' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            try {
                if (p.op) { if (p.a == null || p.b == null) return ['op needs a and b']; sciPlan(p); }
                else if (p.n == null) return ['give n (write mode) or op with a and b'];
                else writePlan(p.n);
            } catch (x) { return [x.message]; }
            return [];
        },
        animate: { param: 'at', end: p => (p.at == null ? 0 : p.op ? stageEnd(sciPlan(p).stages.length) : writeEnd(writePlan(p.n))), label: 't', scroll: true },
        compute(p) {
            if (!p.op) { const w = writePlan(p.n); return { mantissa: w.mant, exponent: w.exp, answer: `${w.mant} × 10^${w.exp}`, places_moved: Math.abs(w.moves), direction: w.moves > 0 ? 'right' : w.moves < 0 ? 'left' : 'none' }; }
            const r = sciPlan(p).result;
            return { mantissa: decStr(r.m), exponent: r.e, answer: `${decStr(r.m)} × 10^${r.e}`, exact: r.exact !== false };
        },
        readout(p) { return [['standard form', this.compute(p).answer.replace('^', '')]]; },
        render(p, id, label) {
            const W = 640, t = p.at != null ? p.at : 1e9;
            if (p.op) {
                const plan = sciPlan(p), n = plan.stages.length, H = 260;
                const tt = p.at != null ? p.at : stageEnd(n);
                let g = `<g data-figpart="${id}:number">${drawStages(plan.stages, tt, W, 120, SZ, H)}</g>`;
                const end = tt >= stageEnd(n) - HOLD;
                if (end) { const L = layoutTok(plan.stages[n - 1].tokens, W, SZ), x1 = L[0].x - 40, x2 = L[L.length - 1].x + 40; g += `<g data-figpart="${id}:result">${rect(x1, 120 - SZ - 12, x2 - x1, SZ + 36, 'none', RESC, 2.4, ' rx="12"')}</g>`; }
                return svgWrap(id, W, H + 20, g, label || `${p.a} ${OPS[p.op]} ${p.b} in standard form`);
            }
            const w = writePlan(p.n), L = w.digits.length, cw = Math.min(46, 600 / (L + 1)), x0 = (W - L * cw) / 2, Y = 120, size = Math.min(40, cw * 0.95);
            const steps = Math.abs(w.moves), dir = Math.sign(w.moves), stepT = WR_STEP(steps), tm = t - 1.0;
            const done = steps ? clamp(tm / stepT, 0, steps) : 0;
            const frac = done - Math.floor(done), pos = w.pointAt + dir * (Math.floor(done) + (done < steps ? ease(frac) : 0));
            const fin = t >= 1.0 + steps * stepT + 0.3, tidy = ph(t, 1.0 + steps * stepT + 0.3, 1.0 + steps * stepT + 0.9);
            let g = '';
            g += `<g data-figpart="${id}:number">`;
            w.digits.forEach((d, i) => {
                const gone = (i < w.first || i > w.last) ? tidy : 0, sig = i >= w.first && i <= w.last;
                g += tx(x0 + i * cw + cw / 2, Y, d, { size, anchor: 'middle', weight: 700, color: sig ? NUMC : '#8892A6', opacity: 1 - gone * 0.85 });
            });
            g += '</g>';
            if (fin) g += rect(x0 + w.first * cw + 2, Y - size - 2, (w.last - w.first + 1) * cw - 4, size + 16, 'none', NUMC, 2, ` rx="8"${op2(tidy)}`);
            // counts above the places the point has passed
            for (let k = 1; k <= steps; k++) {
                if (done >= k - 0.35) {
                    const bx = x0 + (w.pointAt + dir * (k - 0.5)) * cw + cw / 2 * (dir > 0 ? 1 : 1) - (dir > 0 ? 0 : 0);
                    const gx = x0 + (w.pointAt + dir * k) * cw;
                    g += tx((x0 + (w.pointAt + dir * (k - 0.5)) * cw + gx) / 2 - 0, Y - size - 16, String(k), { size: 16, anchor: 'middle', weight: 700, color: POWC, opacity: ph(done, k - 0.35, k - 0.1) });
                }
            }
            g += `<g data-figpart="${id}:point"><circle cx="${num(x0 + pos * cw, 1)}" cy="${Y + 4}" r="6" style="fill:${C.bad}"/></g>`;
            let say = steps ? `The point is at the ${w.pointAt === L ? 'end of the number' : 'place shown'}. Slide it ${steps} place${steps === 1 ? '' : 's'} ${dir > 0 ? 'right' : 'left'} to just after the first non-zero digit ${w.digits[w.first]}.` : 'The point is already just after the first non-zero digit.';
            if (fin) say = steps ? `The point moved ${steps} place${steps === 1 ? '' : 's'} ${dir > 0 ? 'right' : 'left'}: the power is ${dir > 0 ? MINUS : '+'}${steps}.` : 'The point did not move: the power is 0.';
            sayLines(say, 62).forEach((l, i) => { g += tx(30, Y + 56 + i * 24, l, { size: 17, color: C.pencil }); });
            const ro = ph(t, 1.0 + steps * stepT + 0.8, 1.0 + steps * stepT + 1.4);
            if (ro > 0) g += `<g data-figpart="${id}:result">${sciLine(W / 2, Y + 128, w.mant, w.exp, 40, { anchor: 'middle', opacity: ro })}</g>`;
            return svgWrap(id, W, 270, g, label || `${p.n} in standard form`);
        }
    });

    /* ================================================================ decimal_column */
    // column plan: aligned digits, carries / borrows, and the time each column is worked
    function colPlan(p) {
        const A = dec(p.a), B = dec(p.b), sub = p.op === 'sub';
        if (sub && cmpD(A, B) < 0) throw new Error('subtract the smaller number from the larger one');
        const dp = Math.max(A.dp, B.dp), ia = A.i * P10(dp - A.dp), ib = B.i * P10(dp - B.dp);
        const sa = ia.toString().padStart(dp + 1, '0'), sb = ib.toString().padStart(dp + 1, '0');
        const intLen = Math.max(sa.length - dp, sb.length - dp, 1) + (sub ? 0 : 1);
        const mk = s => { const ip = s.slice(0, s.length - dp) || '0', fp = dp ? s.slice(-dp) : ''; return ('0'.repeat(intLen - ip.length) + ip + fp).split('').map(Number); };
        const top = mk(sa), bot = mk(sb), n = top.length;
        const real = (s, i) => { const ipLen = s.length - dp; const firstReal = intLen - Math.max(ipLen, 1); return i >= firstReal; };
        const topReal = i => real(sa, i), botReal = i => real(sb, i);
        // columns indexed 0..n-1 left to right (excluding the leading carry column for add); work from the right
        const cur = top.slice(), events = [], res = new Array(n).fill(null);
        let carry = 0;
        for (let i = n - 1, order = 0; i >= 0; i--, order++) {
            const ev = { col: i, order };
            if (!sub) {
                const s = top[i] + bot[i] + carry;
                ev.digit = s % 10; ev.carryOut = s >= 10 ? 1 : 0; ev.carryIn = carry; carry = ev.carryOut;
                res[i] = ev.digit;
            } else {
                let tv = cur[i];
                if (tv < bot[i]) {
                    // borrow: the nearest digit to the left that is not 0 gives one; zeros between become 9
                    let j = i - 1;
                    while (j >= 0 && cur[j] === 0) j--;
                    const chain = [];
                    for (let q = j; q < i; q++) chain.push(q);
                    cur[j] -= 1;
                    for (let q = j + 1; q < i; q++) cur[q] = 9;
                    cur[i] += 10; tv = cur[i];
                    ev.borrow = { from: j, chain, newVals: chain.map(q => cur[q]), newVal: cur[i] };
                }
                ev.digit = tv - bot[i];
                res[i] = ev.digit;
            }
            events.push(ev);
        }
        if (!sub && carry) res[0] = carry;
        // the answer's text without leading zeros (but at least one digit before the point)
        const full = res.map(d => (d == null ? 0 : d));
        return { A, B, dp, intLen, n, top, bot, topReal, botReal, events, res: full, sub, hasLead: false,
            answer: sub ? decStr(subD(A, B)) : decStr(addD(A, B)) };
    }
    const COL_STEP = 1.1, COL_T0 = 1.6;
    const colEnd = pl => COL_T0 + pl.n * COL_STEP + 1.2;
    F.register('decimal_column', {
        title: 'Adding and subtracting decimals in a column: points under points, carries and borrows',
        use_when: 'Any sum or difference of decimals in physics and chemistry: total moles 0.213 + 0.47, a temperature change '
            + '354.11 − 353.23, 1 − 0.504, 273.15 − 2.2. The numbers are written so the points sit under each other, the missing '
            + 'places are filled with 0, then the columns are worked from the right with the carries or borrows written; the '
            + 'answer\'s point drops straight down. For subtraction the first number must be the larger.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            a: { type: 'string', required: true, desc: 'first number as plain digits, e.g. "354.11"' },
            b: { type: 'string', required: true, desc: 'second number, e.g. "353.23"' },
            op: { type: 'string', enum: ['add', 'sub'], desc: 'add (default) or sub (a − b, with a ≥ b)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'top, bottom, point, answer, carry',
        example: { a: '0.213', b: '0.47', op: 'add' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            try { colPlan(Object.assign({ op: 'add' }, p)); } catch (x) { return [x.message]; }
            return [];
        },
        animate: { param: 'at', end: p => (p.at == null ? 0 : colEnd(colPlan(Object.assign({ op: 'add' }, p)))), label: 't', scroll: true },
        compute(p) { const pl = colPlan(Object.assign({ op: 'add' }, p)); return { answer: pl.answer, places: pl.dp }; },
        readout(p) { return [[p.op === 'sub' ? 'difference' : 'sum', this.compute(p).answer]]; },
        render(p, id, label) {
            const q = Object.assign({ op: 'add' }, p), pl = colPlan(q), W = 640, t = p.at != null ? p.at : colEnd(pl);
            const cols = pl.n + 1, cw = Math.min(56, 520 / (cols + 1)), x0 = (W - cols * cw) / 2 + cw * 0.3;
            // column i (0-based, left to right) is drawn at slot i, the point sits between the integer and fraction slots
            const pointAfter = pl.intLen - 1;
            const X = i => x0 + i * cw + cw / 2 + (i > pointAfter ? cw * 0.5 : 0);
            const pointX = X(pointAfter) + cw * 0.5 + cw * 0.25;
            const Ytop = 150, Ybot = 210, Yline = 226, Yres = 276, Ycar = 100, size = Math.min(40, cw * 0.9);
            let g = '';
            const fillT = ph(t, 0.4, 1.0), start = COL_T0;
            const tt = i => (pl.n - 1 - i);   // order index: rightmost first
            // the numbers, with the zeros that fill missing places in teal
            const draw = (digits, real, y, partName, extraOp) => {
                let s = '';
                digits.forEach((d, i) => {
                    if (!real(i) && i < pl.intLen - 1) return;                 // leading zeros before the number are not drawn
                    const filler = !real(i) && i >= pl.intLen - 1 && !(i === pl.intLen - 1);
                    const isFill = i >= pl.intLen && ((partName === 'top' ? pl.A.dp : pl.B.dp) < i - pl.intLen + 1);
                    if (isFill) s += tx(X(i), y, '0', { size, anchor: 'middle', weight: 700, color: '#0E9F8E', opacity: fillT });
                    else s += tx(X(i), y, String(d), { size, anchor: 'middle', weight: 700, color: NUMC });
                });
                return `<g data-figpart="${id}:${partName}">${s}</g>`;
            };
            // top digits: crossed out and replaced when borrowed from
            const curAt = i => {
                // the current top digit of column i after the borrows worked so far
                let val = pl.top[i], mark = null;
                pl.events.forEach(ev => {
                    const done = t >= start + ev.order * COL_STEP + 0.25;
                    if (!ev.borrow || !done) return;
                    const b = ev.borrow;
                    b.chain.forEach((c, k) => { if (c === i) { val = b.newVals[k]; mark = 'lend'; } });
                    if (i === ev.col) { val = b.newVal; mark = 'got'; }
                });
                return { val, mark };
            };
            const topDraw = (() => {
                let s = '';
                pl.top.forEach((d, i) => {
                    if (!pl.topReal(i) && i < pl.intLen - 1) return;
                    const isFill = i >= pl.intLen && pl.A.dp < i - pl.intLen + 1;
                    const c = curAt(i);
                    if (isFill && !c.mark) { s += tx(X(i), Ytop, '0', { size, anchor: 'middle', weight: 700, color: '#0E9F8E', opacity: fillT }); return; }
                    const shownOld = isFill ? 0 : d;
                    if (c.mark) {
                        s += tx(X(i), Ytop, String(shownOld), { size, anchor: 'middle', weight: 700, color: '#8892A6' });
                        s += line(X(i) - cw * 0.3, Ytop - size * 0.35, X(i) + cw * 0.3, Ytop - size * 0.35, BADC, 2.4);
                        s += tx(X(i), Ytop - size * 0.95, String(c.val), { size: size * 0.7, anchor: 'middle', weight: 700, color: c.mark === 'got' ? RESC : BADC });
                    } else s += tx(X(i), Ytop, String(d), { size, anchor: 'middle', weight: 700, color: NUMC });
                });
                return `<g data-figpart="${id}:top">${s}</g>`;
            })();
            g += topDraw + draw(pl.bot, pl.botReal, Ybot, 'bottom');
            g += tx(x0 - cw * 0.1, Ybot, pl.sub ? MINUS : '+', { size, anchor: 'middle', weight: 700, color: pl.sub ? BADC : RESC });
            g += line(x0 - cw * 0.3, Yline, x0 + cols * cw + cw * 0.7, Yline, C.ink, 3);
            g += `<g data-figpart="${id}:point"><circle cx="${num(pointX, 1)}" cy="${Ytop + 4}" r="4.5" style="fill:${C.bad}"/><circle cx="${num(pointX, 1)}" cy="${Ybot + 4}" r="4.5" style="fill:${C.bad}"/></g>`;
            // the points sit under each other: a dashed guide, then the answer's point
            const guide = ph(t, 0.1, 0.5);
            g += line(pointX, Ytop - size - 10, pointX, Yres + 10, C.bad, 1.4, '5 4').replace('<line ', `<line opacity="${num(guide * 0.7, 2)}" `);
            // columns, right to left
            let say = 'Write the numbers so the points sit under each other, and fill the empty places with 0.';
            pl.events.forEach(ev => {
                const i = ev.col, t0 = start + ev.order * COL_STEP, u = ph(t, t0, t0 + 0.2);
                if (t >= t0 && t < t0 + COL_STEP) g += rect(X(i) - cw / 2 + 2, Ytop - size - 8, cw - 4, Yres - Ytop + size + 24, PAIRBGC, PAIRC, 1.5, ` rx="8" opacity=".6"`);
            });
            // carries (written above the next column on the left)
            pl.events.forEach(ev => {
                const i = ev.col, t0 = start + ev.order * COL_STEP;
                if (!pl.sub && ev.carryOut && t >= t0 + 0.35) g += `<g data-figpart="${id}:carry">${tx(X(i - 1) + cw * 0.18, Ycar + 10, '1', { size: size * 0.55, anchor: 'middle', weight: 700, color: POWC, opacity: ph(t, t0 + 0.35, t0 + 0.6) })}</g>`;
                if (t >= t0 + 0.5) {
                    const leadingZero = i < pl.intLen - 1 && pl.res.slice(0, i + 1).every(d => d === 0);
                    if (!leadingZero) g += tx(X(i), Yres, String(ev.digit), { size, anchor: 'middle', weight: 700, color: RESC, opacity: ph(t, t0 + 0.5, t0 + 0.8) });
                }
                if (t >= t0 && t < t0 + COL_STEP) {
                    const top = pl.top[i], bot = pl.bot[i];
                    if (!pl.sub) say = `Add the ${i === pl.n - 1 ? 'last' : 'next'} column: ${top} + ${bot}${ev.carryIn ? ' + 1 (carried)' : ''} = ${top + bot + ev.carryIn}${ev.carryOut ? `: write ${ev.digit}, carry 1` : `: write ${ev.digit}`}.`;
                    else say = ev.borrow ? `${ev.borrow.newVal - 10} is smaller than ${bot}: borrow from the next digit (${ev.borrow.chain.length > 1 ? 'the zeros between become 9' : '1 less there'}), so ${ev.borrow.newVal} − ${bot} = ${ev.digit}.` : `Subtract the column: ${pl.top[i] === undefined ? 0 : (ev.digit + bot)} − ${bot} = ${ev.digit}.`;
                }
            });
            // the answer's point drops straight down
            const tp = start + pl.n * COL_STEP;
            if (t >= tp) {
                g += `<g data-figpart="${id}:answer"><circle cx="${num(pointX, 1)}" cy="${Yres + 4}" r="5.5" style="fill:${C.bad}" opacity="${num(ph(t, tp, tp + 0.4), 2)}"/></g>`;
                say = `The point of the answer goes straight down under the points: ${decStr(pl.sub ? subD(pl.A, pl.B) : addD(pl.A, pl.B))}.`;
            }
            sayLines(say, 62).forEach((l, i) => { g += tx(30, Yres + 52 + i * 24, l, { size: 17, color: C.pencil }); });
            return svgWrap(id, W, Yres + 52 + 26 * 2 + 10, g, label || `${p.a} ${pl.sub ? '−' : '+'} ${p.b}`);
        }
    });
    const PAIRC = '#0E9F8E', PAIRBGC = '#CCF2EC';

    /* ================================================================ root_square */
    function sqrtPlan(nStr, places) {
        const N = dec(nStr);
        // largest whole number k with k² ≤ N
        let k = 0n;
        while (cmpD(dec(String((k + 1n) * (k + 1n))), N) <= 0) k++;
        const sq = d => mulD(d, d);
        let base = dec(String(k));
        const rows = [], perfectInt = cmpD(sq(base), N) === 0;
        rows.push({ place: 0, lo: base, hi: dec(String(k + 1n)), loSq: sq(base), hiSq: sq(dec(String(k + 1n))) });
        let exact = perfectInt;
        for (let d = 1; d <= places && !exact; d++) {
            const step = { i: 1n, dp: d };
            let c = base, j = 0;
            while (j < 9 && cmpD(sq(addD(c, step)), N) <= 0) { c = addD(c, step); j++; }
            const next = addD(c, step);
            rows.push({ place: d, lo: c, hi: next, loSq: sq(c), hiSq: sq(next) });
            base = c;
            if (cmpD(sq(c), N) === 0) exact = true;
        }
        // rounding to `places`: is the root past the middle of its last interval?
        const last = rows[rows.length - 1];
        const mid = (() => { const s = { i: 5n, dp: last.place + 1 }; return addD(last.lo, s); })();
        let rounded = last.lo, midSq = null, up = false;
        if (!exact) { midSq = mulD(mid, mid); up = cmpD(midSq, N) <= 0; rounded = up ? last.hi : last.lo; }
        return { N, rows, exact, rounded, mid, midSq, up, places };
    }
    const sqEnd = pl => 0.8 + pl.rows.length * 1.5 + 2.4;
    F.register('root_square', {
        title: 'Squares and square roots: n² as an area, √n squeezed between two squares digit by digit',
        use_when: 'Physics and chemistry squares and roots: v², r², (0.041)², √(2gh), √(196), √2, the root of a quantity that is not a perfect square. '
            + 'op: square: n × n as an area made of whole × whole, two whole × part rectangles, and part × part, then added. '
            + 'op: sqrt: √n lies between two whole-number squares; the next digit is found by trying tenths, then hundredths, so the '
            + 'interval shrinks around the root; a perfect square stops at once. Exact digits, no calculator.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            op: { type: 'string', enum: ['square', 'sqrt'], required: true, desc: 'square: n²; sqrt: √n' },
            n: { type: 'string', required: true, desc: 'the number as plain digits, e.g. "196", "2", "0.041"' },
            places: { type: 'number', min: 0, max: 4, desc: 'sqrt: decimal places wanted (default 2)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'whole, part, cross, answer, interval',
        example: { op: 'sqrt', n: '2' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            try { const N = dec(p.n); if (isZeroD(N)) return ['n must not be 0']; if (p.op === 'square' && N.dp > 3) return ['at most 3 decimal places']; if (p.op === 'sqrt' && N.i / P10(N.dp) > 99999n) return ['n must be below 100000']; } catch (x) { return [x.message]; }
            return [];
        },
        animate: { param: 'at', end: p => (p.at == null ? 0 : p.op === 'sqrt' ? sqEnd(sqrtPlan(p.n, p.places != null ? p.places : 2)) : 7.2), label: 't', scroll: true },
        compute(p) {
            if (p.op === 'square') { const N = dec(p.n); return { answer: decStr(mulD(N, N)) }; }
            const pl = sqrtPlan(p.n, p.places != null ? p.places : 2);
            return { answer: decStr(pl.rounded), exact: pl.exact, bracket: pl.rows.map(r => [decStr(r.lo), decStr(r.hi)]) };
        },
        readout(p) { const c = this.compute(p); return [[p.op === 'square' ? `${p.n}²` : `√${p.n}`, `${p.op === 'sqrt' && !c.exact ? '≈ ' : ''}${c.answer}`]]; },
        render(p, id, label) {
            const W = 640;
            if (p.op === 'square') {
                const N = dec(p.n), whole = BigInt(N.i / P10(N.dp)), fracD = subD(N, dec(String(whole))), t = p.at != null ? p.at : 7.2;
                const fracIsZero = isZeroD(fracD), wD = dec(String(whole));
                const side = 260, X0 = 60, Y0 = 40;
                const nv = Number(decStr(N)), wpx = nv ? side * Number(whole) / nv : 0, fpx = side - wpx;
                let g = '';
                const pieces = [];
                if (whole > 0n) pieces.push({ x: 0, y: 0, w: wpx, h: wpx, fill: '#BBF7D0', stroke: RESC, text: `${decStr(wD)} × ${decStr(wD)}`, val: mulD(wD, wD), part: 'whole', at: 1.2 });
                if (whole > 0n && !fracIsZero) {
                    pieces.push({ x: wpx, y: 0, w: fpx, h: wpx, fill: '#BFDBFE', stroke: NUMC, text: `${decStr(wD)} × ${decStr(fracD)}`, val: mulD(wD, fracD), part: 'cross', at: 2.3 });
                    pieces.push({ x: 0, y: wpx, w: wpx, h: fpx, fill: '#BFDBFE', stroke: NUMC, text: `${decStr(fracD)} × ${decStr(wD)}`, val: mulD(wD, fracD), part: 'cross', at: 3.0 });
                }
                if (!fracIsZero) pieces.push({ x: whole > 0n ? wpx : 0, y: whole > 0n ? wpx : 0, w: fpx, h: fpx, fill: '#EDE9FE', stroke: PURC, text: `${decStr(fracD)} × ${decStr(fracD)}`, val: mulD(fracD, fracD), part: 'part', at: 3.7 });
                g += rect(X0, Y0, side, side, 'none', C.ink, 2.4);
                g += tx(X0 + side / 2, Y0 - 12, decStr(N), { size: 18, anchor: 'middle', weight: 700 }) + tx(X0 - 12, Y0 + side / 2 + 6, decStr(N), { size: 18, anchor: 'end', weight: 700 });
                pieces.forEach(pc => {
                    const o = ph(t, pc.at, pc.at + 0.6);
                    if (o <= 0) return;
                    g += `<g data-figpart="${id}:${pc.part}"${op2(o)}>${rect(X0 + pc.x, Y0 + pc.y, pc.w, pc.h, pc.fill, pc.stroke, 1.6)}`;
                    if (pc.w > 62 && pc.h > 36) g += tx(X0 + pc.x + pc.w / 2, Y0 + pc.y + pc.h / 2 - 2, pc.text, { size: 15, anchor: 'middle', weight: 700, color: pc.stroke }) + tx(X0 + pc.x + pc.w / 2, Y0 + pc.y + pc.h / 2 + 18, `= ${decStr(pc.val)}`, { size: 15, anchor: 'middle', weight: 700, color: pc.stroke });
                    g += '</g>';
                });
                // the list at the right: each piece with its value, then the total
                const LX = X0 + side + 40;
                let ly = Y0 + 24;
                g += tx(LX, ly - 4, `${decStr(N)}² = ${decStr(N)} × ${decStr(N)}`, { size: 19, weight: 700 });
                ly += 34;
                let sum = dec('0');
                const seen = pieces.map(pc => pc.val);
                pieces.forEach((pc, k) => {
                    const o = ph(t, pc.at + 0.3, pc.at + 0.9);
                    sum = addD(sum, pc.val);
                    if (o > 0) g += tx(LX, ly, `${k ? '+ ' : '  '}${decStr(pc.val)}`, { size: 20, weight: 700, color: pc.stroke, opacity: o }) + tx(LX + 130, ly, pc.text, { size: 14, color: C.pencil, opacity: o });
                    ly += 30;
                });
                const total = mulD(N, N), to = ph(t, 4.8, 5.6);
                if (to > 0) { g += line(LX, ly - 20, LX + 120, ly - 20, C.ink, 2.4) + `<g data-figpart="${id}:answer">${tx(LX, ly + 8, `= ${decStr(total)}`, { size: 26, weight: 700, color: RESC, opacity: to })}</g>`; }
                const sayT = fracIsZero ? 'A square of side n has area n × n.' : 'Cut the side n into a whole part and a small part: the square falls into four pieces whose areas add up.';
                sayLines(sayT, 70).forEach((l, i) => { g += tx(30, Y0 + side + 34 + i * 22, l, { size: 16, color: C.pencil }); });
                return svgWrap(id, W, Y0 + side + 80, g, label || `${p.n} squared`);
            }
            // sqrt: the interval shrinks around the root
            const places = p.places != null ? p.places : 2, pl = sqrtPlan(p.n, places), t = p.at != null ? p.at : sqEnd(pl);
            let g = '';
            const rowH = 74, Y0 = 56;
            g += tx(30, 30, `√${decStr(pl.N)}: find numbers whose squares trap ${decStr(pl.N)}`, { size: 19, weight: 700 });
            pl.rows.forEach((r, k) => {
                const t0 = 0.8 + k * 1.5, o = ph(t, t0, t0 + 0.7);
                if (o <= 0) return;
                const y = Y0 + k * rowH, x1 = 70, x2 = 570, step = Math.pow(10, -r.place), root = Math.sqrt(Number(decStr(pl.N)));
                const lo = Number(decStr(r.lo)), hi = Number(decStr(r.hi)), mk = clamp((root - lo) / (hi - lo), 0, 1);
                g += `<g data-figpart="${id}:interval"${op2(o)}>`;
                g += line(x1, y + 22, x2, y + 22, C.ink, 3);
                for (let j = 0; j <= 10; j++) g += line(x1 + (x2 - x1) * j / 10, y + 15, x1 + (x2 - x1) * j / 10, y + 29, C.pencil, 1);
                g += rect(x1 - 1, y + 14, 2, 16, NUMC, null) + tx(x1, y + 52, `${decStr(r.lo)}² = ${decStr(r.loSq)}`, { size: 15, anchor: 'start', weight: 700, color: NUMC }) + tx(x2, y + 52, `${decStr(r.hi)}² = ${decStr(r.hiSq)}`, { size: 15, anchor: 'end', weight: 700, color: BADC });
                g += `<circle cx="${num(x1 + (x2 - x1) * mk, 1)}" cy="${y + 22}" r="6" style="fill:${RESC}"/>` + tx(x1 + (x2 - x1) * mk, y + 8, '√', { size: 16, anchor: 'middle', weight: 700, color: RESC });
                g += tx(x1, y + 8, decStr(r.lo), { size: 14, anchor: 'middle', color: NUMC }) + tx(x2, y + 8, decStr(r.hi), { size: 14, anchor: 'middle', color: BADC });
                g += '</g>';
            });
            const yEnd = Y0 + pl.rows.length * rowH + 10, to = ph(t, 0.8 + pl.rows.length * 1.5, 0.8 + pl.rows.length * 1.5 + 0.8);
            if (to > 0) {
                let line1;
                if (pl.exact) line1 = `${decStr(pl.rows[pl.rows.length - 1].lo)}² = ${decStr(pl.N)}, so √${decStr(pl.N)} = ${decStr(pl.rounded)} exactly.`;
                else line1 = `${decStr(pl.mid)}² = ${decStr(pl.midSq)} is ${pl.up ? 'less' : 'more'} than ${decStr(pl.N)}, so the root is ${pl.up ? 'above' : 'below'} the middle: √${decStr(pl.N)} ≈ ${decStr(pl.rounded)}.`;
                sayLines(line1, 64).forEach((l, i) => { g += tx(30, yEnd + 14 + i * 24, l, { size: 17, color: C.pencil, opacity: to }); });
                g += `<g data-figpart="${id}:answer">${tx(30, yEnd + 74, `√${decStr(pl.N)} ${pl.exact ? '=' : '≈'} ${decStr(pl.rounded)}`, { size: 28, weight: 700, color: RESC, opacity: to })}</g>`;
            }
            return svgWrap(id, W, yEnd + 100, g, label || `square root of ${p.n}`);
        }
    });

    F.sci = { dec, decStr, addD, subD, mulD, divD, shiftD, normSci, parseSci, sciPlan, colPlan, sqrtPlan, writePlan };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
