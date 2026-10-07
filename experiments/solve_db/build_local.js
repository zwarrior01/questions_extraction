// Offline step of the "Solve it" pipeline, against the local JSON DB (nothing touches Supabase).
//   node experiments/solve_db/build_local.js
// reads   local_db/questions_snapshot.json (production copy) + local_db/questions_local.json (authored)
//         + records.json (numericals) + records_theory.json (theory: verdicts + reasons per bank row)
// writes  local_db/question_solve.json   one row per question: record, stored flow, method key, checks, option diagnoses
//         local_db/note_examples.json    worked examples (in production: the example block inside chapter_notes.content)
const fs = require('fs'), path = require('path');
const NOTES = path.join(__dirname, '../../frontend/notes');
require(path.join(NOTES, 'math-core.js'));
require(path.join(NOTES, 'math-quantity.js'));
require(path.join(NOTES, 'math-formulas.js'));
require(path.join(NOTES, 'math-route.js'));
require(path.join(NOTES, 'math-motion.js'));
const S = require(path.join(NOTES, 'solve-build.js'));
const DB = path.join(__dirname, 'local_db');
const read = f => JSON.parse(fs.readFileSync(path.join(DB, f), 'utf8'));
const write = (f, x) => fs.writeFileSync(path.join(DB, f), JSON.stringify(x, null, 1));
const BUILT_WITH = 'solve-build v2 + math-route v1 (2026-10-07)';

const questions = [...read('questions_snapshot.json'), ...read('questions_local.json')];
const byId = Object.fromEntries(questions.map(q => [q.id, q]));
const readRecords = f => JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8'));
const numRec = readRecords('records.json'), theoryRec = readRecords('records_theory.json');
const records = { examples: [...numRec.examples, ...theoryRec.examples], questions: [...numRec.questions, ...theoryRec.questions] };
const isTheory = rec => rec.kind && rec.kind !== 'numerical';
const now = new Date().toISOString();
const t0 = Date.now();

// a flow is what the app renders: the moves, plus the reading of the question (plain text, phrases).
// Theory: the moves are only the step names; the walk draws from the item (verdicts + reasons, options read off the row).
const flowOf = (built, rec) => isTheory(rec)
    ? { kind: built.kind, moves: built.moves, skeleton: built.skeleton,
        theory: { answer: built.answer, options: built.options, ar: built.ar, counts: built.counts, item: (({ _theory, problem, ...rest }) => rest)(built.item) } }
    : { moves: built.moves, given: rec.given || [], skeleton: built.skeleton };

const examples = records.examples.map(ex => {
    const t = Date.now();
    const item = { kind: 'numerical', ...ex.record, id: ex.example_key, title: ex.title };
    const b = S.build(item);
    if (isTheory(item)) b.signature = `${b.method_key}@${ex.chapter_id}`;
    return {
        example_key: ex.example_key, chapter_id: ex.chapter_id, section: ex.section, title: ex.title, level: ex.level,
        problem_text: b.problem_text || S.plainText(item.problem), record: ex.record, flow: b.ok ? flowOf(b, ex.record) : null,
        method_key: b.method_key, signature: b.signature, answer: isTheory(item) ? (b.ok ? item.options[b.answer] : null) : b.answer,
        checks: { ok: b.ok, errors: b.errors || [], routed: b.routed }, pattern: ex.record.pattern || null, key_move: ex.record.key_move || null,
        built_with: BUILT_WITH, build_ms: Date.now() - t, created_at: now
    };
});

const rows = records.questions.map(r => {
    const t = Date.now();
    const q = byId[r.question_id];
    if (!q) return { question_id: r.question_id, status: 'missing_question', checks: { ok: false, errors: ['question row not found'] } };
    const options = q.question_data.options;
    const correctText = q.question_data.correct_answer;
    const correct = options.findIndex(o => o === correctText);
    const item = { kind: 'numerical', ...r.record, id: q.id, problem: q.question_text, options, correct, correct_letter: q.correct_answer };
    if (isTheory(item)) return theoryRow(q, r, item, t);
    const b = S.build(item);
    const diagnoses = b.moves ? S.practiceChoices(item, b).map((c, i) => ({ option: i, text: S.plainText(c.text), right: !!c.right, why: c.why || null, move: c.move || null })) : [];
    const keyWarn = b.key && b.key.letter_ok === false;
    return {
        question_id: q.id, version: 1, kind: item.kind,
        status: !b.ok ? 'needs_review' : keyWarn ? 'checked_key_warning' : 'checked',
        record: r.record, flow: b.ok ? flowOf(b, r.record) : null,
        method_key: b.method_key || null, signature: b.signature || null, shortest_signature: b.shortest || b.signature || null,
        view: { problem_text: S.plainText(q.question_text), options_text: options.map(S.plainText), correct_index: b.key ? b.key.engine_index : correct, correct_text: options[b.key ? b.key.engine_index : correct] },
        answer: b.ok ? { text: b.answer, value: b.answer_value, unit: b.answer_unit } : null,
        checks: { ok: b.ok, errors: b.errors || [], key: b.key || null, letter_note: b.key && b.key.letter_note || null, routed: b.routed },
        option_diagnoses: diagnoses, model: 'claude (authored for the local test)', built_with: BUILT_WITH, build_ms: Date.now() - t, created_at: now
    };
});

// theory: code derives the answer from the verdicts and checks it against the stored text key and the letter column
function theoryRow(q, r, item, t) {
    const b = S.build(item);
    const letter = q.correct_answer && /^[A-D]$/.test(q.correct_answer) ? 'ABCD'.indexOf(q.correct_answer) : null;
    const letterNote = letter != null && b.answer != null && letter !== b.answer ? `letter column says ${q.correct_answer}, verdicts and the answer text give ${'ABCD'[b.answer]}` : null;
    return {
        question_id: q.id, version: 1, kind: item.kind,
        status: !b.ok ? 'needs_review' : letterNote ? 'checked_key_warning' : 'checked',
        record: r.record, flow: b.ok ? flowOf(b, r.record) : null,
        method_key: b.method_key, signature: `${b.method_key}@${q.subtopic_id}`, shortest_signature: null,
        view: { problem_text: S.plainText(q.question_text), options_text: item.options.map(S.plainText), correct_index: b.answer, correct_text: item.options[b.answer] },
        answer: b.ok ? { text: item.options[b.answer] } : null,
        checks: { ok: b.ok, errors: b.errors || [], key: { text_index: item.correct, derived_index: b.answer, letter }, letter_note: letterNote },
        option_diagnoses: b.ok ? S.theoryChoices(item, b).map((c, i) => ({ option: i, text: S.plainText(c.text), right: !!c.right, why: c.why || null, move: c.move || null })) : [],
        model: 'claude (authored for the local test)', built_with: BUILT_WITH, build_ms: Date.now() - t, created_at: now
    };
}

// a lost backslash in TeX becomes a control character (\t → TAB): refuse to store such a flow
const ctrl = [];
const scan = (x, p) => typeof x === 'string' ? (/[\t\f\b\v]/.test(x) && ctrl.push(p)) : x && typeof x === 'object' && Object.entries(x).forEach(([k, v]) => scan(v, `${p}.${k}`));
scan(examples, 'examples'); scan(rows, 'rows');
if (ctrl.length) { console.error('control characters in built text (broken TeX escapes):', ctrl.slice(0, 5)); process.exit(1); }

write('note_examples.json', examples);
write('question_solve.json', rows);
if (!fs.existsSync(path.join(DB, 'solve_attempts.json'))) write('solve_attempts.json', []);

const kb = x => (Buffer.byteLength(JSON.stringify(x)) / 1024).toFixed(1);
console.log('worked examples');
examples.forEach(e => console.log(`  ${e.checks.ok ? 'ok ' : 'BAD'} ${e.example_key.padEnd(30)} ${String(e.method_key).padEnd(24)} → ${e.answer}  flow ${kb(e.flow)} KB  ${e.build_ms} ms${e.checks.errors.length ? '  ' + e.checks.errors.join('; ') : ''}`));
console.log('bank questions');
rows.forEach(r => console.log(`  ${r.status.padEnd(20)} ${r.question_id.slice(0, 8)}  ${String(r.method_key).padEnd(24)} → ${r.answer ? r.answer.text : '-'}  flow ${kb(r.flow)} KB  ${r.build_ms} ms${r.checks.letter_note ? '\n      ' + r.checks.letter_note : ''}${r.checks.errors.length ? '\n      ' + r.checks.errors.join('; ') : ''}${r.shortest_signature && r.shortest_signature !== r.signature ? `\n      shorter route: ${r.shortest_signature}` : ''}`));
rows.forEach(r => r.option_diagnoses && r.option_diagnoses.filter(d => !d.right).forEach(d => { if (!d.why) console.log(`  (no slip explains option "${d.text}" of ${r.question_id.slice(0, 8)})`); }));
const families = {};
[...examples.map(e => [e.method_key, 'example']), ...rows.map(r => [r.method_key, 'practice'])].forEach(([k, kind]) => { families[k] = families[k] || { example: 0, practice: 0 }; families[k][kind]++; });
console.log('method families', families);
console.log(`built ${examples.length + rows.length} items in ${Date.now() - t0} ms; question_solve.json ${kb(rows)} KB`);
