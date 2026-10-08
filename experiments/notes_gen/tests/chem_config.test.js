// Electron configurations: the explainers' engine (chem-core.js) and the figures' atom engine (figures-chem.js) agree,
// both for the Aufbau order alone ("ideal") and for the real ground state (the recorded exceptions).
//   node --test experiments/notes_gen/tests/*.test.js
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
const C = require(path.join(NOTES, 'chem-core.js'));
const F = require(path.join(NOTES, 'figures.js'));
require(path.join(NOTES, 'figures-chem.js'));
const A = F.chem.atom;
const same = (a, b) => JSON.stringify(Object.entries(a).filter(([, v]) => v).sort()) === JSON.stringify(Object.entries(b).filter(([, v]) => v).sort());

test('ideal (Aufbau-only) configurations agree for Z = 1 … 118', () => {
    for (let z = 1; z <= 118; z++) {
        const sym = C.symbol(z);
        assert.ok(same(C.idealConfig(z), A.occupancy(A.aufbau(sym))), `${sym}: ${JSON.stringify(C.idealConfig(z))} vs ${JSON.stringify(A.occupancy(A.aufbau(sym)))}`);
    }
});

test('ground-state configurations agree for Z = 1 … 118, exceptions included', () => {
    let exceptions = 0;
    for (let z = 1; z <= 118; z++) {
        const sym = C.symbol(z);
        assert.ok(same(C.groundConfig(z), A.occupancy(A.make(sym))), `${sym}: ${JSON.stringify(C.groundConfig(z))} vs ${JSON.stringify(A.occupancy(A.make(sym)))}`);
        if (C.isException(z)) {
            exceptions++;
            assert.ok(!same(C.idealConfig(z), C.groundConfig(z)), `${sym} is marked an exception but matches Aufbau`);
        } else assert.ok(same(C.idealConfig(z), C.groundConfig(z)), `${sym} differs from Aufbau but is not marked an exception`);
    }
    assert.ok(exceptions >= 19, `expected the known exceptions (Cr, Cu, Nb, Mo, Ru, Rh, Pd, Ag, La, Ce, Gd, Pt, Au, …): ${exceptions}`);
});

test('Cr and Cu: Aufbau gives 4s² 3dⁿ, the real atom 4s¹', () => {
    for (const [el, d] of [['Cr', 5], ['Cu', 10]]) {
        assert.strictEqual(C.idealConfig(el)['4s'], 2);
        assert.strictEqual(C.groundConfig(el)['4s'], 1);
        assert.strictEqual(C.groundConfig(el)['3d'], d);
    }
});

test('formula counts agree between the figures (printed formulas) and chem-core', () => {
    const cases = { 'CuSO₄·5H₂O': 'CuSO4.5H2O', 'Ca(OH)₂': 'Ca(OH)2', 'Al₂(SO₄)₃': 'Al2(SO4)3', 'SO₄²⁻': 'SO4^2-', 'Fe³⁺': 'Fe^3+', 'K₄[Fe(CN)₆]': 'K4[Fe(CN)6]' };
    for (const [printed, plain] of Object.entries(cases)) {
        const a = C.parse(plain);
        delete a['+'];
        assert.deepStrictEqual(F.chem.countAtoms(printed), a, printed);
    }
    assert.ok(F.chem.balanced('CuSO₄·5H₂O → CuSO₄ + 5H₂O').ok, 'a hydrate losing its water balances');
    assert.ok(F.chem.balanced('MnO₄⁻ + 5Fe²⁺ + 8H⁺ → Mn²⁺ + 5Fe³⁺ + 4H₂O').ok);
    assert.ok(!F.chem.balanced('2H₂ + O₂ → H₂O').ok);
});
