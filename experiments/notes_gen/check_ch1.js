// Figure tools for NCERT Chemistry 11 Ch 1 (Some Basic Concepts of Chemistry), checked against the book's text and data.
//   node experiments/notes_gen/check_ch1.js        → prints a summary and every failure; exits 1 on failure
const path = require('path');
const N = f => path.join(__dirname, '..', '..', 'frontend', 'notes', f);
const F = require(N('figures.js'));
require(N('figures-phys.js'));
require(N('figures-chem.js'));
let pass = 0;
const fails = [];
const ok = (name, cond, detail = '') => { if (cond) pass++; else fails.push(`${name}${detail ? `: ${detail}` : ''}`); };
const near = (name, got, want, tol) => ok(name, Math.abs(got - want) <= tol, `got ${got}, want ${want} ± ${tol}`);
const draws = (tool, p) => { try { F.render(tool, p, { id: 'chk' }); return true; } catch (e) { return e.message; } };

/* ---- 1. concept_tree (Fig 1.2) */
{
    const M = { preset: 'matter' };
    const c = F.compute('concept_tree', M);
    ok('Fig 1.2 has the book\'s seven boxes', c.boxes.length === 7, c.boxes.length);
    const labels = c.boxes.map(b => b.label);
    ['Matter', 'Mixtures', 'Pure Substances', 'Homogeneous Mixtures', 'Heterogeneous Mixtures', 'Elements', 'Compounds']
        .forEach(l => ok(`Fig 1.2 box "${l}"`, labels.includes(l)));
    const par = Object.fromEntries(c.boxes.map(b => [b.id, b.parent]));
    ok('mixtures and pure substances come from matter', par.mixtures === 'matter' && par.pure === 'matter');
    ok('homogeneous and heterogeneous are mixtures', par.homogeneous === 'mixtures' && par.heterogeneous === 'mixtures');
    ok('elements and compounds are pure substances', par.elements === 'pure' && par.compounds === 'pure');
    const svg = F.render('concept_tree', M, { id: 'chk' });
    ok('book view: no panel text', !/Examples in the chapter|Sort this/.test(svg));
    ok('every box is tappable and lights', (svg.match(/data-act="node:/g) || []).length === 7 && /data-figpart="chk:node-compounds"/.test(svg));
    // the layout: the book's order left to right, parents over their children, no two boxes overlapping
    const t = F.families.concept_tree, xs = {};
    const re = /data-figpart="chk:node-(\w+)" data-act[^>]*><rect[^>]*><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"/g;
    let m; while ((m = re.exec(svg))) xs[m[1]] = { x: +m[2], y: +m[3], w: +m[4], h: +m[5] };
    const mid = k => xs[k].x + xs[k].w / 2;
    ok('bottom row in the book\'s order', ['homogeneous', 'heterogeneous', 'elements', 'compounds'].map(mid).every((v, i, a) => !i || v > a[i - 1]));
    near('matter centred over its two children', mid('matter'), (mid('mixtures') + mid('pure')) / 2, 0.2);
    near('mixtures centred over its two children', mid('mixtures'), (mid('homogeneous') + mid('heterogeneous')) / 2, 0.2);
    const rows = {};
    Object.entries(xs).forEach(([k, b]) => { (rows[b.y] = rows[b.y] || []).push(b); });
    ok('three rows', Object.keys(rows).length === 3);
    Object.values(rows).forEach(r => r.sort((a, b) => a.x - b.x).slice(1).forEach((b, i) => ok('boxes in a row do not overlap', b.x >= r[i].x + r[i].w + 10)));
    ok('the gap between the two families is wider', xs.elements.x - (xs.heterogeneous.x + xs.heterogeneous.w) > xs.heterogeneous.x - (xs.homogeneous.x + xs.homogeneous.w));
    // explore: a tap on a box shows its test and the chapter's examples
    const p1 = t.act(M, 'node:homogeneous');
    ok('tap selects', p1.selected === 'homogeneous');
    const c1 = F.compute('concept_tree', p1);
    ok('path matter → mixtures → homogeneous', c1.path.join() === 'matter,mixtures,homogeneous');
    ok('homogeneous examples are the book\'s', c1.examples.join() === 'sugar solution,air');
    ok('selected view draws the panel', /Examples in the chapter/.test(F.render('concept_tree', p1, { id: 'chk' })));
    ok('tap again clears', t.act(p1, 'node:homogeneous').selected === null);
    ok('compounds: only chemical methods separate them', /chemical methods/.test(F.compute('concept_tree', { preset: 'matter', selected: 'compounds' }).test));
    ok('mixtures: physical methods', /physical methods/.test(F.compute('concept_tree', { preset: 'matter', selected: 'mixtures' }).test));
    // quiz: every item's answer is a bottom box, every item is a substance the chapter names
    const Q = { preset: 'matter', quiz: true };
    const cq = F.compute('concept_tree', Q);
    ok('quiz starts with sugar solution', cq.item === 'sugar solution' && cq.answer === 'homogeneous');
    ok('quiz has 11 items', cq.of === 11);
    let q = t.act(Q, 'node:compounds');
    ok('wrong tap holds the item', !q.picked && q.wrong.join() === 'compounds');
    ok('wrong across the top fork asks the top question', /Ask at "Matter": Are all its particles the same/.test(F.compute('concept_tree', q).hint), F.compute('concept_tree', q).hint);
    q = t.act(q, 'node:heterogeneous');
    ok('wrong inside mixtures asks the mixtures question', /Ask at "Mixtures": Is its composition uniform/.test(F.compute('concept_tree', q).hint));
    const qa = t.act(Q, 'node:mixtures');
    ok('a tap on the right branch says go further', /Go one box further down/.test(F.compute('concept_tree', qa).hint));
    q = t.act(q, 'node:homogeneous');
    ok('right after wrong taps: no point, item done', q.picked === 'homogeneous' && q.score === 0 && q.tried === 1);
    ok('a tap after the answer does nothing', t.act(q, 'node:elements') === null);
    ok('next moves on', (n => n.quiz_at === 1 && n.picked === null && n.wrong.length === 0)(t.act(q, 'next')));
    let r = Object.assign({}, Q, { quiz_at: 2 });
    r = t.act(r, 'node:elements');
    ok('copper: element, right first time', r.picked === 'elements' && r.score === 1);
    ok('why shown after right', /copper atoms/.test(F.compute('concept_tree', r).why));
    ok('quiz wraps round', t.act(Object.assign({}, Q, { quiz_at: 10, picked: 'compounds' }), 'next').quiz_at === 0);
    const want = { 'sugar solution': 'homogeneous', air: 'homogeneous', 'salt and sugar': 'heterogeneous', water: 'compounds', glucose: 'compounds', copper: 'elements', sodium: 'elements', 'oxygen gas': 'elements', ammonia: 'compounds', 'carbon dioxide': 'compounds', 'grains and pulses with stones': 'heterogeneous' };
    for (let i = 0; i < 11; i++) { const ci = F.compute('concept_tree', Object.assign({}, Q, { quiz_at: i })); ok(`quiz: ${ci.item} → ${want[ci.item]}`, want[ci.item] === ci.answer); }
    for (const p of [M, p1, Q, q, r, Object.assign({}, Q, { wrong: ['elements', 'pure'] })]) ok(`concept_tree ${JSON.stringify(p).slice(0, 60)} draws`, draws('concept_tree', p) === true);
    // generic: any tree
    const own = { root: { label: 'Number', children: [{ label: 'Rational', children: [{ label: 'Integer' }, { label: 'Fraction' }] }, { label: 'Irrational' }] } };
    ok('a custom tree draws', draws('concept_tree', own) === true);
    ok('a custom tree with a wide parent does not overlap', draws('concept_tree', { root: { label: 'A', children: [{ label: 'A very long middle category name', children: [{ label: 'x' }] }, { label: 'B', children: [{ label: 'y' }] }] } }) === true);
    ok('refuses no tree', F.validate('concept_tree', {}).length > 0);
    ok('refuses a bad quiz answer', F.validate('concept_tree', { root: own.root, items: [{ name: 'π', answer: 'nope' }], quiz: true }).length > 0);
    ok('refuses duplicate ids', F.validate('concept_tree', { root: { label: 'A', children: [{ label: 'B' }, { label: 'B' }] } }).length > 0);
    ok('refuses an unknown selected box', F.validate('concept_tree', { preset: 'matter', selected: 'gas' }).length > 0);
}

console.log(`Chem 11 Ch 1 tools: ${pass} checks pass, ${fails.length} fail`);
fails.forEach(f => console.log('  FAIL', f));
process.exit(fails.length ? 1 : 0);
