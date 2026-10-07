// Chapter formula banks: the formulas a student picks from on the board, and the quantities they match givens to.
//   node experiments/solve_db/build_banks.js     → frontend/notes/data/solve/formula_banks.json
// A bank is stored once per chapter (in production: a formula_banks table or a field of the chapter), never per question.
// Each entry carries what the app and the record-writing prompt need: formula ids, their LaTeX, every symbol with its
// meaning and SI unit, and the constants with their standard values. It also checks that no letter means two kinds of
// quantity inside one bank (a student would see the same letter twice).
const fs = require('fs'), path = require('path');
const NOTES = path.join(__dirname, '../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const Q = globalThis.QXMath.qty;

const BANKS = [
    { key: 'cls7-motion-time', class: 7, subject: 'Science', title: 'Motion and Time', formulas: ['speed'] },
    { key: 'cls7-comparing-quantities', class: 7, subject: 'Maths', title: 'Comparing Quantities', formulas: ['simple_interest', 'amount', 'profit', 'profit_pct'] },
    { key: 'cls8-force-pressure', class: 8, subject: 'Science', title: 'Force and Pressure', formulas: ['pressure', 'weight', 'density'] },
    { key: 'cls9-motion', class: 9, subject: 'Science', title: 'Motion', formulas: ['speed', 'avg_speed', 'eq1', 'eq2', 'eq3', 'eq_avg'] },
    { key: 'cls9-force-laws', class: 9, subject: 'Science', title: 'Force and Laws of Motion', formulas: ['newton2', 'momentum', 'eq1', 'eq3'] },
    { key: 'cls9-gravitation', class: 9, subject: 'Science', title: 'Gravitation', formulas: ['gravitation', 'weight', 'eq1', 'eq2', 'eq3'] },
    { key: 'cls9-work-energy', class: 9, subject: 'Science', title: 'Work and Energy', formulas: ['work', 'kinetic_energy', 'potential_energy', 'power', 'weight'] },
    { key: 'cls9-sound', class: 9, subject: 'Science', title: 'Sound', formulas: ['wave_speed', 'period', 'speed'] },
    { key: 'cls10-electricity', class: 10, subject: 'Science', title: 'Electricity', formulas: ['ohm', 'charge', 'power_vi', 'power_i2r', 'power_v2r', 'joule_heating', 'energy_pt', 'series', 'parallel'] },
    { key: 'cls10-trigonometry', class: 10, subject: 'Maths', title: 'Some Applications of Trigonometry', formulas: ['height_distance', 'slant_height', 'slant_base', 'pythagoras'] },
    { key: 'cls10-light', class: 10, subject: 'Science', title: 'Light: Reflection and Refraction', formulas: ['lens', 'mirror', 'magnification_lens', 'lens_power'] },
    { key: 'phy11-ch2', class: 11, subject: 'Physics', title: 'Motion in a Straight Line', chapter_id: 'f4639796-d4a8-49ff-b761-032cde9d4ee2',
        formulas: ['speed', 'avg_speed', 'avg_speed_half', 'rel_same', 'rel_opp', 'eq1', 'eq2', 'eq3', 'eq_avg', 's_nth'] },
    { key: 'phy11-ch3', class: 11, subject: 'Physics', title: 'Motion in a Plane', chapter_id: '0c443508-6b4d-40ed-9b39-957189f55164',
        formulas: ['speed', 'rel_same', 'rel_opp', 'eq1', 'eq2', 'eq3', 'centripetal', 'weight', 'comp_x', 'comp_y', 'proj_time', 'proj_height', 'proj_range', 'height_distance', 'resultant', 'resultant_perp',
            'river_resultant', 'river_time', 'river_drift', 'river_upstream'] },
    { key: 'phy11-ch5', class: 11, subject: 'Physics', title: 'Laws of Motion', chapter_id: '70e43fcc-4ea1-4294-8d81-b6a797b5ca8a',
        formulas: ['newton2', 'net_force', 'momentum', 'impulse', 'impulse_momentum', 'friction', 'centripetal', 'weight', 'eq1', 'eq3',
            'resultant', 'resultant_perp', 'incline_force', 'incline_normal', 'incline_acc', 'incline_acc_friction', 'angle_of_repose', 'banking', 'banking_max', 'banking_min', 'normal_pull', 'slant_height',
            'body_down', 'body_up', 'body_table', 'body_table_rough', 'body_incline_up', 'body_incline_down', 'body_incline_up_rough', 'body_incline_down_rough', 'atwood_acc', 'atwood_tension',
            'body_movable_up', 'body_movable_down', 'body_free_down', 'body_free_up', 'body_free_table', 'movable_constraint'] },
    { key: 'phy11-ch6', class: 11, subject: 'Physics', title: 'Work, Energy and Power', formulas: ['work_angle', 'work', 'kinetic_energy', 'potential_energy', 'power', 'weight'] },
    { key: 'chem11-ch1', class: 11, subject: 'Chemistry', title: 'Some Basic Concepts of Chemistry', chapter_id: '63b0bfb0-3056-4f6a-99e3-8899694055ee',
        formulas: ['moles_mass', 'moles_particles', 'molarity', 'molality'] },
    { key: 'chem11-ch2', class: 11, subject: 'Chemistry', title: 'Structure of Atom', chapter_id: '3a660f57-ab88-4917-b776-29da4183b39c',
        formulas: ['photon_energy', 'light_wave', 'de_broglie', 'bohr_energy', 'bohr_transition', 'photoelectric'] },
    { key: 'phy12-ch1', class: 12, subject: 'Physics', title: 'Electric Charges and Fields', formulas: ['coulomb'] }
];

const out = {}, problems = [];
for (const b of BANKS) {
    const formulas = b.formulas.map(id => { const F = Q.FORMULAS[id]; if (!F) problems.push(`${b.key}: unknown formula ${id}`); return F; }).filter(Boolean);
    const symbols = {};
    formulas.forEach(F => Object.entries(F.vars).forEach(([s, [name, dim]]) => {
        const si = Q.unitFor('SI', dim), entry = { id: s, tex: Q.symTex(s), name, si_unit: Q.label(si) || '(no unit)', dim: Q.dimKey(dim) };
        if (!symbols[s]) symbols[s] = { ...entry, in: [F.id] };
        else {
            symbols[s].in.push(F.id);
            if (symbols[s].dim !== entry.dim || symbols[s].name !== entry.name) symbols[s].also = `${name} (${entry.si_unit}) in ${F.id}`;
        }
    }));
    Object.values(symbols).filter(s => s.also).forEach(s => problems.push(`${b.key}: "${s.id}" is ${s.name} and also ${s.also}`));
    // two quantities printed with the same letter on one board would look like one
    const byTex = {};
    Object.values(symbols).forEach(s => (byTex[s.tex] = byTex[s.tex] || []).push(s));
    Object.entries(byTex).filter(([, l]) => l.length > 1).forEach(([t, l]) => problems.push(`${b.key}: "${t}" is printed for ${l.map(s => `${s.name} (${s.id})`).join(' and ')}`));
    out[b.key] = {
        key: b.key, class: b.class, subject: b.subject, title: b.title, chapter_id: b.chapter_id || null,
        formulas: formulas.map(F => ({ id: F.id, name: F.name, latex: F.latex })),
        symbols: Object.values(symbols).map(({ dim, ...s }) => s),
        constants: Object.values(symbols).filter(s => Q.CONSTANTS[s.id]).map(s => ({ id: s.id, tex: s.tex, value: Q.CONSTANTS[s.id] }))
    };
}
const file = path.join(NOTES, 'data/solve/formula_banks.json');
fs.writeFileSync(file, JSON.stringify(out, null, 1));
console.log(`${Object.keys(out).length} banks, ${new Set(BANKS.flatMap(b => b.formulas)).size} formulas → ${path.relative(process.cwd(), file)}`);
problems.forEach(p => console.log('  note: ' + p));
