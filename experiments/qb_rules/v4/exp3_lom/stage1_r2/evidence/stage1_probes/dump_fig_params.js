// Throwaway: print params/compute availability of LOM-related figure tools (read-only).
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
const F = require(path.join(NOTES, 'figures.js'));
require(path.join(NOTES, 'figures-phys.js'));
const cat = F.catalog({});
const want = process.argv.slice(2);
for (const t of cat) {
  if (!want.includes(t.tool)) continue;
  console.log('==', t.tool, '|', t.subjects.join(','), '|', t.computes ? 'COMPUTES' : 'draw-only', '|', (t.title || '').slice(0, 90));
  console.log('   params:', Object.keys(t.params).join(', '));
}
console.log('total tools:', cat.length);
