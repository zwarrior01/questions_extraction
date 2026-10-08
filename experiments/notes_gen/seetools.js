// Bridge from Python to the "See it" explainer engines in frontend/notes, which run unchanged in Node (as figtools.js
// does for figures). notes_core.see_problems uses it so the page and the check share one calculation.
//   node seetools.js check -   stdin [{type, data}] → stdout [[problem, ...], ...] (one list per item, same order)
const path = require('path');
const fs = require('fs');
const NOTES = path.join(__dirname, '..', '..', 'frontend', 'notes');
const M = require(path.join(NOTES, 'math-core.js'));
require(path.join(NOTES, 'math-quantity.js'));
const CHECKS = {
    unit_chain: d => M.qty.chainProblems(d)
};

const [cmd, arg] = process.argv.slice(2);
if (cmd === 'check') {
    const items = JSON.parse(fs.readFileSync(arg === '-' || !arg ? 0 : arg, 'utf8'));
    process.stdout.write(JSON.stringify(items.map(it => {
        const f = CHECKS[it && it.type];
        if (!f) return [`no engine check for type ${JSON.stringify(it && it.type)}`];
        try { return f(it.data || {}); } catch (e) { return [`could not check: ${e.message}`]; }
    })));
} else {
    console.error('usage: node seetools.js check <items.json|->');
    process.exit(2);
}
