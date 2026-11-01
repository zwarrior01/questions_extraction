// Checks for the maths figure tools (frontend/notes/figures-math.js): the digits each animation writes make the right
// answer, every block ends where it should, and every frame draws without NaN.   node experiments/notes_gen/check_maths.js
const path = require('path');
const F = require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'math-core.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math2.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math3.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math4.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-math5.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-geom.js'));
require(path.join(__dirname, '..', '..', 'frontend', 'notes', 'figures-sci.js'));
const P = F.math.plans;
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };
let seed = 7;
const rnd = n => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed % n; };
const fromDigits = ds => ds.reduce((s, m) => s + m.d * 10 ** m.p, 0);
const frames = (tool, p, end, tag) => {
    for (const at of [undefined, 0, end * 0.25, end * 0.5, end * 0.75, end]) {
        const q = Object.assign({}, p); if (at != null) q.at = at;
        const e = F.validate(tool, q);
        if (e.length) { ok(false, `${tag}: ${e}`); return; }
        let svg = '';
        try { svg = F.render(tool, q, { id: 't' }); } catch (err) { ok(false, `${tag} at ${at}: ${err.message}`); return; }
        ok(!/NaN|undefined/.test(svg), `${tag} at ${at}: NaN/undefined in the drawing`);
    }
};
// addition: written digits = the sum; the answer row ends with exactly the sum's blocks (visible ones)
for (let i = 0; i < 250; i++) {
    const a = rnd(1000), b = rnd(1000), pl = P.addPlan(a, b);
    ok(fromDigits(pl.marks.digit) === a + b, `add ${a}+${b}: digits give ${fromDigits(pl.marks.digit)}`);
    const vis = [0, 0, 0, 0];
    pl.items.forEach(it => { const k = it.kf[it.kf.length - 1]; if (k[3] > 0.5) vis[it.p]++; });
    ok(vis.reduce((s, n, q) => s + n * 10 ** q, 0) === a + b && vis.every(n => n < 10), `add ${a}+${b}: blocks left ${vis}`);
    if (i < 40) frames('add_sub', { op: 'add', a, b }, pl.end, `add ${a}+${b}`);
}
// subtraction: digits = the difference; blocks left in the answer row = the difference
for (let i = 0; i < 250; i++) {
    let a = rnd(1000), b = rnd(1000); if (b > a) [a, b] = [b, a];
    const pl = P.subPlan(a, b);
    ok(fromDigits(pl.marks.digit) === a - b, `sub ${a}-${b}: digits give ${fromDigits(pl.marks.digit)}`);
    const vis = [0, 0, 0];
    pl.items.forEach(it => { const k = it.kf[it.kf.length - 1]; if (k[3] > 0.5) vis[it.p]++; });
    ok(vis.reduce((s, n, q) => s + n * 10 ** q, 0) === a - b, `sub ${a}-${b}: blocks left ${vis}`);
    if (i < 40) frames('add_sub', { op: 'subtract', a, b }, pl.end, `sub ${a}-${b}`);
}
['add', 'subtract'].forEach(op => frames('add_sub', { op, a: 503, b: 247, view: 'line' }, P.linePlan({ op, a: 503, b: 247 }).end, `line ${op}`));
// borrowing across zeros
[[500, 1], [1000 - 1, 999], [100, 99], [907, 909 - 900], [503, 247]].forEach(([a, b]) => { if (b <= a) ok(fromDigits(P.subPlan(a, b).marks.digit) === a - b, `sub ${a}-${b}`); });
// multiplication: cells add to the product; frames
for (let i = 0; i < 200; i++) {
    const a = 1 + rnd(99), b = 1 + rnd(99), pl = P.areaPlan(a, b);
    ok(pl.cells.reduce((s, c) => s + c.v, 0) === a * b, `area ${a}×${b}`);
    ok(pl.cells.every(c => c.v % 10 ** c.place === 0), `area ${a}×${b}: a cell coloured with the wrong place`);
    if (i < 30) frames('multiply_model', { a, b, view: 'area' }, pl.end, `area ${a}×${b}`);
}
for (let a = 1; a <= 12; a += 3) for (let b = 2; b <= 12; b += 5) { frames('multiply_model', { a, b }, 1 + b * 0.7 + 1.5, `array ${a}×${b}`); frames('multiply_model', { a, b, turned: true, split: 1 }, 1 + a * 0.7 + 1.5, `array turned ${a}×${b}`); }
ok(F.validate('multiply_model', { a: 13, b: 4, view: 'array' }).length > 0, 'array refuses 13');
// division: each group ends with the quotient's discs; the leftover discs are the remainder
for (let i = 0; i < 250; i++) {
    const a = 1 + rnd(999), b = 2 + rnd(8), pl = P.sharePlan(a, b);
    ok(pl.q === Math.floor(a / b) && pl.r === a % b, `share ${a}/${b}`);
    const inPlates = [0, 0, 0], loose = [0, 0, 0];
    pl.items.forEach(it => { const k = it.kf[it.kf.length - 1]; if (k[3] < 0.5) return; (k[2] >= 250 ? inPlates : loose)[it.p]++; });
    ok(inPlates.reduce((s, n, q) => s + n * 10 ** q, 0) === b * Math.floor(a / b), `share ${a}/${b}: discs in groups ${inPlates}`);
    ok(loose[1] === 0 && loose[2] === 0 && loose[0] === a % b, `share ${a}/${b}: leftover ${loose}`);
    if (i < 30) frames('share_divide', { a, b }, pl.end, `share ${a}/${b}`);
}
// place value: regrouping keeps the number
for (let i = 0; i < 100; i++) {
    const n = rnd(10000), d = String(n).split('').reverse().map(Number), bh = rnd((d[2] || 0) + 1), bt = rnd(Math.min(9, (d[1] || 0) + 10 * bh) + 1);
    const c = F.compute('place_value', { n, break_hundreds: bh, break_tens: bt }).counts;
    ok(c.thousands * 1000 + c.hundreds * 100 + c.tens * 10 + c.ones === n, `place value ${n} regrouped`);
    if (i < 20) frames('place_value', { n, break_hundreds: bh, break_tens: bt, view: i % 2 ? 'discs' : 'blocks' }, 6, `pv ${n}`);
}
ok(F.math.words(3478) === 'three thousand four hundred seventy-eight', 'words 3478');
// equation motion: every state keeps both sides equal; every frame draws; the unknown ends alone on the left
const E = require(path.join(__dirname, '..', '..', 'frontend', 'shared', 'eqmotion.js'));
const EQS = [['x + 7 = 12', 'x', {}], ['3x = 12', 'x', {}], ['ab + c = d', 'a', { a: 2, b: 3, c: 4, d: 10 }], ['v = u + at', 't', { v: 30, u: 10, a: 4, t: 5 }],
    ['x - 5 = 9', 'x', {}], ['2x + 3 = 11', 'x', {}], ['y = mx + c', 'x', { y: 11, m: 2, x: 4, c: 3 }], ['s = ut', 't', { s: 12, u: 3, t: 4 }], ['F = ma', 'a', { F: 20, m: 4, a: 5 }]];
for (let k = 0; k < 40; k++) { const a = 1 + rnd(9), x = rnd(20), c = rnd(30); EQS.push([`${a}x + ${c} = ${a * x + c}`, 'x', {}]); }
EQS.forEach(([text, v, vars]) => [false, true].forEach(blocked => {
    const P = E.plan(text, { solve: v, blocked });
    const last = P.states[P.states.length - 1];
    ok(last.L.terms.length === 1 && last.L.terms[0].factors.length === 1 && last.L.terms[0].factors[0].text === v && last.L.den.length === 0, `eq ${text}: ${v} not alone at the end`);
    const vals = Object.assign({}, vars);
    if (!Object.keys(vars).length) { const r = last.R; vals[v] = r.terms[0].sign * Number(r.terms[0].factors[0].text) / (r.den.length ? Number(r.den[0].text) : 1); }
    P.states.forEach((st, i) => { const [l, r] = E.value(st, vals); ok(Math.abs(l - r) < 1e-9, `eq ${text} state ${i}: ${l} ≠ ${r}`); });
    for (let pp = 0; pp <= P.moves.length; pp += 0.1) { const svg = E.svg(P, pp); if (/NaN|undefined/.test(svg)) { ok(false, `eq ${text} at ${pp.toFixed(1)}: NaN`); break; } }
    ok(!blocked || !/ab \+ c/.test(text) || P.moves[0].kind === 'blocked', `eq ${text}: blocked try first`);
}));
// cancelling: the value never changes; fractions end in lowest terms; decimal questions never cancel a power of 10
const gcdN = (x, y) => { while (y) [x, y] = [y, x % y]; return x; };
for (let k = 0; k < 120; k++) {
    const a = 1 + rnd(60), b = 2 + rnd(60);
    ['fraction', 'decimal'].forEach(strategy => {
        const P = E.plan(`${a}/${b}`, { strategy }), v0 = a / b;
        P.states.forEach((st, i) => ok(Math.abs(E.value(st, {})[0] - v0) < 1e-9, `${a}/${b} ${strategy} state ${i} changed the value`));
        const last = P.states[P.states.length - 1].L, top = last.terms[0].factors, den = last.den;
        if (strategy === 'fraction' && den.length) ok(gcdN(+top[0].text, +den[0].text) === 1 && top.length === 1 && den.length === 1, `${a}/${b}: not in lowest terms`);
        if (strategy === 'decimal') {
            const tenBelow = /^10*$/.test(String(b)) && b >= 10;
            if (tenBelow) ok(P.moves.length === 1 && P.moves[0].kind === 'decimal', `${a}/${b} decimal: cancelled a power of 10`);
            const terminates = (() => { let d = b / gcdN(a, b); while (d % 2 === 0) d /= 2; while (d % 5 === 0) d /= 5; return d === 1; })();
            if (terminates && b / gcdN(a, b) <= 1000 && 1000 % (b / gcdN(a, b)) === 0) ok(!den.length, `${a}/${b} decimal: did not end as a decimal`);
        }
        for (let pp = 0; pp <= P.moves.length; pp += 0.1) { if (/NaN|undefined/.test(E.svg(P, pp))) { ok(false, `${a}/${b} ${strategy} frame NaN`); break; } }
    });
}
[['(2+3)/2', 'nocancel'], ['(4+6)/2', 'nocancel'], ['6ab/3b', 'cancel'], ['12/18', 'split']].forEach(([t, kind]) => ok(E.plan(t, {}).moves.some(m => m.kind === kind), `${t}: no ${kind}`));
ok(E.plan('3x = 12', { solve: 'x' }).moves.map(m => m.kind).join() === 'divide,split,cancel', '3x = 12 cancels 4×3/3');
// long division: the digits written equal a/b; a repeat is found exactly when the bottom has a factor other than 2 and 5
const LDv = require(path.join(__dirname, '..', '..', 'frontend', 'shared', 'longdiv.js'));
const terminatesN = (a, b) => { let d = b / gcdN(a, b); while (d % 2 === 0) d /= 2; while (d % 5 === 0) d /= 5; return d === 1; };
for (let k = 0; k < 400; k++) {
    const a = rnd(10000), b = 2 + rnd(98), P = LDv.plan(a, b), r = LDv.recurring(a, b);
    ok(P.intQ === String(Math.floor(a / b)), `ld ${a}/${b}: whole part ${P.intQ}`);
    ok((r.pre + r.rep).startsWith(P.dec.join('')) || P.dec.join('').startsWith(r.pre + r.rep), `ld ${a}/${b}: digits ${P.dec.join('')} vs ${r.pre}(${r.rep})`);
    ok(!r.rep === terminatesN(a, b), `ld ${a}/${b}: repeat found = ${!!r.rep}`);
    const v = Number(r.int) + (r.pre ? Number(r.pre) / 10 ** r.pre.length : 0) + (r.rep ? Number(r.rep) / (10 ** r.pre.length * (10 ** r.rep.length - 1)) : 0);
    ok(Math.abs(v - a / b) < 1e-9, `ld ${a}/${b}: ${r.int}.${r.pre}(${r.rep}) = ${v}`);
    if (P.cycle) ok(P.cycle.start === r.pre.length && P.cycle.len === r.rep.length, `ld ${a}/${b}: cycle ${JSON.stringify(P.cycle)}`);
    const last = P.units[P.units.length - 1].kind;
    ok(last === (P.cycle ? 'repeat' : terminatesN(a, b) && (r.pre.length <= 8) ? 'stop' : 'more'), `ld ${a}/${b}: ends with ${last}`);
    if (k < 60) { for (let pp = 0; pp <= P.units.length; pp += 0.25) { if (/NaN|undefined/.test(LDv.svg(P, pp))) { ok(false, `ld ${a}/${b} at ${pp}: NaN`); break; } } frames('long_division', { a, b }, P.units.length * 1.4, `ld fig ${a}/${b}`); }
}
[[7, 3, '2', '', '3'], [1, 7, '0', '', '142857'], [1, 6, '0', '1', '6'], [3, 8, '0', '375', ''], [22, 7, '3', '', '142857'], [1, 12, '0', '08', '3']].forEach(([a, b, i, pre, rep]) => {
    const r = LDv.recurring(a, b);
    ok(r.int === i && r.pre === pre && r.rep === rep, `recurring ${a}/${b}: ${JSON.stringify(r)}`);
});
// decimal questions with a bottom that never makes 10, 100, … end as a repeating decimal (exact value kept)
[['7/3', '2.3', 1], ['1/6', '0.16', 1], ['5/7', '0.714285', 6], ['2/9', '0.2', 1]].forEach(([t, txt, rec]) => {
    const P = E.plan(t, { strategy: 'decimal' }), f = P.states[P.states.length - 1].L.terms[0].factors[0];
    ok(P.moves.some(m => m.kind === 'longdiv') && f.text === txt && f.rec === rec, `${t} decimal: ends ${f.text}~${f.rec}`);
});
ok(E.plan('3x = 7', { solve: 'x', strategy: 'decimal' }).moves.map(m => m.kind).join() === 'divide,unpack,spread,ones,compute,mixed,longdiv,compute', '3x = 7 decimal → 2⅓ → 2.3 repeating');
ok(E.plan('7/3', { strategy: 'decimal' }).moves.find(m => m.kind === 'longdiv').n === 1, '7/3: only the proper part 1/3 is divided out');
ok(E.plan('1/16', { strategy: 'decimal' }).moves.map(m => m.kind).join() === 'scale,decimal', '1/16 scales to 625/10000');
// improper fractions go through the mixed number: the whole part is the quotient, the proper part is divided alone
for (let k = 0; k < 120; k++) {
    const d = 2 + rnd(12), n = d + 1 + rnd(9 * d);
    [{ strategy: 'decimal' }, { mixed: true }].forEach(o => {
        const P = E.plan(`${n}/${d}`, o), kinds = P.moves.map(m => m.kind), g = gcdN(n, d), nn = n / g, dd = d / g;
        P.states.forEach((st, i) => ok(Math.abs(E.value(st, {})[0] - n / d) < 1e-9, `${n}/${d} ${JSON.stringify(o)} state ${i} changed the value`));
        for (let pp = 0; pp <= P.moves.length; pp += 0.1) { if (/NaN|undefined/.test(E.svg(P, pp))) { ok(false, `${n}/${d} mixed frame NaN at ${pp.toFixed(1)}`); break; } }
        const pow10 = v => v >= 10 && /^10*$/.test(String(v));
        if (o.mixed) ok(kinds.includes('unpack') === (nn % dd !== 0), `${n}/${d} mixed: path ${kinds.join()}`);
        else if (!kinds.includes('unpack') && n % d) {
            // no mixed number in a decimal question only when the bottom was already 10, 100, …: tenths stay tenths
            const at = kinds.indexOf('decimal');
            ok(at >= 0 && !kinds.includes('scale') && pow10(+P.states[at].L.den[0].text), `${n}/${d} decimal: skipped the mixed number (${kinds.join()})`);
        }
        if (!kinds.includes('unpack')) return;
        const u = P.states[kinds.indexOf('unpack')].L, T = +u.terms[0].factors[0].text, D = +u.den[0].text;
        const ones = P.moves.find(m => m.kind === 'ones'), mixedAt = kinds.indexOf('mixed'), st = P.states[mixedAt + 1].L;
        ok(ones && ones.pairs.length >= 1, `${n}/${d}: nothing cancelled to 1`);
        ok(st.terms.length === 2 && +st.terms[0].factors[0].text === Math.floor(T / D) && +st.terms[1].factors[0].text === T % D && st.terms[1].mixed, `${n}/${d}: mixed number ${JSON.stringify(st.terms.map(t => t.factors.map(f => f.text)))}`);
        if (o.strategy) {
            const last = P.states[P.states.length - 1].L;
            const r = LDv.recurring(T % D, D);
            if (r.pre.length + r.rep.length <= 8) ok(last.terms.length === 1 && !last.den.length && !last.terms[0].den, `${n}/${d} decimal: did not end as one decimal`);
        }
    });
}
// Phase 2. Number names: both systems read back to the same number; commas in the right places
const toNum = (w, sys) => {
    const U = { zero: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17, eighteen: 18, nineteen: 19, twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90 };
    const M = sys === 'indian' ? { thousand: 1e3, lakh: 1e5, crore: 1e7 } : { thousand: 1e3, million: 1e6, billion: 1e9 };
    let total = 0, cur = 0;
    w.replace(/-/g, ' ').split(' ').filter(Boolean).forEach(x => { if (x in U) cur += U[x]; else if (x === 'hundred') cur *= 100; else if (x in M) { total += cur * M[x]; cur = 0; } else throw new Error(x); });
    return total + cur;
};
for (let k = 0; k < 300; k++) {
    const n = k < 10 ? [0, 7, 100000, 1000000, 10000000, 999999999, 4500000, 123456789, 100, 1001][k] : rnd(1000000000);
    const f = F.compute('number_names', { n });
    ok(toNum(f.indian_words, 'indian') === n && toNum(f.international_words, 'international') === n, `names ${n}: ${f.indian_words} / ${f.international_words}`);
    ok(f.indian.replace(/,/g, '') === String(n) && f.international.replace(/,/g, '') === String(n), `commas ${n}`);
    ok(/^\d{1,3}(,\d{3})*$/.test(f.international) && /^(\d{1,2},)*(\d{1,2},)?\d{1,3}$/.test(f.indian) && (n < 1000 || /^(\d{1,2},)*\d{3}$/.test(f.indian.split(',').slice(-1)[0]) || true), `comma groups ${n}: ${f.indian} ${f.international}`);
    if (k < 15) frames('number_names', { n, system: k % 2 ? 'international' : 'indian' }, 3.2, `names ${n}`);
}
ok(F.compute('number_names', { n: 123456789 }).indian === '12,34,56,789', 'Indian commas 12,34,56,789');
// integers: the counters left are the answer; the walker ends on it
for (let a = -12; a <= 12; a += 1) for (let b = -12; b <= 12; b += 3) ['add', 'subtract'].forEach(op => {
    const pl = F.math2.intPlan(a, b, op), r = op === 'add' ? a + b : a - b;
    let pos = 0, neg = 0;
    pl.items.forEach(it => { const k = it.kf[it.kf.length - 1]; if (k[3] > 0.5) { if (k[2] !== 262 && k[2] < 200) (it.s > 0 ? pos++ : neg++); } });
    ok(pos - neg === r && (pos === 0 || neg === 0), `int ${a} ${op} ${b}: left +${pos} −${neg}, want ${r}`);
    const lp = F.math2.linePlanInt(a, b, op);
    ok(a + lp.dir * lp.nb === r, `int line ${a} ${op} ${b}`);
    if ((a + 12) % 6 === 0 && (b + 12) % 6 === 0) { frames('integer_ops', { a, b, op }, pl.end, `int ${a} ${op} ${b}`); frames('integer_ops', { a, b, op, view: 'line' }, lp.end, `int line ${a} ${op} ${b}`); }
});
// primes: the leaves are prime and multiply to n, whichever way it is split; HCF and LCM agree with gcd
for (let k = 0; k < 200; k++) {
    const n = 2 + rnd(9998);
    ['balanced', 'smallest'].forEach(split => {
        const ft = F.math2.factorTree(n, split), leaves = ft.leaves.map(l => l.v);
        ok(leaves.reduce((m, v) => m * v, 1) === n && leaves.every(v => F.math2.isPrime(v)), `tree ${n} ${split}: ${leaves}`);
        ok(leaves.slice().sort((x, y) => x - y).join() === ft.primes.join(), `tree ${n} ${split}: same primes`);
        if (k < 12) frames('factor_tree', { n, split }, (ft.depth + 1) + 3.4, `tree ${n}`);
    });
    const a = 2 + rnd(998), b = 2 + rnd(998), v = F.compute('hcf_lcm', { a, b });
    ok(v.hcf === gcdN(a, b) && v.lcm === a * b / gcdN(a, b), `hcf/lcm ${a},${b}: ${v.hcf} ${v.lcm}`);
    if (k < 12) frames('hcf_lcm', { a, b }, 12, `venn ${a},${b}`);
}
// fractions: equal lengths, comparison and sums are right
for (let k = 0; k < 200; k++) {
    const b = 1 + rnd(12), d = 1 + rnd(12), a = rnd(b + 1), c = rnd(d + 1);
    const cmp = F.compute('fraction_bar', { a, b, c, d, mode: 'compare' });
    ok(cmp.sign === (a * d > c * b ? '>' : a * d < c * b ? '<' : '='), `compare ${a}/${b} ${c}/${d}`);
    const add = F.compute('fraction_bar', { a, b, c, d, mode: 'add' }), [n1, d1] = add.simplest.split('/').map(Number);
    ok(Math.abs((d1 ? n1 / d1 : 0) - (a / b + c / d)) < 1e-9, `add ${a}/${b} + ${c}/${d} = ${add.simplest}`);
    if (a * d >= c * b) { const sb = F.compute('fraction_bar', { a, b, c, d, mode: 'subtract' }), [n2, d2] = sb.simplest.split('/').map(Number); ok(Math.abs((d2 ? n2 / d2 : 0) - (a / b - c / d)) < 1e-9, `sub ${a}/${b} − ${c}/${d}`); if (k < 10) frames('fraction_bar', { a, b, c, d, mode: 'subtract' }, 6.2, `fsub ${a}/${b}`); }
    if (k < 10) { frames('fraction_bar', { a, b, c, d, mode: 'compare' }, 4.4, `fcmp ${a}/${b}`); frames('fraction_bar', { a, b, c, d, mode: 'add' }, 6.2, `fadd ${a}/${b}`); frames('fraction_bar', { a, b, mode: 'equivalent', k: 2 + (k % 5) }, 6, `feq ${a}/${b}`); }
}
ok(F.validate('fraction_bar', { a: 1, b: 4, c: 1, d: 2, mode: 'subtract' }).length > 0, 'subtract refuses a smaller first fraction');
// Phase 3. Properties: both sides agree (subtract: they are opposites)
['commutative_add', 'commutative_mul', 'associative_add', 'distributive', 'subtract'].forEach(law => {
    for (let k = 0; k < 30; k++) {
        const a = 1 + rnd(law === 'commutative_mul' ? 10 : 8), b = 1 + rnd(law === 'commutative_mul' ? 10 : 12), c = 1 + rnd(9);
        if (law === 'subtract' && a === b) continue;
        const r = F.compute('properties', { law, a, b, c });
        ok(law === 'subtract' ? r.left === -r.right : r.left === r.right, `${law} ${a},${b},${c}`);
        if (k < 6) frames('properties', { law, a, b, c }, 4.6, `${law} ${a},${b},${c}`);
    }
});
// decimals: the digits rebuild the number; ×10ᵏ is right; the tenths form has the same value; comparisons
for (let k = 0; k < 300; k++) {
    const n = rnd(100000) / 1000, D = F.math3.decDigits(n);
    ok(Math.abs(Object.entries(D).reduce((s2, [q, d]) => s2 + d * 10 ** +q, 0) - n) < 1e-9, `decimal digits ${n}`);
    const sh = rnd(7) - 3, f = F.compute('decimal_place', { n, shift: sh || 1 });
    ok(Math.abs(f.result - n * 10 ** (sh || 1)) < 1e-6, `shift ${n} by ${sh || 1}: ${f.result}`);
    const [tn, td] = f.tenths_form.split('/').map(Number);
    ok(Math.abs((td ? tn / td : tn) - n) < 1e-9 && (!td || /^10*$/.test(String(td))), `tenths form ${n}: ${f.tenths_form}`);
    const m = rnd(100000) / 1000, cmp = F.compute('decimal_place', { n, vs: m }).sign;
    ok(cmp === (n > m ? '>' : n < m ? '<' : '='), `compare ${n} ${m}`);
    if (k < 8) { frames('decimal_place', { n }, 4.4, `dec ${n}`); frames('decimal_place', { n, shift: sh || 1 }, 6, `dec shift ${n}`); frames('decimal_place', { n, vs: m }, 5.4, `dec vs ${n}`); }
}
// ratio tape: the parts keep the ratio and the known amount
for (let k = 0; k < 120; k++) {
    const a = 1 + rnd(12), b = 1 + rnd(12), value = 1 + rnd(500), known = ['total', 'first', 'second', 'difference'][k % 4];
    if (known === 'difference' && a === b) continue;
    const f = F.compute('ratio_tape', { a, b, value, known });
    ok(Math.abs(f.first * b - f.second * a) < 1e-6, `ratio ${a}:${b} keeps the ratio`);
    const got = { total: f.first + f.second, first: f.first, second: f.second, difference: Math.abs(f.first - f.second) }[known];
    ok(Math.abs(got - value) < 1e-6, `ratio ${a}:${b} ${known} ${value}: ${got}`);
    if (k < 8) frames('ratio_tape', { a, b, value, known }, 5.4, `ratio ${a}:${b}`);
}
// double number line: the route reaches the target, and the answer keeps the ratio
for (let k = 0; k < 150; k++) {
    const a = 1 + rnd(200), b = 1 + rnd(100), target = 1 + rnd(150), on = k % 2 ? 'top' : 'bottom';
    const kk = on === 'top' ? a : b, route = F.math3.dlRoute(kk, target);
    const end = route.reduce((v, [op, x]) => (op === '÷' ? v / x : v * x), kk);
    ok(Math.abs(end - target) < 1e-9, `route ${kk} → ${target}`);
    const ans = F.compute('double_line', { a, b, target, on }).answer;
    ok(Math.abs((on === 'top' ? ans / target : target / ans) - b / a) < 1e-3 * (b / a) + 1e-3, `double line ${a}:${b} target ${target} ${on}: ${ans}`);
    if (k < 8) frames('double_line', { a, b, target, on }, 6, `dl ${a}:${b}`);
}
// Phase 4. Algebra tiles: collecting keeps the value for any x, y; expanding matches multiplying out
const evalExpr = (terms, x, y) => terms.reduce((s2, t) => s2 + t.coef * { x2: x * x, x, y, 1: 1 }[t.kind], 0);
for (let k = 0; k < 200; k++) {
    const kinds = ['x', '1', 'x^2', 'y'], n = 2 + rnd(5);
    let expr = '';
    for (let i = 0; i < n; i++) { const c = 1 + rnd(4), kd = kinds[rnd(k % 3 ? 2 : 4)], sg = rnd(2) ? '-' : '+'; expr += `${i ? ` ${sg} ` : sg === '-' ? '-' : ''}${c === 1 && kd !== '1' ? '' : c}${kd === '1' ? '' : kd}`; }
    const e = F.validate('algebra_tiles', { mode: 'collect', expr });
    if (e.length) { ok(/at most/.test(e[0]), `collect ${expr}: ${e}`); continue; }
    const res = F.compute('algebra_tiles', { mode: 'collect', expr }).result, A = F.math4.parseTerms(expr), Bt = res === '0' ? [] : F.math4.parseTerms(res.replace(/x²/g, 'x^2'));
    [[2, 3], [-1, 5], [0.5, -2]].forEach(([x, y]) => ok(Math.abs(evalExpr(A, x, y) - evalExpr(Bt, x, y)) < 1e-9, `collect ${expr} = ${res} at x=${x}`));
    ok(new Set(Bt.map(t => t.kind)).size === Bt.length, `collect ${expr}: ${res} still has like terms`);
    if (k < 10) frames('algebra_tiles', { mode: 'collect', expr }, 5.2, `collect ${expr}`);
}
for (let p = 0; p <= 3; p++) for (let q = 0; q <= 5; q++) for (let r = 0; r <= 3; r += 1) for (let s2 = 0; s2 <= 5; s2 += 2) {
    if (!(p || q) || !(r || s2)) continue;
    const res = F.compute('algebra_tiles', { mode: 'expand', p, q, r, s: s2 }).result.replace(/x²/g, 'x^2'), Bt = res === '0' ? [] : F.math4.parseTerms(res);
    [2, -3, 0.5].forEach(x => ok(Math.abs(evalExpr(Bt, x, 0) - (p * x + q) * (r * x + s2)) < 1e-9, `expand (${p}x+${q})(${r}x+${s2}) = ${res}`));
    if (p === 1 && r === 1 && s2 === 2) frames('algebra_tiles', { mode: 'expand', p, q, r, s: s2 }, 5.4, `expand ${p},${q},${r},${s2}`);
}
// factorising: the rectangle's sides multiply back to x² + bx + c; refused exactly when no whole-number pair exists
for (let b = 0; b <= 10; b++) for (let c = 0; c <= 25; c++) {
    const pair = (() => { for (let m = 0; m <= b; m++) if (m * (b - m) === c) return true; return false; })(), e = F.validate('algebra_tiles', { mode: 'factor', b, c });
    ok(pair === !e.length, `factor x²+${b}x+${c}: ${e}`);
    if (!pair) continue;
    const { m, n } = F.compute('algebra_tiles', { mode: 'factor', b, c });
    ok(m + n === b && m * n === c, `factor x²+${b}x+${c}: (x+${m})(x+${n})`);
    if (b === 5 && c === 6) frames('algebra_tiles', { mode: 'factor', b, c }, 5, 'factor 5,6');
}
// mistake doctor: the slip really is wrong, the fix is right, and every case draws
const MX = [['transpose_sign', { a: 7, b: 12 }], ['transpose_sign', { a: 3, b: 0 }], ['cancel_sum', { a: 2, b: 6 }], ['cancel_sum', { a: 3, b: 5 }], ['add_fractions', { a: 1, b: 2, c: 1, d: 3 }], ['add_fractions', { a: 3, b: 4, c: 2, d: 3 }],
    ['decimal_length', { a: 0.45, b: 0.5 }], ['decimal_length', { a: 0.125, b: 0.3 }], ['square_sum', { a: 3, b: 2 }], ['square_sum', { a: 5, b: 7 }], ['decimal_multiply', { a: 0.3, b: 0.2 }], ['decimal_multiply', { a: 0.9, b: 0.7 }],
    ['subtract_negative', { a: 3, b: 4 }], ['subtract_negative', { a: -5, b: 2 }]];
MX.forEach(([c, q]) => {
    const p = Object.assign({ case: c }, q), e = F.validate('mistake', p);
    ok(!e.length, `mistake ${c} ${JSON.stringify(q)}: ${e}`);
    if (e.length) return;
    const r = F.compute('mistake', p);
    if (c === 'transpose_sign') ok(r.right + q.a === q.b && r.wrong + q.a !== q.b, `${c}: fix balances, slip does not`);
    if (c === 'cancel_sum') { const x = 2, v = (q.a * x + q.b) / q.a; ok(v !== x + q.b && Math.abs(v - (x + q.b / q.a)) < 1e-9, `${c}: values`); }
    if (c === 'add_fractions') { const [n, m] = r.right.split('/').map(Number), [wn, wm] = r.wrong.split('/').map(Number); ok(Math.abs(n / m - (q.a / q.b + q.c / q.d)) < 1e-9 && wn / wm < q.a / q.b + q.c / q.d, `${c}: sum`); }
    if (c === 'square_sum') ok(r.right - r.wrong === r.missing && r.missing === 2 * q.a * q.b, `${c}: missing pieces`);
    if (c === 'decimal_multiply') ok(Math.abs(r.right - q.a * q.b) < 1e-9 && r.wrong !== r.right, `${c}: product`);
    if (c === 'subtract_negative') ok(r.right === q.a - (-q.b) && r.wrong !== r.right, `${c}: result`);
    frames('mistake', p, 5.4, `mistake ${c}`);
});
ok(F.validate('mistake', { case: 'decimal_length', a: 0.5, b: 0.45 }).length > 0, 'decimal_length refuses a case that is not the slip');
// geometry: facts hold and every show draws for a spread of values
for (let a = 20; a <= 80; a += 15) for (let b = 20; b <= 80; b += 15) { if (a + b > 165) continue; const r = F.compute('geometry', { show: 'triangle_angle_sum', a, b }); ok(a + b + r.c === 180, `angle sum ${a},${b}`); if ((a + b) % 30 === 10) frames('geometry', { show: 'triangle_angle_sum', a, b }, 5.2, `tri ${a},${b}`); }
['corresponding', 'alternate', 'co_interior'].forEach(relation => [30, 60, 90, 120, 150].forEach(a => { const r = F.compute('geometry', { show: 'parallel_transversal', a, relation }); ok(relation === 'co_interior' ? r.partner + a === 180 : r.partner === a, `${relation} ${a}`); frames('geometry', { show: 'parallel_transversal', a, relation }, 4.4, `par ${relation} ${a}`); }));
[[6, 4, 2], [3, 5, 0], [10, 2, 4]].forEach(([base, height, slant]) => { ok(F.compute('geometry', { show: 'parallelogram_area', base, height, slant }).area === base * height, 'parallelogram'); ok(F.compute('geometry', { show: 'triangle_area', base, height, slant }).area === base * height / 2, 'triangle'); frames('geometry', { show: 'parallelogram_area', base, height, slant }, 4.6, 'pgram'); frames('geometry', { show: 'triangle_area', base, height, slant }, 4.8, 'tri area'); });
[[3, 4], [5, 12], [1, 1], [8, 6]].forEach(([a, b]) => { const r = F.compute('geometry', { show: 'pythagoras', a, b }); ok(Math.abs(r.c * r.c - (a * a + b * b)) < 0.01, `pythagoras ${a},${b}`); frames('geometry', { show: 'pythagoras', a, b }, 5, `pyth ${a},${b}`); });
[8, 16, 32].forEach(slices => frames('geometry', { show: 'circle_area', r: 4, slices }, 5, `circle ${slices}`));
[30, 90, 135, 180, 250].forEach(a => frames('geometry', { show: 'angle_measure', a }, 3.6, `angle ${a}`));
// bigger factor trees (pills for big primes), three-number HCF/LCM, prime proofs
[32760, 123456789, 999999937, 536870912, 9699690].forEach(n => ['balanced', 'smallest'].forEach(split => {
    const ft = F.math2.factorTree(n, split), leaves = ft.leaves.map(l => l.v);
    ok(leaves.reduce((m, v) => m * v, 1) === n && leaves.every(v => F.math2.isPrime(v)), `big tree ${n} ${split}`);
    frames('factor_tree', { n, split }, (ft.depth + 1) + 3.4, `big tree ${n}`);
}));
const lcmN = (x, y) => x / gcdN(x, y) * y;
for (let k = 0; k < 150; k++) {
    const a = 2 + rnd(400), b = 2 + rnd(400), c = 2 + rnd(400), v = F.compute('hcf_lcm', { a, b, c });
    ok(v.hcf === gcdN(gcdN(a, b), c) && v.lcm === lcmN(lcmN(a, b), c), `hcf/lcm ${a},${b},${c}: ${v.hcf} ${v.lcm}`);
    const pl = F.math2.venn3Plan([a, b, c]);
    [a, b, c].forEach((n, i) => { const mine = pl.chips.filter(ch => ch.src.some(([j]) => j === i)).map(ch => ch.q).sort((x, y) => x - y); ok(mine.join() === F.math2.primesOf(n).join(), `venn3 ${a},${b},${c}: chips of ${n}`); });
    if (k < 8) frames('hcf_lcm', { a, b, c }, pl.end, `venn3 ${a},${b},${c}`);
}
ok(F.compute('hcf_lcm', { a: 6, b: 72, c: 120 }).hcf === 6 && F.compute('hcf_lcm', { a: 6, b: 72, c: 120 }).lcm === 360, 'Example 4: 6, 72, 120');
[[6, 3], [36, 2], [360, 5], [210, 7], [97, 97]].forEach(([a, p]) => { ok(!F.validate('prime_proof', { show: 'square_divides', a, p }).length, `square_divides ${a},${p}`); frames('prime_proof', { show: 'square_divides', a, p }, 5.2, `sqdiv ${a}`); });
ok(F.validate('prime_proof', { show: 'square_divides', a: 6, p: 5 }).length > 0, 'square_divides refuses a prime that does not divide a');
[2, 3, 5, 7, 11, 13].forEach(n => frames('prime_proof', { show: 'sqrt_irrational', n }, 7.6, `sqrt ${n}`));
ok(F.validate('prime_proof', { show: 'sqrt_irrational', n: 4 }).length > 0, 'sqrt_irrational refuses 4');
// equations with fractions: a term crossing into a fraction side stays beside it; a bar under x crosses as ×;
// a leftover minus is flipped. Every state keeps the value, and x ends alone and positive
const FQ = [['5 - x = a/b', { a: 7, b: 2 }, 5 - 3.5], ['3x = a/b', { a: 7, b: 2 }, 7 / 6], ['3 + 2x = a/b', { a: 7, b: 2 }, 0.25], ['(x + 3)/2 = 5', {}, 7], ['x/4 = 3', {}, 12],
    ['(2x - 1)/3 = a', { a: 5 }, 8], ['7 - x = 3', {}, 4], ['a - bx = c', { a: 10, b: 2, c: 4 }, 3], ['(x - 2)/5 = 3', {}, 17]];
for (let k = 0; k < 30; k++) { const m = 2 + rnd(6), x = rnd(20), c = rnd(9); FQ.push([`(x + ${c})/${m} = ${(x + c) / m}`, {}, x]); FQ.push([`${c + x} - x = ${c}`, {}, x]); }
FQ.forEach(([eq, vals, xv]) => {
    const P = E.plan(eq, { solve: 'x' }), last = P.states[P.states.length - 1].L, vv = Object.assign({ x: xv }, vals);
    P.states.forEach((st, i) => { const [l, r] = E.value(st, vv); ok(Math.abs(l - r) < 1e-9, `${eq} state ${i}: ${l} vs ${r}`); });
    ok(last.terms.length === 1 && last.terms[0].sign > 0 && last.terms[0].factors.length === 1 && last.terms[0].factors[0].text === 'x' && !last.den.length && !last.terms[0].den, `${eq}: x not alone and positive at the end (${P.moves.map(m => m.kind)})`);
    for (let pp = 0; pp <= P.moves.length; pp += 0.1) if (/NaN|undefined/.test(E.svg(P, pp))) { ok(false, `${eq} frame NaN`); break; }
});
let refused = false; try { E.plan('x/2 + 3 = 5', {}); } catch (e) { refused = true; } ok(refused, 'a sum below a bar is refused');
// worked_steps: words-only steps, an equation, a long division and other tools; every frame draws; bad specs are refused
const WSX = [
    [{ say: 'Assume $5-\\sqrt3=\\dfrac{a}{b}$.' }, { say: 'Get $x$ alone.', maths: { eq: '5 - x = a/b', solve: 'x' } }, { say: 'So it is irrational.' }],
    [{ say: 'Divide.', maths: { longdiv: [1, 7] } }, { say: 'The remainders repeat.' }],
    [{ say: 'Factor 6.', maths: { tool: 'factor_tree', params: { n: 6 } } }, { say: 'Factor 20.', maths: { tool: 'factor_tree', params: { n: 20 } } }, { say: 'Compare.', maths: { tool: 'hcf_lcm', params: { a: 6, b: 20 } } }],
    [{ say: 'Square both sides.', maths: { tool: 'prime_proof', params: { show: 'sqrt_irrational', n: 3 } } }],
    [{ say: 'Words only.' }]
];
WSX.forEach((steps, i) => {
    ok(!F.validate('worked_steps', { steps }).length, `worked_steps ${i} valid: ${F.validate('worked_steps', { steps })}`);
    const end = F.families.worked_steps.animate.end({ steps, at: 0 });
    ok(end > 0, `worked_steps ${i} has a length`);
    frames('worked_steps', { steps }, end, `worked_steps ${i}`);
    const html = F.render('worked_steps', { steps, at: end }, { id: 'w' });
    ok(!/ws-later|ws-now/.test(html) && (html.match(/ws-done/g) || []).length === steps.length, `worked_steps ${i}: all done at the end`);
    ok((F.render('worked_steps', { steps, at: 0 }, { id: 'w' }).match(/ws-later/g) || []).length === steps.length - 1, `worked_steps ${i}: only the first step at the start`);
});
[[[]], [[{ say: '' }]], [[{ say: 'x', maths: { eq: 'x/2 + 3 = 5' } }]], [[{ say: 'x', maths: { longdiv: [1, 0] } }]], [[{ say: 'x', maths: { tool: 'nope' } }]],
    [[{ say: 'x', maths: { tool: 'factor_tree', params: {} } }]], [[{ say: 'x', maths: { tool: 'worked_steps', params: { steps: [] } } }]], [[{ say: 'x', maths: { foo: 1 } }]]]
    .forEach(([steps], i) => ok(F.validate('worked_steps', { steps }).length > 0, `worked_steps refuses bad case ${i}`));
// copy in / copy out: the number comes from the question, the answer is hidden until its copy lands in the step
const WQ = { problem: 'Example 3: find the HCF of 96 and 404, then find their LCM.', steps: [
    { say: '$96=2^5\\times3$ and $404=2^2\\times101$.', maths: [{ tool: 'factor_tree', params: { n: 96 }, in: '96', out: '2^5\\times3' }, { tool: 'factor_tree', params: { n: 404 }, in: '404', out: '2^2\\times101' }] },
    { say: '$\\operatorname{LCM}=\\dfrac{38784}{4}=9696$.', maths: { eq: '4L = 38784', solve: 'L', in: '38784', out: '9696' } }] };
ok(!F.validate('worked_steps', WQ).length, `copy example valid: ${F.validate('worked_steps', WQ)}`);
const WP = F.families.worked_steps.animate.end(Object.assign({}, WQ, { at: 0 }));
frames('worked_steps', WQ, WP, 'copy example');
const at = t => F.render('worked_steps', Object.assign({}, WQ, { at: t }), { id: 'w' });
ok(/ws-fly[^>]*data-from="\.ws-s0-0"[^>]*data-to="pic-top"/.test(at(1.0)), 'the 96 flies from the question into the picture');
ok(/ws-s0-0 ws-on/.test(at(1.0)), 'the 96 is lit in the question while it is copied');
ok(/ws-d0-0 ws-wait/.test(at(3)), 'the answer for 96 is hidden while the tree works');
const outAt = 0.6 + 0.9 + F.families.factor_tree.animate.end({ n: 96, at: 0 }) + 0.3;
ok(/data-from="pic-bottom" data-to="\.ws-d0-0"/.test(at(outAt)), 'the answer for 96 flies back into the step');
ok(!/ws-wait|ws-fly/.test(at(WP)), 'nothing hidden or flying at the end');
ok(!/ws-wait|ws-fly|ws-on/.test(F.render('worked_steps', WQ, { id: 'w' })), 'the still picture is the full working');
ok(F.validate('worked_steps', { steps: [{ say: '$96=2^5\\times3$', maths: { tool: 'factor_tree', params: { n: 96 }, in: '97' } }] }).length > 0, 'refuses an in that is written nowhere');
ok(F.validate('worked_steps', { steps: [{ say: '$96=2^5\\times3$', maths: { tool: 'factor_tree', params: { n: 96 }, out: '2^5 \\times 3' } }] }).length > 0, 'refuses an out not written exactly so');
/* ---- decimals in equation_steps: × keeps two numbers apart; a decimal fraction is scaled to whole numbers, then cancelled */
{
    const fin = (t, o) => { const p = E.plan(t, o || {}), st = p.states[p.states.length - 1], side = st.L;
        return { kinds: p.moves.map(m => m.kind), top: side.terms.map(x => x.factors.map(f => f.text).join('×')).join('+'), den: side.den.map(f => f.text).join('×') }; };
    ok(fin('0.52 × 0.1').top === '0.052', '0.52 × 0.1 = 0.052 (two factors, not 0.520 and 1)');
    ok(fin('2.53 × 1000').top === '2530', '2.53 × 1000 = 2530');
    const f1 = fin('0.125/0.450');
    ok(f1.kinds[0] === 'scale' && f1.top === '5' && f1.den === '18', '0.125/0.450: scale by 1000, then cancel to 5/18');
    const f2 = fin('4554/79.2');
    ok(f2.top === '115' && f2.den === '2', '4554/79.2: scale by 10, cancel to 115/2');
    const f3 = fin('1000×4.9×2/(25×1.62)');
    ok(f3.kinds[0] === 'compute' && f3.kinds[1] === 'scale' && f3.top === '19600' && f3.den === '81', 'merge the products, scale, cancel');
    ok(fin('0.5/10', { strategy: 'decimal' }).top === '0.05', 'decimal strategy: 0.5/10 = 0.05');
    ok(fin('12/18').top === '2' && fin('12/18').den === '3', 'whole-number fractions are unchanged');
    [['0.125/0.450'], ['4554/79.2'], ['0.52 × 0.1']].forEach(([t]) => { const p = E.plan(t, {}); for (let u = 0; u <= p.moves.length; u += 0.25) ok(!/NaN|undefined/.test(E.svg(p, u, { W: 640 })), `${t} draws at ${u}`); });
}
/* ---- science arithmetic (figures-sci.js): exact powers of ten, decimal columns, squares and roots */
{
    const cl = (name, svg) => ok(!/NaN|undefined|Infinity/.test(svg), `${name}: no NaN / undefined`);
    const frames = (tool, p, name) => { const end = F.families[tool].animate.end(Object.assign({ at: 0 }, p)); ok(end > 0, `${name}: has a Play`); for (let a = 0; a <= end + 0.5; a += 0.25) cl(`${name} t=${a}`, F.render(tool, Object.assign({}, p, { at: a }), { id: 'chk' })); };
    const parts = svg => [...svg.matchAll(/data-figpart="chk:([^"]+)"/g)].map(m => m[1]);
    const ans = (tool, p) => F.families[tool].compute(p).answer;
    // writing a number in standard form
    [['0.0000058', '5.8 × 10^-6'], ['602300000000000000000000', '6.023 × 10^23'], ['4500', '4.5 × 10^3'], ['5.8', '5.8 × 10^0'], ['0.00200', '2 × 10^-3'], ['1', '1 × 10^0']]
        .forEach(([n, want]) => { ok(ans('sci_notation', { n }) === want, `sci_notation write ${n} = ${want}`); frames('sci_notation', { n }, `sci_notation ${n}`); });
    ok(F.validate('sci_notation', { n: '0' }).length > 0 && F.validate('sci_notation', { n: '1e5' }).length > 0 && F.validate('sci_notation', {}).length > 0, 'sci_notation refuses zero, e-notation in n, and nothing');
    // products, quotients, sums, differences (exact)
    [[{ op: 'mul', a: '5.2e3', b: '3e-5' }, '1.56 × 10^-1'], [{ op: 'mul', a: '6e-3', b: '1e6' }, '6 × 10^3'], [{ op: 'mul', a: '1.6e-19', b: '3e8' }, '4.8 × 10^-11'],
     [{ op: 'mul', a: '9.1e-31', b: '2e6' }, '1.82 × 10^-24'], [{ op: 'div', a: '9e8', b: '3e-2' }, '3 × 10^10'], [{ op: 'div', a: '6e-3', b: '1.03e3' }, '5.825 × 10^-6'],
     [{ op: 'div', a: '1.2e4', b: '4e2' }, '3 × 10^1'], [{ op: 'add', a: '2.5e3', b: '4e1' }, '2.54 × 10^3'], [{ op: 'add', a: '4e1', b: '2.5e3' }, '2.54 × 10^3'],
     [{ op: 'sub', a: '3e-2', b: '4e-3' }, '2.6 × 10^-2'], [{ op: 'add', a: '9e2', b: '2e2' }, '1.1 × 10^3'], [{ op: 'sub', a: '1e1', b: '9e0' }, '1 × 10^0']]
        .forEach(([p, want]) => { ok(F.validate('sci_notation', p).length === 0, `sci_notation valid ${JSON.stringify(p)}`); ok(ans('sci_notation', p) === want, `sci_notation ${p.a} ${p.op} ${p.b} = ${want} (got ${ans('sci_notation', p)})`); frames('sci_notation', p, `sci_notation ${p.op} ${p.a} ${p.b}`); });
    ok(F.validate('sci_notation', { op: 'sub', a: '3e-3', b: '4e-2' }).length > 0, 'sci_notation: a − b with a smaller than b is refused');
    ok(['number', 'result'].every(k => parts(F.render('sci_notation', { op: 'mul', a: '5.2e3', b: '3e-5', at: 20 }, { id: 'chk' })).includes(k)), 'sci_notation: parts number and result');
    ok(['number', 'point', 'result'].every(k => parts(F.render('sci_notation', { n: '0.0000058', at: 20 }, { id: 'chk' })).includes(k)), 'sci_notation write: parts number, point, result');
    // decimal columns
    [['0.213', '0.47', 'add', '0.683'], ['354.11', '353.23', 'sub', '0.88'], ['1', '0.504', 'sub', '0.496'], ['9.99', '0.02', 'add', '10.01'], ['5', '0.372', 'sub', '4.628'], ['273.15', '2.2', 'sub', '270.95'],
     ['1.041', '1', 'sub', '0.041'], ['0.6', '0.4', 'add', '1'], ['100', '0.01', 'sub', '99.99'], ['12.5', '7.75', 'add', '20.25']]
        .forEach(([a, b, op, want]) => { ok(ans('decimal_column', { a, b, op }) === want, `decimal_column ${a} ${op} ${b} = ${want}`); frames('decimal_column', { a, b, op }, `decimal_column ${a} ${op} ${b}`); });
    ok(F.validate('decimal_column', { a: '1', b: '2', op: 'sub' }).length > 0, 'decimal_column: a − b with a smaller than b is refused');
    ok(['top', 'bottom', 'point', 'answer'].every(k => parts(F.render('decimal_column', { a: '9.99', b: '0.02', at: 20 }, { id: 'chk' })).includes(k)), 'decimal_column parts');
    ok(parts(F.render('decimal_column', { a: '9.99', b: '0.02', at: 20 }, { id: 'chk' })).includes('carry'), 'decimal_column: a carry is a part');
    // the digits drawn in the answer row of a finished sum are the answer's digits
    { const svg = F.render('decimal_column', { a: '354.11', b: '353.23', op: 'sub', at: 20 }, { id: 'chk' }); ok(!/>0<\/text><text[^>]*>0<\/text><text[^>]*>0<\/text>.*fill:#1E7B4E[^>]*>8<\/text>/.test(svg.slice(svg.lastIndexOf('stroke-width="3"'))), 'decimal_column: no leading zeros in the answer row'); }
    // square roots
    [['196', '14'], ['2', '1.41'], ['0.5', '0.71'], ['19.6', '4.43'], ['1', '1'], ['2.25', '1.5'], ['16', '4'], ['9.8', '3.13'], ['0.04', '0.2'], ['50', '7.07']]
        .forEach(([n, want]) => { ok(ans('square_root', { n }) === want, `square_root ${n} = ${want} (got ${ans('square_root', { n })})`); frames('square_root', { n }, `square_root ${n}`); });
    ok(ans('square_root', { n: '0.5', places: 3 }) === '0.707', 'square_root: places 3 gives 0.707');
    ok(F.families.square_root.compute({ n: '2' }).exact === false && F.families.square_root.compute({ n: '196' }).exact === true, 'square_root: exact only for a perfect square');
    ok(F.validate('square_root', { n: '0' }).length > 0 && F.validate('square_root', { n: '1e5' }).length > 0 && F.validate('square_root', {}).length > 0, 'square_root refuses 0, e-notation and nothing');
    ok(['interval', 'answer'].every(k => parts(F.render('square_root', { n: '2', at: 20 }, { id: 'chk' })).includes(k)), 'square_root: parts');
    // writing a number in standard form: the point and the power change together, one place per step
    { const lad = F.render('sci_notation', { n: '0.002', at: 20 }, { id: 'chk' }); ['0.002', '0.02', '0.2'].forEach(v => ok(lad.includes(`>${v}<`), `sci_notation write: the ladder shows ${v}`)); ok(['−1', '−2', '−3'].every(e => lad.includes(`>${e}<`)), 'sci_notation write: the powers −1, −2, −3 appear with them');
      const mid = F.render('sci_notation', { n: '0.002', at: 1.2 }, { id: 'chk' }); ok(/×\s?10|× 10/.test(mid) && mid.includes('−1'), 'sci_notation write: the power is already changing while the first step plays'); }
}

// Exact special-angle and inverse trigonometry: no floating-point answers.
{
    const cases = [
        [0,'0','1','0'],[30,'1/2','sqrt3/2','1/sqrt3'],
        [45,'1/sqrt2','1/sqrt2','1'],[60,'sqrt3/2','1/2','sqrt3'],
        [90,'1','0',null],[120,'sqrt3/2','-1/2','-sqrt3'],
        [135,'1/sqrt2','-1/sqrt2','-1'],[150,'1/2','-sqrt3/2','-1/sqrt3'],
        [180,'0','-1','0'],[210,'-1/2','-sqrt3/2','1/sqrt3'],
        [225,'-1/sqrt2','-1/sqrt2','1'],[240,'-sqrt3/2','-1/2','sqrt3'],
        [270,'-1','0',null],[300,'-sqrt3/2','1/2','-sqrt3'],
        [315,'-1/sqrt2','1/sqrt2','-1'],[330,'-1/2','sqrt3/2','-1/sqrt3'],
        [360,'0','1','0']
    ];
    for (const [angle,sin,cos,tan] of cases) {
        for (const [fn,want] of [['sin',sin],['cos',cos],['tan',tan]]) {
            const p={fn,angle}, errs=F.validate('trig_value',p);
            if (want===null) {ok(errs.length>0 && /undefined/.test(errs.join(' ')), 'trig_value '+fn+' '+angle+' undefined');continue}
            ok(errs.length===0,'trig_value '+fn+' '+angle+' validates: '+errs);
            ok(F.compute('trig_value',p).answer===want,'trig_value '+fn+' '+angle+' exact '+want);
            for (const at of [undefined,0,1,2,3,4,5]) {
                const par={fn,angle};if(at!=null)par.at=at;
                const svg=F.render('trig_value',par,{id:'tri'});
                ok(!/NaN|undefined/.test(svg),'trig_value '+fn+' '+angle+' at '+at+' no NaN');
                ok(/viewBox="0 0 400 /.test(svg),'trig_value 400px wide');
            }
        }
    }
    const inv=[
        ['asin','0','0°'],['asin','1/2','30°'],['asin','1/sqrt2','45°'],
        ['asin','sqrt3/2','60°'],['asin','1','90°'],['asin','-1','-90°'],
        ['asin','-sqrt3/2','-60°'],['asin','-1/sqrt2','-45°'],['asin','-1/2','-30°'],
        ['acos','1','0°'],['acos','sqrt3/2','30°'],['acos','1/sqrt2','45°'],
        ['acos','1/2','60°'],['acos','0','90°'],['acos','-1/2','120°'],
        ['acos','-1/sqrt2','135°'],['acos','-sqrt3/2','150°'],['acos','-1','180°'],
        ['atan','0','0°'],['atan','1/sqrt3','30°'],['atan','1','45°'],
        ['atan','sqrt3','60°'],['atan','-sqrt3','-60°'],
        ['atan','-1','-45°'],['atan','-1/sqrt3','-30°']
    ];
    for(const [fn,value,want] of inv){
        const p={fn,value};const errors=F.validate('trig_value',p);
        ok(errors.length===0,'trig_value '+fn+' '+value+' validates: '+errors);
        if(errors.length)continue;
        ok(F.compute('trig_value',p).answer===want,'trig_value '+fn+' '+value+' => '+want);
        const svg=F.render('trig_value',Object.assign({at:5},p),{id:'inv'});
        ok(!/NaN|undefined/.test(svg),'trig_value inverse no NaN');
    }
    for(const p of [
        {fn:'sin',angle:17},{fn:'sin',angle:-30},{fn:'cos',angle:361},
        {fn:'tan',angle:90},{fn:'tan',angle:270},
        {fn:'asin',value:'2'},{fn:'acos',value:'-2'},
        {fn:'asin',value:'sqrt3/4'},{fn:'atan',value:'2'},
        {fn:'asin',angle:30,value:'1/2'},{fn:'cos',angle:30,value:'1/2'},
        {fn:'sin'},{}
    ])ok(F.validate('trig_value',p).length>0,'trig_value rejection '+JSON.stringify(p));
    for(const name of ['reference','triangle','opposite','adjacent','hypotenuse','quadrant','ratio','answer'])
        ok(F.render('trig_value',{fn:'cos',angle:60,at:5},{id:'tri'}).includes('data-figpart="tri:'+name+'"'),'trig_value part '+name);
}
// Exact unit conversions: finite decimals remain exact, repeating results stay fractions.
{
    const examples=[
        ['1','km','m','1000'],['2.5','m','cm','250'],['0.125','day','h','3'],
        ['1','year','day','365'],['36','km/h','m/s','10'],['1','km/h','m/s','5/18'],
        ['10','m/s','km/h','36'],['1','kg','g','1000'],['1','kJ','J','1000'],
        ['1','cm','mm','10'],['1','t','g','1000000'],['1','min','s','60'],
        ['0.001','m','mm','1'],['-2.5','h','min','-150'],['1','mm','km','0.000001'],
        ['0','km','cm','0']
    ];
    for(const [value,from,to,want] of examples){
        const p={value,from,to},errors=F.validate('unit_convert',p);
        ok(errors.length===0,'unit_convert '+value+' '+from+' => '+to+' validates: '+errors);
        if(errors.length)continue;
        ok(F.compute('unit_convert',p).answer===want,'unit_convert '+value+' '+from+' => '+to+' = '+want+' got '+F.compute('unit_convert',p).answer);
        for(const at of [undefined,0,1,2,3,4,5,10]){
            const q={value,from,to};if(at!=null)q.at=at;
            const svg=F.render('unit_convert',q,{id:'unit'});
            ok(!/NaN|undefined/.test(svg),'unit_convert '+from+' => '+to+' at '+at+' no NaN');
            ok(/viewBox="0 0 400 /.test(svg),'unit_convert 400px wide');
        }
    }
    for(const p of [
        {value:'2',from:'m',to:'s'}, {value:'1',from:'km/h',to:'kg'},
        {value:'12',from:'unknown',to:'m'}, {value:'2e3',from:'m',to:'cm'},
        {value:'1.2.3',from:'m',to:'cm'},{value:'1',from:'m',to:'bogus'},
        {value:'1',from:'m'}, {from:'m',to:'cm'}, {}
    ])ok(F.validate('unit_convert',p).length>0,'unit_convert rejects '+JSON.stringify(p));
    const svg=F.render('unit_convert',{value:'36',from:'km/h',to:'m/s',at:10},{id:'unit'});
    for(const part of ['input','factor','cancellation','answer'])
        ok(svg.includes('data-figpart="unit:'+part+'"'),'unit_convert part '+part);
    ok(F.compute('unit_convert',{value:'0.000000001',from:'km',to:'m'}).display.includes('× 10'),'unit_convert optional exact scientific notation');
}

// Moving constructions: inspect what is actually drawn, including inherited
// visibility. Hidden answer markup does not count as an answer at the end.
{
    const scan = svg => {
        const stack = [], drawn = [];
        for (const m of svg.matchAll(/<(\/?)([\w:-]+)([^>]*)>/g)) {
            if (m[1]) { stack.pop(); continue; }
            const attrs = Object.fromEntries([...m[3].matchAll(/([\w:-]+)="([^"]*)"/g)].map(a => [a[1], a[2]]));
            const ownOpacity = Number(attrs.opacity == null ? (attrs.style || '').match(/(?:^|;)opacity:([\d.]+)/)?.[1] ?? 1 : attrs.opacity);
            const parent = stack[stack.length - 1];
            const item = { tag: m[2], attrs, opacity: ownOpacity * (parent ? parent.opacity : 1),
                parts: [...(parent ? parent.parts : []), ...(attrs['data-figpart'] ? [attrs['data-figpart'].split(':').pop()] : [])],
                transforms: [...(parent ? parent.transforms : []), ...(attrs.transform ? [attrs.transform] : [])] };
            if (item.tag === 'text') item.text = svg.slice(m.index + m[0].length).split('</text>')[0];
            if (['text', 'line', 'rect', 'path', 'circle'].includes(item.tag)) drawn.push(item);
            if (!/\/\s*$/.test(m[3])) stack.push(item);
        }
        return drawn;
    };
    const render = (tool, p, at) => scan(F.render(tool, { ...p, at }, { id: 'motion' }));
    const visible = (items, part) => items.filter(v => v.parts.includes(part) && v.opacity > 0.99);
    const text = (items, part) => visible(items, part).filter(v => v.tag === 'text').map(v => v.text).join(' ');
    const end = (tool, p) => F.families[tool].animate.end({ ...p, at: 0 });
    // The shared maths text: a fraction has a bar as wide as its wider part, a root carries its sign and overline, a minus sits on the bar.
    {
        const RK = F.sci.R, drawn = (n, size = 24) => scan('<svg>' + RK.draw(n, 10, 60, size, '#000', 1).svg + '</svg>');
        const neg = drawn(RK.exact('-sqrt2/2'));
        ok(neg.filter(v => v.tag === 'path').length === 1 && neg.filter(v => v.tag === 'text').map(v => v.text).join('') === '22' && neg.filter(v => v.tag === 'line').length === 2, 'rich: -√2/2 is a minus, a bar, a root sign and two 2s');
        const f = RK.frac(RK.exact('sqrt3'), RK.t('2')), bar = drawn(f).find(v => v.tag === 'line'), barW = Number(bar.attrs.x2) - Number(bar.attrs.x1);
        ok(barW >= RK.measure(RK.exact('sqrt3'), 24).w, 'rich: the bar is at least as wide as the root above it');
        ok(RK.measure(RK.exact('1/sqrt2'), 24).w > RK.measure(RK.exact('1/2'), 24).w, 'rich: 1/√2 is wider than 1/2');
        for (const x of ['0', '1', '-1/2', 'sqrt3', '-1/sqrt3', '1/sqrt2', '3/4', '√2/2']) ok(!/NaN|undefined/.test(RK.draw(RK.exact(x), 0, 40, 20, '#000', 1).svg), 'rich: ' + x + ' draws');
    }
    for (const e of ['-1/sqrt2', '3/4', '1/sqrt3', '10^-3', 'x^2/3', 'sqrt3', '√3/2', '2^(n+1)']) {
        ok(F.validate('math_expr', { expr: e }).length === 0 && !/NaN|undefined/.test(F.render('math_expr', { expr: e })), 'math_expr ' + e);
        ok(scan(F.render('math_expr', { expr: e }, { id: 'me' })).every(v => v.parts.includes('expression') || v.tag === 'rect'), 'math_expr: every mark belongs to the expression');
    }
    for (const e of ['a/b/c', '', '1//2', 'sqrt', '3 +4']) ok(F.validate('math_expr', { expr: e }).length > 0, 'math_expr rejects ' + JSON.stringify(e));
    // Trig: the copy of the circle's triangle keeps its proportions (tan² θ = 1/3, 1, 3) and lands where the reference triangle is.
    for (const [angle, squaredRatio] of [[30, 1/3], [45, 1], [60, 3]]) {
        const p = { fn: 'sin', angle }, items = render('trig_value', p, end('trig_value', p));
        const group = items.find(v => v.parts.includes('triangle')), m = /scale\(([-\d.]+) ([-\d.]+)\)/.exec(group.transforms.join(' '));
        const lines = items.filter(v => v.tag === 'line' && v.parts.includes('triangle')), a = lines[0].attrs, o = lines[1].attrs;   // adjacent, opposite, hypotenuse
        const width = Math.abs((Number(a.x2) - Number(a.x1)) * Number(m[1])), height = Math.abs((Number(o.y1) - Number(o.y2)) * Number(m[2]));
        ok(Math.abs(height * height / (width * width) - squaredRatio) < 0.003, `trig ${angle}: drawn legs in proportion`);
        ok(items.some(v => v.tag === 'circle' && v.attrs.pathLength === '360' && v.parts.includes('point')), `trig ${angle}: swept angle arc`);
    }
    const trigCases = [{ fn: 'cos', angle: 135 }, { fn: 'sin', angle: 60 }, { fn: 'asin', value: '1/2' },
        { fn: 'acos', value: '-1/2' }, { fn: 'atan', value: '-sqrt3' }, { fn: 'sin', angle: 0 }, { fn: 'cos', angle: 90 }, { fn: 'tan', angle: 210 }];
    for (const p of trigCases) {
        const finish = end('trig_value', p), final = render('trig_value', p, finish), want = p.value != null ? F.compute('trig_value', p).answer : p.fn + '(' + p.angle + '°)';
        ok(text(final, 'answer').includes(want), `trig ${JSON.stringify(p)}: answer visible at advertised end`);
        if (/sqrt/.test(F.compute('trig_value', p).answer + (p.value || ''))) ok(visible(final, 'answer').some(v => v.tag === 'path'), `trig ${JSON.stringify(p)}: a root sign is drawn, not typed`);
        ok(!text(render('trig_value', p, 0), 'answer'), `trig ${JSON.stringify(p)}: answer waits for working`);
        const defaultFrame = scan(F.render('trig_value', p, { id: 'motion' }));
        ok(text(defaultFrame, 'answer') === text(final, 'answer'), 'trig default frame is completed');
        for (let at = 0; at <= finish; at += 0.2) {
            const svg = F.render('trig_value', { ...p, at }, { id: 'motion' });
            ok(!/NaN|undefined|Infinity/.test(svg), `trig ${JSON.stringify(p)} at ${at}: finite`);
        }
        ok(final.every(v => v.parts.length), 'trig: every drawn primitive belongs to a part');
        ok(final.filter(v => v.tag === 'text').every(v => v.attrs.textLength && v.attrs.lengthAdjust === 'spacingAndGlyphs'), 'trig: every text has a fixed slot');
    }
    // The triangle is borrowed from the circle: it leaves the circle's legs behind as a dashed ghost, then the values fly into the ratio.
    {
        const p = { fn: 'cos', angle: 135 }, tri = at => render('trig_value', p, at).find(v => v.parts.includes('triangle')).transforms.join(' ');
        ok(tri(3.8) !== tri(4.4) && tri(4.4) !== tri(5.0), 'trig: the triangle glides out of the circle');
        ok(render('trig_value', p, 6).some(v => v.tag === 'line' && v.parts.includes('adjacent') && v.attrs['stroke-dasharray'] && v.opacity > 0.3), 'trig: the circle keeps a dashed ghost of the copied triangle');
        const flyers = at => render('trig_value', p, at).filter(v => v.tag === 'text' && v.parts.includes('value')).map(v => v.attrs.x).join();
        ok(flyers(7.2) !== flyers(7.8) && flyers(7.8) !== flyers(8.6), 'trig: the side values fly from the triangle into the fraction');
        ok(render('trig_value', p, 7.4).some(v => v.tag === 'text' && v.parts.includes('ratio') && /opposite|adjacent|hypotenuse/.test(v.text)), 'trig: the ratio is first written in words');
    }
    // The standard textbook forms are kept (1/√2, 1/√3): nothing is rationalised, and the answer is the ratio of the sides.
    for (const [p, answer] of [[{ fn: 'cos', angle: 135 }, '-1/sqrt2'], [{ fn: 'tan', angle: 30 }, '1/sqrt3'], [{ fn: 'sin', angle: 45 }, '1/sqrt2'], [{ fn: 'sin', angle: 60 }, 'sqrt3/2'], [{ fn: 'tan', angle: 60 }, 'sqrt3']]) {
        ok(F.compute('trig_value', p).answer === answer, `trig ${JSON.stringify(p)}: textbook form ${answer}`);
        const final = render('trig_value', p, end('trig_value', p));
        ok(!visible(final, 'ratio').some(v => v.tag === 'text' && v.text === '×'), `trig ${JSON.stringify(p)}: no rationalising rows`);
        ok(end('trig_value', p) < 11, `trig ${JSON.stringify(p)}: no extra steps`);
    }
    for (const v of ['sqrt2/2', '√3/3', '-sqrt2/2']) ok(F.validate('trig_value', { fn: 'asin', value: v }).length === 0 || F.validate('trig_value', { fn: 'acos', value: v }).length === 0 || F.validate('trig_value', { fn: 'atan', value: v }).length === 0, `inverse accepts the rationalised spelling ${v}`);
    const circle = render('trig_value', { fn: 'cos', angle: 135 }, 8);
    ok(visible(circle, 'circle').some(v => v.tag === 'circle'), 'cos 135: actual unit circle');
    ok(text(circle, 'quadrant').includes('II · x −, y + · cos is negative'), 'cos 135: quadrant supplies the sign');
    const rotations = at => render('trig_value', { fn: 'cos', angle: 135 }, at).find(v => v.tag === 'line' && v.parts.includes('point')).transforms.join(' ');
    ok(rotations(0.5) !== rotations(1.3) && rotations(1.3) !== rotations(2.1), 'trig: radius and point move during the sweep');
    ok(render('trig_value', { fn: 'asin', value: '1/2' }, 1).some(v => v.tag === 'line' && v.parts.includes('circle') && v.attrs['stroke-dasharray']), 'inverse: the known value is marked on the circle before the angle is read');
    const conversions = [
        [{ value: '72', from: 'km/h', to: 'm/s' }, '4 × 5 = 20', '20 m/s'],
        [{ value: '3', from: 'year', to: 's' }, '3 × 365 × 24 × 60 × 60 = 94,608,000', '94,608,000 s'],
        [{ value: '1', from: 's', to: 'year' }, '1 ÷ 60 ÷ 60 ÷ 24 ÷ 365 = 1/31,536,000', '1/31,536,000 year'],
        [{ value: '10', from: 'm/s', to: 'km/h' }, '2 × 18 = 36', '36 km/h'],
        [{ value: '0.123456', from: 'm', to: 'm' }, '0.123456 = 0.123456', '0.123456 m'],
        [{ value: '-2.5', from: 'h', to: 'min' }, '-2.5 × 60 = -150', '-150 min'],
        [{ value: '9007199254740993', from: 'km', to: 'm' }, '9007199254740993 × 1000 = 9,007,199,254,740,993,000', '9,007,199,254,740,993,000 m'],
        [{ value: '0', from: 'year', to: 's' }, '0 × 365 × 24 × 60 × 60 = 0', '0 s']
    ];
    for (const [p, arithmetic, answer] of conversions) {
        const finish = end('unit_convert', p), final = render('unit_convert', p, finish);
        const arithText = text(final, 'arithmetic'), engineText = visible(final, 'cancellation').filter(v => v.tag === 'text').map(v => v.text).join('').replace(/\s/g, '');
        if (arithText) ok(arithText.endsWith(arithmetic), `units ${p.from} → ${p.to}: exact arithmetic line ${arithmetic}`);
        else if (!answer.includes('/')) ok(engineText.includes(answer.split(' ')[0].replace(/,/g, '').replace('-', '').replace('.', '')) || engineText.includes(answer.split(' ')[0].replace(/,/g, '')), `units ${p.from} → ${p.to}: the shared engine ends on ${answer}`);
        ok(text(final, 'answer').includes(answer), `units ${p.from} → ${p.to}: answer visible at advertised end`);
        ok(!text(render('unit_convert', p, 0), 'answer'), 'units: answer follows working');
        ok(final.every(v => v.parts.length), 'units: every drawn primitive belongs to a part');
        ok(final.filter(v => v.tag === 'text' && !v.parts.includes('cancellation')).every(v => v.attrs.textLength && v.attrs.lengthAdjust === 'spacingAndGlyphs'), 'units: every text has a fixed slot (the shared equation engine draws its own)');
        for (let at = 0; at <= finish; at += 0.2) ok(!/NaN|undefined|Infinity/.test(F.render('unit_convert', { ...p, at }, { id: 'motion' })), `units ${p.from} → ${p.to} at ${at}: finite`);
    }
    const speed = conversions[0][0];
    const before = render('unit_convert', speed, 1.6), pairing = render('unit_convert', speed, 1.9);
    ok(!before.some(v => v.parts.includes('cancellation')), 'units: no cancellation until factor arrives');
    const strikes = pairing.filter(v => v.tag === 'line' && v.parts.includes('cancellation') && v.opacity > 0);
    ok(strikes.length === 2 && strikes[0].opacity === strikes[1].opacity, 'units: both units of a pair are struck together');
    ok(strikes.length === 2 && strikes[0].stroke === strikes[1].stroke, 'units: a pair shares one colour');
    const finalSpeed = render('unit_convert', speed, end('unit_convert', speed));
    ok(finalSpeed.filter(v => v.tag === 'line' && v.parts.includes('cancellation') && v.attrs['stroke-width'] === '3').length >= 4, 'speed: the unit strikes stay');
    ok(visible(render('unit_convert', speed, 7), 'cancellation').some(v => v.tag === 'text' && /^(72|1000|3600)$/.test(v.text.trim())), 'speed: the numbers are then cancelled by the shared equation engine (72 × 1000 / 3600)');
    const factorX = at => render('unit_convert', speed, at).find(v => v.tag === 'text' && v.parts.includes('factor')).transforms.join(' ');
    ok(factorX(1) !== factorX(1.3) && factorX(1.3) !== factorX(1.6), 'units: factor glides into its fixed slot');
    const engineFrames = at => render('unit_convert', speed, at).filter(v => v.parts.includes('cancellation') && v.tag === 'text').map(v => v.text + v.attrs.x + v.attrs.y).join('|');
    ok(engineFrames(5.5) !== engineFrames(7.5) && engineFrames(7.5) !== engineFrames(9.5), 'units: the numbers cancel by the shared engine over time');
    for (const tool of ['trig_value', 'unit_convert']) {
        const p = tool === 'trig_value' ? trigCases[0] : speed, family = F.families[tool];
        const declared = String(family.parts).split(',').map(v => v.trim());
        ok(family.animate.param === 'at' && family.animate.scroll === true, `${tool}: keeps scroll animation`);
        ok(render(tool, p, end(tool, p)).every(v => v.parts.every(part => declared.includes(part))), `${tool}: all drawn parts are declared`);
    }
}

// formula_sub: formula first, then the same formula with the values put in (colour-matched, values drop in one by one)
{
    const fam = F.families.formula_sub;
    const dot = { lhs: 'A·B', title: 'Scalar product from components', tokens: ['A_x', 'B_x', '+', 'A_y', 'B_y'],
        vars: [{ sym: 'A_x', val: '1' }, { sym: 'B_x', val: '1' }, { sym: 'A_y', val: '1' }, { sym: 'B_y', val: '-1' }] };
    const cases = [dot,
        { lhs: 'v', tokens: ['u', '+', 'a', 't'], vars: [{ sym: 'u', val: '2' }, { sym: 'a', val: '-1.5' }, { sym: 't', val: '4' }] },
        { lhs: 'cos θ', tokens: ['A_x', 'B_x', '/', 'AB'], vars: [{ sym: 'A_x', val: 'sqrt2/2' }, { sym: 'B_x', val: '3/4' }, { sym: 'AB', val: '5' }] }];
    cases.forEach((c, i) => { ok(F.validate('formula_sub', c).length === 0, `formula_sub case ${i} validates`); frames('formula_sub', c, 4, `formula_sub ${i}`); });
    ok(fam.animate.param === 'at' && fam.animate.scroll === true, 'formula_sub: keeps scroll animation');
    const draw = at => F.render('formula_sub', Object.assign({}, dot, { at }), { id: 't' });
    const texts = svg => (svg.match(/>([^<]+)<\/text>/g) || []).join('');
    ok(texts(draw(0.9)).includes('x') && !texts(draw(0.9)).includes('>(</text>'), 'formula_sub: values are not shown before they drop');
    ok(texts(draw(4.9)).includes('>(</text>') && !texts(draw(0.9)).includes('>(</text>'), 'formula_sub: a negative value is bracketed once it has dropped');
    const colours = svg => new Set((svg.match(/fill:(#[0-9A-Fa-f]{6})/g) || []));
    ok(colours(draw(4.9)).size >= 3, 'formula_sub: symbols are colour-coded');
    ok(F.validate('formula_sub', { tokens: ['x'], vars: [{ sym: 'y', val: '1' }] }).length > 0, 'formula_sub: an unused var is rejected');
    ok(F.validate('formula_sub', { tokens: ['x'], vars: [{ sym: 'x', val: 'abc' }] }).length > 0, 'formula_sub: a bad value is rejected');
    ok(F.validate('formula_sub', { tokens: ['x', '+', '1'], vars: [{ sym: 'x', val: '2' }, { sym: 'x', val: '3' }] }).length > 0, 'formula_sub: a symbol listed twice is rejected');
    // powers and constants: V = π r² h
    const cyl = { lhs: 'V', tokens: ['π', 'r^2', 'h'], vars: [{ sym: 'π', val: 'π' }, { sym: 'r', val: '2' }, { sym: 'h', val: '3' }] };
    ok(F.validate('formula_sub', cyl).length === 0, 'formula_sub: power and π validate: ' + F.validate('formula_sub', cyl));
    frames('formula_sub', cyl, 4, 'formula_sub cylinder');
    ok(F.validate('formula_sub', { tokens: ['r^2'], vars: [{ sym: 'q', val: '2' }] }).length > 0, 'formula_sub: a power of an unknown symbol is rejected');
    ok(texts(F.render('formula_sub', Object.assign({}, cyl, { at: 9 }), { id: 't' })).includes('>(</text>'), 'formula_sub: a value with a power is bracketed');
    // stacked fractions and roots: R = u² sin2θ / g, T = 2π √(l/g)
    const rng = { lhs: 'R', tokens: [{ frac: [['u^2', 'S'], ['g']] }], vars: [{ sym: 'u', val: '20' }, { sym: 'S', val: '1/2' }, { sym: 'g', val: '10' }] };
    const per = { lhs: 'T', tokens: ['2', 'π', { sqrt: [{ frac: [['l'], ['g']] }] }], vars: [{ sym: 'π', val: 'π' }, { sym: 'l', val: '4' }, { sym: 'g', val: '10' }] };
    [rng, per].forEach((c, i) => { ok(F.validate('formula_sub', c).length === 0, `formula_sub fraction case ${i}: ${F.validate('formula_sub', c)}`); frames('formula_sub', c, 4, `formula_sub fraction ${i}`); });
    const grp = { lhs: 'd', tokens: [{ group: [{ frac: [['S', '−', 's'], ['2']] }], pow: 2 }, '+', { group: ['S', '+', 's'], pow: 2 }], vars: [{ sym: 'S', val: '5' }, { sym: 's', val: '3' }] };
    ok(F.validate('formula_sub', grp).length === 0, 'formula_sub: bracketed groups with a power validate: ' + F.validate('formula_sub', grp));
    frames('formula_sub', grp, 5, 'formula_sub group');
    ok(F.validate('formula_sub', { tokens: [{ group: [], pow: 2 }], vars: [{ sym: 'x', val: '1' }] }).length > 0, 'formula_sub: an empty group is rejected');
    ok(F.validate('formula_sub', { tokens: [{ frac: [['x'], []] }], vars: [{ sym: 'x', val: '1' }] }).length > 0, 'formula_sub: an empty fraction side is rejected');
    ok(F.validate('formula_sub', { tokens: [{ frac: [['x'], ['y']] }], vars: [{ sym: 'x', val: '1' }] }).length === 0, 'formula_sub: a symbol in the fraction need not be listed (y is an operator token)');
    ok(F.validate('formula_sub', { tokens: [{ frac: [['x'], ['x']] }], vars: [{ sym: 'z', val: '1' }] }).length > 0, 'formula_sub: an unused var in a fraction is rejected');
    ok(F.render('formula_sub', Object.assign({}, rng, { at: 9 }), { id: 't' }).split('data-figpart="t:values"').length > 3, 'formula_sub: a fraction drops its values');
}

// calc_lines: a calculation worked line by line; every line must keep the value of the first (exact rationals)
{
    const good = [{ lhs: 'A·B', lines: ['1×1 + 1×(−1)', '1 − 1', '0'] }, { lhs: 'R₂', unit: 'm', lines: ['50 × 1/(1/2)', '50 × 2', '100'] },
        { lines: ['(3/4) + (1/4)', '4/4', '1'] }, { lines: ['2.5 × 60', '150'] }, { lines: ['−3 × (−4)', '12'] }, { lines: ['(1)(−1) + 2', '1'] }];
    good.forEach((c, i) => { ok(F.validate('calc_lines', c).length === 0, `calc_lines good case ${i} validates: ${F.validate('calc_lines', c)}`); frames('calc_lines', c, 4 + 1.2 * c.lines.length, `calc_lines ${i}`); });
    const pi = [{ lhs: 'V', unit: 'm³', lines: ['π × 2^2 × 3', 'π × 4 × 3', '12π'] }, { lines: ['(1/3) × π × 3^2 × 2', '6π'] }, { lines: ['(2π)^2', '4π^2'] }];
    pi.forEach((c, i) => { ok(F.validate('calc_lines', c).length === 0, `calc_lines π/power case ${i} validates: ${F.validate('calc_lines', c)}`); frames('calc_lines', c, 6, `calc_lines pi ${i}`); });
    [{ lines: ['π × 2', '2'] }, { lines: ['π + 1', '1'] }, { lines: ['2^5', '32'] }, { lines: ['π × 2^2', '2π'] }].forEach((c, i) => ok(F.validate('calc_lines', c).length > 0, `calc_lines π/power bad case ${i} is refused`));
    [{ lines: ['√25 × 2', '5 × 2', '10'] }, { lines: ['√(9/4) + 1', '3/2 + 1', '5/2'] }, { lines: ['√(3^2 + 4^2)', '√(9 + 16)', '√25', '5'] }].forEach((c, i) => { ok(F.validate('calc_lines', c).length === 0, `calc_lines sqrt case ${i}: ${F.validate('calc_lines', c)}`); frames('calc_lines', c, 6, `calc_lines sqrt ${i}`); });
    [{ lines: ['√2', '1.41'] }, { lines: ['√5 × 2', '2'] }, { lines: ['√(−4)', '2'] }].forEach((c, i) => ok(F.validate('calc_lines', c).length > 0, `calc_lines sqrt bad case ${i} is refused`));
    const bad = [{ lines: ['1+1', '3'] }, { lines: ['1/0', '1'] }, { lines: ['2x', '2'] }, { lines: ['1'] }, { lines: ['(1+1', '2'] }, { lines: ['2×(−1)', '2'] }];
    bad.forEach((c, i) => ok(F.validate('calc_lines', c).length > 0, `calc_lines bad case ${i} is refused`));
    ok(F.families.calc_lines.animate.scroll === true, 'calc_lines: keeps scroll animation');
    const draw = at => F.render('calc_lines', Object.assign({}, good[0], { at }), { id: 't' });
    ok(!draw(0.2).includes('data-figpart="t:answer"') && draw(9).includes('data-figpart="t:answer"'), 'calc_lines: the answer box comes last');
}

// derive_steps: a chain of equations written in a small LaTeX subset, new parts marked, last line boxed
{
    const chain = [{ eq: '\\frac{dv}{dt}=-kv^{2}' }, { eq: '\\frac{dv}{v^{2}}=-k\\,dt', op: 'separate' }, { eq: '\\int_{u}^{v}\\frac{dv}{v^{2}}=-k\\int_{0}^{t}dt', op: 'integrate' },
        { eq: '-\\frac{1}{v}+\\frac{1}{u}=-kt', op: 'limits' }, { eq: 'v=\\frac{u}{1+kut}', op: 'solve' }];
    const cases = [{ lines: chain }, { lines: [{ eq: '(a+b)^{3}' }, { eq: 'a^{3}+3a^{2}b+3ab^{2}+b^{3}', op: 'expand' }] },
        { lines: [{ eq: 'x=\\frac{-b\\pm\\sqrt{b^{2}-4ac}}{2a}' }, { eq: '\\theta=\\sin^{-1}x', op: 'invert' }] },
        { lines: [{ eq: '\\int x^{2}dx' }, { eq: '\\frac{x^{3}}{3}+C', op: 'integrate' }] }];
    cases.forEach((c, i) => { ok(F.validate('derive_steps', c).length === 0, `derive_steps case ${i}: ${F.validate('derive_steps', c)}`); frames('derive_steps', c, 8, `derive_steps ${i}`); });
    [{ lines: [{ eq: 'a=' }] }, { lines: [{ eq: 'a' }, { eq: '\\frac{a' }] }, { lines: [{ eq: 'a' }, { eq: '\\foo{a}' }] }, { lines: [{ eq: 'a' }, { eq: 'b', op: 'a very long operation label' }] },
        { lines: [{ eq: 'a' }, { eq: 'x'.repeat(95) }] }, { lines: [{ eq: 'a' }, { eq: 'b#' }] }].forEach((c, i) =>
        ok(i === 0 ? F.validate('derive_steps', c).length === 1 : F.validate('derive_steps', c).length > 0, `derive_steps bad case ${i}`));
    const vecs = { lines: [{ eq: '\\mathbf{A}\\cdot\\mathbf{B}=AB\\cos\\theta' }, { eq: '\\vec{r}=r\\hat{r}', op: 'resolve' }, { eq: '\\dot{\\theta}=\\omega', op: 'rate' }, { eq: '\\text{speed}=\\frac{d}{t}', op: 'define' }] };
    ok(F.validate('derive_steps', vecs).length === 0, 'derive_steps: bold, vec, hat, dot and text validate: ' + F.validate('derive_steps', vecs));
    frames('derive_steps', vecs, 8, 'derive_steps accents');
    const draw = at => F.render('derive_steps', { lines: chain, at }, { id: 't' });
    ok(!draw(0.2).includes('data-figpart="t:answer"') && draw(9).includes('data-figpart="t:answer"'), 'derive_steps: the result box comes last');
    ok(draw(2.6).includes('separate') && !draw(0.2).includes('separate'), 'derive_steps: an operation label comes in with its line');
    ok(F.families.derive_steps.animate.scroll === true, 'derive_steps: keeps scroll animation');
}

// frac_pq: any expression over any expression; R.parse writes a formula given as text
{
    const cases = [{ p: 'a + b − c', q: 'd × e' }, { lhs: 'R₂/R₁', p: 'sin 2θ_2', q: 'sin 2θ_1', steps: [{ p: 'sin 90°', q: 'sin 30°' }, { p: '1', q: '\\frac{1}{2}' }] },
        { lhs: 'cos θ', p: 'A·B', q: '|A| × |B|', pcolor: '#2F5BB7', qcolor: '#B7791F' }, { p: '-b ± √(b^2 − 4ac)', q: '2a' }, { lhs: 'tan φ', p: 'v_0 sin θ', q: 'u + v_0 cos θ', names: false }];
    cases.forEach((c, i) => { ok(F.validate('frac_pq', c).length === 0, `frac_pq case ${i}: ${F.validate('frac_pq', c)}`); frames('frac_pq', c, 0.4 + 1.6 * (1 + (c.steps || []).length), `frac_pq ${i}`); });
    [{ p: '', q: 'x' }, { p: 'x', q: '' }, { p: 'x', q: 'y', steps: [1, 2, 3, 4].map(() => ({ p: 'a', q: 'b' })) }, { p: 'x_{', q: 'y' }, { p: '\\foo{x}', q: 'y' }, { p: 'x', q: 'y', pcolor: 'red' }, { p: 'x'.repeat(61), q: 'y' }].forEach((c, i) =>
        ok(F.validate('frac_pq', c).length > 0, `frac_pq bad case ${i} is refused`));
    const draw = at => F.render('frac_pq', { p: 'a + b', q: 'c', at }, { id: 't' });
    ok(draw(0.2).includes('numerator') && !draw(0.2).includes(':denominator') === false, 'frac_pq: has numerator and denominator parts');
    ok(F.families.frac_pq.animate.scroll === true, 'frac_pq: keeps scroll animation');
    const dot = F.mathtext.parse('A·B');
    ok(F.mathtext.measure(dot, 20).w > 0 && JSON.stringify(dot).includes('●'), 'R.parse: the dot is a round dot');
    ok(!F.render('frac_pq', cases[3], { id: 't' }).includes('NaN'), 'frac_pq: a root over a number draws');
}

// frac_div: a fraction over a fraction, flipped, moved up as a product, multiplied across, simplified
{
    const cases = [['1', '1/2', '2'], ['3/4', '5/6', '9/10'], ['2', '1/3', '6'], ['1/2', '3', '1/6'], ['6', '4', '3/2'], ['5/8', '5/8', '1'], ['12/5', '4/15', '9']];
    cases.forEach(([n, d, want], i) => {
        const p = { n, d, lhs: 'x' };
        ok(F.validate('frac_div', p).length === 0, `frac_div ${n} / ${d} validates`);
        ok(F.families.frac_div.compute(p).value === want, `frac_div ${n} / ${d} = ${want}, got ${F.families.frac_div.compute(p).value}`);
        frames('frac_div', p, 7.4, `frac_div ${i}`);
    });
    ['0', '1/0', 'x', '1.5', '1000'].forEach(v => ok(F.validate('frac_div', { n: '1', d: v }).length > 0, `frac_div refuses "${v}"`));
    ok(F.families.frac_div.animate.scroll === true, 'frac_div: keeps scroll animation');
    const draw = at => F.render('frac_div', { n: '1', d: '1/2', at }, { id: 't' });
    ok(!draw(0.1).includes('data-figpart="t:answer"') && draw(9).includes('data-figpart="t:answer"'), 'frac_div: the answer comes last');
}

console.log(`Maths tools: ${pass} checks pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
