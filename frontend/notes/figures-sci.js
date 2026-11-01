/* ==========================================================================
   Science arithmetic (QXFigures pack) for the numbers of physics and chemistry: powers of ten, decimals that must line up,
   squares and roots. Load after figures-geom.js (same drawing kit and colour language as the maths tools). All arithmetic
   is exact (whole-number digits, no floating point), so a picture never shows 5.829999.

     sci_notation   a number as a × 10ⁿ (0.002 × 10⁰ → 0.02 × 10⁻¹ → 0.2 × 10⁻² → 2 × 10⁻³: the point moves one place and the
                    power changes at the same moment, so the two are seen to go together); products and
                    quotients (multiply the numbers, add or subtract the powers, then tidy so the number is between 1 and
                    10); sums and differences (give both the same power of ten first, then add the numbers)
     decimal_column a sum or difference of decimals in a column: the points sit under each other, missing places are filled
                    with 0, carries and borrows are written, and the answer's point drops straight down
     square_root    √n squeezed between two squares, digit by digit (squares as areas are multiply_model's, and the
                    (a + b)² picture is the mistake tool's square_sum)
     trig_value     exact special-angle sin/cos/tan and inverses with a signed reference triangle
     unit_convert   exact BigInt rational factor chains for length, time, speed, mass and energy
   ========================================================================== */
(function (root) {
    'use strict';
    const inNode = typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined';
    const F = root.QXFigures || (inNode ? require('./figures.js') : null);
    if (!F || !F.math2 || !F.math2.kit) throw new Error('figures-sci.js needs the maths packs loaded first');
    const { esc, num, checkParams } = F.kit;
    const { C, clamp, lerp, ease, tx, rect, line, svgWrap, caption } = F.math.kit;
    const { ph, op2 } = F.math2.kit;
    // These tools show numbers, so they use a plain, easy-to-read font instead of the handwriting of the other figures.
    const SCIFONT = "'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif";
    const sciWrap = (id, W, H, body, label) => svgWrap(id, W, H, body, label).replace('<svg ', `<svg style="font-family:${SCIFONT};font-variant-numeric:tabular-nums" `);
    const MINUS = '−';
    const NUMC = '#2F5BB7', POWC = '#B7791F', RESC = '#1E7B4E', BADC = '#C2402F', PURC = '#7C3AED';
    const sg = v => String(v).replace('-', MINUS);
    const SUPD = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '-': '⁻' };
    const sup = v => String(v).split('').map(c => SUPD[c] || c).join('');
    // "× 10" with its power as one text run, so the power always sits right after the 10 whatever the font's width is
    const tenPow = (x, y, size, e, o = {}) => `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${size}" font-weight="700" style="fill:${o.color || POWC}"><tspan style="fill-opacity:${o.baseOpacity != null ? o.baseOpacity : (o.opacity != null ? o.opacity : 1)}">× 10</tspan>`
        + `<tspan dx="2" dy="${num(o.dy != null ? o.dy : -0.5 * size, 1)}" font-size="${num(o.eSize || size * 0.62, 1)}" style="fill-opacity:${o.opacity != null ? o.opacity : 1}">${esc(e)}</tspan></text>`;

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
        // textLength pins each token to the width layoutTok gave it, so a wider or narrower font cannot make neighbours overlap
        const draw = (t, x, yy, sz, o) => (o > 0.01 ? tx(x, yy, t.text, { size: sz, anchor: 'middle', weight: 700, color: t.col, opacity: o })
            .replace('<text ', `<text textLength="${num((t.w != null ? t.w : String(t.text).length * 0.56) * sz, 1)}" lengthAdjust="spacingAndGlyphs" `) : '');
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
    // one place per step: the point and the power change together (MOVE s), then a short rest
    const WR_STEP = k => clamp(6.5 / Math.max(1, k), 0.3, 1.4);
    const WR_T0 = 0.8, WR_HOLD = 2.2;
    const writeEnd = w => WR_T0 + Math.abs(w.moves) * WR_STEP(Math.abs(w.moves)) + WR_HOLD;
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
                return sciWrap(id, W, H + 20, g, label || `${p.a} ${OPS[p.op]} ${p.b} in standard form`);
            }
            const w = writePlan(p.n), L = w.digits.length, steps = Math.abs(w.moves), dir = Math.sign(w.moves);
            const PW = 150, cw = Math.min(46, (W - PW - 40) / (L + 0.6)), x0 = 20 + (W - PW - 40 - L * cw) / 2, Y = 90, size = Math.min(40, cw * 0.95);
            const stepT = WR_STEP(steps), tm = Math.max(0, t - WR_T0), k = steps ? Math.min(steps, Math.floor(tm / stepT)) : 0;
            const within = steps && k < steps ? ph(tm - k * stepT, 0, stepT * 0.6) : 0;          // 0 → 1 while step k + 1 happens
            const pos = w.pointAt + dir * (k + within), expNow = k * -dir;                        // the power after k whole steps
            const doneAll = t >= WR_T0 + steps * stepT, tidy = ph(t, WR_T0 + steps * stepT + 0.2, WR_T0 + steps * stepT + 0.8);
            // the number as it reads with the point where it is now: 0.0020 → 0.02 …
            const valueAt = q => { let l = w.digits.slice(0, q).join('').replace(/^0+(?=\d)/, '') || '0', r = w.digits.slice(q).join('').replace(/0+$/, ''); return r ? `${l}.${r}` : l; };
            let g = '';
            g += `<g data-figpart="${id}:number">`;
            w.digits.forEach((d, i) => {
                const gone = (i < w.first || i > w.last) ? tidy : 0, sig = i >= w.first && i <= w.last;
                g += tx(x0 + i * cw + cw / 2, Y, d, { size, anchor: 'middle', weight: 700, color: sig ? NUMC : '#8892A6', opacity: 1 - gone * 0.85 });
            });
            g += '</g>';
            if (doneAll) g += rect(x0 + w.first * cw + 2, Y - size - 2, (w.last - w.first + 1) * cw - 4, size + 16, 'none', NUMC, 2, ` rx="8"${op2(tidy)}`);
            g += `<g data-figpart="${id}:point"><circle cx="${num(x0 + pos * cw, 1)}" cy="${Y + 4}" r="6" style="fill:${C.bad}"/></g>`;
            // the power of ten, drawn to the right of the number; the old exponent fades out while the new one comes in
            const PX = x0 + L * cw + 34, eOld = sg(expNow), eNew = sg(expNow - dir);
            const swapOut = ph(within, 0, 0.5), swapIn = ph(within, 0.5, 1);   // the old power leaves before the new one arrives, so the two never overlap
            g += `<g data-figpart="${id}:power">`;
            const eDy = -0.5 * size, mid = steps && k < steps;
            g += tenPow(PX, Y, size, eOld, { dy: eDy - swapOut * 10, opacity: mid ? 1 - swapOut : 1, baseOpacity: 1 });
            if (mid && swapIn > 0) g += tenPow(PX, Y, size, eNew, { dy: eDy + 10 - swapIn * 10, opacity: swapIn, baseOpacity: 0 });
            g += '</g>';
            // what each step does: the number grows or shrinks by 10, the power answers by the opposite, so the value stays
            if (steps && k < steps && within > 0.02 && within < 0.98) {
                const o = Math.sin(within * Math.PI);
                g += tx(x0 + L * cw / 2, Y - size - 24, dir > 0 ? '× 10' : '÷ 10', { size: 17, anchor: 'middle', weight: 700, color: NUMC, opacity: o });
                g += tx(PX + 2.1 * size, Y - size - 24, dir > 0 ? '÷ 10' : '× 10', { size: 17, anchor: 'middle', weight: 700, color: POWC, opacity: o });
            }
            // the ladder: every step written as an equal value
            const ladder = steps <= 6;
            let yy = Y + 52;
            const lineAt = (q, e, o, col, first) => { const vtxt = valueAt(q), xv = W / 2 + 10, sz = 24;
                return (first ? '' : tx(xv - 150, yy, '=', { size: sz, weight: 700, opacity: o })) + tx(xv, yy, vtxt, { size: sz, weight: 700, color: col || NUMC, opacity: o, anchor: 'end' })
                    + tenPow(xv + 12, yy, sz, sg(e), { color: col || POWC, opacity: o, dy: -12, eSize: 15 }); };
            if (ladder) {
                for (let j = 0; j <= steps; j++) {
                    const shown = j <= k ? 1 : j === k + 1 ? within : 0;
                    if (j === 0 && shown <= 0) continue;
                    if (j === 0) { g += lineAt(w.pointAt, 0, 1, null, true); yy += 34; continue; }
                    if (shown > 0.01) { const ln = lineAt(w.pointAt + dir * j, -dir * j, shown, j === steps && doneAll ? RESC : null); g += j === steps ? `<g data-figpart="${id}:result">${ln}</g>` : ln; }
                    yy += 34;
                }
            } else if (steps) { const ln = lineAt(Math.round(pos), expNow, 1, doneAll ? RESC : null); g += doneAll ? `<g data-figpart="${id}:result">${ln}</g>` : ln; }
            const baseY = ladder ? Y + 52 + (steps + 1) * 34 : Y + 70, nShow = String(p.n).length > 12 ? 'the number' : p.n;
            const sayStart = steps ? `Write ${nShow} × 10⁰. Now slide the point one place at a time towards the first non-zero digit ${w.digits[w.first]}: each place makes the number ${dir > 0 ? '10 times bigger' : '10 times smaller'}, so the power of ten changes by ${dir > 0 ? MINUS + '1' : '+1'} to keep the value the same.` : 'The point is already just after the first non-zero digit, so the power is 0.';
            const sayEnd = steps ? `${steps} place${steps === 1 ? '' : 's'} ${dir > 0 ? 'right' : 'left'}: the power is ${dir > 0 ? MINUS : '+'}${steps}, so ${nShow} = ${w.mant} × 10${sup(w.exp)}.` : `${p.n} = ${w.mant} × 10⁰.`;
            const sl = sayLines(doneAll ? sayEnd : sayStart, 62), H = baseY + 20 + Math.max(sayLines(sayStart, 62).length, sayLines(sayEnd, 62).length) * 24 + 16;
            sl.forEach((l, i2) => { g += tx(30, baseY + 20 + i2 * 24, l, { size: 17, color: C.pencil }); });
            return sciWrap(id, W, H, g, label || `${p.n} in standard form`);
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
            return sciWrap(id, W, Yres + 52 + 26 * 2 + 10, g, label || `${p.a} ${pl.sub ? '−' : '+'} ${p.b}`);
        }
    });
    const PAIRC = '#0E9F8E', PAIRBGC = '#CCF2EC';

    /* ================================================================ square_root */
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
    F.register('square_root', {
        title: 'Square roots: √n squeezed between two squares, digit by digit',
        use_when: 'A square root in physics or chemistry that is not a quick perfect square: √(2gh) = √196 = 14, √2, √19.6, √0.5. '
            + '√n lies between two whole-number squares; the next digit is found by trying tenths, then hundredths, so the '
            + 'interval shrinks around the root; a perfect square stops at once; the last place is rounded by testing the middle. '
            + 'Exact digits, no calculator. (Squares as areas: multiply_model, or mistake with case square_sum.)',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            n: { type: 'string', required: true, desc: 'the number as plain digits, e.g. "196", "2", "0.041"' },
            places: { type: 'number', min: 0, max: 4, desc: 'decimal places wanted (default 2)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'interval, answer',
        example: { n: '2' },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            try { const N = dec(p.n); if (isZeroD(N)) return ['n must not be 0']; if (N.i / P10(N.dp) > 99999n) return ['n must be below 100000']; } catch (x) { return [x.message]; }
            return [];
        },
        animate: { param: 'at', end: p => (p.at == null ? 0 : sqEnd(sqrtPlan(p.n, p.places != null ? p.places : 2))), label: 't', scroll: true },
        compute(p) {
            const pl = sqrtPlan(p.n, p.places != null ? p.places : 2);
            return { answer: decStr(pl.rounded), exact: pl.exact, bracket: pl.rows.map(r => [decStr(r.lo), decStr(r.hi)]) };
        },
        readout(p) { const c = this.compute(p); return [[`√${p.n}`, `${c.exact ? '' : '≈ '}${c.answer}`]]; },
        render(p, id, label) {
            const W = 640;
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
            return sciWrap(id, W, yEnd + 100, g, label || `square root of ${p.n}`);
        }
    });


    /* ================================================================ shared maths text
       Every tool that writes a fraction p/q, a square root or a power uses these, so they are drawn the same correct way
       everywhere: the bar is as wide as the wider part, a root sign carries its overline over the whole radicand, text is
       pinned to its slot width (any font) and nothing is placed by hand.

         R.exact('-sqrt2/2')          parse an exact value: sign, one fraction, surds (sqrt3, sqrt(3), √3, 1/sqrt2)
         R.frac(n, d) R.sqrt(x) R.sup(b, e) R.t('text') R.row([...]) R.gap(0.3) R.minus()      the pieces
         R.draw(node, x, y, size, color, opacity) -> { svg, w }     x = left edge, y = text baseline
         R.measure(node, size) -> { w, up, dn }                      R.slots(frac, x, y, size) -> where n and d sit    */
    const RW = 0.6;   // average width of a bold glyph, in em
    const R = {
        t: (s, o = {}) => ({ k: 't', s: String(s), o }),
        frac: (n, d, o = {}) => ({ k: 'f', n, d, o }),
        sqrt: (x, o = {}) => ({ k: 'r', x, o }),
        sup: (b, e, o = {}) => ({ k: 's', b, e, o }),
        sub: (b, e, o = {}) => ({ k: 'b', b, e, o }),
        row: (xs, o = {}) => ({ k: 'row', xs, o }),
        gap: (w, up, dn) => ({ k: 'g', w, up: up || 0, dn: dn || 0 }),
        minus: (o = {}) => ({ k: 'm', o }),
        vbar: (o = {}) => ({ k: 'v', o }),   // a thin vertical bar for |A| (the bold font's | is a heavy block)
        acc: (b, kind, o = {}) => ({ k: 'c', b, kind, o }),   // an accent over a node: vec (arrow), hat, dot
        int: (lo, hi, o = {}) => ({ k: 'i', lo, hi, o })   // an integral sign with its limits stacked beside it
    };
    R.exact = (str, o = {}) => {
        let s = String(str).replace(/−/g, '-').replace(/\s+/g, '').replace(/√\(?(\d+)\)?/g, 'sqrt$1').replace(/sqrt\((\d+)\)/g, 'sqrt$1');
        const neg = s[0] === '-'; if (neg) s = s.slice(1);
        const atom = q => { const m = /^sqrt(\d+)$/.exec(q); return m ? R.sqrt(R.t(m[1], o), o) : R.t(q, o); };
        const part = q => { const [b, e] = q.split('^'); return e == null ? atom(b) : R.sup(atom(b), R.t(e.replace(/^\((.*)\)$/, '$1'), o), o); };
        const [a, b] = s.split('/'), core = b == null ? part(a) : R.frac(part(a), part(b), o);
        return neg ? R.row([R.minus(o), R.gap(0.1), core], o) : core;
    };
    const rtw = str => String(str).length - 0.5 * (String(str).match(/ /g) || []).length;   // a space is half a glyph
    const rFracGeo = (n, s) => { const a = R.measure(n.n, s), b = R.measure(n.d, s), ax = 0.32 * s, g = 0.16 * s;
        return { a, b, ax, g, w: Math.max(a.w, b.w) + 0.4 * s }; };
    R.measure = (n, s) => {
        switch (n.k) {
            case 't': { const z = s * (n.o.scale || 1); return { w: rtw(n.s) * RW * z, up: 0.74 * z, dn: 0.2 * z }; }
            case 'g': return { w: n.w * s, up: (n.up || 0) * s, dn: (n.dn || 0) * s };
            case 'm': return { w: 0.5 * s, up: 0.4 * s, dn: 0 };
            case 'row': { let w = 0, up = 0, dn = 0; n.xs.forEach(x => { const m = R.measure(x, s); w += m.w; up = Math.max(up, m.up); dn = Math.max(dn, m.dn); }); return { w, up, dn }; }
            case 'f': { const g = rFracGeo(n, s); return { w: g.w, up: g.ax + g.g + g.a.dn + g.a.up, dn: g.b.up + g.b.dn + g.g - g.ax }; }
            case 'r': { const m = R.measure(n.x, s); return { w: m.w + 0.8 * s, up: m.up + 0.22 * s, dn: m.dn }; }
            case 's': { const a = R.measure(n.b, s), e = R.measure(n.e, s * 0.62); return { w: a.w + e.w + 0.04 * s, up: Math.max(a.up, 0.42 * s + e.up), dn: a.dn }; }
            case 'b': { const a = R.measure(n.b, s), e = R.measure(n.e, s * 0.62); return { w: a.w + e.w + 0.04 * s, up: a.up, dn: Math.max(a.dn, 0.2 * s + e.dn) }; }
            case 'v': return { w: 0.3 * s, up: 0.78 * s, dn: 0.12 * s };
            case 'c': { const m = R.measure(n.b, s); return { w: m.w, up: Math.max(m.up, 0.74 * s) + 0.3 * s, dn: m.dn }; }
            case 'i': { const g = 0.52 * s, hi = n.hi ? R.measure(n.hi, s * 0.6) : { w: 0, up: 0, dn: 0 }, lo = n.lo ? R.measure(n.lo, s * 0.6) : { w: 0, up: 0, dn: 0 };
                return { w: g + Math.max(hi.w, lo.w) + 0.12 * s, up: Math.max(1.2 * s, 0.82 * s + hi.up), dn: Math.max(0.6 * s, 0.72 * s + lo.dn) }; }
        }
        return { w: 0, up: 0, dn: 0 };
    };
    R.slots = (n, x, y, s) => { const g = rFracGeo(n, s), axis = y - g.ax;
        return { n: { cx: x + g.w / 2, y: axis - g.g - g.a.dn, w: g.a.w }, d: { cx: x + g.w / 2, y: axis + g.g + g.b.up, w: g.b.w }, axis, w: g.w }; };
    R.draw = (n, x, y, s, c, op) => {
        const col = (n.o && n.o.color) || c, o = op == null ? 1 : op, sw = Math.max(1.6, 0.075 * s);
        switch (n.k) {
            case 't': { const z = s * (n.o.scale || 1), w = rtw(n.s) * RW * z;
                return { svg: tx(x, y, n.s, { size: z, weight: 700, color: col, opacity: o }).replace('<text ', `<text textLength="${num(w, 1)}" lengthAdjust="spacingAndGlyphs" `), w }; }
            case 'g': return { svg: '', w: n.w * s };
            case 'm': return { svg: line(x + 0.04 * s, y - 0.32 * s, x + 0.46 * s, y - 0.32 * s, col, sw).replace('/>', ` opacity="${num(o, 2)}"/>`), w: 0.5 * s };
            case 'row': { let cx = x, svg = ''; n.xs.forEach(q => { const d = R.draw(q, cx, y, s, col, o); svg += d.svg; cx += d.w; }); return { svg, w: cx - x }; }
            case 'f': { const g = rFracGeo(n, s), w = g.w, axis = y - g.ax;
                const a = R.draw(n.n, x + (w - g.a.w) / 2, axis - g.g - g.a.dn, s, col, o), b = R.draw(n.d, x + (w - g.b.w) / 2, axis + g.g + g.b.up, s, col, o);
                return { svg: a.svg + b.svg + line(x + 0.06 * s, axis, x + w - 0.06 * s, axis, col, sw).replace('/>', ` opacity="${num(o, 2)}"/>`), w }; }
            case 'r': { const m = R.measure(n.x, s), r = R.draw(n.x, x + 0.72 * s, y, s, col, o), top = y - m.up - 0.1 * s, x1 = x + 0.72 * s + m.w + 0.04 * s;
                const path = `M${num(x + 0.04 * s, 1)} ${num(y - 0.32 * s, 1)} L${num(x + 0.17 * s, 1)} ${num(y - 0.42 * s, 1)} L${num(x + 0.38 * s, 1)} ${num(y + 0.08 * s, 1)} L${num(x + 0.66 * s, 1)} ${num(top, 1)} H${num(x1, 1)}`;
                return { svg: `<path d="${path}" fill="none" stroke="${col}" stroke-width="${num(sw, 2)}" stroke-linejoin="round" stroke-linecap="round" opacity="${num(o, 2)}"/>` + r.svg, w: m.w + 0.8 * s }; }
            case 's': { const a = R.draw(n.b, x, y, s, col, o), e = R.draw(n.e, x + a.w + 0.04 * s, y - 0.42 * s, s * 0.62, col, o);
                return { svg: a.svg + e.svg, w: a.w + e.w + 0.04 * s }; }
            case 'b': { const a = R.draw(n.b, x, y, s, col, o), e = R.draw(n.e, x + a.w + 0.04 * s, y + 0.2 * s, s * 0.62, col, o);
                return { svg: a.svg + e.svg, w: a.w + e.w + 0.04 * s }; }
            case 'v': return { svg: line(x + 0.15 * s, y - 0.78 * s, x + 0.15 * s, y + 0.12 * s, col, Math.max(1.4, 0.07 * s)).replace('/>', ` opacity="${num(o, 2)}"/>`), w: 0.3 * s };
            case 'c': { const m = R.measure(n.b, s), b = R.draw(n.b, x, y, s, col, o), top = y - Math.max(m.up, 0.74 * s) - 0.1 * s, sw = Math.max(1.4, 0.07 * s), cx = x + m.w / 2;
                let g = '';
                if (n.kind === 'hat') g = `<path d="M${num(cx - 0.22 * s, 1)} ${num(top, 1)} L${num(cx, 1)} ${num(top - 0.2 * s, 1)} L${num(cx + 0.22 * s, 1)} ${num(top, 1)}" fill="none" stroke="${col}" stroke-width="${num(sw, 2)}" stroke-linecap="round" stroke-linejoin="round" opacity="${num(o, 2)}"/>`;
                else if (n.kind === 'dot') g = `<circle cx="${num(cx, 1)}" cy="${num(top - 0.08 * s, 1)}" r="${num(0.07 * s, 1)}" fill="${col}" opacity="${num(o, 2)}"/>`;
                else if (n.kind === 'bar') g = line(x + 0.05 * s, top - 0.05 * s, x + m.w - 0.05 * s, top - 0.05 * s, col, sw).replace('/>', ` opacity="${num(o, 2)}"/>`);
                else g = `<path d="M${num(x + 0.06 * s, 1)} ${num(top - 0.06 * s, 1)} H${num(x + m.w - 0.04 * s, 1)} M${num(x + m.w - 0.2 * s, 1)} ${num(top - 0.2 * s, 1)} L${num(x + m.w - 0.04 * s, 1)} ${num(top - 0.06 * s, 1)} L${num(x + m.w - 0.2 * s, 1)} ${num(top + 0.08 * s, 1)}" fill="none" stroke="${col}" stroke-width="${num(sw, 2)}" stroke-linecap="round" stroke-linejoin="round" opacity="${num(o, 2)}"/>`;
                return { svg: b.svg + g, w: m.w }; }
            case 'i': { const m = R.measure(n, s), g = 0.52 * s;
                const sign = `<path d="M${num(x + 0.4 * s, 1)} ${num(y - 1.05 * s, 1)} C${num(x + 0.24 * s, 1)} ${num(y - 1.25 * s, 1)} ${num(x + 0.24 * s, 1)} ${num(y - 0.8 * s, 1)} ${num(x + 0.24 * s, 1)} ${num(y - 0.3 * s, 1)} L${num(x + 0.24 * s, 1)} ${num(y + 0.3 * s, 1)} C${num(x + 0.24 * s, 1)} ${num(y + 0.75 * s, 1)} ${num(x + 0.06 * s, 1)} ${num(y + 0.55 * s, 1)} ${num(x + 0.02 * s, 1)} ${num(y + 0.4 * s, 1)}" fill="none" stroke="${col}" stroke-width="${num(Math.max(1.8, 0.1 * s), 2)}" stroke-linecap="round" opacity="${num(o, 2)}"/>`;
                const hi = n.hi ? R.draw(n.hi, x + g * 1.0, y - 0.82 * s, s * 0.6, col, o).svg : '', lo = n.lo ? R.draw(n.lo, x + g * 0.3, y + 0.72 * s, s * 0.6, col, o).svg : '';
                return { svg: sign + hi + lo, w: m.w }; }
        }
        return { svg: '', w: 0 };
    };
    R.center = (n, cx, y, s, c, op) => { const m = R.measure(n, s); return R.draw(n, cx - m.w / 2, y, s, c, op); };

    /* ================================================================ trig_value */
    // Exact table entries are symbolic strings. No Math.sin/cos/tan, degree-to-radian
    // conversion, or floating-point evaluation is used for a trigonometric result.
    const TRIG = {
        0: { sin: '0', cos: '1', tan: '0', opp: '0', adj: '1', hyp: '1' },
        30: { sin: '1/2', cos: 'sqrt3/2', tan: '1/sqrt3', opp: '1', adj: '√3', hyp: '2' },
        45: { sin: '1/sqrt2', cos: '1/sqrt2', tan: '1', opp: '1', adj: '1', hyp: '√2' },
        60: { sin: 'sqrt3/2', cos: '1/2', tan: 'sqrt3', opp: '√3', adj: '1', hyp: '2' },
        90: { sin: '1', cos: '0', tan: null, opp: '1', adj: '0', hyp: '1' }
    };
    const SPECIAL = [0, 30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 360];
    const TRIG_FNS = ['sin', 'cos', 'tan', 'asin', 'acos', 'atan'];
    // The textbook forms are 1/√2 and 1/√3; the rationalised spellings √2/2 and √3/3 are accepted and read as the same value.
    const canonicalTrig = s => String(s).trim().replace(/\s+/g, '').replace(/−/g, '-')
        .replace(/√\(?([23])\)?/g, 'sqrt$1').replace(/sqrt\(([23])\)/g, 'sqrt$1')
        .replace(/^(-?)sqrt2\/2$/, '$11/sqrt2').replace(/^(-?)sqrt3\/3$/, '$11/sqrt3');
    const signedTrig = (s, negative) => (negative && s !== '0' ? '-' + s : s);
    function directTrig(fn, angle) {
        const a = angle < 0 ? angle + 360 : angle === 360 ? 0 : angle;
        const ref = a <= 90 ? a : a <= 180 ? 180 - a : a <= 270 ? a - 180 : 360 - a;
        const table = TRIG[ref];
        if (!table) throw new Error('angle must be one of the supported special angles');
        if (fn === 'tan' && table.tan == null) throw new Error('tan is undefined at 90° and 270°');
        const neg = fn === 'sin' ? a > 180 && a < 360
            : fn === 'cos' ? a > 90 && a < 270
            : (a > 90 && a < 180) || (a > 270 && a < 360);
        const quadrant = a === 0 || a === 90 || a === 180 || a === 270 ? 'axis'
            : a < 90 ? 'I' : a < 180 ? 'II' : a < 270 ? 'III' : 'IV';
        return { fn, angle, ref, quadrant, negative: !!neg, value: signedTrig(table[fn], neg), sides: table };
    }
    const INVERSE_ANGLES = {
        asin: [-90, -60, -45, -30, 0, 30, 45, 60, 90],
        acos: [0, 30, 45, 60, 90, 120, 135, 150, 180],
        atan: [-60, -45, -30, 0, 30, 45, 60]
    };
    function trigPlan(p) {
        if (TRIG_FNS.indexOf(p.fn) < 0) throw new Error('fn must be sin, cos, tan, asin, acos or atan');
        if (p.fn[0] !== 'a') {
            if (p.angle == null || typeof p.angle !== 'number' || !Number.isInteger(p.angle) || SPECIAL.indexOf(p.angle) < 0)
                throw new Error('angle must be a special whole-number degree between 0 and 360');
            if (p.value != null) throw new Error('value is only for inverse functions');
            const t = directTrig(p.fn, p.angle);
            return Object.assign(t, { answer: t.value, input: p.fn + '(' + p.angle + '°)' });
        }
        if (p.angle != null) throw new Error('angle is only for sin, cos and tan');
        if (typeof p.value !== 'string' || !p.value.trim()) throw new Error('value must be an exact string such as 1/2 or sqrt3/2');
        const value = canonicalTrig(p.value), forward = p.fn.slice(1);
        if (!/^-?(?:0|1|2|1\/2|1\/sqrt2|sqrt3\/2|1\/sqrt3|sqrt3)$/.test(value))
            throw new Error('value must be one of the supported exact fractions or surds');
        const found = INVERSE_ANGLES[p.fn].find(a => directTrig(forward, a).value === value);
        if (found == null) throw new Error((p.fn === 'asin' || p.fn === 'acos')
            ? 'value is outside [-1, 1] or is not a supported exact special-angle value'
            : 'value does not correspond to a supported special-angle tangent');
        const t = directTrig(forward, found);
        return Object.assign(t, { inverse: true, requested: p.fn, input: p.fn + '(' + value + ')', answer: String(found) + '°' });
    }
    const sciSlot = (x, y, str, width, opts = {}) => {
        // Explicit SVG glyph-length cap reserves this text's entire slot regardless of font.
        const size = opts.size || 18, natural = String(str).length * size * 0.54;
        const drawn = Math.max(8, Math.min(width, natural));
        return tx(x, y, String(str), opts).replace('<text ',
            '<text textLength="' + num(drawn, 1) + '" lengthAdjust="spacingAndGlyphs" ');
    };
    const prettySurd = x => String(x).replace(/sqrt(\d)/g, '√$1').replace(/^-/, '−');
    // Pixel coordinates only: millionths of a unit, rounded below a thousandth of
    // a pixel at this scale. Results always come from TRIG, never this drawing table.
    const TRIG_XY = { 0: [1000000, 0], 30: [866025, 500000], 45: [707107, 707107], 60: [500000, 866025], 90: [0, 1000000] };
    const sciPart = (id, part, body, extra = '') => `<g data-figpart="${esc(id)}:${part}"${extra}>${body}</g>`;
    const sciFrame = (id, h, body, label, part) => sciWrap(id, 400, h, body, label)
        .replace('<rect ', `<rect data-figpart="${esc(id)}:${part}" `);
    function trigXY(t, radius, signed = false) {
        const xy = TRIG_XY[t.ref], a = (t.angle + 360) % 360;
        return [radius * xy[0] / 1000000 * (signed && a > 90 && a < 270 ? -1 : 1),
            radius * xy[1] / 1000000 * (signed && a > 180 ? -1 : 1)];
    }
    // SVG rotates the radius and point together; pathLength makes the swept arc
    // use degrees. Neither operation evaluates a floating-point trig value in JS.
    const trigArc = angle => `<circle r="30" pathLength="360" fill="none" stroke="${POWC}" stroke-width="2.5" stroke-dasharray="${num(Math.abs(angle), 3)} 360" transform="scale(1 ${angle < 0 ? 1 : -1})"/>`;
    function trigSweep(cx, cy, radius, angle, progress) {
        const swept = angle * ease(progress);
        return `<g transform="translate(${cx} ${cy})">` + trigArc(swept)
            + `<g transform="rotate(${num(-swept, 3)})">`
            + line(0, 0, radius, 0, NUMC, 3)
            + `<circle cx="${radius}" r="5" fill="${NUMC}"/></g></g>`;
    }
    function trigFraction(x, y, numerator, denominator, width, color) {
        if (!denominator) return sciSlot(x + width / 2, y, numerator, width, { size: 24, anchor: 'middle', weight: 700, color });
        return sciSlot(x + width / 2, y - 17, numerator, width, { size: 22, anchor: 'middle', weight: 700, color })
            + line(x, y - 9, x + width, y - 9, color, 1.7)
            + sciSlot(x + width / 2, y + 16, denominator, width, { size: 22, anchor: 'middle', weight: 700, color });
    }
    const HALF = { 30: [0.9659, 0.2588], 45: [0.9239, 0.3827], 60: [0.866, 0.5] };   // pixel placement of the angle label only
    const eqRow = (left, node) => R.row([R.t(left), R.gap(0.3), R.t('='), R.gap(0.3), node]);
    const INV = { asin: 'sin⁻¹', acos: 'cos⁻¹', atan: 'tan⁻¹' };   // textbook names for the inverse functions
    const TEAL = '#0E7490', TRIG_END = 10.6;
    const trigEnd = p => { try { const t = trigPlan(p); return t.ref === 0 || t.ref === 90 ? 4.6 : TRIG_END; } catch (e) { return TRIG_END; } };
    F.register('trig_value', {
        title: 'Exact trig special angles and inverse values with reference triangles',
        use_when: 'Exact sin, cos, tan (special angles through 360°) or inverse values; show a reference triangle, signed quadrant and exact symbolic ratio.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            fn: { type: 'string', required: true, enum: TRIG_FNS, desc: 'sin, cos, tan, asin, acos, atan' },
            angle: { type: 'number', desc: 'whole-number special angle from 0 through 360 degrees (direct functions only)' },
            value: { type: 'string', desc: 'exact string for inverse functions, e.g. 1/2, sqrt3/2, -sqrt2/2' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'reference, triangle, angle, circle, point, opposite, adjacent, hypotenuse, quadrant, ratio, value, answer',
        example: { fn: 'sin', angle: 30 },
        validate(p) {
            const errors = checkParams(this.params, p);
            if (errors.length) return errors;
            try { trigPlan(p); } catch (e) { return [e.message]; }
            return [];
        },
        animate: { param: 'at', end: p => trigEnd(p), label: 't', scroll: true },
        compute(p) {
            const t = trigPlan(p);
            return { answer: t.answer, exact: true, reference_angle: t.ref, quadrant: t.quadrant, ratio: t.value };
        },
        readout(p) { const t = trigPlan(p); return [[t.input, t.answer, 'good']]; },
        render(p, id, label) {
            const t = trigPlan(p), end = trigEnd(p), time = p.at == null ? end : p.at, S = t.sides, axis = t.ref === 0 || t.ref === 90;
            const cx = 108, cy = 192, r = 78, A = { x: 232, y: 270 }, L = 130;
            const [X, Y] = trigXY(t, r, true), sx = X < 0 ? -1 : 1, sy = Y < 0 ? -1 : 1;
            const xy = TRIG_XY[t.ref], bw = L * xy[0] / 1000000, bh = L * xy[1] / 1000000, B = { x: A.x + bw, y: A.y }, M = { x: A.x + bw / 2, y: A.y - bh / 2 };
            const nameNs = t.fn === 'cos' ? 'adj' : 'opp', nameDs = t.fn === 'tan' ? 'adj' : 'hyp', RT = { nStr: S[nameNs], dStr: S[nameDs] };
            const T = axis ? { sweep: ph(time, 0.4, 2.2), coord: ph(time, 2.4, 3.4), ans: ph(time, 3.8, 4.5) }
                : { sweep: ph(time, 0.4, 2.2), legs: ph(time, 2.2, 3), sign: ph(time, 3, 3.6), copy: ph(time, 3.6, 5.2), sides: ph(time, 5.2, 6), words: ph(time, 6, 6.8), fly: ph(time, 6.8, 8.2), exact: ph(time, 8.2, 9), ans: ph(time, 9.4, 10.2) };
            const drawR = (n, x, y, s, c, o) => R.draw(n, x, y, s, c, o).svg;
            const fname = t.fn, angTxt = fname + '(' + sg(t.angle) + '°)';
            let body = sciPart(id, 'reference', sciSlot(18, 32, t.inverse ? INV[t.requested] + '(' + prettySurd(canonicalTrig(p.value)) + ')' : prettySurd(t.input), 364, { size: 24, weight: 700, color: NUMC })
                + sciSlot(18, 62, t.inverse ? 'Which angle has ' + fname + ' θ = ' + prettySurd(canonicalTrig(p.value)) + '?' : axis ? 'Sweep the point round the unit circle' : 'Unit circle → copy the triangle → read the ratio', 364, { size: 15, color: C.pencil }));
            // The unit circle, the swept ray and (for inverse sin / cos) the known coordinate.
            let circ = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${C.faint}" stroke-width="2"/>`
                + line(cx - r - 12, cy, cx + r + 12, cy, C.pencil, 1) + line(cx, cy - r - 12, cx, cy + r + 12, C.pencil, 1)
                + sciSlot(cx + r + 2, cy + 15, 'x', 12, { size: 13 }) + sciSlot(cx - 16, cy - r - 8, 'y', 12, { size: 13 })
                + sciSlot(18, 94, 'Unit circle · radius 1', 150, { size: 13, color: C.pencil });
            if (t.inverse && (t.requested === 'asin' || t.requested === 'acos')) {
                const o = ph(time, 0.1, 0.5), sin = t.requested === 'asin';
                circ += (sin ? line(cx - r - 8, cy - Y, cx + r + 8, cy - Y, RESC, 1.6, '5 4') : line(cx + X, cy - r - 8, cx + X, cy + r + 8, RESC, 1.6, '5 4')).replace('/>', ` opacity="${num(o, 2)}"/>`)
                    + drawR(R.exact(t.value), sin ? cx - r - 8 : cx + X + 5, sin ? cy - Y - 4 : cy + r + 24, 13, RESC, o);   // acos: label at the foot of the line, clear of the y-axis name
            }
            body += sciPart(id, 'circle', circ);
            body += sciPart(id, 'point', trigSweep(cx, cy, r, t.angle, T.sweep));
            body += sciPart(id, 'angle', sciSlot(18, axis ? 284 : 294, 'θ = ' + sg(t.angle) + '°', 120, { size: 17, color: POWC, weight: 700 }), op2(ph(time, 1.8, 2.3)));
            if (axis) {
                // Compact on purpose: the working sits beside the circle, so the whole figure stays on a phone screen while it plays.
                const xv = directTrig('cos', t.angle).value, yv = directTrig('sin', t.angle).value, rx = 212;
                body += sciPart(id, 'ratio', drawR(R.row([R.t('(x, y)'), R.gap(0.3), R.t('=')]), rx, 124, 19, NUMC, T.coord)
                    + drawR(R.row([R.t('('), R.exact(xv), R.t(','), R.gap(0.3), R.exact(yv), R.t(')')]), rx, 158, 26, NUMC, T.coord)
                    + drawR(R.row([R.t('so ' + fname + ' θ =')].concat(fname === 'tan' ? [] : [R.gap(0.3), R.t(fname === 'sin' ? 'y' : 'x')])), rx, 206, 19, POWC, T.coord)
                    + drawR(R.row([R.t('='), R.gap(0.3), fname === 'tan' ? R.frac(R.exact(yv), R.exact(xv)) : R.exact(t.value)]), rx, 242, 26, POWC, T.coord));
                body += sciPart(id, 'answer', rect(12, 300, 376, 54, '#E5F5EC', RESC, 1, ' rx="9"')
                    + drawR(t.inverse ? R.row([R.t(INV[t.requested] + '('), R.exact(canonicalTrig(p.value)), R.t(')'), R.gap(0.3), R.t('='), R.gap(0.3), R.t(t.answer)]) : eqRow(angTxt, R.exact(t.value)), 26, 336, 26, RESC, 1), op2(T.ans));
                return sciFrame(id, 372, body, label || 'Exact trigonometry on the unit circle', 'reference');
            }
            const sideCol = { adjacent: TEAL, opposite: POWC, hypotenuse: NUMC };
            const used = fname === 'sin' ? ['opposite', 'hypotenuse'] : fname === 'cos' ? ['adjacent', 'hypotenuse'] : ['opposite', 'adjacent'];
            const hot = time >= 6 && time < 8.6;
            const width = side => (hot && used.includes(side) ? 5 : 3);
            const u = T.copy, dashed = u > 0.01 ? '4 4' : undefined, fade = 1 - 0.55 * Math.min(1, u * 3);
            // Legs of the triangle inside the circle (cos is the x leg, sin the y leg); they stay behind as a ghost when the copy leaves.
            let legs = line(cx, cy, cx + X, cy, TEAL, 3, dashed) + line(cx + X, cy, cx + X, cy - Y, POWC, 3, dashed)
                + drawR(R.t('cos θ'), cx + X / 2 - 15, cy + (sy > 0 ? 16 : -7), 12, TEAL, 1)
                + drawR(R.t('sin θ'), Math.max(4, cx + X + (sx > 0 ? 6 : -40)), cy - Y / 2 + 4, 12, POWC, 1);
            body += sciPart(id, 'adjacent', legs, op2(T.legs * fade));
            // The copy: the same three sides, lifted out of the circle, turned the right way round and enlarged.
            if (u > 0.001) {
                const kx = lerp(1, sx * L / r, u), ky = lerp(1, sy * L / r, u), tx0 = lerp(cx, A.x, u), ty0 = lerp(cy, A.y, u);
                // Three decimals: the copy is scaled up, so the legs must keep their exact proportions.
                const ns = (x1, y1, x2, y2, c, w) => `<line vector-effect="non-scaling-stroke" x1="${num(x1, 3)}" y1="${num(y1, 3)}" x2="${num(x2, 3)}" y2="${num(y2, 3)}" style="stroke:${c}" stroke-width="${w}" stroke-linecap="round"/>`;
                body += `<g data-figpart="${esc(id)}:triangle" transform="translate(${num(tx0, 2)} ${num(ty0, 2)}) scale(${num(kx, 4)} ${num(ky, 4)})">`
                    + ns(0, 0, X, 0, TEAL, width('adjacent')) + ns(X, 0, X, -Y, POWC, width('opposite')) + ns(0, 0, X, -Y, NUMC, width('hypotenuse')) + '</g>';
            }
            body += sciPart(id, 'quadrant', sciSlot(18, 326, 'Quadrant ' + t.quadrant + ' · x ' + (X < 0 ? '−' : '+') + ', y ' + (Y < 0 ? '−' : '+') + ' · ' + fname + ' is ' + (t.negative ? 'negative' : 'positive'), 364, { size: 15, color: POWC }), op2(T.sign));
            // Names of the sides on the landed triangle, and its reference angle.
            const sideNode = (nm, v) => R.row([R.t(nm, { scale: 0.85 }), R.gap(0.25), R.exact(v)]);
            const nodes = { adjacent: sideNode('adj', S.adj), opposite: sideNode('opp', S.opp), hypotenuse: sideNode('hyp', S.hyp) };
            const lblSize = 15, nm = side => R.measure(nodes[side], lblSize).w;
            const pos = {
                adjacent: { x: (A.x + B.x) / 2 - nm('adjacent') / 2, y: A.y + 24 },
                opposite: { x: B.x + 8, y: A.y - bh / 2 + 5 },
                hypotenuse: { x: M.x - 10 - nm('hypotenuse'), y: M.y - 8 }
            };
            const valX = side => pos[side].x + R.measure(R.row([R.t(side === 'adjacent' ? 'adj' : side === 'opposite' ? 'opp' : 'hyp', { scale: 0.85 }), R.gap(0.25)]), lblSize).w;
            let sides = `<g transform="translate(${A.x} ${A.y})" opacity="${num(T.sides, 2)}">${trigArc(t.ref)}</g>` + sciSlot(A.x + 50 * HALF[t.ref][0] - 11, A.y - 50 * HALF[t.ref][1] + 5, t.ref + '°', 24, { size: 12, color: POWC, weight: 700 })
                + rect(B.x - 10, A.y - 10, 10, 10, 'none', C.pencil, 1);
            body += sciPart(id, 'angle', sides, op2(T.sides));
            Object.keys(nodes).forEach(side => { body += sciPart(id, side, drawR(nodes[side], pos[side].x, pos[side].y, lblSize, sideCol[side], 1), op2(T.sides)); });
            // The ratio: the words appear, then the two values fly from the triangle into the fraction.
            const YR = 392, axisY = YR - 0.32 * 22, nameN = fname === 'cos' ? 'adjacent' : 'opposite', nameD = fname === 'tan' ? 'adjacent' : 'hypotenuse';
            const label0 = R.row([R.t(fname + ' θ', { color: NUMC }), R.gap(0.25), R.t('='), R.gap(0.3)]), FL = 18 + R.measure(label0, 22).w;
            const wWords = Math.max(nameN.length, nameD.length) * RW * 16 + 9, valN = R.exact(S[nameN === 'adjacent' ? 'adj' : 'opp']), valD = R.exact(S[nameD === 'hypotenuse' ? 'hyp' : 'adj']);
            const wVals = R.measure(R.frac(valN, valD), 24).w, Wf = lerp(wWords, wVals, T.fly), fcx = FL + Wf / 2;
            let ratio = drawR(label0, 18, YR, 22, NUMC, 1) + line(FL + 3, axisY, FL + Wf - 3, axisY, C.ink, 2);
            const wordO = 1 - T.fly;
            ratio += tx(fcx, axisY - 7, nameN, { size: 16, anchor: 'middle', weight: 700, color: sideCol[nameN], opacity: wordO }).replace('<text ', `<text textLength="${num(nameN.length * RW * 16, 1)}" lengthAdjust="spacingAndGlyphs" `)
                + tx(fcx, axisY + 18, nameD, { size: 16, anchor: 'middle', weight: 700, color: sideCol[nameD], opacity: wordO }).replace('<text ', `<text textLength="${num(nameD.length * RW * 16, 1)}" lengthAdjust="spacingAndGlyphs" `);
            const fly = (val, side, endCy, toY) => {
                const from = { x: valX(side), y: pos[side].y, s: lblSize }, w24 = R.measure(val, 24).w;
                const to = { x: fcx - w24 / 2, y: toY, s: 24 };
                return drawR(val, lerp(from.x, to.x, T.fly), lerp(from.y, to.y, T.fly), lerp(from.s, to.s, T.fly), sideCol[side], 1);
            };
            const valueTokens = T.fly > 0.001 ? fly(valN, nameN, fcx, axisY - 8.6) + fly(valD, nameD, fcx, axisY + 21.6) : '';
            body += sciPart(id, 'ratio', ratio, op2(T.words)) + sciPart(id, 'value', valueTokens);
            // Sign from the quadrant, and the tidy exact value.
            const YE = YR + 64, nStr = RT.nStr, dStr = RT.dStr;
            const ratioNode = dStr === '1' ? R.exact(nStr) : R.frac(R.exact(nStr), R.exact(dStr));
            const ratioStr = (t.negative ? '-' : '') + (dStr === '1' ? nStr : nStr + '/' + dStr), sameAsValue = canonicalTrig(ratioStr) === t.value;
            const sign = t.negative ? [R.minus({ color: POWC }), R.gap(0.1)] : [];
            const head = R.row([R.t(angTxt, { color: NUMC }), R.gap(0.25)]), lead = [head, R.t('='), R.gap(0.25)];
            // Row 1: the ratio of the sides, with the sign from the quadrant (and its tidy value when no root sits under the bar).
            const eq = R.row(lead.concat(sign, [ratioNode], sameAsValue ? [] : [R.gap(0.3), R.t('='), R.gap(0.3), R.exact(t.value)]));
            const es = Math.min(20, 20 * 364 / R.measure(eq, 20).w);
            body += sciPart(id, 'value', drawR(eq, 18, YE, es, NUMC, 1), op2(T.exact));
            let boxY = YE + 26;
            body += sciPart(id, 'answer', rect(12, boxY, 376, 78, '#E5F5EC', RESC, 1, ' rx="9"')
                + (t.inverse ? drawR(R.row([R.t(INV[t.requested] + '('), R.exact(canonicalTrig(p.value)), R.t(')'), R.gap(0.3), R.t('='), R.gap(0.3), R.t(t.answer)]), 26, boxY + 46, 26, RESC, 1)
                    : drawR(eqRow(angTxt, R.exact(t.value)), 26, boxY + 46, 26, RESC, 1)), op2(T.ans));
            const YEND = boxY + 100;
            return sciFrame(id, YEND, body, label || 'Exact trigonometry with a reference triangle', 'reference');
        }
    });

    /* ================================================================ unit_convert */
    // Ordered ladders: edge i says one unit i = factor[i] of unit i+1.
    const UNIT_LADDERS = {
        length: { names: ['km', 'm', 'cm', 'mm'], steps: [1000n, 100n, 10n] },
        time: { names: ['year', 'day', 'h', 'min', 's'], steps: [365n, 24n, 60n, 60n] },
        mass: { names: ['t', 'kg', 'g'], steps: [1000n, 1000n] },
        energy: { names: ['kJ', 'J'], steps: [1000n] }
    };
    const unitKind = unit => unit === 'km/h' || unit === 'm/s' ? 'speed'
        : Object.keys(UNIT_LADDERS).find(k => UNIT_LADDERS[k].names.indexOf(unit) >= 0);
    const bigAbs = n => n < 0n ? -n : n;
    function bigGcd(a, b) {
        a = bigAbs(a); b = bigAbs(b);
        while (b !== 0n) { const r = a % b; a = b; b = r; }
        return a;
    }
    function rational(n, d) {
        if (d === 0n) throw new Error('zero conversion denominator');
        if (d < 0n) { n = -n; d = -d; }
        const g = bigGcd(n, d);
        return { n: n / g, d: d / g };
    }
    function rationalText(r) {
        if (r.n === 0n) return '0';
        let den = r.d, twos = 0, fives = 0;
        while (den % 2n === 0n) { den /= 2n; twos++; }
        while (den % 5n === 0n) { den /= 5n; fives++; }
        if (den !== 1n) return r.n.toString() + '/' + r.d.toString();
        const dp = Math.max(twos, fives);
        const n = bigAbs(r.n) * (2n ** BigInt(dp - twos)) * (5n ** BigInt(dp - fives));
        return (r.n < 0n ? '-' : '') + decStr(norm({ i: n, dp }));
    }
    function unitPlan(p) {
        if (typeof p.value !== 'string' || !/^[+-]?\d+(?:\.\d+)?$/.test(p.value))
            throw new Error('value must be a plain exact decimal string');
        const from = p.from, to = p.to, kind = unitKind(from), target = unitKind(to);
        if (!kind || !target) throw new Error('from and to must be among the supported units');
        if (kind !== target) throw new Error('incompatible units: ' + from + ' is ' + kind + ' but ' + to + ' is ' + target);
        const neg = p.value[0] === '-', D = dec(p.value.replace(/^[+-]/, ''));
        const factors = [];
        const pushFactor = (n, numeratorUnit, d, denominatorUnit) => {
            factors.push({ n, d, numeratorUnit, denominatorUnit });
        };
        if (kind === 'speed') {
            if (from === 'km/h' && to === 'm/s') {
                pushFactor(1000n, 'm', 1n, 'km');
                pushFactor(1n, 'h', 3600n, 's');
            } else if (from === 'm/s' && to === 'km/h') {
                pushFactor(1n, 'km', 1000n, 'm');
                pushFactor(3600n, 's', 1n, 'h');
            }
        } else {
            const ladder = UNIT_LADDERS[kind];
            let a = ladder.names.indexOf(from), b = ladder.names.indexOf(to);
            while (a < b) {
                pushFactor(ladder.steps[a], ladder.names[a + 1], 1n, ladder.names[a]);
                a++;
            }
            while (a > b) {
                pushFactor(1n, ladder.names[a - 1], ladder.steps[a - 1], ladder.names[a]);
                a--;
            }
        }
        let result = rational(neg ? -D.i : D.i, P10(D.dp));
        for (const f of factors) result = rational(result.n * f.n, result.d * f.d);
        const answer = rationalText(result);
        let shown = answer;
        // Standard-form display is optional; it never changes the exact answer string.
        const absolute = answer.replace(/^-/, '');
        if (absolute.indexOf('/') < 0 && answer !== '0') {
            const small = /^0\.0{5,}[1-9]/.test(absolute);
            const large = absolute.split('.')[0].length > 12;
            if (small || large) {
                const scientific = normSci({ m: dec(absolute), e: 0 });
                shown = (answer[0] === '-' ? MINUS : '') + decStr(scientific.m) + ' × 10' + sup(scientific.e);
            }
        }
        return { from, to, input: p.value, kind, factors, answer, display: shown };
    }
    const groupExact = value => String(value).split('/').map(v => {
        const [whole, fraction] = v.split('.');
        return whole.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (fraction == null ? '' : '.' + fraction);
    }).join('/');
    const PAIR_COLORS = ['#C2402F', '#7C3AED', '#0E7490', '#B45309'];
    // After the units, the numbers cancel with the SAME engine as equation_steps ("12/18"): shared factors light up in one
    // colour, a number cracks into factors when needed, they glide to the bar and fade, then what is left is multiplied.
    const EQ = () => root.QXEqMotion || (inNode ? require('../shared/eqmotion.js') : null);
    const EQ_SEC = 1.6;
    function unitEngine(q) {
        if (!q.factors.length || !EQ()) return null;
        const nums = [q.input], dens = [];
        q.factors.forEach(f => { if (f.n !== 1n) nums.push(f.n.toString()); if (f.d !== 1n) dens.push(f.d.toString()); });
        // The engine adds and multiplies with ordinary numbers, so it only gets whole numbers that stay exact; the rest is one exact line.
        if (![...nums, ...dens].every(v => /^-?\d{1,9}$/.test(v)) || !/^-?\d+$/.test(q.answer) || nums.reduce((a, v) => a * Math.abs(Number(v)), 1) > 9e15) return null;
        const eq = '(' + nums.join('*') + ')/(' + (dens.join('*') || '1') + ')';
        try {
            const P = EQ().plan(eq, { solve: 'x', strategy: 'fraction' });
            // Crop the engine's canvas to where its working sits, so the numbers are as large as the phone allows.
            const vw = Math.min(640, Math.max(460, 340 + 70 * Math.max(nums.length, dens.length)));
            return P && P.moves.length ? { eq, P, vw, vh: 250, h: Math.round(376 * 250 / vw) } : null;
        } catch (e) { return null; }
    }
    const UNIT_STEP = 1.8, US = 22;
    const unitCollapse = q => { const e = unitEngine(q); return 1 + q.factors.length * UNIT_STEP + (e ? e.P.moves.length * EQ_SEC : 0); };
    // The working is written like a textbook chain: every quantity is a stacked fraction with its number and its unit
    // together on one line, the chain wraps onto the next row when the phone is full, and cancelling units share a colour.
    function unitMotion(q) {
        const items = [{ n: q.input, nu: q.from.split('/')[0], d: q.from.includes('/') ? '1' : '', du: q.from.split('/')[1] || '' }];
        q.factors.forEach(f => items.push({ n: f.n.toString(), nu: f.numeratorUnit, d: f.d.toString(), du: f.denominatorUnit }));
        const s = US, uz = 0.88, gapW = 0.28 * s, signW = 1.5 * s;
        const wOf = (n, u) => rtwid(n) * RW * s + gapW + rtwid(u) * RW * s * uz;
        let x = 16, row = 0, maxRow = 0;
        items.forEach((it, i) => {
            it.compound = !!it.d; it.wN = wOf(it.n, it.nu); it.wD = it.compound ? wOf(it.d, it.du) : 0;
            it.fw = Math.max(it.wN, it.wD) + 0.5 * s;
            const need = (i ? signW : 0) + it.fw;
            if (i && x + need > 386) { row++; x = 16; }
            it.row = row; it.signX = i ? x : null; it.fx = x + (i ? signW : 0); x = it.fx + it.fw + 4; maxRow = row;
        });
        const baseOf = r => 128 + r * 76, units = [], pairs = [], numbers = [];
        items.forEach((it, i) => {
            const base = baseOf(it.row), axis = base - 0.32 * s;
            it.base = base; it.axis = axis;
            it.yN = it.compound ? axis - 0.36 * s : base; it.yD = axis + 0.9 * s;
            const place = (num, unit, y, wTot, side, isDen) => {
                const nx = it.fx + (it.fw - wTot) / 2, nw = rtwid(num) * RW * s, ux = nx + nw + gapW, uw = rtwid(unit) * RW * s * uz;
                numbers.push({ text: num, x: nx, y, w: nw, term: i, denominator: isDen });
                return { unit, side, x: ux, y, w: uw, term: i, nx, nw, num };
            };
            const fresh = [place(it.n, it.nu, it.yN, it.wN, 'n', false)];
            if (it.compound) fresh.push(place(it.d, it.du, it.yD, it.wD, 'd', true));
            fresh.forEach(u => {
                const old = units.find(v => !v.paired && v.unit === u.unit && v.side !== u.side);
                if (old) { old.paired = u.paired = true; pairs.push({ a: old, b: u, factor: i - 1, color: PAIR_COLORS[pairs.length % PAIR_COLORS.length] }); }
            });
            it.units = fresh; units.push(...fresh);
        });
        const arithmetic = [];
        const add = (text, source) => arithmetic.push({ text, source });
        add(q.input, numbers[0]);
        q.factors.forEach((f, i) => {
            if (f.n !== 1n) { add('×'); add(f.n.toString(), numbers.find(v => v.term === i + 1 && !v.denominator)); }
            if (f.d !== 1n) { add('÷'); add(f.d.toString(), numbers.find(v => v.term === i + 1 && v.denominator)); }
        });
        add('='); add(groupExact(q.answer));
        // A long working puts the result on a second line, so no number is squeezed.
        const brk = arithmetic.length > 10 ? arithmetic.length - 2 : arithmetic.length, first = arithmetic.slice(0, brk);
        const weights = first.map(v => Math.min(5, Math.max(1.4, v.text.length))), total = weights.reduce((a, b) => a + b, 0);
        const flexible = 364 - first.length * 17;
        let ax = 18;
        first.forEach((v, i) => { v.x = ax; v.w = 12 + flexible * weights[i] / total; v.line = 0; ax += v.w + 5; });
        if (brk < arithmetic.length) { arithmetic[brk].x = 18; arithmetic[brk].w = 24; arithmetic[brk].line = 1; arithmetic[brk + 1].x = 52; arithmetic[brk + 1].w = 330; arithmetic[brk + 1].line = 1; }
        return { items, units, pairs, arithmetic, numbers, extra: brk < arithmetic.length ? 36 : 0, bottom: baseOf(maxRow) + 0.9 * s + 16 };
    }
    const rtwid = str => String(str).length - 0.5 * (String(str).match(/ /g) || []).length;
    F.register('unit_convert', {
        title: 'Exact dimensional-analysis conversion with cancelling units',
        use_when: 'Length, time, speed, mass and energy conversions using cancelling conversion fractions, with exact decimal or rational results.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            value: { type: 'string', required: true, desc: 'signed exact plain decimal string, e.g. 36 or 0.125' },
            from: { type: 'string', required: true, desc: 'km, m, cm, mm, year, day, h, min, s, km/h, m/s, t, kg, g, kJ, J' },
            to: { type: 'string', required: true, desc: 'target unit of the same kind' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'input, factor, cancellation, arithmetic, answer, exponent',
        example: { value: '36', from: 'km/h', to: 'm/s' },
        validate(p) {
            const errors = checkParams(this.params, p);
            if (errors.length) return errors;
            try { unitPlan(p); } catch (e) { return [e.message]; }
            return [];
        },
        animate: { param: 'at', end: p => unitCollapse(unitPlan(p)) + 1.8, label: 't', scroll: true },
        compute(p) { const q = unitPlan(p); return { answer: q.answer, display: q.display, unit: q.to, exact: true, factors: q.factors.map(f => ({ numerator: f.n.toString() + ' ' + f.numeratorUnit, denominator: f.d.toString() + ' ' + f.denominatorUnit })) }; },
        readout(p) { const q = unitPlan(p); return [[q.input + ' ' + q.from, q.display + ' ' + q.to, 'good']]; },
        render(p, id, label) {
            const q = unitPlan(p), t = p.at == null ? unitCollapse(q) + 1.8 : p.at;
            const m = unitMotion(q), collapse = unitCollapse(q), s = US, uz = 0.88;
            const chainInk = 1;
            const arrive = i => i ? ease(ph(t, 0.8 + (i - 1) * UNIT_STEP, 1.55 + (i - 1) * UNIT_STEP)) : 1;
            let body = sciPart(id, 'input', sciSlot(18, 32, 'Convert ' + q.from + ' → ' + q.to, 364, { size: 24, weight: 700 })
                + sciSlot(18, 62, 'Multiply by equal quantities. The value stays the same.', 364, { size: 15, color: C.pencil }));
            const unitTone = (u, fallback) => { const pr = m.pairs.find(pp => pp.a === u || pp.b === u); return pr ? pr.color : (u.paired ? fallback : fallback); };
            body += `<defs><clipPath id="${esc(id)}-chain"><rect data-figpart="${esc(id)}:factor" x="8" y="72" width="384" height="${m.bottom - 68}"/></clipPath></defs>`;
            m.items.forEach((it, i) => {
                const a = arrive(i); if (!a) return;
                let g = '';
                if (it.signX != null) g += tx(it.signX + 0.45 * s, it.base, '×', { size: s * 1.1, weight: 700, color: C.ink }).replace('<text ', `<text textLength="${num(0.6 * s, 1)}" lengthAdjust="spacingAndGlyphs" `);
                if (it.compound) g += line(it.fx + 0.05 * s, it.axis, it.fx + it.fw - 0.05 * s, it.axis, C.ink, 2);
                it.units.forEach(u => {
                    const numCol = u.side === 'n' ? NUMC : POWC, tone = u.paired ? unitTone(u, numCol) : RESC;   // the unit left uncancelled is the answer's, in green
                    g += R.draw(R.t(u.num, { color: numCol }), u.nx, u.y, s, numCol, chainInk).svg + R.draw(R.t(u.unit, { color: tone, scale: uz }), u.x, u.y, s, tone, 1).svg;
                });
                body += `<g clip-path="url(#${esc(id)}-chain)">` + sciPart(id, i ? 'factor' : 'input', g, ` opacity="${num(a, 3)}" transform="translate(${num(14 * (1 - a), 2)} 0)"`) + '</g>';
            });
            // Both units of a pair are struck at the same moment, in the colour they share.
            m.pairs.forEach(pair => {
                const o = ph(t, 1.7 + pair.factor * UNIT_STEP, 2.05 + pair.factor * UNIT_STEP); if (!o) return;
                let link = '';
                for (const u of [pair.a, pair.b]) link += line(u.x - 2, u.y - 0.3 * s * uz, u.x + u.w + 2, u.y - 0.3 * s * uz, pair.color, 3);
                body += sciPart(id, 'cancellation', link, ` data-unit="${esc(pair.a.unit)}"` + op2(o));
            });
            // Stage 2: the numbers. With the shared equation engine when the numbers form a fraction it can work on; otherwise one line.
            const tn0 = 1 + q.factors.length * UNIT_STEP, eng = unitEngine(q), arithmeticY = m.bottom + 56;
            let hasArith = false;
            if (eng) {
                const prog = clamp((t - tn0) / EQ_SEC, 0, eng.P.moves.length), inO = ph(t, tn0 - 0.15, tn0 + 0.35);
                if (inO) {
                    const nested = EQ().svg(eng.P, prog).replace(/<svg [^>]*>/, `<svg x="22" y="${num(m.bottom + 40, 1)}" width="356" height="${eng.h}" viewBox="${num((640 - eng.vw) / 2, 1)} 78 ${eng.vw} ${eng.vh}" preserveAspectRatio="xMidYMid meet">`);
                    // Rough work sits apart from the steps, in a dashed box with its own label, so it is never read as a step.
                    body += sciPart(id, 'cancellation', rect(12, m.bottom + 8, 376, eng.h + 44, 'none', C.pencil, 1.5, ' rx="12" stroke-dasharray="6 5"')
                        + sciSlot(24, m.bottom + 31, 'Rough work: cancel the numbers', 352, { size: 15, color: C.pencil, weight: 700 }) + nested, op2(inO));
                }
            } else {
                hasArith = true;
                body += sciPart(id, 'arithmetic', sciSlot(18, arithmeticY - 33, 'Calculate the numbers', 364, { size: 17, color: C.pencil }), op2(ph(t, collapse - 0.4, collapse)));
                m.arithmetic.forEach(v => { body += sciPart(id, 'arithmetic', sciSlot(v.x, arithmeticY + v.line * 36, v.text, v.w, { size: 21, weight: 700, color: NUMC }), op2(ph(t, collapse - 0.4, collapse))); });
            }
            const answerY = eng ? m.bottom + 66 + eng.h : arithmeticY + 38 + m.extra, answerIn = ph(t, collapse, collapse + 0.7);
            body += sciPart(id, 'answer', rect(12, answerY, 376, 84, '#E5F5EC', RESC, 1, ' rx="9"')
                + sciSlot(24, answerY + 34, groupExact(q.answer) + ' ' + q.to, 352, { size: 27, color: RESC, weight: 700 })
                + sciSlot(24, answerY + 64, q.kind === 'time' && (q.from === 'year' || q.to === 'year') ? 'Exact · using 1 year = 365 days' : 'Exact · no rounding', 352, { size: 16, color: RESC }), op2(answerIn));
            if (q.display.includes('× 10')) body += sciPart(id, 'exponent', sciSlot(24, answerY + 110, '= ' + q.display + ' ' + q.to, 352, { size: 18, color: POWC }), op2(answerIn));
            return sciFrame(id, answerY + 139, body, label || 'Convert ' + q.from + ' to ' + q.to, 'input');
        }
    });

    F.register('math_expr', {
        title: 'A fraction, square root or power written correctly',
        use_when: 'Whenever a figure or a note must show p/q, a surd or a power exactly: 3/4, -sqrt2/2, 1/sqrt3, x^2/3, 10^-3. Give the expression as text; the bar, the root sign and the power are drawn for you, so they are never mistyped.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            expr: { type: 'string', required: true, desc: 'one fraction at most: -sqrt2/2, 3/4, 1/sqrt3, 5/x^2, sqrt3, 2^10. sqrt3 and √3 both work' },
            label: { type: 'string', desc: 'optional text written before it, e.g. "cos 135° ="' },
            size: { type: 'number', min: 16, max: 48, desc: 'text size (default 34)' }
        },
        parts: 'expression',
        example: { expr: '-sqrt2/2', label: 'cos 135° =' },
        validate(p) {
            const errors = checkParams(this.params, p);
            if (errors.length) return errors;
            const e = String(p.expr).replace(/\s+/g, '');
            if (!e || (e.match(/\//g) || []).length > 1) errors.push('expr must hold at most one fraction bar');
            else if (/sqrt(?!\d)/.test(e)) errors.push('sqrt needs a whole number straight after it, e.g. sqrt3');
            else if (!/^-?(?:sqrt\d+|√\(?\d+\)?|[0-9A-Za-z.]+(?:\^-?\(?[0-9A-Za-z.+-]+\)?)?)(?:\/(?:sqrt\d+|√\(?\d+\)?|[0-9A-Za-z.]+(?:\^-?\(?[0-9A-Za-z.+-]+\)?)?))?$/.test(e)) errors.push('expr must be numbers, letters, sqrt and ^ powers with at most one /');
            return errors;
        },
        compute(p) { return { expression: String(p.expr), label: p.label || '' }; },
        readout(p) { return [[p.label || 'expression', String(p.expr), 'good']]; },
        render(p, id, label) {
            const size = p.size || 34, node = R.exact(p.expr), lead = p.label ? R.row([R.t(p.label, { color: C.ink }), R.gap(0.3)]) : null;
            const all = lead ? R.row([lead, node]) : node, m = R.measure(all, size), W = 400, H = Math.round(m.up + m.dn + 44);
            const x = Math.max(12, (W - m.w) / 2), body = sciPart(id, 'expression', R.draw(all, x, 22 + m.up, size, NUMC, 1).svg);
            return sciWrap(id, W, H, body, label || String(p.expr));
        }
    });

    /* ================================================================ formula_sub */
    // A formula written once, then the same formula with the given values put in. Each symbol has its own colour and
    // its value keeps that colour, so the eye can follow it: the value drops from the symbol into its place in the second line.
    const FCOL = [NUMC, POWC, PURC, BADC, RESC];
    const FSZ = 26, FCOLN = 5;
    // tokens: a var name ("r", "r^2"), an operator ("+", "×", "/", "1/2"), {frac:[num, den]} or {sqrt:[tokens]}; each var is a "mark" that drops from the formula into the values line
    const fTokBase = t => String(t).replace(/\^[2-4]$/, '');
    function fLeaves(toks, out = []) { toks.forEach(t => { if (t && typeof t === 'object') { if (t.frac) { fLeaves(t.frac[0], out); fLeaves(t.frac[1], out); } else if (t.sqrt) fLeaves(t.sqrt, out); else if (t.group) fLeaves(t.group, out); } else out.push(t); }); return out; }
    function formulaPlan(p) {
        const vars = p.vars.map((v, i) => ({ sym: String(v.sym), val: String(v.val), c: v.c != null ? v.c : i % FCOL.length }));
        const by = {}; vars.forEach(v => { by[v.sym] = v; });
        const one = t => { const m = /^(.+)\^([2-4])$/.exec(String(t)); return by[t] ? { sym: by[t] } : m && by[m[1]] ? { sym: by[m[1]], pow: m[2] } : { op: String(t) }; };
        const map = ts => ts.map(t => (t && typeof t === 'object' ? (t.frac ? { frac: [map(t.frac[0]), map(t.frac[1])] } : t.group ? { group: map(t.group), pow: t.pow ? String(t.pow) : '' } : { sqrt: map(t.sqrt) }) : one(t)));
        return { vars, toks: map(p.tokens), lhs: p.lhs == null ? '' : String(p.lhs) };
    }
    const symBase = (sym, color) => { const m = /^([A-Za-zα-ωΑ-Ω]+)_(\w+)$/.exec(sym); return m ? R.sub(R.t(m[1], { color }), R.t(m[2], { color }), { color }) : R.t(sym, { color }); };
    const symNode = (sym, color, pow) => (pow ? R.sup(symBase(sym, color), R.t(pow, { color }), { color }) : symBase(sym, color));
    const valBase = (val, color) => (/π/.test(val) ? R.t(val, { color }) : R.exact(val, { color }));
    const valNode = (val, color, pow) => { const br = pow || /^[-−]/.test(val), b = br ? R.row([R.t('(', { color }), valBase(val, color), R.t(')', { color })]) : valBase(val, color); return pow ? R.sup(b, R.t(pow, { color }), { color }) : b; };
    // one row of the formula as a flat list of positioned pieces (x and y offset from the baseline, in px at size FSZ)
    function formulaSeq(toks, second, cnt, lead) {
        const S = FSZ; let x = 0, up = 0.74 * S, dn = 0.2 * S, prevFactor = false; const items = [];
        const add = (node, extra) => { const m = R.measure(node, S); items.push(Object.assign({ kind: 'node', node, dx: x, dy: 0 }, extra)); x += m.w; up = Math.max(up, m.up); dn = Math.max(dn, m.dn); };
        const join = () => { if (prevFactor) add(second ? R.row([R.gap(0.2), R.t('×', { color: C.pencil }), R.gap(0.2)]) : R.gap(0.1)); };
        const place = (sub, ox, oy) => sub.items.forEach(it => items.push(Object.assign({}, it, it.kind === 'line' ? { x1: it.x1 + ox, x2: it.x2 + ox, dy: it.dy + oy } : { dx: it.dx + ox, dy: it.dy + oy })));
        if (lead) add(lead);
        toks.forEach(t => {
            if (t.sym) { join(); add(second ? valNode(t.sym.val, FCOL[t.sym.c], t.pow) : symNode(t.sym.sym, FCOL[t.sym.c], t.pow), { mark: cnt.n++, c: t.sym.c }); prevFactor = true; }
            else if (t.frac) {
                join();
                const N = formulaSeq(t.frac[0], second, cnt), D = formulaSeq(t.frac[1], second, cnt), ax = 0.32 * S, g = 0.16 * S, W = Math.max(N.w, D.w) + 0.4 * S;
                place(N, x + (W - N.w) / 2, -(ax + g + N.dn)); place(D, x + (W - D.w) / 2, -ax + g + D.up);
                items.push({ kind: 'line', x1: x + 0.06 * S, x2: x + W - 0.06 * S, dy: -ax });
                up = Math.max(up, ax + g + N.dn + N.up); dn = Math.max(dn, D.up + D.dn + g - ax); x += W; prevFactor = true;
            } else if (t.group) {
                join();
                const G = formulaSeq(t.group, second, cnt), lp = R.t('(', { color: C.ink }), rp = t.pow ? R.sup(R.t(')', { color: C.ink }), R.t(t.pow, { color: C.ink }), { color: C.ink }) : R.t(')', { color: C.ink });
                add(lp); place(G, x, 0); up = Math.max(up, G.up); dn = Math.max(dn, G.dn); x += G.w; add(rp); prevFactor = true;
            } else if (t.sqrt) {
                join();
                const I = formulaSeq(t.sqrt, second, cnt);
                items.push({ kind: 'rad', dx: x, dy: 0, w: I.w, up: I.up }); place(I, x + 0.72 * S, 0);
                up = Math.max(up, I.up + 0.22 * S); dn = Math.max(dn, I.dn); x += I.w + 0.8 * S; prevFactor = true;
            } else {
                const num = /^\d+(?:\.\d+)?(?:\/\d+)?$/.test(t.op);
                add(R.gap(0.3)); add(num ? R.exact(t.op, { color: C.ink }) : R.t(t.op, { color: C.ink })); add(R.gap(0.3)); prevFactor = false;
            }
        });
        return { items, w: x, up, dn };
    }
    function formulaRows(plan) {
        const mk = second => {
            const lead = plan.lhs ? R.row([R.t(plan.lhs + ' =', { color: C.ink }), R.gap(0.3)]) : null;
            const r = formulaSeq(plan.toks, second, { n: 0 }, lead);
            r.marks = r.items.filter(it => it.mark != null).sort((a, b) => a.mark - b.mark);
            return r;
        };
        return [mk(false), mk(true)];
    }
    const fDraw = (it, ox, y, k, size, color) => {
        if (it.kind === 'line') return line(ox + it.x1 * k, y + it.dy * k, ox + it.x2 * k, y + it.dy * k, color, Math.max(1.6, 0.075 * size));
        if (it.kind === 'rad') return R.draw(R.sqrt(R.row([R.gap(it.w / FSZ, it.up / FSZ)])), ox + it.dx * k, y + it.dy * k, size, color, 1).svg;
        return R.draw(it.node, ox + it.dx * k, y + it.dy * k, size, color, 1).svg;
    };
    F.register('formula_sub', {
        title: 'A formula, then the same formula with the given values put in (colour-matched)',
        use_when: 'Whenever a step uses a formula: show the formula first, then put the numbers in. Each symbol has its own colour and its value keeps that colour as it drops into place, so no sentence is needed to say which number went where. Do the arithmetic after it with the other maths tools.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            lhs: { type: 'string', desc: 'left side, e.g. "A·B", "v", "F"' },
            tokens: { type: 'array', required: true, desc: 'the right side in order. A var name ("r", or "r^2" for a power 2 to 4), an operator ("+", "−", "×", "/"), a plain number ("1/2", "2"), a stacked fraction {"frac":[[tokens],[tokens]]}, a root {"sqrt":[tokens]} or a bracketed group with a power {"group":[tokens],"pow":2}. Two factors side by side are a product. A constant such as π is a var too: {sym:"π", val:"π"}' },
            vars: { type: 'array', required: true, desc: 'each symbol with its value: {sym:"A_x", val:"1"}; "_" makes a subscript; a value may be -sqrt2/2, 3/4, 2.5 or π; negative values go in brackets. Optional c picks the colour (0 blue, 1 amber, 2 purple, 3 red, 4 green)' },
            title: { type: 'string', desc: 'a short heading, e.g. "Scalar product from components"' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'formula, values',
        example: { lhs: 'A·B', title: 'Scalar product from components', tokens: ['A_x', 'B_x', '+', 'A_y', 'B_y'], vars: [{ sym: 'A_x', val: '1' }, { sym: 'B_x', val: '1' }, { sym: 'A_y', val: '1' }, { sym: 'B_y', val: '-1' }] },
        validate(p) {
            const e = [];
            const depth = (ts, d) => ts.reduce((m, t) => Math.max(m, t && typeof t === 'object' ? depth(t.frac ? t.frac[0].concat(t.frac[1]) : t.sqrt || t.group || [], d + 1) : d), d);
            const okTok = t => typeof t === 'string' || typeof t === 'number' || (t && typeof t === 'object' && ((Array.isArray(t.frac) && t.frac.length === 2 && t.frac.every(Array.isArray) && t.frac.every(a => a.length)) || (Array.isArray(t.sqrt) && t.sqrt.length) || (Array.isArray(t.group) && t.group.length && (t.pow == null || /^[2-4]$/.test(String(t.pow))))));
            const bad = ts => ts.some(t => !okTok(t) || (t && typeof t === 'object' && (t.frac ? t.frac.some(bad) : bad(t.sqrt || t.group))));
            if (!Array.isArray(p.tokens) || !p.tokens.length) return ['tokens must be a list'];
            if (bad(p.tokens)) return ['a token must be a name, an operator, {"frac":[[…],[…]]} or {"sqrt":[…]}'];
            if (depth(p.tokens, 0) > 2) e.push('fractions and roots go two deep at most');
            const leaves = fLeaves(p.tokens);
            if (leaves.length > 16) e.push('tokens must be 16 pieces at most');
            if (!Array.isArray(p.vars) || !p.vars.length || p.vars.length > 8) return e.concat('vars must be a list of 1 to 8 symbols');
            p.vars.forEach(v => {
                if (!v || typeof v.sym !== 'string' || !/^[A-Za-zα-ωΑ-Ω]+(?:_\w+)?$/.test(v.sym)) e.push('each var needs a sym like "v", "A_x" or "θ"');
                else if (typeof v.val !== 'string' && typeof v.val !== 'number') e.push(`${v.sym} needs a val`);
                else if (!/^[-−]?(?:sqrt\d+|√\d+|[0-9.]+)(?:\^-?\d+)?(?:\/(?:sqrt\d+|√\d+|[0-9.]+))?$|^\d*(?:\.\d+)?π$/.test(String(v.val).replace(/\s+/g, ''))) e.push(`${v.sym}: val "${v.val}" is not a number, fraction or root`);
                if (v && v.c != null && !(v.c >= 0 && v.c <= 4)) e.push('c must be 0 to 4');
            });
            if (!e.length) {
                const names = new Set(p.vars.map(v => v.sym));
                if (names.size !== p.vars.length) e.push('a symbol is listed twice');
                if (!leaves.some(t => names.has(fTokBase(t)))) e.push('no token is one of the vars');
                p.vars.forEach(v => { if (!leaves.some(t => fTokBase(t) === v.sym)) e.push(`${v.sym} is never used in tokens`); });
            }
            return e;
        },
        animate: { param: 'at', end: p => 1.2 + fLeaves(p.tokens).filter(t => p.vars.some(v => v.sym === fTokBase(t))).length * 0.5 + 0.6, label: 't', scroll: true },
        compute(p) { const pl = formulaPlan(p); return { symbols: pl.vars.length, values: pl.vars.map(v => v.sym + '=' + v.val) }; },
        readout(p) { return p.vars.map(v => [v.sym, String(v.val), 'good']); },
        render(p, id, label) {
            const plan = formulaPlan(p), [r1, r2] = formulaRows(plan), W = 400, n = r1.marks.length;
            const time = p.at == null ? 1.2 + n * 0.5 + 0.6 : p.at;
            const wide = Math.max(r1.w, r2.w), size = wide > 372 ? FSZ * 372 / wide : FSZ;   // a long formula is set smaller, never cut off
            const k = size / FSZ, ox = Math.max(14, (W - wide * k) / 2), up = Math.max(r1.up, r2.up) * k, dn = Math.max(r1.dn, r2.dn) * k;
            const y1 = 79 + up, yL = y1 + dn + 59, y2 = yL + 15 + up, H = Math.max(232, Math.round(y2 + dn + 26));
            let body = '';
            if (p.title) body += sciPart(id, 'formula', sciSlot(18, 30, p.title, 364, { size: 17, weight: 700, color: C.ink }));
            body += sciPart(id, 'formula', sciSlot(18, 64, 'Formula', 150, { size: 14, color: C.pencil }));
            let f1 = ''; r1.items.forEach(it => { f1 += fDraw(it, ox, y1, k, size, C.ink); });
            body += sciPart(id, 'formula', f1, op2(ph(time, 0, 0.8)));
            body += sciPart(id, 'values', sciSlot(18, yL, 'Put in the values', 200, { size: 14, color: C.pencil }), op2(ph(time, 0.9, 1.3)));
            // the fixed parts of line two (left side, operators, bars) come in with the heading; each value drops in on its own beat
            let f2 = ''; r2.items.forEach(it => { if (it.mark == null) f2 += fDraw(it, ox, y2, k, size, C.ink); });
            body += sciPart(id, 'values', f2, op2(ph(time, 0.9, 1.3)));
            r2.marks.forEach((m, j) => {
                const t0 = 1.2 + j * 0.5, a = ph(time, t0, t0 + 0.5), e = ease(a), m1 = r1.marks[j];
                if (!a) return;
                const dx = (m1.dx - m.dx) * k, dy = (m1.dy - m.dy) * k + (y1 - y2);
                body += sciPart(id, 'values', fDraw(m, ox, y2, k, size, FCOL[m.c]),
                    ` opacity="${num(Math.min(1, a * 2), 2)}" transform="translate(${num(dx * (1 - e), 2)} ${num(dy * (1 - e), 2)})"`);
            });
            return sciWrap(id, W, H, rect(1, 1, 398, H - 2, 'none', C.faint, 1.5, ' rx="12"') + body, label || (p.title || 'Formula and values'));
        }
    });

    /* ================================================================ calc_lines */
    // A calculation written the way it is on paper: each line is the line above, worked one step further, and its value never
    // changes. Every line is evaluated exactly (BigInt fractions) when the tool is validated, so a line that changed the answer is refused.
    const gcdB = (a, b) => { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a || 1n; };
    // a value is a rational times a power of π: { n, d, p } = n/d · π^p, so 12π and 4π/3 are exact and π is never rounded
    const qMake = (n, d, p) => { if (d === 0n) throw new Error('division by zero'); if (d < 0n) { n = -n; d = -d; } const g = gcdB(n, d); return { n: n / g, d: d / g, p: n === 0n ? 0 : (p || 0) }; };
    const qAdd = (a, b) => { if (a.n !== 0n && b.n !== 0n && a.p !== b.p) throw new Error('a term with π and a term without π cannot be added into one number'); return qMake(a.n * b.d + b.n * a.d, a.d * b.d, a.n === 0n ? b.p : a.p); };
    const qMul = (a, b) => qMake(a.n * b.n, a.d * b.d, a.p + b.p);
    const qNeg = a => ({ n: -a.n, d: a.d, p: a.p }), qInv = a => qMake(a.d, a.n, -a.p);
    const isqrtB = n => { if (n < 2n) return n; let x = n, y = (x + 1n) / 2n; while (y < x) { x = y; y = (x + n / x) / 2n; } return x; };
    const qSqrt = a => { if (a.n < 0n) throw new Error('square root of a negative number'); if (a.p % 2) throw new Error('only roots of perfect squares can be written in a calc line');
        const n = isqrtB(a.n), d = isqrtB(a.d); if (n * n !== a.n || d * d !== a.d) throw new Error('only roots of perfect squares can be written in a calc line (√' + qStr0(a) + ' is not exact)'); return qMake(n, d, a.p / 2); };
    const qStr0 = q => (q.d === 1n ? q.n.toString() : q.n + '/' + q.d);
    const qPow = (a, k) => { let r = qMake(1n, 1n, 0); for (let i = 0; i < k; i++) r = qMul(r, a); return r; };
    function calcTokens(str) {
        const out = [], src = String(str).replace(/\s+/g, ' ').trim(); let i = 0;
        while (i < src.length) {
            const c = src[i];
            if (c === ' ') { i++; continue; }
            const m = /^\d+(?:\.\d+)?/.exec(src.slice(i));
            if (m) { out.push({ k: 'num', v: m[0] }); i += m[0].length; continue; }
            if ('+()/^'.includes(c)) { out.push({ k: c }); i++; continue; }
            if (c === 'π') { out.push({ k: 'pi' }); i++; continue; }
            if (c === '√') { out.push({ k: 'sqrt' }); i++; continue; }
            if (c === '-' || c === '−') { out.push({ k: '-' }); i++; continue; }
            if (c === '×' || c === '*' || c === '·') { out.push({ k: '*' }); i++; continue; }
            if (c === '÷') { out.push({ k: '÷' }); i++; continue; }
            throw new Error(`"${c}" is not allowed in a calc line (numbers, π, √ of a perfect square, + − × ÷ / ^ and brackets only)`);
        }
        return out;
    }
    // grammar: expr = term {(+|-) term}; term = unary {(*|÷|implicit) unary}; unary = - unary | frac; frac = atom [/ atom]; atom = number | ( expr )
    function calcParse(str) {
        const t = calcTokens(str); let i = 0;
        const peek = () => (i < t.length ? t[i].k : null);
        const dec = v => { const [a, b = ''] = v.split('.'); return qMake(BigInt(a + b), 10n ** BigInt(b.length), 0); };
        function expr() { let a = term(); const kids = [a];
            while (peek() === '+' || peek() === '-') { const op = t[i++].k; const b = term(); kids.push({ t: 'op', op }, b); a = { t: 'bin', op, a, b, val: op === '+' ? qAdd(a.val, b.val) : qAdd(a.val, qNeg(b.val)) }; }
            return kids.length === 1 ? kids[0] : { t: 'sum', kids, val: a.val }; }
        function term() { let a = unary(); const kids = [a];
            while (peek() === '*' || peek() === '÷' || peek() === '(' || peek() === 'pi') {
                const op = peek() === '(' || peek() === 'pi' ? 'imp' : t[i++].k, b = unary();
                kids.push({ t: 'op', op }, b); a = { t: 'bin', op, a, b, val: op === '÷' ? qMul(a.val, qInv(b.val)) : qMul(a.val, b.val) }; }
            return kids.length === 1 ? kids[0] : { t: 'prod', kids, val: a.val }; }
        function unary() { if (peek() === '-') { i++; const a = unary(); return { t: 'neg', a, val: qNeg(a.val) }; } return frac(); }
        function pow() { const a = atom(); if (peek() !== '^') return a; i++; if (peek() !== 'num') throw new Error('^ needs a whole number after it, e.g. 2^2'); const v = t[i++].v; if (!/^[2-4]$/.test(v)) throw new Error('powers 2 to 4 only'); return { t: 'pow', a, e: v, val: qPow(a.val, +v) }; }
        function frac() { const a = pow(); if (peek() === '/') { i++; const b = pow(); return { t: 'frac', a, b, val: qMul(a.val, qInv(b.val)) }; } return a; }
        function atom() {
            if (peek() === 'num') { const v = t[i++].v; return { t: 'num', v, val: dec(v) }; }
            if (peek() === 'pi') { i++; return { t: 'pi', val: qMake(1n, 1n, 1) }; }
            if (peek() === 'sqrt') { i++; const a = atom(); return { t: 'sqrt', a, val: qSqrt(a.val) }; }
            if (peek() === '(') { i++; const e = expr(); if (peek() !== ')') throw new Error('a bracket is not closed'); i++; return { t: 'par', a: e, val: e.val }; }
            throw new Error(`unexpected ${peek() == null ? 'end of line' : '"' + peek() + '"'} in "${str}"`);
        }
        const e = expr(); if (i < t.length) throw new Error(`cannot read "${str}" after ${i} items`);
        return e;
    }
    const qStr = q => (q.d === 1n ? q.n.toString() : q.n + '/' + q.d) + (q.p ? 'π' + (q.p === 1 ? '' : '^' + q.p) : '');
    function calcNode(n, o, top) {
        const col = o && o.color ? { color: o.color } : {};
        switch (n.t) {
            case 'num': return R.t(n.v, col);
            case 'pi': return R.t('π', col);
            case 'sqrt': return R.sqrt(n.a.t === 'par' ? calcNode(n.a.a, o, 'in') : calcNode(n.a, o), col);
            case 'pow': { const b = ['num', 'pi', 'par'].includes(n.a.t) ? calcNode(n.a, o) : calcNode({ t: 'par', a: n.a, val: n.a.val }, o); return R.sup(b, R.t(n.e, col), col); }
            case 'neg': return R.row([R.minus(col), R.gap(0.08), calcNode(n.a, o)], col);
            case 'par': return top === 'frac' ? calcNode(n.a, o, 'in') : R.row([R.t('(', col), calcNode(n.a, o, 'in'), R.t(')', col)], col);
            case 'frac': return R.frac(calcNode(n.a, o, 'frac'), calcNode(n.b, o, 'frac'), col);
            case 'sum': case 'prod': return R.row(n.kids.map(k => (k.t !== 'op' ? calcNode(k, o) : k.op === 'imp' ? R.gap(0.1)
                : R.row([R.gap(0.28), k.op === '-' ? R.minus(col) : R.t({ '+': '+', '*': '×', '÷': '÷' }[k.op], col), R.gap(0.28)], col))), col);
        }
        return R.t('?', col);
    }
    const CLH = 62, CLS = 28;
    F.register('calc_lines', {
        title: 'A calculation worked line by line, each line the one above worked one step further',
        use_when: 'Any arithmetic in Class 11 and 12: substituting numbers, multiplying out, cancelling, adding or subtracting, dividing. The lines are written one under the other; each new line slides in from the one above with the changed line lit, and ends in a green answer box. Use it instead of a picture for adding, subtracting or multiplying. Numbers, + − × ÷ / and brackets only (fractions with /, nested fractions with brackets: 1/(1/2)). Every line must have the same value; the tool checks this exactly.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            lhs: { type: 'string', desc: 'what the first line equals, e.g. "A·B", "R₂", "cos θ"' },
            lines: { type: 'array', required: true, desc: 'the working, first to last, e.g. ["1×1 + 1×(−1)", "1 − 1", "0"]; 2 to 6 lines' },
            unit: { type: 'string', desc: 'a unit written after the last line, e.g. "m", "m/s"' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'lines, answer',
        example: { lhs: 'A·B', lines: ['1×1 + 1×(−1)', '1 − 1', '0'] },
        validate(p) {
            if (!Array.isArray(p.lines) || p.lines.length < 2 || p.lines.length > 6) return ['lines must be a list of 2 to 6 lines'];
            try {
                const vals = p.lines.map(l => calcParse(l).val);
                const bad = vals.findIndex(v => v.n !== vals[0].n || v.d !== vals[0].d || v.p !== vals[0].p);
                if (bad > 0) return [`line ${bad + 1} ("${p.lines[bad]}") equals ${qStr(vals[bad])} but line 1 equals ${qStr(vals[0])}`];
            } catch (x) { return [x.message]; }
            return [];
        },
        animate: { param: 'at', end: p => 0.4 + (p.lines.length - 1) * 1.2 + 1.2, label: 't', scroll: true },
        compute(p) { return { value: qStr(calcParse(p.lines[0]).val), lines: p.lines.length }; },
        readout(p) { return [[p.lhs || 'value', qStr(calcParse(p.lines[0]).val) + (p.unit ? ' ' + p.unit : ''), 'good']]; },
        render(p, id, label) {
            const n = p.lines.length, W = 400, time = p.at == null ? 0.4 + (n - 1) * 1.2 + 1.2 : p.at;
            const rows = p.lines.map(l => calcNode(calcParse(l), {})), eq = R.t('=', {});
            const lhsN = p.lhs ? R.row([R.t(p.lhs, { color: C.ink }), R.gap(0.3)]) : null, w0 = lhsN ? R.measure(lhsN, CLS).w : 0;
            const eqW = R.measure(R.row([eq, R.gap(0.3)]), CLS).w, unitN = p.unit ? R.row([R.gap(0.3), R.t(p.unit, { color: RESC })]) : null;
            const widest = Math.max(...rows.map((r, i) => w0 + eqW + R.measure(r, CLS).w + (i === n - 1 && unitN ? R.measure(unitN, CLS).w : 0)));
            const k = widest > 360 ? 360 / widest : 1, s = CLS * k, ox = Math.max(18, (W - widest * k) / 2);
            const GAP = 16, M = rows.map(r => R.measure(r, s)), pad = 8;
            const ys = []; let yy = 22;
            M.forEach((m, i) => { yy += Math.max(m.up, 0.74 * s) + pad; ys.push(yy); yy += Math.max(m.dn, 0.2 * s) + pad + GAP; });
            const H = Math.round(yy - GAP + 18);
            let body = '';
            for (let i = 0; i < n; i++) {
                const t0 = 0.4 + (i - 1) * 1.2, a = i === 0 ? ph(time, 0, 0.5) : ph(time, t0 + 0.2, t0 + 0.9), e = ease(a);
                if (!a) continue;
                const last = i === n - 1, yFinal = ys[i], y = i === 0 ? yFinal : lerp(ys[i - 1] + (yFinal - ys[i - 1]) * 0.25, yFinal, e);
                const nextA = i < n - 1 ? ph(time, 0.4 + i * 1.2 + 0.2, 0.4 + i * 1.2 + 0.9) : 0;
                const dim = 1 - 0.45 * nextA, lit = i === 0 ? 0 : clamp(1.1 - a, 0, 1) * 0.9;
                const colr = last && a >= 1 ? RESC : NUMC, top = y - Math.max(M[i].up, 0.74 * s) - pad, bh = Math.max(M[i].up, 0.74 * s) + Math.max(M[i].dn, 0.2 * s) + 2 * pad;
                let g = '';
                if (lit > 0.02) g += rect(ox - 8, top, widest * k + 16, bh, '#FFF1C9', 'none', 0, ' rx="8" opacity="' + num(lit, 2) + '"');
                if (last && a >= 1) g += rect(ox - 8, top, widest * k + 16, bh, '#E5F5EC', RESC, 1.4, ' rx="8"');
                let x = ox;
                if (lhsN && i === 0) g += R.draw(lhsN, x, y, s, C.ink, 1).svg;
                x = ox + w0 * k;
                g += R.draw(R.row([eq, R.gap(0.3)]), x, y, s, C.ink, 1).svg;
                x += eqW * k;
                const rowN = calcNode(calcParse(p.lines[i]), { color: colr });
                g += R.draw(rowN, x, y, s, colr, 1).svg;
                if (last && unitN) g += R.draw(unitN, x + R.measure(rowN, s).w, y, s, RESC, 1).svg;
                body += sciPart(id, last ? 'answer' : 'lines', g, ` opacity="${num(a * dim, 3)}"`);
            }
            return sciWrap(id, W, H, rect(1, 1, 398, H - 2, 'none', C.faint, 1.5, ' rx="12"') + body, label || 'Working');
        }
    });

    /* ================================================================ frac_div */
    // A fraction over a fraction (p/q) / (r/s), the place students slip: the lower fraction flips, moves up beside the upper
    // one as a product, the numerators multiply (p × s) and the denominators multiply (q × r), then it is simplified.
    // Every glyph keeps its colour through the moves (upper fraction blue, lower fraction amber), so each number can be followed.
    function fracDivPlan(p) {
        const part = v => { const m = /^(\d{1,3})(?:\/(\d{1,3}))?$/.exec(String(v).replace(/\s+/g, '')); if (!m) throw new Error(`"${v}" must be a whole number or a fraction such as 3/4`); const n = BigInt(m[1]), d = BigInt(m[2] || 1); if (n === 0n || d === 0n) throw new Error('no zeros in a fraction division'); return { p: m[1], q: m[2] || '1', n, d }; };
        const a = part(p.n), b = part(p.d), ps = a.n * BigInt(b.q), qr = BigInt(a.q) * b.n, g = gcdB(ps, qr);
        return { a, b, ps, qr, rn: ps / g, rd: qr / g, g };
    }
    const FDK = [0, 2.0, 3.3, 4.7, 6.0];   // the time each stage is reached; each move takes one second
    F.register('frac_div', {
        title: 'A fraction over a fraction, e.g. 1/(1/2): flip the lower fraction, move it up as a product, multiply across, simplify',
        use_when: 'Whenever a calculation has a fraction divided by a fraction or by a number (1/(1/2), (3/4)/(5/6), 2/(1/3), (1/2)/3), the step most students get wrong. It shows the lower fraction flipping, moving up beside the upper one with ×, the numerators multiplying together and the denominators multiplying together, then the simplified answer, each number keeping its colour.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            n: { type: 'string', required: true, desc: 'the upper part: a whole number or a fraction, e.g. "1", "3/4"' },
            d: { type: 'string', required: true, desc: 'the lower part: a whole number or a fraction, e.g. "1/2", "5/6", "3"' },
            lhs: { type: 'string', desc: 'what it equals, e.g. "R₂/R₁"' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'upper, lower, answer',
        example: { n: '1', d: '1/2', lhs: 'R₂/R₁' },
        validate(p) { try { fracDivPlan(p); } catch (e) { return [e.message]; } return []; },
        animate: { param: 'at', end: () => 7.4, label: 't', scroll: true },
        compute(p) { const q = fracDivPlan(p); return { value: q.rd === 1n ? String(q.rn) : q.rn + '/' + q.rd }; },
        readout(p) { const q = fracDivPlan(p); return [[p.lhs || 'value', q.rd === 1n ? String(q.rn) : q.rn + '/' + q.rd, 'good']]; },
        render(p, id, label) {
            const Q = fracDivPlan(p), time = p.at == null ? 7.4 : p.at, W = 400, H = 282;
            const one = Q.a.q === '1', BL = NUMC, AM = POWC, GR = RESC;
            // [x, y (baseline), size, opacity] of every glyph in each of the five stages
            const AX = 126, AXY = 124, BIG = 34, SM = 26;
            const hid = (x, y, z) => [x, y, z, 0];
            const G = {
                p: { c: BL, t: Q.a.p, st: [one ? [200, 111, BIG, 1] : [200, 90, SM, 1], one ? [200, 111, BIG, 1] : [200, 90, SM, 1], one ? [AX, AXY + 12, BIG, 1] : [AX, AXY - 13, SM, 1], [172, 105, BIG - 4, 1], hid(200, 105, BIG)] },
                q: { c: BL, t: Q.a.q, st: [one ? hid(200, 111, BIG) : [200, 118, SM, 1], one ? hid(200, 111, BIG) : [200, 118, SM, 1], one ? hid(AX, AXY + 12, BIG) : [AX, AXY + 23, SM, 1], [172, 156, BIG - 4, 1], hid(200, 156, BIG)] },
                r: { c: AM, t: Q.b.p, st: [[200, 158, SM, 1], [200, 190, SM, 1], [262, AXY + 23, SM, 1], [226, 156, BIG - 4, 1], hid(200, 156, BIG)] },
                s: { c: AM, t: Q.b.q, st: [[200, 190, SM, 1], [200, 158, SM, 1], [262, AXY - 13, SM, 1], [226, 105, BIG - 4, 1], hid(200, 105, BIG)] },
                xn: { c: C.ink, t: '×', st: [hid(200, 105, BIG), hid(200, 105, BIG), hid(200, 105, BIG), [199, 105, BIG - 4, 1], hid(200, 105, BIG)] },
                xd: { c: C.ink, t: '×', st: [hid(200, 156, BIG), hid(200, 156, BIG), hid(200, 156, BIG), [199, 156, BIG - 4, 1], hid(200, 156, BIG)] },
                xr: { c: C.ink, t: '×', st: [hid(194, AXY + 12, BIG), hid(194, AXY + 12, BIG), [194, AXY + 12, BIG, 1], hid(194, AXY + 12, BIG), hid(194, AXY + 12, BIG)] },
                np: { c: GR, t: String(Q.ps), st: [hid(200, 105, BIG), hid(200, 105, BIG), hid(200, 105, BIG), hid(200, 105, BIG), [200, 108, BIG, 1]] },
                nq: { c: GR, t: String(Q.qr), st: [hid(200, 156, BIG), hid(200, 156, BIG), hid(200, 156, BIG), hid(200, 156, BIG), [200, 160, BIG, 1]] }
            };
            // bars: [x1, x2, y, opacity]
            const B = {
                main: { st: [[130, 270, 120, 1], [130, 270, 120, 1], [130, 270, 120, 0], [120, 280, 123, 1], [150, 250, 125, 1]] },
                up: { st: [[184, 216, 100, one ? 0 : 1], [184, 216, 100, one ? 0 : 1], [AX - 16, AX + 16, AXY - 2, one ? 0 : 1], [172, 172, 110, 0], [172, 172, 110, 0]] },
                low: { st: [[184, 216, 166, 1], [184, 216, 166, 1], [246, 278, AXY - 2, 1], [210, 242, 128, 0], [210, 242, 128, 0]] }
            };
            const seg = k => ease(ph(time, FDK[k + 1] - 1.0, FDK[k + 1]));
            const stage = k => { let u = 0, a = 0; for (let j = 0; j < 4; j++) { const e = seg(j); if (e > 0 && e < 1) { a = j; u = e; break; } if (e >= 1) a = j + 1; } return a >= 4 ? [4, 4, 0] : [a, Math.min(4, a + 1), u]; };
            const [k0, k1, u] = stage(), mix = (arr, i) => lerp(arr[k0][i], arr[k1][i], u);
            let body = '';
            const tag = [['', 0], ['Flip the lower fraction', 1], ['Move it up and multiply', 2], ['Multiply across', 3], ['Simplify', 4]];
            const tg = time < FDK[1] - 1.0 ? '' : time < FDK[2] - 1.0 ? tag[1][0] : time < FDK[3] - 1.0 ? tag[2][0] : time < FDK[4] - 1.0 ? tag[3][0] : tag[4][0];
            if (tg) body += sciPart(id, 'lower', sciSlot(18, 30, tg, 364, { size: 16, weight: 700, color: C.pencil }));
            // the lower fraction is picked out first (the part that gets flipped)
            const hi = ph(time, 0.3, 0.8) * (1 - ph(time, FDK[1] - 1.0, FDK[1] - 0.6));
            if (hi > 0.02 && !Q.b.q.startsWith('0')) body += sciPart(id, 'lower', rect(166, 132, 68, 72, '#FFF1C9', AM, 1.4, ` rx="8" stroke-dasharray="5 4" opacity="${num(hi, 2)}"`));
            Object.keys(B).forEach(key => {
                const o = mix(B[key].st.map(v => [v[0], v[1], v[2], v[3]]), 3);
                if (o < 0.02) return;
                const bx1 = mix(B[key].st, 0), bx2 = mix(B[key].st, 1), by = mix(B[key].st, 2);
                body += sciPart(id, key === 'low' ? 'lower' : 'upper', line(bx1, by, bx2, by, C.ink, 2.2).replace('/>', ` opacity="${num(o, 2)}"/>`));
            });
            Object.keys(G).forEach(key => {
                const g = G[key], o = mix(g.st, 3);
                if (o < 0.02) return;
                const part = key === 'r' || key === 's' ? 'lower' : key === 'np' || key === 'nq' ? 'answer' : 'upper';
                body += sciPart(id, part, tx(mix(g.st, 0), mix(g.st, 1), g.t, { size: mix(g.st, 2), anchor: 'middle', weight: 700, color: g.c, opacity: o }));
            });
            // the answer, once simplified
            const fin = ph(time, FDK[4] + 0.2, FDK[4] + 1.0), res = Q.rd === 1n ? String(Q.rn) : '';
            if (fin) {
                const lh = p.lhs ? p.lhs + ' = ' : '= ';
                let ans = rect(60, 208, 280, Q.rd === 1n ? 44 : 64, '#E5F5EC', GR, 1.4, ' rx="9"');
                if (Q.rd === 1n) ans += tx(200, 239, lh + res, { size: 26, anchor: 'middle', weight: 700, color: GR });
                else ans += R.draw(R.row([R.t(lh, { color: GR }), R.frac(R.t(String(Q.rn), { color: GR }), R.t(String(Q.rd), { color: GR }), { color: GR })]), 200 - R.measure(R.row([R.t(lh), R.frac(R.t(String(Q.rn)), R.t(String(Q.rd)))]), 24).w / 2, 244, 24, GR, 1).svg;
                body += sciPart(id, 'answer', ans, op2(fin));
            }
            return sciWrap(id, W, H, rect(1, 1, 398, H - 2, 'none', C.faint, 1.5, ' rx="12"') + body, label || '1/(1/2)');
        }
    });

    /* ================================================================ derive_steps */
    // A derivation (calculus, algebra) written as a chain of equations; each new line comes in under the last with a short operation label
    // and its new parts in amber. Lines are written in a small LaTeX subset: \frac{}{} \sqrt{} ^{} _{} \int_{lo}^{hi} \ln \sin \cos \tan, greek names, + - = ( ) | /
    const DVG = { theta: 'θ', alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', omega: 'ω', mu: 'μ', pi: 'π', phi: 'φ', tau: 'τ', lambda: 'λ', sigma: 'σ', rho: 'ρ', epsilon: 'ε', Delta: 'Δ', infty: '∞', to: '→', cdot: '·', times: '×', pm: '±', hbar: 'ħ' };
    const DVO = { Rightarrow: '⇒', implies: '⇒', iff: '⇔', rightarrow: '→', approx: '≈', le: '≤', leq: '≤', ge: '≥', geq: '≥', ne: '≠', neq: '≠', propto: '∝', sim: '∼', div: '÷' };
    const DVF = ['sin', 'cos', 'tan', 'ln', 'log', 'exp'];
    function dvParse(src, flags) {
        const st = { n: 0, leaves: [], flags };
        const hl = txt => { const idx = st.n++; st.leaves.push(txt); return flags && flags[idx] ? { color: POWC } : {}; };
        function group(s, i) {   // s[i] is "{": return [inner, indexAfter]
            let d = 0, j = i;
            for (; j < s.length; j++) { if (s[j] === '{') d++; else if (s[j] === '}') { d--; if (!d) break; } }
            if (d) throw new Error('a { is not closed in "' + s + '"');
            return [s.slice(i + 1, j), j + 1];
        }
        function arg(s, i) {   // the argument after ^ _ \frac: a {group} or one character / one \command
            while (s[i] === ' ') i++;
            if (s[i] === '{') return group(s, i);
            if (s[i] === '\\') { const m = /^\\[A-Za-z]+/.exec(s.slice(i)); return [m ? m[0] : s.slice(i, i + 2), i + (m ? m[0].length : 2)]; }
            if (i >= s.length) throw new Error('^ or _ needs something after it in "' + s + '"');
            return [s[i], i + 1];
        }
        function row(s) {
            const nodes = []; let i = 0;
            const op = txt => nodes.push(R.row([R.gap(0.28), R.t(txt, hl(txt)), R.gap(0.28)]));
            while (i < s.length) {
                const c = s[i];
                if (c === ' ') { i++; continue; }
                if (c === '\\') {
                    const m = /^\\([A-Za-z]+|.)/.exec(s.slice(i)), name = m[1]; i += m[0].length;
                    if (name === ',' || name === ';' || name === ' ') { nodes.push(R.gap(0.15)); continue; }
                    if (name === 'left' || name === 'right') continue;
                    if (name === 'quad' || name === 'qquad') { nodes.push(R.gap(name === 'quad' ? 0.7 : 1.4)); continue; }
                    if (DVO[name]) { op(DVO[name]); continue; }
                    if (name === 'dfrac' || name === 'tfrac') { const [a, j] = arg(s, i), [b, k] = arg(s, j); i = k; nodes.push(R.frac(row(a), row(b))); continue; }
                    if (['mathbf', 'mathrm', 'mathit', 'boldsymbol', 'text', 'textbf', 'operatorname'].includes(name)) { const [a, j] = arg(s, i); i = j; nodes.push(row(a)); continue; }
                    if (['vec', 'hat', 'dot', 'bar', 'overrightarrow'].includes(name)) { const [a, j] = arg(s, i); i = j; nodes.push(R.acc(row(a), name === 'overrightarrow' ? 'vec' : name)); continue; }
                    if (name === 'frac') { const [a, j] = arg(s, i), [b, k] = arg(s, j); i = k; nodes.push(R.frac(row(a), row(b))); continue; }
                    if (name === 'sqrt') { const [a, j] = arg(s, i); i = j; nodes.push(R.sqrt(row(a))); continue; }
                    if (name === 'int') {
                        let lo = null, hi = null;
                        for (let t = 0; t < 2; t++) {
                            if (s[i] === '_' && !lo) { const [a, j] = arg(s, i + 1); i = j; lo = row(a); }
                            else if (s[i] === '^' && !hi) { const [a, j] = arg(s, i + 1); i = j; hi = row(a); }
                        }
                        st.n++; st.leaves.push('∫'); nodes.push(R.int(lo, hi, flags && flags[st.n - 1] ? { color: POWC } : {})); continue;
                    }
                    if (DVF.includes(name)) { nodes.push(R.t(name, hl(name)), R.gap(0.12)); continue; }
                    if (DVG[name]) { const g = DVG[name]; if (name === 'cdot') nodes.push(R.row([R.gap(0.14), R.sup(R.t('', hl(g)), R.t('●', Object.assign({ scale: 0.62 }, hl(g))), hl(g)), R.gap(0.1)])); else if (name === 'to' || name === 'pm' || name === 'times') op(g); else nodes.push(R.t(g, hl(g))); continue; }
                    throw new Error('\\' + name + ' is not supported');
                }
                if (c === '^' || c === '_') {
                    const [a, j] = arg(s, i + 1); i = j;
                    const base = nodes.pop() || R.t('', {});
                    nodes.push(c === '^' ? R.sup(base, row(a)) : R.sub(base, row(a)));
                    continue;
                }
                if (c === '{') { const [a, j] = group(s, i); i = j; nodes.push(row(a)); continue; }
                const num0 = /^[0-9]+(?:\.[0-9]+)?/.exec(s.slice(i));
                if (num0) { nodes.push(R.t(num0[0], hl(num0[0]))); i += num0[0].length; continue; }
                if (c === '=' || c === '+' || c === '<' || c === '>') { op(c); i++; continue; }
                if (c === '-') {
                    const prev = s.slice(0, i).trim().slice(-1), unary = !prev || '=+-(*'.includes(prev);
                    if (unary) nodes.push(R.minus(hl('-'))); else { st.n++; st.leaves.push('-'); const o = flags && flags[st.n - 1] ? { color: POWC } : {}; nodes.push(R.row([R.gap(0.28), R.minus(o), R.gap(0.28)])); }
                    i++; continue;
                }
                if (c === '/') { nodes.push(R.row([R.gap(0.1), R.t('/', hl('/')), R.gap(0.1)])); i++; continue; }
                if (c === ',' || c === ';' || c === ':') { nodes.push(R.t(c, hl(c)), R.gap(0.2)); i++; continue; }
                if ('()[]|'.includes(c)) { nodes.push(R.t(c, hl(c))); i++; continue; }
                if (/[A-Za-z]/.test(c)) { nodes.push(R.t(c, hl(c))); i++; continue; }
                if ('°′″'.includes(c)) { nodes.push(R.t(c, hl(c))); i++; continue; }
                throw new Error('"' + c + '" is not supported in a derive line');
            }
            return R.row(nodes);
        }
        const node = row(String(src));
        return { node, leaves: st.leaves };
    }
    // which leaves of line b are new compared with line a (longest common subsequence of the leaf lists)
    function dvNew(a, b) {
        const L = Array.from({ length: a.length + 1 }, () => new Array(b.length + 1).fill(0));
        for (let i = a.length - 1; i >= 0; i--) for (let j = b.length - 1; j >= 0; j--) L[i][j] = a[i] === b[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
        const flags = new Array(b.length).fill(true); let i = 0, j = 0;
        while (i < a.length && j < b.length) { if (a[i] === b[j]) { flags[j] = false; i++; j++; } else if (L[i + 1][j] >= L[i][j + 1]) i++; else j++; }
        return flags;
    }
    function dvPlan(lines) {
        const plain = lines.map(l => dvParse(l.eq)), out = [];
        lines.forEach((l, i) => {
            const flags = i ? dvNew(plain[i - 1].leaves, plain[i].leaves) : null;
            out.push({ ink: plain[i].node, hot: flags ? dvParse(l.eq, flags).node : plain[i].node, op: l.op || '' });
        });
        return out;
    }
    const DVS = 25;
    F.register('derive_steps', {
        title: 'A derivation as a chain of equations, each line from the one above with its operation named',
        use_when: 'Calculus and algebra derivations: separate the variables, integrate with limits, apply the limits, solve for the result, differentiate to check. Each line slides in under the last with a short label (separate, integrate, limits, solve) and the parts that changed in amber; the last line is the result, boxed in green. Lines are written in a small LaTeX subset: \\frac{a}{b}, \\sqrt{x}, x^{2}, x_{1}, \\int_{0}^{t}, \\ln, \\sin, greek letters (\\theta), + - = ( ). Each line must follow from the one above; the tool checks only that the lines can be written, so the content is checked separately.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            lines: { type: 'array', required: true, desc: '2 to 6 items {eq, op}: eq the equation in the LaTeX subset, op a label of up to 14 characters such as "separate", "integrate", "limits", "solve" (the first line has none)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'lines, answer',
        example: { lines: [{ eq: '\\frac{dv}{dt}=-kv^{2}' }, { eq: '\\frac{dv}{v^{2}}=-k\\,dt', op: 'separate' }, { eq: '-\\frac{1}{v}+\\frac{1}{u}=-kt', op: 'integrate' }, { eq: 'v=\\frac{u}{1+kut}', op: 'solve' }] },
        validate(p) {
            if (!Array.isArray(p.lines) || p.lines.length < 2 || p.lines.length > 6) return ['lines must be a list of 2 to 6 lines'];
            const e = [];
            p.lines.forEach((l, i) => {
                if (!l || typeof l.eq !== 'string' || !l.eq.trim()) { e.push(`line ${i + 1} needs an eq`); return; }
                if (l.eq.length > 90) e.push(`line ${i + 1} is longer than 90 characters; split it into two lines`);
                if (l.op != null && String(l.op).length > 14) e.push(`line ${i + 1}: op "${l.op}" is longer than 14 characters`);
                try { dvParse(l.eq); } catch (x) { e.push(`line ${i + 1}: ${x.message}`); }
            });
            return e;
        },
        animate: { param: 'at', end: p => 0.4 + (p.lines.length - 1) * 1.2 + 1.2, label: 't', scroll: true },
        compute(p) { return { lines: p.lines.length, leaves: dvParse(p.lines[p.lines.length - 1].eq).leaves.length }; },
        readout(p) { return [['result', p.lines[p.lines.length - 1].eq, 'good']]; },
        render(p, id, label) {
            const n = p.lines.length, W = 400, time = p.at == null ? 0.4 + (n - 1) * 1.2 + 1.2 : p.at, plan = dvPlan(p.lines);
            const widest = Math.max(...plan.map(r => R.measure(r.ink, DVS).w)), k = widest > 356 ? 356 / widest : 1, s = DVS * k;
            const ox = Math.max(18, (W - widest * k) / 2), M = plan.map(r => R.measure(r.ink, s)), pad = 8, CAP = 32;
            const ys = []; let yy = 20;
            M.forEach((m, i) => { yy += (i ? CAP : 0) + Math.max(m.up, 0.74 * s) + pad; ys.push(yy); yy += Math.max(m.dn, 0.2 * s) + pad + 10; });
            const H = Math.round(yy - 10 + 16);
            let body = '';
            for (let i = 0; i < n; i++) {
                const t0 = 0.4 + (i - 1) * 1.2, a = i === 0 ? ph(time, 0, 0.5) : ph(time, t0 + 0.2, t0 + 0.9), e = ease(a);
                if (!a) continue;
                const last = i === n - 1, yFinal = ys[i], y = i === 0 ? yFinal : lerp(ys[i - 1] + (yFinal - ys[i - 1]) * 0.25, yFinal, e);
                const nextA = i < n - 1 ? ph(time, 0.4 + i * 1.2 + 0.2, 0.4 + i * 1.2 + 0.9) : 0;
                const dim = 1 - 0.35 * nextA, up = Math.max(M[i].up, 0.74 * s), dn = Math.max(M[i].dn, 0.2 * s), top = y - up - pad, bh = up + dn + 2 * pad;
                let g = '';
                if (last && a >= 1) g += rect(ox - 10, top, widest * k + 20, bh, '#E5F5EC', RESC, 1.4, ' rx="8"');
                const hot = i > 0 && !last, done = a >= 1 && last;
                const ink = last && a >= 1 ? RESC : C.ink;
                if (hot && nextA < 1) g += R.draw(plan[i].hot, ox, y, s, ink, (1 - nextA) * 1).svg;
                if (!hot || nextA > 0) g += R.draw(plan[i].ink, ox, y, s, ink, hot ? nextA : 1).svg;
                if (i > 0 && plan[i].op) g += sciSlot(ox, top - 6, '↓ ' + plan[i].op, 220, { size: 13, color: POWC, weight: 700 });
                body += sciPart(id, last ? 'answer' : 'lines', g, ` opacity="${num(a * dim, 3)}"`);
            }
            return sciWrap(id, W, H, rect(1, 1, 398, H - 2, 'none', C.faint, 1.5, ' rx="12"') + body, label || 'Derivation');
        }
    });

    /* ================================================================ R.parse and frac_pq */
    // R.parse(text, opts): a formula written as text -> a node of the kit above. Subscripts x_1 or x_{12}, powers x^2 or x^{2}, √(...) roots,
    // \frac{p}{q} fractions (nested if you like), greek words (theta, alpha, ...), a round dot for ·, + − × = with air around them.
    const PGK = { theta: 'θ', alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', omega: 'ω', phi: 'φ', mu: 'μ', pi: 'π', tau: 'τ', lambda: 'λ', sigma: 'σ', rho: 'ρ', epsilon: 'ε', Delta: 'Δ' };
    const pDot = o => R.row([R.gap(0.14), R.sup(R.t('', o), R.t('●', Object.assign({ scale: 0.62 }, o)), o), R.gap(0.1)]);   // the font's · reads as a minus at this size
    R.parse = (src, o = {}) => {
        src = String(src); const nodes = []; let i = 0, sp = false, lastWord = false;
        const group = (s, k) => { let d = 0, j = k; for (; j < s.length; j++) { if (s[j] === '{') d++; else if (s[j] === '}') { d--; if (!d) break; } } if (d) throw new Error('a { is not closed in "' + s + '"'); return [s.slice(k + 1, j), j + 1]; };
        const arg = (s, k) => { while (s[k] === ' ') k++; if (s[k] === '{') return group(s, k); if (k >= s.length) throw new Error('^ or _ needs something after it in "' + s + '"'); return [s[k], k + 1]; };
        const gap = w => R.gap(w);
        while (i < src.length) {
            const c = src[i];
            if (c === ' ') { i++; sp = true; continue; }
            if (c === '√' && src[i + 1] === '(') {
                let d = 0, j = i + 1;
                for (; j < src.length; j++) { if (src[j] === '(') d++; else if (src[j] === ')') { d--; if (!d) break; } }
                if (d) throw new Error('a ( is not closed in "' + src + '"');
                nodes.push(R.sqrt(R.parse(src.slice(i + 2, j), o), o)); i = j + 1; continue;
            }
            if (c === '\\') {
                const m = /^\\([A-Za-z]+)/.exec(src.slice(i));
                if (!m) throw new Error('a backslash must be followed by a name in "' + src + '"');
                i += m[0].length;
                if (m[1] === 'frac') { const [a, j] = arg(src, i), [b, k] = arg(src, j); i = k; nodes.push(R.frac(R.parse(a, o), R.parse(b, o), o)); continue; }
                if (m[1] === 'sqrt') { const [a, j] = arg(src, i); i = j; nodes.push(R.sqrt(R.parse(a, o), o)); continue; }
                if (m[1] === 'cdot') { nodes.push(pDot(o)); continue; }
                if (m[1] === 'times') { nodes.push(R.row([gap(0.22), R.t('×', o), gap(0.22)])); continue; }
                if (PGK[m[1]]) { nodes.push(R.t(PGK[m[1]], o)); continue; }
                throw new Error('\\' + m[1] + ' is not supported');
            }
            const m = /^(?:[A-Za-zα-ωΑ-Ω]+|\d+(?:\.\d+)?|[^\s])/.exec(src.slice(i));
            let tok = m[0]; i += tok.length;
            if (/^[A-Za-z]+$/.test(tok) && PGK[tok]) tok = PGK[tok];
            let node;
            if (tok === '|') node = R.vbar(o);
            else if (tok === '=' || tok === '+' || tok === '±') node = R.row([gap(0.28), R.t(tok, o), gap(0.28)]);
            else if (tok === '×') node = R.row([gap(0.22), R.t('×', o), gap(0.22)]);
            else if (tok === '·' || tok === '⋅') node = pDot(o);
            else if (tok === '-' || tok === '−') {
                const prev = src.slice(0, i - 1).trim().slice(-1), unary = !prev || '=+-−×·(/'.includes(prev);
                node = unary ? R.minus(o) : R.row([gap(0.28), R.minus(o), gap(0.28)]);
            } else if (tok === '/') node = R.row([gap(0.1), R.t('/', o), gap(0.1)]);
            else node = R.t(tok, o);
            const word = /^[A-Za-zα-ωΑ-Ω0-9]/.test(tok);
            if (sp && lastWord && word) nodes.push(R.gap(0.3));   // a space between two words or numbers is kept
            sp = false; lastWord = word;
            while (src[i] === '_' || src[i] === '^') {
                const k = src[i]; let a;
                if (src[i + 1] === undefined) throw new Error('^ or _ needs something after it in "' + src + '"');
                if (src[i + 1] === '{') { const [g, j] = group(src, i + 1); a = g; i = j; } else { a = src[i + 1]; i += 2; }
                node = k === '_' ? R.sub(node, R.t(a, o), o) : R.sup(node, R.t(a, o), o);
            }
            nodes.push(node);
        }
        return R.row(nodes, o);
    };
    const FPS = 30, FP_STEP = 1.6;
    function fpRows(p) { return [{ p: p.p, q: p.q }].concat(Array.isArray(p.steps) ? p.steps : []); }
    F.register('frac_pq', {
        title: 'Any expression over any expression, drawn as a proper fraction (P over Q)',
        use_when: 'Whenever a fraction has a whole expression on top or underneath: R₂/R₁ = sin 2θ₂ / sin 2θ₁, (a + b − c)/(d × e), cos θ = A·B / |A||B|. Write p and q as plain text (x_1, x^2, √(...), greek words, + − × ·, even \\frac{}{} inside) and the bar is drawn as wide as the wider part. Optional steps write the same fraction again on the lines below, each line equal to the one above (put the values in, simplify). Numerator and denominator come in one after the other and are named, so students see which is which.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            lhs: { type: 'string', desc: 'what the fraction equals, shown before the "=", e.g. "R₂/R₁" or "cos θ"' },
            p: { type: 'string', required: true, desc: 'the numerator, any expression, e.g. "a + b − c"' },
            q: { type: 'string', required: true, desc: 'the denominator, any expression, e.g. "|A| × |B|"' },
            steps: { type: 'array', desc: 'up to 3 more {p, q}: the same fraction again, each equal to the one above' },
            names: { type: 'boolean', desc: 'write "numerator" and "denominator" beside the first fraction (default true when there is room)' },
            pcolor: { type: 'string', desc: 'numerator colour, #rrggbb' },
            qcolor: { type: 'string', desc: 'denominator colour, #rrggbb' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'numerator, denominator, bar',
        example: { lhs: 'R₂/R₁', p: 'sin 2θ_2', q: 'sin 2θ_1', steps: [{ p: 'sin 90°', q: 'sin 30°' }, { p: '1', q: '\\frac{1}{2}' }] },
        validate(p) {
            const e = [];
            ['p', 'q'].forEach(k => { if (typeof p[k] !== 'string' || !p[k].trim()) e.push(`${k} needs text`); else if (p[k].length > 60) e.push(`${k} is longer than 60 characters`); });
            if (p.steps != null && (!Array.isArray(p.steps) || p.steps.length > 3)) e.push('steps must be a list of at most 3');
            (p.steps || []).forEach((s, i) => ['p', 'q'].forEach(k => { if (!s || typeof s[k] !== 'string' || !s[k].trim() || s[k].length > 60) e.push(`step ${i + 1}: ${k} needs text of at most 60 characters`); }));
            ['pcolor', 'qcolor'].forEach(k => { if (p[k] != null && !/^#[0-9a-fA-F]{6}$/.test(p[k])) e.push(`${k} must be #rrggbb`); });
            if (!e.length) { try { fpRows(p).forEach(r => { R.parse(r.p); R.parse(r.q); }); if (p.lhs) R.parse(p.lhs); } catch (x) { e.push(x.message); } }
            return e;
        },
        animate: { param: 'at', end: p => 0.4 + fpRows(p).length * FP_STEP, label: 't', scroll: true },
        compute(p) { return { rows: fpRows(p).length }; },
        readout(p) { return fpRows(p).map((r, i) => [i ? '=' : (p.lhs || 'P/Q'), r.p + ' / ' + r.q, 'good']); },
        render(p, id, label) {
            const W = 400, rows = fpRows(p), time = p.at == null ? 0.4 + rows.length * FP_STEP : p.at;
            const pc = p.pcolor || C.ink, qc = p.qcolor || C.ink;
            const lhs = p.lhs ? R.row([R.parse(p.lhs, { color: C.ink }), R.gap(0.1), R.t('=', { color: C.ink }), R.gap(0.3)]) : null, lw = lhs ? R.measure(lhs, FPS).w : 0;
            const eqN = R.row([R.t('=', { color: C.ink }), R.gap(0.3)]);
            const fr = rows.map(r => ({ pn: R.parse(r.p, { color: pc }), qn: R.parse(r.q, { color: qc }) }));
            fr.forEach(f => { f.node = R.frac(f.pn, f.qn, { color: C.ink }); f.m = R.measure(f.node, FPS); });
            const widest = Math.max(...fr.map(f => f.m.w)) + (lhs || fr.length > 1 ? Math.max(lw, R.measure(eqN, FPS).w) : 0), k = widest > 340 ? 340 / widest : 1, s = FPS * k;
            const x0 = Math.max(16, (W - widest * k) / 2), lead = (lhs || fr.length > 1 ? Math.max(lw, R.measure(eqN, FPS).w) : 0) * k;
            const names = p.names !== false && x0 + lead + Math.max(...fr.map(f => f.m.w)) * k + 96 < W;
            let y = 18, body = '';
            fr.forEach((f, i) => {
                const m = R.measure(f.node, s), up = m.up + 6, dn = m.dn + 6, base = y + up, t0 = i * FP_STEP;
                const aP = ph(time, t0, t0 + 0.5), aBar = ph(time, t0 + 0.5, t0 + 0.8), aQ = ph(time, t0 + 0.8, t0 + 1.3);
                const fx = x0 + lead, sl = R.slots(f.node, fx, base, s);
                if (i === 0 && lhs) body += R.draw(lhs, x0 + (lead - lw * k), base, s, C.ink, 1).svg;
                if (i > 0) body += sciPart(id, 'bar', R.draw(eqN, x0 + (lead - R.measure(eqN, s).w), base, s, C.ink, 1).svg, op2(ph(time, t0, t0 + 0.4)));
                const wP = R.measure(f.pn, s).w, wQ = R.measure(f.qn, s).w;
                body += sciPart(id, 'numerator', R.draw(f.pn, sl.n.cx - wP / 2, sl.n.y, s, pc, 1).svg, op2(aP));
                const barW = (sl.w - 0.12 * s) * aBar;
                if (aBar > 0) body += sciPart(id, 'bar', line(fx + 0.06 * s, sl.axis, fx + 0.06 * s + barW, sl.axis, C.ink, Math.max(1.8, 0.075 * s)));
                body += sciPart(id, 'denominator', R.draw(f.qn, sl.d.cx - wQ / 2, sl.d.y, s, qc, 1).svg, op2(aQ));
                if (i === 0 && names) {
                    const nx = fx + sl.w + 10;
                    body += sciPart(id, 'numerator', tx(nx, sl.n.y - 2, 'numerator', { size: 12, color: pc === C.ink ? C.pencil : pc, weight: 700 }), op2(aP))
                        + sciPart(id, 'denominator', tx(nx, sl.d.y - 2, 'denominator', { size: 12, color: qc === C.ink ? C.pencil : qc, weight: 700 }), op2(aQ));
                }
                y = base + dn + 22;
            });
            const H = Math.round(y - 4);
            return sciWrap(id, W, H, rect(1, 1, 398, H - 2, 'none', C.faint, 1.5, ' rx="12"') + body, label || 'Fraction P over Q');
        }
    });

    F.sci = { dec, decStr, addD, subD, mulD, divD, shiftD, normSci, parseSci, sciPlan, colPlan, sqrtPlan, writePlan, R };
    F.mathtext = R;   // fractions, roots and powers for any tool: see the note above R
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
