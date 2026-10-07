// Put a few tested questions (with their records and chapter banks) into the Solve-it lab's samples, group "Trigonometry".
//   node experiments/solve_db/numericals_test/add_lab_samples.js
const fs = require('fs'), path = require('path');
const NOTES = path.join(__dirname, '../../../frontend/notes');
const FILE = path.join(NOTES, 'data/solve/samples.json');
const BANKS = JSON.parse(fs.readFileSync(path.join(NOTES, 'data/solve/formula_banks.json'), 'utf8'));
const qs = ['trig_all.json', 'pulley_all.json', 'movable_all.json'].flatMap(f => JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8')));
const recs = Object.assign({}, ...['records_trig_final.json', 'records_pulley.json', 'records_movable_final.json'].map(f => JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8'))));
const PICK = [
    ['t10-kite-1', 'Kite string from a height', 'Class 10'],
    ['db-e4d150ae-6ae0-4f7f-a760-d28851f1c2c0', 'Bomb release angle', 'Class 11'],
    ['db-2dded554-4c42-4014-90b4-a9635bc9f8c9', 'Sliding down a rough incline', 'Class 11'],
    ['t11-resultant-1', 'Resultant of two forces', 'Class 11'],
    ['p-incline-1', 'Incline and hanging block (pulley)', 'Class 11'],
    ['db-e79ec4e2-e77b-4d4e-9c7b-d58a0fd302fe', 'Incline pulley, answer with direction', 'Class 11'],
    ['mv-2', 'Movable pulley (free block)', 'Class 11'],
    ['sym-1', 'Masses m and 3m (no numbers)', 'Class 11']
];
const GROUP = { 'p-incline-1': 'Pulleys', 'db-e79ec4e2-e77b-4d4e-9c7b-d58a0fd302fe': 'Pulleys', 'mv-2': 'Pulleys', 'sym-1': 'Pulleys' };
const items = JSON.parse(fs.readFileSync(FILE, 'utf8')).filter(it => !['Trigonometry', 'Pulleys'].includes(it.group));
for (const [n, title, level] of PICK) {
    const q = qs.find(x => x.question_number === n), qd = q.question_data;
    items.push({ ...recs[n], id: `trig-${n.slice(0, 16)}`, group: GROUP[n] || 'Trigonometry', title, level, problem: q.question_text,
        options: qd.options, correct: qd.options.indexOf(qd.correct_answer), bank: BANKS[q.bank].formulas.map(f => f.id) });
}
fs.writeFileSync(FILE, JSON.stringify(items, null, 1));
console.log(`${items.length} samples (${PICK.length} trigonometry)`);
