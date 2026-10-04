// Check an element's card text (frontend/notes/data/elements/text/<Sym>.json) against the data.
//   node experiments/notes_gen/chem/check_text.js Na [Cl …]      → prints problems, exits 1 if any
// Rules (the same for Claude's reference and for Muse's batches):
//   1. no digits in prose: numbers come from {{fact}} placeholders (chemical formulas such as Na₂CO₃·10H₂O are allowed)
//   2. every {{fact}} and {{eq:key}} resolves
//   3. every equation balances (atoms and charge)
//   4. every level text is a string; deeper levels are not shorter than "anyone" by accident (warning only)
const path = require('path');
const fs = require('fs');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
const F = require(path.join(NOTES, 'figures.js'));
require(path.join(NOTES, 'figures-chem.js'));

const LEVELS = ['anyone', 'class10', 'class11', 'class12', 'beyond'];
const SYMBOLS = new Set(F.chem.data().elements.map(e => e.symbol));

// a token with digits is fine only if it is a chemical formula made of real element symbols (Na₂O, 10H₂O, Na₂CO₃·10H₂O)
function formulaToken(tok) {
    const t = tok.replace(/[.,;:!?)]+$/, '').replace(/^[(]+/, '');
    if (!/^[\d₀-₉A-Za-z·()⁺⁻⁰-⁹]+$/.test(t) || !/[A-Z]/.test(t)) return false;
    return t.split('·').every(part => {
        const p = part.replace(/^\d+/, '');
        const syms = p.match(/[A-Z][a-z]?/g) || [];
        return syms.length && syms.every(s => SYMBOLS.has(s)) && /^([A-Z][a-z]?[₀-₉\d]*|\(|\)[₀-₉\d]*)+[⁺⁻⁰-⁹]*$/.test(p);
    });
}

function* texts(node, where) {
    if (typeof node === 'string') { yield [where, node]; return; }
    if (Array.isArray(node)) { for (let i = 0; i < node.length; i++) yield* texts(node[i], `${where}[${i}]`); return; }
    if (node && typeof node === 'object') for (const [k, v] of Object.entries(node)) yield* texts(v, where ? `${where}.${k}` : k);
}

function check(sym) {
    const file = path.join(NOTES, 'data', 'elements', 'text', `${sym}.json`);
    const doc = JSON.parse(fs.readFileSync(file, 'utf8'));
    const facts = F.chem.facts(sym, doc.partner);
    const el = F.chem.element(sym);
    const OX = (el.oxidation_states && el.oxidation_states.value) || [];
    // subshells of the atom, of its common ion, and the next empty one in aufbau order
    const SUBSHELLS = new Set(el.configuration.subshells.map(([k]) => k));
    const AUFBAU = ['1s', '2s', '2p', '3s', '3p', '4s', '3d', '4p', '5s', '4d', '5p', '6s', '4f', '5d', '6p', '7s', '5f', '6d', '7p'];
    const last = Math.max(...[...SUBSHELLS].map(k => AUFBAU.indexOf(k)));
    if (AUFBAU[last + 1]) SUBSHELLS.add(AUFBAU[last + 1]);
    const problems = [], warnings = [];
    const eqs = doc.equations || {};
    for (const [k, eq] of Object.entries(eqs)) {
        const b = F.chem.balanced(eq);
        if (!b.ok) problems.push(`equation "${k}" (${eq}): ${b.why}`);
    }
    const skip = new Set(['symbol', 'partner', 'schema', 'writer', 'status', 'rules']);
    for (const [where, s] of texts(Object.fromEntries(Object.entries(doc).filter(([k]) => !skip.has(k) && k !== 'equations')), '')) {
        if (/\.(label|fact|title)$/.test(where)) continue;
        for (const m of s.matchAll(/\{\{(eq:)?(\w+)\}\}/g)) {
            if (m[1] ? !eqs[m[2]] : !facts[m[2]]) problems.push(`${where}: {{${m[1] || ''}${m[2]}}} does not resolve`);
        }
        const prose = s.replace(/\{\{[^}]*\}\}/g, ' ');
        for (const raw of prose.split(/\s+/)) {
            const tok = raw.replace(/[.,;:!?)]+$/, '').replace(/^[(]+/, '');
            if (!/\d/.test(tok) || formulaToken(tok)) continue;
            const sub = /^([1-7])([spdf])$/.exec(tok);
            if (sub) {   // a subshell name: it must be in the atom, its ion, or the next one to fill
                if (!SUBSHELLS.has(tok)) problems.push(`${where}: subshell ${tok} is not in ${sym}'s configuration`);
                continue;
            }
            const ox = /^[+−-](\d)$/.exec(tok);
            if (ox) {    // an oxidation state: it must be one the data lists
                const v = (tok[0] === '+' ? 1 : -1) * +ox[1];
                if (!OX.includes(v)) problems.push(`${where}: oxidation state ${tok} is not listed for ${sym}`);
                continue;
            }
            problems.push(`${where}: digits in prose "${raw}" (use a {{fact}})`);
        }
    }
    // depth: a deeper level should add something; flag a deeper text much shorter than "anyone" in the same block
    for (const [where, node] of Object.entries(doc)) {
        if (!node || typeof node !== 'object' || where === 'equations') continue;
        const blocks = LEVELS.some(l => l in node) ? [[where, node]] : Object.entries(node).map(([k, v]) => [`${where}.${k}`, v]);
        for (const [w, b] of blocks) {
            if (!b || typeof b !== 'object') continue;
            const len = l => (typeof b[l] === 'string' ? b[l].length : 0);
            LEVELS.slice(1).forEach(l => { if (len(l) && len('anyone') && len(l) < len('anyone') * 0.5) warnings.push(`${w}.${l} is much shorter than .anyone`); });
            Object.keys(b).filter(k => !LEVELS.includes(k) && !['label', 'fact', 'title'].includes(k)).forEach(k => problems.push(`${w}: unknown level "${k}"`));
        }
    }
    return { sym, problems, warnings, facts: Object.keys(facts).length, equations: Object.keys(eqs).length };
}

const syms = process.argv.slice(2);
let bad = 0;
for (const s of syms.length ? syms : ['Na']) {
    const r = check(s);
    console.log(`${r.sym}: ${r.problems.length} problems, ${r.warnings.length} warnings (${r.facts} facts, ${r.equations} equations balanced-checked)`);
    r.problems.forEach(p => console.log('  ✗', p));
    r.warnings.forEach(p => console.log('  ·', p));
    bad += r.problems.length;
}
process.exit(bad ? 1 : 0);
