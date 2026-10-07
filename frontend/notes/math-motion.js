/* Motion from a position formula x(t), on top of math-quantity.js. Exact where it can be (rational coefficients,
   exact roots); a root that is not exact is kept as a decimal.

     position  {x: "t^3 - 6t^2 + 9t", find: "distance" | "displacement" | "v" | "a" | "turn",
                from?: "0 s", to?: "4 s", at?: "2 s", x_unit?: "m", t_unit?: "s"}
               v = dx/dt and a = dv/dt term by term; "turn" = when v = 0 with a change of sign;
               distance over [from, to] = the sum of |Δx| over the legs between turning points.
   Records hold the working: v_tex, a_tex, turns, points [{t, x}], legs, displacement, distance. */
(function (root) {
    'use strict';
    const M = root.QXMath || (typeof require !== 'undefined' ? require('./math-core.js') : null);
    if (!M) throw new Error('load math-core.js first');
    if (!M.qty && typeof require !== 'undefined') require('./math-quantity.js');
    const Q = M.qty, R = Q.R;

    // "t^3 - 6t^2 + 9t", "6 + 4t - 2t^{2}", "$x = 5t - t^2$" → coefficients by power [c0, c1, c2, ...]
    function parsePoly(text) {
        let s = String(text || '').replace(/\\\\/g, '\\').replace(/\$|\\left|\\right|\\[,;!]|\\ |\s/g, '')
            .replace(/^x(\(t\))?=/, '').replace(/[{}]/g, '').replace(/[−–]/g, '-').replace(/\\times|\\cdot|\*/g, '');
        if (!s) return null;
        if (!/^[+-]/.test(s)) s = '+' + s;
        const terms = s.match(/[+-][^+-]+/g);
        if (!terms || terms.join('') !== s) return null;
        const c = [];
        for (const t of terms) {
            const m = t.match(/^([+-])(\d+(?:\.\d+)?(?:\/\d+)?)?(t(?:\^(\d+))?)?$/);
            if (!m || (!m[2] && !m[3])) return null;
            const k = m[3] ? +(m[4] || 1) : 0;
            const v = Q.num(m[2] || '1');
            c[k] = R.add(c[k] || R.of(0), m[1] === '-' ? R.sub(R.of(0), v) : v);
        }
        for (let i = 0; i < c.length; i++) c[i] = c[i] || R.of(0);
        return c;
    }
    const deriv = c => c.slice(1).map((x, i) => R.mul(x, R.of(i + 1)));
    const at = (c, t) => c.reduce((sum, x, k) => R.add(sum, R.mul(x, k ? Array.from({ length: k }).reduce(p => R.mul(p, t), R.of(1)) : R.of(1))), R.of(0));
    function polyTex(c, v = 't') {
        const parts = [];
        for (let k = c.length - 1; k >= 0; k--) {
            const n = Q.val(c[k]);
            if (!n) continue;
            const mag = Q.tex(n < 0 ? R.sub(R.of(0), c[k]) : c[k]);
            const body = k === 0 ? mag : `${mag === '1' ? '' : mag}${v}${k > 1 ? `^${k}` : ''}`;
            parts.push(`${parts.length ? (n < 0 ? ' - ' : ' + ') : n < 0 ? '-' : ''}${body}`);
        }
        return parts.join('') || '0';
    }
    // real roots of a polynomial of degree ≤ 2 (velocity of a cubic x), ascending
    function roots(c) {
        while (c.length && Q.val(c[c.length - 1]) === 0) c = c.slice(0, -1);
        if (c.length <= 1) return [];
        if (c.length === 2) return [R.div(R.sub(R.of(0), c[0]), c[1])];
        if (c.length === 3) {
            const [C, B, A] = c, disc = R.sub(R.sq(B), R.mul(R.of(4), R.mul(A, C)));
            if (Q.val(disc) < 0) return [];
            const sq = R.sqrt(disc), two = R.mul(R.of(2), A), mB = R.sub(R.of(0), B);
            const rs = [R.div(R.sub(mB, sq), two), R.div(R.add(mB, sq), two)];
            return rs.filter((r, i) => i === 0 || Math.abs(Q.val(r) - Q.val(rs[0])) > 1e-12).sort((p, q) => Q.val(p) - Q.val(q));
        }
        throw new Error('x(t) of degree above 3 is not supported yet');
    }

    M.def('position', {
        grade: 11, title: 'Motion from x(t)',
        use_when: 'the position is given as a formula in t: velocity, acceleration, when it turns back, displacement and distance over an interval',
        params: {
            x: { type: 'any', required: true, desc: 'polynomial in t, e.g. "t^3 - 6t^2 + 9t"' },
            find: { type: 'any', required: true, desc: 'distance | displacement | v | a | turn' },
            from: { type: 'any' }, to: { type: 'any' }, at: { type: 'any' }, x_unit: { type: 'any' }, t_unit: { type: 'any' }
        },
        validate({ x, find, from, to, at: when }) {
            if (!parsePoly(x)) return [`x must be a polynomial in t, e.g. "t^3 - 6t^2 + 9t" (got "${x}")`];
            if (!['distance', 'displacement', 'v', 'a', 'turn'].includes(find)) return ['find must be distance, displacement, v, a or turn'];
            if (['distance', 'displacement'].includes(find) && (!Q.qty(from) || !Q.qty(to))) return ['distance and displacement need from and to, e.g. "0 s" and "4 s"'];
            if (['v', 'a'].includes(find) && !Q.qty(when)) return [`${find} needs at, e.g. "2 s"`];
            return [];
        },
        example: { x: 't^3 - 6t^2 + 9t', find: 'distance', from: '0 s', to: '4 s' },
        solve(p, ctx) {
            const xu = Q.unitKey(p.x_unit || 'm'), tu = Q.unitKey(p.t_unit || 's');
            const vu = Q.unitKey(`${Q.label(xu)}/${Q.label(tu)}`), au = Q.unitKey(`${Q.label(xu)}/${Q.label(tu)}^2`);
            const tval = q => Q.inUnit(Q.qty(q), tu).v;
            const c = parsePoly(p.x), cv = deriv(c), ca = deriv(cv);
            const x_tex = polyTex(c), v_tex = polyTex(cv), a_tex = polyTex(ca);
            const T = t => `${Q.tex(t)}\\ \\text{${Q.label(tu)}}`;
            ctx.step(`Velocity is the rate of change of position: $v = \\dfrac{dx}{dt} = ${v_tex}$.`, { v: v_tex });
            const out = { x_tex, v_tex, a_tex, units: { x: xu, t: tu, v: vu, a: au } };
            if (p.find === 'v' || p.find === 'a') {
                const t = tval(p.at);
                if (p.find === 'a') ctx.step(`Acceleration is the rate of change of velocity: $a = \\dfrac{dv}{dt} = ${a_tex}$.`, { a: a_tex });
                const value = { v: at(p.find === 'v' ? cv : ca, t), unit: p.find === 'v' ? vu : au };
                ctx.step(`At $t = ${T(t)}$: $${p.find} = ${Q.qtex(value)}$.`);
                return { ...out, value, summary: `${p.find} = ${Q.qtxt(value)}` };
            }
            // turning points: v = 0 with a change of sign
            const all = roots(cv).filter(r => { const e = 1e-6; return Math.sign(Q.val(at(cv, R.of(Q.val(r) - e)))) !== Math.sign(Q.val(at(cv, R.of(Q.val(r) + e)))); });
            if (p.find === 'turn') {
                const first = all.find(r => Q.val(r) > 0);
                if (!first) throw new Error('the velocity never changes sign for t > 0: the body does not turn back');
                ctx.step(`It turns back where $v = 0$ and changes sign: $${v_tex} = 0$ gives $t = ${T(first)}$.`);
                const value = { v: first, unit: tu };
                return { ...out, turns: all.map(Q.tex), value, summary: `turns back at t = ${Q.qtxt(value)}` };
            }
            const t0 = tval(p.from), t1 = tval(p.to);
            const inside = all.filter(r => Q.val(r) > Q.val(t0) + 1e-12 && Q.val(r) < Q.val(t1) - 1e-12);
            const ts = [t0, ...inside, t1], points = ts.map(t => ({ t, x: at(c, t) }));
            const xs = points.map(pt => `x(${Q.tex(pt.t)}) = ${Q.tex(pt.x)}`);
            const displacement = { v: R.sub(points[points.length - 1].x, points[0].x), unit: xu };
            if (p.find === 'displacement') {
                ctx.step(`Displacement only needs the two ends: $${xs[0]}$, $${xs[xs.length - 1]}$.`);
                ctx.step(`$\\Delta x = ${Q.tex(points[points.length - 1].x)} - ${Q.tex(points[0].x)} = ${Q.qtex(displacement)}$.`);
                return { ...out, points, turns: inside, value: displacement, displacement, summary: `displacement = ${Q.qtxt(displacement)}` };
            }
            ctx.step(inside.length ? `$v = 0$ inside the interval at $t = ${inside.map(T).join(',\\ ')}$: the body turns back there.` : 'The velocity does not change sign inside the interval: one leg.');
            ctx.step(`Positions: $${xs.join(',\\quad ')}$.`, { points: xs });
            const legs = points.slice(1).map((pt, i) => R.sub(pt.x, points[i].x));
            const abs = v => Q.val(v) < 0 ? R.sub(R.of(0), v) : v;
            const distance = { v: legs.reduce((s, l) => R.add(s, abs(l)), R.of(0)), unit: xu };
            const legTex = points.slice(1).map((pt, i) => `|${Q.tex(pt.x)} - ${Q.tex(points[i].x)}|`).join(' + ');
            ctx.step(`Distance adds the size of every leg: $${legTex} = ${Q.qtex(distance)}$.`);
            return { ...out, points, turns: inside, legs, leg_tex: legTex, value: distance, distance, displacement, summary: `distance = ${Q.qtxt(distance)}` };
        }
    });

    M.poly = { parsePoly, deriv, at, polyTex, roots };
})(typeof window !== 'undefined' ? window : globalThis);
