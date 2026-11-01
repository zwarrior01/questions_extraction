// node experiments/solution_studio/test_qxexpr.js — checks for frontend/shared/qxexpr.js
const path = require('path');
const X = require(path.join(__dirname, '..', '..', 'frontend', 'shared', 'qxexpr.js'));
let pass = 0, fail = 0;
const ok = (c, msg) => { if (c) pass++; else { fail++; console.log('FAIL', msg); } };
// fractions are written \genfrac{}{}{bar}{0|1}{num + strut}{strut + den}; compare them in the short \dfrac / \frac form
const short = t => typeof t !== "string" ? t : t.replace(/\\rule(\[[^\]]*\])?\{0pt\}\{[^}]*\}/g, '').split('\\mkern14mu').join('')
    .replace(/\\genfrac\{\}\{\}\{[^}]*\}\{0\}/g, '\\dfrac').replace(/\\genfrac\{\}\{\}\{[^}]*\}\{1\}/g, '\\frac');
const eq = (a, b, msg) => ok(short(a) === b, `${msg}\n   got:  ${short(a)}\n   want: ${b}`);
const near = (a, b, msg) => ok(Math.abs(a - b) < 1e-9 * Math.max(1, Math.abs(b)), `${msg}: ${a} vs ${b}`);

// --- p over q: the request that started this
eq(X.tex('(a+bc-c)/(cd-e)'), '\\dfrac{a + b c - c}{c d - e}', 'brackets around a whole numerator/denominator are dropped');
eq(X.frac('a+bc-c', 'cd-e'), '\\dfrac{a + b c - c}{c d - e}', 'frac(p, q) with any expressions');
eq(X.frac('a', 'b'), '\\dfrac{a}{b}', 'frac(a, b)');
eq(X.tex('a/b'), '\\dfrac{a}{b}', 'a/b stacks');
eq(X.tex('a/bc'), '\\dfrac{a}{b c}', 'a tight product stays under the bar');
eq(X.tex('1/2 mv^2'), '\\dfrac{1}{2}\\,m v^{2}', 'a spaced product sits beside the fraction');
eq(X.tex('a + b/c'), 'a + \\dfrac{b}{c}', 'only b/c is a fraction');
eq(X.tex('(a/b)/(c/d)'), '\\dfrac{\\dfrac{a}{b}}{\\dfrac{c}{d}}', 'a fraction of fractions');
ok(X.tex('(a/b)/(c/d)').startsWith(`\\genfrac{}{}{${X.FRAC.main}}{0}`) && X.tex('(a/b)/(c/d)').includes(`{${X.FRAC.inner}}{0}`), 'the main bar is thicker than the inner bars');
eq(X.tex('1/(1/2)'), '\\dfrac{1}{\\dfrac{1}{2}}', '1 over a half');
eq(X.tex('frac(1, u) + frac(1, v)'), '\\dfrac{1}{u} + \\dfrac{1}{v}', 'frac( , ) call');
eq(X.tex('\\frac{a+b}{c}'), '\\dfrac{a + b}{c}', 'TeX \\frac still works');
eq(X.tex('x^{1/2}'), 'x^{1/2}', 'a fraction in a power stays on one line');
eq(X.tex('a ÷ b'), 'a \\div b', '÷ stays a division sign');
eq(X.tex('5/4 × 8/5'), '\\dfrac{5}{4} \\times \\dfrac{8}{5}', '× splits before / groups');
eq(X.tex('a b / c × d'), '\\dfrac{a b}{c} \\times d', 'a spaced product over c, then × d');

// --- physics and chemistry writing
eq(X.tex('R = u^2 sin 2θ / g'), 'R = \\dfrac{u^{2} \\sin 2 \\theta}{g}', 'range formula');
eq(X.tex('R_2/R_1 = sin 2θ_2 / sin 2θ_1'), '\\dfrac{R_{2}}{R_{1}} = \\dfrac{\\sin 2 \\theta_{2}}{\\sin 2 \\theta_{1}}', 'ratio of ranges');
eq(X.tex('R₂/R₁'), '\\dfrac{R_{2}}{R_{1}}', 'unicode subscripts');
eq(X.tex('v_max = √(2gh)'), 'v_{\\text{max}} = \\sqrt{2 g h}', 'word subscript, root');
eq(X.tex('x = (-b ± √(b^2 - 4ac))/(2a)'), 'x = \\dfrac{-b \\pm \\sqrt{b^{2} - 4 a c}}{2 a}', 'quadratic formula');
eq(X.tex('cos θ = A·B / (|A| |B|)'), '\\cos \\theta = \\dfrac{A \\cdot B}{\\left|A\\right| \\left|B\\right|}', 'dot product');
eq(X.tex('a = g(sin θ - μ cos θ)'), 'a = g \\left(\\sin \\theta - \\mu \\cos \\theta\\right)', 'incline');
eq(X.tex('9.8 "m s^-2"'), '9.8\\,\\mathrm{m\\,s^{-2}}', 'unit with power');
eq(X.tex('2 × 50 "m"'), '2 \\times 50\\,\\text{m}', 'times and a unit');
eq(X.tex('2 3'), '2 \\times 3', 'two numbers side by side get a ×');
eq(X.tex('1.5 × 10^-3'), '1.5 \\times 10^{-3}', 'scientific notation');
eq(X.tex('sin^2 θ + cos^2 θ = 1'), '\\sin^{2} \\theta + \\cos^{2} \\theta = 1', 'powers of functions');
eq(X.tex('30°'), '30^{\\circ}', 'degrees');
eq(X.tex('theta_1'), '\\theta_{1}', 'greek by name');
eq(X.tex('vec(F) = m vec(a)'), '\\vec{F} = m \\vec{a}', 'vectors');
eq(X.tex('n = m/M'), 'n = \\dfrac{m}{M}', 'moles');
eq(X.tex('log_10 x'), '\\log_{10} x', 'log base');
eq(X.tex('= 2'), '= 2', 'a continued line');

// --- substitution adds the brackets a value needs
{
    const a = X.substitute(X.parse('u^2'), { u: '-3' });
    eq(X.plain(a), '\\left(-3\\right)^{2}', 'a negative value in a power gets brackets');
    const b = X.substitute(X.parse('2θ'), { theta: '45°' });
    eq(X.plain(b), '2 \\times 45^{\\circ}', 'a number next to a substituted number gets a ×');
    const c = X.substitute(X.parse('sin 2θ'), { theta: '45°' });
    eq(X.plain(c), '\\sin\\left(2 \\times 45^{\\circ}\\right)', 'sin of a product of numbers gets brackets');
    const d = X.substitute(X.parse('a - b'), { b: '-2' });
    eq(X.plain(d), 'a - \\left(-2\\right)', 'minus a negative gets brackets');
    ok(X.tex(a, { q: { u: 2 } }).includes('qx-c2 qx-val'), 'a substituted value carries its quantity colour');
}

// --- numbers
near(X.evaluate('(a+bc-c)/(cd-e)', { a: 4, b: 3, c: 2, d: 5, e: 6 }), 2, 'the fraction from the request');
near(X.evaluate('sin 90° / sin 30°'), 2, 'degrees');
near(X.evaluate('1/(1/2)'), 2, 'nested fraction');
near(X.evaluate('500 "mL"'), 5e-4, 'mL in SI');
near(X.evaluate('(0.1 "mol")/(0.5 "L")'), X.evaluate('0.2 "mol/L"'), 'units cancel the same way on both sides');
near(X.evaluate('2^-1'), 0.5, 'negative power');
near(X.evaluate('√(9) + ∛(8)'), 5, 'roots');
near(X.evaluate('|-3|'), 3, 'abs');
near(X.evaluate('log_2 8'), 3, 'log base 2');

// --- keys
eq(X.key('θ_2'), 'theta_2', 'key of θ_2');
eq(X.key('θ₂'), 'theta_2', 'key of θ₂');
eq(X.key('v_{max}'), 'v_max', 'key of v_{max}');

// --- errors explain where
for (const bad of ['(a+b', 'a +', '\\foo{x}', 'x^', '"abc', 'a $ b', '']) {
    let msg = '';
    try { X.parse(bad); } catch (e) { msg = e.message; }
    ok(msg.length > 0, `"${bad}" is refused`);
}

// --- chains: the working is checked line by line
{
    const Q = { a: { value: '4' }, b: { value: '3' }, c: { value: '2' }, d: { value: '5' }, e: { value: '6' }, x: { find: true } };
    const r = X.chain(['x = (a + bc - c)/(cd - e)', { sub: true }, '= (4 + 6 - 2)/(10 - 6)', '= 8/4', '= 2'], Q);
    eq(r.problems.length, 0, 'a correct chain has no problems: ' + r.problems.join('; '));
    eq(r.rows.length, 5, 'one row per line');
    eq(r.rows[1].kind, 'sub', 'second row puts values in');
    ok(r.rows[2].rhs.includes('qx-new'), 'what changed is marked');
    ok(r.rows[2].rhs.includes('qx-c0'), 'the 4 that came from a keeps a\'s colour');
    near(r.scope.x, 2, 'x gets its value');
    const bad = X.chain(['x = (a + bc - c)/(cd - e)', { sub: true }, '= 8/4', '= 3'], Q);
    eq(bad.problems.length, 1, 'a wrong last line is caught');
}
{
    const Q = { theta: { value: '30°' }, mu: { value: '0.2' }, g: { value: '9.8', unit: 'm s^-2' }, a: { find: true, unit: 'm s^-2' } };
    const r = X.chain(['a = g(sin θ - μ cos θ)', { sub: true }, '≈ 9.8 (0.5 - 0.2 × 0.866) "m s^-2"', '≈ 3.20 "m s^-2"'], Q);
    eq(r.problems.length, 0, '≈ allows the rounding shown: ' + r.problems.join('; '));
}
{
    const r = X.chain([{ lhs: 'y', p: 'a + bc - c', q: 'cd - e' }], {});
    eq(r.rows[0].rhs, '\\dfrac{a + b c - c}{c d - e}', '{p, q} line');
    ok(r.rows[0].rhs.includes('\\genfrac{}{}{0.08em}{0}') && r.rows[0].rhs.includes(X.FRAC.under) && r.rows[0].rhs.includes(X.FRAC.over), 'the bar is thicker and both sides keep clear of it');
}


// --- moves: what each transition marks in the TeX
{
    const R = (lines, Q = {}) => X.chain(lines, Q);
    const has = (tex, s) => tex.includes(s);
    // compute: 3 × 2 shrinks into 6, 4 + 6 − 2 into 8
    let r = R(['y = 4 + 3 × 2 - 2', '= 4 + 6 - 2', '= 8']);
    ok(has(r.rows[1].rhs, 'qx-morph') && has(r.rows[1].rhs, 'qx-from}{3 \\times 2}'), 'compute: 3 × 2 morphs into 6');
    ok(has(r.rows[2].rhs, 'qx-from}{4 + 6 - 2}'), 'compute: a sum collapses into its value');
    ok(r.rows[1].moves && r.rows[2].moves, 'rows with a morph say they move');
    // equivalent fractions both ways
    r = R(['y = 1/2', '= 2/4']);
    ok(has(r.rows[1].rhs, 'qx-from') && has(r.rows[1].rhs, '\\htmlClass{qx-k}{2}'), '1/2 -> 2/4 shows ×2 on top and bottom');
    r = R(['y = 18/24', '= 3/4']);
    ok(has(r.rows[1].rhs, '\\htmlClass{qx-k}{\\htmlClass{qx-cancel}{\\cancel{6}}}'), '18/24 -> 3/4 strikes out the common 6');
    // adding fractions with a common denominator: numerators fly in, the bottom is shared
    r = R(['y = 10/12 + 3/12', '= (10 + 3)/12', '= 13/12']);
    ok((r.rows[0].rhs.match(/data-mvo|htmlData\{mvo=/g) || []).length >= 3, 'fraction add: both tops and a bottom are marked where they fly from');
    ok((r.rows[1].rhs.match(/htmlData\{mvi=/g) || []).length === 3, 'fraction add: they land in the new fraction');
    ok(has(r.rows[0].rhs, 'qx-gone'), 'fraction add: the second bottom fades');
    eq(r.problems.length, 0, 'fraction add checks');
    // cancel: x -> cancel(x) is the same piece, not a change
    r = R(['y = (5/4)/(5/8)', '= 5/4 × 8/5']);
    ok(r.rows[1].rhs.includes('qx-moved qx-turn') && !r.rows[1].rhs.includes('qx-from'), 'dividing by a fraction: it flies up and turns over, the rest stays');
    r = R(['y = 5/4 × 8/5', '= cancel(5)/4 × 8/cancel(5)', '= 8/4']);
    ok(r.rows[2].rhs.includes('qx-from'), 'after cancelling, what is left shrinks into one fraction');
    ok(has(r.rows[1].rhs, 'qx-cancel') && !has(r.rows[1].rhs, 'qx-new'), 'cancel marks the pair and nothing else');
    // moving across =
    r = R(['3x + 7 = 22', '3x = 22 - 7', '3x = 15', 'x = 15/3', 'x = 5'], { x: { find: true } });
    eq(r.problems.length, 0, 'a correct equation solution: ' + r.problems.join('; '));
    ok(has(r.rows[0].lhs, 'htmlData{mvo=') && has(r.rows[1].rhs, 'qx-moved qx-neg'), '+7 crosses and lands as −7');
    ok(!has(r.rows[1].lhs, 'qx-new'), 'what stays on the left is not marked');
    ok(has(r.rows[2].rhs, 'qx-from}{22 - 7}'), '22 − 7 becomes 15');
    ok(has(r.rows[2].lhs, 'htmlData{mvo=') && has(r.rows[3].rhs, 'htmlData{mvi='), 'the 3 of 3x goes under 15');
    near(r.scope.x, 5, 'x is found');
    const wrong = R(['3x + 7 = 22', '3x = 22 + 7', '3x = 29', 'x = 29/3'], { x: { find: true } });
    ok(wrong.problems.length > 0, 'a sign that did not flip is caught: ' + wrong.problems.join('; '));
    r = R(['x/3 = 4', 'x = 4 × 3', 'x = 12'], { x: { find: true } });
    ok(has(r.rows[1].rhs, 'htmlData{mvi='), 'a divisor comes up as a factor');
}

{   // a found value is rounded for the answer, but later lines use it unrounded (area 163.62 shown as 164, then its error)
    const Q = { l: { value: '16.2', unit: 'cm' }, b: { value: '10.1', unit: 'cm' }, A: { find: true } };
    const r = X.chain(['A = l × b', { sub: true }, '= 163.62 "cm^2"', '≈ 164 "cm^2"'], Q);
    ok(Math.abs(r.scope.A - 0.016362) < 1e-9, 'later steps get the unrounded value');
    ok(Math.abs(r.shown.A - 0.0164) < 1e-9, 'the answer is checked against the rounded value');
    const Q2 = Object.assign({}, Q, { A: { find: true, value: '164', unit: 'cm^2' }, d: { find: true } });
    const r2 = X.chain(['d = A × 0.1/16.2', { sub: { A: '163.62 "cm^2"' } }, '≈ 1.01 "cm^2"'], Q2, { scope: r.scope });
    ok(!r2.problems.length, 'a later step may write the unrounded value: ' + r2.problems.join('; '));
}

console.log(`${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
