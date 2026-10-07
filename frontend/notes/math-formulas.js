/* Formula library for Class 6 → 12 numericals, on top of math-quantity.js.
   Most school formulas are one of three shapes, so they are declared by shape and code writes the rest
   (every rearrangement, the substitution template, the usual mix-ups and the slips that make wrong options):

     mono   lhs = k · Π aᵖ / Π bᵠ         F = ma, ρ = m/V, KE = ½mv², PV = nRT, SI = PRT/100, E = hν, F = Gm₁m₂/r²
     lin    lhs = Σ cᵢ xᵢ                  A = P + SI, profit = SP − CP, R = R₁ + R₂, KEmax = hν − φ
     recip  1/lhs = Σ cᵢ / xᵢ              1/f = 1/v − 1/u, 1/R = 1/R₁ + 1/R₂
     sum    lhsᵠ = Σ ± kᵢ·Πᵢ               R² = F₁² + F₂² + 2F₁F₂ cos θ, a = g sin θ − μ g cos θ, c² = a² + b²

   A factor may be a trig ratio of an angle: "sin(th)" is sin θ, "sin(2th)" is sin 2θ, "tan(th)" is tan θ (θ in degrees).
   A formula is solved for the angle too (θ = sin⁻¹(…)) when the angle sits in one trig factor; the usual slips are
   sin ↔ cos, forgetting the 2 in sin 2θ, and the wrong inverse. A mono may also have a squared left side (v² = rg tan θ).

   Every symbol has ONE meaning everywhere (SYMBOLS): ids are unique even when the printed letter is shared
   (h = height, hP = Planck's constant, both printed "h"). Constants (g, G, hP, c, NA, Rg, kC) carry a default value
   that a question may override ("take g = 10 m s⁻²").
   QXMath.qty.FORMULAS gets the new formulas; QXMath.qty.formulaSlips(F, find) gives a formula's slips. */
(function (root) {
    'use strict';
    const M = root.QXMath || (typeof require !== 'undefined' ? require('./math-core.js') : null);
    if (!M) throw new Error('load math-core.js first');
    if (!M.qty && typeof require !== 'undefined') require('./math-quantity.js');
    const Q = M.qty, R = Q.R, D = Q.D, DIM = Q.DIM;

    /* ---------- symbols: id → printed form, meaning, kind of quantity ---------- */
    const L = DIM.L, T = DIM.T, MASS = DIM.M, V = D(1, 0, -1), A = D(1, 0, -2), F = D(1, 1, -2), E = D(2, 1, -2), P = D(2, 1, -3), ANG = DIM.ang;
    const SYMBOLS = {
        // motion (math-quantity's motion formulas use u, v, a, s, t, d)
        u: ['u', 'initial velocity', V], v: ['v', 'final velocity', V], vs: ['v_s', 'speed', V], d: ['d', 'distance', L], vavg: ['\\bar{v}', 'average speed', V], a: ['a', 'acceleration', A], s: ['s', 'displacement', L], t: ['t', 'time', T],
        m: ['m', 'mass', MASS], m1: ['m_1', 'mass of the first body', MASS], m2: ['m_2', 'mass of the second body', MASS],
        F: ['F', 'force', F], p: ['p', 'momentum', D(1, 1, -1)], Wt: ['F_g', 'weight (force of gravity)', F], g: ['g', 'acceleration due to gravity', A],
        h: ['h', 'height', L], r: ['r', 'radius (or distance between the centres)', L], G: ['G', 'gravitational constant', D(3, -1, -2)],
        W: ['W', 'work done', E], Ek: ['E_k', 'kinetic energy', E], Ep: ['E_p', 'potential energy', E], Pw: ['P', 'power', P], En: ['E', 'energy', E],
        P: ['P', 'pressure', D(-1, 1, -2)], Ar: ['A', 'area', D(2)], Vol: ['V', 'volume', D(3)], rho: ['\\rho', 'density', D(-3, 1)],
        // electricity
        I: ['I', 'current', DIM.I], Vp: ['V', 'potential difference', D(2, 1, -3, -1)], Rs: ['R', 'resistance', D(2, 1, -3, -2)],
        R1: ['R_1', 'first resistance', D(2, 1, -3, -2)], R2: ['R_2', 'second resistance', D(2, 1, -3, -2)], Q: ['Q', 'charge', D(0, 0, 1, 1)],
        H: ['H', 'heat produced', E], q1: ['q_1', 'first charge', D(0, 0, 1, 1)], q2: ['q_2', 'second charge', D(0, 0, 1, 1)], kC: ['k', 'Coulomb constant', D(3, 1, -4, -2)],
        // light
        f: ['f', 'focal length', L], vi: ['v', 'image distance', L], uo: ['u', 'object distance', L], mag: ['m', 'magnification', DIM.none], Pl: ['P', 'power of the lens', D(-1)],
        // waves
        nu: ['\\nu', 'frequency', D(0, 0, -1)], lam: ['\\lambda', 'wavelength', L], vw: ['v', 'speed of the wave', V], Tp: ['T', 'time period', T],
        // heat
        Qh: ['Q', 'heat', E], cs: ['c', 'specific heat capacity', D(2, 0, -2, 0, -1)], dT: ['\\Delta T', 'change in temperature', DIM.K],
        // atoms and moles
        hP: ['h', "Planck's constant", D(2, 1, -1)], c: ['c', 'speed of light', V], nmol: ['n', 'amount of substance (moles)', DIM.N],
        Mm: ['M', 'molar mass', D(0, 1, 0, 0, 0, -1)], mass: ['m', 'mass of the substance', MASS], Np: ['N', 'number of particles', DIM.none],
        NA: ['N_A', 'Avogadro constant', D(0, 0, 0, 0, 0, -1)], Mc: ['c', 'molarity (molar concentration)', D(-3, 0, 0, 0, 0, 1)], Vs: ['V', 'volume of the solution', D(3)],
        Rg: ['R', 'gas constant', D(2, 1, -2, 0, -1, -1)], Tk: ['T', 'temperature (in kelvin)', DIM.K],
        // money (Class 7–8)
        Pr: ['P', 'principal', DIM.$], SI: ['SI', 'simple interest', DIM.$], rate: ['R', 'rate of interest (% per year)', D(0, 0, -1)], yrs: ['T', 'time (in years)', T],
        Amt: ['A', 'amount', DIM.$], CP: ['CP', 'cost price', DIM.$], SP: ['SP', 'selling price', DIM.$], profit: ['\\text{profit}', 'profit', DIM.$],
        pct: ['\\text{profit}\\%', 'profit per cent', DIM.none],
        // laws of motion
        J: ['J', 'impulse', D(1, 1, -1)], dp: ['\\Delta p', 'change in momentum', D(1, 1, -1)], mu: ['\\mu', 'coefficient of friction', DIM.none],
        Nr: ['N', 'normal reaction', F], fr: ['f', 'friction force', F], Fa: ['F_a', 'applied force', F],
        // atoms
        nq: ['n', 'principal quantum number', DIM.none], n1: ['n_1', 'lower orbit', DIM.none], n2: ['n_2', 'higher orbit', DIM.none], E1: ['E_1', 'energy of the first orbit of hydrogen', E], W0: ['\\phi_0', 'work function', E],
        // solutions
        molal: ['b', 'molality', D(0, -1, 0, 0, 0, 1)], msolv: ['W', 'mass of the solvent', MASS],
        // angles and components (trigonometry)
        th: ['\\theta', 'angle', ANG], ux: ['u_x', 'horizontal component of the velocity', V], uy: ['u_y', 'vertical component of the velocity', V],
        Hm: ['H', 'maximum height', L], Rng: ['R', 'horizontal range', L], Tf: ['T', 'time of flight', T], xh: ['x', 'horizontal distance', L],
        lng: ['l', 'length of the slanting side', L], F1: ['F_1', 'first force', F], F2: ['F_2', 'second force', F], Fres: ['F_R', 'resultant force', F],
        Fpar: ['F_{\\parallel}', 'component of the weight along the incline', F], Tn: ['T', 'tension in the string', F], aM: ['a_M', 'acceleration of the movable pulley (and the block on it)', A],
        vb: ['v_b', 'velocity of the boat (swimmer) in still water', V], vriv: ['v_r', 'velocity of the river', V], vR: ['v_R', 'resultant velocity', V],
        // Class 10 maths: a right triangle
        hyp: ['c', 'hypotenuse', L], la: ['a', 'one side (leg)', L], lb: ['b', 'other side (leg)', L]
    };
    const CONSTANTS = { g: '9.8 m/s^2', G: '6.67e-11 N m^2/kg^2', hP: '6.626e-34 J s', c: '3e8 m/s', NA: '6.022e23 /mol', Rg: '8.314 J/(mol K)', kC: '9e9 N m^2/C^2',
        E1: '-13.6 eV' };
    const symTex = s => (SYMBOLS[s] || [s])[0];
    const symName = s => (SYMBOLS[s] || [, s])[1];

    /* ---------- trig factors: "sin(th)" is sin θ, "sin(2th)" is sin 2θ, "tan(th)" is tan θ (θ in degrees) ---------- */
    const TRIG = /^(sin|cos|tan|cot)\((\d*)(\w+)\)$/;
    const trigOf = k => { const m = String(k).match(TRIG); return m ? { fn: m[1], n: +(m[2] || 1), sym: m[3] } : null; };
    const plainSym = k => (trigOf(k) || { sym: k }).sym;
    const OTHER = { sin: 'cos', cos: 'sin', tan: 'cot' };
    const trigKey = (fn, n, sym) => `${fn}(${n > 1 ? n : ''}${sym})`;
    const keyTex = k => { const t = trigOf(k); return t ? `\\${t.fn} ${t.n > 1 ? t.n : ''}${symTex(t.sym)}` : symTex(k); };
    // a factor's value: the symbol's value, or the trig ratio of the angle's value
    const factor = (k, vals) => { const t = trigOf(k); return t ? Q.trig(t.fn, R.mul(R.of(t.n), vals[t.sym])) : vals[k]; };
    // the same exps with one factor renamed (sin θ → cos θ)
    const rename = (exps, from, to) => Object.fromEntries(Object.entries(exps).map(([s, e]) => [s === from ? to : s, e]));
    // slips a trig factor invites: sin ↔ cos, sin 2θ read as sin θ
    function trigSlips(exps) {
        const out = [];
        Object.keys(exps).forEach(k => {
            const t = trigOf(k);
            if (!t) return;
            if (OTHER[t.fn]) out.push([`used $${keyTex(trigKey(OTHER[t.fn], t.n, t.sym))}$ instead of $${keyTex(k)}$`, trigKey(OTHER[t.fn], t.n, t.sym), k]);
            if (t.n > 1) out.push([`used $${keyTex(trigKey(t.fn, 1, t.sym))}$, not $${keyTex(k)}$`, trigKey(t.fn, 1, t.sym), k]);
        });
        return out;
    }

    /* ---------- monomials: lhs^q = k · Π s^e ---------- */
    const pow = (x, e) => { let out = R.of(1); for (let i = 0; i < Math.abs(e); i++) out = e > 0 ? R.mul(out, x) : R.div(out, x); return out; };
    const rootOf = (x, r) => r === 1 ? x : r === 2 ? R.sqrt(x) : { f: Math.cbrt(Q.val(x)) };
    const kParts = k => { const q = Q.num(k); return 'f' in q ? [q.f, 1] : [q.n, q.d]; };
    // a monomial {coef, exps, root} written out: TeX with printed symbols, or a template with {id} slots.
    // extra: stand-ins for a whole expression ({__psi: {tex, tpl}}), bracketed when they share a line with other factors
    function writeMono({ coef, exps, root }, mode, extra) {
        const [kn, kd] = kParts(coef);
        const sym = (s, e) => {
            const t = trigOf(s);
            if (t) {
                const arg = mode === 'tpl' ? (t.n > 1 ? `(${t.n} \\times {${t.sym}})` : `{${t.sym}}`) : `${t.n > 1 ? t.n : ''}${symTex(t.sym)}`;
                return `\\${t.fn}${e > 1 ? `^{${e}}` : ''} ${arg}`;
            }
            return mode === 'tpl' ? `{${s}}${e > 1 ? `^${e}` : ''}` : `${symTex(s)}${e > 1 ? `^${e}` : ''}`;
        };
        const sep = mode === 'tpl' ? ' \\times ' : ' ';
        const show = (list, lead) => [...lead, ...list.map(([s, e]) => {
            if (!(extra && extra[s])) return sym(s, e);
            const x = extra[s][mode];
            return list.length + lead.length > 1 || e > 1 ? `\\left(${x}\\right)${e > 1 ? `^${e}` : ''}` : x;
        })];
        const top = show(Object.entries(exps).filter(([, e]) => e > 0), Math.abs(kn) !== 1 ? [String(Math.abs(kn))] : []);
        const bot = show(Object.entries(exps).filter(([, e]) => e < 0).map(([s, e]) => [s, -e]), kd !== 1 ? [String(kd)] : []);
        const sign = kn < 0 ? '-' : '';
        let body = bot.length ? `\\dfrac{${top.join(sep) || '1'}}{${bot.join(sep)}}` : top.join(sep) || '1';
        body = sign + body;
        return root === 2 ? `\\sqrt{${body}}` : root === 3 ? `\\sqrt[3]{${body}}` : body;
    }
    const evalMono = ({ coef, exps, root }, vals) => rootOf(Object.entries(exps).reduce((acc, [s, e]) => R.mul(acc, pow(factor(s, vals), e)), Q.num(coef)), root);
    const inv = q => { const x = Q.num(q); return 'f' in x ? { f: 1 / x.f } : Q.rat(x.d, x.n); };
    const expsOf = spec => ({ ...spec.num, ...Object.fromEntries(Object.entries(spec.den || {}).map(([s, q]) => [s, -q])) });
    // x from lhs^q = k·Π s^e: x^p = lhs^q / (k·Π others), so coef 1/k, the others negated, root p (x below the line: flipped)
    function solveMono(spec, x) {
        const all = expsOf(spec), q = spec.q || 1;
        if (x === spec.lhs) return { coef: spec.k, exps: all, root: q };
        const p = all[x], exps = { [spec.lhs]: q };
        Object.entries(all).forEach(([s, e]) => { if (s !== x) exps[s] = -e; });
        if (p > 0) return { coef: inv(spec.k), exps, root: p };
        return { coef: spec.k, exps: Object.fromEntries(Object.entries(exps).map(([s, e]) => [s, -e])), root: -p };
    }
    // the angle inside the one trig factor k: θ = (1/n)·fn⁻¹(what the factor equals); m solves for that factor
    function solveAngle(m, k, x, extra, pre = v => v) {
        const t = trigOf(k), half = t.n > 1 ? `\\tfrac{1}{${t.n}}\\,` : '';
        const inv1 = mode => `\\${t.fn}^{-1}\\left(${writeMono(m, mode, extra)}\\right)`;
        return [`${symTex(x)} = ${half}${inv1('tex')}`, `${half}${inv1('tpl')}`, vals => R.div(Q.atrig(t.fn, evalMono(m, pre(vals))), R.of(t.n))];
    }
    // slips for an angle found through its trig factor: the factor's slips, the other inverse, the 2 of 2θ kept
    function angleSlips(m, k, x, base, pre = v => v) {
        const t = trigOf(k), through = f => vals => R.div(Q.atrig(t.fn, f(vals)), R.of(t.n));
        const out = base.map(([w, f, kind]) => [w, through(f), kind]);
        if (OTHER[t.fn]) out.push([`used $\\${OTHER[t.fn]}^{-1}$ instead of $\\${t.fn}^{-1}$`, vals => R.div(Q.atrig(OTHER[t.fn], evalMono(m, pre(vals))), R.of(t.n)), 'compute']);
        if (t.n > 1) out.push([`stopped at $${t.n}${symTex(x)}$ and did not divide by ${t.n}`, vals => Q.atrig(t.fn, evalMono(m, pre(vals))), 'compute']);
        return out;
    }
    function mono(id, spec) {
        spec.k = spec.k == null ? '1' : String(spec.k);
        const q = spec.q || 1, all = expsOf(spec), keys = Object.keys(all);
        const syms = [spec.lhs, ...new Set(keys.map(plainSym))];
        const rhs = solveMono(spec, spec.lhs);
        const lhsTex = `${symTex(spec.lhs)}${q > 1 ? `^${q}` : ''}`;
        const write = (m, mode) => writeMono({ ...m, root: 1 }, mode);
        const latex = `${lhsTex} = ${write(rhs, 'tex')}`;
        // the trig factor that holds an angle, when the angle is in exactly one
        const angleKey = x => { const ks = keys.filter(k => trigOf(k) && trigOf(k).sym === x); return ks.length === 1 && !keys.includes(x) ? ks[0] : null; };
        const solve = {};
        syms.forEach(x => {
            const k = angleKey(x);
            if (k) { solve[x] = solveAngle(solveMono(spec, k), k, x); return; }
            if (x !== spec.lhs && !keys.includes(x)) return;
            const m = solveMono(spec, x);
            solve[x] = [`${symTex(x)} = ${writeMono(m, 'tex')}`, writeMono(m, 'tpl'), vals => evalMono(m, vals)];
        });
        // the usual mix-ups: sin ↔ cos, upside down, the constant left out, a power lost
        const conf = [];
        trigSlips(rhs.exps).forEach(([, to, from]) => conf.push(`${lhsTex} = ${write({ ...rhs, exps: rename(rhs.exps, from, to) }, 'tex')}`));
        const flipped = { coef: inv(spec.k), exps: Object.fromEntries(Object.entries(rhs.exps).map(([s, e]) => [s, -e])), root: 1 };
        conf.push(`${lhsTex} = ${writeMono(flipped, 'tex')}`);
        if (Q.val(Q.num(spec.k)) !== 1) conf.push(`${lhsTex} = ${write({ ...rhs, coef: '1' }, 'tex')}`);
        const sq = Object.entries(rhs.exps).find(([, e]) => Math.abs(e) === 2);
        if (sq) conf.push(`${lhsTex} = ${write({ ...rhs, exps: { ...rhs.exps, [sq[0]]: sq[1] / 2 } }, 'tex')}`);
        else { const one = Object.keys(rhs.exps).find(s => rhs.exps[s] === 1 && !trigOf(s)); if (one) conf.push(`${lhsTex} = ${write({ ...rhs, exps: { ...rhs.exps, [one]: 2 } }, 'tex')}`); }
        const mixed = Object.keys(rhs.exps).find(s => rhs.exps[s] < 0);
        if (conf.length < 3 && mixed) conf.push(`${lhsTex} = ${write({ ...rhs, exps: { ...rhs.exps, [mixed]: -rhs.exps[mixed] } }, 'tex')}`);
        // slips: the same values through a slipped rearrangement
        const monoSlips = m => {
            const out = [];
            out.push([`turned the relation upside down`, vals => evalMono({ coef: inv(m.coef), exps: Object.fromEntries(Object.entries(m.exps).map(([s, e]) => [s, -e])), root: m.root }, vals), 'relation']);
            if (Q.val(Q.num(spec.k)) !== 1) out.push([`left out the ${writeMono({ coef: spec.k, exps: {}, root: 1 }, 'tex').replace(/^-/, '')} in $${latex}$`, vals => evalMono({ ...m, coef: '1' }, vals), 'relation']);
            if (m.root === 2) out.push(['forgot the square root at the end', vals => evalMono({ ...m, root: 1 }, vals), 'compute']);
            trigSlips(m.exps).forEach(([w, to, from]) => out.push([w, vals => evalMono({ ...m, exps: rename(m.exps, from, to) }, vals), 'relation']));
            Object.entries(m.exps).forEach(([s, e]) => {
                if (Math.abs(e) === 2) out.push([`forgot to square $${keyTex(s)}$`, vals => evalMono({ ...m, exps: { ...m.exps, [s]: e / 2 } }, vals), 'compute']);
                else if (e === -1 && Object.keys(m.exps).length > 1) out.push([`multiplied by $${keyTex(s)}$ instead of dividing`, vals => evalMono({ ...m, exps: { ...m.exps, [s]: 1 } }, vals), 'relation']);
            });
            return out;
        };
        const slips = x => {
            const k = angleKey(x);
            if (k) { const m = solveMono(spec, k); return angleSlips(m, k, x, monoSlips(m)); }
            return x === spec.lhs || keys.includes(x) ? monoSlips(solveMono(spec, x)) : [];
        };
        return register(id, spec, syms, latex, solve, [...new Set(conf)].filter(c => c !== latex).slice(0, 3), slips, `{${spec.lhs}}${q > 1 ? `^${q}` : ''} = ${write(rhs, 'tpl')}`);
    }

    /* ---------- linear sums: lhs = Σ c·x ---------- */
    const coefTex = (c, first) => c === 1 ? (first ? '' : ' + ') : c === -1 ? (first ? '-' : ' - ') : `${c < 0 ? (first ? '-' : ' - ') : first ? '' : ' + '}${Math.abs(c)}`;
    function lin(id, spec) {
        const terms = Object.entries(spec.terms), syms = [spec.lhs, ...terms.map(([s]) => s)];
        const sumTex = (list, slot) => list.map(([s, c], i) => `${coefTex(c, i === 0)}${slot(s)}`).join('');
        const latex = `${symTex(spec.lhs)} = ${sumTex(terms, symTex)}`;
        const solve = { [spec.lhs]: [latex, sumTex(terms, s => `{${s}}`), vals => terms.reduce((acc, [s, c]) => R.add(acc, R.mul(R.of(c), vals[s])), R.of(0))] };
        terms.forEach(([x, cx]) => {
            const others = terms.filter(([s]) => s !== x).map(([s, c]) => [s, -c]);
            const list = [[spec.lhs, 1], ...others];
            const div = cx === 1 ? (b => b) : cx === -1 ? (b => b) : (b => `\\dfrac{${b}}{${cx}}`);
            const flip = cx === -1 ? list.map(([s, c]) => [s, -c]) : list;
            solve[x] = [`${symTex(x)} = ${div(sumTex(flip, symTex))}`, div(sumTex(flip, s => `{${s}}`)),
                vals => R.div(list.reduce((acc, [s, c]) => R.add(acc, R.mul(R.of(c), vals[s])), R.of(0)), R.of(cx))];
        });
        const conf = [`${symTex(spec.lhs)} = ${sumTex(terms.map(([s, c], i) => [s, i === terms.length - 1 ? -c : c]), symTex)}`,
            `${symTex(spec.lhs)} = ${sumTex(terms.map(([s, c], i) => [s, i === 0 ? -c : c]), symTex)}`,
            `${symTex(spec.lhs)} = ${terms.map(([s]) => symTex(s)).join(' \\times ')}`];
        const slips = x => {
            const list = x === spec.lhs ? terms : [[spec.lhs, 1], ...terms.filter(([s]) => s !== x).map(([s, c]) => [s, -c])];
            const cx = x === spec.lhs ? 1 : spec.terms[x];
            return list.slice(1).map(([s, c]) => [`${c > 0 ? 'subtracted' : 'added'} $${symTex(s)}$ instead of ${c > 0 ? 'adding' : 'subtracting'} it`,
                vals => R.div(list.reduce((acc, [t, k]) => R.add(acc, R.mul(R.of(t === s ? -k : k), vals[t])), R.of(0)), R.of(cx)), 'relation']);
        };
        return register(id, spec, syms, latex, solve, [...new Set(conf)].filter(c => c !== latex), slips, `{${spec.lhs}} = ${sumTex(terms, s => `{${s}}`)}`);
    }

    /* ---------- reciprocal sums: 1/lhs = Σ c/x ---------- */
    function recip(id, spec) {
        const terms = Object.entries(spec.terms), syms = [spec.lhs, ...terms.map(([s]) => s)];
        const fr = (slot, s) => `\\dfrac{1}{${slot(s)}}`;
        const sumTex = (list, slot) => list.map(([s, c], i) => `${coefTex(c, i === 0)}${fr(slot, s)}`).join('');
        const latex = `\\dfrac{1}{${symTex(spec.lhs)}} = ${sumTex(terms, symTex)}`;
        const recipSum = (list, vals) => list.reduce((acc, [s, c]) => R.add(acc, R.mul(R.of(c), R.div(R.of(1), vals[s]))), R.of(0));
        const solve = { [spec.lhs]: [`${symTex(spec.lhs)} = \\dfrac{1}{${sumTex(terms, symTex)}}`, `\\dfrac{1}{${sumTex(terms, s => `{${s}}`)}}`, vals => R.div(R.of(1), recipSum(terms, vals))] };
        terms.forEach(([x, cx]) => {
            // positive terms first: 1/u = 1/v − 1/f reads better than −1/f + 1/v
            const list = [[spec.lhs, 1 / cx], ...terms.filter(([s]) => s !== x).map(([s, c]) => [s, -c / cx])].sort((p, q) => q[1] - p[1]);
            solve[x] = [`\\dfrac{1}{${symTex(x)}} = ${sumTex(list, symTex)}`, `\\dfrac{1}{${sumTex(list, s => `{${s}}`)}}`, vals => R.div(R.of(1), recipSum(list, vals))];
        });
        const conf = [`${symTex(spec.lhs)} = ${terms.map(([s, c], i) => `${coefTex(c, i === 0)}${symTex(s)}`).join('')}`,
            `\\dfrac{1}{${symTex(spec.lhs)}} = ${sumTex(terms.map(([s, c], i) => [s, i ? -c : c]), symTex)}`,
            `\\dfrac{1}{${symTex(spec.lhs)}} = \\dfrac{1}{${terms.map(([s, c], i) => `${coefTex(c, i === 0)}${symTex(s)}`).join('')}}`];
        const slips = x => {
            const list = x === spec.lhs ? terms : [[spec.lhs, 1 / spec.terms[x]], ...terms.filter(([s]) => s !== x).map(([s, c]) => [s, -c / spec.terms[x]])];
            return [['forgot to take the reciprocal at the end', vals => recipSum(list, vals), 'compute'],
                ...list.slice(1).map(([s, c]) => [`got the sign of $\\tfrac{1}{${symTex(s)}}$ wrong`, vals => R.div(R.of(1), recipSum(list.map(([t, k]) => [t, t === s ? -k : k]), vals)), 'relation'])];
        };
        return register(id, spec, syms, latex, solve, conf, slips, `\\dfrac{1}{{${spec.lhs}}} = ${sumTex(terms, s => `{${s}}`)}`);
    }

    /* ---------- sums of products: lhs^q = Σ ± k·Π s^e ---------- */
    // terms: [[+1 | -1, {k, num, den}], …]. A symbol in one term only is solved for: that term = ±(lhs^q − the others),
    // then the term is solved as a monomial (cos θ = (R² − F₁² − F₂²)/(2F₁F₂)). A symbol in two terms is not (quadratic).
    function sumSolver(terms, q, lhs) {
        const lhsT = { c: 1, coef: '1', exps: { [lhs]: q }, root: 1 };
        const sumTex = (list, mode) => list.map((t, i) => `${t.c < 0 ? (i ? ' - ' : '-') : i ? ' + ' : ''}${writeMono(t, mode)}`).join('');
        const evalSum = (list, vals) => list.reduce((acc, t) => R.add(acc, R.mul(R.of(t.c), evalMono(t, vals))), R.of(0));
        const out = {}, meta = {};
        out[lhs] = q === 1 ? [`${symTex(lhs)} = ${sumTex(terms, 'tex')}`, sumTex(terms, 'tpl'), vals => evalSum(terms, vals)]
            : [`${symTex(lhs)} = \\sqrt{${sumTex(terms, 'tex')}}`, `\\sqrt{${sumTex(terms, 'tpl')}}`, vals => R.sqrt(evalSum(terms, vals))];
        const inTerms = s => terms.map((t, j) => Object.keys(t.exps).some(k => plainSym(k) === s) ? j : -1).filter(j => j >= 0);
        const syms = [...new Set(terms.flatMap(t => Object.keys(t.exps).map(plainSym)))];
        syms.forEach(x => {
            const js = inTerms(x);
            if (js.length !== 1) return;
            const j = js[0], t = terms[j];
            // ψ = ±(lhs^q − the other terms), positive terms first
            const psi = [{ ...lhsT, c: t.c }, ...terms.filter((_, i) => i !== j).map(o => ({ ...o, c: -o.c * t.c }))].sort((a, b) => b.c - a.c);
            const extra = { __psi: { tex: sumTex(psi, 'tex'), tpl: sumTex(psi, 'tpl') } };
            const pre = vals => ({ ...vals, __psi: evalSum(psi, vals) });
            const one = { lhs: '__psi', k: t.coef, num: Object.fromEntries(Object.entries(t.exps).filter(([, e]) => e > 0)), den: Object.fromEntries(Object.entries(t.exps).filter(([, e]) => e < 0).map(([s, e]) => [s, -e])) };
            const ks = Object.keys(t.exps).filter(k => plainSym(k) === x);
            if (ks.length !== 1) return;
            const k = ks[0];
            if (trigOf(k)) { const m = solveMono(one, k); out[x] = solveAngle(m, k, x, extra, pre); meta[x] = { m, k, pre }; return; }
            const m = solveMono(one, x);
            out[x] = [`${symTex(x)} = ${writeMono(m, 'tex', extra)}`, writeMono(m, 'tpl', extra), vals => evalMono(m, pre(vals))];
            meta[x] = { m, pre };
        });
        return { out, sumTex, meta };
    }
    function sum(id, spec) {
        const q = spec.q || 1;
        const terms = spec.terms.map(([c, t]) => ({ c, coef: t.k == null ? '1' : String(t.k), exps: expsOf(t), root: 1 }));
        const syms = [spec.lhs, ...new Set(terms.flatMap(t => Object.keys(t.exps).map(plainSym)))];
        const { out: solve, sumTex, meta } = sumSolver(terms, q, spec.lhs);
        const lhsTex = `${symTex(spec.lhs)}${q > 1 ? `^${q}` : ''}`;
        const latex = `${lhsTex} = ${sumTex(terms, 'tex')}`;
        // variants a student slips into: a term with the wrong sign, sin ↔ cos, the square on the left forgotten
        const variants = [];
        terms.forEach((t, i) => { if (i || terms.length === 1) variants.push([`took $${writeMono(t, 'tex')}$ with the wrong sign`, terms.map((o, j) => j === i ? { ...o, c: -o.c } : o), q]); });
        terms.forEach((t, i) => trigSlips(t.exps).forEach(([w, to, from]) => variants.push([w, terms.map((o, j) => j === i ? { ...o, exps: rename(o.exps, from, to) } : o), q])));
        const conf = [...variants.filter(([w]) => w.startsWith('used')), ...variants.filter(([w]) => !w.startsWith('used'))].map(([, ts]) => `${lhsTex} = ${sumTex(ts, 'tex')}`);
        if (q > 1) conf.push(`${symTex(spec.lhs)} = ${sumTex(terms, 'tex')}`);
        const slips = x => {
            if (!solve[x]) return [];
            const list = variants.map(([w, ts, qq]) => { const s = sumSolver(ts, qq, spec.lhs).out[x]; return s ? [w, s[2], 'relation'] : null; }).filter(Boolean);
            if (x === spec.lhs && q === 2) list.push(['forgot the square root at the end', vals => solve[x][2](vals) && R.mul(solve[x][2](vals), solve[x][2](vals)), 'compute']);
            const own = meta[x];
            if (own && own.m.root === 2) list.push(['forgot the square root at the end', vals => evalMono({ ...own.m, root: 1 }, own.pre(vals)), 'compute']);
            return list;
        };
        return register(id, spec, syms, latex, solve, [...new Set(conf)].filter(c => c !== latex).slice(0, 3), slips, `{${spec.lhs}}${q > 1 ? `^${q}` : ''} = ${sumTex(terms, 'tpl')}`);
    }

    /* ---------- any formula written out: expr('id', {eq: "Tn = m*g - m*a"}) ---------- */
    // The equation is parsed into a tree (+ − × ÷ ^n, sqrt, abs, sin/cos/tan of an angle in degrees). A symbol that appears
    // once is made the subject by undoing the operations around it, outermost first; one that appears twice is not
    // (it would need factorising), like m in mg − T = ma. F.residual(vals) = left − right, for the two-equation solver.
    // Slips are the equation with one thing changed (a term's sign, sin ↔ cos, a square dropped), solved the same way.
    function parseExpr(src) {
        const toks = src.match(/\d+(?:\.\d+)?(?:\/\d+)?|[A-Za-z_]\w*|[-+*/^()]/g) || [];
        if (toks.join('') !== src.replace(/\s+/g, '')) throw new Error(`cannot read "${src}"`);
        let i = 0;
        const peek = () => toks[i], take = t => { if (t && toks[i] !== t) throw new Error(`"${src}": expected ${t} at ${toks[i]}`); return toks[i++]; };
        const sum = () => { let n = prod(); while (peek() === '+' || peek() === '-') { const op = take(); n = { t: op, a: n, b: prod() }; } return n; };
        const prod = () => { let n = unary(); while (peek() === '*' || peek() === '/') { const op = take(); n = { t: op, a: n, b: unary() }; } return n; };
        const unary = () => peek() === '-' ? (take(), { t: 'neg', a: unary() }) : power();
        const power = () => { const n = atom(); if (peek() !== '^') return n; take(); const neg = peek() === '-' ? take() : ''; return { t: '^', a: n, n: +(neg + take()) }; };
        const atom = () => {
            const t = take();
            if (t === '(') { const n = sum(); take(')'); return n; }
            if (/^\d/.test(t)) return { t: 'n', v: t };
            if (peek() === '(') { take('('); const a = sum(); take(')'); return { t: 'f', f: t, a }; }
            return { t: 's', s: t };
        };
        const n = sum();
        if (i !== toks.length) throw new Error(`"${src}": unexpected ${toks[i]}`);
        return n;
    }
    const symsIn = (n, out = []) => { if (n.t === 's') out.push(n.s); ['a', 'b'].forEach(k => n[k] && symsIn(n[k], out)); return out; };
    const has = (n, x) => symsIn(n).includes(x);
    const INV = { sin: 'asin', cos: 'acos', tan: 'atan' };
    // x = … from "node = target" (x is inside node exactly once)
    function invert(n, target, x) {
        switch (n.t) {
            case 's': return target;
            case 'neg': return invert(n.a, { t: 'neg', a: target }, x);
            case '+': return has(n.a, x) ? invert(n.a, { t: '-', a: target, b: n.b }, x) : invert(n.b, { t: '-', a: target, b: n.a }, x);
            case '-': return has(n.a, x) ? invert(n.a, { t: '+', a: target, b: n.b }, x) : invert(n.b, { t: '-', a: n.a, b: target }, x);
            case '*': return has(n.a, x) ? invert(n.a, { t: '/', a: target, b: n.b }, x) : invert(n.b, { t: '/', a: target, b: n.a }, x);
            case '/': return has(n.a, x) ? invert(n.a, { t: '*', a: target, b: n.b }, x) : invert(n.b, { t: '/', a: n.a, b: target }, x);
            case '^':
                if (n.n === 2) return invert(n.a, { t: 'f', f: 'sqrt', a: target }, x);
                if (n.n === -1) return invert(n.a, { t: '/', a: { t: 'n', v: '1' }, b: target }, x);
                if (n.n === -2) return invert(n.a, { t: 'f', f: 'sqrt', a: { t: '/', a: { t: 'n', v: '1' }, b: target } }, x);
                return null;
            case 'f':
                if (INV[n.f]) return invert(n.a, { t: 'f', f: INV[n.f], a: target }, x);
                if (n.f === 'sqrt') return invert(n.a, { t: '^', a: target, n: 2 }, x);
                return null;   // abs: two answers
            default: return null;
        }
    }
    function evalNode(n, v) {
        switch (n.t) {
            case 'n': return Q.num(n.v);
            case 's': if (!(n.s in v)) throw new Error(`no value for ${n.s}`); return v[n.s];
            case 'neg': return R.sub(R.of(0), evalNode(n.a, v));
            case '+': return R.add(evalNode(n.a, v), evalNode(n.b, v));
            case '-': return R.sub(evalNode(n.a, v), evalNode(n.b, v));
            case '*': return R.mul(evalNode(n.a, v), evalNode(n.b, v));
            case '/': return R.div(evalNode(n.a, v), evalNode(n.b, v));
            case '^': return pow(evalNode(n.a, v), n.n);
            case 'f': {
                const a = evalNode(n.a, v);
                if (n.f === 'sqrt') return R.sqrt(a);
                if (n.f === 'abs') return Q.val(a) < 0 ? R.sub(R.of(0), a) : a;
                if (INV[n.f] || n.f === 'cot') return Q.trig(n.f, a);
                if (n.f.startsWith('a')) return Q.atrig(n.f.slice(1), a);
                throw new Error(`unknown function ${n.f}`);
            }
        }
        throw new Error('bad expression');
    }
    // LaTeX (mode 'tex') or a substitution template with {id} slots (mode 'tpl')
    const PREC = { '+': 1, '-': 1, '*': 2, '/': 2, neg: 2.5, '^': 3 };
    const precOf = n => PREC[n.t] || 4;
    function texNode(n, mode) {
        const T = m => texNode(m, mode), wrap = (m, p) => precOf(m) < p ? `\\left(${T(m)}\\right)` : T(m);
        switch (n.t) {
            case 'n': { const q = Q.num(n.v); return 'f' in q || q.d === 1 ? n.v : `\\tfrac{${q.n}}{${q.d}}`; }
            case 's': return mode === 'tpl' ? `{${n.s}}` : symTex(n.s);
            case 'neg': return `-${wrap(n.a, 2.5)}`;
            case '+': return `${T(n.a)} + ${wrap(n.b, 1)}`;
            case '-': return `${T(n.a)} - ${wrap(n.b, 2)}`;
            case '*': {
                const b = wrap(n.b, 2);
                return `${wrap(n.a, 2)}${mode === 'tpl' || /^[\d\\-]/.test(b) && !/^\\(sin|cos|tan|sqrt|left|dfrac|tfrac)/.test(b) ? ' \\times ' : '\\,'}${b}`;
            }
            case '/': return `\\dfrac{${T(n.a)}}{${T(n.b)}}`;
            case '^': {
                if (n.a.t === 'f' && INV[n.a.f]) return `\\${n.a.f}^{${n.n}} ${argTex(n.a.a, mode)}`;
                const e = n.n === 2 ? '^2' : `^{${n.n}}`;
                return n.a.t === 's' ? `${T(n.a)}${e}` : `\\left(${T(n.a)}\\right)${e}`;
            }
            case 'f':
                if (n.f === 'sqrt') return `\\sqrt{${T(n.a)}}`;
                if (n.f === 'abs') return `\\left|${T(n.a)}\\right|`;
                if (INV[n.f] || n.f === 'cot') return `\\${n.f} ${argTex(n.a, mode)}`;
                if (n.f.startsWith('a')) return `\\${n.f.slice(1)}^{-1}\\left(${T(n.a)}\\right)`;
        }
        return '?';
    }
    // sin θ, sin 2θ (tex); sin {th}, sin(2 × {th}) (template, as in the other shapes)
    const argTex = (a, mode) => a.t === 's' ? texNode(a, mode)
        : mode !== 'tpl' && a.t === '*' && a.a.t === 'n' && a.b.t === 's' ? `${a.a.v}${symTex(a.b.s)}` : `\\left(${texNode(a, mode)}\\right)`;
    // every one-change variant of an equation tree: [what changed, new tree]
    function variants(root) {
        const out = [];
        const walk = (n, rebuild) => {
            if (n.t === '+' || n.t === '-') out.push([`took $${texNode(n.b, 'tex')}$ with the wrong sign`, rebuild({ ...n, t: n.t === '+' ? '-' : '+' })]);
            if (n.t === 'f' && OTHER[n.f] && OTHER[n.f] !== 'cot') out.push([`used $\\${OTHER[n.f]}$ instead of $\\${n.f}$`, rebuild({ ...n, f: OTHER[n.f] })]);
            if (n.t === '^' && n.n === 2) out.push([`forgot to square $${texNode(n.a, 'tex')}$`, rebuild(n.a)]);
            ['a', 'b'].forEach(k => n[k] && walk(n[k], m => rebuild({ ...n, [k]: m })));
        };
        walk(root, m => m);
        return out;
    }
    // one fraction instead of a fraction of fractions: (A/B)/C = A/(BC), A/(B/C) = AC/B, (A/B)·C = AC/B
    function tidy(n) {
        if (!n || typeof n !== 'object') return n;
        n = { ...n, ...(n.a ? { a: tidy(n.a) } : {}), ...(n.b ? { b: tidy(n.b) } : {}) };
        if (n.t === '/' && n.a.t === '/') return tidy({ t: '/', a: n.a.a, b: { t: '*', a: n.a.b, b: n.b } });
        if (n.t === '/' && n.b.t === '/') return tidy({ t: '/', a: { t: '*', a: n.a, b: n.b.b }, b: n.b.a });
        if (n.t === '*' && n.a.t === '/') return tidy({ t: '/', a: { t: '*', a: n.a.a, b: n.b }, b: n.a.b });
        if (n.t === '*' && n.b.t === '/' && !(n.b.a.t === 'n' && n.b.a.v === '1')) return tidy({ t: '/', a: { t: '*', a: n.a, b: n.b.a }, b: n.b.b });
        return n;
    }
    function solveEq(L, Rt, x) {
        const count = [...symsIn(L), ...symsIn(Rt)].filter(s => s === x).length;
        if (count !== 1) return null;
        const sol = has(L, x) ? invert(L, Rt, x) : invert(Rt, L, x);
        return sol && tidy(sol);
    }
    function expr(id, spec) {
        const [ls, rs] = spec.eq.split('=');
        const L = parseExpr(ls.trim()), Rt = parseExpr(rs.trim());
        const syms = [...new Set([...symsIn(L), ...symsIn(Rt)])];
        const latex = `${texNode(L, 'tex')} = ${texNode(Rt, 'tex')}`;
        const subject = L.t === 's' ? L.s : symsIn(L)[0];
        const solve = {};
        syms.forEach(x => {
            const sol = solveEq(L, Rt, x);
            if (!sol) return;
            solve[x] = [x === subject && L.t === 's' ? latex : `${symTex(x)} = ${texNode(sol, 'tex')}`, texNode(sol, 'tpl'), vals => evalNode(sol, vals)];
        });
        // variants of the right side only (the left is the subject) make the confusions and the slips
        const vs = variants({ t: '=', a: L, b: Rt }).filter(([, v]) => v.a === L);
        const conf = vs.map(([, v]) => `${texNode(v.a, 'tex')} = ${texNode(v.b, 'tex')}`);
        const slips = x => {
            if (!solve[x]) return [];
            return vs.map(([w, v]) => { const sol = solveEq(v.a, v.b, x); return sol ? [w, vals => evalNode(sol, vals), 'relation'] : null; }).filter(Boolean);
        };
        const F = register(id, { ...spec, lhs: subject }, syms, latex, solve, [...new Set(conf)].filter(c => c !== latex).slice(0, 3), slips, `${texNode(L, 'tpl')} = ${texNode(Rt, 'tpl')}`);
        F.residual = vals => R.sub(evalNode(L, vals), evalNode(Rt, vals));
        return F;
    }

    function register(id, spec, syms, latex, solve, confusions, slips, tplFull) {
        syms.forEach(s => { if (!SYMBOLS[s]) throw new Error(`${id}: symbol "${s}" is not in SYMBOLS`); });
        const F = {
            id, grade: spec.grade || 9, name: spec.name, latex, subject: spec.lhs, about: spec.about || spec.name, ask: spec.ask || `Which relation gives the ${symName(spec.lhs)}?`,
            vars: Object.fromEntries(syms.map(s => [s, [symName(s), SYMBOLS[s][2]]])), solve, confusions,
            consts: syms.filter(s => CONSTANTS[s]), tpl_full: tplFull, ...(spec.system ? { system: spec.system } : {}), ...(spec.unit_note ? { unit_note: spec.unit_note } : {})
        };
        F.slips = slips;
        Q.FORMULAS[id] = F;
        return F;
    }

    /* ---------- the library ---------- */
    // Class 7–8
    mono('simple_interest', { grade: 7, name: 'simple interest', lhs: 'SI', k: '1/100', num: { Pr: 1, rate: 1, yrs: 1 }, about: 'interest on a principal P at R% per year for T years', system: 'FIN' });
    lin('amount', { grade: 7, name: 'amount = principal + interest', lhs: 'Amt', terms: { Pr: 1, SI: 1 } });
    lin('profit', { grade: 7, name: 'profit = selling price − cost price', lhs: 'profit', terms: { SP: 1, CP: -1 } });
    mono('profit_pct', { grade: 7, name: 'profit per cent', lhs: 'pct', k: 100, num: { profit: 1 }, den: { CP: 1 }, about: 'profit as a per cent of the cost price' });
    mono('pressure', { grade: 8, name: 'pressure = force ÷ area', lhs: 'P', num: { F: 1 }, den: { Ar: 1 } });
    mono('density', { grade: 8, name: 'density = mass ÷ volume', lhs: 'rho', num: { m: 1 }, den: { Vol: 1 } });
    // Class 9
    mono('newton2', { grade: 9, name: "Newton's second law", lhs: 'F', num: { m: 1, a: 1 } });
    mono('momentum', { grade: 9, name: 'momentum = mass × velocity', lhs: 'p', num: { m: 1, v: 1 } });
    mono('weight', { grade: 9, name: 'weight = mass × g', lhs: 'Wt', num: { m: 1, g: 1 } });
    mono('gravitation', { grade: 9, name: 'universal law of gravitation', lhs: 'F', k: 1, num: { G: 1, m1: 1, m2: 1 }, den: { r: 2 } });
    mono('work', { grade: 9, name: 'work = force × displacement', lhs: 'W', num: { F: 1, s: 1 } });
    mono('kinetic_energy', { grade: 9, name: 'kinetic energy', lhs: 'Ek', k: '1/2', num: { m: 1, v: 2 } });
    mono('potential_energy', { grade: 9, name: 'potential energy', lhs: 'Ep', num: { m: 1, g: 1, h: 1 } });
    mono('power', { grade: 9, name: 'power = work ÷ time', lhs: 'Pw', num: { W: 1 }, den: { t: 1 } });
    mono('wave_speed', { grade: 9, name: 'speed of a wave', lhs: 'vw', num: { nu: 1, lam: 1 } });
    mono('period', { grade: 9, name: 'time period = 1 ÷ frequency', lhs: 'Tp', den: { nu: 1 } });
    // Class 10
    mono('ohm', { grade: 10, name: "Ohm's law", lhs: 'Vp', num: { I: 1, Rs: 1 } });
    mono('charge', { grade: 10, name: 'charge = current × time', lhs: 'Q', num: { I: 1, t: 1 } });
    mono('power_vi', { grade: 10, name: 'electric power P = VI', lhs: 'Pw', num: { Vp: 1, I: 1 } });
    mono('power_i2r', { grade: 10, name: 'electric power P = I²R', lhs: 'Pw', num: { I: 2, Rs: 1 } });
    mono('power_v2r', { grade: 10, name: 'electric power P = V²/R', lhs: 'Pw', num: { Vp: 2 }, den: { Rs: 1 } });
    mono('joule_heating', { grade: 10, name: "Joule's law of heating", lhs: 'H', num: { I: 2, Rs: 1, t: 1 } });
    mono('energy_pt', { grade: 10, name: 'energy = power × time', lhs: 'En', num: { Pw: 1, t: 1 } });
    lin('series', { grade: 10, name: 'resistors in series', lhs: 'Rs', terms: { R1: 1, R2: 1 } });
    recip('parallel', { grade: 10, name: 'resistors in parallel', lhs: 'Rs', terms: { R1: 1, R2: 1 } });
    recip('lens', { grade: 10, name: 'lens formula', lhs: 'f', terms: { vi: 1, uo: -1 }, about: 'thin lens with the sign convention: u negative for a real object' });
    recip('mirror', { grade: 10, name: 'mirror formula', lhs: 'f', terms: { vi: 1, uo: 1 }, about: 'spherical mirror with the sign convention' });
    mono('magnification_lens', { grade: 10, name: 'magnification of a lens', lhs: 'mag', num: { vi: 1 }, den: { uo: 1 } });
    mono('lens_power', { grade: 10, name: 'power of a lens', lhs: 'Pl', den: { f: 1 }, about: 'P = 1/f with f in metres; dioptre D = 1/m' });
    mono('heat', { grade: 10, name: 'heat for a temperature change', lhs: 'Qh', num: { m: 1, cs: 1, dT: 1 } });
    // Class 11–12
    mono('coulomb', { grade: 12, name: "Coulomb's law", lhs: 'F', num: { kC: 1, q1: 1, q2: 1 }, den: { r: 2 } });
    mono('photon_energy', { grade: 11, name: 'energy of a photon', lhs: 'En', num: { hP: 1, nu: 1 } });
    mono('light_wave', { grade: 11, name: 'speed of light = frequency × wavelength', lhs: 'c', num: { nu: 1, lam: 1 } });
    mono('de_broglie', { grade: 11, name: 'de Broglie wavelength', lhs: 'lam', num: { hP: 1 }, den: { m: 1, v: 1 } });
    mono('moles_mass', { grade: 11, name: 'moles from mass', lhs: 'nmol', num: { mass: 1 }, den: { Mm: 1 } });
    mono('moles_particles', { grade: 11, name: 'number of particles', lhs: 'Np', num: { nmol: 1, NA: 1 } });
    mono('molarity', { grade: 11, name: 'molarity = moles ÷ volume of solution (in L)', lhs: 'Mc', num: { nmol: 1 }, den: { Vs: 1 }, system: 'CHEM' });
    mono('impulse', { grade: 11, name: 'impulse = force × time', lhs: 'J', num: { F: 1, t: 1 } });
    lin('impulse_momentum', { grade: 11, name: 'impulse = change in momentum', lhs: 'J', terms: { dp: 1 } });
    lin('net_force', { grade: 11, name: 'net force = applied force − friction', lhs: 'F', terms: { Fa: 1, fr: -1 }, about: 'F in F = ma is the NET force: the applied force minus friction' });
    mono('friction', { grade: 11, name: 'friction = μ × normal reaction', lhs: 'fr', num: { mu: 1, Nr: 1 } });
    mono('centripetal', { grade: 11, name: 'centripetal force', lhs: 'F', num: { m: 1, v: 2 }, den: { r: 1 } });
    mono('bohr_energy', { grade: 11, name: 'energy of the nth Bohr orbit (hydrogen)', lhs: 'En', num: { E1: 1 }, den: { nq: 2 } });
    // energy of the photon in a jump between orbits n₂ → n₁ (hydrogen), E₁ = −13.6 eV
    expr('bohr_transition', { grade: 11, name: 'energy of the photon for a jump between Bohr orbits', eq: 'En = abs(E1)*(1/n1^2 - 1/n2^2)', about: 'hydrogen: an electron falls from orbit n₂ to n₁ (or rises from n₁ to n₂); E₁ = −13.6 eV' });
    lin('photoelectric', { grade: 11, name: 'photoelectric equation', lhs: 'Ek', terms: { En: 1, W0: -1 }, about: 'kinetic energy of the ejected electron = photon energy − work function' });
    mono('molality', { grade: 11, name: 'molality = moles ÷ mass of solvent (in kg)', lhs: 'molal', num: { nmol: 1 }, den: { msolv: 1 } });
    mono('ideal_gas', { grade: 11, name: 'ideal gas equation', lhs: 'P', num: { nmol: 1, Rg: 1, Tk: 1 }, den: { Vol: 1 } });

    // trigonometry: Class 10 maths (heights and distances, right triangles)
    mono('height_distance', { grade: 10, name: 'height from the angle of elevation', lhs: 'h', num: { xh: 1, 'tan(th)': 1 }, about: 'tan θ = height ÷ horizontal distance: the angle of elevation (or depression) θ seen from a point x away' });
    mono('slant_height', { grade: 10, name: 'height from a slanting length', lhs: 'h', num: { lng: 1, 'sin(th)': 1 }, about: 'sin θ = height ÷ slanting side (a ladder, a string, a ramp)' });
    mono('slant_base', { grade: 10, name: 'horizontal distance from a slanting length', lhs: 'xh', num: { lng: 1, 'cos(th)': 1 }, about: 'cos θ = horizontal distance ÷ slanting side' });
    sum('pythagoras', { grade: 10, name: 'Pythagoras theorem', lhs: 'hyp', q: 2, terms: [[1, { num: { la: 2 } }], [1, { num: { lb: 2 } }]], about: 'a right triangle: hypotenuse² = sum of the squares of the other two sides' });
    // Class 11: components, projectiles, vectors
    mono('comp_x', { grade: 11, name: 'horizontal component of a velocity', lhs: 'ux', num: { u: 1, 'cos(th)': 1 }, about: 'θ measured from the horizontal' });
    mono('comp_y', { grade: 11, name: 'vertical component of a velocity', lhs: 'uy', num: { u: 1, 'sin(th)': 1 }, about: 'θ measured from the horizontal' });
    mono('proj_time', { grade: 11, name: 'time of flight of a projectile', lhs: 'Tf', k: 2, num: { u: 1, 'sin(th)': 1 }, den: { g: 1 }, about: 'thrown at θ above the horizontal, landing back at the same level' });
    mono('proj_height', { grade: 11, name: 'maximum height of a projectile', lhs: 'Hm', k: '1/2', num: { u: 2, 'sin(th)': 2 }, den: { g: 1 }, about: 'highest point above the launch level' });
    mono('proj_range', { grade: 11, name: 'horizontal range of a projectile', lhs: 'Rng', num: { u: 2, 'sin(2th)': 1 }, den: { g: 1 }, about: 'landing at the launch level; largest at θ = 45°' });
    sum('resultant', { grade: 11, name: 'resultant of two forces at an angle', lhs: 'Fres', q: 2, terms: [[1, { num: { F1: 2 } }], [1, { num: { F2: 2 } }], [1, { k: 2, num: { F1: 1, F2: 1, 'cos(th)': 1 } }]], about: 'θ is the angle between the two forces (parallelogram law)' });
    sum('resultant_perp', { grade: 11, name: 'resultant of two forces at right angles', lhs: 'Fres', q: 2, terms: [[1, { num: { F1: 2 } }], [1, { num: { F2: 2 } }]], about: 'Pythagoras for two perpendicular forces' });
    sum('river_resultant', { grade: 11, name: 'resultant velocity of a boat crossing a river', lhs: 'vR', q: 2, terms: [[1, { num: { vb: 2 } }], [1, { num: { vriv: 2 } }]], about: 'boat heading straight across: its velocity and the river’s are at right angles' });
    mono('river_time', { grade: 11, name: 'time to cross a river heading straight across', lhs: 't', num: { d: 1 }, den: { vb: 1 }, about: 'only the boat’s own velocity carries it across; d is the width of the river' });
    mono('river_drift', { grade: 11, name: 'drift downstream while crossing', lhs: 'xh', num: { vriv: 1, t: 1 } });
    mono('river_upstream', { grade: 11, name: 'heading upstream to cross straight across', lhs: 'vriv', num: { vb: 1, 'sin(th)': 1 }, about: 'to land straight opposite, head at θ upstream from the straight-across line: sin θ = v_r / v_b' });
    // Class 11: inclines, banking, work at an angle
    mono('incline_force', { grade: 11, name: 'component of the weight along an incline', lhs: 'Fpar', num: { m: 1, g: 1, 'sin(th)': 1 } });
    mono('incline_normal', { grade: 11, name: 'normal reaction on an incline', lhs: 'Nr', num: { m: 1, g: 1, 'cos(th)': 1 } });
    mono('incline_acc', { grade: 11, name: 'acceleration down a smooth incline', lhs: 'a', num: { g: 1, 'sin(th)': 1 } });
    sum('incline_acc_friction', { grade: 11, name: 'acceleration down a rough incline', lhs: 'a', terms: [[1, { num: { g: 1, 'sin(th)': 1 } }], [-1, { num: { mu: 1, g: 1, 'cos(th)': 1 } }]], about: 'sliding down: friction μN = μmg cos θ acts up the slope' });
    mono('angle_of_repose', { grade: 11, name: 'angle of repose', lhs: 'mu', num: { 'tan(th)': 1 }, about: 'steepest angle at which a block stays at rest: μ = tan θ' });
    mono('banking', { grade: 11, name: 'banked road (no friction) / conical pendulum', lhs: 'v', q: 2, num: { r: 1, g: 1, 'tan(th)': 1 }, about: 'tan θ = v²/(rg): the horizontal part of the normal reaction (or the string tension) gives the centripetal force' });
    // banked road with friction: the largest and the smallest safe speed
    expr('banking_max', { grade: 11, name: 'largest safe speed on a banked road with friction', eq: 'v^2 = r*g*(tan(th) + mu)/(1 - mu*tan(th))', about: 'friction acts down the slope: the car is about to skid outward' });
    expr('banking_min', { grade: 11, name: 'smallest safe speed on a banked road with friction', eq: 'v^2 = r*g*(tan(th) - mu)/(1 + mu*tan(th))', about: 'friction acts up the slope: the car is about to slide down' });
    sum('normal_pull', { grade: 11, name: 'normal reaction when pulled upward at an angle', lhs: 'Nr', terms: [[1, { num: { m: 1, g: 1 } }], [-1, { num: { Fa: 1, 'sin(th)': 1 } }]], about: 'a pull at θ above the horizontal lifts part of the weight' });
    // pulleys and connected bodies: Newton's second law for ONE body, written for the direction it moves.
    // Two bodies on one string share a and T (same_as), so two of these give a and T together.
    expr('body_down', { grade: 11, name: 'hanging body moving down (mg − T = ma)', eq: 'Tn = m*g - m*a', about: 'a body hanging from the string, accelerating downward: weight wins over tension' });
    expr('body_up', { grade: 11, name: 'hanging body moving up (T − mg = ma)', eq: 'Tn = m*g + m*a', about: 'a body hanging from the string, accelerating upward: tension wins over weight' });
    expr('body_table', { grade: 11, name: 'body pulled along a smooth table (T = ma)', eq: 'Tn = m*a', about: 'the string pulls the body along a smooth horizontal surface' });
    expr('body_table_rough', { grade: 11, name: 'body pulled along a rough table (T − μmg = ma)', eq: 'Tn = m*a + mu*m*g', about: 'friction μmg opposes the pull' });
    expr('body_incline_up', { grade: 11, name: 'body pulled up a smooth incline (T − mg sin θ = ma)', eq: 'Tn = m*a + m*g*sin(th)' });
    expr('body_incline_down', { grade: 11, name: 'body sliding down a smooth incline against the string (mg sin θ − T = ma)', eq: 'Tn = m*g*sin(th) - m*a' });
    expr('body_incline_up_rough', { grade: 11, name: 'body pulled up a rough incline (T − mg sin θ − μmg cos θ = ma)', eq: 'Tn = m*a + m*g*sin(th) + mu*m*g*cos(th)' });
    expr('body_incline_down_rough', { grade: 11, name: 'body sliding down a rough incline against the string (mg sin θ − μmg cos θ − T = ma)', eq: 'Tn = m*g*sin(th) - mu*m*g*cos(th) - m*a' });
    // movable pulley: the block on it hangs from TWO strands (2T) and moves half as far as the free end of the string,
    // so with aM the movable block's acceleration, the block on the free end has 2aM. Both bodies share T and aM.
    expr('body_movable_up', { grade: 11, name: 'block on a movable pulley moving up (2T − mg = ma_M)', eq: '2*Tn = m*g + m*aM', about: 'two strands of the string hold the block on the movable pulley' });
    expr('body_movable_down', { grade: 11, name: 'block on a movable pulley moving down (mg − 2T = ma_M)', eq: '2*Tn = m*g - m*aM', about: 'two strands of the string hold the block on the movable pulley' });
    expr('body_free_down', { grade: 11, name: 'block on the free end moving down (mg − T = m·2a_M)', eq: 'Tn = m*g - 2*m*aM', about: 'the free end of the string moves twice as far as the movable pulley' });
    expr('body_free_up', { grade: 11, name: 'block on the free end moving up (T − mg = m·2a_M)', eq: 'Tn = m*g + 2*m*aM', about: 'the free end of the string moves twice as far as the movable pulley' });
    expr('body_free_table', { grade: 11, name: 'block on a smooth table pulled by the free end (T = m·2a_M)', eq: 'Tn = 2*m*aM', about: 'the free end of the string moves twice as far as the movable pulley' });
    expr('movable_constraint', { grade: 11, name: 'free end moves twice as far as the movable pulley', eq: 'a = 2*aM', about: 'string fixed at one end, passing under the movable pulley: when the pulley rises x, the free end moves 2x' });
    expr('atwood_acc', { grade: 11, name: 'Atwood machine: acceleration', eq: 'a = (m2 - m1)*g/(m1 + m2)', about: 'two masses on one string over a pulley; m₂ is the heavier' });
    expr('atwood_tension', { grade: 11, name: 'Atwood machine: tension', eq: 'Tn = 2*m1*m2*g/(m1 + m2)' });
    mono('work_angle', { grade: 11, name: 'work done by a force at an angle', lhs: 'W', num: { F: 1, s: 1, 'cos(th)': 1 }, about: 'θ is the angle between the force and the displacement' });

    Q.SYMBOLS = SYMBOLS;
    Q.CONSTANTS = CONSTANTS;
    Q.symTex = s => SYMBOLS[s] ? SYMBOLS[s][0] : ({ vr: 'v_{rel}', vA: 'v_A', vB: 'v_B', v1: 'v_1', v2: 'v_2', sn: 's_n' }[s] || s);
    Q.formulaSlips = (F, find) => F && F.slips ? F.slips(find) : [];
})(typeof window !== 'undefined' ? window : globalThis);
