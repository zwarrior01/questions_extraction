// Print what a student would see in the match and board steps of one question, as text.
//   node experiments/solve_db/inspect_board.js <questions.json> <records.json> <question_number>
const fs = require('fs'), path = require('path');
const NOTES = path.join(__dirname, '../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const S = require(path.join(NOTES, 'solve-build.js'));
const BANKS = JSON.parse(fs.readFileSync(path.join(NOTES, 'data/solve/formula_banks.json'), 'utf8'));
const [qf, rf, n] = process.argv.slice(2);
const q = JSON.parse(fs.readFileSync(qf, 'utf8')).find(x => x.question_number === n);
const solve = JSON.parse(fs.readFileSync(rf, 'utf8'))[n];
const qd = q.question_data, options = qd.options;
const item = { ...solve, id: n, problem: q.question_text, options, correct: options.indexOf(qd.correct_answer), bank: BANKS[q.bank || 'phy11-ch2'].formulas.map(f => f.id) };
const b = S.build(item);
const plain = t => String(t).replace(/\\htmlClass\{sv-bk\}\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}/g, '[$1]').replace(/\\htmlClass\{sv-bt\}\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}/g, '<$1>').replace(/\\htmlClass\{sv-bu\}\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}/g, '($1)').replace(/\\dfrac/g, 'frac').replace(/\$/g, '');
console.log(q.question_text, '\n', b.ok ? `→ ${b.answer}` : b.errors);
console.log('legend: [known] <wanted> (not known yet)');
for (const m of b.moves) {
    if (m.kind === 'match') { console.log('\nMATCH'); m.rows.forEach(r => console.log(`  ${r.ask.prompt}\n     ${r.ask.choices.map((c, i) => (i === r.ask.answer ? '✓ ' : '  ') + plain(c)).join(' | ')}`)); }
    if (m.kind === 'board') {
        console.log(`\n${m.tag.toUpperCase()}: ${m.ask.prompt}`);
        m.ask.choices.forEach((c, i) => console.log(`   ${i === m.ask.answer ? '✓' : (m.ask.also || []).includes(i) ? '+' : ' '} ${plain(c)}${m.ask.why[i] ? '   — ' + plain(m.ask.why[i]) : ''}`));
        console.log('   board: ' + m.rows.map(r => `${plain(r.tex)}${r.chosen ? ' ←' : ''} [${r.ready ? 'ready' : r.open + ' unknowns'}]`).join('  ·  '));
    }
}
