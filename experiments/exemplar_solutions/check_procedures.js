// node experiments/exemplar_solutions/check_procedures.js units_and_measurement [2.1 2.32 ...]
// Checks the procedures GPT wrote: the format (GPT_TASK.md), the MCQ answer letters, and every working line against the line before.
const fs = require('fs'), path = require('path');
const { parse, check } = require('./procedure.js');
const ch = process.argv[2];
if (!ch) { console.log('usage: check_procedures.js <chapter> [numbers...]'); process.exit(2); }
const questions = JSON.parse(fs.readFileSync(path.join(__dirname, 'questions', `${ch}.json`), 'utf8')).questions;
const dir = path.join(__dirname, 'procedures', ch);
const only = process.argv.slice(3);
const files = fs.existsSync(dir) ? fs.readdirSync(dir).filter(f => f.endsWith('.md')) : [];
let bad = 0, done = 0, lines = 0;
questions.filter(q => !only.length || only.includes(q.number)).forEach(q => {
    const f = `${q.number}.md`;
    if (!files.includes(f)) { if (only.length) { bad++; console.log(`${q.number}: MISSING ${path.join('procedures', ch, f)}`); } return; }
    done++;
    const r = check(parse(fs.readFileSync(path.join(dir, f), 'utf8')), q);
    lines += r.checked;
    if (r.problems.length) { bad++; console.log(`${q.number}: ${r.problems.length} problem(s)`); r.problems.forEach(p => console.log('   - ' + p)); }
    else console.log(`${q.number}: ok (${r.checked} line checks)`);
});
files.filter(f => !questions.some(q => `${q.number}.md` === f)).forEach(f => { bad++; console.log(`${f}: no question with this number`); });
console.log(`${done} of ${questions.length} written, ${lines} line checks, ${bad} with problems`);
process.exit(bad ? 1 : 0);
