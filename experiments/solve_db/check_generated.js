// Checks the `solve` records written at generation time (backend/services/solve_records.py), with no model calls.
//   node experiments/solve_db/check_generated.js <generated.json>      (a list of generate_questions() objects)
// For each item: does the record reproduce the item's own key, and does it build a flow? Writes <file>.checked.json.
const fs = require('fs'), path = require('path');
const NOTES = path.join(__dirname, '../../frontend/notes');
require(path.join(NOTES, 'math-core.js'));
require(path.join(NOTES, 'math-quantity.js'));
require(path.join(NOTES, 'math-formulas.js'));
require(path.join(NOTES, 'math-route.js'));
require(path.join(NOTES, 'math-motion.js'));
const S = require(path.join(NOTES, 'solve-build.js'));
const Q = globalThis.QXMath.qty;

//   --records <file.json>   {question_number: solve} replaces those items' records (re-check without regenerating)
//   --only <a,b,...>        check only these question numbers
const args = process.argv.slice(2), opt = k => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : null; };
const recordsFile = opt('--records'), only = opt('--only');
const file = args[0];
if (!file) { console.error('usage: node check_generated.js <generated.json> [--records file] [--only n1,n2]'); process.exit(2); }
let items = JSON.parse(fs.readFileSync(file, 'utf8'));
if (recordsFile) { const recs = JSON.parse(fs.readFileSync(recordsFile, 'utf8')); items = items.map(q => recs[q.question_number] ? { ...q, solve: recs[q.question_number] } : q); }
if (only) items = items.filter(q => only.split(',').includes(q.question_number));
const norm = t => S.plainText(t).toLowerCase();
// the chapter's formula bank (item "bank" key): the board and the record's symbols come from it
const BANKS = JSON.parse(fs.readFileSync(path.join(NOTES, 'data/solve/formula_banks.json'), 'utf8'));
const bankOf = q => q.bank && BANKS[q.bank] ? BANKS[q.bank].formulas.map(f => f.id) : undefined;

function check(q) {
    const solve = q.solve, qd = q.question_data || {}, problem = q.question_text;
    const out = { n: q.question_number, type: q.question_type, format: q.format, kind: solve && solve.kind, errors: [], warnings: [] };
    if (!solve) return { ...out, status: 'no_record', errors: ['the item has no solve record'] };
    out.record_chars = JSON.stringify(solve).length;
    const options = qd.options || [];
    const correct = options.findIndex(o => norm(o) === norm(qd.correct_answer || ''));
    let b;
    if (solve.kind === 'numerical') {
        (solve.given || []).forEach(g => { if (g.from && !norm(problem).includes(norm(g.from))) out.warnings.push(`"from" is not a phrase of the question: "${g.from}"`); });
        if (solve.formula_text) return { ...out, status: 'kept_no_engine', note: 'outside the formula library: record kept, flow later' };
        const item = { ...solve, id: `gen-${q.question_number}`, problem, bank: bankOf(q), ...(q.question_type === 'mcq' ? { options, correct } : {}) };
        b = S.build(item);
        (b.warnings || []).forEach(w => out.warnings.push(w));
        if (b.ok && q.question_type === 'fib') {
            const blank = (qd.blanks || [])[0] || {};
            const eng = Q.qty(b.answer), want = Number(blank.correct);
            const got = eng && blank.unit && Q.unitKey(blank.unit) ? Q.val(Q.inUnit(eng, Q.unitKey(blank.unit)).v) : eng && Q.val(eng.v);
            const tol = Number(blank.tolerance) || Math.abs(want) * 0.01 || 0.01;
            if (!(Math.abs(got - want) <= tol)) b.errors.push(`engine gives ${b.answer}, the blank expects ${blank.correct} ${blank.unit || ''}`);
            b.ok = !b.errors.length;
        }
        if (b.ok && q.question_type === 'mcq') {
            // wrong options: the engine's own slips vs the slips the writer named
            const named = Object.fromEntries((solve.distractors || []).map(d => [norm(d.option), d.slip]));
            const ch = S.practiceChoices(item, b);
            out.distractors = ch.map((c, i) => i === correct ? null : { option: S.plainText(c.text), engine: c.source === 'engine' ? c.why : null, writer: named[norm(c.text)] || null }).filter(Boolean);
        }
        out.answer = b.answer;
    } else if (solve.kind === 'tof') {
        const key = /^t/i.test(String(qd.correct_answer || q.correct_answer || ''));
        if (typeof solve.verdict !== 'boolean') out.errors.push('tof needs a boolean verdict');
        else if (solve.verdict !== key) out.errors.push(`record says ${solve.verdict}, the key says ${key}`);
        if (solve.verdict === false && !solve.fix) out.errors.push('a false statement needs its fix');
        return { ...out, status: out.errors.length ? 'failed' : 'checked', method_key: 'theory:tof' };
    } else if (solve.kind === 'match') {
        const left = Object.fromEntries((qd.left_column || []).map(r => [String(r.id), r.text]));
        const right = Object.fromEntries((qd.right_column || []).map(r => [String(r.id), r.text]));
        const key = {};
        Object.entries(solve.key || {}).forEach(([l, txt]) => {
            const id = Object.keys(right).find(k => norm(right[k]) === norm(txt) || k === String(txt));
            if (!id) out.errors.push(`key for ${l} names "${txt}", which is not in the right column`); else key[l] = id;
        });
        if (Object.keys(key).length !== Object.keys(left).length) out.errors.push('the key does not cover every left row');
        b = S.build({ kind: 'eliminate', id: `gen-${q.question_number}`, problem, columns: { left, right }, key, notes: solve.notes, options, correct });
    } else if (['assertion_reason', 'statements', 'eliminate', 'pick_one', 'chain'].includes(solve.kind)) {
        const item = { ...solve, id: `gen-${q.question_number}`, problem, ...(options.length ? { options, correct } : {}) };
        if (solve.kind === 'chain') { delete item.options; delete item.correct; }
        b = S.build(item);
        if (b.ok && b.options) out.diagnoses = S.theoryChoices(item, b).filter(c => !c.right).map(c => c.why);
    } else {
        return { ...out, status: 'failed', errors: [`unknown kind "${solve.kind}"`] };
    }
    out.errors.push(...(b.errors || []));
    out.method_key = b.method_key || null;
    out.flow_moves = b.moves ? b.moves.length : 0;
    out.board = b.moves ? b.moves.filter(m => m.kind === "board").length : 0;
    out.steps = b.moves ? b.moves.map(m => m.kind).join(">") : "";
    return { ...out, status: out.errors.length ? 'failed' : 'checked' };
}

const results = items.map(q => { try { return check(q); } catch (e) { return { n: q.question_number, status: 'failed', errors: [e.message] }; } });
fs.writeFileSync(file.replace(/\.json$/, '') + (recordsFile ? '.' + path.basename(recordsFile, '.json') : '') + '.checked.json', JSON.stringify(results, null, 1));

const by = {};
results.forEach(r => { const k = `${r.type}/${r.kind || '-'}`; by[k] = by[k] || {}; by[k][r.status] = (by[k][r.status] || 0) + 1; });
results.forEach(r => {
    console.log(`${String(r.n).padStart(3)} ${String(r.type).padEnd(6)} ${String(r.format).padEnd(16)} ${String(r.kind).padEnd(16)} ${r.status.padEnd(15)} ${r.method_key || ''}${r.answer ? '  → ' + r.answer : ''}`);
    r.errors.forEach(e => console.log('      ✗ ' + e));
    (r.warnings || []).forEach(e => console.log('      ! ' + e));
});
console.log('\nby type/kind', by);
const chars = results.filter(r => r.record_chars).map(r => r.record_chars);
console.log(`checked ${results.filter(r => r.status === 'checked').length} of ${results.length}; record size avg ${Math.round(chars.reduce((a, b) => a + b, 0) / (chars.length || 1))} chars`);
