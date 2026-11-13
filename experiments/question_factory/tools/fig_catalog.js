/* Print the figure library's catalogue as JSON (tool, title, use_when, subjects, params, example), loaded exactly as
   tools/check_node.js loads it.   node tools/fig_catalog.js > catalog.json */
'use strict';
const path = require('path');
const NOTES = path.join(__dirname, '..', '..', '..', 'frontend', 'notes');
const F = require(path.join(NOTES, 'figures.js'));
['figures-bio.js', 'figures-bio-diversity.js', 'figures-bio-physiology.js', 'figures-bio-art.js', 'figures-bio-cell.js',
    'figures-phys.js', 'figures-phys-ext.js', 'figures-chem.js', 'figures-math.js', 'figures-math2.js', 'figures-math3.js', 'figures-math4.js',
    'figures-math5.js', 'figures-geom.js', 'figures-sci.js', 'figures-lab.js'].forEach(f => { try { require(path.join(NOTES, f)); } catch (e) { /* maths packs need math-core */ } });
process.stdout.write(JSON.stringify(F.catalog({})));
