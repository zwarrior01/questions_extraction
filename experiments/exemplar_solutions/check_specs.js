// node experiments/exemplar_solutions/check_specs.js <chapter> [numbers...] [--json]
// Checks the solution specs Luna made (specs/<chapter>/<number>.json):
//  - the studio's own check: every working line equals the one before, the answer matches the working;
//  - figure and maths-tool params are valid; every piece of maths renders in KaTeX;
//  - it says the same as GPT's procedure: the same option letter(s), the same final value.
const fs = require('fs'), path = require('path');
const FRONT = path.join(__dirname, '..', '..', 'frontend');
global.window = globalThis;   // the tools register themselves on window
const F = require(path.join(FRONT, 'notes', 'figures.js'));
['math-core.js', 'figures-math.js', 'figures-math2.js', 'figures-math3.js', 'figures-math4.js', 'figures-math5.js', 'figures-geom.js', 'figures-phys.js', 'figures-sci.js']
    .forEach(f => require(path.join(FRONT, 'notes', f)));
['eqmotion.js', 'longdiv.js', 'mathmotion.js'].forEach(f => require(path.join(FRONT, 'shared', f)));
const X = require(path.join(FRONT, 'shared', 'qxexpr.js'));
const S = require(path.join(FRONT, 'solution_v3', 'studio.js'));
const katex = require(path.join(FRONT, 'shared', 'vendor', 'katex', 'katex.min.js'));
const { parse } = require('./procedure.js');

function checkSpec(spec, proc, question) {
    const problems = [];
    let P;
    try { P = S.prepare(spec); } catch (e) { return [`the page cannot be built: ${e.message}`]; }
    problems.push(...P.problems.splice(0));
    // the pinned figure, its per-step changes, and the maths pictures
    if (spec.figure) {
        if (!F.families[spec.figure.tool]) problems.push(`figure: there is no tool "${spec.figure.tool}"`);
        else [spec.figure.params || {}].concat(spec.steps.filter(s => s.fig && s.fig.params).map(s => Object.assign({}, spec.figure.params, s.fig.params)))
            .forEach(p => F.validate(spec.figure.tool, p).forEach(e => problems.push(`figure ${spec.figure.tool}: ${e}`)));
    }
    spec.steps.forEach((st, i) => [].concat(st.maths || []).forEach(m => {
        global.QXMathMotion.check(m).forEach(e => problems.push(`step ${i + 1} maths: ${e}`));   // builds it, draws every frame, checks tool params
    }));
    // every bit of maths renders
    const texs = [];
    P.chips.forEach(c => texs.push(c.sym, c.value));
    P.steps.forEach(s => { (s.facts || []).forEach(f => texs.push(f.tex)); s.blocks.forEach(b => { if (b.t === 'math') texs.push(b.tex); if (b.t === 'work') b.rows.forEach(r => texs.push(r.lhs, r.rhs, r.op)); }); });
    [spec.question, spec.title].concat(spec.options || [], spec.steps.map(s => s.say || ''), spec.steps.flatMap(s => s.points || []))
        .forEach(t => (String(t).match(/\$[^$]+\$/g) || []).forEach(m => texs.push(P.texOf(m.slice(1, -1), { inline: true }))));
    texs.filter(Boolean).forEach(t => { try { katex.renderToString(t, { throwOnError: true, strict: 'ignore', trust: true }); } catch (e) { problems.push(`KaTeX: ${e.message}`); } });
    problems.push(...P.problems.splice(0));
    // sentences must be finished (Luna once stopped mid-word: "... in each side. He")
    spec.steps.forEach((st, i) => [st.say].concat(st.points || []).filter(Boolean).forEach(t => {
        if (!/[.!?:;)\]"'*$]\s*$/.test(String(t).trim())) problems.push(`step ${i + 1}: unfinished sentence "${String(t).slice(-60)}"`);
    }));
    // the same answer as the procedure
    if (question.options && question.options.length) {
        const want = String(proc.answer || '').split(/[\s,]+/).filter(Boolean).map(l => l.charCodeAt(0) - 97).sort();
        const got = [].concat(spec.answer == null ? [] : spec.answer).map(Number).sort();
        if (JSON.stringify(want) !== JSON.stringify(got)) problems.push(`answer: the procedure says option ${proc.answer}, the spec marks ${got.map(i => String.fromCharCode(97 + i)).join(', ') || 'none'}`);
        if (!spec.options || spec.options.length !== question.options.length) problems.push('options: the spec must list the book\'s options');
    } else if (/^numerical|^long|^short/.test(question.type || '')) {
        const m = /(?:=|≈)\s*([^=≈]+)$/.exec(proc.answer || '');
        let want = null;
        try { if (m) want = X.evaluate(X.parse(m[1].trim())); } catch (e) { /* a word answer */ }
        if (want != null && isFinite(want)) {
            const finds = Object.keys(spec.q || {}).filter(k => spec.q[k].find && spec.q[k].value != null);
            const vals = finds.map(k => { try { return X.evaluate(X.valueAst(spec.q[k])); } catch (e) { return null; } }).filter(v => v != null);
            if (!vals.some(v => Math.abs(v - want) <= 0.01 * Math.max(Math.abs(want), 1e-12))) problems.push(`answer: the procedure gets ${m[1].trim()}, the spec's find value${finds.length ? 's are ' + finds.map(k => `${k} = ${spec.q[k].value} ${spec.q[k].unit || ''}`).join(', ') : ' is missing'}`);
        }
    }
    return problems;
}

if (require.main === module) {
    const args = process.argv.slice(2), json = args.includes('--json'), [ch, ...only] = args.filter(a => a !== '--json');
    const questions = JSON.parse(fs.readFileSync(path.join(__dirname, 'questions', `${ch}.json`), 'utf8')).questions;
    const results = {};
    questions.filter(q => !only.length || only.includes(q.number)).forEach(q => {
        const sf = path.join(__dirname, 'specs', ch, `${q.number}.json`), pf = path.join(__dirname, 'procedures', ch, `${q.number}.md`);
        if (!fs.existsSync(sf)) { if (only.length) results[q.number] = ['no spec yet']; return; }
        let spec;
        try { spec = JSON.parse(fs.readFileSync(sf, 'utf8')); } catch (e) { results[q.number] = [`not valid JSON: ${e.message}`]; return; }
        results[q.number] = checkSpec(spec, fs.existsSync(pf) ? parse(fs.readFileSync(pf, 'utf8')) : {}, q);
    });
    if (json) console.log(JSON.stringify(results));
    else {
        Object.entries(results).forEach(([n, p]) => console.log(p.length ? `${n}: ${p.length} problem(s)\n   - ${p.join('\n   - ')}` : `${n}: ok`));
        console.log(`${Object.keys(results).length} specs, ${Object.values(results).filter(p => p.length).length} with problems`);
    }
    process.exit(Object.values(results).some(p => p.length) ? 1 : 0);
}
module.exports = { checkSpec };
