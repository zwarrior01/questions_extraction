/* Reads one solution procedure (the Markdown file GPT writes, format in GPT_TASK.md) into a plain object:
 *   { number, type, answer, idea, given: [{sym, value, unit, name}], find: [{sym, name}], formula: [maths],
 *     working: [{title, say, lines: [maths], points: [text]}], answerText, whyNot: [text], points: [text], compare, picture }
 * and checks it with the maths engine: every working block is a chain whose lines must each equal the one before. */
const path = require('path');
const X = require(path.join(__dirname, '..', '..', 'frontend', 'shared', 'qxexpr.js'));

const SECTIONS = { idea: 'idea', given: 'given', find: 'find', formula: 'formula', working: 'working', answer: 'answer',
    'why not the others': 'whyNot', points: 'points', compare: 'compare', picture: 'picture' };

function parse(text) {
    const out = { given: [], find: [], formula: [], working: [], whyNot: [], points: [], compare: null, problems: [] };
    const m = /^---\n([\s\S]*?)\n---\n?/.exec(text);
    if (!m) { out.problems.push('no header: the file must start with --- number / type / answer ---'); return out; }
    m[1].split('\n').forEach(l => { const h = /^(\w+):\s*(.*)$/.exec(l.trim()); if (h) out[h[1]] = h[2].trim(); });
    let sec = null, block = null;
    const body = {};
    text.slice(m[0].length).split('\n').forEach(raw => {
        const line = raw.replace(/\s+$/, '');
        const h2 = /^##\s+(.+)$/.exec(line), h3 = /^###\s+(.+)$/.exec(line);
        if (h2 && !h3) {
            sec = SECTIONS[h2[1].trim().toLowerCase()] || null;
            if (!sec) out.problems.push(`unknown section "## ${h2[1].trim()}"`);
            block = null; body[sec] = body[sec] || []; return;
        }
        if (!sec || !line.trim()) return;
        if (sec === 'working') {
            if (h3) { block = { title: h3[1].trim(), say: '', lines: [], points: [] }; out.working.push(block); return; }
            if (!block) { block = { title: '', say: '', lines: [], points: [] }; out.working.push(block); }
            if (/^>\s*/.test(line)) block.say = line.replace(/^>\s*/, '');
            else if (/^[-*]\s+/.test(line)) block.points.push(line.replace(/^[-*]\s+/, ''));
            else block.lines.push(line.trim());
            return;
        }
        body[sec].push(line);
    });
    const items = s => (body[s] || []).filter(l => /^[-*]\s+/.test(l)).map(l => l.replace(/^[-*]\s+/, '').trim());
    const prose = s => (body[s] || []).join(' ').replace(/\s+/g, ' ').trim();
    out.idea = prose('idea');
    out.answerText = (body.answer || []).map(l => l.trim()).join('\n');
    out.picture = prose('picture');
    out.formula = (body.formula || []).map(l => l.replace(/^[-*]\s+/, '').trim()).filter(Boolean);
    out.whyNot = items('whyNot');
    out.points = items('points');
    // - m = 5.0 "kg" : mass of the block        (the value may be words, e.g. - g : the same on both throws)
    out.given = items('given').map(g => {
        const [lhs, ...rest] = g.split(' : ');
        const name = rest.join(' : ').trim();
        const e = /^([^=]+?)\s*=\s*(.+)$/.exec(lhs.trim());
        if (!e) return { sym: lhs.trim(), name };
        const u = /^(.*?)\s*"([^"]+)"\s*$/.exec(e[2]);
        return { sym: e[1].trim(), value: u ? u[1].trim() : e[2].trim(), unit: u ? u[2] : undefined, name };
    });
    out.find = items('find').map(f => { const [sym, ...rest] = f.split(' : '); return { sym: sym.trim(), name: rest.join(' : ').trim() }; });
    // | | col A | col B |  table rows, first row the column names
    const rows = (body.compare || []).filter(l => /^\|/.test(l) && !/^\|\s*-/.test(l))
        .map(l => l.replace(/^\||\|$/g, '').split('|').map(c => c.trim()));
    if (rows.length > 1) out.compare = { cols: rows[0].slice(1), rows: rows.slice(1) };
    return out;
}

// the procedure's quantities in the studio's q format (symbol key -> {name, value, unit})
function quantities(P) {
    const q = {};
    P.given.forEach(g => { q[X.key(g.sym)] = { sym: g.sym, name: g.name, value: g.value, unit: g.unit }; });
    P.find.forEach(f => { q[X.key(f.sym)] = Object.assign(q[X.key(f.sym)] || {}, { sym: f.sym, name: f.name, find: true }); });
    return q;
}

const TYPES = ['mcq', 'mcq_multi', 'short', 'long', 'numerical'];
// the engine's messages quote maths as TeX: make them plain for people (numbers compared in SI units)
const plainMsg = s => s.replace(/\\(?:text|mathrm)\{([^{}]*)\}/g, '$1').replace(/\\,/g, ' ').replace(/\^\{([^{}]*)\}/g, '^$1').replace(/\\/g, '')
    .replace(/is (\S+) but the line before is (\S+)$/, 'is $1 but the line before is $2 (both in SI units)');
function check(P, question) {
    const problems = P.problems.slice();
    if (question && String(P.number) !== String(question.number)) problems.push(`number ${P.number} does not match the question ${question.number}`);
    if (!TYPES.includes(P.type)) problems.push(`type "${P.type}" is not one of ${TYPES.join(', ')}`);
    if (!P.answer) problems.push('the header has no answer');
    const mcq = /^mcq/.test(P.type || '');
    if (mcq) {
        const letters = String(P.answer || '').split(/[\s,]+/).filter(Boolean);
        const n = question ? question.options.length : 4;
        if (!letters.length || letters.some(l => !/^[a-z]$/.test(l) || l.charCodeAt(0) - 97 >= n)) problems.push(`MCQ answer "${P.answer}" must be option letters a to ${String.fromCharCode(96 + n)}`);
        if (P.type === 'mcq' && letters.length > 1) problems.push('a single-answer MCQ has more than one answer letter');
        if (!P.whyNot.length) problems.push('MCQ: "## Why not the others" is empty');
    }
    if (!P.idea) problems.push('"## Idea" is empty');
    if (!P.working.length && !P.points.length) problems.push('needs "## Working" (maths) or "## Points" (theory)');
    const q = quantities(P);
    let checked = 0, last = null;
    P.working.forEach((b, i) => {
        if (!b.lines.length) return;
        try {
            const r = X.chain(b.lines, q);
            r.problems.forEach(p => problems.push(`working ${i + 1}${b.title ? ` (${b.title})` : ''}: ${p}`));
            checked += r.rows.filter(row => row.check).length;
            if (r.value != null) last = r.value;
            // a value found here can be used by the next block (n found, then M = n/V)
            if (r.value != null && r.rows[0] && r.rows[0].lhsAst && r.rows[0].lhsAst.t === 'var') { const k = X.key(r.rows[0].lhsAst.name); if (q[k]) q[k] = Object.assign({}, q[k], { value: String(r.value), unit: undefined, find: false }); }
        } catch (e) { problems.push(`working ${i + 1}${b.title ? ` (${b.title})` : ''}: ${e.message}`); }
    });
    [P.formula, ...P.working.map(b => b.lines)].flat().forEach(l => { try { X.parse(String(l).replace(/^[=≈]\s*/, '')); } catch (e) { problems.push(`maths "${l}": ${e.message}`); } });
    return { problems: problems.map(plainMsg), checked, last };
}

module.exports = { parse, check, quantities };
