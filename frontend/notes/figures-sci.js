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
                return svgWrap(id, W, H + 20, g, label || `${p.a} ${OPS[p.op]} ${p.b} in standard form`);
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
            return svgWrap(id, W, H, g, label || `${p.n} in standard form`);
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
            return svgWrap(id, W, yEnd + 100, g, label || `square root of ${p.n}`);
        }
    });


    /* ================================================================ trig_value */
    // Exact table entries are symbolic strings. No Math.sin/cos/tan, degree-to-radian
    // conversion, or floating-point evaluation is used for a trigonometric result.
    const TRIG = {
        0: { sin: '0', cos: '1', tan: '0', opp: '0', adj: '1', hyp: '1' },
        30: { sin: '1/2', cos: 'sqrt3/2', tan: 'sqrt3/3', opp: '1', adj: '√3', hyp: '2' },
        45: { sin: 'sqrt2/2', cos: 'sqrt2/2', tan: '1', opp: '1', adj: '1', hyp: '√2' },
        60: { sin: 'sqrt3/2', cos: '1/2', tan: 'sqrt3', opp: '√3', adj: '1', hyp: '2' },
        90: { sin: '1', cos: '0', tan: null, opp: '1', adj: '0', hyp: '1' }
    };
    const SPECIAL = [0, 30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 360];
    const TRIG_FNS = ['sin', 'cos', 'tan', 'asin', 'acos', 'atan'];
    const canonicalTrig = s => String(s).trim().replace(/\s+/g, '').replace(/−/g, '-')
        .replace(/√\(?([23])\)?/g, 'sqrt$1').replace(/sqrt\(([23])\)/g, 'sqrt$1');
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
        if (!/^-?(?:0|1|2|1\/2|sqrt2\/2|sqrt3\/2|sqrt3\/3|sqrt3)$/.test(value))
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
        parts: 'reference, triangle, opposite, adjacent, hypotenuse, quadrant, ratio, answer',
        example: { fn: 'sin', angle: 30 },
        validate(p) {
            const errors = checkParams(this.params, p);
            if (errors.length) return errors;
            try { trigPlan(p); } catch (e) { return [e.message]; }
            return [];
        },
        animate: { param: 'at', end: () => 5, label: 't', scroll: true },
        compute(p) {
            const t = trigPlan(p);
            return { answer: t.answer, exact: true, reference_angle: t.ref, quadrant: t.quadrant, ratio: t.value };
        },
        readout(p) { const t = trigPlan(p); return [[t.input, t.answer, 'good']]; },
        render(p, id, label) {
            const t = trigPlan(p), W = 400, stage = p.at == null ? 5 : p.at;
            const fn = t.fn, name = t.inverse ? t.requested : fn;
            const S = t.sides, axis = t.ref === 0 || t.ref === 90;
            let body = '';
            body += '<g data-figpart="' + id + ':reference">'
                + sciSlot(18, 31, t.input, 364, { size: 23, weight: 700, color: NUMC }) + '</g>';
            body += '<g data-figpart="' + id + ':triangle">';
            // The triangle is schematic; only the side labels carry mathematical values.
            if (axis) {
                const vertical = t.ref === 90;
                body += line(68, 201, vertical ? 68 : 297, vertical ? 63 : 201, C.ink, 3);
                body += sciSlot(107, 91, 'Axis: no non-degenerate triangle', 252, { size: 15, color: C.pencil });
            } else {
                const tall = t.ref === 60, steep = t.ref === 45, xx = tall ? 155 : steep ? 177 : 270;
                const yy = tall ? 60 : steep ? 73 : 103;
                body += '<path d="M68 201 L' + xx + ' 201 L' + xx + ' ' + yy
                    + ' Z" fill="none" stroke="' + C.ink + '" stroke-width="2.6"/>';
                body += rect(xx - 14, 187, 14, 14, 'none', C.pencil, 1);
            }
            body += '</g>';
            const showSides = stage >= 1;
            if (showSides) {
                const tall = t.ref === 60, steep = t.ref === 45, xx = tall ? 155 : steep ? 177 : 270, yy = tall ? 60 : steep ? 73 : 103;
                body += '<g data-figpart="' + id + ':opposite">'
                    + sciSlot(xx + 12, Math.round((yy + 201) / 2) + 6, 'opp ' + S.opp, 380 - xx - 12, { size: 17, weight: 700, color: fn === 'sin' || fn === 'tan' ? NUMC : C.ink }) + '</g>';
                body += '<g data-figpart="' + id + ':adjacent">'
                    + sciSlot(90, 233, 'adj ' + S.adj, 150, { size: 17, weight: 700, color: fn === 'cos' || fn === 'tan' ? NUMC : C.ink }) + '</g>';
                body += '<g data-figpart="' + id + ':hypotenuse">'
                    + sciSlot(Math.max(14, Math.round((68 + xx) / 2) - 78), Math.round((yy + 201) / 2) - 12, 'hyp ' + S.hyp, 80, { size: 17, weight: 700, color: fn !== 'tan' ? NUMC : C.ink }) + '</g>';
            }
            if (stage >= 2) {
                const ratio = fn === 'sin' ? 'opposite / hypotenuse'
                    : fn === 'cos' ? 'adjacent / hypotenuse' : 'opposite / adjacent';
                body += '<g data-figpart="' + id + ':ratio">'
                    + sciSlot(18, 272, name + ': ' + ratio, 364, { size: 18, color: NUMC }) + '</g>';
            }
            if (stage >= 3) {
                const sign = t.value.charAt(0) === '-' ? 'negative' : t.value === '0' ? 'zero' : 'positive';
                body += '<g data-figpart="' + id + ':quadrant">'
                    + sciSlot(18, 308, 'Reference ' + t.ref + '° · ' + t.quadrant + ' · ' + sign, 364, { size: 17, color: POWC }) + '</g>';
            }
            if (stage >= 4) {
                body += '<g data-figpart="' + id + ':answer">'
                    + rect(12, 328, 376, 51, '#E5F5EC', RESC, 1, ' rx="9"')
                    + sciSlot(25, 361, t.input + ' = ' + prettySurd(t.answer), 348, { size: 25, color: RESC, weight: 700 }) + '</g>';
            }
            return svgWrap(id, W, 393, body, label || 'Exact special-angle trigonometry');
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
        parts: 'input, factor, cancellation, answer, exponent',
        example: { value: '36', from: 'km/h', to: 'm/s' },
        validate(p) {
            const errors = checkParams(this.params, p);
            if (errors.length) return errors;
            try { unitPlan(p); } catch (e) { return [e.message]; }
            return [];
        },
        animate: { param: 'at', end: p => 2 + unitPlan(p).factors.length * 2, label: 't', scroll: true },
        compute(p) { const q = unitPlan(p); return { answer: q.answer, display: q.display, unit: q.to, exact: true, factors: q.factors.map(f => ({ numerator: f.n.toString() + ' ' + f.numeratorUnit, denominator: f.d.toString() + ' ' + f.denominatorUnit })) }; },
        readout(p) { const q = unitPlan(p); return [[q.input + ' ' + q.from, q.display + ' ' + q.to, 'good']]; },
        render(p, id, label) {
            const q = unitPlan(p), W = 400, t = p.at == null ? 10000 : p.at;
            const H = 205 + q.factors.length * 90, rootY = 70;
            let body = '<g data-figpart="' + id + ':input">'
                + sciSlot(16, 33, 'Convert ' + q.from + ' to ' + q.to, 368, { size: 22, weight: 700, color: C.ink })
                + sciSlot(19, rootY, q.input + ' ' + q.from, 340, { size: 24, weight: 700, color: NUMC }) + '</g>';
            for (let i = 0; i < q.factors.length; i++) {
                if (t < 1 + i * 2) break;
                const f = q.factors[i], y = 104 + i * 90;
                const fracTop = f.n.toString() + ' ' + f.numeratorUnit;
                body += '<g data-figpart="' + id + ':factor">'
                    + sciSlot(26, y + 21, '×', 26, { size: 23, weight: 700, color: C.ink })
                    + sciSlot(105, y + 12, fracTop, 260, { size: 22, color: NUMC, weight: 700 })
                    + line(96, y + 19, 370, y + 19, C.ink, 1.8)
                    // Fixed slots for the denominator number and cancellable unit.
                    + sciSlot(105, y + 47, f.d.toString(), 68, { size: 22, color: POWC, weight: 700 })
                    + sciSlot(195, y + 47, f.denominatorUnit, 115, { size: 22, color: POWC, weight: 700 }) + '</g>';
                if (t >= 2 + i * 2) {
                    body += '<g data-figpart="' + id + ':cancellation">'
                        // The strike passes through the unit glyphs, not the fraction bar or factor.
                        + line(190, y + 40, 190 + Math.min(112, f.denominatorUnit.length * 17), y + 40, BADC, 2.5)
                        + sciSlot(15, y + 70, 'Cancel ' + f.denominatorUnit + ' with the previous unit', 365, { size: 15, color: BADC }) + '</g>';
                }
            }
            if (t >= 1 + q.factors.length * 2) {
                const y = 105 + q.factors.length * 90;
                body += '<g data-figpart="' + id + ':answer">'
                    + rect(12, y - 3, 376, 66, '#E5F5EC', RESC, 1, ' rx="9"')
                    + sciSlot(22, y + 28, q.display + ' ' + q.to, 356, { size: 24, color: RESC, weight: 700 }) + '</g>';
                if (q.display.indexOf('× 10') >= 0) {
                    body += '<g data-figpart="' + id + ':exponent">'
                        + sciSlot(22, y + 51, 'Exact power of ten; no rounding', 340, { size: 15, color: POWC }) + '</g>';
                }
            }
            return svgWrap(id, W, H, body, label || 'Convert ' + p.from + ' to ' + p.to);
        }
    });

    F.sci = { dec, decStr, addD, subD, mulD, divD, shiftD, normSci, parseSci, sciPlan, colPlan, sqrtPlan, writePlan };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
