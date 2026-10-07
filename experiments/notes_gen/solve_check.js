// Checks every "Solve it" sample: engine answer = expected / stored key, twins build, slips diagnose the options.
//   node experiments/notes_gen/solve_check.js [path/to/samples.json] [--verbose]
const path = require('path');
const NOTES = path.join(__dirname, '../../frontend/notes');
require(path.join(NOTES, 'math-core.js'));
require(path.join(NOTES, 'math-quantity.js'));
require(path.join(NOTES, 'math-formulas.js'));
require(path.join(NOTES, 'math-route.js'));
require(path.join(NOTES, 'math-motion.js'));
const S = require(path.join(NOTES, 'solve-build.js'));
const file = process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2] : path.join(NOTES, 'data/solve/samples.json');
const verbose = process.argv.includes('--verbose');
const items = JSON.parse(require('fs').readFileSync(file, 'utf8'));

let bad = 0;
for (const it of items) {
    const b = S.build(it);
    const asks = (b.moves || []).filter(m => m.asked).map(m => m.kind);
    console.log(`${b.ok ? 'ok ' : 'BAD'} ${it.id} ${it.kind}${b.answer ? ` → ${b.answer}` : b.options ? ` → ${b.options[b.answer]}` : ''}${asks.length ? `  asks: ${asks.join(', ')}` : ''}`);
    if (!b.ok) { bad++; b.errors.forEach(e => console.log('    ' + e)); continue; }
    if (it.kind !== 'numerical') continue;
    if (verbose) b.moves.forEach(m => console.log(`    ${m.asked ? '?' : ' '} ${m.tag}${m.ask && m.ask.choices ? ': ' + m.ask.choices.map((c, i) => (i === m.ask.answer ? '*' : '') + c).join(' | ') : ''}${m.tex ? ' ' + m.tex.replace(/\\htmlClass\{[^}]*\}/g, '') : ''}${m.units ? '  [' + m.units + ']' : ''}`));
    for (const seed of [1, 2, 3]) {
        const t = S.twin(it, seed);
        if (!t.problem) { console.log(`    twin ${seed}: none (${t.reason})`); continue; }
        const tb = S.build({ ...t.item, expect: null });
        if (!tb.ok) { bad++; console.log(`    twin ${seed} BAD: ${tb.errors.join('; ')}`); }
        console.log(`    twin ${seed}: ${t.changed.join(', ')} → ${t.answer_text}   [${t.choices.map(c => c.text).join(' | ')}]`);
    }
    if (it.options) S.practiceChoices(it).forEach((c, i) => console.log(`    option ${it.options[i]}: ${c.right ? 'correct' : c.why || 'no known slip'}`));
}
console.log(bad ? `\n${bad} problem(s)` : '\nall samples pass');
process.exit(bad ? 1 : 0);
