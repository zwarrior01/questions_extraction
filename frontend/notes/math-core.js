/* Math engine: small tools that show their working, built up class by class (Class 6 first).
   Every tool returns a record {tool, params, value, summary, steps, layout}. A step can carry `uses`: the full record
   of a simpler tool it called ("how?" in the view), so a hard tool is literally made of easy ones:
       fraction_add → lcm → prime_factors → divide → subtract
   No drawing here (math-view.js draws records); runs unchanged in the browser and in Node.

   QXMath.run(tool, params)   → record (throws on bad params)
   QXMath.solve(plan)         → a word problem as a chain of tool calls; "$id" refers to an earlier step's value
   QXMath.catalog({grade})    → tool definitions for an LLM prompt
   QXMath.toText(record)      → the working as plain text (LLM checks, CLI) */
(function (root) {
    'use strict';

    const TOOLS = {};
    const MAX = 999999999;   // Class 6 works up to crores

    /* ---------- places and small helpers ---------- */
    const PLACE = ['ones', 'tens', 'hundreds', 'thousands', 'ten thousands', 'lakhs', 'ten lakhs', 'crores', 'ten crores'];
    const PLACE_ONE = ['one', 'ten', 'hundred', 'thousand', 'ten thousand', 'lakh', 'ten lakh', 'crore', 'ten crore'];
    const place = p => PLACE[p] || `10^${p} place`;
    const placeOne = p => PLACE_ONE[p] || `10^${p}`;
    const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
    const digitsOf = n => String(n).split('').reverse().map(Number);   // ones first: digitsOf(478) = [8, 7, 4]
    const gcd = (a, b) => { while (b) [a, b] = [b, a % b]; return a; };
    const times = list => list.join(' × ');
    const frac = f => `\\dfrac{${f.n}}{${f.d}}`;
    const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

    /* ---------- parameter types ---------- */
    function asWhole(v) {
        if (typeof v === 'string' && /^\s*\d+\s*$/.test(v)) v = Number(v);
        return Number.isInteger(v) ? v : NaN;
    }
    function asFrac(v) {
        if (typeof v === 'string') {
            const m = v.match(/^\s*(\d+)\s*\/\s*(\d+)\s*$/), w = v.match(/^\s*(\d+)\s*$/);
            return m ? { n: Number(m[1]), d: Number(m[2]) } : w ? { n: Number(w[1]), d: 1 } : null;
        }
        if (Array.isArray(v) && v.length === 2) return { n: asWhole(v[0]), d: asWhole(v[1]) };
        if (v && typeof v === 'object' && 'n' in v && 'd' in v) return { n: asWhole(v.n), d: asWhole(v.d) };
        if (Number.isInteger(v)) return { n: v, d: 1 };
        return null;
    }
    const TYPES = {
        any: { read: v => v, check: () => null },   // a tool's own validate() checks it (quantities, units, formulas)
        whole: {
            read: asWhole,
            check: (v, s, k) => Number.isNaN(v) ? `${k} must be a whole number`
                : v < (s.min ?? 0) ? `${k} must be at least ${s.min ?? 0}` : v > (s.max ?? MAX) ? `${k} must be at most ${s.max ?? MAX}` : null
        },
        wholes: {
            read: v => Array.isArray(v) ? v.map(asWhole) : null,
            check: (v, s, k) => !v ? `${k} must be a list of whole numbers`
                : v.length < (s.count?.[0] ?? 2) || v.length > (s.count?.[1] ?? 5) ? `${k} needs ${s.count?.[0] ?? 2} to ${s.count?.[1] ?? 5} numbers`
                : v.map((x, i) => TYPES.whole.check(x, s, `${k}[${i}]`)).find(Boolean) || null
        },
        fraction: {
            read: asFrac,
            check: (v, s, k) => !v || Number.isNaN(v.n) || Number.isNaN(v.d) ? `${k} must be a fraction like "3/4"`
                : v.d === 0 ? `${k} cannot have denominator 0` : v.n > MAX || v.d > MAX ? `${k} is too large` : null
        },
        fractions: {
            read: v => Array.isArray(v) ? v.map(asFrac) : null,
            check: (v, s, k) => !v ? `${k} must be a list of fractions`
                : v.length < (s.count?.[0] ?? 2) || v.length > (s.count?.[1] ?? 3) ? `${k} needs ${s.count?.[0] ?? 2} to ${s.count?.[1] ?? 3} fractions`
                : v.map((x, i) => TYPES.fraction.check(x, s, `${k}[${i}]`)).find(Boolean) || null
        }
    };

    function readParams(tool, params) {
        const t = TOOLS[tool];
        if (!t) return { errors: [`unknown math tool "${tool}"`] };
        const out = {}, errors = [];
        for (const [k, s] of Object.entries(t.params)) {
            const raw = (params || {})[k];
            if (raw === undefined) { if (s.required) errors.push(`${k} is required`); continue; }
            const v = TYPES[s.type].read(raw);
            const e = TYPES[s.type].check(v, s, k);
            if (e) errors.push(e); else out[k] = v;
        }
        for (const k of Object.keys(params || {})) if (!(k in t.params)) errors.push(`unknown parameter "${k}"`);
        if (!errors.length && t.validate) errors.push(...t.validate(out));
        return { values: out, errors };
    }
    const validate = (tool, params) => readParams(tool, params).errors;

    /* ---------- running a tool ---------- */
    function run(tool, params) {
        const { values, errors } = readParams(tool, params);
        if (errors.length) throw new Error(`${tool}: ${errors.join('; ')}`);
        const rec = { tool, params: values, steps: [], layout: null };
        const ctx = {
            step(text, extra) { rec.steps.push(Object.assign({ text }, extra || {})); return rec.steps.length - 1; },
            run,                                   // call a simpler tool; attach its record to a step with {uses}
            get at() { return rec.steps.length; },  // index the next step will get (layouts reveal by step)
            layout(l) { rec.layout = l; }
        };
        const out = TOOLS[tool].solve(values, ctx);
        Object.assign(rec, out);
        return rec;
    }

    function def(name, spec) { TOOLS[name] = Object.assign({ grade: 6, params: {}, example: {}, builds_on: [] }, spec); }

    /* ================= Class 6: the four operations ================= */

    def('add', {
        title: 'Column addition', use_when: 'add 2–5 whole numbers, place by place with carries',
        params: { numbers: { type: 'wholes', required: true, count: [2, 5], desc: 'the numbers to add' } },
        example: { numbers: [478, 356] },
        solve({ numbers }, ctx) {
            const total = numbers.reduce((s, x) => s + x, 0);
            const rows = numbers.map(digitsOf), width = String(total).length;
            const longest = Math.max(...rows.map(r => r.length));
            const result = [], carries = [];
            let carry = 0;
            for (let p = 0; p < longest; p++) {
                const ds = rows.map(r => r[p]).filter(d => d !== undefined);
                const sum = carry + ds.reduce((s, d) => s + d, 0);
                const parts = ds.map(String).concat(carry ? [`${carry} (carried)`] : []);
                const next = Math.floor(sum / 10);
                const at = ctx.step(`${cap(place(p))}: ${parts.join(' + ')} = ${sum}${next ? ` → write ${sum % 10}, carry ${next} to the ${place(p + 1)}.` : parts.length > 1 ? ` → write ${sum}.` : ` → write it down.`}`, { focus: `c${p}` });
                result[p] = { d: sum % 10, step: at };
                if (next) carries.push({ place: p + 1, d: next, step: at });
                carry = next;
            }
            if (carry) result[longest] = { d: carry, step: ctx.step(`Nothing more to add: write the carried ${carry} in the ${place(longest)} place.`, { focus: `c${longest}` }) };
            ctx.layout({ kind: 'column', op: '+', width, rows, carries, result });
            const summary = `${numbers.join(' + ')} = ${total}`;
            return { value: total, summary };
        }
    });

    def('subtract', {
        title: 'Column subtraction', use_when: 'take a smaller whole number from a larger one, borrowing where needed',
        params: { a: { type: 'whole', required: true, desc: 'the larger number' }, b: { type: 'whole', required: true, desc: 'the number taken away' } },
        validate: ({ a, b }) => b > a ? ['b must not be larger than a (negative answers come with integers, Class 7)'] : [],
        example: { a: 5002, b: 1347 },
        builds_on: ['add'],
        solve({ a, b }, ctx) {
            const A = digitsOf(a), B = digitsOf(b), top = A.slice();
            const result = [], borrows = [];
            const diff = a - b, width = A.length;
            for (let p = 0; p < A.length; p++) {
                const bd = B[p];
                if (bd === undefined) {
                    if (p >= String(diff).length) continue;   // a leading 0 left after borrowing — not written
                    result[p] = { d: top[p], step: ctx.step(`${cap(place(p))}: nothing to take away → write ${top[p]}.`, { focus: `c${p}` }) };
                    continue;
                }
                const at = ctx.at, old = top[p];
                let text = `${cap(place(p))}: `;
                if (old < bd) {
                    let k = p + 1;
                    while (top[k] === 0) k++;
                    const lend = top[k];
                    top[k] -= 1;
                    borrows.push({ place: k, d: top[k], step: at });
                    for (let j = k - 1; j > p; j--) { top[j] = 9; borrows.push({ place: j, d: 9, step: at }); }
                    top[p] += 10;
                    borrows.push({ place: p, d: top[p], step: at });
                    text += k === p + 1
                        ? `${old} is less than ${bd}, so borrow 1 ${placeOne(k)}: the ${place(k)} digit ${lend} becomes ${top[k]}, and ${old} becomes ${top[p]}. `
                        : `${old} is less than ${bd} and the ${place(p + 1)} digit is 0, so borrow from the ${place(k)}: ${lend} becomes ${top[k]}, each 0 in between becomes 9, and ${old} becomes ${top[p]}. `;
                }
                const d = top[p] - bd;
                text += `${top[p]} − ${bd} = ${d}${p >= String(diff).length ? ' (a leading 0, not written).' : ` → write ${d}.`}`;
                ctx.step(text, { focus: `c${p}` });
                if (p < String(diff).length) result[p] = { d, step: at };
            }
            const check = ctx.run('add', { numbers: [diff, b] });
            ctx.step(`Check by adding back: ${diff} + ${b} = ${check.value} ✓`, { uses: check });
            ctx.layout({ kind: 'column', op: '−', width, rows: [A, B], borrows, result });
            return { value: diff, summary: `${a} − ${b} = ${diff}` };
        }
    });

    def('multiply', {
        title: 'Multiplication', use_when: 'multiply two whole numbers: times table, by one digit with carries, or long multiplication',
        params: { a: { type: 'whole', required: true }, b: { type: 'whole', required: true, desc: 'the multiplier (written below)' } },
        validate: ({ a, b }) => a * b > MAX ? [`the product is larger than ${MAX}`] : [],
        example: { a: 345, b: 23 },
        builds_on: ['add'],
        solve({ a, b }, ctx) {
            const product = a * b, summary = `${a} × ${b} = ${product}`;
            if (a < 10 && b < 10) {
                ctx.step(`Times table: ${a} × ${b} = ${product}.`);
                return { value: product, summary };
            }
            if (b >= 10 && a < 10) {   // write the longer number on top
                ctx.step(`Order does not change a product: ${a} × ${b} = ${b} × ${a}, so write ${b} on top.`);
                [a, b] = [b, a];
            }
            if (b === 0 || a === 0) {
                ctx.step(`Anything multiplied by 0 is 0.`);
                return { value: 0, summary };
            }
            const A = digitsOf(a);
            if (b < 10) {
                const result = [], carries = [];
                let carry = 0;
                for (let p = 0; p < A.length; p++) {
                    const m = A[p] * b, sum = m + carry, next = Math.floor(sum / 10);
                    const last = p === A.length - 1;
                    const at = ctx.step(`${cap(place(p))}: ${b} × ${A[p]} = ${m}${carry ? `, + ${carry} carried = ${sum}` : ''}${last ? ` → write ${sum}.` : next ? ` → write ${sum % 10}, carry ${next}.` : ` → write ${sum}.`}`, { focus: `c${p}` });
                    if (last) digitsOf(sum).forEach((d, i) => { result[p + i] = { d, step: at }; });
                    else { result[p] = { d: sum % 10, step: at }; if (next) carries.push({ place: p + 1, d: next, step: at }); }
                    carry = next;
                }
                ctx.layout({ kind: 'column', op: '×', width: String(a * b).length, rows: [A, [b]], carries, result });
                return { value: a * b, summary };
            }
            // long multiplication: one row per digit of b, then add the rows
            const partials = [];
            digitsOf(b).forEach((d, k) => {
                if (d === 0) { ctx.step(`The ${place(k)} digit of ${b} is 0, so this row is all zeros — skip it.`); return; }
                const row = ctx.run('multiply', { a, b: d }), value = row.value * 10 ** k;
                const at = ctx.step(k === 0
                    ? `Multiply by the ones digit ${d}: ${a} × ${d} = ${row.value}.`
                    : `Multiply by the ${place(k)} digit ${d}: ${a} × ${d} = ${row.value}. It stands for ${d} ${place(k)}, so write ${'0'.repeat(k)} at the end: ${value}.`,
                    { uses: row, focus: `p${partials.length}` });
                partials.push({ value, shift: k, step: at });
            });
            let sumStep = partials[partials.length - 1].step;
            if (partials.length > 1) {
                const sum = ctx.run('add', { numbers: partials.map(p => p.value) });
                sumStep = ctx.step(`Add the rows: ${sum.summary}.`, { uses: sum, focus: 'sum' });
            }
            ctx.layout({ kind: 'longmul', a, b, width: String(product).length, partials, result: { value: product, step: sumStep } });
            return { value: product, summary };
        }
    });

    def('divide', {
        title: 'Long division', use_when: 'divide a whole number by a whole number, getting quotient and remainder',
        params: { a: { type: 'whole', required: true, desc: 'dividend' }, b: { type: 'whole', required: true, min: 1, desc: 'divisor' } },
        example: { a: 8456, b: 7 },
        builds_on: ['multiply', 'subtract'],
        solve({ a, b }, ctx) {
            const q = Math.floor(a / b), r = a % b;
            const summary = `${a} ÷ ${b} = ${q}${r ? ` remainder ${r}` : ''}`;
            const done = () => ({ value: q, remainder: r, summary });
            if (b === 1) { ctx.step(`Dividing by 1 leaves a number unchanged: ${a} ÷ 1 = ${a}.`); return done(); }
            if (a < b) { ctx.step(`${a} is less than ${b}, so ${b} goes 0 times: quotient 0, remainder ${a}.`); return done(); }
            if (a < 100 && b < 10) {   // inside the times table
                ctx.step(r ? `From the ${b} times table: ${b} × ${q} = ${b * q}, and ${b} × ${q + 1} = ${b * (q + 1)} is too big. ${a} − ${b * q} = ${r} is left over.`
                    : `From the ${b} times table: ${b} × ${q} = ${a}.`);
                return done();
            }
            const D = String(a).split('').map(Number);
            const qcols = [], rows = [];
            let i = 0, cur = D[0];
            while (cur < b) { i++; cur = cur * 10 + D[i]; }
            ctx.step(i ? `${b} does not go into ${String(a).slice(0, i)}, so start with the first ${i + 1} digits: ${cur}.` : `Start with the first digit: ${cur}.`, { focus: `d${i}` });
            for (;;) {
                const qd = Math.floor(cur / b), prod = qd * b, rem = cur - prod;
                const at = ctx.at, here = rows.length ? `d${i} r${rows.length - 1}` : `d${i}`;
                if (qd === 0) ctx.step(`${b} does not go into ${cur}: write 0 in the quotient.`, { focus: here });
                else {
                    const tooBig = qd < 9 ? ` (${b} × ${qd + 1} = ${prod + b} is more than ${cur})` : '';
                    ctx.step(`How many times does ${b} go into ${cur}? ${qd === 1 ? 'Once' : `${qd} times`}: ${b} × ${qd} = ${prod}${tooBig}. Write ${qd} in the quotient.`,
                        b >= 10 && qd > 1 ? { uses: ctx.run('multiply', { a: b, b: qd }), focus: here } : { focus: here });
                }
                qcols.push({ col: i, d: qd, step: at });
                const subAt = ctx.at;
                rows.push({ kind: 'minus', text: String(prod), end: i, step: subAt });
                ctx.step(`Subtract: ${cur} − ${prod} = ${rem}.`, cur >= 100 && prod > 0 ? { uses: ctx.run('subtract', { a: cur, b: prod }), focus: `r${rows.length - 1}` } : { focus: `r${rows.length - 1}` });
                if (i === D.length - 1) {
                    rows.push({ kind: 'rem', text: String(rem), end: i, step: subAt });
                    break;
                }
                i++;
                const next = rem * 10 + D[i];
                rows.push({ kind: 'rem', text: String(rem) + D[i], end: i, step: ctx.at });
                ctx.step(`Bring down the next digit ${D[i]}: ${next}.`, { focus: `r${rows.length - 1}` });
                cur = next;
            }
            ctx.step(r ? `No digits left. Quotient ${q}, remainder ${r} (smaller than ${b}).` : `No digits left and nothing remains: quotient ${q}, remainder 0.`);
            ctx.step(`Check: ${b} × ${q}${r ? ` + ${r}` : ''} = ${a} ✓ (divisor × quotient + remainder = dividend).`);
            ctx.layout({ kind: 'longdiv', a, b, digits: D, qcols, rows });
            return done();
        }
    });

    /* ================= Class 6: factors and multiples ================= */

    const PRIMES_SMALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47];
    function whyDivides(p, m) {
        const s = String(m), last = s[s.length - 1];
        if (p === 2) return `${m} ends in ${last} (even), so 2 divides it`;
        if (p === 3) return `the digits of ${m} add up to ${s.split('').reduce((x, d) => x + +d, 0)} (a multiple of 3), so 3 divides it`;
        if (p === 5) return `${m} ends in ${last}, so 5 divides it`;
        return `try ${p}, which divides it`;
    }
    function whyNot(p, m) {
        const s = String(m);
        if (p === 2) return `2 (${m} is odd)`;
        if (p === 3) return `3 (its digits add up to ${s.split('').reduce((x, d) => x + +d, 0)})`;
        if (p === 5) return `5 (it ends in ${s[s.length - 1]})`;
        return `${p}`;
    }

    def('factors', {
        title: 'All factors (factor pairs)', use_when: 'list every factor of a number by finding pairs that multiply to it',
        params: { n: { type: 'whole', required: true, min: 1, max: 100000 } },
        example: { n: 36 },
        solve({ n }, ctx) {
            const small = [], big = [];
            for (let k = 1; k * k <= n; k++) {
                if (n % k) continue;
                small.push(k); if (k * k !== n) big.unshift(n / k);
                ctx.step(k * k === n ? `${k} × ${k} = ${n} (the pair meets itself).` : `${k} × ${n / k} = ${n}.`, { focus: `f${k}` });
            }
            const all = small.concat(big);
            ctx.step(`Once the smaller number of a pair would pass the larger, every pair is found. Factors of ${n}: ${all.join(', ')}.`);
            if (all.length === 2) ctx.step(`Only 1 and ${n} divide it, so ${n} is a prime number.`);
            ctx.layout({ kind: 'pairs', n, small, big });
            return { value: all, summary: `Factors of ${n}: ${all.join(', ')}` };
        }
    });

    def('prime_factors', {
        title: 'Prime factorisation (repeated division)', use_when: 'write a number as a product of primes',
        params: { n: { type: 'whole', required: true, min: 2, max: 10000000 } },
        example: { n: 360 },
        builds_on: ['divide'],
        solve({ n }, ctx) {
            const out = [], ladder = [];
            let m = n, p = 2;
            while (m > 1) {
                const tried = [];
                while (p * p <= m && m % p) { tried.push(p); p = p === 2 ? 3 : p + 2; }
                const listed = tried.filter(t => PRIMES_SMALL.includes(t)).slice(0, 4);
                const skip = tried.length ? `${m} does not divide by ${listed.map(t => whyNot(t, m)).join(', ')}${tried.length > listed.length ? ', or any other prime below ' + p : ''}. ` : '';
                if (p * p > m) {
                    const nextP = p;
                    ctx.step(`${skip}${m} is a prime number${m < 10 || !tried.length ? '' : ` (the next prime to try, ${nextP}, gives ${nextP} × ${nextP} = ${nextP * nextP}, already more than ${m}, so no larger factor is possible)`}, so it is the last factor.`, { focus: `l${ladder.length}` });
                    out.push(m); ladder.push({ p: m, n: m, step: ctx.at - 1 });
                    break;
                }
                const at = ctx.at, d = ctx.run('divide', { a: m, b: p });
                ctx.step(`${skip}${cap(whyDivides(p, m))}: ${m} ÷ ${p} = ${d.value}.`, m >= 100 ? { uses: d, focus: `l${ladder.length}` } : { focus: `l${ladder.length}` });
                out.push(p); ladder.push({ p, n: m, step: at });
                m = d.value;
            }
            ctx.step(`So ${n} = ${times(out)}.`);
            ctx.layout({ kind: 'ladder', n, rows: ladder });
            return { value: out, summary: `${n} = ${times(out)}` };
        }
    });

    function counts(list) { const c = {}; list.forEach(p => { c[p] = (c[p] || 0) + 1; }); return c; }
    function productSteps(list) {   // "2 × 2 × 3 = 12" for short lists; long products keep their partial results
        let v = 1; list.forEach(p => { v *= p; }); return v;
    }

    function hcfOrLcm(kind) {
        return ({ numbers }, ctx) => {
            const recs = numbers.map(n => n === 1 ? null : ctx.run('prime_factors', { n }));
            const rows = numbers.map((n, i) => ({ n, factors: recs[i] ? recs[i].value : [], step: ctx.at + i, take: [] }));
            numbers.forEach((n, i) => {
                if (recs[i]) ctx.step(`Prime factors: ${recs[i].summary}.`, { uses: recs[i], focus: `n${i}` });
                else ctx.step(`1 has no prime factors.`, { focus: `n${i}` });
            });
            const cs = rows.map(r => counts(r.factors));
            const primes = [...new Set(rows.flatMap(r => r.factors))].sort((x, y) => x - y);
            const picked = [];
            const markAt = ctx.at;
            primes.forEach(p => {
                const k = kind === 'hcf' ? Math.min(...cs.map(c => c[p] || 0)) : Math.max(...cs.map(c => c[p] || 0));
                for (let j = 0; j < k; j++) picked.push(p);
                if (kind === 'hcf') { if (k) rows.forEach(r => { let left = k; r.factors.forEach((f, idx) => { if (f === p && left > 0) { r.take.push(idx); left--; } }); }); }
                else { const from = rows.find((r, i) => (cs[i][p] || 0) === k); let left = k; from.factors.forEach((f, idx) => { if (f === p && left > 0) { from.take.push(idx); left--; } }); }
            });
            const value = productSteps(picked);
            const names = numbers.join(kind === 'hcf' ? ' and ' : ', ');
            if (kind === 'hcf') {
                if (!picked.length) {
                    ctx.step(`No prime factor is common to ${names}, so the HCF is 1 (the numbers are co-prime).`, { focus: 'take' });
                } else {
                    ctx.step(`Take each prime the fewest times it appears in any of the numbers (the factors they share): ${times(picked)}.`, { focus: 'take' });
                    ctx.step(`HCF = ${times(picked)} = ${value}.`);
                }
            } else {
                const how = primes.map(p => { const k = Math.max(...cs.map(c => c[p] || 0)); return `${p} ${k === 1 ? 'once' : k === 2 ? 'twice' : `${k} times`}`; });
                ctx.step(`Take each prime the most times it appears in any one number: ${how.join(', ')}.`, { focus: 'take' });
                ctx.step(`LCM = ${times(picked)} = ${value}.`);
            }
            ctx.layout({ kind: 'factor_match', mode: kind, rows, markStep: markAt });
            return { value, summary: `${kind.toUpperCase()} of ${names} = ${value}` };
        };
    }

    def('hcf', {
        title: 'HCF by prime factors', use_when: 'highest common factor of 2–3 numbers',
        params: { numbers: { type: 'wholes', required: true, count: [2, 3], min: 1, max: 10000000 } },
        example: { numbers: [72, 120] },
        builds_on: ['prime_factors'],
        solve: hcfOrLcm('hcf')
    });

    def('lcm', {
        title: 'LCM by prime factors', use_when: 'lowest common multiple of 2–3 numbers (e.g. common denominator)',
        params: { numbers: { type: 'wholes', required: true, count: [2, 3], min: 1, max: 100000 } },
        validate: ({ numbers }) => numbers.reduce((l, n) => l / gcd(l, n) * n, 1) > MAX ? ['the LCM is too large'] : [],
        example: { numbers: [12, 18, 30] },
        builds_on: ['prime_factors'],
        solve: hcfOrLcm('lcm')
    });

    /* ================= Class 6: fractions ================= */

    def('simplify', {
        title: 'Fraction in lowest terms', use_when: 'reduce a fraction by dividing top and bottom by their HCF',
        params: { f: { type: 'fraction', required: true } },
        example: { f: '84/126' },
        builds_on: ['hcf', 'divide'],
        solve({ f }, ctx) {
            if (f.n === 0) { ctx.step(`$${frac(f)} = 0$ — zero parts of anything is 0.`); return { value: { n: 0, d: 1 }, summary: `${f.n}/${f.d} = 0` }; }
            const h = ctx.run('hcf', { numbers: [f.n, f.d] });
            const out = { n: f.n / h.value, d: f.d / h.value };
            if (h.value === 1) {
                ctx.step(`The HCF of ${f.n} and ${f.d} is 1, so $${frac(f)}$ is already in its lowest terms.`, { uses: h });
            } else {
                ctx.step(`Find the HCF of the numerator and denominator: ${h.summary}.`, { uses: h });
                ctx.step(`Divide both by ${h.value}: $${frac(f)} = \\dfrac{${f.n} \\div ${h.value}}{${f.d} \\div ${h.value}} = ${frac(out)}$.`);
                ctx.step(`${out.n} and ${out.d} have no common factor except 1, so $${frac(out)}$ is in lowest terms.`);
            }
            return { value: out, summary: `${f.n}/${f.d} = ${out.n}/${out.d}` };
        }
    });

    function combine(fracs, sign, ctx) {
        const op = sign > 0 ? '+' : '-';
        const ds = [...new Set(fracs.map(f => f.d))], parts = ds.filter(d => d > 1);
        let L = fracs[0].d, like = fracs;
        const toL = f => {
            if (f.d === L) return f;
            const k = L / f.d, g = { n: f.n * k, d: L };
            ctx.step(f.d === 1
                ? `$${f.n} = ${frac(g)}$ (${f.n === 1 ? 'one whole cut' : `${f.n} wholes, each cut`} into ${L} equal parts).`
                : `$${frac(f)} = \\dfrac{${f.n} \\times ${k}}{${f.d} \\times ${k}} = ${frac(g)}$ (${L} ÷ ${f.d} = ${k}, so multiply top and bottom by ${k}).`);
            return g;
        };
        if (ds.length === 1) {
            ctx.step(`All the denominators are ${L}: the pieces are the same size, so just ${sign > 0 ? 'add' : 'subtract'} the numerators.`);
        } else if (parts.length === 1) {   // whole numbers with one kind of fraction: no LCM needed
            L = parts[0];
            ctx.step(`Write the whole number in ${L}ths too, so every piece is the same size.`);
            like = fracs.map(toL);
        } else {
            const l = ctx.run('lcm', { numbers: parts });
            L = l.value;
            ctx.step(`The denominators differ. Use their LCM as the common denominator: ${l.summary}.`, { uses: l });
            like = fracs.map(toL);
        }
        const top = sign > 0 ? like.reduce((s, f) => s + f.n, 0) : like[0].n - like[1].n;
        const tool = sign > 0 ? ctx.run('add', { numbers: like.map(f => f.n) }) : ctx.run('subtract', { a: like[0].n, b: like[1].n });
        const raw = { n: top, d: L };
        ctx.step(`$${like.map(frac).join(` ${op} `)} = \\dfrac{${like.map(f => f.n).join(` ${op} `)}}{${L}} = ${frac(raw)}$.`, top >= 100 || like.some(f => f.n >= 100) ? { uses: tool } : {});
        let out = raw;
        const g = gcd(raw.n, raw.d);
        if (raw.n === 0) out = { n: 0, d: 1 };
        else if (g > 1) {
            const s = ctx.run('simplify', { f: raw });
            out = s.value;
            ctx.step(`Simplify: $${frac(raw)} = ${frac(out)}$.`, { uses: s });
        }
        if (out.n > out.d && out.d > 1) {
            const d = ctx.run('divide', { a: out.n, b: out.d });
            ctx.step(`The numerator is bigger than the denominator, so write it as a mixed number: ${out.n} ÷ ${out.d} = ${d.value} remainder ${d.remainder}, so $${frac(out)} = ${d.value}\\dfrac{${d.remainder}}{${out.d}}$.`, { uses: d });
        }
        return out;
    }
    const fracText = f => f.d === 1 ? String(f.n) : `${f.n}/${f.d}`;
    const mixed = f => f.n > f.d && f.d > 1 ? ` = ${Math.floor(f.n / f.d)} ${f.n % f.d}/${f.d}` : '';

    def('fraction_add', {
        title: 'Adding fractions', use_when: 'add 2–3 fractions, like or unlike denominators',
        params: { fractions: { type: 'fractions', required: true, count: [2, 3] } },
        example: { fractions: ['3/4', '5/6'] },
        builds_on: ['lcm', 'add', 'simplify', 'divide'],
        solve({ fractions }, ctx) {
            const out = combine(fractions, 1, ctx);
            return { value: out, summary: `${fractions.map(fracText).join(' + ')} = ${fracText(out)}${mixed(out)}` };
        }
    });

    def('fraction_subtract', {
        title: 'Subtracting fractions', use_when: 'take one fraction from a larger one',
        params: { a: { type: 'fraction', required: true }, b: { type: 'fraction', required: true } },
        validate: ({ a, b }) => b.n * a.d > a.n * b.d ? ['b must not be larger than a'] : [],
        example: { a: '7/8', b: '1/6' },
        builds_on: ['lcm', 'subtract', 'simplify'],
        solve({ a, b }, ctx) {
            const out = combine([a, b], -1, ctx);
            return { value: out, summary: `${fracText(a)} − ${fracText(b)} = ${fracText(out)}${mixed(out)}` };
        }
    });

    /* ================= word problems: chains of tools ================= */
    /* plan = {problem, steps: [{id, tool, params, say}], answer: "$id", unit}
       A param value "$id" is that step's value ("$id.remainder" for a division's remainder). */
    function solve(plan) {
        if (!plan || !Array.isArray(plan.steps) || !plan.steps.length) throw new Error('plan needs steps: [{id, tool, params, say}]');
        const values = {}, records = [];
        const sub = v => {
            if (typeof v === 'string' && v.startsWith('$')) {
                const [id, field] = v.slice(1).split('.');
                if (!(id in values)) throw new Error(`"${v}" refers to a step that has not run yet`);
                return field ? values[id].rec[field] : values[id].rec.value;
            }
            if (Array.isArray(v)) return v.map(sub);
            if (v && typeof v === 'object' && !('v' in v && 'unit' in v) && !('n' in v && 'd' in v)) return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, sub(x)]));
            return v;
        };
        plan.steps.forEach((s, i) => {
            if (!s.id) throw new Error(`step ${i + 1} needs an id`);
            if (s.id in values) throw new Error(`duplicate step id "${s.id}"`);
            const params = Object.fromEntries(Object.entries(s.params || {}).map(([k, v]) => [k, sub(v)]));
            const rec = run(s.tool, params);
            values[s.id] = { rec };
            records.push({ id: s.id, say: s.say || '', rec });
        });
        const answer = plan.answer ? sub(plan.answer) : records[records.length - 1].rec.value;
        return { problem: plan.problem || '', records, answer, unit: plan.unit || '' };
    }

    /* ---------- outputs for LLMs and checks ---------- */
    function toText(rec, opts = {}, depth = 0) {
        const pad = '  '.repeat(depth), deep = opts.depth ?? 1;
        const lines = [`${pad}${rec.summary}`];
        rec.steps.forEach((s, i) => {
            lines.push(`${pad}  ${i + 1}. ${s.text}`);
            if (s.uses && depth < deep) lines.push(toText(s.uses, opts, depth + 2));
        });
        return lines.join('\n');
    }
    function planText(res, opts) {
        return [res.problem, ...res.records.map((r, i) => `Step ${i + 1}: ${r.say}\n${toText(r.rec, opts, 1)}`),
            `Answer: ${showValue(res.answer)}${res.unit ? ' ' + res.unit : ''}`].join('\n');
    }

    // a value for people: whole number, fraction, or quantity (math-quantity.js adds api.qty)
    const showValue = v => v && typeof v === 'object' ? ('unit' in v && api.qty ? api.qty.qtxt(v) : fracText(v)) : String(v);

    function catalog(filter = {}) {
        return Object.entries(TOOLS)
            .filter(([, t]) => !filter.grade || t.grade <= filter.grade)
            .map(([tool, t]) => ({
                tool, title: t.title, use_when: t.use_when, grade: t.grade, builds_on: t.builds_on,
                params: Object.fromEntries(Object.entries(t.params).map(([k, s]) => [k, `${s.type}${s.required ? ', required' : ''}${s.min != null ? `, ≥ ${s.min}` : ''}${s.max != null ? `, ≤ ${s.max}` : ''}${s.desc ? `: ${s.desc}` : ''}`])),
                example: t.example
            }));
    }

    const api = { run, solve, validate, catalog, toText, planText, showValue, tools: TOOLS, def, helpers: { digitsOf, gcd, place, placeOne, frac, fracText } };
    root.QXMath = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
