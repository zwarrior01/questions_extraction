/* QXExplain chemistry tools (Claude, Oct 7 2026). A model writes only what it can state reliably (a formula, an
   equation, the given amounts); this file does the counting and the arithmetic, so the numbers are always right.
   The same rules live in experiments/notes_gen/chem/chem_formula.py, which notes_core.see_problems uses to check data.

   equation           {equation: "C3H8 + O2 -> CO2 + H2O", title?, order?: ["C","H","O"]}
                      atom table per side; "Step by step" balances by inspection; "Try it yourself" has +/− coefficients
   mole_bridge        {equation, given: {formula, amount, unit: g|mol|particles|L}, find: {formula, unit}, masses?, title?}
                      grams → moles → mole ratio → moles → grams (or particles, or litres of gas at STP)
   limiting           {equation, amounts: [{formula, amount, unit}], masses?, title?}   which reactant runs out first;
                      unit "molecules" with small counts also draws the molecules before and after
   formula_mass       {formula, masses?, unit?: "u" | "g mol^-1", title?}   atoms × atomic mass, and the mass per cent bar
   empirical          {composition: [{el, percent}], molar_mass?, masses?, title?}   % → moles → ÷ smallest → formula
   electron_fill      {element: "Cr" | 24, core?: bool, title?}   one electron at a time, each labelled Aufbau / Pauli / Hund
   reaction_particles {equation, title?}   reactant atoms regroup into the products; the atom count never changes

   Formulas: Ca(OH)2, CuSO4.5H2O (hydrate), SO4^2- / Fe^3+ (charge), e- (electron); states (g) (l) (s) (aq) allowed.
   masses: {"C": 12, "H": 1} overrides the NCERT Appendix II values when the book's worked problem rounds them. */
(function () {
    'use strict';
    const X = window.QXExplain, D = window.QXChemData;
    if (!X || !D) return;
    const esc = X.esc;
    const MASS = {}, NAME = {};
    D.symbols.forEach((s, i) => { MASS[s] = D.masses[i]; NAME[s] = D.names[i]; });
    const N_A = 6.022e23, V_STP = 22.7;
    const gcd = (a, b) => b ? gcd(b, a % b) : Math.abs(a);

    /* ---------- fractions (balancing by inspection meets 7/2 O2) ---------- */
    const Fr = (n, d = 1) => { if (d < 0) { n = -n; d = -d; } const g = gcd(Math.abs(n), d) || 1; return { n: n / g, d: d / g }; };
    const fadd = (a, b) => Fr(a.n * b.d + b.n * a.d, a.d * b.d), fmul = (a, b) => Fr(a.n * b.n, a.d * b.d);
    const fdiv = (a, b) => Fr(a.n * b.d, a.d * b.n), fneg = a => Fr(-a.n, a.d);
    const fstr = a => a.d === 1 ? String(a.n) : `${a.n}/${a.d}`;
    const fhtml = a => a.d === 1 ? String(a.n) : `<span class="ex-fr"><sup>${a.n}</sup>⁄<sub>${a.d}</sub></span>`;

    /* ---------- formulas ---------- */
    function parse(formula) {
        let f = String(formula).trim();
        if (/^e\^?-$/.test(f)) return { '+': -1 };
        let charge = 0;
        const m = f.match(/\^?(\d*)([+-])$/);
        if (m) { charge = (m[1] ? +m[1] : 1) * (m[2] === '+' ? 1 : -1); f = f.slice(0, m.index); }
        const counts = {};
        f.split(/[.·*]/).forEach((part, k) => {
            let mult = 1;
            const mm = part.match(/^(\d+)(?=[A-Z(\[])/);
            if (mm && k > 0) { mult = +mm[1]; part = part.slice(mm[0].length); }
            const g = group(part);
            for (const el in g) counts[el] = (counts[el] || 0) + g[el] * mult;
        });
        if (charge) counts['+'] = charge;
        if (!Object.keys(counts).length) throw new Error(`empty formula "${formula}"`);
        return counts;
    }
    function group(s) {
        const stack = [{}];
        let i = 0;
        while (i < s.length) {
            const c = s[i];
            if (c === '(' || c === '[') { stack.push({}); i++; }
            else if (c === ')' || c === ']') {
                if (stack.length < 2) throw new Error(`unbalanced bracket in "${s}"`);
                const g = stack.pop(); i++;
                const m = s.slice(i).match(/^\d+/), n = m ? +m[0] : 1;
                i += m ? m[0].length : 0;
                for (const el in g) stack[stack.length - 1][el] = (stack[stack.length - 1][el] || 0) + g[el] * n;
            } else {
                const m = s.slice(i).match(/^([A-Z][a-z]?)(\d*)/);
                if (!m) throw new Error(`cannot read "${s.slice(i)}" in "${s}"`);
                if (!(m[1] in MASS)) throw new Error(`unknown element "${m[1]}"`);
                const top = stack[stack.length - 1];
                top[m[1]] = (top[m[1]] || 0) + (m[2] ? +m[2] : 1);
                i += m[0].length;
            }
        }
        if (stack.length !== 1) throw new Error(`unbalanced bracket in "${s}"`);
        return stack[0];
    }
    // C3H8 → C₃H₈ as HTML; CuSO4.5H2O → CuSO₄·5H₂O; SO4^2- → SO₄²⁻
    function fhtmlFormula(formula) {
        let f = String(formula).trim(), charge = '';
        const m = f.match(/\^?(\d*)([+-])$/);
        if (m) { charge = `<sup>${m[1]}${m[2] === '-' ? '−' : '+'}</sup>`; f = f.slice(0, m.index); }
        const body = f.split(/[.·*]/).map((p, k) => {
            let lead = '';
            const mm = k ? p.match(/^\d+/) : null;
            if (mm) { lead = mm[0]; p = p.slice(lead.length); }
            return lead + esc(p).replace(/([A-Za-z)\]])(\d+)/g, '$1<sub>$2</sub>');
        }).join('·');
        return `<span class="ex-fm">${body}${charge}</span>`;
    }
    const massTable = over => Object.assign({}, MASS, over || {});
    // masses may also name a whole formula ({"NH3": 17.0}) when the book uses a rounded molar mass
    const molarMass = (formula, over) => {
        if (over && over[formula] != null) return +over[formula];
        const M = massTable(over), a = parse(formula);
        return Object.keys(a).filter(k => k !== '+').reduce((s, el) => s + M[el] * a[el], 0);
    };
    // the working for a molar mass: "12.01 + 4 × 1.008 = 16.04"
    const massWorking = (formula, over) => {
        if (over && over[formula] != null) return 'as the book takes it';
        const M = massTable(over), a = parse(formula);
        return Object.keys(a).filter(k => k !== '+').map(el => `${a[el] > 1 ? `${a[el]} × ` : ''}${+M[el]}`).join(' + ');
    };

    /* ---------- numbers: 3–4 significant figures; very large or small as a × 10ⁿ ---------- */
    function num(v, sig = 4) {
        if (!isFinite(v)) return '—';
        const a = Math.abs(v);
        if (a !== 0 && (a >= 1e5 || a < 1e-3)) {
            const e = Math.floor(Math.log10(a)), mant = v / 10 ** e;
            return `${+mant.toPrecision(sig)} × 10<sup>${e}</sup>`;
        }
        return String(+v.toPrecision(sig));
    }
    const dec = v => String(+(+v).toFixed(3));

    /* ---------- equations ---------- */
    function splitSpecies(s) {
        s = s.trim();
        let state = '';
        const st = s.match(/\((?:s|l|g|aq)\)$/);
        if (st) { state = st[0]; s = s.slice(0, st.index).trim(); }
        const m = s.match(/^(\d+(?:\/\d+)?)\s*(?=[A-Z(\[e])/);
        let coef = null;
        if (m) { const [n, d] = m[1].split('/'); coef = Fr(+n, d ? +d : 1); s = s.slice(m[0].length); }
        return { coef, formula: s, state };
    }
    function nullspaceOne(rows, ncols) {
        const A = rows.map(r => r.map(v => Fr(v)));
        const piv = [];
        let r = 0;
        for (let c = 0; c < ncols; c++) {
            const p = A.findIndex((row, i) => i >= r && row[c].n !== 0);
            if (p < 0) continue;
            [A[r], A[p]] = [A[p], A[r]];
            const lead = A[r][c];
            A[r] = A[r].map(v => fdiv(v, lead));
            A.forEach((row, i) => {
                if (i !== r && row[c].n !== 0) { const k = row[c]; A[i] = row.map((v, j) => fadd(v, fneg(fmul(k, A[r][j])))); }
            });
            piv.push(c); r++;
        }
        const free = [...Array(ncols).keys()].filter(c => !piv.includes(c));
        if (free.length !== 1) return null;
        const x = Array(ncols).fill(Fr(0));
        x[free[0]] = Fr(1);
        piv.forEach((c, i) => { x[c] = fneg(A[i][free[0]]); });
        const l = x.reduce((acc, v) => acc * v.d / gcd(acc, v.d), 1);
        let xi = x.map(v => v.n * l / v.d);
        if (xi.every(v => v < 0)) xi = xi.map(v => -v);
        if (xi.some(v => v <= 0)) return null;
        const g = xi.reduce(gcd);
        return xi.map(v => v / g);
    }
    function equation(text) {
        const sides = String(text).trim().split(/\s*(?:->|→|⟶|=)\s*/);
        if (sides.length !== 2) throw new Error(`an equation needs one arrow: "${text}"`);
        const species = [];
        sides.forEach((side, k) => side.trim().split(/\s+\+\s+/).forEach(s => {
            const sp = splitSpecies(s);
            species.push(Object.assign(sp, { side: k, atoms: parse(sp.formula) }));
        }));
        const keys = [...new Set(species.flatMap(s => Object.keys(s.atoms)))].sort((a, b) => (a === '+') - (b === '+'));
        const rows = keys.map(k => species.map(s => (s.atoms[k] || 0) * (s.side ? -1 : 1)));
        let co = nullspaceOne(rows, species.length);
        const written = species.some(s => s.coef);
        if (written) {
            const g = species.map(s => s.coef || Fr(1));
            const bad = keys.filter((k, i) => rows[i].reduce((acc, v, j) => fadd(acc, fmul(Fr(v), g[j])), Fr(0)).n !== 0);
            if (bad.length) throw new Error(`"${text}" is not balanced for ${bad.join(', ')}`);
            if (!co) co = g.map(f => f.n / f.d);
        }
        if (!co) throw new Error(`"${text}" has no single balanced form; write the coefficients`);
        return { species, keys, rows, co, nR: species.filter(s => !s.side).length };
    }
    const eqHTML = (eq, coefs, opts = {}) => {
        const part = (s, i) => {
            const c = coefs ? coefs[i] : null;
            const cTxt = c == null ? '' : typeof c === 'object' ? (c.n === c.d ? '' : fhtml(c)) : c === 1 ? '' : String(c);
            const cls = [opts.lit && opts.lit.includes(i) ? 'lit' : '', opts.dim && opts.dim.includes(i) ? 'dim' : ''].join(' ');
            return `<span class="ex-sp ${cls}"><b class="ex-co">${cTxt}</b>${fhtmlFormula(s.formula)}${s.state ? `<small>${esc(s.state)}</small>` : ''}</span>`;
        };
        const R = eq.species.map((s, i) => [s, i]).filter(([s]) => !s.side), P = eq.species.map((s, i) => [s, i]).filter(([s]) => s.side);
        return `${R.map(([s, i]) => part(s, i)).join('<span class="ex-op">+</span>')}<span class="ex-op ex-arrow">→</span>${P.map(([s, i]) => part(s, i)).join('<span class="ex-op">+</span>')}`;
    };
    const elName = k => k === '+' ? 'charge' : k;

    /* each tool keeps its computed model here between render() and wire() */
    const MODELS = new Map();
    let NEXT = 0;
    const keep = m => { const id = `xc${++NEXT}`; MODELS.set(id, m); return id; };
    const fail = (e) => `<p class="ex-missing">${esc(e.message || e)}</p>`;

    /* ============ equation balancer ============ */
    // balancing by inspection, as taught: keep 1 before the most complex substance, then balance one element at a time
    // (others first, then H, then O), allowing a fraction, and clear fractions at the end
    function inspect(eq, order) {
        const n = eq.species.length, total = s => Object.entries(s.atoms).filter(([k]) => k !== '+').reduce((a, [, v]) => a + v, 0);
        const first = eq.species.reduce((b, s, i) => total(s) > total(eq.species[b]) ? i : b, 0);
        const els = eq.keys.filter(k => k !== '+');
        const inN = k => eq.species.filter(s => s.atoms[k]).length;
        const ord = order && order.length ? order.concat(els.filter(e => !order.includes(e)))
            : els.slice().sort((a, b) => ((a === 'O') * 2 + (a === 'H')) - ((b === 'O') * 2 + (b === 'H')) || inN(a) - inN(b) || els.indexOf(a) - els.indexOf(b));
        if (eq.keys.includes('+')) ord.push('+');
        const co = Array(n).fill(null);
        co[first] = Fr(1);
        const F = i => fhtmlFormula(eq.species[i].formula);
        const sgn = i => eq.species[i].side ? -1 : 1;
        const idxOf = k => eq.species.map((s, i) => s.atoms[k] ? i : -1).filter(i => i >= 0);
        // what the fixed coefficients contribute to row k (left minus right)
        const fixedSum = (k, skip) => idxOf(k).filter(i => !skip.includes(i)).reduce((a, i) => fadd(a, fmul(co[i], Fr(eq.species[i].atoms[k] * sgn(i)))), Fr(0));
        const steps = [{ co: co.slice(), say: `Count the atoms of each element on both sides. Start with the most complex substance, ${F(first)}: keep 1 in front of it.`, lit: [first] }];
        let progress = true;
        while (co.includes(null) && progress) {
            progress = false;
            for (const k of ord) {
                const idx = idxOf(k);
                const open = idx.filter(i => co[i] === null);
                if (open.length !== 1) continue;
                const j = open[0];
                const c = fdiv(fneg(fixedSum(k, [j])), Fr(eq.species[j].atoms[k] * sgn(j)));
                if (c.n <= 0) { progress = false; break; }
                co[j] = c;
                const have = idx.filter(i => i !== j && eq.species[i].side === eq.species[j].side).length;
                const side = eq.species[j].side ? 'right' : 'left';
                const cnt = idx.filter(i => eq.species[i].side !== eq.species[j].side).reduce((a, i) => fadd(a, fmul(co[i], Fr(eq.species[i].atoms[k]))), Fr(0));
                steps.push({ co: co.slice(), el: k, lit: [j], say: k === '+'
                    ? `Balance the charge: ${fstr(c)} in front of ${F(j)} makes the total charge equal on both sides.`
                    : `Balance ${elName(k)}: the other side has ${fstr(cnt)} ${k} atom${cnt.n === cnt.d ? '' : 's'}, so put ${fstr(c)} in front of ${F(j)}${have ? ` (counting the ${k} already on the ${side})` : ''}.` });
                progress = true;
                break;
            }
            if (progress || !co.includes(null)) continue;
            // two substances left that only two rows mention (Fe²⁺ and Fe³⁺: iron and charge): solve the pair together
            const rowsK = ord.map(k => ({ k, open: idxOf(k).filter(i => co[i] === null) })).filter(r => r.open.length === 2);
            for (const r1 of rowsK) {
                const r2 = rowsK.find(r => r !== r1 && r.open.every(i => r1.open.includes(i)));
                if (!r2) continue;
                const [a, b] = r1.open;
                const m = rk => [Fr(eq.species[a].atoms[rk] * sgn(a)), Fr(eq.species[b].atoms[rk] * sgn(b)), fneg(fixedSum(rk, [a, b]))];
                const [a1, b1, c1] = m(r1.k), [a2, b2, c2] = m(r2.k);
                const det = fadd(fmul(a1, b2), fneg(fmul(a2, b1)));
                if (det.n === 0) continue;
                const x = fdiv(fadd(fmul(c1, b2), fneg(fmul(c2, b1))), det), y = fdiv(fadd(fmul(a1, c2), fneg(fmul(a2, c1))), det);
                if (x.n <= 0 || y.n <= 0) continue;
                co[a] = x; co[b] = y;
                steps.push({ co: co.slice(), el: r2.k, lit: [a, b], say: `${F(a)} and ${F(b)} are the only substances left, and both ${elName(r1.k)} and ${elName(r2.k)} depend on them: balance the two together. ${fstr(x)} ${F(a)} and ${fstr(y)} ${F(b)} make both equal.` });
                progress = true;
                break;
            }
        }
        if (co.includes(null)) {   // not solvable this way: give the answer in one step
            steps.push({ co: eq.co.map(v => Fr(v)), lit: [...Array(n).keys()], say: 'This one cannot be done one element at a time; solving all the atom counts together gives these coefficients.' });
            steps.push({ co: steps[steps.length - 1].co, done: true, lit: [], say: 'Every element (and the charge) now has the same count on both sides: the equation is balanced.' });
            return steps;
        }
        const l = co.reduce((a, c) => a * c.d / gcd(a, c.d), 1);
        if (l > 1) steps.push({ co: co.map(c => fmul(c, Fr(l))), lit: [...Array(n).keys()], say: `A fraction is not allowed in the final equation: multiply every coefficient by ${l}.` });
        const last = steps[steps.length - 1].co;
        const g = last.map(c => c.n).reduce(gcd);
        if (g > 1) steps.push({ co: last.map(c => Fr(c.n / g)), lit: [...Array(n).keys()], say: `Divide every coefficient by ${g} for the lowest whole numbers.` });
        steps.push({ co: steps[steps.length - 1].co, done: true, lit: [], say: 'Every element (and the charge) now has the same count on both sides: the equation is balanced.' });
        return steps;
    }
    function countTable(eq, co, litEl) {
        const val = c => c == null ? Fr(1) : typeof c === 'object' ? c : Fr(c);
        return `<table class="ex-eq-table"><thead><tr><th>Element</th><th>Left</th><th>Right</th><th></th></tr></thead><tbody>${eq.keys.map(k => {
            const side = s => eq.species.map((sp, i) => [sp, i]).filter(([sp]) => sp.side === s).reduce((a, [sp, i]) => fadd(a, fmul(val(co[i]), Fr(sp.atoms[k] || 0))), Fr(0));
            const L = side(0), R = side(1), ok = L.n * R.d === R.n * L.d;
            return `<tr class="${ok ? 'ok' : 'off'} ${k === litEl ? 'lit' : ''}"><td>${k === '+' ? 'Charge' : `${esc(k)} <small>${esc(NAME[k] || '')}</small>`}</td><td>${fhtml(L)}</td><td>${fhtml(R)}</td><td>${ok ? '✓' : '✗'}</td></tr>`;
        }).join('')}</tbody></table>`;
    }
    function equationTool(d, inl) {
        let eq;
        try { eq = equation(d.equation); } catch (e) { return fail(e); }
        const steps = inspect(eq, d.order);
        const id = keep({ eq, steps });
        const s0 = steps[0];
        return `<div class="ex ex-eqn" data-xc="${id}" data-xc-kind="equation">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <div class="ex-tabs" role="tablist"><button type="button" class="ex-tab on" data-xc-mode="steps">Step by step</button><button type="button" class="ex-tab" data-xc-mode="try">Try it yourself</button></div>
            <div class="ex-eq-line" data-xc-line>${eqHTML(eq, s0.co, { lit: s0.lit, dim: s0.co.map((c, i) => c === null ? i : -1) })}</div>
            <div data-xc-table>${countTable(eq, s0.co)}</div>
            <p class="ex-eq-say" data-xc-say aria-live="polite">${s0.say}</p>
            <div class="ex-step-bar" data-xc-stepbar><button type="button" class="ex-btn" data-xc-prev disabled>← Back</button>
                <span class="ex-step-count">Step 1 of ${steps.length}</span><button type="button" class="ex-btn ex-btn-main" data-xc-next>Next step →</button></div>
            <p class="ex-hint">Only the big numbers in front may change. Changing a subscript (H<sub>2</sub>O → H<sub>2</sub>O<sub>2</sub>) makes a different substance.</p></div>`;
    }
    function wireEquation(box, m) {
        const { eq, steps } = m;
        const line = box.querySelector('[data-xc-line]'), table = box.querySelector('[data-xc-table]'), say = box.querySelector('[data-xc-say]');
        const bar = box.querySelector('[data-xc-stepbar]'), prev = box.querySelector('[data-xc-prev]'), next = box.querySelector('[data-xc-next]');
        const count = bar.querySelector('.ex-step-count');
        let i = 0, mode = 'steps';
        const tryCo = eq.species.map(() => 1);
        const showStep = () => {
            const s = steps[i];
            line.innerHTML = eqHTML(eq, s.co, { lit: s.lit, dim: s.co.map((c, k) => c === null ? k : -1) });
            table.innerHTML = countTable(eq, s.co, s.el);
            say.innerHTML = s.say;
            say.className = `ex-eq-say ${s.done ? 'ok' : ''}`;
            prev.disabled = i === 0; next.disabled = i === steps.length - 1;
            count.textContent = `Step ${i + 1} of ${steps.length}`;
        };
        const showTry = () => {
            line.innerHTML = eq.species.map((s, k) => `${k === eq.nR ? '<span class="ex-op ex-arrow">→</span>' : k ? '<span class="ex-op">+</span>' : ''}
                <span class="ex-sp ex-sp-try"><span class="ex-stepper"><button type="button" data-xc-dn="${k}" aria-label="Fewer ${esc(s.formula)}">−</button><b>${tryCo[k]}</b><button type="button" data-xc-up="${k}" aria-label="More ${esc(s.formula)}">+</button></span>${fhtmlFormula(s.formula)}</span>`).join('');
            table.innerHTML = countTable(eq, tryCo);
            const off = box.querySelectorAll('.ex-eq-table tr.off').length;
            const g = tryCo.reduce(gcd);
            say.className = `ex-eq-say ${off ? '' : 'ok'}`;
            say.textContent = off ? `${off} element${off > 1 ? 's are' : ' is'} not balanced yet (✗). Change the coefficients.`
                : g > 1 ? `Balanced, but every coefficient divides by ${g}: use the lowest whole numbers.` : 'Balanced! Every element has the same count on both sides.';
        };
        box.addEventListener('click', e => {
            const t = e.target.closest('button');
            if (!t) return;
            if (t.dataset.xcMode) {
                mode = t.dataset.xcMode;
                box.querySelectorAll('.ex-tab').forEach(b => b.classList.toggle('on', b === t));
                bar.hidden = mode !== 'steps';
                mode === 'steps' ? showStep() : showTry();
            } else if (t.hasAttribute('data-xc-prev') && i > 0) { i--; showStep(); }
            else if (t.hasAttribute('data-xc-next') && i < steps.length - 1) { i++; showStep(); }
            else if (t.dataset.xcUp != null) { tryCo[+t.dataset.xcUp] = Math.min(30, tryCo[+t.dataset.xcUp] + 1); showTry(); }
            else if (t.dataset.xcDn != null) { tryCo[+t.dataset.xcDn] = Math.max(1, tryCo[+t.dataset.xcDn] - 1); showTry(); }
        });
    }

    /* ============ mole bridge: amount of one substance → amount of another ============ */
    const UNIT = { g: 'g', mol: 'mol', particles: 'particles', L: 'L' };
    function bridgeModel(d) {
        const eq = equation(d.equation);
        const sp = eq.species.map(s => s.formula);
        const gi = sp.indexOf(d.given.formula), fi = sp.indexOf(d.find.formula);
        if (gi < 0 || fi < 0) throw new Error(`${gi < 0 ? d.given.formula : d.find.formula} is not in the equation`);
        if (!UNIT[d.given.unit] || !UNIT[d.find.unit]) throw new Error('units must be g, mol, particles or L');
        return { eq, gi, fi, d, vm: d.molar_volume || V_STP };
    }
    function bridgeNodes(m, amount) {
        const { eq, gi, fi, d, vm } = m;
        const G = eq.species[gi].formula, F = eq.species[fi].formula;
        const nodes = [{ v: amount, unit: d.given.unit, f: G }], arrows = [];
        let mol = amount;
        const toMol = (u, f) => u === 'g' ? { op: '÷', k: molarMass(f, d.masses), txt: `molar mass of ${fhtmlFormula(f)}`, unit: 'g mol<sup>−1</sup>', work: `${massWorking(f, d.masses)} = ${num(molarMass(f, d.masses))}` }
            : u === 'particles' ? { op: '÷', k: N_A, txt: 'Avogadro constant', unit: 'mol<sup>−1</sup>' }
            : u === 'L' ? { op: '÷', k: vm, txt: 'molar volume of a gas at STP', unit: 'L mol<sup>−1</sup>' } : null;
        const a = toMol(d.given.unit, G);
        if (a) { mol = amount / a.k; arrows.push(a); nodes.push({ v: mol, unit: 'mol', f: G }); }
        if (fi !== gi) {
            const r = eq.co[fi] / eq.co[gi];
            arrows.push({ op: '×', k: r, ratio: true, txt: `mole ratio from the equation: ${eq.co[gi]} ${fhtmlFormula(G)} → ${eq.co[fi]} ${fhtmlFormula(F)}`, frac: `${eq.co[fi]}/${eq.co[gi]}` });
            mol *= r; nodes.push({ v: mol, unit: 'mol', f: F });
        }
        const b = toMol(d.find.unit, F);
        if (b) { arrows.push(Object.assign({}, b, { op: '×' })); nodes.push({ v: mol * b.k, unit: d.find.unit, f: F }); }
        return { nodes, arrows };
    }
    const unitTxt = u => u === 'particles' ? 'particles' : u;
    function bridgeHTML(m, amount) {
        const { nodes, arrows } = bridgeNodes(m, amount);
        return nodes.map((n, i) => `${i ? `<div class="ex-br-arrow" data-xc-part="${2 * i - 1}"><span class="ex-br-op">${arrows[i - 1].op} ${arrows[i - 1].frac || num(arrows[i - 1].k)}${arrows[i - 1].unit ? ` ${arrows[i - 1].unit}` : ''}</span>
                <span class="ex-br-why">${arrows[i - 1].txt}${arrows[i - 1].work ? `: ${arrows[i - 1].work}` : ''}</span></div>` : ''}
            <div class="ex-br-node ${i === nodes.length - 1 ? 'end' : i ? '' : 'start'} ${n.unit === 'mol' ? 'mol' : ''}" data-xc-part="${2 * i}">
                <span class="ex-br-v">${num(n.v)} ${unitTxt(n.unit)}</span><span class="ex-br-f">${fhtmlFormula(n.f)}</span></div>`).join('');
    }
    function moleBridge(d, inl) {
        let m;
        try { m = bridgeModel(d); } catch (e) { return fail(e); }
        const id = keep(m);
        const parts = 2 * bridgeNodes(m, +d.given.amount).nodes.length - 1;
        return `<div class="ex ex-bridge" data-xc="${id}" data-xc-kind="bridge" data-parts="${parts}">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <div class="ex-eq-line small">${eqHTML(m.eq, m.eq.co, { lit: [m.gi, m.fi] })}</div>
            <label class="ex-br-in">Start with <input type="number" min="0" step="any" value="${+d.given.amount}" data-xc-amount> ${unitTxt(d.given.unit)} of ${fhtmlFormula(d.given.formula)}; find ${unitTxt(d.find.unit) === 'mol' ? 'moles' : unitTxt(d.find.unit)} of ${fhtmlFormula(d.find.formula)}</label>
            <div class="ex-br" data-xc-flow>${bridgeHTML(m, +d.given.amount)}</div>
            <div class="ex-step-bar"><button type="button" class="ex-btn ex-btn-main" data-xc-next>Next step →</button><button type="button" class="ex-btn" data-xc-all>Show all</button></div>
            <p class="ex-hint">Every route goes through moles: the equation's numbers count moles, not grams.</p></div>`;
    }
    function wireBridge(box, m) {
        const flow = box.querySelector('[data-xc-flow]'), input = box.querySelector('[data-xc-amount]');
        const next = box.querySelector('[data-xc-next]'), parts = +box.dataset.parts;
        let shown = 1;
        const apply = () => {
            flow.querySelectorAll('[data-xc-part]').forEach(p => p.classList.toggle('hide', +p.dataset.xcPart >= shown));
            next.disabled = shown >= parts;
        };
        input.addEventListener('input', () => {
            const v = parseFloat(input.value);
            if (!(v > 0)) return;
            flow.innerHTML = bridgeHTML(m, v);
            apply();
        });
        next.addEventListener('click', () => { shown = Math.min(parts, shown + 2); apply(); });
        box.querySelector('[data-xc-all]').addEventListener('click', () => { shown = parts; apply(); });
        apply();
    }

    /* ============ limiting reagent ============ */
    function limitingModel(d) {
        const eq = equation(d.equation);
        const sp = eq.species.map(s => s.formula);
        const rows = (d.amounts || []).map(a => {
            const i = sp.indexOf(a.formula);
            if (i < 0 || eq.species[i].side) throw new Error(`${a.formula} is not a reactant in the equation`);
            const mol = a.unit === 'g' || a.unit === 'kg' ? a.amount * (a.unit === 'kg' ? 1000 : 1) / molarMass(a.formula, d.masses) : a.unit === 'molecules' || a.unit === 'mol' ? +a.amount
                : a.unit === 'L' ? a.amount / (d.molar_volume || V_STP) : a.amount / N_A;
            return { i, a, mol, per: mol / eq.co[i] };
        });
        if (rows.length < 2) throw new Error('limiting needs amounts of at least two reactants');
        const lim = rows.reduce((b, r) => r.per < b.per ? r : b, rows[0]);
        rows.forEach(r => { r.used = lim.per * eq.co[r.i]; r.left = r.mol - r.used; });
        const products = eq.species.map((s, i) => [s, i]).filter(([s]) => s.side).map(([s, i]) => ({ i, f: s.formula, mol: lim.per * eq.co[i] }));
        return { eq, rows, lim, products, d };
    }
    function limiting(d, inl) {
        let m;
        try { m = limitingModel(d); } catch (e) { return fail(e); }
        const { eq, rows, lim, products } = m;
        const molecules = rows.every(r => r.a.unit === 'molecules');
        const u = molecules ? 'molecules' : 'mol';
        const max = Math.max(...rows.map(r => r.mol));
        const amt = r => r.a.unit === 'g' || r.a.unit === 'kg' ? `${r.a.unit === 'kg' ? `${num(r.a.amount)} kg = ` : ''}${num(r.a.amount * (r.a.unit === 'kg' ? 1000 : 1))} g ÷ ${num(molarMass(r.a.formula, d.masses))} g mol<sup>−1</sup> = ` : '';
        const rowHTML = r => `<div class="ex-lim-row ${r === lim ? 'lim' : ''}">
            <div class="ex-lim-head"><b>${fhtmlFormula(r.a.formula)}</b><span>${amt(r)}${num(r.mol)} ${u}${eq.co[r.i] > 1 ? ` · ÷ ${eq.co[r.i]} (its coefficient) = ${num(r.per)}` : ''}</span></div>
            <div class="ex-lim-bar"><span class="ex-lim-used" style="--w:${r.used / max * 100}%"></span><span class="ex-lim-left" style="--w:${Math.max(0, r.left) / max * 100}%"></span></div>
            <div class="ex-lim-note">${r === lim ? `Used up completely: <b>limiting reagent</b>` : `Uses ${num(r.used)} ${u}; <b>${num(r.left)} ${u} left over</b> (in excess)`}</div></div>`;
        const kg = rows.every(r => r.a.unit === 'kg');
        const prodTxt = products.map(p => `${num(p.mol)} ${u} ${fhtmlFormula(p.f)}${!molecules ? ` (${num(p.mol * molarMass(p.f, d.masses) / (kg ? 1000 : 1))} ${kg ? 'kg' : 'g'})` : ''}`).join(', ');
        const chips = (f, k, cls = '') => Array.from({ length: Math.round(k) }, () => `<span class="ex-chip ${cls}">${fhtmlFormula(f)}</span>`).join('');
        const particles = molecules && rows.every(r => r.mol <= 16) && products.every(p => Math.abs(p.mol - Math.round(p.mol)) < 1e-9 && p.mol <= 16)
            ? `<div class="ex-lim-pics"><div><h5>Before</h5>${rows.map(r => chips(r.a.formula, r.mol, `exc${rows.indexOf(r) % 6}`)).join('')}</div>
                <div><h5>After</h5>${products.map(p => chips(p.f, p.mol, 'exc2 prod')).join('')}${rows.filter(r => r.left > 1e-9).map(r => chips(r.a.formula, r.left, `exc${rows.indexOf(r) % 6} spare`)).join('')}</div></div>` : '';
        return `<div class="ex ex-lim">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <div class="ex-eq-line small">${eqHTML(eq, eq.co)}</div>
            <p class="ex-gloss" style="margin-top:4px">Divide each reactant's moles by its coefficient: the smallest result runs out first.</p>
            ${rows.map(rowHTML).join('')}${particles}
            <p class="ex-lim-out">${fhtmlFormula(lim.a.formula)} decides how much forms: ${prodTxt}.</p>
            <p class="ex-hint">The reactant with less mass is not always the limiting one; compare moles ÷ coefficient.</p></div>`;
    }

    /* ============ formula mass and percentage composition ============ */
    function formulaMass(d, inl) {
        let a;
        try { a = parse(d.formula); } catch (e) { return fail(e); }
        const M = massTable(d.masses), els = Object.keys(a).filter(k => k !== '+');
        const total = els.reduce((s, el) => s + M[el] * a[el], 0);
        const unit = d.unit === 'u' ? 'u' : 'g mol<sup>−1</sup>';
        // atomic masses exactly as given (12.011 stays 12.011); products and the total to 3 decimals, as the book adds them
        const rows = els.map((el, k) => `<tr class="exc${k % 6}"><td><i class="ex-sw"></i>${esc(el)} <small>${esc(NAME[el] || '')}</small></td><td>${a[el]}</td><td>× ${+M[el]}</td><td>= ${dec(M[el] * a[el])}</td><td><b>${num(M[el] * a[el] / total * 100, 3)}%</b></td></tr>`).join('');
        const segs = els.map((el, k) => { const w = M[el] * a[el] / total * 100; return `<span class="ex-seg exc${k % 6}" style="--w:${w}%" title="${esc(el)}: ${num(w, 3)}%"><span class="ex-seg-txt">${w > 12 ? `${esc(el)} ${num(w, 3)}%` : ''}</span></span>`; }).join('');
        return `<div class="ex ex-fmass">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <p class="ex-fmass-head">${fhtmlFormula(d.formula)}</p>
            <table class="ex-ftable"><thead><tr><th>Element</th><th>Atoms</th><th>Atomic mass</th><th>Mass</th><th>Mass %</th></tr></thead><tbody>${rows}</tbody>
                <tfoot><tr><td colspan="3">${d.unit === 'u' ? 'Molecular' : 'Molar'} mass</td><td colspan="2"><b>${dec(total)} ${unit}</b></td></tr></tfoot></table>
            <div class="ex-parts play"><div class="ex-bar">${segs}</div></div>
            <p class="ex-gloss">Mass % of an element = (its atoms × atomic mass) ÷ ${d.unit === 'u' ? 'molecular' : 'molar'} mass × 100. The percentages add to 100.</p></div>`;
    }

    /* ============ empirical (and molecular) formula from mass per cent ============ */
    function empiricalModel(d) {
        const M = massTable(d.masses), comp = d.composition || [];
        if (comp.length < 2) throw new Error('empirical needs 2+ elements');
        comp.forEach(c => { if (!(c.el in MASS)) throw new Error(`unknown element "${c.el}"`); });
        const mol = comp.map(c => c.percent / M[c.el]), small = Math.min(...mol), rat = mol.map(x => x / small);
        let mult = 0;
        for (let k = 1; k <= 6 && !mult; k++) if (rat.every(r => Math.abs(r * k - Math.round(r * k)) <= 0.1)) mult = k;
        if (!mult) throw new Error(`ratios ${rat.map(r => r.toFixed(2)).join(', ')} do not become whole numbers`);
        const whole = rat.map(r => Math.round(r * mult));
        const emass = comp.reduce((s, c, i) => s + M[c.el] * whole[i], 0);
        const n = d.molar_mass ? Math.round(d.molar_mass / emass) : null;
        const fstrOf = ws => comp.map((c, i) => `${c.el}${ws[i] > 1 ? ws[i] : ''}`).join('');
        return { M, comp, mol, rat, mult, whole, emass, n, emp: fstrOf(whole), mol_f: n ? fstrOf(whole.map(w => w * n)) : null, sum: comp.reduce((s, c) => s + c.percent, 0) };
    }
    function empirical(d, inl) {
        let m;
        try { m = empiricalModel(d); } catch (e) { return fail(e); }
        const { M, comp, mol, rat, mult, whole } = m;
        const cols = ['Element', 'Mass %', 'Mass in 100 g', '÷ atomic mass = moles', '÷ smallest', mult > 1 ? `× ${mult} = whole` : 'Whole number'];
        const rows = comp.map((c, i) => `<tr><td><b>${esc(c.el)}</b></td><td>${num(c.percent)}%</td><td data-c="2">${num(c.percent)} g</td>
            <td data-c="3">${num(c.percent)} ÷ ${+M[c.el]} = ${num(mol[i])}</td><td data-c="4">${num(rat[i], 3)}</td><td data-c="5"><b>${whole[i]}</b></td></tr>`).join('');
        // the classic mistake, worked so the student sees why it fails
        const pm = Math.min(...comp.map(c => c.percent));
        const wrong = comp.map(c => `${c.el} ${num(c.percent / pm, 3)}`).join(' : ');
        const id = keep(m);
        const say = [
            `Take 100 g of the compound, so each mass per cent becomes grams.`,
            `Divide each mass by its atomic mass to get moles: the formula counts atoms, not grams.`,
            `Divide every mole value by the smallest (${num(Math.min(...mol))}).`,
            mult > 1 ? `${rat.map(r => num(r, 3)).find(r => Math.abs(+r - Math.round(+r)) > 0.1)} is not close to a whole number: multiply all by ${mult}.` : `Round to the nearest whole numbers: these are the subscripts.`,
            `Empirical formula: ${fhtmlFormula(m.emp)}${m.n ? `. Its mass is ${num(m.emass)} g mol<sup>−1</sup>; the molar mass is ${num(d.molar_mass)}, so n = ${num(d.molar_mass)} ÷ ${num(m.emass)} ≈ ${m.n}, and the molecular formula is ${fhtmlFormula(m.mol_f)}.` : '.'}`
        ];
        return `<div class="ex ex-emp" data-xc="${id}" data-xc-kind="emp" data-step="0" data-say='${esc(JSON.stringify(say))}'>${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <div class="ex-emp-wrap"><table class="ex-ftable ex-emp-t"><thead><tr>${cols.map((c, i) => `<th ${i > 1 ? `data-c="${i}"` : ''}>${c}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>
            <p class="ex-eq-say" data-xc-say aria-live="polite">${say[0]}</p>
            <div class="ex-emp-result" data-xc-result hidden>Empirical formula ${fhtmlFormula(m.emp)}${m.n ? ` · n = ${m.n} · molecular formula <b>${fhtmlFormula(m.mol_f)}</b>` : ''}</div>
            <div class="ex-step-bar"><button type="button" class="ex-btn" data-xc-prev disabled>← Back</button><span class="ex-step-count">Step 1 of 5</span><button type="button" class="ex-btn ex-btn-main" data-xc-next>Next step →</button></div>
            <details class="ex-trap"><summary>Common mistake: dividing the percentages</summary><p>Dividing the mass percentages by the smallest one gives ${wrong}, which is not the atom ratio, because atoms of different elements have different masses. Always convert to moles first.</p></details></div>`;
    }
    function wireEmp(box) {
        const say = JSON.parse(box.dataset.say), n = say.length;
        const out = box.querySelector('[data-xc-say]'), res = box.querySelector('[data-xc-result]');
        const prev = box.querySelector('[data-xc-prev]'), next = box.querySelector('[data-xc-next]'), cnt = box.querySelector('.ex-step-count');
        let i = 0;
        const show = () => {
            box.querySelectorAll('[data-c]').forEach(c => c.classList.toggle('hide', +c.dataset.c > i + 2));
            box.querySelectorAll('[data-c]').forEach(c => c.classList.toggle('now', +c.dataset.c === i + 2));
            out.innerHTML = say[i]; res.hidden = i < n - 1;
            prev.disabled = !i; next.disabled = i === n - 1; cnt.textContent = `Step ${i + 1} of ${n}`;
        };
        prev.addEventListener('click', () => { if (i) { i--; show(); } });
        next.addEventListener('click', () => { if (i < n - 1) { i++; show(); } });
        show();
    }

    /* ============ electron configuration, one electron at a time ============ */
    const L = 'spdf';
    const AUFBAU = [];
    for (let n = 1; n <= 7; n++) for (let l = 0; l < Math.min(n, 4); l++) AUFBAU.push({ n, l, name: `${n}${L[l]}`, cap: 2 * (2 * l + 1) });
    AUFBAU.sort((a, b) => (a.n + a.l) - (b.n + b.l) || a.n - b.n);
    const CORES = [[2, 'He'], [10, 'Ne'], [18, 'Ar'], [36, 'Kr'], [54, 'Xe'], [86, 'Rn']];
    function fillEvents(Z) {
        const ev = [];
        let left = Z;
        for (const s of AUFBAU) {
            if (left <= 0) break;
            const k = Math.min(left, s.cap), orbs = s.cap / 2;
            for (let e = 0; e < k; e++) {
                const up = e < orbs, orb = up ? e : e - orbs;
                let rule, why;
                if (e === 0) {
                    rule = 'Aufbau';
                    why = `${s.name} is the lowest-energy subshell with room (n + l = ${s.n + s.l}).`;
                    const hi = AUFBAU.find(t => t.n < s.n && t.l > s.l && t.n + t.l > s.n + s.l);
                    if (hi) why += ` It fills before ${hi.name} (n + l = ${hi.n + hi.l}).`;
                } else if (up) { rule = 'Hund'; why = `Each ${s.name} orbital gets one electron before any pairs up; the spins stay parallel.`; }
                else { rule = 'Pauli'; why = `The second electron in an orbital must spin the opposite way${orbs > 1 ? `; pairing starts only after every ${s.name} orbital has one` : ''}.`; }
                ev.push({ sub: s.name, orb, up, rule, why });
            }
            left -= k;
        }
        return ev;
    }
    function configOf(Z, actual) {
        const out = {};
        if (actual) {
            // "[Ar] 3d5 4s1" → expand the core from the Aufbau fill, then add the listed subshells
            const m = actual.match(/^\[(\w+)\]\s*(.*)$/);
            const coreZ = m ? CORES.find(c => c[1] === m[1])[0] : 0;
            fillEvents(coreZ).forEach(e => { out[e.sub] = (out[e.sub] || 0) + 1; });
            (m ? m[2] : actual).trim().split(/\s+/).filter(Boolean).forEach(t => { const mm = t.match(/^(\d[spdf])(\d+)$/); if (mm) out[mm[1]] = +mm[2]; });
        } else fillEvents(Z).forEach(e => { out[e.sub] = (out[e.sub] || 0) + 1; });
        return out;
    }
    function boxesHTML(counts, coreZ, lastSub, lastOrb, lastUp) {
        const coreSubs = new Set(fillEvents(coreZ).map(e => e.sub));
        return AUFBAU.filter(s => s.name in counts && !coreSubs.has(s.name)).map(s => {
            const k = counts[s.name] || 0, orbs = s.cap / 2;
            const cells = Array.from({ length: orbs }, (_, o) => {
                const up = k > o, dn = k > o + orbs;
                const isLast = s.name === lastSub && o === lastOrb;
                return `<span class="ex-orb">${up ? `<i class="${isLast && lastUp ? 'new' : ''}">↑</i>` : ''}${dn ? `<i class="${isLast && !lastUp ? 'new' : ''}">↓</i>` : ''}</span>`;
            }).join('');
            return `<span class="ex-sub ${s.name === lastSub ? 'now' : ''}"><span class="ex-sub-name">${s.name}</span><span class="ex-orbs">${cells}</span></span>`;
        }).join('');
    }
    const confStr = (counts, coreZ) => {
        const coreSubs = new Set(fillEvents(coreZ).map(e => e.sub));
        const core = CORES.find(c => c[0] === coreZ);
        // written in order of n then l, as NCERT writes configurations
        const subs = Object.keys(counts).filter(s => counts[s] && !coreSubs.has(s)).sort((a, b) => a[0] - b[0] || L.indexOf(a[1]) - L.indexOf(b[1]));
        return `${core ? `[${core[1]}] ` : ''}${subs.map(s => `${s}<sup>${counts[s]}</sup>`).join(' ')}`;
    };
    function electronFill(d, inl) {
        const Z = typeof d.element === 'number' ? d.element : D.symbols.indexOf(d.element) + 1;
        if (!(Z >= 1 && Z <= 118)) return fail(`unknown element "${d.element}"`);
        const sym = D.symbols[Z - 1];
        const useCore = d.core != null ? d.core : Z > 20;
        const coreZ = useCore ? (CORES.filter(c => c[0] < Z).pop() || [0])[0] : 0;
        const id = keep({ Z, sym, coreZ, ev: fillEvents(Z), actual: D.exceptions[sym] });
        return `<div class="ex ex-fill" data-xc="${id}" data-xc-kind="fill">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <p class="ex-fill-head"><b>${esc(NAME[sym])}</b> (${esc(sym)}, Z = ${Z})${coreZ ? ` · core [${CORES.find(c => c[0] === coreZ)[1]}] already filled` : ''}</p>
            <div class="ex-subs" data-xc-boxes></div>
            <p class="ex-conf" data-xc-conf></p>
            <p class="ex-eq-say" data-xc-say aria-live="polite"></p>
            <div class="ex-step-bar"><button type="button" class="ex-btn" data-xc-reset>Start again</button><span class="ex-step-count" data-xc-count></span>
                <button type="button" class="ex-btn ex-btn-main" data-xc-add>Add an electron</button><button type="button" class="ex-btn" data-xc-fill>Fill all</button></div>
            <div class="ex-fill-real" data-xc-real hidden></div></div>`;
    }
    function wireFill(box, m) {
        const { Z, sym, coreZ, ev, actual } = m;
        const boxes = box.querySelector('[data-xc-boxes]'), conf = box.querySelector('[data-xc-conf]'), say = box.querySelector('[data-xc-say]');
        const count = box.querySelector('[data-xc-count]'), add = box.querySelector('[data-xc-add]'), fillAll = box.querySelector('[data-xc-fill]'), real = box.querySelector('[data-xc-real]');
        let k = coreZ;
        const draw = () => {
            const counts = {};
            AUFBAU.forEach(s => { if (ev.slice(0, Z).some(e => e.sub === s.name)) counts[s.name] = 0; });
            ev.slice(0, k).forEach(e => { counts[e.sub]++; });
            const last = k > coreZ ? ev[k - 1] : null;
            boxes.innerHTML = boxesHTML(counts, coreZ, last && last.sub, last && last.orb, last && last.up);
            conf.innerHTML = confStr(counts, coreZ) || '&nbsp;';
            say.innerHTML = last ? `<span class="ex-rule ${last.rule.toLowerCase()}">${last.rule}</span> ${esc(last.why)}` : 'Tap "Add an electron" to place them one at a time.';
            count.textContent = `Electron ${k} of ${Z}`;
            add.disabled = fillAll.disabled = k >= Z;
            real.hidden = !(k >= Z && actual);
            if (k >= Z && actual) {
                const rc = configOf(Z, actual);
                const half = /d5\b|d10\b|f7\b|f14\b/.test(actual) && /s1\b|d10$/.test(actual);
                real.innerHTML = `<p><b>But ${esc(NAME[sym])} is an exception.</b> The real configuration is ${confStr(rc, coreZ)}.</p>
                    <div class="ex-subs">${boxesHTML(rc, coreZ)}</div>
                    <p class="ex-gloss">${half ? 'One electron moves so that a subshell is exactly half-filled or completely filled: such subshells are extra stable (symmetrical distribution and larger exchange energy).' : 'Here the subshell energies are so close that the order changes; the real configuration is found by experiment.'}</p>`;
            }
        };
        add.addEventListener('click', () => { if (k < Z) { k++; draw(); } });
        fillAll.addEventListener('click', () => { k = Z; draw(); });
        box.querySelector('[data-xc-reset]').addEventListener('click', () => { k = coreZ; draw(); });
        draw();
    }

    /* ============ reaction at the level of atoms ============ */
    const CPK = { H: ['#F4F4F4', '#333'], C: ['#3B3B3B', '#fff'], N: ['#3F5BD8', '#fff'], O: ['#E0402F', '#fff'], Cl: ['#3FAE4A', '#fff'],
        S: ['#E8C21E', '#333'], Na: ['#8E4FC9', '#fff'], Fe: ['#D9772F', '#fff'], Mg: ['#2F9E8F', '#fff'], Ca: ['#7A8F2F', '#fff'], K: ['#B04FC9', '#fff'], P: ['#F08A1E', '#fff'], Cu: ['#C26A3A', '#fff'] };
    const rad = el => el === 'H' ? 8 : 11;
    function moleculeLayout(atoms) {
        // atoms: ['C','H','H','H','H']; one centre atom, the rest around it
        if (atoms.length === 1) return [[0, 0]];
        if (atoms.length === 2) return [[-10, 0], [10, 0]];
        const cIdx = Math.max(0, atoms.findIndex((a, i) => a !== 'H' && atoms.filter(b => b === a).length === 1)) ;
        const centre = atoms[cIdx] !== 'H' ? cIdx : Math.max(0, atoms.findIndex(a => a !== 'H'));
        const rest = atoms.map((a, i) => i).filter(i => i !== centre);
        const pos = Array(atoms.length);
        pos[centre] = [0, 0];
        const bent = rest.length === 2 && ['O', 'S'].includes(atoms[centre]);
        rest.forEach((i, k) => {
            const ring = k < 6 ? 0 : 1, inRing = ring ? rest.length - 6 : Math.min(6, rest.length), kk = ring ? k - 6 : k;
            const ang = bent ? (k ? 38 : 142) * Math.PI / 180 : (kk / inRing) * 2 * Math.PI + ring * 0.5;
            const r = (ring ? 36 : 19) + (atoms[i] === 'H' ? -2 : 2);
            pos[i] = [r * Math.cos(ang), r * Math.sin(ang)];
        });
        return pos;
    }
    function reactionLayout(eq, side, W) {
        const mols = [];
        eq.species.forEach((s, i) => {
            if (s.side !== side) return;
            const atoms = [];
            Object.keys(s.atoms).filter(k => k !== '+').forEach(el => { for (let t = 0; t < s.atoms[el]; t++) atoms.push(el); });
            for (let c = 0; c < eq.co[i]; c++) mols.push({ f: s.formula, atoms, pos: moleculeLayout(atoms) });
        });
        let x = 0, y = 0, rowH = 0;
        const placed = [];
        mols.forEach(mo => {
            const ext = Math.max(...mo.pos.map(([px, py], j) => Math.hypot(px, py) + rad(mo.atoms[j]))) + 8;
            if (x + 2 * ext > W && x > 0) { x = 0; y += rowH + 18; rowH = 0; }
            placed.push(Object.assign(mo, { cx: x + ext, cy: y + ext, ext }));
            x += 2 * ext; rowH = Math.max(rowH, 2 * ext);
        });
        return { mols: placed, h: y + rowH };
    }
    function reactionParticles(d, inl) {
        let eq;
        try { eq = equation(d.equation); } catch (e) { return fail(e); }
        const W = 460;
        const nAtoms = eq.species.reduce((s, sp, i) => s + (sp.side ? 0 : eq.co[i] * Object.entries(sp.atoms).filter(([k]) => k !== '+').reduce((a, [, v]) => a + v, 0)), 0);
        if (nAtoms > 60) return fail('too many atoms to draw (more than 60)');
        const R = reactionLayout(eq, 0, W), P = reactionLayout(eq, 1, W);
        const H = Math.max(R.h, P.h) + 22;
        // pair each reactant atom with a product atom of the same element
        const slots = side => { const out = {}; side.mols.forEach(mo => mo.atoms.forEach((el, j) => { (out[el] = out[el] || []).push([mo.cx + mo.pos[j][0], mo.cy + mo.pos[j][1]]); })); return out; };
        const from = slots(R), to = slots(P);
        const atoms = [];
        Object.keys(from).forEach(el => from[el].forEach((p, k) => atoms.push({ el, a: p, b: to[el][k] })));
        const g = atoms.map((t, k) => {
            const [fill, ink] = CPK[t.el] || ['#9E9E9E', '#fff'];
            return `<g class="ex-atom" style="transform:translate(${t.a[0].toFixed(1)}px,${t.a[1].toFixed(1)}px);transition-delay:${(k % 9) * 40}ms" data-a="${t.a.map(v => v.toFixed(1))}" data-b="${t.b.map(v => v.toFixed(1))}">
                <circle r="${rad(t.el)}" fill="${fill}" stroke="#555" stroke-width="1"/><text dy="3.6" text-anchor="middle" fill="${ink}" font-size="${t.el.length > 1 ? 8.5 : 10}">${t.el}</text></g>`;
        }).join('');
        const labels = (side, cls) => side.mols.map(mo => `<text class="ex-mlabel ${cls}" x="${mo.cx.toFixed(1)}" y="${(mo.cy + mo.ext + 4).toFixed(1)}" text-anchor="middle">${esc(mo.f).replace(/([A-Za-z)])(\d+)/g, '$1<tspan baseline-shift="sub" font-size="8">$2</tspan>')}</text>`).join('');
        const tally = eq.keys.filter(k => k !== '+').map(el => {
            const c = s => eq.species.reduce((a, sp, i) => a + (sp.side === s ? eq.co[i] * (sp.atoms[el] || 0) : 0), 0);
            return `<span class="ex-tally"><i style="background:${(CPK[el] || ['#9E9E9E'])[0]}"></i>${esc(el)}: ${c(0)} → ${c(1)}</span>`;
        }).join('');
        return `<div class="ex ex-rxn" data-xc-kind="rxn">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <div class="ex-eq-line small">${eqHTML(eq, eq.co)}</div>
            <svg class="ex-rxn-svg" viewBox="-4 -4 ${W + 8} ${H + 8}" role="img" aria-label="Atoms of the reactants regroup into the products">${labels(R, 'r')}${labels(P, 'p')}${g}</svg>
            <div class="ex-tallies">${tally}</div>
            <div class="ex-step-bar"><button type="button" class="ex-btn ex-btn-main" data-xc-react>React →</button><span class="ex-step-count" data-xc-state>Reactants</span></div>
            <p class="ex-gloss">No atom appears or disappears: the same atoms only change partners. That is why mass is conserved and why the equation must balance.</p></div>`;
    }
    function wireRxn(box) {
        const btn = box.querySelector('[data-xc-react]'), st = box.querySelector('[data-xc-state]');
        btn.addEventListener('click', () => {
            const on = box.classList.toggle('after');
            box.querySelectorAll('.ex-atom').forEach(a => { const [x, y] = a.dataset[on ? 'b' : 'a'].split(','); a.style.transform = `translate(${x}px,${y}px)`; });
            btn.textContent = on ? '← Back' : 'React →';
            st.textContent = on ? 'Products' : 'Reactants';
        });
    }

    const tools = {
        equation: { render: equationTool, kind: { icon: 'fa-scale-balanced', label: 'Balance it' } },
        mole_bridge: { render: moleBridge, kind: { icon: 'fa-route', label: 'Follow the moles' } },
        limiting: { render: limiting, kind: { icon: 'fa-hourglass-half', label: 'Which runs out first?' } },
        formula_mass: { render: formulaMass, kind: { icon: 'fa-weight-hanging', label: 'Break down the mass' } },
        empirical: { render: empirical, kind: { icon: 'fa-table-cells', label: 'Find the formula' } },
        electron_fill: { render: electronFill, kind: { icon: 'fa-atom', label: 'Fill the electrons' } },
        reaction_particles: { render: reactionParticles, kind: { icon: 'fa-circle-nodes', label: 'See the atoms' } }
    };
    function wire(root) {
        root.querySelectorAll('[data-xc-kind]').forEach(box => {
            if (box.dataset.xcWired) return;
            box.dataset.xcWired = '1';
            const m = MODELS.get(box.dataset.xc), k = box.dataset.xcKind;
            if (k === 'equation') wireEquation(box, m);
            else if (k === 'bridge') wireBridge(box, m);
            else if (k === 'emp') wireEmp(box);
            else if (k === 'fill') wireFill(box, m);
            else if (k === 'rxn') wireRxn(box);
        });
    }
    Object.entries(tools).forEach(([t, v], i) => X.add(t, Object.assign(v, i ? {} : { wire })));
    window.QXChem = { parse, equation, molarMass, formulaHTML: fhtmlFormula };
})();
