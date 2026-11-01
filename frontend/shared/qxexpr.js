/* QXExpr — plain-text maths in, typeset maths out.
 *
 * One small language for every solution line, any subject:
 *   (a+bc-c)/(cd-e)        any expression over any expression, drawn as a stacked fraction
 *   R = u^2 sin 2θ / g     powers, functions, greek (θ or theta), implicit products
 *   v_1, v_{max}, R₂        subscripts (unicode ₁₂ and ²³ are understood too)
 *   √(b^2 - 4ac), 30°, |A|, vec(F), cancel(g), frac(p, q), "m s^-2" (quoted text = units / words)
 *
 * Precedence, lowest first:  relations (= ≈ < ≤ → …)  ·  ratio :  ·  + − ±  ·  × * · / ÷ and a SPACED product
 *   ·  a TIGHT product (no space)  ·  unary −  ·  powers ^, postfix ° ! %.
 * So `a/bc` is a over bc, `1/2 mv^2` is ½·mv², `u^2 sin 2θ / g` is (u² sin 2θ) over g.
 * Brackets around a whole numerator or denominator are dropped once it is stacked.
 *
 * API (browser global QXExpr, or require() in Node):
 *   parse(text, opts)            -> AST (throws Error with the column on bad input)
 *   tex(astOrText, opts)         -> KaTeX source; opts.q = {key: colourIndex} links symbols to quantities
 *   frac(p, q, opts)             -> KaTeX source for p over q (p and q are any expressions)
 *   evaluate(astOrText, scope)   -> number (units count as SI factors, ° as radians)
 *   substitute(ast, values)      -> new AST with symbols replaced by tagged values
 *   markChanges(oldAst, newAst)  -> tags in newAst what changed since oldAst (and carries tags over)
 *   chain(lines, quantities)     -> rows ready to draw + check results (see bottom)
 */
(function (root, factory) {
    const api = factory();
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
    else root.QXExpr = api;
})(typeof self !== 'undefined' ? self : this, function () {
    'use strict';

    /* ------------------------------------------------------------------ vocabulary */
    const GREEK = {
        alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', epsilon: 'ε', varepsilon: 'ε', zeta: 'ζ', eta: 'η', theta: 'θ', iota: 'ι',
        kappa: 'κ', lambda: 'λ', mu: 'μ', nu: 'ν', xi: 'ξ', pi: 'π', rho: 'ρ', sigma: 'σ', tau: 'τ', upsilon: 'υ', phi: 'φ',
        varphi: 'φ', chi: 'χ', psi: 'ψ', omega: 'ω', Gamma: 'Γ', Delta: 'Δ', Theta: 'Θ', Lambda: 'Λ', Xi: 'Ξ', Pi: 'Π',
        Sigma: 'Σ', Phi: 'Φ', Psi: 'Ψ', Omega: 'Ω'
    };
    const GREEK_NAME = {};   // θ -> theta (first name wins, so φ -> phi)
    Object.keys(GREEK).forEach(k => { if (!GREEK_NAME[GREEK[k]]) GREEK_NAME[GREEK[k]] = k; });
    GREEK_NAME['µ'] = 'mu';
    const FN = { sin: '\\sin', cos: '\\cos', tan: '\\tan', cot: '\\cot', sec: '\\sec', csc: '\\csc', cosec: '\\operatorname{cosec}',
        arcsin: '\\arcsin', arccos: '\\arccos', arctan: '\\arctan', sinh: '\\sinh', cosh: '\\cosh', tanh: '\\tanh',
        log: '\\log', ln: '\\ln', lg: '\\lg', exp: '\\exp' };
    // names that act only when followed by "(": sqrt(x), frac(p, q), vec(F) ...
    const CALL = ['sqrt', 'cbrt', 'root', 'abs', 'frac', 'dfrac', 'div', 'over', 'vec', 'hat', 'bar', 'dot', 'ddot', 'cancel', 'box', 'max', 'min', 'text'];
    const RELS = { '=': '=', '≈': '\\approx', '≠': '\\neq', '<': '<', '>': '>', '≤': '\\le', '≥': '\\ge', '→': '\\to', '⇒': '\\Rightarrow', '∝': '\\propto', '≡': '\\equiv' };
    const REL_ALIAS = { '<=': '≤', '>=': '≥', '!=': '≠', '~=': '≈', '->': '→', '=>': '⇒' };
    const TEX_OPS = { times: '×', cdot: '·', div: '÷', pm: '±', mp: '∓', le: '≤', leq: '≤', ge: '≥', geq: '≥', ne: '≠', neq: '≠', approx: '≈',
        to: '→', rightarrow: '→', Rightarrow: '⇒', propto: '∝', equiv: '≡' };
    const SUPS = { '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁻': '-', '⁺': '+', 'ⁿ': 'n' };
    const SUBS = { '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9', '₊': '+', '₋': '-' };
    // SI factors for units written in quotes; unknown units count as 1 (the check then compares numbers only)
    const UNITS = {
        m: 1, cm: 1e-2, mm: 1e-3, km: 1e3, nm: 1e-9, um: 1e-6, 'µm': 1e-6, 'μm': 1e-6, 'Å': 1e-10,
        kg: 1, g: 1e-3, mg: 1e-6, s: 1, ms: 1e-3, min: 60, h: 3600, hr: 3600,
        L: 1e-3, l: 1e-3, mL: 1e-6, ml: 1e-6, dm: 0.1, cc: 1e-6,
        N: 1, J: 1, kJ: 1e3, W: 1, kW: 1e3, Pa: 1, kPa: 1e3, atm: 101325, bar: 1e5, Hz: 1, V: 1, A: 1, C: 1, K: 1, mol: 1, M: 1e3,
        rad: 1, eV: 1.602176634e-19, cal: 4.184, kcal: 4184
    };

    /* ------------------------------------------------------------------ tokens */
    function normalise(src) {
        let s = String(src);
        s = s.replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ⁿ]+/g, m => '^{' + [...m].map(c => SUPS[c]).join('') + '}');
        s = s.replace(/[₀₁₂₃₄₅₆₇₈₉₊₋]+/g, m => '_{' + [...m].map(c => SUBS[c]).join('') + '}');
        return s.replace(/[−–]/g, '-').replace(/⋅/g, '·').replace(/ /g, ' ');
    }

    function tokenize(src, opts) {
        const s = normalise(src), out = [], names = (opts.names || []).slice().sort((a, b) => b.length - a.length);
        let i = 0, sp = false;
        const push = (k, v, extra) => { out.push(Object.assign({ k, v, sp, at: i }, extra)); sp = false; };
        while (i < s.length) {
            const c = s[i];
            if (/\s/.test(c)) { sp = true; i++; continue; }
            // a subscript keeps its letters together: v_max, F_net, x_1
            if (c === '_' && /[A-Za-z0-9]/.test(s[i + 1] || '')) {
                push('op', '_'); i++;
                const m = /^(\d+|[A-Za-z]+\d*)/.exec(s.slice(i)); push('raw', m[0]); i += m[0].length; continue;
            }
            if (/\d|\./.test(c) && /\d/.test(c === '.' ? s[i + 1] || '' : c)) {
                const m = /^(\d+\.?\d*|\.\d+)/.exec(s.slice(i)); push('num', m[0]); i += m[0].length; continue;
            }
            if (/[A-Za-z]/.test(c)) {
                const run = /^[A-Za-z]+/.exec(s.slice(i))[0];
                let j = 0;
                while (j < run.length) {
                    const rest = run.slice(j), after = s[i + run.length] === '(' ;
                    let hit = names.find(n => rest.startsWith(n));
                    if (hit) { push('sym', hit, { word: true }); j += hit.length; i += hit.length; continue; }
                    hit = CALL.slice().sort((a, b) => b.length - a.length).find(n => rest === n && after);
                    if (hit) { push('call', hit); j += hit.length; i += hit.length; continue; }
                    hit = Object.keys(FN).sort((a, b) => b.length - a.length).find(n => rest.startsWith(n));
                    if (hit) { push('fn', hit); j += hit.length; i += hit.length; continue; }
                    hit = Object.keys(GREEK).sort((a, b) => b.length - a.length).find(n => rest.startsWith(n));
                    if (hit) { push('sym', GREEK[hit]); j += hit.length; i += hit.length; continue; }
                    if (rest === 'deg' && out.length && out[out.length - 1].k === 'num') { push('op', '°'); j += 3; i += 3; continue; }
                    push('sym', run[j]); j++; i++;
                }
                continue;
            }
            if (GREEK_NAME[c]) { push('sym', c === 'µ' ? 'μ' : c); i++; continue; }
            if (c === '∞') { push('sym', '∞'); i++; continue; }
            if (c === '"') {
                const j = s.indexOf('"', i + 1);
                if (j < 0) throw err('a quote " is not closed', src, i);
                push('str', s.slice(i + 1, j)); i = j + 1; continue;
            }
            if (c === '\\') {
                const m = /^\\([A-Za-z]+|[,;:!> ])/.exec(s.slice(i));
                if (!m) throw err('a backslash needs a name after it', src, i);
                i += m[0].length;
                const name = m[1];
                if (/^[,;:!> ]$/.test(name) || name === 'quad' || name === 'qquad' || name === 'left' || name === 'right' || name === 'displaystyle') continue;
                if (TEX_OPS[name]) { const v = TEX_OPS[name]; push(RELS[v] ? 'rel' : 'op', v); continue; }
                if (GREEK[name]) { push('sym', GREEK[name]); continue; }
                if (name === 'infty') { push('sym', '∞'); continue; }
                if (FN[name]) { push('fn', name); continue; }
                if (name === 'circ') { push('op', '°'); continue; }
                push('cmd', name); continue;
            }
            const two = s.slice(i, i + 2);
            if (REL_ALIAS[two]) { push('rel', REL_ALIAS[two]); i += 2; continue; }
            if (RELS[c]) { push('rel', c); i++; continue; }
            if ('+-±∓×*·/÷^_°!%\':,'.includes(c)) { push('op', c); i++; continue; }
            if ('()[]{}|'.includes(c)) { push(c, c); i++; continue; }
            if (c === '√' || c === '∛') { push('root', c); i++; continue; }
            throw err(`"${c}" is not understood`, src, i);
        }
        out.push({ k: 'end', v: '', sp, at: s.length });
        return out;
    }

    function err(msg, src, at) {
        const e = new Error(`${msg} (at column ${at + 1} of "${src}")`);
        e.column = at + 1;
        return e;
    }

    /* ------------------------------------------------------------------ parser */
    function parse(src, opts = {}) {
        const text = String(src == null ? '' : src);
        if (!text.trim()) throw new Error('empty expression');
        const T = tokenize(text, opts);
        let p = 0, bars = 0;
        const peek = () => T[p], next = () => T[p++];
        const isOp = (t, set) => t.k === 'op' && set.includes(t.v);
        const expect = k => { const t = next(); if (t.k !== k) throw err(`expected "${k}" but found "${t.v || 'the end'}"`, text, t.at); return t; };
        const startsAtom = t => ['num', 'sym', 'fn', 'call', 'str', 'root', 'cmd', '(', '[', '{'].includes(t.k) || (t.k === '|' && bars === 0);

        function relation() {
            const items = [ratio()], ops = [];
            while (peek().k === 'rel') { ops.push(next().v); items.push(ratio()); }
            return ops.length ? { t: 'rel', items, ops } : items[0];
        }
        function ratio() {
            const items = [sum()];
            while (isOp(peek(), ':')) { next(); items.push(sum()); }
            return items.length > 1 ? { t: 'ratio', items } : items[0];
        }
        function sum() {
            const terms = [];
            if (isOp(peek(), '+-±∓')) { const op = next().v; terms.push({ op, x: product() }); } else terms.push({ op: '', x: product() });
            while (isOp(peek(), '+-±∓')) { const op = next().v; terms.push({ op, x: product() }); }
            return terms.length === 1 && terms[0].op === '' ? terms[0].x : { t: 'add', terms };
        }
        // explicit × splits a product first, so 5/4 × 8/5 is (5/4) × (8/5);
        // inside each piece / and spaced products go left to right, so u^2 sin 2θ / g is (u^2 sin 2θ) / g
        function product() {
            const fs = [{ op: '', x: quotient() }];
            while (isOp(peek(), '×*')) { next(); fs.push({ op: '×', x: quotient() }); }
            return fs.length === 1 ? fs[0].x : { t: 'mul', fs };
        }
        function quotient() {
            let left = unary(), mul = null;
            for (;;) {
                const t = peek();
                if (isOp(t, '/÷')) { next(); const d = unary(); left = { t: 'frac', n: left, d, style: t.v === '/' ? 'stack' : 'div' }; mul = null; }
                else if (startsAtom(t) || isOp(t, '·')) {   // a dot product A·B stays together like a spaced product
                    const op = isOp(t, '·') ? (next(), '·') : 'sp';
                    if (!mul) { mul = { t: 'mul', fs: [{ op: '', x: left }] }; left = mul; }
                    mul.fs.push({ op, x: op === '·' ? unary() : run() });
                } else return left;
            }
        }
        function unary() {
            if (isOp(peek(), '+-±∓')) { const op = next().v; return { t: 'add', terms: [{ op, x: unary() }] }; }
            return run();
        }
        function run() {   // a tight product: 2ab, 2(a+b), mv^2
            const fs = [{ op: '', x: postfix() }];
            while (!peek().sp && startsAtom(peek())) fs.push({ op: 'imp', x: postfix() });
            return fs.length === 1 ? fs[0].x : { t: 'mul', fs };
        }
        function postfix() {
            let a = atom();
            for (;;) {
                const t = peek();
                if (t.sp) return a;
                if (isOp(t, '^')) { next(); a = { t: 'pow', b: a, e: exponent() }; }
                else if (isOp(t, '°')) { next(); a = { t: 'deg', x: a }; }
                else if (isOp(t, '!')) { next(); a = { t: 'fact', x: a }; }
                else if (isOp(t, '%')) { next(); a = { t: 'pct', x: a }; }
                else return a;
            }
        }
        function exponent() {
            const t = peek();
            if (t.k === '{') { next(); const x = relation(); expect('}'); return x; }
            if (t.k === '(') { next(); const x = relation(); expect(')'); return x; }   // x^(n+1) is written x^{n+1}
            if (isOp(t, '+-')) { next(); return { t: 'add', terms: [{ op: t.v, x: exponentAtom() }] }; }
            if (isOp(t, '°')) { next(); return { t: 'degmark' }; }
            return exponentAtom();
        }
        function exponentAtom() {
            const t = peek();
            if (t.k === 'num') { next(); return { t: 'num', v: t.v }; }
            if (t.k === 'end') throw err('^ needs a power after it', text, t.at);
            return atom();
        }
        function group(open, close) { expect(open); const x = relation(); expect(close); return x; }
        function argList() {
            expect('(');
            const args = [relation()];
            while (isOp(peek(), ',')) { next(); args.push(relation()); }
            expect(')');
            return args;
        }
        function symbol(base, word) {
            const node = { t: 'sym', base, word: !!word };
            if (isOp(peek(), '_') && !peek().sp) {
                next();
                const t = peek();
                if (t.k === 'raw') { next(); node.sub = t.v; }
                else if (t.k === '{') {
                    const start = T[p].at; next(); const x = relation(); const end = T[p].at; expect('}');
                    node.sub = normalise(text).slice(start + 1, end).trim(); node.subx = x;
                } else throw err('_ needs a subscript after it', text, t.at);
            }
            while (isOp(peek(), "'") && !peek().sp) { next(); node.prime = (node.prime || 0) + 1; }
            node.key = keyOf(node);
            return node;
        }
        function atom() {
            const t = next();
            switch (t.k) {
                case 'num': return { t: 'num', v: t.v };
                case 'sym': return symbol(t.v, t.word);
                case 'str': return { t: 'text', s: t.v };
                case '(': { const saved = bars; bars = 0; const x = relation(); bars = saved; expect(')'); return { t: 'paren', k: '(', x }; }
                case '[': { const x = relation(); expect(']'); return { t: 'paren', k: '[', x }; }
                case '{': { const x = relation(); expect('}'); return { t: 'grp', x }; }
                case '|': { bars++; const x = relation(); bars--; expect('|'); return { t: 'abs', x }; }
                case 'root': {
                    const n = t.v === '∛' ? { t: 'num', v: '3' } : null;
                    if (peek().k === '(') { next(); const x = relation(); expect(')'); return { t: 'sqrt', x, n }; }
                    return { t: 'sqrt', x: postfixNoPow(), n };
                }
                case 'fn': return fn(t.v);
                case 'call': return call(t.v);
                case 'cmd': return command(t);
                default: throw err(t.k === 'end' ? 'the expression stops too early' : `"${t.v}" cannot start a term here`, text, t.at);
            }
        }
        function postfixNoPow() { const a = atom(); return a; }
        function fn(name) {
            const node = { t: 'fn', name };
            for (;;) {
                if (isOp(peek(), '^') && !peek().sp) { next(); node.pow = exponent(); }
                else if (isOp(peek(), '_') && !peek().sp) {
                    next(); const t = peek();
                    if (t.k === 'raw') { next(); node.base = { t: /^\d/.test(t.v) ? 'num' : 'sym', v: t.v, base: t.v, key: t.v }; }
                    else if (t.k === '{') { next(); node.base = relation(); expect('}'); }
                    else throw err('_ needs a base after it', text, t.at);
                } else break;
            }
            if (peek().k === '(') { next(); node.arg = relation(); expect(')'); node.paren = true; }
            else if (startsAtom(peek())) node.arg = run();
            else throw err(`${name} needs something to act on`, text, peek().at);
            return node;
        }
        function call(name) {
            const args = argList(), one = () => { if (args.length !== 1) throw err(`${name}( ) takes one thing`, text, T[p - 1].at); return args[0]; };
            switch (name) {
                case 'sqrt': return { t: 'sqrt', x: one(), n: null };
                case 'cbrt': return { t: 'sqrt', x: one(), n: { t: 'num', v: '3' } };
                case 'root': if (args.length !== 2) throw err('root(n, x) takes two things', text, T[p - 1].at); return { t: 'sqrt', n: args[0], x: args[1] };
                case 'abs': return { t: 'abs', x: one() };
                case 'frac': case 'dfrac': case 'div': case 'over':
                    if (args.length !== 2) throw err(`${name}(p, q) takes two things`, text, T[p - 1].at);
                    return { t: 'frac', n: args[0], d: args[1], style: 'stack' };
                case 'vec': case 'hat': case 'bar': case 'dot': case 'ddot': return { t: 'acc', kind: name, x: one() };
                case 'cancel': return { t: 'cancel', x: one() };
                case 'box': return { t: 'box', x: one() };
                case 'text': { const a = one(); return a.t === 'text' ? a : { t: 'text', s: plain(a) }; }
                default: return { t: 'call', name, args };
            }
        }
        function command(t) {
            const name = t.v;
            const brace = () => group('{', '}');
            if (name === 'frac' || name === 'dfrac' || name === 'tfrac') { const n = brace(), d = brace(); return { t: 'frac', n, d, style: 'stack' }; }
            if (name === 'sqrt') {
                let n = null;
                if (peek().k === '[') { next(); n = relation(); expect(']'); }
                return { t: 'sqrt', x: brace(), n };
            }
            if (['vec', 'hat', 'bar', 'dot', 'ddot', 'overline'].includes(name)) return { t: 'acc', kind: name === 'overline' ? 'bar' : name, x: brace() };
            if (name === 'cancel') return { t: 'cancel', x: brace() };
            if (name === 'boxed') return { t: 'box', x: brace() };
            if (name === 'text' || name === 'mathrm' || name === 'textrm') {
                const start = peek().at; let d = 0, j = p;
                for (; j < T.length; j++) { if (T[j].k === '{') d++; else if (T[j].k === '}') { d--; if (!d) break; } }
                if (d) throw err('a { is not closed', text, start);
                const s = normalise(text).slice(start + 1, T[j].at); p = j + 1;
                return { t: 'text', s };
            }
            throw err(`\\${name} is not supported`, text, t.at);
        }

        let root;
        const t0 = peek();
        if (t0.k === 'rel') {   // a continued line: "= 2 × 50" (or the sign alone, for text such as "crosses $=$")
            next();
            root = peek().k === 'end' ? { t: 'cont', op: t0.v, x: null } : { t: 'cont', op: t0.v, x: relation() };
        } else root = relation();
        if (peek().k !== 'end') throw err(`"${peek().v}" is not expected here`, text, peek().at);
        return root;
    }

    function keyOf(node) {
        const base = GREEK_NAME[node.base] || node.base;
        return base + (node.sub != null ? '_' + node.sub.replace(/\s+/g, '') : '') + "'".repeat(node.prime || 0);
    }
    // "θ_2", "theta_2", "θ₂" all give the key theta_2
    function key(text) {
        const a = parse(text);
        if (a.t !== 'sym') throw new Error(`"${text}" is not a single symbol`);
        return a.key;
    }

    /* ------------------------------------------------------------------ helpers */
    const strip = n => { while (n && (n.t === 'q' || n.t === 'grp')) n = n.x; return n; };
    const unparen = n => { const s = strip(n); return s && s.t === 'paren' && s.k === '(' ? s.x : n; };
    function clone(n) { return n == null || typeof n !== 'object' ? n : Array.isArray(n) ? n.map(clone) : Object.fromEntries(Object.entries(n).map(([k, v]) => [k, clone(v)])); }
    function children(n) {
        switch (n.t) {
            case 'rel': case 'ratio': return n.items;
            case 'add': return n.terms.map(t => t.x);
            case 'mul': return n.fs.map(f => f.x);
            case 'frac': return [n.n, n.d];
            case 'pow': return [n.b, n.e];
            case 'fn': return [n.pow, n.base, n.arg].filter(Boolean);
            case 'sqrt': return [n.x, n.n].filter(Boolean);
            case 'call': return n.args;
            case 'cont': return n.x ? [n.x] : [];
            case 'paren': case 'grp': case 'abs': case 'deg': case 'fact': case 'pct': case 'acc': case 'cancel': case 'box': case 'q': return [n.x];
            default: return [];
        }
    }
    // the first and last atoms of a node, to decide if two neighbours need a × between them
    function edge(n, last) {
        n = strip(n);
        if (!n) return null;
        if (n.t === 'mul') return edge(n.fs[last ? n.fs.length - 1 : 0].x, last);
        if (n.t === 'pow' && !last) return edge(n.b, false);
        if ((n.t === 'deg' || n.t === 'fact' || n.t === 'pct') && !last) return edge(n.x, false);
        if (n.t === 'add' && !last && n.terms[0].op) return { t: 'sign' };
        return n;
    }
    const numberish = n => n && (n.t === 'num' || n.t === 'deg' || n.t === 'pct' || n.t === 'sign' || n.t === 'fact' || (n.t === 'pow' && strip(n.b).t === 'num'));

    /* ------------------------------------------------------------------ TeX */
    const TEX_GREEK = {};
    Object.keys(GREEK).forEach(k => { if (!TEX_GREEK[GREEK[k]]) TEX_GREEK[GREEK[k]] = '\\' + (k === 'varepsilon' ? 'varepsilon' : k); });
    TEX_GREEK['ε'] = '\\varepsilon'; TEX_GREEK['φ'] = '\\phi';

    function texText(s, script) {
        const t = s.trim();
        if (!t) return '';
        if (!/[\^_]/.test(t)) return `\\text{${t.replace(/[\\{}$&#%~]/g, c => '\\' + c)}}`;
        // a unit with powers: "m s^-2", "kg m^2/s"
        return '\\mathrm{' + t.replace(/\s+/g, '\\,').replace(/\^\{?(-?\d+)\}?/g, '^{$1}').replace(/_\{?([A-Za-z0-9]+)\}?/g, '_{$1}').replace(/·/g, '\\cdot ') + '}';
    }

    function symTeX(n, ctx) {
        let b = TEX_GREEK[n.base] || (n.base === '∞' ? '\\infty' : n.base);
        if (n.word && n.base.length > 1) b = `\\mathit{${n.base}}`;
        let s = b;
        if (n.sub != null) {
            let sub;
            if (n.subx) sub = tex1(n.subx, Object.assign({}, ctx, { script: true, tags: false }));
            else if (/^\d+$/.test(n.sub) || /^[A-Za-z]$/.test(n.sub)) sub = n.sub;
            else sub = `\\text{${n.sub}}`;
            s += `_{${sub}}`;
        }
        if (n.prime) s += "'".repeat(n.prime);
        return s;
    }

    function wrapParen(s, ctx) { return ctx.script ? `(${s})` : `\\left(${s}\\right)`; }

    function needsParenAsFactor(x, first) {
        const s = strip(x);
        if (!s) return false;
        if (s.t === 'add') return s.terms.length > 1 || !first;
        return s.t === 'rel' || s.t === 'ratio' || (s.t === 'frac' && s.style === 'div');
    }

    function tex1(n, ctx) {
        let s = texCore(n, ctx);
        if (ctx.tags === false) return s;
        if (n._k) s = `\\htmlClass{qx-k}{${s}}`;
        if (n._new) s = `\\htmlClass{qx-new}{${s}}`;
        if (n._from) s = `\\htmlClass{qx-morph}{\\htmlClass{qx-from}{${tex1(n._from, ctx)}}\\htmlClass{qx-to}{${s}}}`;
        if (n._gone) s = `\\htmlClass{qx-gone}{${s}}`;
        if (n._mvo) s = `\\htmlData{mvo=${n._mvo}}{${s}}`;
        if (n._mvi) s = `\\htmlData{mvi=${n._mvi}}{\\htmlClass{qx-moved${n._turn ? ' qx-turn' : ''}}{${s}}}`;
        return s;
    }

    function texCore(n, ctx) {
        const go = (c, extra) => tex1(c, extra ? Object.assign({}, ctx, extra) : ctx);
        switch (n.t) {
            case 'num': return n.v;
            case 'sym': {
                const s = symTeX(n, ctx), idx = ctx.q && ctx.tags !== false ? ctx.q[n.key] : undefined;
                return idx == null ? s : tagged(n.key, idx, s, false);
            }
            case 'q': {
                const inner = go(n.x), idx = ctx.q ? ctx.q[n.key] : undefined;
                return ctx.tags === false ? inner : tagged(n.key, idx == null ? 0 : idx, inner, n.val);
            }
            case 'text': return texText(n.s, ctx.script);
            case 'grp': return go(n.x);
            case 'cont': return n.x ? `${RELS[n.op]} ${go(n.x)}` : RELS[n.op];
            case 'rel': return n.items.map((x, i) => (i ? ` ${RELS[n.ops[i - 1]]} ` : '') + go(x)).join('');
            case 'ratio': return n.items.map(x => go(x)).join(' : ');
            case 'add': return n.terms.map((t, i) => {
                const s = strip(t.x);
                let body = go(t.x);
                if ((s.t === 'add' && (s.terms.length > 1 || i > 0 || t.op)) || s.t === 'rel' || s.t === 'ratio') body = wrapParen(body, ctx);
                const op = t.op === '±' ? '\\pm' : t.op === '∓' ? '\\mp' : t.op;
                if (ctx.tags !== false && (t._mvo || t._mvi)) {   // a term that crosses "=" travels with its sign
                    let g = `${i === 0 && !op ? '' : (op || '+') + '\\:'}${body}`;
                    if (t._mvo) g = `\\htmlData{mvo=${t._mvo}}{${g}}`;
                    if (t._mvi) g = `\\htmlData{mvi=${t._mvi}}{\\htmlClass{qx-moved${t._flip ? (op === '-' ? ' qx-neg' : ' qx-pos') : ''}}{${g}}}`;
                    return i === 0 ? g : `\\:${g}`;
                }
                return i === 0 ? (op === '-' ? '-' : op ? op + ' ' : '') + body : ` ${op || '+'} ${body}`;
            }).join('');
            case 'mul': {
                const isVal = x => x && x.t === 'q' && x.val;
                let s = '';
                n.fs.forEach((f, i) => {
                    let body = go(f.x);
                    if (needsParenAsFactor(f.x, i === 0)) body = wrapParen(body, ctx);
                    if (i > 0) {
                        const prev = n.fs[i - 1].x, a = edge(prev, true), b = edge(f.x, false);
                        if (f.op === '×') s += ' \\times ';
                        else if (f.op === '·') s += ' \\cdot ';
                        else if (numberish(a) && numberish(b) && !needsParenAsFactor(f.x, false)) s += ' \\times ';
                        // a value put in for a symbol is a number even when it ends in a unit or is a fraction: r θ -> 31.0 cm × π/6
                        else if ((isVal(prev) || numberish(a)) && (isVal(f.x) || numberish(b)) && (isVal(prev) || isVal(f.x))) s += ' \\times ';
                        else if (f.op === 'sp' && (strip(f.x).t === 'text' || strip(prev).t === 'frac' || strip(f.x).t === 'frac' || strip(prev).t === 'text')) s += '\\,';
                        else if (f.op === 'sp' && strip(prev).t === 'fn') s += '\\,';
                        else s += ' ';
                    }
                    s += body;
                });
                return s;
            }
            case 'frac': {
                if (n.style === 'div') return `${go(n.n)} \\div ${go(n.d)}`;
                if (ctx.script) {   // inside a power: a/b on one line
                    const side = c => { const u = strip(c), b = go(c); return u.t === 'add' || u.t === 'mul' || u.t === 'frac' ? `(${b})` : b; };
                    return `${side(unparen(n.n))}/${side(unparen(n.d))}`;
                }
                const inner = Object.assign({}, ctx, { depth: (ctx.depth || 0) + 1 });
                const top = tex1(unparen(n.n), inner), bot = tex1(unparen(n.d), inner);
                // a fraction made of fractions (p/q ÷ r/s): its own bar is the main one, much longer and thicker with more air,
                // and the fractions inside keep full-size numbers but thin short bars, so the eye sees which bar divides what
                if ((ctx.depth || 0) === 0 && (hasFrac(n.n) || hasFrac(n.d)))
                    return `\\genfrac{}{}{${FRAC.main}}{0}{${FRAC.pad}${top}${FRAC.pad}${FRAC.mainUnder}}{${FRAC.mainOver}${FRAC.pad}${bot}${FRAC.pad}}`;
                if ((ctx.depth || 0) > 0) return `\\genfrac{}{}{${FRAC.inner}}{0}{${top}${FRAC.under}}{${FRAC.over}${bot}}`;   // full-size numbers, a thin bar
                return `\\genfrac{}{}{${FRAC.bar}}{0}{${top}${FRAC.under}}{${FRAC.over}${bot}}`;
            }
            case 'pow': {
                const b = strip(n.b);
                if (strip(n.e).t === 'degmark') return `${go(n.b)}^{\\circ}`;
                let base = go(n.b);
                if (['add', 'mul', 'frac', 'fn', 'rel', 'sqrt', 'deg', 'pow', 'ratio', 'fact', 'pct'].includes(b.t) || (b.t === 'text')) base = wrapParen(base, ctx);
                else if (b.t === 'sym' && n.b.t !== 'q' && b.sub != null) base = `{${base}}`;
                const e = tex1(unparen(n.e), Object.assign({}, ctx, { script: true }));
                return `${base}^{${e}}`;
            }
            case 'deg': return `${go(n.x)}^{\\circ}`;
            case 'degmark': return '^{\\circ}';
            case 'fact': return `${go(n.x)}!`;
            case 'pct': return `${go(n.x)}\\%`;
            case 'paren': return n.k === '[' ? (ctx.script ? `[${go(n.x)}]` : `\\left[${go(n.x)}\\right]`) : wrapParen(go(n.x), ctx);
            case 'abs': return ctx.script ? `|${go(n.x)}|` : `\\left|${go(n.x)}\\right|`;
            case 'sqrt': return n.n ? `\\sqrt[${go(n.n, { script: true })}]{${go(n.x)}}` : `\\sqrt{${go(unparen(n.x))}}`;
            case 'fn': {
                let s = FN[n.name] || `\\operatorname{${n.name}}`;
                if (n.base) s += `_{${go(n.base, { script: true })}}`;
                if (n.pow) s += `^{${go(unparen(n.pow), { script: true })}}`;
                const a = strip(n.arg);
                let arg = go(n.arg);
                const busy = a.t === 'add' || a.t === 'rel' || a.t === 'ratio' || (a.t === 'frac' && a.style === 'div') ||
                    (a.t === 'mul' && a.fs.some((f, i) => i > 0 && (f.op === '×' || f.op === '·' || (numberish(edge(a.fs[i - 1].x, true)) && numberish(edge(f.x, false))))));
                if (n.paren || busy) return `${s}${wrapParen(arg, ctx)}`;
                return `${s} ${arg}`;
            }
            case 'call': return `\\operatorname{${n.name}}${wrapParen(n.args.map(a => go(a)).join(',\\ '), ctx)}`;
            case 'acc': return `\\${n.kind === 'bar' ? 'overline' : n.kind}{${go(n.x)}}`;
            case 'cancel': return ctx.tags === false ? `\\cancel{${go(n.x)}}` : `\\htmlClass{qx-cancel}{\\cancel{${go(n.x)}}}`;
            case 'box': return `\\boxed{${go(n.x)}}`;
            default: throw new Error('cannot draw a ' + n.t);
        }
    }

    // the look of a stacked fraction: bar thickness, and invisible struts that keep the numerator above and the
    // denominator below the bar by at least this much (KaTeX's own default is a 0.04em bar with tight spacing)
    const FRAC = { bar: '0.08em', under: '\\rule[-0.2em]{0pt}{0.2em}', over: '\\rule{0pt}{0.84em}',
        // a fraction of fractions: the main bar, the gap around it, how far it reaches past the inner fractions, and their bars
        main: '0.13em', mainUnder: '\\rule[-0.38em]{0pt}{0.38em}', mainOver: '\\rule{0pt}{1.3em}', pad: '\\mkern14mu', inner: '0.05em' };
    // is there a stacked fraction in it (not inside a power, where fractions are written a/b)?
    function hasFrac(n) {
        const s = strip(n);
        if (!s || typeof s !== 'object') return false;
        if (s.t === 'frac' && s.style === 'stack') return true;
        if (s.t === 'pow') return hasFrac(s.b);
        return children(s).some(hasFrac);
    }

    function tagged(key, idx, body, isValue) {
        const safe = String(key).replace(/[^A-Za-z0-9_']/g, '').replace(/'/g, 'p');
        return `\\htmlData{q=${safe}}{\\htmlClass{qx-q qx-c${idx}${isValue ? ' qx-val' : ''}}{${body}}}`;
    }

    // plain(): the same expression with no colours or marks, used to compare two pieces
    function plain(n) { return tex1(n, { tags: false, q: null }); }

    function tex(input, opts = {}) {
        const ast = typeof input === 'string' ? parse(input, opts) : input;
        return tex1(ast, { depth: opts.inline ? 1 : 0, q: opts.q || null, script: false });
    }
    function frac(p, q, opts = {}) {
        const n = typeof p === 'string' ? parse(p, opts) : p, d = typeof q === 'string' ? parse(q, opts) : q;
        return tex({ t: 'frac', n, d, style: 'stack' }, opts);
    }

    /* ------------------------------------------------------------------ numbers */
    function unitFactor(s) {
        // "m s^-2", "km/h", "mol L^-1", "g cm^-3"
        const parts = String(s).trim().split('/');
        let f = 1;
        parts.forEach((part, i) => {
            part.split(/[\s·*]+/).filter(Boolean).forEach(w => {
                const m = /^([A-Za-zµμÅ°]+)(?:\^\{?(-?\d+)\}?)?$/.exec(w);
                if (!m) return;
                const base = UNITS[m[1]];
                if (base == null) return;
                const e = m[2] ? +m[2] : 1;
                f *= Math.pow(base, i ? -e : e);
            });
        });
        return f;
    }
    const UNKNOWN = Symbol('unknown');
    function evaluate(input, scope = {}) {
        const n = typeof input === 'string' ? parse(input) : input;
        const v = ev(n, scope);
        return v;
    }
    function ev(n, S) {
        const go = x => ev(x, S);
        switch (n.t) {
            case 'num': return parseFloat(n.v);
            case 'sym': {
                if (Object.prototype.hasOwnProperty.call(S, n.key)) return S[n.key];
                if (n.base === 'π' && n.sub == null) return Math.PI;
                if (n.base === '∞') return Infinity;
                if (n.base === 'e' && n.sub == null && !('e' in S)) return Math.E;
                throw Object.assign(new Error(`no value for ${n.key}`), { unknown: n.key, code: UNKNOWN });
            }
            case 'q': case 'grp': case 'paren': case 'cancel': case 'box': case 'acc': return go(n.x);
            case 'text': return unitFactor(n.s);
            case 'cont': return go(n.x);
            case 'add': return n.terms.reduce((s, t) => {
                if (t.op === '±' || t.op === '∓') throw new Error('± has two values; the check skips it');
                return t.op === '-' ? s - go(t.x) : s + go(t.x);
            }, 0);
            case 'mul': return n.fs.reduce((s, f) => s * go(f.x), 1);
            case 'frac': return go(n.n) / go(n.d);
            case 'pow': return strip(n.e).t === 'degmark' ? go(n.b) * Math.PI / 180 : Math.pow(go(n.b), go(n.e));
            case 'deg': return go(n.x) * Math.PI / 180;
            case 'pct': return go(n.x) / 100;
            case 'fact': { let k = Math.round(go(n.x)), r = 1; while (k > 1) r *= k--; return r; }
            case 'abs': return Math.abs(go(n.x));
            case 'sqrt': return n.n ? Math.pow(go(n.x), 1 / go(n.n)) : Math.sqrt(go(n.x));
            case 'fn': {
                const a = go(n.arg), f = {
                    sin: Math.sin, cos: Math.cos, tan: Math.tan, cot: x => 1 / Math.tan(x), sec: x => 1 / Math.cos(x), csc: x => 1 / Math.sin(x),
                    cosec: x => 1 / Math.sin(x), arcsin: Math.asin, arccos: Math.acos, arctan: Math.atan, sinh: Math.sinh, cosh: Math.cosh,
                    tanh: Math.tanh, ln: Math.log, exp: Math.exp, lg: Math.log10,
                    log: x => n.base ? Math.log(x) / Math.log(go(n.base)) : Math.log10(x)
                }[n.name];
                const p = n.pow ? go(n.pow) : 1;
                if (p === -1 && ['sin', 'cos', 'tan'].includes(n.name)) return Math['a' + n.name](a);
                return Math.pow(f(a), p);
            }
            case 'call': {
                const xs = n.args.map(go);
                if (n.name === 'max') return Math.max(...xs);
                if (n.name === 'min') return Math.min(...xs);
                throw new Error(`no value for ${n.name}( )`);
            }
            case 'rel': case 'ratio': throw new Error('a relation has no single value');
            default: throw new Error('no value for a ' + n.t);
        }
    }

    /* ------------------------------------------------------------------ moves */
    // substitute(ast, {key: valueAstOrText}) -> a copy with each symbol swapped for its value, tagged with the quantity
    function substitute(ast, values) {
        const vals = {};
        Object.keys(values).forEach(k => { vals[k] = typeof values[k] === 'string' ? parse(values[k]) : values[k]; });
        const walk = n => {
            if (!n || typeof n !== 'object') return n;
            if (n.t === 'sym' && vals[n.key]) return { t: 'q', key: n.key, val: true, x: clone(vals[n.key]) };
            if (n.t === 'q') return n;
            const c = Object.assign({}, n);
            for (const k of Object.keys(c)) {
                if (k === 'subx') continue;
                const v = c[k];
                if (Array.isArray(v)) c[k] = v.map(e => (e && e.x && !e.t ? Object.assign({}, e, { x: walk(e.x) }) : walk(e)));
                else if (v && typeof v === 'object' && v.t) c[k] = walk(v);
            }
            return c;
        };
        return walk(clone(ast));
    }

    /* What changed between two lines, and how. Where the new line looks like the old one it keeps the old colours;
     * what is different is marked _new (amber). On top of that:
     *   compute   numbers that became one number: the old piece shrinks into the new one (_from)
     *   fraction  1/2 -> 2/4 first shows (1×2)/(2×2); 6/8 -> 3/4 first shows (3×2)/(4×2) with the 2s struck out
     *   add       a/c + b/c -> (a + b)/c: the numerators fly into one numerator (_mvo on the old piece, _mvi on the new)
     *   cancel    x -> cancel(x): the same piece, struck out
     *   move      (detectMoves, for a whole equation) a term crosses "=" and flips its sign; a factor of a whole side
     *             goes under the other side, or a divisor comes up as a factor */
    let MV = 0;
    const termsOf = n => { const s = strip(n); return s && s.t === 'add' ? s.terms : [{ op: '', x: n }]; };
    const factorsOf = n => { const s = strip(n); return s && s.t === 'mul' ? s.fs : [{ op: '', x: n }]; };
    const sgn = op => (op === '-' ? '-' : op === '±' || op === '∓' ? op : '+');
    const intOf = n => { const s = strip(unparen(n)); return s && s.t === 'num' && /^\d+$/.test(s.v) ? +s.v : null; };
    const num = v => ({ t: 'num', v: String(v) });
    // a copy without any marks (for a ghost of the old piece)
    function bare(n) {
        if (n == null || typeof n !== 'object') return n;
        if (Array.isArray(n)) return n.map(bare);
        const o = {};
        Object.keys(n).forEach(k => { if (k[0] !== '_') o[k] = bare(n[k]); });
        return o;
    }
    function numericOnly(n) {
        const s = strip(n);
        if (!s) return true;
        if (s.t === 'sym') return s.base === 'π';
        if (s.t === 'text' || s.t === 'fn' || s.t === 'rel' || s.t === 'call') return false;
        return children(s).every(numericOnly);
    }
    // longest common run of items with equal keys; returns the matched [i, j] pairs in order
    function align(A, B, key) {
        const n = A.length, m = B.length, L = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
        for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = key(A[i]) === key(B[j]) ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
        const same = [];
        let i = 0, j = 0;
        while (i < n && j < m) {
            if (key(A[i]) === key(B[j])) { same.push([i, j]); i++; j++; }
            else if (L[i + 1][j] >= L[i][j + 1]) i++; else j++;
        }
        return same;
    }
    // walk two lists: equal items, items that took each other's place, and items that are new
    function diffLists(A, B, key, onSame, onPair, onNew) {
        let i = 0, j = 0;
        align(A, B, key).concat([[A.length, B.length]]).forEach(([si, sj]) => {
            const oa = A.slice(i, si);
            B.slice(j, sj).forEach((b, k) => (k < oa.length ? onPair(oa[k], b) : onNew(b)));
            if (si < A.length) onSame(A[si], B[sj]);
            i = si + 1; j = sj + 1;
        });
    }
    const size = n => (n && typeof n === 'object' ? 1 + children(n).reduce((k, c) => k + size(c), 0) : 0);
    function morph(oldN, n, newN) {
        n._new = true;
        if (numericOnly(oldN) && numericOnly(n) && size(oldN) <= 30) n._from = bare(unparen(oldN));
        return newN;
    }
    // A ÷ (p/q) -> A × q/p: A stays, p/q travels up beside it and turns over
    function reciprocal(o, n) {
        if (o.t !== 'frac' || o.style !== 'stack' || n.t !== 'mul' || n.fs.length !== 2) return false;
        const D = strip(unparen(o.d)), R = strip(unparen(n.fs[1].x));
        if (D.t !== 'frac' || R.t !== 'frac' || plain(unparen(D.n)) !== plain(unparen(R.d)) || plain(unparen(D.d)) !== plain(unparen(R.n))) return false;
        if (plain(unparen(o.n)) !== plain(unparen(n.fs[0].x))) return false;
        copyTags(unparen(o.n), n.fs[0].x);
        const id = ++MV;
        D._mvo = id; R._mvi = id; R._turn = true;
        return true;
    }
    function equivFrac(o, n) {
        if (o.t !== 'frac' || n.t !== 'frac' || o.style !== 'stack' || n.style !== 'stack') return null;
        const a = intOf(o.n), b = intOf(o.d), c = intOf(n.n), d = intOf(n.d);
        if ([a, b, c, d].some(v => !v)) return null;
        const times = (x, k) => ({ t: 'mul', fs: [{ op: '', x: num(x) }, { op: '×', x: k }] });
        if (c % a === 0 && d % b === 0 && c / a === d / b && c / a > 1) {   // both sides multiplied by k
            const k = () => Object.assign(num(c / a), { _k: true });
            return { t: 'frac', style: 'stack', n: times(a, k()), d: times(b, k()) };
        }
        if (a % c === 0 && b % d === 0 && a / c === b / d && a / c > 1) {   // a common factor k cancelled
            const k = () => ({ t: 'cancel', x: num(a / c), _k: true });
            return { t: 'frac', style: 'stack', n: times(c, k()), d: times(d, k()) };
        }
        return null;
    }
    function fracAdd(o, n) {
        if (o.t !== 'add' || n.t !== 'frac' || n.style !== 'stack') return false;
        const fr = o.terms.map(t => ({ op: t.op, f: strip(unparen(t.x)) }));
        if (fr.length < 2 || fr.some(t => t.f.t !== 'frac' || t.f.style !== 'stack')) return false;
        const D = plain(unparen(fr[0].f.d));
        if (fr.some(t => plain(unparen(t.f.d)) !== D) || plain(unparen(n.d)) !== D) return false;
        const top = termsOf(unparen(n.n));
        if (top.length === fr.length && top.every((t, i) => plain(t.x) === plain(unparen(fr[i].f.n)) && sgn(t.op) === sgn(fr[i].op))) {
            fr.forEach((t, i) => { const id = ++MV; t.f.n._mvo = id; top[i]._mvi = id; copyTags(t.f.n, top[i].x); });
            const id = ++MV;
            fr[0].f.d._mvo = id; n.d._mvi = id;
            fr.slice(1).forEach(t => { t.f.d._gone = true; });
            return true;
        }
        // straight to the answer: show (a + b)/c first, then let it become the new fraction
        n._new = true;
        n._from = { t: 'frac', style: 'stack', n: { t: 'add', terms: fr.map(t => ({ op: t.op, x: bare(unparen(t.f.n)) })) }, d: bare(unparen(n.d)) };
        return true;
    }

    function markChanges(oldN, newN) {
        if (!oldN || !newN) return newN;
        if (plain(oldN) === plain(newN)) return copyTags(oldN, newN);
        const o = strip(oldN), n = newN.t === 'q' ? newN.x : newN;
        if (n._mvi) return newN;                                        // it flew in; the flight shows the change
        if (n.t === 'cancel' && plain(n.x) === plain(oldN)) { copyTags(oldN, n.x); return newN; }
        if (o.t === 'paren' && n.t === 'paren') { markChanges(o.x, n.x); return newN; }
        const ef = equivFrac(o, n);
        if (ef) { n._new = true; n._from = ef; return newN; }
        if (fracAdd(o, n)) return newN;
        if (reciprocal(o, n)) return newN;
        if (n.t === 'frac' && n.style === 'stack' && plain(unparen(n.n)) === plain(oldN)) {   // the old side became a numerator
            copyTags(oldN, unparen(n.n));
            if (!n.d._mvi) n.d._new = true;
            return newN;
        }
        if (o.t === 'add' || n.t === 'add') {
            const A = termsOf(o), B = termsOf(n);
            if (B.length === 1 && A.length > 1 && !A.some(t => plain(t.x) === plain(B[0].x))) return morph(oldN, n, newN);   // a sum became one thing
            diffLists(A, B, t => sgn(t.op) + plain(t.x), (a, b) => copyTags(a.x, b.x),
                (a, b) => { if (b._mvi) return; if (sgn(a.op) === sgn(b.op)) markChanges(a.x, b.x); else b.x._new = true; },
                b => { if (!b._mvi) b.x._new = true; });
            return newN;
        }
        if (o.t === 'mul' || n.t === 'mul') {
            const A = factorsOf(o), B = factorsOf(n);
            if (B.length === 1 && A.length > 1 && !A.some(f => plain(f.x) === plain(B[0].x))) return morph(oldN, n, newN);   // a product became one thing
            if (A.length === 1 && B.length > 1 && !B.some(f => plain(f.x) === plain(A[0].x))) return morph(oldN, n, newN);   // one thing became a product
            diffLists(A, B, f => plain(f.x), (a, b) => copyTags(a.x, b.x),
                (a, b) => { if (!b.x._mvi) markChanges(a.x, b.x); }, b => { if (!b.x._mvi) b.x._new = true; });
            return newN;
        }
        if (o.t === n.t && sameShape(o, n)) { pairs(o, n).forEach(([x, y]) => markChanges(x, y)); return newN; }
        return morph(oldN, n, newN);
    }

    // a whole equation rewritten: find the terms and factors that crossed "="
    function detectMoves(a, b) {
        if (a.t !== 'rel' || b.t !== 'rel' || a.items.length !== 2 || b.items.length !== 2) return;
        [[0, 1], [1, 0]].forEach(([from, to]) => {
            const keep = from, T0 = termsOf(a.items[from]), Tkeep = termsOf(b.items[keep]), T1 = termsOf(b.items[to]);
            if (T0.length > 1) T0.forEach(t => {
                const k = plain(t.x);
                if (Tkeep.some(u => plain(u.x) === k && sgn(u.op) === sgn(t.op))) return;
                const u = T1.find(v => !v._mvi && plain(v.x) === k && sgn(v.op) !== sgn(t.op));
                if (u) { const id = ++MV; t._mvo = id; u._mvi = id; u._flip = true; }
            });
            const S0 = strip(a.items[from]), S1 = strip(b.items[keep]), O1 = strip(b.items[to]);
            if (S0.t === 'mul' && O1.t === 'frac' && O1.style === 'stack') {   // 3x = 15 -> x = 15/3
                const f = S0.fs.find(g => plain(g.x) === plain(unparen(O1.d)) && !factorsOf(S1).some(h => plain(h.x) === plain(g.x)));
                if (f) { const id = ++MV; f.x._mvo = id; O1.d._mvi = id; }
            }
            if (S0.t === 'frac' && S0.style === 'stack' && O1.t === 'mul' && plain(S1) === plain(unparen(S0.n))) {   // x/3 = 4 -> x = 4 × 3
                const g = O1.fs.find(h => plain(h.x) === plain(unparen(S0.d)));
                if (g) { const id = ++MV; S0.d._mvo = id; g.x._mvi = id; }
            }
        });
    }

    function sameShape(a, b) {
        switch (a.t) {
            case 'add': return a.terms.length === b.terms.length && a.terms.every((t, i) => (t.op || '+') === (b.terms[i].op || '+'));
            case 'mul': return a.fs.length === b.fs.length;
            case 'rel': return a.items.length === b.items.length;
            case 'frac': return a.style === b.style;
            case 'fn': return a.name === b.name;
            default: return children(a).length === children(b).length && children(a).length > 0;
        }
    }
    function pairs(a, b) { const x = children(a), y = children(b); return x.map((c, i) => [c, y[i]]).filter(p => p[1]); }
    // newN looks like oldN: give it old's colour tags (a value that survives a step keeps its colour)
    function copyTags(oldN, newN) {
        if (oldN.t === 'q' && newN.t !== 'q') {
            const inner = Object.assign({}, newN);
            Object.keys(newN).forEach(k => delete newN[k]);
            Object.assign(newN, { t: 'q', key: oldN.key, val: oldN.val, x: inner });
            return newN;
        }
        const a = oldN.t === 'q' && newN.t === 'q' ? oldN.x : oldN, b = newN.t === 'q' ? newN.x : newN;
        if (a.t === b.t) pairs(a, b).forEach(([x, y]) => copyTags(x, y));
        return newN;
    }

    /* ------------------------------------------------------------------ chains */
    /* chain(lines, quantities, opts) turns the lines of one working block into rows.
     * lines: strings ("R_2/R_1 = sin 2θ_2 / sin 2θ_1", "= 1/(1/2)", or whole equations "3x + 7 = 22"), or objects
     *   {sub: true | ['theta_1', ...] | {V: '0.5 "L"'}, units: false}  put the values in (into the side the last row ended with)
     *   {p, q, lhs, op}                              p over q, written as a fraction
     *   {math: '...', note: 'short label'}           a line with a note
     * quantities: {key: {value: '15°', unit: 'm', find: true}} (keys like theta_1, R_2)
     * Each row: {lhs, op, rhs} as TeX, plus kind ('start' | 'sub' | 'step'), note, moves (true when something animates),
     * and check {ok, a, b}. The check: every side of every row must have the same value as the side before it
     * (≈ allows the rounding shown). Whole equations are checked once the unknown is found: each must hold for it.
     * A find quantity gets its value from the last row that has it alone on the left. */
    function chain(lines, quantities = {}, opts = {}) {
        const qIndex = opts.q || colourIndex(quantities);
        const scope = Object.assign({}, opts.scope || {});
        Object.keys(quantities).forEach(k => {
            const q = quantities[k];
            if (q.value == null || q.find) return;
            try { scope[k] = evaluate(valueAst(q)); } catch (e) { /* a value with no number, e.g. "same for both" */ }
        });
        const rows = [], problems = [], equations = [];
        let last = null, lastRel = null;   // the side the chain ended on, and the last whole equation
        let lastVal = null, lhsKey = null;
        // a value found here and used later keeps its unrounded form: the last value before the first ≈ of its chain
        let exactVal = null, rounded = false;
        const shown = {};
        const value = a => { try { return evaluate(a, scope); } catch (e) { return null; } };
        const checkAgainst = (row, rhsAst, op, msgLeft) => {
            const v = value(rhsAst);
            if (v != null && lastVal != null && isFinite(v) && isFinite(lastVal)) {
                const ok = close(lastVal, v, op, rhsAst);
                row.check = { ok, a: lastVal, b: v };
                if (!ok) problems.push(`"${plain(rhsAst)}" is ${fmt(v)} but ${msgLeft} ${fmt(lastVal)}`);
            }
            if (v != null) lastVal = v;
            if (op === '≈') rounded = true; else if (!rounded && v != null) exactVal = v;
        };
        const addRow = (lhsAst, op, rhsAst, kind, note) => {
            const row = { kind, note: note || '', opText: op, lhsAst, rhsAst, check: null };
            checkAgainst(row, rhsAst, op, 'the line before is');
            rows.push(row);
            last = rhsAst;
        };
        lines.forEach((line, li) => {
            let L = typeof line === 'string' ? { math: line } : Object.assign({}, line);
            if (L.p != null && L.q != null) {
                const f = { t: 'frac', n: parse(L.p, opts), d: parse(L.q, opts), style: 'stack' };
                L = { ast: L.lhs ? { t: 'rel', items: [parse(L.lhs, opts), f], ops: [L.op || '='] } : rows.length ? { t: 'cont', op: L.op || '=', x: f } : f, note: L.note };
            }
            if (L.sub) {
                if (!last) throw new Error('a {sub} line needs a line before it');
                // sub: true (every quantity with a value, found ones too), ['theta_1', ...], or {V: '0.5 "L"'} for a value written another way
                const given = L.sub && typeof L.sub === 'object' && !Array.isArray(L.sub) ? L.sub : null;
                const keys = given ? Object.keys(given).map(k => key(k)) : Array.isArray(L.sub) ? L.sub.map(k => key(k))
                    : Object.keys(quantities).filter(k => quantities[k].value != null && scope[k] != null);
                const vals = {};
                keys.forEach((k, i) => {
                    const q = quantities[k];
                    if (!q) throw new Error(`no quantity ${k}`);
                    vals[k] = given ? parse(String(given[Object.keys(given)[i]])) : valueAst(q, L.units === false);
                });
                if (given && !opts.trustValues) keys.forEach(k => {   // a value written another way must still be the same value
                    try { const v = evaluate(vals[k]); if (scope[k] != null && !close(scope[k], v, '=', vals[k])) problems.push(`${k} = ${plain(vals[k])} is ${fmt(v)}, not ${fmt(scope[k])}`); } catch (e) { /* no number */ }
                });
                if (lastRel && equations[equations.length - 1] === lastRel) equations.pop();   // its chain is checked line by line
                addRow(null, L.op || '=', substitute(last, vals), 'sub', L.note);
                lastRel = null;
                return;
            }
            const ast = L.ast || parse(L.math, opts);
            if (ast.t === 'cont') {
                if (!last) throw new Error(`line ${li + 1} starts with "${ast.op}" but there is nothing before it`);
                const nx = clone(ast.x);
                if (lastRel && equations[equations.length - 1] === lastRel) equations.pop();   // its chain is checked line by line
                markChanges(last, nx);
                addRow(null, ast.op, nx, 'step', L.note);
                lastRel = null;
                return;
            }
            if (ast.t === 'rel') {
                // a whole equation, or a fresh start: lhs op rhs (op rhs ...)
                if (lastRel && ast.items.length === 2) {
                    detectMoves(lastRel, ast);
                    markChanges(lastRel.items[0], ast.items[0]);
                    markChanges(lastRel.items[1], ast.items[1]);
                }
                const lhs = ast.items[0];
                lastVal = value(lhs); exactVal = null; rounded = false;
                if (lastVal == null && ast.items.length === 2) equations.push(ast);
                lhsKey = strip(lhs).t === 'sym' ? strip(lhs).key : null;
                const row = { kind: 'start', note: L.note || '', opText: ast.ops[0], lhsAst: lhs, rhsAst: ast.items[1], check: null };
                checkAgainst(row, ast.items[1], ast.ops[0], `"${plain(lhs)}" is`);
                rows.push(row);
                last = ast.items[1];
                lastRel = ast.items.length === 2 ? ast : null;
                for (let i = 2; i < ast.items.length; i++) addRow(null, ast.ops[i - 1], ast.items[i], 'step');
            } else {
                rows.push({ kind: 'start', note: L.note || '', opText: '', lhsAst: null, rhsAst: ast, check: null });
                last = ast; lastVal = value(ast); lastRel = null;
            }
        });
        // the unknown: a find quantity, or the letter an equation was solved for, takes the last value found for it
        if (lhsKey && lastVal != null && (quantities[lhsKey] ? quantities[lhsKey].find : equations.length > 0)) {
            scope[lhsKey] = exactVal != null ? exactVal : lastVal;   // later steps use the unrounded value
            shown[lhsKey] = lastVal;                                  // the answer is checked against the rounded one written
        }
        let verified = 0;
        equations.forEach(eq => {   // each equation in the working must be true for the answer
            const a = value(eq.items[0]), b = value(eq.items[1]);
            if (a != null && b != null) verified++;
            if (a != null && b != null && !close(a, b, eq.ops[0] === '≈' ? '≈' : '=', eq.items[1]) && !close(a, b, '≈', { t: 'x' }))
                problems.push(`"${plain(eq)}" is not true: the left is ${fmt(a)}, the right ${fmt(b)}`);
        });
        // draw last: a later line can still mark a piece of an earlier one (where a term flew from)
        const ctx = { q: qIndex, depth: 0 };
        const out = rows.map(r => {
            const lhs = r.lhsAst ? tex1(r.lhsAst, ctx) : '', rhs = tex1(r.rhsAst, ctx);
            return { kind: r.kind, note: r.note, op: RELS[r.opText] || r.opText, opText: r.opText, lhs, rhs, check: r.check,
                moves: /qx-morph|data-mv|qx-cancel/.test(lhs + rhs) };
        });
        return { rows: out, problems, scope, shown, value: lastVal, verified };
    }

    function valueAst(q, noUnit) {
        const v = String(q.value);
        return parse(q.unit && !noUnit ? `${v} "${q.unit}"` : v);
    }
    function colourIndex(quantities) {
        const out = {};
        let i = 0;
        Object.keys(quantities).forEach(k => { const c = quantities[k].colour; out[k] = c != null ? c : (i++ % 8); });
        return out;
    }
    function close(a, b, op, ast) {
        if (op === '≈') {
            // allow the rounding the shown number has: 0.866 allows ±0.0005 (times its unit)
            const s = strip(ast), num = s.t === 'num' ? s : s.t === 'mul' && strip(s.fs[0].x).t === 'num' ? strip(s.fs[0].x) : null;
            if (num) {
                const d = (num.v.split('.')[1] || '').length, unit = Math.abs(b / parseFloat(num.v)) || 1;
                return Math.abs(a - b) <= 0.5 * Math.pow(10, -d) * unit * 1.0001 + 1e-12;
            }
            return Math.abs(a - b) <= 0.01 * Math.max(Math.abs(a), Math.abs(b)) + 1e-12;
        }
        if (op === '=' || op === '⇒') return Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b));
        return true;   // < > → ∝ are not checked
    }
    const fmt = v => (Math.abs(v) >= 1e5 || (Math.abs(v) < 1e-3 && v !== 0) ? v.toExponential(4) : String(+v.toPrecision(6)));

    return { FRAC, parse, tex, frac, evaluate, substitute, markChanges, detectMoves, chain, key, plain, unitFactor, colourIndex, valueAst, clone, GREEK, FN };
});
