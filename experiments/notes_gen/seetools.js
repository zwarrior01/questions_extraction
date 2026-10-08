// Bridge from Python to the "See it" explainer engines in frontend/notes, which run unchanged in Node (as figtools.js
// does for figures). notes_core.see_problems uses it so the page and the check share one calculation.
//   node seetools.js check -   stdin [{type, data}] → stdout [[problem, ...], ...] (one list per item, same order)
//   node seetools.js chem -    stdin [{fn, args}] → stdout [{ok, value} | {ok: false, error}] (chem-core.js arithmetic)
const path = require('path');
const fs = require('fs');
const NOTES = path.join(__dirname, '..', '..', 'frontend', 'notes');
const M = require(path.join(NOTES, 'math-core.js'));
require(path.join(NOTES, 'math-quantity.js'));
const C = require(path.join(NOTES, 'chem-core.js'));

// what Python may ask chem-core for, as plain JSON
const CHEM = {
    parse: f => C.parse(f),
    molarMass: (f, masses) => C.molarMass(f, masses),
    equation: text => { const e = C.equation(text); return { formulas: e.species.map(s => s.formula), sides: e.species.map(s => s.side), atoms: e.species.map(s => s.atoms), coefficients: e.co, written: e.species.some(s => s.coef) }; },
    ratio: (text, a, b) => C.ratio(C.equation(text), a, b),
    empirical: (comp, masses, molar) => { const r = C.empirical(comp, masses, molar); return { formula: r.emp, whole: r.whole, multiplier: r.mult, mass: r.emass, molecular: r.mol_f, ratios: r.rat }; },
    idealConfig: el => C.idealConfig(el),
    groundConfig: el => C.groundConfig(el),
    isException: el => C.isException(el),
    has: el => C.has(el)
};

// The chemistry explainers compute everything from formulas: check that code can read them and that numbers a model
// may add for the record ("expect") agree with what the page will show.
const UNITS_BRIDGE = ['g', 'mol', 'particles', 'L'], UNITS_LIMITING = ['g', 'kg', 'mol', 'molecules', 'particles', 'L'];
const posNum = v => typeof v === 'number' && v > 0;
const CHEM_CHECKS = {
    electron_fill: d => {
        const el = d.element;
        return (Number.isInteger(el) && el >= 1 && el <= 118) || (typeof el === 'string' && C.has(el)) ? [] : [`unknown element ${JSON.stringify(el)}`];
    },
    formula_mass: d => {
        const m = C.molarMass(d.formula, d.masses);
        return d.expect && Math.abs(m - +d.expect) > 0.01 * m ? [`${d.formula} gives ${+m.toPrecision(4)}, not ${d.expect}`] : [];
    },
    empirical: d => {
        const comp = d.composition || [], sum = comp.reduce((s, c) => s + (+c.percent || 0), 0);
        if (comp.length < 2 || Math.abs(sum - 100) > 1.5) return [`2+ elements whose percentages add to about 100 (now ${+sum.toPrecision(4)})`];
        const r = C.empirical(comp, d.masses, d.molar_mass), exp = d.expect && String(d.expect).replace(/\s/g, '');
        return exp && exp !== r.emp && exp !== r.mol_f ? [`the data give ${r.emp}${r.mol_f ? ` / ${r.mol_f}` : ''}, not ${d.expect}`] : [];
    },
    equation: d => { C.equation(d.equation); return []; },
    reaction_particles: d => {
        const e = C.equation(d.equation);
        const n = e.species.filter(s => !s.side).reduce((t, s, i) => t + e.co[i] * Object.entries(s.atoms).reduce((a, [k, v]) => a + (k === '+' ? 0 : v), 0), 0);
        return n > 60 ? [`${n} atoms is too many to draw (max 60)`] : [];
    },
    mole_bridge: d => {
        const sp = C.equation(d.equation).species.map(s => s.formula), g = d.given || {}, f = d.find || {};
        return [...[g, f].filter(x => !sp.includes(x.formula)).map(x => `${x.formula} is not in the equation`),
            ...[g, f].filter(x => !UNITS_BRIDGE.includes(x.unit)).map(x => `unit must be ${UNITS_BRIDGE.join(', ')}, not ${JSON.stringify(x.unit)}`),
            ...(posNum(g.amount) ? [] : ['given.amount must be a positive number'])];
    },
    limiting: d => {
        const reac = C.equation(d.equation).species.filter(s => !s.side).map(s => s.formula), am = d.amounts || [];
        return [...am.filter(a => !reac.includes(a.formula)).map(a => `${a.formula} is not a reactant`),
            ...(am.length < 2 ? ['give amounts of 2+ reactants'] : []),
            ...am.filter(a => !UNITS_LIMITING.includes(a.unit)).map(a => `unit must be ${UNITS_LIMITING.join(', ')}, not ${JSON.stringify(a.unit)}`)];
    }
};

const CHECKS = {
    unit_chain: d => M.qty.chainProblems(d),
    ...Object.fromEntries(Object.entries(CHEM_CHECKS).map(([t, f]) => [t, d => { try { return f(d); } catch (e) { return [e.message]; } }]))
};

const [cmd, arg] = process.argv.slice(2);
if (cmd === 'check') {
    const items = JSON.parse(fs.readFileSync(arg === '-' || !arg ? 0 : arg, 'utf8'));
    process.stdout.write(JSON.stringify(items.map(it => {
        const f = CHECKS[it && it.type];
        if (!f) return [`no engine check for type ${JSON.stringify(it && it.type)}`];
        try { return f(it.data || {}); } catch (e) { return [`could not check: ${e.message}`]; }
    })));
} else if (cmd === 'chem') {
    const calls = JSON.parse(fs.readFileSync(arg === '-' || !arg ? 0 : arg, 'utf8'));
    process.stdout.write(JSON.stringify(calls.map(c => {
        if (!CHEM[c && c.fn]) return { ok: false, error: `unknown function ${JSON.stringify(c && c.fn)}` };
        try { return { ok: true, value: CHEM[c.fn](...(c.args || [])) }; } catch (e) { return { ok: false, error: e.message }; }
    })));
} else {
    console.error('usage: node seetools.js check <items.json|-> | chem <calls.json|->');
    process.exit(2);
}
