// Throwaway probe: can the qb-generic template schema express a LOM family? Mutate an in-memory copy of an existing
// MP template (nothing written) and read the validator's verdict.
const path = require('path'), fs = require('fs');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
const QX = require(path.join(NOTES, 'qb-core.js'));
require(path.join(NOTES, 'qb-generic.js'));
const t0 = JSON.parse(fs.readFileSync(path.join(NOTES, 'data/qb/templates/phys11.mip.vec_comp.v2.json'), 'utf8'));
const clone = x => JSON.parse(JSON.stringify(x));
console.log('baseline errors:', QX.validateTemplate(t0));
// (a) a chain step using a LOM library formula
const a = clone(t0); a.chain = [{ id: 'acc', formula: 'incline_acc_friction', find: 'a', in: { g: 'g', th: 'th', mu: 'mu' } }];
console.log('(a) formula incline_acc_friction:', QX.validateTemplate(a).slice(0, 4));
// (b) a two-body step needing simultaneous
const b = clone(t0); b.chain = [{ id: 'sys', local: 'simultaneous', in: {} }];
console.log('(b) local simultaneous:', QX.validateTemplate(b).slice(0, 3));
// (c) a free-body figure
const c = clone(t0); c.figure = { builder: 'free_body' };
console.log('(c) figure builder free_body:', QX.validateTemplate(c).slice(0, 3));
// (d) kind conceptual
const d = clone(t0); d.kind = 'conceptual';
console.log('(d) kind conceptual:', QX.validateTemplate(d).slice(0, 3));
