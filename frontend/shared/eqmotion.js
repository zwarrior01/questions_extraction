/* Equation motion: equations and fractions solved by moving their pieces, drawn so every symbol travels smoothly
   between steps. No rule is written anywhere: the motion carries it.

     swap        the two sides slide past each other (so the unknown is on the left)
     transpose   a term lifts, arcs over "=", and its sign turns into its partner exactly as it passes the equals sign
                 (+ green ⇄ − red); the gap it left closes
     divide      a small × appears where a factor multiplied, it arcs over "=", turns into ÷ as it crosses, and a fraction
                 bar unrolls under the WHOLE other side while the factor settles beneath it
     blocked     a factor that shares its side with another term tries to lift, is held by a band tied to that term,
                 stretches it and snaps back
     split       a number cracks into two factors, so a factor it shares with the other side of the bar shows (12 → 4 × 3)
     cancel      the same factor on top and below lights up in one colour, both glide to the bar and fade away
     nocancel    a factor in a sum tries to drop onto its match below; a band from the other term pulls it back
     scale       top and bottom are multiplied by the same number until the bottom is 10, 100 or 1000 (decimal questions)
     decimal     a fraction over 10, 100 or 1000 slides into a decimal
     undivide    the bar under the unknown's side crosses "=" as ×: (x + 3)/2 = 5 → x + 3 = 5 × 2
     negate      −x = … : both sides change sign
     A term crossing into a side with a fraction stays beside it (5 crossing into a/b gives a/b − 5); dividing a side
     that holds fractions divides every term. A sum below a bar is refused: write (x + 3)/2.
     longdiv     a fraction whose bottom never scales to a power of 10 is divided out (longdiv.js shows how): 1/3 → 0.3̄;
                 the repeating digits run on, then fold under one bar
     unpack      an improper fraction's top breaks into copies of the bottom and what is left: 7/3 → (3 + 3 + 1)/3
                 (a big quotient is written as one product: 100/3 → (33 × 3 + 1)/3)
     spread      the bar splits so every piece gets its own copy of the bottom: 3/3 + 3/3 + 1/3
     ones        every piece that is the bottom over itself cancels to 1 (or q × d / d to q): 1 + 1 + 1/3
     mixed       the + between the whole number and the proper fraction tucks away: 2 + 1/3 → 2⅓
     compute     numbers merge into their value

   Written plainly: "x + 7 = 12", "3x = 12", "ab + c = d", "v = u + at", or an expression alone: "12/18", "(2+3)/2",
   "6ab/3b". A term is a sign and factors (numbers and single letters); a side may have a denominator.

   QXEqMotion.plan(text, {solve: 'x', blocked: true, strategy: 'fraction' | 'decimal'}) → {states, moves}
   QXEqMotion.svg(plan, progress)   progress p ∈ [0, moves.length]: integer p rests on states[p]; p = i + u plays move i
   QXEqMotion.value(state, vars)    → [left, right] (right is null for an expression); every state keeps the value
   Strategies: 'fraction' cancels to lowest terms; 'decimal' never cancels a power of 10 below the bar, scales the bottom
   up to one, then writes the decimal (2/10 → 0.2, 3/4 → 75/100 → 0.75). An improper fraction first becomes a mixed
   number, and only its proper part is turned into a decimal (7/3 → 2⅓ → 2 + 0.3̄ → 2.3̄). {mixed: true} stops at the
   mixed number in a fraction question. Runs in the browser and in Node. */
(function (root) {
    'use strict';
    const C = { ink: '#22357A', faint: '#9AA3B5', paper: '#FFF8DC', tile: '#E3EBFA', tileEdge: '#C9D6F0', move: '#B7791F',
        plus: '#1F8A4C', minus: '#C2402F', times: '#2F5BB7', div: '#7C3AED', band: '#C2402F', done: '#1F8A4C',
        pair: '#0E9F8E', pairBg: '#CCF2EC', dec: '#0E7490' };
    const FONT = "'STIX Two Text', 'Cambria Math', 'Times New Roman', serif";
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const lerp = (a, b, u) => a + (b - a) * u;
    const ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
    const n1 = v => Math.round(v * 10) / 10;
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a || 1; };
    const isPow10 = n => n >= 10 && /^10*$/.test(String(n));
    const POW10 = [10, 100, 1000, 10000];
    // 7/3 → {int: '2', pre: '', rep: '3'} (the same as QXLongDiv.recurring)
    function recurring(n, d) {
        const int = Math.floor(n / d);
        let r = n % d, digits = '';
        const seen = new Map();
        while (r && !seen.has(r)) { seen.set(r, digits.length); r *= 10; digits += Math.floor(r / d); r %= d; }
        if (!r) return { int: String(int), pre: digits, rep: '' };
        return { int: String(int), pre: digits.slice(0, seen.get(r)), rep: digits.slice(seen.get(r)) };
    }

    /* ---------------------------------------------------------------- the equation */
    let uid = 0;
    const fac = text => ({ id: `f${++uid}`, text: String(text), num: /^[\d.]/.test(String(text)) });
    const facsOf = body => (body.match(/\d+(?:\.\d+)?|[a-zA-Z]/g) || []).map(fac);
    const strip = s => (s.startsWith('(') && s.endsWith(')') ? s.slice(1, -1) : s);
    function topLevelSlash(s) {
        let d = 0;
        for (let i = s.length - 1; i >= 0; i--) { const c = s[i]; if (c === ')') d++; else if (c === '(') d--; else if (c === '/' && d === 0) return i; }
        return -1;
    }
    function parseSide(raw) {
        const s = raw.replace(/\s+/g, '').replace(/−/g, '-').replace(/[×·*]/g, '*');   // '*' keeps 0.52 × 0.1 two numbers
        const k = topLevelSlash(s), top = strip(k < 0 ? s : s.slice(0, k)), below = k < 0 ? '' : strip(s.slice(k + 1));
        if (/[+-]/.test(below)) throw new Error(`"${raw.trim()}": a fraction bar covers its whole side; write a sum as (top)/(product), e.g. (x + 3)/2`);
        const den = k < 0 ? [] : facsOf(below);
        const parts = top.match(/[+-]?[^+-]+/g) || [];
        return { terms: parts.map(p => ({ id: `t${++uid}`, sign: p[0] === '-' ? -1 : 1, factors: facsOf(p.replace(/^[+-]/, '')) })), den };
    }
    function parse(text) {
        const [l, r] = text.split('=');
        return { L: parseSide(l), R: r == null ? null : parseSide(r) };
    }
    const clone = e => JSON.parse(JSON.stringify(e));
    const other = k => (k === 'L' ? 'R' : 'L');
    const has = (term, v) => term.factors.some(f => f.text === v);
    const sideHas = (side, v) => side.terms.some(t => has(t, v));
    const fv = f => (f.val != null ? f.val : Number(f.text));   // a recurring decimal carries its exact value
    const prod = fs => fs.reduce((p, f) => p * fv(f), 1);
    const allNum = fs => fs.every(f => f.num);
    const fmt = v => String(Math.round(v * 1e9) / 1e9);

    /* ---------------------------------------------------------------- moves (each returns the next state) */
    // a side over one bar → each term over its own copy of the bar (a/b and (a + c)/b = a/b + c/b)
    function barToTerms(side) {
        if (!side.den.length) return;
        side.terms.forEach((t, i) => { t.den = (t.den || []).concat(i === 0 ? side.den : side.den.map(f => fac(f.text))); });
        side.den = [];
    }
    function transpose(e, termId) {
        const n = clone(e), k = n.L.terms.some(t => t.id === termId) ? 'L' : 'R', i = n[k].terms.findIndex(t => t.id === termId);
        const [t] = n[k].terms.splice(i, 1);
        t.sign = -t.sign;
        barToTerms(n[other(k)]);   // 5 crossing into a/b gives a/b − 5, never (a − 5)/b
        n[other(k)].terms.push(t);
        return n;
    }
    function divide(e, facId) {
        const n = clone(e), k = n.L.terms.some(t => t.factors.some(f => f.id === facId)) ? 'L' : 'R';
        const t = n[k].terms.find(tt => tt.factors.some(f => f.id === facId));
        const [f] = t.factors.splice(t.factors.findIndex(x => x.id === facId), 1);
        const o = n[other(k)], put = (list, g) => (g.num && list.some(x => !x.num) ? list.unshift(g) : list.push(g));
        if (o.terms.some(hasDen)) o.terms.forEach((tt, i) => { tt.den = tt.den || []; put(tt.den, i === 0 ? f : fac(f.text)); });   // a/b − 3 over 2 → a/(2b) − 3/2
        else put(o.den, f);
        return n;
    }
    // (x + 3)/2 = 5 → x + 3 = 5 × 2: the bar's factors cross "=" and multiply every term of the other side
    function undivide(e) {
        const n = clone(e), fs = n.L.den;
        n.L.den = [];
        n.R.terms.forEach((t, i) => fs.forEach(f => { const g2 = i === 0 ? f : fac(f.text); if (g2.num && t.factors.some(x => !x.num)) t.factors.unshift(g2); else t.factors.push(g2); }));   // 3a, not a3
        return n;
    }
    // −x = … : both sides change sign
    function negate(e) {
        const n = clone(e);
        ['L', 'R'].forEach(k => n[k].terms.forEach(t => { t.sign = -t.sign; }));
        const R0 = n.R.terms, i = R0.findIndex(t => t.sign > 0);
        if (i > 0) R0.unshift(...R0.splice(i, 1));   // 5 − a/b, not −a/b + 5
        return n;
    }
    // numbers merge: a side without a bar becomes one number; with a bar, the top (a sum, or a product) and the bottom
    // (a product) each become one number
    function compute(e, k) {
        const n = clone(e), s = n[k];
        const one = (ts = s.terms) => {
            if (ts.some(t => t.factors.some(f => f.frac)) && ts.every(t => t.factors.length === 1)) {
                // 2 + 0.3̄: add exactly as fractions, then write the decimal again
                let N = 0, Dn = 1;
                ts.forEach(t => { const f = t.factors[0], [a, b] = f.frac || [Number(f.text), 1]; N = N * b + t.sign * a * Dn; Dn *= b; const g = gcd(N, Dn); N /= g; Dn /= g; });
                return [{ id: `t${++uid}`, sign: N < 0 ? -1 : 1, factors: [decFac(Math.abs(N), Dn)] }];
            }
            const v = ts.reduce((a, t) => a + t.sign * prod(t.factors), 0);
            return [{ id: `t${++uid}`, sign: v < 0 ? -1 : 1, factors: [fac(fmt(Math.abs(v)))] }];
        };
        if (!s.den.length && s.terms.some(hasDen)) {
            // whole numbers merge; the fraction beside them waits
            const w = s.terms.filter(t => !hasDen(t)), i0 = s.terms.indexOf(w[0]);
            s.terms = s.terms.filter(t => hasDen(t));
            s.terms.splice(i0, 0, one(w)[0]);
            return n;
        }
        if (!s.den.length) { s.terms = one(); return n; }
        if (s.terms.length > 1 || s.terms[0].factors.length > 1) s.terms = one();
        if (s.den.length > 1) s.den = [fac(fmt(prod(s.den)))];
        return n;
    }
    function split(e, k, facId, a, b) {
        const n = clone(e), s = n[k], where = s.den.some(f => f.id === facId) ? s.den : s.terms[0].factors;
        const i = where.findIndex(f => f.id === facId), A = fac(a), B = fac(b);
        where.splice(i, 1, A, B);
        return { state: n, a: A.id, b: B.id };
    }
    function cancel(e, k, top, bot) {
        const n = clone(e), s = n[k], t = s.terms[0];
        t.factors = t.factors.filter(f => f.id !== top);
        s.den = s.den.filter(f => f.id !== bot);
        if (!t.factors.length) t.factors = [fac(1)];
        if (t.factors.length > 1) t.factors = t.factors.filter(f => f.text !== '1');
        return n;
    }
    // the fraction a move works on: the whole side over its bar, or one term with its own bar
    function target(n, k, tid) {
        const s = n[k];
        if (!tid) return { t: s.terms[0], den: s.den, done(f) { s.terms = [{ id: `t${++uid}`, sign: s.terms[0].sign, factors: [f] }]; s.den = []; } };
        const t = s.terms.find(x => x.id === tid);
        return { t, den: t.den, done(f) { t.factors = [f]; delete t.den; t.mixed = false; } };
    }
    function scale(e, k, m, tid) {
        const n = clone(e), T = target(n, k, tid);
        T.t.factors[0].text = fmt(Number(T.t.factors[0].text) * m);
        T.den[0].text = fmt(Number(T.den[0].text) * m);
        return n;
    }
    // a fraction as a decimal that remembers its exact value (frac) and how many digits repeat (rec)
    function decFac(a, d) {
        const r = recurring(a, d), f = fac(`${r.int}${r.pre + r.rep ? '.' + r.pre + r.rep : ''}`);
        f.val = a / d; f.frac = [a, d];
        if (r.rep) f.rec = r.rep.length;
        return f;
    }
    function longDecimal(e, k, tid) {
        const n = clone(e), T = target(n, k, tid);
        T.done(decFac(Number(T.t.factors[0].text), Number(T.den[0].text)));
        return n;
    }
    function toDecimal(e, k, tid) {
        const n = clone(e), T = target(n, k, tid), a = Number(T.t.factors[0].text), d = Number(T.den[0].text), f = fac(fmt(a / d));
        if (Number.isInteger(a) && Number.isInteger(d)) f.frac = [a, d];
        T.done(f);
        return n;
    }
    // improper → mixed: the top breaks into copies of the bottom and the rest; then each piece gets its own bar
    function unpack(e, k, q, r, d) {
        const n = clone(e), s = n[k], ds = [];
        const piece = fs => ({ id: `t${++uid}`, sign: 1, factors: fs });
        const terms = [];
        if (q <= 4) for (let i = 0; i < q; i++) { const f = fac(d); ds.push(f.id); terms.push(piece([f])); }
        else { const f = fac(d); ds.push(f.id); terms.push(piece([fac(q), f])); }
        if (r) terms.push(piece([fac(r)]));
        s.terms = terms;
        return { state: n, ds };
    }
    function spread(e, k) {
        const n = clone(e), s = n[k];
        s.terms.forEach((t, i) => { t.den = i === 0 ? s.den : s.den.map(f => fac(f.text)); });
        s.den = [];
        return n;
    }
    function onesCancel(e, k) {
        const n = clone(e), pairs = [];
        n[k].terms.forEach(t => {
            if (!t.den || !t.den.length) return;
            const d = t.den[0], f = t.factors.slice().reverse().find(x => x.text === d.text);
            if (!f) return;
            pairs.push({ top: f.id, bot: d.id, term: t.id });
            t.factors = t.factors.filter(x => x !== f);
            if (!t.factors.length) t.factors = [fac(1)];
            delete t.den;
        });
        return { state: n, pairs };
    }
    function mix(e, k, tid) {
        const n = clone(e);
        n[k].terms.find(t => t.id === tid).mixed = true;
        return n;
    }
    const hasDen = t => !!(t.den && t.den.length);

    // simplify one side: merge numbers, show a cancel that is not allowed (a sum on top), split numbers so a shared
    // factor shows, cancel pairs, and for decimal questions scale the bottom up to a power of 10 and write the decimal
    function simplify(e, k, opts, push) {
        let s = e()[k];
        if (!s.den.length) {
            if ((s.terms.length > 1 || s.terms[0].factors.length > 1) && s.terms.every(t => allNum(t.factors)) && !s.terms.some(hasDen)) push({ kind: 'compute', side: k }, compute(e(), k));
            return;
        }
        if (opts.blocked !== false && s.terms.length > 1) {
            // a factor in one term of a sum matches one below: it may not cancel; show it trying
            for (const t of s.terms) {
                const d = s.den.find(dd => t.factors.some(x => x.text === dd.text || (x.num && dd.num && +dd.text > 1 && gcd(+x.text, +dd.text) > 1)));
                if (!d) continue;
                const f = t.factors.find(x => x.text === d.text) || t.factors.find(x => x.num && gcd(+x.text, +d.text) > 1);
                push({ kind: 'nocancel', side: k, id: f.id, bot: d.id, holder: s.terms.find(o => o.id !== t.id).id }, e());
                break;
            }
        }
        s = e()[k];
        if (s.terms.length > 1 && s.terms.every(t => allNum(t.factors))) push({ kind: 'compute', side: k }, compute(e(), k));
        const decimal = opts.strategy === 'decimal';
        s = e()[k];
        const places = f => (f.text.split('.')[1] || '').length;
        if (s.terms.length === 1 && s.den.length && allNum(s.terms[0].factors) && allNum(s.den) && s.terms[0].sign > 0
            && [...s.terms[0].factors, ...s.den].some(f => f.text.includes('.'))) {
            // a decimal fraction: merge the numbers, then multiply top and bottom by 10, 100, 1000 so both are whole numbers
            if (s.terms[0].factors.length > 1 || s.den.length > 1) push({ kind: 'compute', side: k }, compute(e(), k));
            s = e()[k];
            const dp = Math.max(places(s.terms[0].factors[0]), places(s.den[0]));
            if (dp) push({ kind: 'scale', side: k, by: 10 ** dp }, scale(e(), k, 10 ** dp));
        }
        for (let guard = 0; guard < 12; guard++) {
            s = e()[k];
            if (s.terms.length !== 1) break;
            const top = s.terms[0].factors;
            if (decimal && allNum(s.den) && isPow10(prod(s.den))) break;                                                   // tenths stay tenths
            if (decimal && allNum(s.den) && s.den.length === 1 && allNum(top) && POW10.some(p => p % prod(s.den) === 0)) break;   // scale instead
            let pair = null;
            for (const f of top) for (const d of s.den) {
                if (pair) break;
                if (!f.num && f.text === d.text) pair = { f, d, g: null };
                else if (f.num && d.num && !f.text.includes('.') && !d.text.includes('.')) { const g = gcd(+f.text, +d.text); if (g > 1) pair = { f, d, g }; }
            }
            if (!pair) break;
            let ft = pair.f.id, dt = pair.d.id;
            if (pair.g && +pair.f.text !== pair.g) { const r = split(e(), k, ft, +pair.f.text / pair.g, pair.g); push({ kind: 'split', side: k, id: ft, into: [r.a, r.b] }, r.state); ft = r.b; }
            if (pair.g && +pair.d.text !== pair.g) { const r = split(e(), k, dt, +pair.d.text / pair.g, pair.g); push({ kind: 'split', side: k, id: dt, into: [r.a, r.b] }, r.state); dt = r.b; }
            push({ kind: 'cancel', side: k, top: ft, bot: dt }, cancel(e(), k, ft, dt));
        }
        s = e()[k];
        if (s.terms.length === 1 && allNum(s.den) && ((s.terms[0].factors.length > 1 && allNum(s.terms[0].factors)) || s.den.length > 1)) push({ kind: 'compute', side: k }, compute(e(), k));
        s = e()[k];
        if (!s.den.length || s.terms.length !== 1 || !allNum(s.terms[0].factors) || !allNum(s.den)) return;
        if (s.terms[0].factors.length === 1 && s.den.length === 1) {
            const n0 = +s.terms[0].factors[0].text, d0 = +s.den[0].text;
            if ((decimal ? !isPow10(d0) : opts.mixed) && s.terms[0].sign > 0 && Number.isInteger(n0) && Number.isInteger(d0) && n0 > d0 && n0 % d0) { mixedPath(e, k, n0, d0, decimal, push); return; }
        }
        if (decimal) {
            const d = +s.den[0].text, p = POW10.find(q => q % d === 0), top = +s.terms[0].factors[0].text;
            if (p && p !== d) push({ kind: 'scale', side: k, by: p / d }, scale(e(), k, p / d));
            if (isPow10(+e()[k].den[0].text)) push({ kind: 'decimal', side: k }, toDecimal(e(), k));
            else if (Number.isInteger(top) && Number.isInteger(d)) {
                const r = recurring(top, d);
                if (r.pre.length + r.rep.length <= 8) push({ kind: 'longdiv', side: k, n: top, d, rep: r.rep, pre: r.pre }, longDecimal(e(), k));
            }
        }
    }

    // 7/3 → (3 + 3 + 1)/3 → 3/3 + 3/3 + 1/3 → 1 + 1 + 1/3 → 2 + 1/3 → 2⅓; for decimals the proper part 1/3 alone is
    // turned into a decimal (scaled, or divided out) and joins the whole number: 2.3̄
    function mixedPath(e, k, n0, d0, decimal, push) {
        const q = Math.floor(n0 / d0), r = n0 % d0, s = e()[k];
        const u = unpack(e(), k, q, r, d0);
        push({ kind: 'unpack', side: k, id: s.terms[0].factors[0].id, ds: u.ds }, u.state);
        push({ kind: 'spread', side: k, from: s.den[0].id }, spread(e(), k));
        const oc = onesCancel(e(), k);
        push({ kind: 'ones', side: k, pairs: oc.pairs }, oc.state);
        if (e()[k].terms.filter(t => !hasDen(t)).length > 1) push({ kind: 'compute', side: k }, compute(e(), k));
        const ft = e()[k].terms.find(hasDen);
        push({ kind: 'mixed', side: k, term: ft.id }, mix(e(), k, ft.id));
        if (!decimal) return;
        const p = POW10.find(x => x % d0 === 0);
        if (p) {
            if (p !== d0) push({ kind: 'scale', side: k, by: p / d0, term: ft.id }, scale(e(), k, p / d0, ft.id));
            push({ kind: 'decimal', side: k, term: ft.id }, toDecimal(e(), k, ft.id));
        } else {
            const rr = recurring(r, d0);
            if (rr.pre.length + rr.rep.length > 8) return;
            push({ kind: 'longdiv', side: k, term: ft.id, n: r, d: d0, rep: rr.rep, pre: rr.pre }, longDecimal(e(), k, ft.id));
        }
        push({ kind: 'compute', side: k }, compute(e(), k));
    }

    // equations: move the other terms across, then the factors that multiply the unknown, simplifying the other side
    // as soon as it can be. Expressions (no "="): simplify.
    function plan(text, opts = {}) {
        let e = parse(text);
        const v = opts.solve || 'x', states = [e], moves = [];
        const cur = () => e;
        const push = (mv, next) => { moves.push(mv); states.push(next); e = next; };
        if (!e.R) { simplify(cur, 'L', opts, push); return { text, solve: null, states, moves, expr: true }; }
        if (!sideHas(e.L, v) && sideHas(e.R, v)) push({ kind: 'swap' }, { L: clone(e.R), R: clone(e.L) });
        let tried = false;
        for (let guard = 0; guard < 20; guard++) {
            const L = e.L, others = L.terms.filter(t => !has(t, v)), mine = L.terms.find(t => has(t, v));
            if (!mine) throw new Error(`${v} is not in "${text}"`);
            const extra = mine.factors.filter(f => f.text !== v);
            if (opts.blocked && !tried && others.length && extra.length) {
                tried = true;
                push({ kind: 'blocked', id: extra[extra.length - 1].id, holder: others[0].id }, e);
                continue;
            }
            if (L.den.length && !sideHas({ terms: [], den: [] }, v)) {   // the bar under the unknown's side crosses first, as ×
                push({ kind: 'undivide', ids: L.den.map(f => f.id) }, undivide(e));
                const R0 = e.R;
                if (R0.terms.every(t => allNum(t.factors)) && allNum(R0.den) && !R0.terms.some(hasDen)) simplify(cur, 'R', Object.assign({}, opts, { blocked: false }), push);
                continue;
            }
            if (others.length) { const t = others[others.length - 1]; push({ kind: 'transpose', id: t.id }, transpose(e, t.id)); }
            else if (extra.length) { const f = extra[0]; push({ kind: 'divide', id: f.id }, divide(e, f.id)); }
            else if (mine.sign < 0) { push({ kind: 'negate' }, negate(e)); break; }
            else break;
            const R = e.R;
            if (R.terms.every(t => allNum(t.factors)) && allNum(R.den) && !R.terms.some(hasDen) && (R.terms.length > 1 || R.den.length)) simplify(cur, 'R', Object.assign({}, opts, { blocked: false }), push);
        }
        return { text, solve: v, states, moves };
    }
    function value(e, vars) {
        const val = f => (f.num ? fv(f) : vars[f.text]);
        const side = s => s.terms.reduce((a, t) => a + t.sign * t.factors.reduce((p, f) => p * val(f), 1) / (t.den || []).reduce((p, f) => p * val(f), 1), 0) / s.den.reduce((p, f) => p * val(f), 1);
        return [side(e.L), e.R ? side(e.R) : null];
    }

    /* ---------------------------------------------------------------- layout: every symbol gets a place */
    const wOf = (text, size) => String(text).replace('.', '').length * 0.52 * size + (String(text).includes('.') ? 0.26 * size : 0);
    const OPW = 0.66, GAP = 0.34, TIMES = 0.62;
    // a row of factors; a × sits between two numbers (12 × 3, never "123")
    function factorRow(fs, x, y, s, out, extra) {
        fs.forEach((f, j) => {
            if (j > 0 && f.num && fs[j - 1].num) { out.push(Object.assign({ id: `${f.id}:x`, text: '×', cx: x + TIMES * s / 2, y, size: s * 0.8, op: 1 }, extra, { kind: 'x' })); x += TIMES * s; }
            else if (j > 0) x += 0.04 * s;
            const w = wOf(f.text, s);
            out.push(Object.assign({ id: f.id, text: f.text, cx: x + w / 2, y, size: s, op: 1, kind: 'f', italic: !f.num }, f.rec ? { rec: f.rec } : {}, extra));
            x += w;
        });
        return x;
    }
    function layoutSide(side, x0, y0, s, key, out) {
        const fr = side.den.length > 0, ts = fr ? s * 0.86 : s, ty = fr ? y0 - 0.56 * s : y0;
        let x = x0;
        const row = [];
        side.terms.forEach((t, i) => {
            const shown = (i > 0 && !t.mixed) || t.sign < 0, sw = OPW * ts;
            if (i > 0) x += t.mixed ? 0.26 * ts : GAP * ts;
            row.push({ id: `${t.id}:s`, text: t.sign < 0 ? '−' : '+', cx: x + (shown ? sw / 2 : 0), y: ty, size: ts, op: shown ? 1 : 0, sign: t.sign, term: t.id, kind: 'sign' });
            if (shown) x += sw + GAP * ts;
            const tx0 = x;
            if (hasDen(t) && !fr) {
                // a fraction of its own: top and bottom centred on its bar
                const fs = s * 0.86, nrow = [], drow = [];
                const nw = factorRow(t.factors, 0, y0 - 0.56 * s, fs, nrow, { term: t.id });
                const dw = factorRow(t.den, 0, y0 + 0.98 * s, fs, drow, { term: t.id, kind: 'den' });
                const bw = Math.max(nw, dw) + 0.3 * s;
                nrow.forEach(it => { it.cx += x + (bw - nw) / 2; row.push(it); });
                drow.forEach(it => { it.cx += x + (bw - dw) / 2; row.push(it); });
                out.bars[t.id] = { x1: x, x2: x + bw, y: y0 - 0.3 * s };
                out.tiles.push({ id: t.id, side: key, x: x - 0.1 * s, y: y0 - 1.3 * s, w: bw + 0.2 * s, h: 2.5 * s });
                x += bw;
                return;
            }
            x = factorRow(t.factors, x, ty, ts, row, { term: t.id });
            out.tiles.push({ id: t.id, side: key, x: tx0 - 0.14 * ts, y: ty - 0.86 * ts, w: x - tx0 + 0.28 * ts, h: 1.12 * ts });
        });
        let width = x - x0;
        if (fr) {
            const drow = [], dw = factorRow(side.den, 0, y0 + 0.98 * s, ts, drow, { kind: 'den' });
            const bw = Math.max(width, dw) + 0.4 * s, shift = (bw - width) / 2, dshift = x0 + (bw - dw) / 2;
            row.forEach(it => { it.cx += shift; });
            out.tiles.filter(tl => tl.side === key).forEach(tl => { tl.x += shift; });
            drow.forEach(it => { it.cx += dshift; out.items[it.id] = it; });
            out.bars[key] = { x1: x0, x2: x0 + bw, y: y0 - 0.3 * s };
            width = bw;
        }
        row.forEach(it => { out.items[it.id] = it; });
        return width;
    }
    function layout(e, W, y0, s) {
        const out = { items: {}, tiles: [], bars: {} }, probe = { items: {}, tiles: [], bars: {} };
        const wl = layoutSide(e.L, 0, y0, s, 'L', probe);
        if (!e.R) { layoutSide(e.L, (W - wl) / 2, y0, s, 'L', out); out.eqX = W / 2; return out; }
        const wr = layoutSide(e.R, 0, y0, s, 'R', probe), we = OPW * s, g = 0.5 * s;
        const x0 = (W - (wl + g + we + g + wr)) / 2;
        layoutSide(e.L, x0, y0, s, 'L', out);
        out.eqX = x0 + wl + g + we / 2;
        out.items.eq = { id: 'eq', text: '=', cx: out.eqX, y: y0, size: s, op: 1, kind: 'eq' };
        layoutSide(e.R, x0 + wl + g + we + g, y0, s, 'R', out);
        return out;
    }

    /* ---------------------------------------------------------------- drawing one moment */
    const glyph = (it, o = {}) => {
        const op = o.op != null ? o.op : it.op;
        if (op <= 0.01) return '';
        const col = o.color || C.ink, sc = o.scale || 1;
        const x = o.x != null ? o.x : it.cx, y = o.y != null ? o.y : it.y, size = (o.size || it.size) * sc, t = o.text || it.text;
        let bar = '';
        const rec = o.rec != null ? o.rec : it.rec, bo = op * (o.barOp != null ? o.barOp : 1);
        if (rec && bo > 0.01) {
            // a bar over the last rec digits (digits are about 0.52 em wide)
            const xe = x + wOf(t, size) / 2, xs = xe - rec * 0.52 * size;
            bar = `<line x1="${n1(xs + 0.04 * size)}" y1="${n1(y - 0.8 * size)}" x2="${n1(lerp(xs + 0.04 * size, xe - 0.02 * size, o.barGrow != null ? o.barGrow : 1))}" y2="${n1(y - 0.8 * size)}" style="stroke:${col}" stroke-width="${n1(Math.max(1.6, size * 0.05))}" stroke-linecap="round"${bo < 1 ? ` opacity="${n1(bo * 100) / 100}"` : ''}/>`;
        }
        return `<text x="${n1(x)}" y="${n1(y)}" font-size="${n1(size)}" text-anchor="middle"${it.italic ? ' font-style="italic"' : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${col}"${op < 1 ? ` opacity="${n1(op * 100) / 100}"` : ''}>${esc(t)}</text>${bar}`;
    };
    const tileSvg = (t, o = {}) => `<rect x="${n1(t.x)}" y="${n1(t.y)}" width="${n1(t.w)}" height="${n1(t.h)}" rx="${n1(t.h * 0.22)}" style="fill:${o.fill || C.tile};stroke:${o.stroke || C.tileEdge}" stroke-width="${o.sw || 1}"${o.op != null && o.op < 1 ? ` opacity="${n1(Math.max(0, o.op) * 100) / 100}"` : ''}/>`;
    const barSvg = (b, col = C.ink, w = 2.4, op = 1) => (b && b.x2 - b.x1 > 0.5 && op > 0.01 ? `<line x1="${n1(b.x1)}" y1="${n1(b.y)}" x2="${n1(b.x2)}" y2="${n1(b.y)}" style="stroke:${col}" stroke-width="${w}" stroke-linecap="round"${op < 1 ? ` opacity="${n1(op * 100) / 100}"` : ''}/>` : '');
    const beam = (x, y) => `<g><line x1="${n1(x - 70)}" y1="${n1(y)}" x2="${n1(x + 70)}" y2="${n1(y)}" style="stroke:${C.ink}" stroke-width="3" stroke-linecap="round"/><path d="M${n1(x)},${n1(y)} l-9,15 h18 z" style="fill:${C.ink}"/></g>`;
    function staticState(e, W, y0, s, op) {
        const L = layout(e, W, y0, s);
        let g = '';
        Object.values(L.items).forEach(it => { g += glyph(it, { color: C.faint }); });
        Object.values(L.bars).forEach(b => { g += barSvg(b, C.faint, 1.6); });
        return `<g opacity="${op}">${g}</g>`;
    }
    const lerpTile = (t, tb, u, o) => tileSvg({ x: lerp(t.x, tb.x, u), y: lerp(t.y, tb.y, u), w: lerp(t.w, tb.w, u), h: lerp(t.h, tb.h, u) }, o);
    const lerpBar = (a, b, u) => (a && b ? { x1: lerp(a.x1, b.x1, u), x2: lerp(a.x2, b.x2, u), y: lerp(a.y, b.y, u) } : a || b);
    const allBars = (A, B, u) => Object.keys(Object.assign({}, A.bars, B.bars)).map(k => (A.bars[k] && B.bars[k] ? barSvg(lerpBar(A.bars[k], B.bars[k], u)) : A.bars[k] ? barSvg(A.bars[k], C.ink, 2.4, 1 - u) : barSvg(B.bars[k], C.ink, 2.4, u))).join('');
    // the common case: everything glides from where it was to where it will be
    function glideAll(A, B, u, skip = () => false) {
        let g = '';
        A.tiles.forEach(t => { const tb = B.tiles.find(x => x.id === t.id); if (tb && !skip(t.id)) g += lerpTile(t, tb, u); });
        Object.values(A.items).forEach(a => { const b = B.items[a.id]; if (b && !skip(a.id)) g += glyph(a, { x: lerp(a.cx, b.cx, u), y: lerp(a.y, b.y, u), size: lerp(a.size, b.size, u), op: lerp(a.op, b.op, u) }); });
        return g;
    }
    const bounce = u => { u = clamp(u, 0, 1); return 1 - Math.pow(1 - u, 3) * Math.cos(u * Math.PI * 1.5); };
    // a held factor: it tries to go towards (gx, gy), the band from the holder's tile stretches and pulls it back
    function heldBack(A, m, raw, gx, gy) {
        const a = A.items[m.id], holder = A.tiles.find(t => t.id === m.holder);
        const out = raw < 0.55 ? ease(raw / 0.55) : 1 - bounce((raw - 0.55) / 0.45);
        const tx = lerp(a.cx, gx, out), ty = lerp(a.y, gy, out);
        let g = '';
        A.tiles.forEach(t => { g += tileSvg(t, t.id === m.holder ? { stroke: C.band, sw: 1 + 2.4 * out } : {}); });
        Object.values(A.items).forEach(it => { if (it.id !== m.id) g += glyph(it); });
        Object.values(A.bars).forEach(b => { g += barSvg(b); });
        const hx = holder.x + holder.w / 2, hy = holder.y + holder.h / 2;
        if (out > 0.02) g += `<path d="M${n1(hx)},${n1(hy)} Q${n1((hx + tx) / 2)},${n1((hy + ty) / 2 + 26 * (1 - out))} ${n1(tx)},${n1(ty - a.size * 0.3)}" style="fill:none;stroke:${C.band}" stroke-width="${n1(6 - 3.5 * out)}" stroke-linecap="round" opacity="0.85"/>`;
        return g + glyph(a, { x: tx, y: ty, color: C.move, weight: 700 });
    }

    // the top, bottom and bar a move works on (the side's fraction, or one term's)
    function picked(st, m) {
        const s = st[m.side], t = m.term ? s.terms.find(x => x.id === m.term) : s.terms[0], den = m.term ? t.den : s.den;
        return { topId: t.factors[0].id, botId: den[0].id, bk: m.term || m.side };
    }
    function svg(P, progress, opts = {}) {
        const W = opts.width || 640, H = opts.height || 340, s = opts.size || 56, y0 = opts.y || 262, beamY = opts.beamY || 104;
        const n = P.moves.length, p = clamp(progress, 0, n);
        let i = Math.min(Math.floor(p), Math.max(0, n - 1)), u = p - i;
        if (n === 0) { i = 0; u = 0; }
        const m = n ? P.moves[i] : null, raw = clamp((u - 0.12) / 0.76, 0, 1), e = ease(raw);
        const A = layout(P.states[i], W, y0, s), B = layout(P.states[Math.min(i + 1, P.states.length - 1)], W, y0, s);
        let body = `<rect width="${W}" height="${H}" style="fill:${C.paper}"/>`;
        // the trail: the two steps before this one, small and faded at the top (a try that changed nothing is not repeated)
        const done = p >= n ? n : i + (raw >= 1 ? 1 : 0), trail = [];
        for (let k = done - 1; k >= 0 && trail.length < 2; k--) if (!(k > 0 && /blocked|nocancel/.test(P.moves[k - 1].kind))) trail.unshift(k);
        // fractions are taller: the trail spreads out, and the beam steps down to make room
        const tall = trail.length > 1 && trail.some(k => ['L', 'R'].some(sd => P.states[k][sd] && (P.states[k][sd].den.length || P.states[k][sd].terms.some(hasDen))));
        const gapT = tall ? 52 : 34, beamAt = tall && !opts.beamY ? beamY + 26 : beamY;
        trail.forEach((k, j) => { body += staticState(P.states[k], W, 30 + j * gapT + (trail.length === 1 ? 34 : 0), tall ? 20 : 24, j === trail.length - 1 ? 0.8 : 0.5); });
        if (!P.expr) body += beam(lerp(A.eqX, B.eqX, e), beamAt);
        if (!m || p >= n) return wrap(W, H, body + still(n ? B : A));

        const arcH = opts.arc || 76, arcY = v => -arcH * 4 * v * (1 - v);
        let g = '';
        if (m.kind === 'transpose') {
            const moving = id => A.items[id] && A.items[id].term === m.id;
            A.tiles.forEach(t => {
                const tb = B.tiles.find(x => x.id === t.id);
                if (!tb) return;
                if (t.id === m.id) g += tileSvg({ x: lerp(t.x, tb.x, e), y: lerp(t.y, tb.y, e) + arcY(e), w: lerp(t.w, tb.w, e), h: t.h }, { fill: '#FDE7B0', stroke: C.move, sw: 1.4 });
                else g += lerpTile(t, tb, e);
            });
            Object.values(A.items).forEach(a => {
                const b = B.items[a.id];
                if (!b) return;
                const x = lerp(a.cx, b.cx, e), y = lerp(a.y, b.y, e);
                if (!moving(a.id)) { g += glyph(a, { x, y, size: lerp(a.size, b.size, e), op: lerp(a.op, b.op, e) }); return; }
                const yy = y + arcY(e), crossed = (b.cx > a.cx) ? x > A.eqX : x < A.eqX;
                if (a.kind === 'sign') {
                    // the sign is always shown in flight, and turns into its partner exactly over "="
                    const flight = clamp(Math.min(raw, 1 - raw) * 8, 0, 1), op = Math.max(lerp(a.op, b.op, e), flight);
                    const near = 1 - clamp(Math.abs(x - A.eqX) / 40, 0, 1), sign = crossed ? -a.sign : a.sign;
                    g += glyph(a, { x, y: yy, op, text: crossed ? b.text : a.text, color: sign > 0 ? C.plus : C.minus, weight: 700, scale: 1 + 0.35 * near });
                } else g += glyph(a, { x, y: yy, color: a.kind === 'x' ? C.ink : C.move, weight: 700 });
            });
            g += allBars(A, B, e);
        } else if (m.kind === 'divide') {
            const a = A.items[m.id], b = B.items[m.id];
            g += glideAll(A, B, e, id => id === m.id);
            const x = lerp(a.cx, b.cx, e), y = lerp(a.y, b.y, e) + arcY(e) * 1.3, crossed = (b.cx > a.cx) ? x > A.eqX : x < A.eqX;
            // the × it was hiding, then ÷ once it crosses; the ÷ becomes the bar
            const show = clamp(raw * 6, 0, 1) * (crossed ? clamp((0.85 - raw) * 5, 0, 1) : 1), near = 1 - clamp(Math.abs(x - A.eqX) / 40, 0, 1);
            g += glyph({ text: crossed ? '÷' : '×', size: a.size * 0.7, op: 1, cx: 0, y: 0 }, { x: x - a.size * 0.62, y: y - a.size * 0.1, op: show, color: crossed ? C.div : C.times, weight: 700, scale: 1 + 0.4 * near });
            g += glyph(a, { x, y, size: lerp(a.size, b.size, e), color: crossed ? C.div : C.move, weight: 700 });
            const k = b.cx > a.cx ? 'R' : 'L', bar = B.bars[k];
            if (bar) {
                const old = A.bars[k], grow = old ? 1 : ease(clamp((raw - 0.5) / 0.38, 0, 1));
                g += barSvg(old ? lerpBar(old, bar, e) : { x1: bar.x1, x2: bar.x1 + (bar.x2 - bar.x1) * grow, y: bar.y }, C.div, 3);
            }
            if (A.bars[other(k)]) g += barSvg(lerpBar(A.bars[other(k)], B.bars[other(k)], e));
            Object.keys(B.bars).forEach(key => { if (key !== 'L' && key !== 'R') g += barSvg(A.bars[key] ? lerpBar(A.bars[key], B.bars[key], e) : B.bars[key]); });
            Object.values(B.items).forEach(b => { if (!A.items[b.id] && b.id !== m.id) g += glyph(b, { op: clamp((raw - 0.5) / 0.4, 0, 1), color: C.div, weight: 700 }); });
        } else if (m.kind === 'blocked') {
            g += heldBack(A, m, raw, A.eqX + 30, A.items[m.id].y - 88);
        } else if (m.kind === 'nocancel') {
            const d = A.items[m.bot];
            g += heldBack(A, m, raw, d.cx, d.y - d.size * 0.6);
            const lit = Math.sin(clamp(raw, 0, 1) * Math.PI);
            if (lit > 0.05) g += glyph(d, { color: C.band, weight: 700, op: lit });
        } else if (m.kind === 'swap') {
            const st = P.states[i], inL = id => st.L.terms.some(t => id === `${t.id}:s` || t.factors.some(f => id.startsWith(f.id))) || st.L.den.some(f => id.startsWith(f.id));
            A.tiles.forEach(t => { const tb = B.tiles.find(x => x.id === t.id); if (tb) g += tileSvg({ x: lerp(t.x, tb.x, e), y: lerp(t.y, tb.y, e) + (t.side === 'L' ? arcY(e) : -arcY(e) * 0.5), w: t.w, h: t.h }); });
            Object.values(A.items).forEach(a => {
                const b = B.items[a.id];
                if (!b) return;
                const dy = a.id === 'eq' ? 0 : inL(a.id) ? arcY(e) : -arcY(e) * 0.5;
                g += glyph(a, { x: lerp(a.cx, b.cx, e), y: lerp(a.y, b.y, e) + dy, op: lerp(a.op, b.op, e) });
            });
            ['L', 'R'].forEach(k => { if (A.bars[k]) { const b = B.bars[other(k)]; g += barSvg({ x1: lerp(A.bars[k].x1, b.x1, e), x2: lerp(A.bars[k].x2, b.x2, e), y: A.bars[k].y + (k === 'L' ? arcY(e) : -arcY(e) * 0.5) }); } });
        } else if (m.kind === 'split') {
            // the number cracks: it fades as its two factors grow out of it and spread apart; the shared one is coloured
            const a = A.items[m.id], [ia, ib] = m.into, late = ease(clamp((raw - 0.25) / 0.6, 0, 1));
            g += glideAll(A, B, late, id => id === m.id);
            g += allBars(A, B, late);
            g += glyph(a, { op: 1 - clamp(raw / 0.4, 0, 1), scale: 1 + 0.25 * clamp(raw / 0.4, 0, 1) });
            [ia, ib, `${ib}:x`].forEach(id => {
                const b = B.items[id];
                if (!b) return;
                g += glyph(b, { x: lerp(a.cx, b.cx, late), y: lerp(a.y, b.y, late), op: clamp((raw - 0.2) / 0.3, 0, 1), color: id === ib ? C.pair : C.ink, weight: id === ib ? 700 : null });
            });
        } else if (m.kind === 'unpack') {
            // the top cracks into copies of the bottom (coloured like it) and what is left
            const a = A.items[m.id], den = A.items[P.states[i][m.side].den[0].id], late = ease(clamp((raw - 0.2) / 0.6, 0, 1));
            A.tiles.forEach(t => { if (!B.tiles.some(x => x.id === t.id)) g += tileSvg(t, { op: 1 - late }); });
            B.tiles.forEach(t => { if (!A.tiles.some(x => x.id === t.id)) g += tileSvg(t, { op: late }); });
            g += glideAll(A, B, late, id => id === m.id);
            g += allBars(A, B, late);
            g += glyph(a, { op: 1 - clamp(raw / 0.35, 0, 1), scale: 1 + 0.2 * clamp(raw / 0.35, 0, 1) });
            const lit = clamp((raw - 0.3) / 0.3, 0, 1);
            if (lit > 0) g += glyph(den, { color: C.pair, weight: 700, op: lit });
            Object.values(B.items).forEach(b => {
                if (A.items[b.id]) return;
                const isD = m.ds.includes(b.id);
                g += glyph(b, { x: lerp(a.cx, b.cx, late), y: lerp(a.y, b.y, late), op: b.op * clamp((raw - 0.15) / 0.3, 0, 1), color: isD ? C.pair : C.ink, weight: isD ? 700 : null });
            });
        } else if (m.kind === 'spread') {
            // the bar splits under every piece, and copies of the bottom slide out to sit under each one
            const from = A.items[m.from];
            g += glideAll(A, B, e);
            Object.values(B.items).forEach(b => { if (!A.items[b.id]) g += glyph(b, { x: lerp(from.cx, b.cx, e), y: lerp(from.y, b.y, e), size: lerp(from.size, b.size, e), op: clamp(raw * 4, 0, 1), color: raw < 1 ? C.move : C.ink, weight: raw < 1 ? 700 : null }); });
            Object.keys(B.bars).forEach(key => { g += barSvg(lerpBar(A.bars[key] || A.bars[m.side], B.bars[key], e)); });
        } else if (m.kind === 'undivide') {
            g += glideAll(A, B, e, id => m.ids.includes(id));
            g += allBars(A, B, e);
            m.ids.forEach(fid => {
                const a = A.items[fid], b = B.items[fid];
                if (!a || !b) return;
                const x = lerp(a.cx, b.cx, e), y = lerp(a.y, b.y, e) + arcY(e) * 1.3, crossed = x > A.eqX, near = 1 - clamp(Math.abs(x - A.eqX) / 40, 0, 1);
                g += glyph({ text: crossed ? '×' : '÷', size: a.size * 0.7, op: 1, cx: 0, y: 0 }, { x: x - a.size * 0.62, y: y - a.size * 0.1, op: clamp(raw * 6, 0, 1) * (crossed ? clamp((0.85 - raw) * 5, 0, 1) : 1), color: crossed ? C.times : C.div, weight: 700, scale: 1 + 0.4 * near });
                g += glyph(a, { x, y, size: lerp(a.size, b.size, e), color: crossed ? C.times : C.move, weight: 700 });
            });
            Object.values(B.items).forEach(b => { if (!A.items[b.id] && !m.ids.includes(b.id)) g += glyph(b, { op: b.op * clamp((raw - 0.5) / 0.4, 0, 1), color: b.kind === 'x' ? C.ink : C.times, weight: 700 }); });
        } else if (m.kind === 'negate') {
            g += glideAll(A, B, e, id => /:s$/.test(id));
            g += allBars(A, B, e);
            Object.values(A.items).forEach(a => {
                if (a.kind !== 'sign') return;
                const b = B.items[a.id];
                if (!b) return;
                const flip = clamp((raw - 0.3) / 0.4, 0, 1), x = lerp(a.cx, b.cx, e), y = lerp(a.y, b.y, e);
                const visA = a.op > 0.5 || a.sign < 0, visB = b.op > 0.5 || b.sign < 0;
                if (visA) g += glyph(a, { x, y, op: 1 - flip, color: a.sign > 0 ? C.plus : C.minus, weight: 700 });
                if (visB) g += glyph(b, { x, y, op: flip, color: b.sign > 0 ? C.plus : C.minus, weight: 700, scale: 1 + 0.3 * Math.sin(flip * Math.PI) });
            });
        } else if (m.kind === 'mixed') {
            g += glideAll(A, B, e);
            g += allBars(A, B, e);
        } else if (m.kind === 'cancel' || m.kind === 'ones') {
            // the pair lights up in one colour, both glide towards the bar, a slash crosses each, and they fade; the
            // rest closes up after they have gone. "ones": every piece that is the bottom over itself, at once
            const k = m.side, prs = m.pairs || [{ top: m.top, bot: m.bot, term: k }], gone = [].concat(...prs.map(q => [q.top, q.bot])).filter(Boolean);
            const barOf = id => A.bars[(prs.find(q => q.top === id || q.bot === id) || {}).term];
            const close = ease(clamp((raw - 0.62) / 0.38, 0, 1)), meet = ease(clamp(raw / 0.6, 0, 1)), fade = clamp((raw - 0.42) / 0.25, 0, 1);
            A.tiles.forEach(t => { const tb = B.tiles.find(x => x.id === t.id); if (tb) g += lerpTile(t, tb, close); });
            Object.values(A.items).forEach(a => {
                if (gone.includes(a.id)) return;
                const b = B.items[a.id];
                if (b) g += glyph(a, { x: lerp(a.cx, b.cx, close), y: lerp(a.y, b.y, close), size: lerp(a.size, b.size, close), op: lerp(a.op, b.op, close) });
                else g += glyph(a, { op: a.op * (1 - fade) });   // a × that loses its neighbour fades with the pair
            });
            gone.forEach(id2 => {
                const a = A.items[id2], bar = barOf(id2), ty = bar ? lerp(a.y, a.kind === 'den' ? bar.y + a.size * 0.95 : bar.y - a.size * 0.25, meet * 0.5) : a.y;
                if (fade < 1) {
                    g += `<rect x="${n1(a.cx - a.size * 0.42)}" y="${n1(ty - a.size * 0.8)}" width="${n1(a.size * 0.84)}" height="${n1(a.size * 0.98)}" rx="8" style="fill:${C.pairBg}" opacity="${n1(meet * (1 - fade) * 100) / 100}"/>`;
                    g += glyph(a, { y: ty, color: C.pair, weight: 700, op: 1 - fade });
                }
                const sl = clamp((raw - 0.25) / 0.2, 0, 1);
                if (sl > 0 && fade < 1) g += `<line x1="${n1(a.cx - a.size * 0.32)}" y1="${n1(ty + a.size * 0.06)}" x2="${n1(a.cx - a.size * 0.32 + a.size * 0.64 * sl)}" y2="${n1(ty + a.size * 0.06 - a.size * 0.62 * sl)}" style="stroke:${C.pair}" stroke-width="3" stroke-linecap="round" opacity="${n1((1 - fade) * 100) / 100}"/>`;
            });
            Object.values(B.items).forEach(b => { if (!A.items[b.id]) g += glyph(b, { op: b.op * clamp((raw - 0.55) / 0.3, 0, 1), color: C.pair }); });
            g += allBars(A, B, close);
        } else if (m.kind === 'scale') {
            // the same × on top and bottom, then both numbers change; the new bottom (10, 100, 1000) glows
            const k = m.side, { topId, botId } = picked(P.states[i], m);
            const tag = clamp(raw / 0.25, 0, 1) * (1 - clamp((raw - 0.8) / 0.2, 0, 1)), swap = clamp((raw - 0.35) / 0.3, 0, 1);
            g += glideAll(A, B, ease(clamp((raw - 0.35) / 0.4, 0, 1)), id => id === topId || id === botId);
            [topId, botId].forEach(id => {
                const a = A.items[id], b = B.items[id], x = lerp(a.cx, b.cx, swap);
                g += glyph(a, { x, op: 1 - swap });
                g += glyph(b, { x, op: swap, color: id === botId ? C.dec : C.ink, weight: id === botId ? 700 : null, scale: 1 + 0.15 * Math.sin(swap * Math.PI) });
                g += glyph({ text: `×${m.by}`, size: a.size * 0.55, op: 1, cx: 0, y: 0 }, { x: Math.max(a.cx + wOf(a.text, a.size) / 2, b.cx + wOf(b.text, b.size) / 2) + b.size * 0.75, y: a.y - a.size * 0.15, op: tag, color: C.move, weight: 700 });
            });
            g += allBars(A, B, e);
        } else if (m.kind === 'decimal') {
            // over a power of ten: the bottom and the bar fold away and the top slides into its decimal form
            const k = m.side, { topId, botId, bk } = picked(P.states[i], m);
            const res = Object.values(B.items).find(b => !A.items[b.id] && b.kind === 'f');
            g += glideAll(A, B, e, id => id === topId || id === botId);
            const a = A.items[topId], d = A.items[botId];
            g += glyph(a, { x: lerp(a.cx, res.cx, e), y: lerp(a.y, res.y, e), size: lerp(a.size, res.size, e), op: 1 - clamp((raw - 0.45) / 0.3, 0, 1) });
            g += glyph(d, { y: lerp(d.y, A.bars[bk].y, e), op: 1 - clamp(raw / 0.5, 0, 1), color: C.dec, weight: 700 });
            g += barSvg(A.bars[bk], C.dec, 2.4, 1 - clamp(raw / 0.6, 0, 1));
            Object.keys(B.bars).forEach(key => { if (key !== bk) g += barSvg(lerpBar(A.bars[key], B.bars[key], e)); });
            g += glyph(res, { op: clamp((raw - 0.45) / 0.3, 0, 1), color: C.dec, weight: 700 });
        } else if (m.kind === 'longdiv') {
            // the fraction folds away into its decimal; the repeating digits run on as ghosts, then fold back under one bar
            const k = m.side, { topId, botId, bk } = picked(P.states[i], m);
            const res = Object.values(B.items).find(b => !A.items[b.id] && b.kind === 'f');
            g += glideAll(A, B, ease(clamp(raw / 0.4, 0, 1)), id => id === topId || id === botId);
            const a = A.items[topId], d = A.items[botId], fold = ease(clamp(raw / 0.4, 0, 1));
            g += glyph(a, { x: lerp(a.cx, res.cx, fold), y: lerp(a.y, res.y, fold), size: lerp(a.size, res.size, fold), op: 1 - clamp((raw - 0.1) / 0.2, 0, 1) });
            g += glyph(d, { y: lerp(d.y, A.bars[bk].y, fold), op: 1 - clamp(raw / 0.3, 0, 1), color: C.dec, weight: 700 });
            g += barSvg(A.bars[bk], C.dec, 2.4, 1 - clamp(raw / 0.4, 0, 1));
            const shown = clamp((raw - 0.3) / 0.15, 0, 1), barGrow = ease(clamp((raw - 0.7) / 0.25, 0, 1));
            g += glyph(res, { op: shown, color: C.dec, weight: 700, barGrow, barOp: barGrow > 0 ? 1 : 0 });
            if (m.rep) {
                // ghosts: the repeating block written out again twice, sliding back into the real digits as the bar draws
                const run = clamp((raw - 0.42) / 0.15, 0, 1) * (1 - clamp((raw - 0.72) / 0.22, 0, 1)), back = ease(clamp((raw - 0.68) / 0.27, 0, 1));
                const x0 = res.cx + wOf(res.text, res.size) / 2, cw = 0.52 * res.size, home = x0 - m.rep.length * cw;
                const reps = W - x0 > (2 * m.rep.length + 2) * cw + 30 ? 2 : 1;
                for (let r = 0; r < reps; r++) m.rep.split('').forEach((ch, j) => {
                    const gx = x0 + (r * m.rep.length + j + 0.5) * cw + 0.15 * res.size * (r + 1), hx = home + (j + 0.5) * cw;
                    g += glyph({ text: ch, size: res.size, op: 1, cx: 0, y: 0 }, { x: lerp(gx, hx, back), y: res.y, op: run * (r ? 0.35 : 0.6), color: C.dec, weight: 700 });
                });
                if (run > 0.05) g += glyph({ text: '…', size: res.size, op: 1, cx: 0, y: 0 }, { x: lerp(x0 + (reps * m.rep.length + 0.9) * cw + 0.15 * res.size * (reps + 1), home, back), y: res.y, op: run * 0.35, color: C.dec });
            }
        } else if (m.kind === 'compute') {
            const k = m.side, st = P.states[i][k];
            const inSide = it => (it.term && st.terms.some(t => t.id === it.term)) || st.den.some(f => it.id.startsWith(f.id));
            const gone = Object.values(A.items).filter(it => !B.items[it.id] && inSide(it)), res = Object.values(B.items).filter(it => !A.items[it.id]);
            A.tiles.forEach(t => { const tb = B.tiles.find(x => x.id === t.id); g += tb ? lerpTile(t, tb, e) : tileSvg(t, { op: 1 - clamp(raw / 0.5, 0, 1) }); });
            Object.values(A.items).forEach(it => {
                if (gone.includes(it)) {
                    const r = res.find(q => q.kind === (it.kind === 'den' ? 'den' : 'f')) || res[0];
                    g += glyph(it, { x: lerp(it.cx, r ? r.cx : it.cx, e), y: lerp(it.y, r ? r.y : it.y, e), op: it.op * (1 - clamp((raw - 0.3) / 0.4, 0, 1)) });
                } else { const bb = B.items[it.id] || it; g += glyph(it, { x: lerp(it.cx, bb.cx, e), y: lerp(it.y, bb.y, e), size: lerp(it.size, bb.size, e), op: lerp(it.op, bb.op, e) }); }
            });
            g += allBars(A, B, e);
            const newTile = B.tiles.find(t => !A.tiles.some(x => x.id === t.id));
            if (newTile) g += tileSvg(newTile, { op: clamp((raw - 0.45) / 0.4, 0, 1), fill: '#D9F2E2', stroke: C.done });
            res.forEach(r => { g += glyph(r, { op: r.op * clamp((raw - 0.45) / 0.4, 0, 1), color: C.done, weight: 700 }); });
        }
        return wrap(W, H, body + g);
    }
    function still(L) {
        let g = '';
        L.tiles.forEach(t => { g += tileSvg(t); });
        Object.values(L.items).forEach(it => { g += glyph(it); });
        Object.values(L.bars).forEach(b => { g += barSvg(b); });
        return g;
    }
    const wrap = (W, H, body) => `<svg viewBox="0 0 ${W} ${H}" class="eqm" role="img" aria-label="equation" font-family="${FONT}">${body}</svg>`;

    const api = { plan, svg, value, parse, layout, recurring, colors: C };
    root.QXEqMotion = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
