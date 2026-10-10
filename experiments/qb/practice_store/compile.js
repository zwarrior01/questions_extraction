/* Offline packaging of existing reviewed supplied cases. No new physics or model calls. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../../..');
require(path.join(root, 'frontend/notes/figures.js'));
require(path.join(root, 'frontend/notes/llm-case-flow.js'));
require(path.join(root, 'frontend/notes/case-guided-data.js'));
const C = globalThis.QXLLMCaseFlow;
const D = globalThis.QXCaseGuidedData;
const redesigned = new Map();
if (!process.argv.includes('--legacy')) {
  const bank = JSON.parse(fs.readFileSync(path.join(root, 'frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v3.json'), 'utf8'));
  const issues = D.validate(bank);
  if (issues.length) throw Error(issues.join('; '));
  bank.families.forEach(f => redesigned.set(f.id, f));
}
const questions = [];
for (const file of ['bank.json', 'core-bank.json']) {
  const bank = JSON.parse(fs.readFileSync(path.join(root, 'frontend/notes/data/qb/case-pilot', file), 'utf8'));
  const issues = C.validate(bank);
  if (issues.length) throw Error(issues.join('; '));
  for (const original of bank.families) {
    const family = redesigned.get(original.id) || original;
    const guided = family.schema_version === 2;
    const cases = family.kind === 'decision' ? family.items : family.cases;
    cases.forEach((item, k) => {
      for (const variant of family.kind === 'decision' ? [{id: 'decision'}] : family.variants) {
        const seed = k + 1;
        const instance = (guided ? D : C).compile(family, item, variant.id, seed);
        const selected = structuredClone(item);
        if (family.kind !== 'decision') {
          selected.options = {[variant.id]: selected.options[variant.id]};
          selected.correct_option_index = {[variant.id]: selected.correct_option_index[variant.id]};
        }
        const one = {...family, [family.kind === 'decision' ? 'items' : 'cases']: [selected]};
        if (family.kind !== 'decision') one.variants = [variant];
        const snapshot = {family: one, case: selected, variant: variant.id, seed};
        const subsetErrors = (guided ? D : C).validate({...bank, schema: guided ? 'qx-guided-cases/v2' : bank.schema, families: [one]});
        if (subsetErrors.length) throw Error(subsetErrors.join('; '));
        questions.push({instance, snapshot, source_file: guided ? (family.provenance.worked_formula_revision ? 'redesign/phase1-bank.v3.json' : 'redesign/phase1-bank.v2.json') : file});
      }
    });
  }
}
if (new Set(questions.map(q => q.instance.id)).size !== questions.length) throw Error('Duplicate question IDs');
process.stdout.write(JSON.stringify(questions));
