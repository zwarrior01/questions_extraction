// node experiments/solution_studio/check_examples.js [path/to/katex.js]
// Every sample solution: lines parse, each line equals the one before, the answer matches the working,
// figure params are valid, and every piece of TeX renders in KaTeX.
const path = require('path');
const FRONT = path.join(__dirname, '..', '..', 'frontend');
global.window = globalThis;   // the maths tools register themselves on window
const F = require(path.join(FRONT, 'notes', 'figures.js'));
['math-core.js', 'figures-math.js', 'figures-math2.js', 'figures-math3.js', 'figures-math4.js', 'figures-math5.js', 'figures-geom.js', 'figures-phys.js', 'figures-sci.js']
    .forEach(f => require(path.join(FRONT, 'notes', f)));
['eqmotion.js', 'longdiv.js', 'mathmotion.js'].forEach(f => require(path.join(FRONT, 'shared', f)));
const S = require(path.join(FRONT, 'solution_v3', 'studio.js'));
const EX = require(path.join(FRONT, 'solution_v3', 'examples.js'));
let katex = null;
try { katex = require(process.argv[2] || path.join(FRONT, 'shared', 'vendor', 'katex', 'katex.min.js')); } catch (e) { console.log('(KaTeX not loadable in Node, skipping the render check)'); }

let bad = 0, lines = 0;
for (const spec of EX) {
    const P = S.prepare(spec);
    lines += P.checked;
    P.problems.splice(0).forEach(p => { bad++; console.log('FAIL', p); });
    const mq = spec.steps.flatMap(st => [].concat(st.maths || []));
    if (mq.length && !global.QXMathMotion) { bad++; console.log('FAIL mathmotion.js did not load'); }
    if (spec.figure) {
        const all = [spec.figure.params].concat(spec.steps.filter(s => s.fig && s.fig.params).map(s => Object.assign({}, spec.figure.params, s.fig.params)));
        all.forEach(p => F.validate(spec.figure.tool, p).forEach(e => { bad++; console.log('FAIL', spec.id, 'figure:', e); }));
    }
    if (katex) {
        const texs = [];
        P.chips.forEach(c => texs.push(c.sym, c.value));
        P.steps.forEach(s => {
            (s.facts || []).forEach(f => texs.push(f.tex));
            s.blocks.forEach(b => { if (b.t === 'math') texs.push(b.tex); if (b.t === 'work') b.rows.forEach(r => texs.push(r.lhs, r.rhs, r.op)); });
        });
        const text = [spec.question, spec.title].concat(spec.options || [], spec.steps.map(s => s.say || ''), spec.steps.flatMap(s => s.points || []));
        text.forEach(t => (String(t).match(/\$[^$]+\$/g) || []).forEach(m => texs.push(P.texOf(m.slice(1, -1), { inline: true }))));
        texs.filter(Boolean).forEach(t => {
            try { katex.renderToString(t, { throwOnError: true, strict: 'ignore', trust: true }); }
            catch (e) { bad++; console.log('FAIL', spec.id, 'KaTeX:', e.message, '\n   ', t); }
        });
    }
    P.problems.splice(0).forEach(p => { bad++; console.log('FAIL', p, '(found while drawing the text)'); });   // texOf adds them late
    console.log(`${spec.id}: ${bad ? 'problems so far' : 'ok'} (${P.checked} checks)`);
}
console.log(`${EX.length} solutions, ${lines} line checks, ${bad} failures`);
process.exit(bad ? 1 : 0);
