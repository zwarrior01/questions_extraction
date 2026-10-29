// Figure tools for NCERT Chemistry 11 Ch 3 (Classification of Elements and Periodicity), checked against the book.
//   node experiments/notes_gen/check_ch3.js        → prints a summary and every failure; exits 1 on failure
const path = require('path');
const N = f => path.join(__dirname, '..', '..', 'frontend', 'notes', f);
const F = require(N('figures.js'));
require(N('figures-phys.js'));
require(N('figures-chem.js'));
const PT = F.chem.periodic, BY = s => F.chem.element(s);
let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const eq = (name, got, want) => ok(name, JSON.stringify(got) === JSON.stringify(want), `got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`);
const clean = (name, svg) => ok(`${name}: no NaN / undefined`, !/NaN|undefined/.test(svg));
const parts = svg => [...svg.matchAll(/data-figpart="chk:([^"]+)"/g)].map(m => m[1]);

/* ---- 1. periodic_table, long form (Fig 3.2) */
{
    const svg = F.render('periodic_table', { view: 'long' }, { id: 'chk' });
    clean('Fig 3.2', svg);
    const P = parts(svg), els = P.filter(p => p.startsWith('el-'));
    eq('Fig 3.2 draws all 118 elements once', [els.length, new Set(els).size], [118, 118]);
    ['s_block', 'p_block', 'd_block', 'f_block', 'lanthanoids', 'actinoids', 'group-1', 'group-17', 'group-18'].forEach(k => ok(`Fig 3.2 has part ${k}`, P.includes(k)));
    // period lengths 2, 8, 8, 18, 18, 32, 32 (NCERT §3.3)
    const per = [1, 2, 3, 4, 5, 6, 7].map(n => PT.members(`period-${n}`).length);
    eq('period lengths', per, [2, 8, 8, 18, 18, 32, 32]);
    eq('group 17', PT.members('group-17'), ['F', 'Cl', 'Br', 'I', 'At', 'Ts']);
    eq('lanthanoids Ce–Lu', [PT.members('lanthanoids').length, PT.members('lanthanoids')[0], PT.members('lanthanoids')[13]], [14, 'Ce', 'Lu']);
    eq('actinoids Th–Lr', [PT.members('actinoids').length, PT.members('actinoids')[0], PT.members('actinoids')[13]], [14, 'Th', 'Lr']);
    eq('metalloids as Fig 3.3 shades them', PT.members('metalloids'), ['Si', 'Ge', 'As', 'Sb', 'Te', 'Po', 'At']);
    // outer configurations as the book prints them
    const OC = { H: '1s¹', He: '1s²', Na: '3s¹', Ne: '2s²2p⁶', Al: '3s²3p¹', Sc: '3d¹4s²', Cr: '3d⁵4s¹', Fe: '3d⁶4s²', Cu: '3d¹⁰4s¹',
                 Pd: '4d¹⁰', La: '5d¹6s²', Ce: '4f¹5d¹6s²', Pr: '4f³5d⁰6s²', Gd: '4f⁷5d¹6s²', Lu: '4f¹⁴5d¹6s²', Th: '5f⁰6d²7s²', Rf: '', Og: '' };
    Object.entries(OC).forEach(([s, c]) => eq(`outer configuration of ${s}`, PT.outer(BY(s)), c));
    ok('H stands apart (book), not in group 1', !/data-figpart="chk:group-1"><g data-figpart="chk:el-h"/.test(svg) && P.includes('el-h'));
    ok('La and Ac stay in group 3', /data-figpart="chk:group-3">(?:(?!<\/g><g data-figpart="chk:group-4").)*el-la/.test(svg));
    ok('He sits in the p block (full shell)', /data-figpart="chk:p_block">.*el-he/.test(svg));
    // the book's colours: Na metal blue, Si metalloid, Cl non-metal, Ar noble, Fe peach, U actinoid pink
    const cell = s => (new RegExp(`data-figpart="chk:el-${s.toLowerCase()}"[^>]*><rect[^>]*fill:(#[0-9A-F]{6})`, 'i').exec(svg) || [])[1];
    eq('book colours', ['Na', 'Si', 'Cl', 'Ar', 'Fe', 'U', 'Ce'].map(cell), ['#BFE0F2', '#F3A88E', '#CDE6B5', '#F49AB2', '#FAD7A6', '#F1BCD7', '#F8CDB4']);
    // taps and readout
    const sel = F.act ? null : null;
    const fam = F.families.periodic_table;
    eq('tap selects an element', fam.act({}, 'el:Na').selected, 'Na');
    eq('tap a chip recolours', fam.act({}, 'color:ie1').color, 'ie1');
    const r = F.readout('periodic_table', { selected: 'Na' });
    ok('readout: Na is period 3, group 1, s-block', /Z = 11, period 3, group 1, s-block/.test(r[0][1]), r[0][1]);
    ok('readout: Na atomic radius 186 pm from NCERT Table 3.6', r.some(x => x[0] === 'atomic radius' && /^186 pm .*Table 3\.6/.test(x[1])));
    const heat = F.render('periodic_table', { color: 'ie1', chips: true }, { id: 'chk' });
    clean('heat map', heat);
    ok('heat map: noble-gas radius left out (vdW, §3.7.1)', !/>He<\/text><text[^>]*>\d/.test(F.render('periodic_table', { color: 'atomic_radius' }, { id: 'chk' })));
    // Play: the table fills in order of Z
    const f = F.compute('periodic_table', { at: 1 });
    eq('Play at 1 s shows Z ≤ 12', f.shown_upto, 12);
    ok('Play draws only the elements so far', parts(F.render('periodic_table', { at: 1 }, { id: 'chk' })).filter(p => p.startsWith('el-')).length === 12);
    ok('validate rejects unknown highlight', F.validate('periodic_table', { highlight: ['period-9'] }).length === 1);
}

/* ---- 2. blocks (Fig 3.3) and trends (Fig 3.7) */
{
    const svg = F.render('periodic_table', { view: 'blocks' }, { id: 'chk' });
    clean('Fig 3.3', svg);
    const P = parts(svg);
    eq('Fig 3.3 draws 118 elements', P.filter(p => p.startsWith('el-')).length, 118);
    ['2s', '7s', '3d', '6d', '2p', '7p', '4f', '5f', 's-BLOCK', 'p-BLOCK', 'd-BLOCK', 'f-BLOCK'].forEach(t => ok(`Fig 3.3 label ${t}`, svg.includes(`>${t}<`)));
    const blk = F.render('periodic_table', { view: 'blocks', color: 'block' }, { id: 'chk' });
    ok('block colours: He is s-block by its electrons', /el-he"[^>]*><rect[^>]*fill:rgba\(14,154,167/.test(blk));
    const tr = F.render('periodic_table', { view: 'trends' }, { id: 'chk' });
    clean('Fig 3.7', tr);
    ['atomic_radius', 'ionization_enthalpy', 'electron_gain_enthalpy', 'electronegativity', 'metallic_character', 'nonmetallic_character']
        .forEach(k => ok(`Fig 3.7 arrow ${k}`, parts(tr).includes(k)));
    ['Electron Gain Enthalpy', 'Ionization Enthalpy', 'Atomic Radius', 'Electronegativity', 'Nonmetallic Character', 'Metallic Character']
        .forEach(t => eq(`Fig 3.7 "${t}" on its arrows`, (tr.match(new RegExp(`>${t}<`, 'g')) || []).length, /Character/.test(t) ? 1 : 2));
    const lit = F.render('periodic_table', { view: 'trends', trend: 'ionization_enthalpy' }, { id: 'chk' });
    ok('a chosen trend fades the others', (lit.match(/opacity="0.22"/g) || []).length === 5);
}

/* ---- 3. mendeleev_table (Fig 3.1, Table 3.3) */
{
    const svg = F.render('mendeleev_table', {}, { id: 'chk' });
    clean('Fig 3.1', svg);
    const M = PT.mendeleev, w = s => M.find(r => r[3] === s);
    eq('Fig 3.1 entries (1 + 8 + 8 + 11 + 7 + 10 + 7 + 5 + 6 + 5 + 3)', M.length, 71);
    eq('Te 127.6 in group VI, I 126.9 in group VII, series 7', [w('Te').slice(0, 2), w('Te')[4], w('I').slice(0, 2), w('I')[4]], [[7, 'VI'], '127.6', [7, 'VII'], '126.9']);
    eq('Ga and Ge in series 5', [w('Ga')[4], w('Ge')[4]], ['70.0', '72.3']);
    eq('group VIII triads', M.filter(r => r[1] === 'VIII').map(r => r[3]), ['Fe', 'Co', 'Ni', 'Ru', 'Rh', 'Pd', 'Os', 'Ir', 'Pt']);
    ['R₂O', 'RO', 'R₂O₃', 'RO₂', 'R₂O₅', 'RO₃', 'R₂O₇', 'RO₄', 'RH₄', 'RH₃', 'RH₂', 'RH'].forEach(t => ok(`Fig 3.1 formula ${t}`, svg.includes(`>${t}<`)));
    const g = F.render('mendeleev_table', { gaps: true, inversion: true }, { id: 'chk' });
    ok('gaps replace Ga and Ge', /eka_aluminium/.test(g) && /eka_silicon/.test(g) && !/el-ga"/.test(g) && !/el-ge"/.test(g));
    eq('Table 3.3, eka-aluminium', PT.eka.Ga.rows.slice(0, 3).map(r => r.slice(1)), [['68', '70'], ['5.9', '5.94'], ['low', '302.93']]);
    eq('Table 3.3, eka-silicon', PT.eka.Ge.rows.slice(0, 3).map(r => r.slice(1)), [['72', '72.6'], ['5.5', '5.36'], ['high', '1231']]);
    ok('readout of a gap shows prediction → found', F.readout('mendeleev_table', { gaps: true, selected: 'Ge' }).some(r => r[0] === 'atomic weight' && r[1] === '72 → 72.6'));
    ok('inversion marked', /Te 127\.6 before I 126\.9/.test(g));
}

/* ---- 4. trend_plot (Figs 3.4–3.6): the book's numbers and reasons */
{
    const vals = (prop, list) => F.compute('trend_plot', { property: prop, series: [list] }).series[0].map(q => q.value);
    eq('Fig 3.4(a) radii, Table 3.6', vals('atomic_radius', ['Li', 'Be', 'B', 'C', 'N', 'O', 'F']), [152, 111, 88, 77, 74, 66, 64]);
    eq('Fig 3.4(b) group 1 radii', vals('atomic_radius', ['Li', 'Na', 'K', 'Rb', 'Cs']), [152, 186, 231, 244, 262]);
    eq('Fig 3.4(b) group 17 radii (Table 3.6)', vals('atomic_radius', ['F', 'Cl', 'Br', 'I']), [64, 99, 114, 133]);
    eq('Fig 3.6(a) ΔiH period 2', vals('ie1', ['Li', 'Be', 'B', 'C', 'N', 'O', 'F', 'Ne']), [520, 899, 801, 1086, 1402, 1314, 1681, 2080]);
    eq('Fig 3.6(b) ΔiH group 1', vals('ie1', ['Li', 'Na', 'K', 'Rb', 'Cs']), [520, 496, 419, 403, 374]);
    eq('Table 3.8 electronegativity period 2', vals('electronegativity', ['Li', 'Be', 'B', 'C', 'N', 'O', 'F']), [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]);
    const z = F.compute('trend_plot', { property: 'ie1', z_range: [1, 60] }).series[0];
    eq('Fig 3.5: Z = 1 to 60', [z.length, z[0].symbol, z[59].symbol], [60, 'H', 'Nd']);
    const max = z.reduce((a, b) => (b.value > a.value ? b : a)), mins = ['Li', 'Na', 'K', 'Rb', 'Cs'];
    eq('Fig 3.5: highest is He', max.symbol, 'He');
    mins.forEach(s => { const i = z.findIndex(q => q.symbol === s); ok(`Fig 3.5: ${s} is a minimum`, z[i].value < z[i - 1].value && z[i].value < z[i + 1].value); });
    ['Ne', 'Ar', 'Kr', 'Xe'].forEach(s => { const i = z.findIndex(q => q.symbol === s); ok(`Fig 3.5: ${s} is a peak`, z[i].value > z[i - 1].value && z[i].value > z[i + 1].value); });
    const why = s => F.compute('trend_plot', { property: 'ie1', series: [['Li', 'Be', 'B', 'C', 'N', 'O', 'F', 'Ne']], selected: s }).selected.why;
    ok('why B < Be: 2p less penetrating', /B loses a 2p electron, Be a 2s electron/.test(why('B')), why('B'));
    ok('why O < N: paired 2p electron', /two of the four 2p electrons share one orbital/.test(why('O')), why('O'));
    ok('why Ne: closed shell', /closed shell/.test(why('Ne')) && /2p⁶/.test(why('Ne')), why('Ne'));
    ok('why C > B: across the period', /Across period 2/.test(why('C')), why('C'));
    const w2 = F.compute('trend_plot', { property: 'atomic_radius', series: [['Li', 'Na', 'K']], selected: 'K' }).selected.why;
    ok('why K > Na: one more shell', /one more shell/.test(w2), w2);
    const svg = F.render('trend_plot', { property: 'ie1', series: [['Li', 'Be', 'B']], labels: 'value', x: [0, 10, 2], y: [500, 2500, 500] }, { id: 'chk' });
    clean('trend_plot', svg);
    ok('labels as the book: Li(520)', svg.includes('>Li(520)<') && svg.includes('>Be(899)<'));
    eq('every point is a tappable part', (svg.match(/data-act="pt:/g) || []).length, 3);
    ok('validate: unknown element', F.validate('trend_plot', { series: [['Xx']] }).length > 0);
}

/* ---- 5. the bank: every figure draws */
{
    const bank = require(N('data/figures/eb003ad4-1a17-4bdf-a66a-661c02ed2417.json'));
    eq('bank holds the 9 book figures', bank.figures.filter(f => f.origin === 'textbook').length, 9);
    bank.figures.forEach(f => {
        [['book', f.params], ['explore', f.explore && f.explore.params]].forEach(([k, p]) => {
            if (!p) return;
            const e = F.validate(f.tool, p);
            ok(`${f.id} ${k} validates`, !e.length, e.join('; '));
            if (!e.length) clean(`${f.id} ${k}`, F.render(f.tool, p, { id: 'chk' }));
        });
        ok(`${f.id} has a why`, !!(f.explore && f.explore.why && f.explore.why.length > 80));
    });
}

console.log(`Chem 11 Ch 3 tools: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
