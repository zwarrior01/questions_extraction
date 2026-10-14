// Throwaway probe: solve-build on self-written LOM records (my own numbers, not from any bank). Read-only.
const path = require('path');
const NOTES = path.resolve(__dirname, '../../../../../../../frontend/notes');
['math-core.js', 'math-quantity.js', 'math-formulas.js', 'math-route.js', 'math-motion.js'].forEach(f => require(path.join(NOTES, f)));
const S = require(path.join(NOTES, 'solve-build.js'));
const items = [
 { id: 'p1', kind: 'numerical', problem: 'A 3 kg block on a rough table (coefficient of kinetic friction 0.2) is tied by a light string over a smooth pulley to a 2 kg block hanging freely. Take g = 10 m/s². Find the tension.',
   given: [{ sym: 'm', case: 1, value: '3 kg', from: '3 kg block' }, { sym: 'mu', case: 1, value: '0.2', from: '0.2' }, { sym: 'm', case: 2, value: '2 kg', from: '2 kg block' },
           { sym: 'g', case: 1, value: '10 m/s^2', from: 'g = 10 m/s²' }, { sym: 'g', case: 2, same_as: 'g@1' }, { sym: 'a', case: 2, same_as: 'a@1' }, { sym: 'Tn', case: 2, same_as: 'Tn@1' }],
   find: 'Tn@1', formulas: ['body_table_rough@1', 'body_down@2'] },
 { id: 'p2', kind: 'numerical', problem: 'A crate slides down a rough ramp inclined at 37° with coefficient of kinetic friction 0.25. Take g = 10 m/s². Find its acceleration.',
   given: [{ sym: 'th', value: '37 °', from: '37°' }, { sym: 'mu', value: '0.25', from: '0.25' }, { sym: 'g', value: '10 m/s^2', from: 'g = 10 m/s²' }], find: 'a', formulas: ['incline_acc_friction'] },
];
for (const it of items) {
  const b = S.build(it);
  console.log(it.id, b.ok ? 'ok' : 'BAD', b.ok ? (b.answer && (b.answer.v ? JSON.stringify(b.answer) : b.answer)) : b.errors);
  if (b.ok) {
    const t = S.twin(it, 7);
    console.log('   twin:', t.problem ? t.problem.slice(0, 160) : t.reason);
    if (t.choices) t.choices.forEach((c, i) => console.log(`     ${i === t.answer ? '*' : ' '} ${c.text}  <- ${c.why || ''}`));
  }
}
