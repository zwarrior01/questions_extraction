/* ==========================================================================
   Chemistry figure tools (QXFigures pack). Load after figures.js.

   ONE ATOM ENGINE FOR ALL 118 ELEMENTS (QXFigures.chem.atom). An atom is its nucleus and a list of electrons; each
   electron has a subshell (n, l), an orbital (m) and a spin. The rules it is bound to:
     aufbau   the neutral atom's subshells are the element's real ground state from data/elements.json (NCERT first,
              then NIST): the (n + l) order, with the exceptions the data record (Cr, Cu, Pd, …)
     Hund     inside a subshell each orbital takes one electron (spin up) before any orbital takes a second
     Pauli    at most two electrons per orbital, with opposite spins
     losing   a cation loses from the highest n first, then the highest l (4s before 3d), a paired electron first
     gaining  an anion gains into the first subshell, in aufbau order, that has room (Hund again)
   Everything else is read off the state, never set by hand: charge, symbol (Na or Na⁺), configuration, shells,
   unpaired electrons, which noble gas it now matches, its size (the data's radius for exactly that atom or ion) and
   what the next electron costs. Every figure draws atoms with the same drawAtom(), so an electron that leaves one
   atom and lands in another changes both, and that change is what turns them into ions.

     atom               one atom or ion: Bohr shells (electrons placed by orbital and spin), orbital boxes, true scale
     filling_order      the (n + l) diagonal diagram (Fig 2.17) with step, element and quiz modes
     energy_levels      Bohr levels and transitions (Fig 2.11), orbital energies in H and many-electron atoms (2.16)
     line_spectrum      emission and absorption spectra through a prism (Fig 2.10)
     radial_plot        ψ, ψ² and radial probability of hydrogen orbitals (Fig 2.12)
     orbital_3d         90% boundary surfaces and dot plots from the real ψ (Figs 2.13–2.15)
     atom view thomson  the plum-pudding atom with the computed electron arrangement (Fig 2.4)
     orbital_boxes      orbital diagrams (NCERT p 35, Fig 2.18); to understand them: an energy-ladder builder that says why
                        each electron goes where it does, a tap-the-boxes puzzle that marks Pauli / Hund / aufbau
                        mistakes, and exchanges against electrons (why d⁵ and d¹⁰ are stable)
     ionization         successive ionization enthalpies; pull electrons off the atom one at a time
     size_compare       atoms and ions drawn to one scale, each with its own shells
     electron_transfer  metal + non-metal: the engine moves real electrons, one by one, until both match a noble gas
     periodic_table     long form (Fig 3.2), s p d f blocks (Fig 3.3), trend arrows (Fig 3.7); colour by the book, block or data
     mendeleev_table    Mendeleev's table as printed (Fig 3.1), his gaps for Ga and Ge, the Te / I swap
     trend_plot         radius, ionization enthalpy or electronegativity against Z (Figs 3.4–3.6); tap a point for the reason

   Pages load the data first:  QXFigures.chem.setData(await (await fetch('data/elements.json')).json())
   In Node (figtools.js) the data file is read automatically. Species are written "Na", "Na+", "Mg2+", "Cl-", "O2-".
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.register) throw new Error('figures-chem.js needs figures.js loaded first');
    const { esc, num, checkParams } = F.kit;

    /* ---------------------------------------------------------------- data */
    let DATA = null;
    const BY = {};
    function setData(d) {
        DATA = d;
        Object.keys(BY).forEach(k => delete BY[k]);
        (d.elements || []).forEach(e => { BY[e.symbol] = e; BY[e.z] = e; });
    }
    if (typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined') {
        try {
            const fs = require('fs'), path = require('path');
            setData(JSON.parse(fs.readFileSync(path.join(__dirname, 'data', 'elements.json'), 'utf8')));
        } catch (e) { /* no data file yet: tools report it when used */ }
    }
    const need = () => { if (!DATA) throw new Error('element data not loaded (QXFigures.chem.setData)'); };
    // formula arithmetic and the Aufbau order are chem-core.js, shared with the explainers and the note checks
    const chemCore = () => root.QXChemCore || (typeof require === 'function' ? require('./chem-core.js') : null);
    if (!chemCore()) throw new Error('figures-chem.js needs chem-core.js loaded first');
    const V = (e, k) => (e && e[k] && e[k].value !== undefined ? e[k].value : null);
    const SUPD = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '+': '⁺', '-': '⁻' };
    const sup = s => String(s).split('').map(c => SUPD[c] || c).join('');
    const SUBD = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆', 7: '₇', 8: '₈', 9: '₉' };
    const subs = s => String(s).replace(/(\d+)/g, m => m.split('').map(c => SUBD[c]).join(''));
    const fmtInt = v => Math.round(v).toLocaleString('en-US').replace(/,/g, ' ');   // thin-space thousands
    const minus = s => String(s).replace(/^-/, '−');
    const en1 = v => (Math.round(v * 10) === v * 10 ? v.toFixed(1) : String(v));    // 3.0, as NCERT prints it
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
    const lerp = (a, b, u) => a + (b - a) * u;

    function parseSpecies(s) {
        const m = /^([A-Z][a-z]?)(\d*)([+-]?)$/.exec(String(s || '').trim());
        if (!m) return null;
        const q = m[3] ? (m[2] ? +m[2] : 1) * (m[3] === '-' ? -1 : 1) : 0;
        return { sym: m[1], charge: q };
    }
    const speciesName = (sym, q) => sym + (q ? sup((Math.abs(q) > 1 ? Math.abs(q) : '') + (q > 0 ? '+' : '-')) : '');
    const speciesCode = (sym, q) => sym + (q ? (Math.abs(q) > 1 ? Math.abs(q) : '') + (q > 0 ? '+' : '-') : '');

    function radiusOf(e, q) {
        if (!q) {
            const r = e.atomic_radius;
            return r ? { pm: r.value, source: r.source, kind: 'atomic radius' } : null;
        }
        const r = (e.ionic_radii || {})[String(q)];
        return r ? { pm: r.value, source: r.source, kind: 'ionic radius' } : null;
    }
    function massNumber(e) {
        const iso = V(e, 'isotopes') || [];
        if (iso.length) return iso[0].A;
        const k = (e.isotopes && e.isotopes.known) || [];
        return k.length ? k[k.length - 1] : Math.round(V(e, 'atomic_mass') || e.z * 2);
    }

    /* ================================================================ THE ATOM ENGINE */
    const L = 'spdf';
    const CAP = { s: 2, p: 6, d: 10, f: 14 };
    const ORDER = chemCore().AUFBAU.map(s => [s.n, s.l]);   // aufbau: (n + l), then n
    const subKey = (n, l) => `${n}${L[l]}`;
    const byNL = (a, b) => (+a[0] - +b[0]) || (L.indexOf(a[1]) - L.indexOf(b[1]));
    // Hund + Pauli: the k-th electron of a subshell (k from 0) goes to orbital m with spin s
    const hundSlot = (l, k) => { const O = 2 * l + 1; return k < O ? { m: k, s: 1 } : { m: k - O, s: -1 }; };

    function makeAtom(sym, opts = {}) {
        need();
        const e = BY[sym];
        if (!e) throw new Error(`unknown element "${sym}"`);
        const key = opts.key || sym, electrons = [];
        let i = 0;
        e.configuration.subshells.slice().sort((a, b) => byNL(a[0], b[0])).forEach(([k, cnt]) => {
            const n = +k[0], l = L.indexOf(k[1]);
            for (let j = 0; j < cnt; j++) electrons.push(Object.assign({ uid: `${key}.${i++}`, n, l }, hundSlot(l, j)));
        });
        let atom = { sym, Z: e.z, A: opts.mass_number || massNumber(e), key, electrons };
        const q = opts.charge || 0;
        for (let c = 0; c < q; c++) atom = removeElectron(atom).atom;
        for (let c = 0; c < -q; c++) atom = addElectron(atom, { uid: `${key}.g${c}` }).atom;
        return atom;
    }
    // subshells of the noble-gas core under an element (Pr: the [Xe] core, 1s … 5p)
    function coreSubshells(Z) {
        const ng = NOBLE.filter(([z]) => z < Z).pop();
        const keys = new Set();
        if (!ng) return keys;
        let left = ng[0];
        for (const [n, l] of ORDER) { if (left <= 0) break; keys.add(subKey(n, l)); left -= CAP[L[l]]; }
        return keys;
    }
    // the electron that leaves: from the subshells outside the noble-gas core, highest n first, then highest l
    // (so 4s before 3d, and 6s, then 5d, then 4f); only when those are empty does the core give one up.
    // Within the subshell a paired (spin-down) electron goes first, so what stays still obeys Hund.
    function removeElectron(atom) {
        const all = atom.electrons;
        if (!all.length) throw new Error(`${atom.sym} has no electrons left`);
        const core = coreSubshells(atom.Z), valence = all.filter(x => !core.has(subKey(x.n, x.l)));
        const top = (valence.length ? valence : all).reduce((b, x) => (x.n > b.n || (x.n === b.n && x.l > b.l) ? x : b));
        const same = all.filter(x => x.n === top.n && x.l === top.l), downs = same.filter(x => x.s < 0);
        const pick = (downs.length ? downs : same).reduce((b, x) => (x.m > b.m ? x : b));
        const left = Object.assign({}, atom, { electrons: all.filter(x => x !== pick), settled: null });
        return { atom: settle(left), electron: pick };
    }
    /* After an ionisation the electrons left behind can rearrange (Th³⁺ is 5f¹, not 6d¹; Ce²⁺ is 4f², not 4f¹5d¹).
       A removal rule cannot know this, so where NCERT prints the ion (Class 12 Tables 4.2, 4.9, 4.10, in the data as
       ion_configurations) the engine moves the electrons to match it, keeping each electron's identity, and records
       the move in atom.settled so a figure can say so. */
    function settle(atom) {
        const e = BY[atom.sym], q = atom.Z - atom.electrons.length;
        const t = e && e.ion_configurations && e.ion_configurations[String(q)];
        if (!t) return atom;
        const want = Object.fromEntries(t.subshells), have = occupancy(atom);
        const keys = new Set([...Object.keys(want), ...Object.keys(have)]);
        if ([...keys].every(k => (want[k] || 0) === (have[k] || 0))) return atom;
        const spare = [], keep = [];
        [...keys].sort(byNL).forEach(k => {
            const here = atom.electrons.filter(x => subKey(x.n, x.l) === k).sort((a, b) => (b.s - a.s) || (a.m - b.m));
            keep.push(...here.slice(0, want[k] || 0));
            spare.push(...here.slice(want[k] || 0));
        });
        [...keys].sort(byNL).forEach(k => {
            const short = (want[k] || 0) - keep.filter(x => subKey(x.n, x.l) === k).length;
            for (let i = 0; i < short; i++) keep.push(Object.assign({}, spare.shift(), { n: +k[0], l: L.indexOf(k[1]) }));
        });
        // every subshell back in its Hund order (same electrons, canonical places)
        const out = [];
        [...keys].sort(byNL).forEach(k => {
            keep.filter(x => subKey(x.n, x.l) === k).forEach((x, i) => out.push(Object.assign({}, x, hundSlot(x.l, i))));
        });
        return Object.assign({}, atom, { electrons: out, settled: { from: configText(have), to: configText(want), source: t.source } });
    }
    // where an extra electron goes: the first subshell in aufbau order with room, in its Hund slot
    function nextSlot(atom) {
        const count = (n, l) => atom.electrons.filter(x => x.n === n && x.l === l).length;
        const [n, l] = ORDER.find(([n, l]) => count(n, l) < CAP[L[l]]);
        return Object.assign({ n, l }, hundSlot(l, count(n, l)));
    }
    function addElectron(atom, electron = {}) {
        const placed = Object.assign({}, electron, nextSlot(atom));
        if (!placed.uid) placed.uid = `${atom.key}.g${atom.electrons.length}`;
        return { atom: Object.assign({}, atom, { electrons: atom.electrons.concat([placed]) }), electron: placed };
    }
    function occupancy(atom) {
        const o = {};
        atom.electrons.forEach(x => { const k = subKey(x.n, x.l); o[k] = (o[k] || 0) + 1; });
        return o;
    }
    const subsSorted = o => Object.keys(o).sort(byNL);
    const configText = o => subsSorted(o).map(k => k + sup(o[k])).join(' ');
    function shellsOf(o) {
        const sh = [];
        Object.entries(o).forEach(([k, v]) => { const n = +k[0]; sh[n - 1] = (sh[n - 1] || 0) + v; });
        for (let i = 0; i < sh.length; i++) sh[i] = sh[i] || 0;
        return sh;
    }
    const NOBLE = [[2, 'He'], [10, 'Ne'], [18, 'Ar'], [36, 'Kr'], [54, 'Xe'], [86, 'Rn'], [118, 'Og']];
    function nobleLike(o) {
        const n = Object.values(o).reduce((a, b) => a + b, 0);
        const hit = NOBLE.find(([z]) => z === n);
        if (!hit || !BY[hit[0]]) return null;
        return configText(occupancy(makeAtom(hit[1]))) === configText(o) ? hit[1] : null;
    }
    // Slater's rules: effective nuclear charge felt by one electron in subshell `key` (an estimate, labelled as one)
    function slaterZeff(z, o, key) {
        const grp = k => (k[1] === 's' || k[1] === 'p') ? `${k[0]}sp` : k;
        const order = ['1s', '2sp', '3sp', '3d', '4sp', '4d', '4f', '5sp', '5d', '5f', '6sp', '6d', '7sp'];
        const g = grp(key), gi = order.indexOf(g), n = +key[0];
        let S = 0;
        Object.entries(o).forEach(([k, e]) => {
            const kg = grp(k), ki = order.indexOf(kg);
            const count = k === key ? e - 1 : e;
            if (!count || ki > gi) return;
            if (kg === g) S += count * (key === '1s' ? 0.30 : 0.35);
            else if (key[1] === 'd' || key[1] === 'f') S += count * 1.0;
            else if (+k[0] === n - 1) S += count * 0.85;
            else S += count * 1.0;   // n − 2 and lower (and inner d, f groups) shield fully
        });
        return { S: Math.round(S * 100) / 100, Zeff: Math.round((z - S) * 100) / 100 };
    }
    // everything about the atom, read off its electrons and the element's data
    function derive(atom) {
        const e = BY[atom.sym], o = occupancy(atom), count = atom.electrons.length, q = atom.Z - count;
        const sh = shellsOf(o), outer = sh.length;
        const orbitals = {};
        atom.electrons.forEach(x => { const k = `${x.n}.${x.l}.${x.m}`; orbitals[k] = (orbitals[k] || 0) + 1; });
        const r = radiusOf(e, q);
        const outerKey = subsSorted(o).filter(k => +k[0] === outer).pop();
        const z = outerKey ? slaterZeff(atom.Z, o, outerKey) : null;
        const ies = V(e, 'ionization_enthalpies') || [];
        const ie = ies.slice();
        if (e.ie1 && ie.length) ie[0] = V(e, 'ie1');                 // the book's IE₁ where NCERT gives it
        const leaving = count ? removeElectron(atom).electron : null, arriving = nextSlot(atom);
        const nucR = 1.2 * Math.cbrt(atom.A);                        // r ≈ 1.2 fm × A^(1/3), a textbook estimate
        return {
            symbol: atom.sym, name: V(e, 'name'), Z: atom.Z, protons: atom.Z, neutrons: atom.A - atom.Z, mass_number: atom.A,
            electrons: count, charge: q, species: speciesName(atom.sym, q), code: speciesCode(atom.sym, q),
            occupancy: o, configuration: configText(o), shells: sh, outer_shell: outer, outer_electrons: sh[outer - 1] || 0,
            unpaired: Object.values(orbitals).filter(v => v === 1).length, noble_gas_like: nobleLike(o),
            radius_pm: r ? r.pm : null, radius_kind: r ? r.kind : null, radius_source: r ? r.source : null,
            zeff_outer: z ? Object.assign({ subshell: outerKey, rule: 'Slater\'s rules (estimate)' }, z) : null,
            next_out: leaving ? subKey(leaving.n, leaving.l) : null,
            next_out_cost: q >= 0 && ie[q] != null ? ie[q] : (q === -1 && e.electron_gain_enthalpy ? -V(e, 'electron_gain_enthalpy') : null),
            next_in: subKey(arriving.n, arriving.l),
            next_in_gain: q === 0 && e.electron_gain_enthalpy ? V(e, 'electron_gain_enthalpy') : null,
            nucleus_radius_fm: Math.round(nucR * 100) / 100,
            atom_to_nucleus: r ? Math.round(r.pm * 1000 / nucR) : null
        };
    }
    // the rules, checked on any state: nothing the engine makes should ever break them
    function rules(atom) {
        const errs = [], orb = {}, sub = {};
        atom.electrons.forEach(x => {
            if (x.l >= x.n) errs.push(`${atom.sym}: there is no ${x.n}${L[x.l]} subshell`);
            if (x.m < 0 || x.m > 2 * x.l) errs.push(`${atom.sym}: ${subKey(x.n, x.l)} has no orbital ${x.m}`);
            const k = `${x.n}.${x.l}.${x.m}`;
            (orb[k] = orb[k] || []).push(x.s);
            sub[subKey(x.n, x.l)] = sub[subKey(x.n, x.l)] || {};
            sub[subKey(x.n, x.l)][x.m] = (sub[subKey(x.n, x.l)][x.m] || 0) + 1;
        });
        Object.entries(orb).forEach(([k, spins]) => {
            if (spins.length > 2) errs.push(`${atom.sym}: Pauli broken, ${spins.length} electrons in one orbital (${k})`);
            if (spins.length === 2 && spins[0] === spins[1]) errs.push(`${atom.sym}: Pauli broken, two parallel spins in orbital ${k}`);
        });
        Object.entries(sub).forEach(([k, ms]) => {
            const l = L.indexOf(k[1]), filled = Array.from({ length: 2 * l + 1 }, (_, m) => ms[m] || 0);
            if (filled.includes(2) && filled.includes(0)) errs.push(`${atom.sym}: Hund broken in ${k} (a pair while an orbital is empty)`);
        });
        return errs;
    }
    // how many electrons an s/p atom must lose (or gain) to match a noble gas, found by doing it with the engine
    function toNobleGas(sym, dir) {
        let a = makeAtom(sym);
        for (let k = 1; k <= 4; k++) {
            a = dir > 0 ? removeElectron(a).atom : addElectron(a).atom;
            if (nobleLike(occupancy(a))) return k;
        }
        return null;
    }

    /* ================================================================ ONE DRAWING FOR EVERY ATOM */
    const C = {
        ink: 'var(--ink, #22357A)', pencil: 'var(--pencil, #6B6F7A)', paper: 'var(--paper, #FCFAF4)',
        e: 'var(--chem-e, var(--fig-v, #2B59C3))', val: 'var(--chem-val, var(--amber, #A86A12))',
        p: 'var(--chem-p, #D9604C)', n: 'var(--chem-n, #A7ADB8)', nuc: 'var(--chem-nuc, rgba(217, 96, 76, 0.16))',
        shell: 'var(--chem-shell, rgba(34, 53, 122, 0.28))', cloud: 'var(--chem-cloud, rgba(43, 89, 195, 0.07))',
        plus: 'var(--chem-plus, #C0392B)', minusC: 'var(--chem-minus, #1F6FB2)', soft: 'var(--chem-soft, rgba(34, 53, 122, 0.08))',
        plusFill: 'var(--chem-plus-fill, rgba(192, 57, 43, 0.09))', minusFill: 'var(--chem-minus-fill, rgba(31, 111, 178, 0.09))',
        green: 'var(--green, #1E7B4E)'
    };
    /* The colour system (one meaning each, the same in every figure and, later, on the table):
         electrons   coloured by the subshell they are in: s, p, d, f (the s/p/d/f blocks use the same colours)
         shells      not coloured: labelled K, L, M … (n = 1, 2, 3 …); the outermost ring is drawn bold
         charge      cation red, anion blue, neutral atom in ink; ions also carry a + / − badge (colour-blind safe) */
    const ORB = ['var(--orb-s, #0E9AA7)', 'var(--orb-p, #E69F00)', 'var(--orb-d, #7E57C2)', 'var(--orb-f, #6B8E23)'];
    const chargeColour = q => (q > 0 ? C.plus : q < 0 ? C.minusC : C.ink);
    const SHELL = 'KLMNOPQ';
    const shellName = n => `${SHELL[n - 1]} shell (n = ${n})`;
    // a species label: big and bold, in its charge colour
    const ionLabel = (x, y, sym, q, size = 24) => tx(x, y, speciesName(sym, q), { size, anchor: 'middle', weight: 700, color: chargeColour(q) });
    // which subshell colours mean what, for the subshells in the picture
    function orbitalLegend(x, y, ls) {
        let s = tx(x, y, 'electrons in:', { size: 13, color: C.pencil }), xx = x + 84;
        [...new Set(ls)].sort().forEach(l => { s += circle(xx, y - 4, 5, ORB[l], C.ink, 0.6) + tx(xx + 9, y, L[l], { size: 14, weight: 700, color: ORB[l] }); xx += 32; });
        return s;
    }
    const FONT = 'Kalam, Caveat, cursive';
    function svgWrap(id, W, H, body, label, extraStyle = '') {
        const style = `<style>
            @keyframes ${id}-spin { to { transform: rotate(360deg); } }
            [data-fig="${id}"] .chem-orbit { transform-box: view-box; animation: ${id}-spin var(--d, 30s) linear infinite; }
            @media (prefers-reduced-motion: reduce) { [data-fig="${id}"] .chem-orbit { animation: none; } }
            ${extraStyle}</style>`;
        return `<svg data-fig="${esc(id)}" class="fig-chem" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}" font-family="${FONT}">${style}${body}</svg>`;
    }
    const tx = (x, y, s, o = {}) => `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${o.size || 18}"${o.anchor ? ` text-anchor="${o.anchor}"` : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${o.color || C.ink}${o.opacity != null ? `;opacity:${num(o.opacity, 2)}` : ''}">${esc(s)}</text>`;
    const circle = (x, y, r, fill, stroke, w = 1.5, extra = '') => `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${num(Math.max(0, r), 2)}" style="fill:${fill || 'none'}${stroke ? `;stroke:${stroke}` : ''}" stroke-width="${w}"${extra}/>`;
    const line = (x1, y1, x2, y2, c = C.ink, w = 1.6, dash) => `<line x1="${num(x1, 1)}" y1="${num(y1, 1)}" x2="${num(x2, 1)}" y2="${num(y2, 1)}" style="stroke:${c}" stroke-width="${w}"${dash ? ` stroke-dasharray="${dash}"` : ''} stroke-linecap="round"/>`;

    // a proton/neutron pattern that keeps the right counts: protons spread evenly among the dots
    function nucleusDots(cx, cy, Z, N, r) {
        const total = Z + N;
        let s = circle(cx, cy, r, C.nuc, C.p, 1.2);
        if (total > 70 || r < 6) return s;
        const dot = Math.max(1.4, r / Math.sqrt(total) * 0.8), golden = Math.PI * (3 - Math.sqrt(5));
        let placedP = 0;
        for (let i = 0; i < total; i++) {
            const rr = (r - dot - 0.5) * Math.sqrt((i + 0.5) / total), a = i * golden;
            const isP = Math.round((i + 1) * Z / total) > placedP;
            if (isP) placedP++;
            s += circle(cx + rr * Math.cos(a), cy + rr * Math.sin(a), dot, isP ? C.p : C.n, 'rgba(0,0,0,.18)', 0.4);
        }
        return s;
    }

    /* Geometry of an atom drawn with outer radius R (px): ring radius per shell and the nucleus radius. Shells are
       spaced evenly inside R, so a shrinking ion pulls its rings in. */
    function geometry(atom, R) {
        const shells = [...new Set(atom.electrons.map(x => x.n))].sort((a, b) => a - b), nMax = shells.length ? shells[shells.length - 1] : 0;
        const rn = Math.min(R * 0.3, 4 + 2.4 * Math.cbrt(atom.A));
        const rings = {};
        for (let n = 1; n <= nMax; n++) rings[n] = rn + (R - rn) * (n - 0.22) / nMax;
        return { R, rn, rings, alpha: {} };
    }
    // halfway between two geometries (u = 0 … 1); a shell present in only one of them fades
    function blendGeometry(g0, g1, u) {
        const rings = {}, alpha = {};
        new Set([...Object.keys(g0.rings), ...Object.keys(g1.rings)]).forEach(n => {
            const a = g0.rings[n], b = g1.rings[n];
            rings[n] = a != null && b != null ? lerp(a, b, u) : (a != null ? a : b);
            alpha[n] = a != null && b != null ? 1 : (a != null ? 1 - u : u);
        });
        return { R: lerp(g0.R, g1.R, u), rn: lerp(g0.rn, g1.rn, u), rings, alpha };
    }
    // the orbitals a shell shows, in a fixed order around the ring: s, then p, d, f (every orbital of a subshell that
    // has electrons, so an empty place in it is still a place)
    function shellOrbitals(atom, n) {
        const ls = [...new Set(atom.electrons.filter(x => x.n === n).map(x => x.l))].sort((a, b) => a - b);
        return ls;
    }
    // angle of an electron (or an empty place) on its ring: one angle per orbital, the two spins just either side
    function slotAngle(ls, l, m, s, r, dot) {
        let j = 0;
        for (const ll of ls) { if (ll === l) break; j += 2 * ll + 1; }
        const O = ls.reduce((a, ll) => a + 2 * ll + 1, 0) || 1;
        const d = Math.min(Math.PI / O * 0.42, dot * 1.3 / Math.max(r, 1));
        return -Math.PI / 2 + 2 * Math.PI * (j + m) / O + (s > 0 ? -d : d);
    }
    const dotSize = (r, ls) => clamp(Math.PI * r / Math.max(2, ls.reduce((a, l) => a + 2 * (2 * l + 1), 0)) * 0.5, 1.6, 6);
    // where an electron sits right now (rot: radians per shell, from the scene's clock)
    function electronXY(atom, g, cx, cy, x, rot = 0) {
        const r = g.rings[x.n], ls = shellOrbitals(atom, x.n), a = slotAngle(ls, x.l, x.m, x.s, r, dotSize(r, ls)) + rot;
        return [cx + r * Math.cos(a), cy + r * Math.sin(a)];
    }

    /* drawAtom: the one picture of an atom. Electrons are coloured by subshell (s, p, d, f); the outermost ring is bold
       and its electrons a little larger; an ion gets a thick outline in its charge colour and a + / − badge.
       o.rot(n) gives each shell's turn (scene clock); o.spin uses CSS instead; o.holes marks the empty places in the
       outer shell; an electron that came from another atom (x.from) is ringed; o.labels writes K, L, M on the rings. */
    function drawAtom(id, atom, g, cx, cy, o = {}) {
        const d = derive(atom), nMax = d.outer_shell, q = d.charge;
        let s = circle(cx, cy, g.R, q > 0 ? C.plusFill : q < 0 ? C.minusFill : C.cloud, q ? chargeColour(q) : C.shell, q ? 3 : 1.2);
        Object.entries(g.rings).forEach(([n, r]) => {
            const a = g.alpha[n] != null ? g.alpha[n] : 1, outer = +n === nMax;
            if (a > 0.02) s += circle(cx, cy, r, 'none', outer ? C.ink : C.shell, outer ? 1.6 : 1.1, `${outer ? ' opacity="0.55"' : ' stroke-dasharray="3 4"'}${a < 1 ? ` opacity="${num(a * (outer ? 0.55 : 1), 2)}"` : ''}`);
            if (o.labels && a > 0.3 && r > 14) s += tx(cx + r * 0.71 + 3, cy + r * 0.71 + 12, SHELL[n - 1], { size: 12.5, color: C.pencil, opacity: a });
        });
        for (let n = 1; n <= nMax; n++) {
            const r = g.rings[n], ls = shellOrbitals(atom, n), dot = dotSize(r, ls), rot = o.rot ? o.rot(n) : 0;
            const outer = n === nMax && o.highlight !== 'none';
            let dots = '';
            atom.electrons.filter(x => x.n === n && !(o.skip && o.skip.has(x.uid))).forEach(x => {
                const a = slotAngle(ls, x.l, x.m, x.s, r, dot) + rot;
                dots += circle(cx + r * Math.cos(a), cy + r * Math.sin(a), x.from ? dot * 1.3 : outer ? dot * 1.15 : dot, ORB[x.l],
                    x.from ? C.ink : (outer ? C.ink : 'none'), x.from ? 2 : (outer ? 0.9 : 0),
                    ` data-figpart="${id}:${outer ? 'valence' : 'shell-' + n}"`);
            });
            if (o.holes && n === nMax) {         // empty places inside the outer shell's subshells
                ls.forEach(l => {
                    for (let m = 0; m <= 2 * l; m++) [1, -1].forEach(sp => {
                        if (atom.electrons.some(x => x.n === n && x.l === l && x.m === m && x.s === sp)) return;
                        const a = slotAngle(ls, l, m, sp, r, dot) + rot;
                        dots += circle(cx + r * Math.cos(a), cy + r * Math.sin(a), dot * 1.1, 'none', ORB[l], 1.6, ' stroke-dasharray="2 2"');
                    });
                });
            }
            s += o.spin ? `<g class="chem-orbit" style="--d:${14 + 8 * n}s;transform-origin:${num(cx, 1)}px ${num(cy, 1)}px">${dots}</g>` : dots;
        }
        s += nucleusDots(cx, cy, atom.Z, atom.A - atom.Z, g.rn);
        if (q && g.R > 12) {                   // the charge badge
            const bx = cx + g.R * 0.72, by = cy - g.R * 0.72, br = clamp(g.R * 0.16, 8, 13);
            s += circle(bx, by, br, chargeColour(q), C.paper, 1.5)
                + tx(bx, by + br * 0.42, `${Math.abs(q) > 1 ? Math.abs(q) : ''}${q > 0 ? '+' : '−'}`, { size: br * 1.25, anchor: 'middle', weight: 700, color: 'var(--paper, #fff)' });
        }
        return s;
    }
    // each shell turns slowly; the scene uses this clock so a leaving electron starts exactly where it is drawn
    const turn = t => n => 2 * Math.PI * t / (14 + 8 * n);

    /* ================================================================ tool: atom */
    function atomFor(p) {
        const sym = p.element, q = p.charge || 0;
        return makeAtom(sym, { charge: q, mass_number: p.mass_number });
    }
    function atomFacts(p) { need(); return derive(atomFor(p)); }

    function drawBoxes(id, atom, x0, y0, W, p) {
        const d = derive(atom), keys = subsSorted(d.occupancy);
        const bw = 30, bh = 30, gap = 14;
        let x = x0, s = '';
        const rows = [];
        let row = [];
        keys.forEach(k => {
            const w = (CAP[k[1]] / 2) * bw;
            if (row.length && x + w > x0 + W) { rows.push(row); row = []; x = x0; }
            row.push([k, x]); x += w + gap;
        });
        if (row.length) rows.push(row);
        rows.forEach((r, ri) => {
            const yy = y0 + ri * (bh + 34);
            r.forEach(([k, xx]) => {
                const n = +k[0], l = L.indexOf(k[1]), orb = 2 * l + 1;
                const isVal = (p.highlight || 'valence') === 'valence' && n === d.outer_shell;
                for (let m = 0; m < orb; m++) {
                    const col = ORB[l];
                    s += `<rect x="${xx + m * bw}" y="${yy}" width="${bw}" height="${bh}" style="fill:${isVal ? 'var(--amber-soft, rgba(183,121,31,.11))' : C.paper};stroke:${C.ink}" stroke-width="1.4"/>`;
                    const here = atom.electrons.filter(e => e.n === n && e.l === l && e.m === m);
                    const both = here.length === 2;
                    here.forEach(e => { s += arrowGlyph(xx + m * bw + bw / 2 + (both ? (e.s > 0 ? -5 : 5) : 0), yy + bh / 2, e.s > 0, col, `${id}:${k}`); });
                }
                s += tx(xx + orb * bw / 2, yy + bh + 18, k, { size: 15, anchor: 'middle', color: ORB[l], weight: isVal ? 700 : 400 });
            });
        });
        return { svg: s, height: rows.length * (bh + 34) };
    }
    function arrowGlyph(x, y, up, col, part) {
        const h = 10, d = up ? -1 : 1;
        return `<g data-figpart="${part}"><line x1="${x}" y1="${y - d * h}" x2="${x}" y2="${y + d * h}" style="stroke:${col}" stroke-width="2"/>`
            + `<path d="M${x - 4},${y + d * h - d * 5} L${x},${y + d * h} L${x + 4},${y + d * h - d * 5}" style="fill:none;stroke:${col}" stroke-width="2"/></g>`;
    }

    /* ================================================================ THOMSON MODEL (NCERT Fig 2.4)
       Positive charge +Ze spread evenly through a sphere of radius R; N electrons sit where the energy is lowest.
       Inside a uniform sphere an electron is pulled to the centre with a force growing as r (F = kZe²r/R³), and the
       electrons repel each other (ke²/d²). In units ke² = 1, R = 1 the energy is  E = Σ Z rᵢ²/2 + Σ 1/dᵢⱼ ; the
       positions below minimise it (gradient descent from a fixed scatter), so the "most stable electrostatic
       arrangement" of the book is computed, not drawn by hand. Frames of the descent let Play show it settle. */
    const THOMSON = {};
    // mulberry32: a small, well-mixed generator that stays exact in JavaScript numbers
    const prng = seed => { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
    function thomsonDescend(N, Z, seed0, iters) {
        const rnd = prng(seed0);
        let x = [];
        for (let i = 0; i < N; i++) {                    // a fixed scatter inside the sphere (r ≤ 0.9)
            let v;
            do { v = [rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1]; } while (Math.hypot(...v) > 1);
            x.push(v.map(c => c * 0.9));
        }
        const energy = pts => {
            let e = 0;
            pts.forEach((a, i) => { e += Z * (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) / 2; for (let j = i + 1; j < pts.length; j++) e += 1 / Math.max(1e-6, Math.hypot(a[0] - pts[j][0], a[1] - pts[j][1], a[2] - pts[j][2])); });
            return e;
        };
        const frames = [x.map(v => v.slice())];
        let step = 0.02, e0 = energy(x);
        for (let it = 1; it <= iters; it++) {
            const g = x.map(a => [Z * a[0], Z * a[1], Z * a[2]]);
            for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
                const d = [x[i][0] - x[j][0], x[i][1] - x[j][1], x[i][2] - x[j][2]], r = Math.max(1e-3, Math.hypot(...d)), f = 1 / (r * r * r);
                for (let c = 0; c < 3; c++) { g[i][c] -= d[c] * f; g[j][c] += d[c] * f; }
            }
            const gmax = Math.max(...g.map(v => Math.hypot(...v))) || 1;
            const trial = x.map((a, i) => a.map((c, k) => c - step * g[i][k] / gmax)), e1 = energy(trial);
            if (e1 < e0) { x = trial; e0 = e1; step = Math.min(0.05, step * 1.1); } else step *= 0.5;
            if (step < 1e-9) step = 1e-4;
            if (it % 10 === 0) frames.push(x.map(v => v.slice()));
        }
        // how far the electrons have moved by each frame, so Play runs at an even pace
        const travel = [0];
        for (let k = 1; k < frames.length; k++) travel.push(travel[k - 1] + frames[k].reduce((a, v, i) => a + Math.hypot(v[0] - frames[k - 1][i][0], v[1] - frames[k - 1][i][1], v[2] - frames[k - 1][i][2]), 0));
        return { x, frames, travel, energy: e0 };
    }
    // several fixed starting scatters; the lowest energy wins (one start can stall in a local minimum)
    function thomsonRelax(N, Z) {
        const key = `${N}/${Z}`;
        if (THOMSON[key]) return THOMSON[key];
        let best = null;
        const starts = N <= 3 ? 1 : N <= 30 ? 10 : 6, iters = N <= 30 ? 1500 : 900;
        for (let k = 0; k < starts; k++) {
            const r = thomsonDescend(N, Z, 7 + N * 31 + k * 977, iters);
            if (!best || r.energy < best.energy - 1e-9) best = r;
        }
        const x = best.x;
        // shells: electrons at nearly the same distance from the centre
        const radii = x.map(v => Math.hypot(...v)).sort((a, b) => a - b), shells = [];
        radii.forEach(r => { const last = shells[shells.length - 1]; if (last && r - last.r < 0.08) { last.n++; last.r = (last.r * (last.n - 1) + r) / last.n; } else shells.push({ r, n: 1 }); });
        return (THOMSON[key] = { frames: best.frames, travel: best.travel, final: x, energy: best.energy, shells: shells.map(sh => ({ count: sh.n, radius: Math.round(sh.r * 1000) / 1000 })) });
    }
    const THOMSON_PLAY = 5;                              // seconds the settling takes when played
    function thomsonFacts(p) {
        const atom = atomFor(p), f = derive(atom), N = atom.electrons.length, Z = atom.Z, rl = thomsonRelax(N, Z);
        return { protons: Z, positive_charge: `+${Z}e spread evenly through the sphere`, electrons: N, net_charge: Z - N,
            shells: rl.shells, shell_text: rl.shells.map(sh => sh.count).join(' + '), radius_m: '≈ 10⁻¹⁰', radius_pm: f.radius_pm,
            mass: 'spread evenly over the whole atom (the model\'s assumption)' };
    }
    function renderThomson(id, p, label) {
        const atom = atomFor(p), f = derive(atom), N = atom.electrons.length, Z = atom.Z, rl = thomsonRelax(N, Z);
        // which frame: settled unless played; between kept frames the positions are blended
        let pts = rl.final;
        if (p.at != null) {
            const tr = rl.travel, want = tr[tr.length - 1] * clamp(p.at / THOMSON_PLAY, 0, 1);
            let i = 0;
            while (i < tr.length - 2 && tr[i + 1] < want) i++;
            const w = tr[i + 1] > tr[i] ? clamp((want - tr[i]) / (tr[i + 1] - tr[i]), 0, 1) : 1;
            const a = rl.frames[i], b = rl.frames[Math.min(i + 1, rl.frames.length - 1)];
            pts = a.map((v, k) => v.map((c, j) => lerp(c, b[k][j], w)));
        }
        const W = 470, H = 450, cx = 215, cy = 240, R = 160, turn = ((p.turn || 0) + 23) * Math.PI / 180, tilt = 0.62;
        const proj = v => {
            const x1 = v[0] * Math.cos(turn) + v[2] * Math.sin(turn), z1 = -v[0] * Math.sin(turn) + v[2] * Math.cos(turn);
            const y2 = v[1] * Math.cos(tilt) - z1 * Math.sin(tilt), z2 = v[1] * Math.sin(tilt) + z1 * Math.cos(tilt);
            return [cx + x1 * R, cy - y2 * R, z2];
        };
        const g = `${id}-sph`, ge = `${id}-el`;
        let s = `<defs><marker id="${id}-la" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,1 L10,5 L0,9 z" style="fill:${C.ink}"/></marker><radialGradient id="${g}" cx="38%" cy="34%" r="70%"><stop offset="0" stop-color="#FFF4E2"/><stop offset="0.55" stop-color="#F5B26B"/><stop offset="1" stop-color="#D9783A"/></radialGradient>`
            + `<radialGradient id="${ge}" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#DCE8FF"/><stop offset="0.6" stop-color="#4C7BD9"/><stop offset="1" stop-color="#1F4AA0"/></radialGradient></defs>`;
        s += `<g data-figpart="${id}:positive_sphere"><circle cx="${cx}" cy="${cy}" r="${R}" style="fill:url(#${g});stroke:#C2662E" stroke-width="1.5"/>`;
        // a few + signs, evenly spread, so "positive charge spread evenly" is visible
        for (let i = 0; i < 26; i++) {
            const a = i * 2.39996, rr = R * 0.86 * Math.sqrt((i + 0.5) / 26), x = cx + rr * Math.cos(a), y = cy + rr * Math.sin(a) * 0.98;
            s += `<text x="${num(x, 1)}" y="${num(y + 5, 1)}" font-size="15" text-anchor="middle" style="fill:#A8481A;opacity:.45">+</text>`;
        }
        s += '</g>';
        const order = pts.map((v, i) => [proj(v), i]).sort((a, b) => a[0][2] - b[0][2]);   // far ones first
        let labelled = null;
        s += `<g data-figpart="${id}:electron">`;
        order.forEach(([[x, y, z]], k) => {
            const r = 9 * (1 + 0.22 * z), op = 0.65 + 0.35 * (z + 1) / 2;
            s += `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${num(r, 2)}" style="fill:url(#${ge});opacity:${num(op, 2)};stroke:#173A80" stroke-width="0.8"/>`
                + `<text x="${num(x, 1)}" y="${num(y + 3.5, 1)}" font-size="${num(r * 1.1, 1)}" text-anchor="middle" style="fill:#fff;opacity:${num(op, 2)}">−</text>`;
            if (z > 0 && (!labelled || x > labelled[0])) labelled = [x, y, r];
        });
        s += '</g>';
        // the book's two labels with leaders
        const ax = cx - R * 0.72, ay = cy - R * 0.72;
        s += `<g data-figpart="${id}:positive_sphere">${tx(18, 36, 'Positive sphere', { size: 18 })}<line x1="104" y1="44" x2="${num(ax + 4, 1)}" y2="${num(ay + 4, 1)}" style="stroke:${C.ink}" stroke-width="1.3" marker-end="url(#${id}-la)"/></g>`;
        if (labelled) {
            const [ex, ey, er] = labelled;
            s += `<g data-figpart="${id}:electron">${tx(W - 12, cy + R * 0.55 + 40, 'Electron', { size: 18, anchor: 'end' })}<line x1="${W - 60}" y1="${num(cy + R * 0.55 + 22, 1)}" x2="${num(ex + er + 3, 1)}" y2="${num(ey + 2, 1)}" style="stroke:${C.ink}" stroke-width="1.3" marker-end="url(#${id}-la)"/></g>`;
        }
        if (p.values !== false) {
            const q = Z - N;
            s += tx(W - 10, 28, `${f.species}: +${Z} spread out, ${N} electron${N > 1 ? 's' : ''}`, { size: 15, anchor: 'end', color: chargeColour(q) });
            s += tx(W - 10, 48, q ? `net charge ${q > 0 ? '+' : '−'}${Math.abs(q)}: an ion` : 'net charge 0: neutral', { size: 15, anchor: 'end', color: q ? chargeColour(q) : C.green, weight: 700 });
            if (p.at == null || p.at >= THOMSON_PLAY) s += tx(W - 10, H - 12, `settled: ${rl.shells.map(sh => sh.count).join(' + ')} (inner to outer)`, { size: 13, anchor: 'end', color: C.pencil });
            else s += tx(W - 10, H - 12, 'settling to the lowest energy …', { size: 13, anchor: 'end', color: C.pencil });
        }
        return svgWrap(id, W, H, s, label || 'Thomson model of atom');
    }

    F.register('atom', {
        title: 'Atom or ion of any element (Bohr shells, orbital boxes, true scale)',
        use_when: 'Show any element\'s atom or ion from its own data: shells (Class 9–10), orbital boxes with Hund\'s rule '
            + '(Class 11), or how small the nucleus really is. Change the charge and the engine removes or adds real '
            + 'electrons by the rules (4s before 3d, Hund, Pauli). The Thomson (plum-pudding) model: the electrons settle '
            + 'into their lowest-energy arrangement inside the positive sphere (Play), and charge shows neutrality.',
        subjects: ['Chemistry'],
        params: {
            element: { type: 'string', required: true, desc: 'element symbol, e.g. "Na"' },
            charge: { type: 'number', min: -4, max: 8, desc: 'ion charge: +1 removes one electron, −1 adds one (default 0)' },
            view: { type: 'string', enum: ['shells', 'boxes', 'scale', 'thomson'], desc: '"shells" Bohr model (default), "boxes" orbital boxes, "scale" true size of the nucleus, "thomson" plum-pudding model (Fig 2.4): electrons in a sphere of spread-out positive charge, placed at the lowest energy' },
            turn: { type: 'number', min: 0, max: 360, desc: 'thomson view: turn the sphere, degrees (a slider), to see the electrons in 3D' },
            at: { type: 'number', min: 0, desc: 'thomson view, time when played, s: the electrons settle from a scatter into the lowest-energy arrangement' },
            size: { type: 'string', enum: ['fit', 'scaled'], desc: '"scaled": the outer circle follows the real radius on one common scale' },
            highlight: { type: 'string', enum: ['valence', 'none'], desc: 'colour the outer-shell electrons (default valence)' },
            holes: { type: 'boolean', desc: 'mark the empty places in the outer shell (where an electron could go)' },
            values: { type: 'boolean', desc: 'false hides counts and numbers (for a question)' },
            spin: { type: 'boolean', desc: 'false stops the slow electron motion' },
            mass_number: { type: 'number', min: 1, max: 300, desc: 'isotope to draw (default the most abundant)' }
        },
        parts: 'valence, shell-1 … shell-7 (electrons), 1s, 2s, 2p … (boxes view), positive_sphere, electron (thomson view)',
        example: { element: 'Na' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            const e = BY[p.element];
            if (!e) return [`unknown element "${p.element}"`];
            const q = p.charge || 0;
            if (!Number.isInteger(q)) errs.push('charge must be a whole number');
            if (q >= e.z) errs.push(`charge +${q} would leave no electrons on ${p.element}`);
            if (p.mass_number && p.mass_number < e.z) errs.push('mass number must be at least Z');
            if (p.view === 'thomson' && e.z - q > 60) errs.push('the Thomson view draws at most 60 electrons');
            return errs;
        },
        animate: { param: 'at', end: p => (p.view === 'thomson' ? THOMSON_PLAY : 0), label: 't' },
        controls(p) {
            const e = BY[p.element];
            if (!e) return [];
            if (p.view === 'thomson') return [{ param: 'charge', label: 'charge (remove or add electrons)', min: -2, max: Math.min(e.z - 1, 3), step: 1 }, { param: 'turn', label: 'turn the sphere', min: 0, max: 360, step: 5, unit: '°' }];
            const val = V(e, 'valence_electrons') || 2, blk = V(e, 'block');
            const gain = blk === 'p' && V(e, 'group') !== 18 ? toNobleGas(e.symbol, -1) || 0 : 0;
            return [{ param: 'charge', label: 'charge', min: -gain, max: Math.min(e.z - 1, blk === 'p' ? val : val + 2), step: 1 }];
        },
        readout(p) {
            if (p.view === 'thomson') {
                const t = thomsonFacts(p);
                return [['positive charge', `+${t.protons}e, spread evenly`], ['electrons', String(t.electrons)],
                    ['net charge', t.net_charge ? `${t.net_charge > 0 ? '+' : '−'}${Math.abs(t.net_charge)}` : '0 (neutral)', t.net_charge ? undefined : 'good'],
                    ['lowest-energy arrangement', `${t.shell_text} (inner to outer)`], ['radius', `≈ 10⁻¹⁰ m${t.radius_pm ? ` (${t.radius_pm} pm from data)` : ''}`]];
            }
            const f = atomFacts(p);
            const rows = [['species', f.species], ['protons / electrons', `${f.protons} / ${f.electrons}`],
                ['configuration', f.configuration], ['shells', f.shells.join(', ')]];
            if (f.noble_gas_like) rows.push(['same arrangement as', f.noble_gas_like, 'good']);
            rows.push(['unpaired electrons', String(f.unpaired)]);
            if (f.radius_pm) rows.push([f.radius_kind, `${f.radius_pm} pm`]);
            if (f.next_out) rows.push(['next electron out', `${f.next_out}${f.next_out_cost != null ? ` (${fmtInt(f.next_out_cost)} kJ/mol)` : ''}`]);
            return rows;
        },
        compute(p) { const d = atomFacts(p); delete d.occupancy; if (p.view === 'thomson') d.thomson = thomsonFacts(p); return d; },
        render(p, id, label) {
            const atom = atomFor(p), f = derive(atom);
            const view = p.view || 'shells';
            if (view === 'boxes') {
                const b = drawBoxes(id, atom, 20, 52, 520, p);
                return svgWrap(id, 560, 52 + b.height + 14, tx(20, 30, `${f.species}: ${f.configuration}`, { size: 20, weight: 700, color: chargeColour(f.charge) })
                    + tx(540, 30, 'orbital boxes: ↑↓ = two electrons, opposite spins', { size: 13, anchor: 'end', color: C.pencil }) + b.svg,
                    label || `${f.species} orbital boxes`);
            }
            if (view === 'scale') return renderScale(id, f, label);
            if (view === 'thomson') return renderThomson(id, p, label);
            const W = 440, H = 440, cx = 200, cy = 226;
            let R = 172;
            if (p.size === 'scaled' && f.radius_pm) R = clamp(f.radius_pm * 0.75, 40, 190);
            const g = geometry(atom, R);
            let s = drawAtom(id, atom, g, cx, cy, { spin: p.spin !== false, holes: p.holes, highlight: p.highlight });
            if (p.values !== false) {
                Object.entries(g.rings).forEach(([n, r]) => {
                    const cnt = f.shells[n - 1], isOuter = +n === f.outer_shell;
                    s += tx(cx + r * 0.78 + 5, cy + r * 0.63 + 14, `${SHELL[n - 1]} ${cnt}`, { size: 15, color: isOuter ? C.ink : C.pencil, weight: isOuter ? 700 : 400 });
                });
                s += orbitalLegend(14, H - 34, atom.electrons.map(x => x.l));
                s += tx(14, 48, `nucleus: ${f.protons} protons (red), ${f.neutrons} neutrons (grey)`, { size: 14, color: C.pencil });
                s += tx(W - 12, 26, `${f.electrons} electrons: ${f.shells.join(', ')}`, { size: 15, anchor: 'end' });
            }
            s += tx(14, 28, f.species, { size: 30, weight: 700, color: chargeColour(f.charge) });
            s += tx(W - 10, H - 10, 'Bohr model: shells, not real orbits', { size: 12, anchor: 'end', color: C.pencil });
            return svgWrap(id, W, H, s, label || `${f.species} atom, Bohr model`);
        }
    });

    function renderScale(id, f, label) {
        const W = 560, H = 300;
        const ratio = f.atom_to_nucleus;
        const groundM = 150, seedMm = ratio ? groundM * 1000 / ratio : null;    // a sports ground 150 m across
        let s = circle(160, 150, 120, C.cloud, C.shell, 1.4);
        s += circle(160, 150, 1.2, C.p, 'none', 0);
        s += line(161, 150, 330, 95, C.pencil, 1, '3 3') + line(161, 150, 330, 205, C.pencil, 1, '3 3');
        s += circle(400, 150, 70, 'none', C.pencil, 1.2) + nucleusDots(400, 150, f.protons, f.neutrons, 30);
        s += tx(400, 238, 'the nucleus, magnified', { size: 14, anchor: 'middle', color: C.pencil });
        s += tx(160, 292, `the whole ${f.species} ${f.charge ? 'ion' : 'atom'}`, { size: 14, anchor: 'middle', color: C.pencil });
        if (ratio) {
            s += tx(20, 28, `atom ≈ ${fmtInt(ratio)} × wider than its nucleus`, { size: 19, weight: 700 });
            s += tx(20, 50, `on this page the nucleus should be ${num(240 / ratio * 1000, 1)} thousandths of a pixel: too small to see`, { size: 13, color: C.pencil });
            s += tx(540, 28, `ground ${groundM} m wide → nucleus ${num(seedMm, 1)} mm`, { size: 14, anchor: 'end', color: C.val });
        }
        return svgWrap(id, W, H, s, label || `${f.species}: true size of the nucleus`);
    }

    /* ================================================================ tool: ionization */
    function ieFacts(p) {
        need();
        const e = BY[p.element];
        const ies = (V(e, 'ionization_enthalpies') || []).slice();
        const kinds = (e.ionization_enthalpies && e.ionization_enthalpies.kinds) || [];
        if (e.ie1 && ies.length) ies[0] = V(e, 'ie1');      // the book's IE₁ where NCERT gives it
        const val = V(e, 'valence_electrons');
        const count = Math.min(p.count || Math.min(ies.length, (val || 2) + 3), ies.length);
        let jumpAfter = null;
        if (val && val < count) jumpAfter = val;
        else {
            let best = 0;
            for (let k = 0; k < count - 1; k++) { const r = ies[k + 1] / ies[k]; if (r > best) { best = r; jumpAfter = k + 1; } }
        }
        const removed = Math.min(p.removed || 0, count);
        // pull them off with the engine, so we know which subshell each one came from
        let atom = makeAtom(e.symbol);
        const gone = [];
        for (let k = 0; k < removed; k++) { const r = removeElectron(atom); atom = r.atom; gone.push(subKey(r.electron.n, r.electron.l)); }
        const d = derive(atom);
        return {
            symbol: e.symbol, ies: ies.slice(0, count), kinds: kinds.slice(0, count), count, valence_electrons: val,
            jump_after: jumpAfter, jump_ratio: jumpAfter ? Math.round(ies[jumpAfter] / ies[jumpAfter - 1] * 10) / 10 : null,
            removed, removed_from: gone, ion: d.species, ion_configuration: d.configuration, noble_gas_like: d.noble_gas_like,
            next_from: d.next_out, energy_spent: Math.round(ies.slice(0, removed).reduce((a, b) => a + b, 0)),
            next_cost: removed < ies.length ? ies[removed] : null, unit: 'kJ mol⁻¹',
            source: e.ie1 && e.ie1.source !== 'nist-ie' ? `${e.ie1.source} (IE₁), nist-ie (the rest)` : 'nist-ie', _atom: atom
        };
    }
    F.register('ionization', {
        title: 'Successive ionization enthalpies (pull electrons off one at a time)',
        use_when: 'Why an element forms the ion it does: bars for IE₁, IE₂, … from NIST data beside the atom itself; '
            + 'slide "removed" and the engine takes real electrons off (outermost first). The big jump is where the '
            + 'noble-gas core starts.',
        subjects: ['Chemistry'],
        params: {
            element: { type: 'string', required: true, desc: 'element symbol' },
            removed: { type: 'number', min: 0, max: 30, desc: 'electrons already removed (0 = neutral atom)' },
            count: { type: 'number', min: 2, max: 30, desc: 'how many ionization steps to show (default valence + 3)' },
            values: { type: 'boolean', desc: 'false hides the numbers on the bars' }
        },
        parts: 'bar-1 … bar-n, jump, valence',
        example: { element: 'Na', removed: 1 },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            const e = BY[p.element];
            if (!e) return [`unknown element "${p.element}"`];
            if (!(V(e, 'ionization_enthalpies') || []).length) return [`no ionization data for ${p.element}`];
            if (e.z < 2) errs.push('hydrogen has only one electron: nothing to compare');
            return errs;
        },
        controls(p) { const f = ieFacts(p); return [{ param: 'removed', label: 'electrons pulled off', min: 0, max: f.count, step: 1 }]; },
        readout(p) {
            const f = ieFacts(p);
            const rows = [['now', `${f.ion}  (${f.ion_configuration})`]];
            if (f.noble_gas_like) rows.push(['arrangement', `same as ${f.noble_gas_like}`, 'good']);
            rows.push(['next electron', f.next_cost != null ? `from ${f.next_from}: ${fmtInt(f.next_cost)} kJ/mol` : '—', f.removed === f.jump_after ? 'warn' : null]);
            rows.push(['energy spent so far', `${fmtInt(f.energy_spent)} kJ/mol`]);
            return rows;
        },
        compute(p) { const f = ieFacts(p); delete f._atom; return f; },
        render(p, id, label) {
            const f = ieFacts(p), e = BY[f.symbol];
            const W = 600, H = 344, x0 = 74, y0 = 282, w = 300, h = 222;
            const lo = 2, hi = Math.ceil(Math.log10(Math.max(...f.ies)) + 0.15);   // log axis 10² … 10^hi
            const Y = v => y0 - (Math.log10(v) - lo) / (hi - lo) * h;
            const slot = w / f.count, bw = Math.min(42, slot - 8);
            let s = line(x0, y0, x0 + w, y0, C.ink, 1.6) + line(x0, y0, x0, y0 - h - 6, C.ink, 1.6);
            for (let d = lo; d <= hi; d++) {
                s += line(x0 - 4, Y(10 ** d), x0 + w, Y(10 ** d), C.soft, 1) + tx(x0 - 8, Y(10 ** d) + 5, fmtInt(10 ** d), { size: 14, anchor: 'end', color: C.pencil });
            }
            s += tx(16, 24, `${f.symbol}: energy to pull off each electron (kJ/mol, log scale)`, { size: 18, weight: 700 });
            f.ies.forEach((v, k) => {
                const x = x0 + 6 + k * slot, top = Y(v);
                const gone = k < f.removed, next = k === f.removed, core = f.jump_after && k >= f.jump_after;
                const fill = gone ? C.pencil : core ? 'rgba(192,57,43,.22)' : 'rgba(43,89,195,.22)';
                s += `<rect data-figpart="${id}:bar-${k + 1}" x="${num(x, 1)}" y="${num(top, 1)}" width="${num(bw, 1)}" height="${num(y0 - top, 1)}" style="fill:${fill};stroke:${next ? C.val : core ? C.plus : C.e}" stroke-width="${next ? 3 : 1.4}"${f.kinds[k] && f.kinds[k] !== 'measured' ? ' stroke-dasharray="4 3"' : ''}/>`;
                s += tx(x + bw / 2, y0 + 19, `${k + 1}`, { size: 15, anchor: 'middle', color: C.pencil });
                if (p.values !== false) s += tx(x + bw / 2, top - 7, fmtInt(v), { size: 13, anchor: 'middle', color: gone ? C.pencil : C.ink });
            });
            s += tx(x0 + w / 2, y0 + 44, 'electron number; dashed: not measured directly', { size: 13.5, anchor: 'middle', color: C.pencil });
            if (f.jump_after && f.jump_after < f.count) {
                const xa = x0 + 6 + (f.jump_after - 0.5) * slot + bw / 2 + 2;
                s += `<g data-figpart="${id}:jump">${line(xa, Y(f.ies[f.jump_after - 1]) - 10, xa, Y(f.ies[f.jump_after]) + 4, C.plus, 2.2, '5 4')}`
                    + tx(xa + 5, Y(f.ies[f.jump_after]) + 38, `× ${f.jump_ratio}`, { size: 16, color: C.plus, weight: 700 }) + '</g>';
            }
            // the atom itself, from the same engine: what is left of it, drawn to scale with its neutral self where
            // the data give the ion's radius; the electrons pulled off float outside
            const atom = f._atom, d = derive(atom), r0 = radiusOf(e, 0);
            const R0 = 74, R = r0 && d.radius_pm ? R0 * d.radius_pm / r0.pm : R0, cx = 488, cy = 178;
            s += circle(cx, cy, R0, 'none', C.pencil, 1, ' stroke-dasharray="2 5"');
            s += drawAtom(id, atom, geometry(atom, R), cx, cy, { spin: true });
            s += ionLabel(cx, cy + R0 + 30, f.symbol, d.charge, 26);
            s += tx(cx, cy + R0 + 46, r0 && d.radius_pm ? `${d.radius_pm} pm (dotted: the neutral atom)` : 'size of this ion not in data', { size: 12.5, anchor: 'middle', color: C.pencil });
            f.removed_from.forEach((k, i) => {
                const ex = cx + R0 + 22, ey = cy - R0 + 6 + i * 22;
                s += circle(ex, ey, 5.5, ORB['spdf'.indexOf(k[1])], C.ink, 1.2) + tx(ex + 9, ey + 5, `e⁻ from ${k}`, { size: 13, color: C.ink });
            });
            return svgWrap(id, W, H, s, label || `${f.symbol} successive ionization enthalpies`);
        }
    });

    /* ================================================================ tool: size_compare */
    function sizeFacts(p) {
        need();
        const list = p.species.map(s => {
            const sp = parseSpecies(s), e = BY[sp.sym], r = radiusOf(e, sp.charge);
            return { species: speciesName(sp.sym, sp.charge), symbol: sp.sym, charge: sp.charge, Z: e.z,
                     electrons: e.z - sp.charge, radius_pm: r.pm, kind: r.kind, source: r.source };
        });
        const iso = list.every(x => x.electrons === list[0].electrons);
        return { items: list, isoelectronic: iso, electrons: iso ? list[0].electrons : null };
    }
    F.register('size_compare', {
        title: 'Atoms and ions to one common scale',
        use_when: 'Compare sizes: an atom and its ion (Na, Na⁺), down a group, across a period, or an isoelectronic line-up '
            + '(O²⁻, F⁻, Na⁺, Mg²⁺). Radii come from the data, NCERT values first; each circle shows its own shells.',
        subjects: ['Chemistry'],
        params: {
            species: { type: 'array', required: true, desc: 'symbols with charge, e.g. ["Na", "Na+", "Cl", "Cl-"]' },
            values: { type: 'boolean', desc: 'false hides the radii in pm' }
        },
        parts: 'one part per species (its symbol, e.g. "Na+")',
        example: { species: ['Na', 'Na+', 'Cl', 'Cl-'] },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            if (!p.species.length || p.species.length > 6) return ['give 1 to 6 species'];
            p.species.forEach(s => {
                const sp = parseSpecies(s);
                if (!sp || !BY[sp.sym]) return errs.push(`"${s}" is not a species like Na, Na+, Cl-`);
                if (!radiusOf(BY[sp.sym], sp.charge)) errs.push(`no radius for ${s} in the data`);
            });
            return errs;
        },
        compute(p) { return sizeFacts(p); },
        readout(p) { const f = sizeFacts(p); return f.items.map(x => [x.species, `${x.radius_pm} pm (${x.kind})`]); },
        render(p, id, label) {
            const f = sizeFacts(p), maxR = Math.max(...f.items.map(x => x.radius_pm));
            const W = 560, base = 228, sumR = f.items.reduce((a, x) => a + x.radius_pm, 0);
            const k = Math.min(0.55, 130 / maxR, (W - 40 - 14 * (f.items.length - 1)) / (2 * sumR));   // fit the width too
            const gap = Math.max(14, (W - 40 - 2 * sumR * k) / Math.max(1, f.items.length - 1));
            let x = 20, s = '';
            f.items.forEach(it => {
                const r = it.radius_pm * k, cx = x + r, atom = makeAtom(it.symbol, { charge: it.charge });
                s += `<g data-figpart="${id}:${esc(it.species)}">${drawAtom(id, atom, geometry(atom, r), cx, base - r, { highlight: 'none' })}`
                    + ionLabel(cx, base + 26, it.symbol, it.charge, 22)
                    + (p.values !== false ? tx(cx, base + 42, `${it.radius_pm} pm`, { size: 14, anchor: 'middle' }) : '')
                    + tx(cx, base + 58, `${it.electrons} e⁻`, { size: 12.5, anchor: 'middle', color: C.pencil }) + '</g>';
                x += 2 * r + gap;
            });
            s += line(14, base, W - 14, base, C.pencil, 1);
            s += tx(14, 20, f.isoelectronic ? `same number of electrons (${f.electrons}): more protons pull them in tighter` : 'drawn to one scale (radius in picometres)', { size: 14, color: C.pencil });
            return svgWrap(id, W, base + 68, s, label || `sizes of ${f.items.map(x => x.species).join(', ')}`);
        }
    });

    /* ================================================================ tool: electron_transfer
       The engine does the chemistry: the atom with the lower electronegativity gives, the other takes; each gives or
       takes electrons until it matches a noble gas (found by doing it, not by a table); the smallest whole numbers of
       atoms that balance the electrons give the formula. Then the scene moves each real electron, one at a time. */
    const gcd = (a, b) => (b ? gcd(b, a % b) : a);
    function planTransfer(metal, nonmetal) {
        need();
        let m = BY[metal], x = BY[nonmetal];
        const enM = V(m, 'electronegativity'), enX = V(x, 'electronegativity');
        if (enM != null && enX != null && enM > enX) { const t = m; m = x; x = t; }      // the lower EN gives
        const give = toNobleGas(m.symbol, +1), take = toNobleGas(x.symbol, -1);
        const out = { metal: m.symbol, nonmetal: x.symbol, give, take };
        const a = V(m, 'electronegativity'), b = V(x, 'electronegativity');
        out.en_metal = a; out.en_nonmetal = b;
        out.delta_en = a != null && b != null ? Math.round((b - a) * 100) / 100 : null;
        out.bond = out.delta_en == null ? 'unknown' : out.delta_en >= 1.7 ? 'ionic' : out.delta_en >= 0.4 ? 'polar covalent' : 'covalent';
        out.bond_rule = 'rule of thumb: ΔEN above about 1.7 → mostly ionic (Pauling)';
        if (!give || !take) return out;
        const lcm = give * take / gcd(give, take), nm = lcm / give, nx = lcm / take;
        Object.assign(out, {
            n_metal: nm, n_nonmetal: nx, electrons_moved: give, total_moved: lcm,
            formula: `${m.symbol}${nm > 1 ? nm : ''}${x.symbol}${nx > 1 ? nx : ''}`,
            cation: speciesName(m.symbol, give), anion: speciesName(x.symbol, -take),
            cation_code: speciesCode(m.symbol, give), anion_code: speciesCode(x.symbol, -take),
            cation_like: nobleLike(occupancy(makeAtom(m.symbol, { charge: give }))),
            anion_like: nobleLike(occupancy(makeAtom(x.symbol, { charge: -take }))),
            r_metal: radiusOf(m, 0), r_nonmetal: radiusOf(x, 0), r_cation: radiusOf(m, give), r_anion: radiusOf(x, -take)
        });
        out.formula_text = subs(out.formula);
        const ie = V(m, 'ie1'), eg = V(x, 'electron_gain_enthalpy');
        const comp = DATA.compounds && DATA.compounds[out.formula];
        out.energy = give === 1 && take === 1 && ie != null && eg != null ? {
            ionization: ie, electron_gain: eg, ion_pair_cost: ie + eg,
            lattice_enthalpy: comp && comp.lattice_enthalpy ? comp.lattice_enthalpy.value : null, unit: 'kJ mol⁻¹'
        } : null;
        return out;
    }
    const pairFacts = p => planTransfer(p.metal, p.nonmetal);

    const T0 = 0.9, FLY = 1.5, PAUSE = 0.35, RELAX = 0.7, PULL = 1.4, BOND = 2.6, ZOOM = 1.8, HOLD = 2.4;
    // the whole story as data: who sits where, which electron goes where and when, and every state on the way
    function transferScene(p) {
        const plan = planTransfer(p.metal, p.nonmetal);
        const M = plan.metal, X = plan.nonmetal, nm = plan.n_metal, nx = plan.n_nonmetal;
        // a row with the two kinds alternating, the bigger group at the ends (Cl Mg Cl, O Al O Al O)
        const seq = [];
        const first = nm >= nx ? M : X, second = first === M ? X : M, nf = Math.max(nm, nx), ns = Math.min(nm, nx);
        for (let i = 0; i < nf + ns; i++) seq.push(i % 2 === 0 && seq.filter(s => s === first).length < nf ? first : (seq.filter(s => s === second).length < ns ? second : first));
        const atoms = seq.map((sym, i) => makeAtom(sym, { key: `${sym}${i}` }));
        const need = seq.map(sym => (sym === M ? plan.give : plan.take));
        const states = atoms.map(a => [{ t: -Infinity, atom: a }]);
        const transfers = [];
        let t = T0, cur = atoms.slice();
        seq.forEach((sym, i) => {
            if (sym !== M) return;
            for (let k = 0; k < plan.give; k++) {
                // the nearest atom that still has room takes it
                const j = seq.map((s, jj) => jj).filter(jj => seq[jj] === X && need[jj] > 0).sort((a, b) => Math.abs(a - i) - Math.abs(b - i) || a - b)[0];
                const donorBefore = cur[i], recipBefore = cur[j];
                const out = removeElectron(donorBefore);
                const into = addElectron(recipBefore, Object.assign({}, out.electron, { from: M }));
                const qd = donorBefore.Z - donorBefore.electrons.length, qr = recipBefore.Z - recipBefore.electrons.length;
                const dIE = (V(BY[M], 'ionization_enthalpies') || [])[qd], ie1 = V(BY[M], 'ie1');
                transfers.push({
                    from: i, to: j, t0: t, t1: t + FLY, uid: out.electron.uid,
                    from_subshell: subKey(out.electron.n, out.electron.l), to_subshell: subKey(into.electron.n, into.electron.l),
                    donor_before: donorBefore, recip_before: recipBefore, electron_before: out.electron, electron_after: into.electron,
                    ie: qd === 0 && ie1 != null ? ie1 : dIE, egh: qr === 0 ? V(BY[X], 'electron_gain_enthalpy') : null,
                    egh_note: qr === 0 ? null : 'the second electron gain enthalpy is not in the data (it is positive: energy needed)'
                });
                cur[i] = out.atom; cur[j] = into.atom; need[j]--;
                states[i].push({ t, atom: out.atom });
                states[j].push({ t: t + FLY, atom: into.atom });
                t += FLY + PAUSE;
            }
        });
        const tPull = (transfers.length ? transfers[transfers.length - 1].t1 : T0) + RELAX, tBond = tPull + PULL;
        const comp = DATA.compounds && DATA.compounds[plan.formula];
        const crystal = comp && comp.structure && comp.structure.value === 'rock salt' && seq.length === 2
            ? { structure: comp.structure, coordination: comp.coordination } : null;
        const tCrystal = crystal ? tBond + BOND : null;
        return { plan, seq, atoms, states, transfers, tPull, tBond, tCrystal, crystal,
                 tEnd: crystal ? tCrystal + ZOOM + HOLD : tBond + BOND, final: cur };
    }
    function stateAt(list, t) {           // the state now, the state before the last change, and how far the change has got
        let k = 0;
        for (let i = 0; i < list.length; i++) if (list[i].t <= t) k = i;
        return { cur: list[k].atom, prev: (list[k - 1] || list[k]).atom, u: k ? ease((t - list[k].t) / RELAX) : 1 };
    }
    F.register('electron_transfer', {
        title: 'Ionic bond: real electrons move from a metal to a non-metal (any pair)',
        use_when: 'How an ionic compound forms, for any metal + non-metal pair (NaCl, MgCl₂, Al₂O₃, CaO, KF): the engine '
            + 'decides who gives (lower electronegativity), how many electrons move (until both match a noble gas) and '
            + 'the formula; each electron flies from the outer shell of one atom into the empty place in the other, '
            + 'and that turns them into ions, which then attract. Play it with "at".',
        subjects: ['Chemistry'],
        params: {
            metal: { type: 'string', required: true, desc: 'metal symbol, e.g. "Na"' },
            nonmetal: { type: 'string', required: true, desc: 'non-metal symbol, e.g. "Cl"' },
            at: { type: 'number', min: 0, max: 30, desc: 'time in the animation, s' },
            stage: { type: 'string', enum: ['atoms', 'ions'], desc: 'still picture without "at": before or after (default ions)' },
            values: { type: 'boolean', desc: 'false hides radii and energies' }
        },
        parts: 'atom-0, atom-1 … (left to right), electron, valence',
        example: { metal: 'Na', nonmetal: 'Cl', stage: 'ions' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            const m = BY[p.metal], x = BY[p.nonmetal];
            if (!m) return [`unknown element "${p.metal}"`];
            if (!x) return [`unknown element "${p.nonmetal}"`];
            if (!['s', 'p'].includes(V(m, 'block')) || !['s', 'p'].includes(V(x, 'block'))) errs.push('the transfer is drawn for s- and p-block elements (d-block ions do not reach a noble-gas arrangement)');
            if (V(m, 'group') === 18 || V(x, 'group') === 18) errs.push('noble gases do not form ions this way');
            if (errs.length) return errs;
            const plan = planTransfer(p.metal, p.nonmetal);
            if (plan.bond !== 'ionic') return [`ΔEN = ${plan.delta_en}: ${plan.metal} and ${plan.nonmetal} share electrons (${plan.bond} bond) rather than hand them over`];
            if (!plan.give || !plan.take) return ['these atoms do not reach a noble-gas arrangement by moving up to four electrons'];
            if (plan.n_metal + plan.n_nonmetal > 5) errs.push(`${plan.formula} needs ${plan.n_metal + plan.n_nonmetal} atoms; the drawing shows at most five`);
            ['r_metal', 'r_nonmetal', 'r_cation', 'r_anion'].forEach(k => {
                if (!plan[k]) errs.push(`no ${k === 'r_cation' ? plan.cation : k === 'r_anion' ? plan.anion : k.slice(2) + ' atom'} radius in the data, so its size cannot be drawn`);
            });
            return errs;
        },
        animate: { param: 'at', end: p => { try { return transferScene(p).tEnd; } catch (e) { return 0; } }, label: 't' },
        compute(p) {
            const sc = transferScene(p), pl = sc.plan;
            return Object.assign({}, pl, {
                row: sc.seq, steps: sc.transfers.map(s => ({
                    from: `${sc.seq[s.from]} (atom ${s.from + 1})`, to: `${sc.seq[s.to]} (atom ${s.to + 1})`,
                    leaves: s.from_subshell, lands_in: s.to_subshell,
                    donor_becomes: derive(sc.states[s.from].find(x => x.t === s.t0).atom).species,
                    recipient_becomes: derive(sc.states[s.to].find(x => x.t === s.t1).atom).species,
                    ionization_enthalpy: s.ie, electron_gain_enthalpy: s.egh
                })),
                final: sc.final.map(a => derive(a).species), rules_broken: sc.final.flatMap(rules),
                bond: {
                    type: 'ionic', what: 'electrostatic attraction between oppositely charged ions; no electron is shared',
                    distance_pm: pl.r_cation.pm + pl.r_anion.pm, from: `${pl.r_cation.pm} + ${pl.r_anion.pm} (ionic radii)`,
                    stops_because: 'the pull of the opposite charges is balanced by the push of their full electron shells',
                    structure: sc.crystal ? sc.crystal.structure.value : null, coordination: sc.crystal ? sc.crystal.coordination.value : null
                }
            });
        },
        readout(p) {
            const sc = transferScene(p), pl = sc.plan;
            const t = p.at == null ? sc.tEnd : p.at;
            const now = sc.states.map(list => derive(stateAt(list, t).cur));
            const done = sc.transfers.filter(s => s.t1 <= t), going = sc.transfers.find(s => s.t0 <= t && t < s.t1);
            const spentIE = sc.transfers.filter(s => s.t0 <= t).reduce((a, s) => a + (s.ie || 0), 0);
            const gained = done.reduce((a, s) => a + (s.egh || 0), 0);
            const rows = [['now', now.map(d => d.species + (d.noble_gas_like ? ` (like ${d.noble_gas_like})` : '')).join(', ')],
                ['electrons moved', `${done.length} of ${sc.transfers.length}${going ? ' (one in flight)' : ''}`],
                ['ΔEN', `${en1(pl.en_nonmetal)} − ${en1(pl.en_metal)} = ${en1(pl.delta_en)}: ${pl.bond}`]];
            if (spentIE) rows.push(['energy so far', `+${fmtInt(spentIE)}${gained ? ` ${minus(fmtInt(gained))}` : ''} = ${spentIE + gained > 0 ? '+' : ''}${minus(fmtInt(spentIE + gained))} kJ/mol${done.some(s => s.egh == null) ? ' (+ gains not in data)' : ''}`, 'warn']);
            if (t >= sc.tBond) rows.push(['ionic bond', `${pl.cation}–${pl.anion}: ${fmtInt(pl.r_cation.pm + pl.r_anion.pm)} pm apart (${pl.r_cation.pm} + ${pl.r_anion.pm})`, 'good']);
            if (sc.crystal && t >= sc.tCrystal) rows.push(['in the solid', `each ${pl.cation} touches ${sc.crystal.coordination.value} ${pl.anion} (${sc.crystal.structure.value})`, 'good']);
            if (done.length === sc.transfers.length) {
                rows.push(['formula', pl.formula_text, 'good']);
                if (pl.energy && pl.energy.lattice_enthalpy) rows.push(['lattice gives back', `−${fmtInt(pl.energy.lattice_enthalpy)} kJ/mol`, 'good']);
            }
            return rows;
        },
        render(p, id, label) {
            const sc = transferScene(p), pl = sc.plan, n = sc.seq.length;
            const t = p.at == null ? ((p.stage || 'ions') === 'atoms' ? 0 : sc.tEnd) : clamp(p.at, 0, sc.tEnd);
            const W = 600, H = 480, cy = 238;
            // one scale for all: every atom's biggest size (atom or ion) must fit in a row
            const big = sc.seq.map(sym => Math.max(radiusOf(BY[sym], 0).pm, sym === pl.metal ? pl.r_cation.pm : pl.r_anion.pm));
            const k = Math.min(0.62, (W - 40 - 24 * (n - 1)) / (2 * big.reduce((a, b) => a + b, 0)), 150 / Math.max(...big));
            // size from the data for exactly this atom or ion; an in-between ion (Mg⁺, O⁻) has no measured size, so it
            // is drawn between its atom and its final ion, and its label says so instead of giving a number
            const pmOf = atom => {
                const q = atom.Z - atom.electrons.length, r = radiusOf(BY[atom.sym], q);
                if (r) return { pm: r.pm, measured: true };
                const qf = atom.sym === pl.metal ? pl.give : -pl.take, r0 = radiusOf(BY[atom.sym], 0).pm, rf = radiusOf(BY[atom.sym], qf).pm;
                return { pm: lerp(r0, rf, q / qf), measured: false };
            };
            const R = atom => k * pmOf(atom).pm;
            // where each atom sits: apart at the start; touching once they are ions (opposite charges attract)
            const start = [], end = [];
            let x = (W - (2 * big.reduce((a, b) => a + b, 0) * k + 24 * (n - 1))) / 2;
            big.forEach(b => { start.push(x + b * k); x += 2 * b * k + 24; });
            const finR = sc.final.map(a => R(a));
            const finW = finR.reduce((a, r) => a + 2 * r, 0) + 2 * (n - 1);
            x = (W - finW) / 2;
            finR.forEach(r => { end.push(x + r); x += 2 * r + 2; });
            const pull = ease((t - sc.tPull) / PULL);
            const cx = start.map((s0, i) => lerp(s0, end[i], pull));
            // the crystal: the pair steps back and its neighbours appear (only where the data know the structure)
            const zoom = sc.crystal ? ease((t - sc.tCrystal) / ZOOM) : 0;
            if (zoom > 0) return renderCrystal(id, sc, t, zoom, k, cx, cy, W, H, label, p);
            const rot = turn(t);
            let s = '', headline = `${pl.metal} and ${pl.nonmetal}: atoms`, subline = '', subline2 = '';
            if (t < T0) {
                const ne = derive(sc.atoms[sc.seq.indexOf(pl.metal)]).outer_electrons;
                subline = `${pl.metal} has ${word(ne)} electron${ne > 1 ? 's' : ''} in its outermost shell; ${pl.nonmetal} has a dotted empty place in its outermost shell`;
            }
            const geoms = [];
            sc.states.forEach((list, i) => {
                const st = stateAt(list, t);
                const g = blendGeometry(geometry(st.prev, R(st.prev)), geometry(st.cur, R(st.cur)), st.u);
                geoms.push({ atom: st.cur, g });
                const sending = sc.transfers.find(tr => tr.to === i && tr.t0 <= t && t < tr.t1);
                s += `<g data-figpart="${id}:atom-${i}">${drawAtom(id, st.cur, g, cx[i], cy, { rot, labels: t < sc.tPull, holes: !!sending || (t < T0 && st.cur.sym === pl.nonmetal) })}</g>`;
                const d = derive(st.cur), d0 = derive(list[0].atom);
                s += ionLabel(cx[i], cy + g.R + 30, st.cur.sym, d.charge, 26);
                if (p.values !== false) {
                    const now = pmOf(st.cur).measured ? `${d.radius_pm} pm` : 'in between (size not measured)';
                    s += tx(cx[i], cy + g.R + 48, d.charge && t < sc.tBond && n === 2 ? `${d0.radius_pm} → ${now}` : now, { size: 14, anchor: 'middle', color: C.pencil });
                }
            });
            // the electron in flight: from exactly where it was in the giver to exactly the empty place in the taker
            const fly = sc.transfers.find(tr => tr.t0 <= t && t < tr.t1);
            if (fly) {
                const gd = geometry(fly.donor_before, R(fly.donor_before)), gr = geometry(fly.recip_before, R(fly.recip_before));
                const [x0, y0] = electronXY(fly.donor_before, gd, cx[fly.from], cy, fly.electron_before, turn(fly.t0)(fly.electron_before.n));
                const after = sc.states[fly.to].find(z => z.t === fly.t1).atom;
                const [x1, y1] = electronXY(after, gr, cx[fly.to], cy, fly.electron_after, turn(fly.t1)(fly.electron_after.n));
                const u = ease((t - fly.t0) / FLY), lift = 60 + Math.abs(x1 - x0) * 0.25;
                const qx = (x0 + x1) / 2, qy = Math.min(y0, y1) - lift;
                const bx = (1 - u) * (1 - u) * x0 + 2 * (1 - u) * u * qx + u * u * x1, by = (1 - u) * (1 - u) * y0 + 2 * (1 - u) * u * qy + u * u * y1;
                s += `<path d="M${num(x0, 1)},${num(y0, 1)} Q${num(qx, 1)},${num(qy, 1)} ${num(x1, 1)},${num(y1, 1)}" style="fill:none;stroke:${C.val}" stroke-width="1.4" stroke-dasharray="5 5" opacity="0.7"/>`;
                const col = ORB[fly.electron_before.l];
                s += `<g data-figpart="${id}:electron">${circle(bx, by, 7.5, col, C.ink, 2)}${tx(bx + 11, by - 10, `e⁻ from ${fly.from_subshell}`, { size: 16, color: C.ink, weight: 700 })}</g>`;
                const giver = derive(sc.states[fly.from].find(z => z.t === fly.t0).atom), before = derive(fly.donor_before);
                headline = `a ${fly.from_subshell} electron leaves ${pl.metal}'s ${shellName(fly.electron_before.n)}`;
                subline = giver.outer_shell < before.outer_shell
                    ? `that shell is now empty, so ${pl.metal}'s outermost shell becomes ${shellName(giver.outer_shell)}: it is ${giver.species}, and smaller`
                    : `${pl.metal} is now ${giver.species}; its outermost shell is still ${shellName(giver.outer_shell)}`;
                subline2 = `it will land in ${pl.nonmetal}'s ${fly.to_subshell}, the dotted empty place in its ${shellName(fly.electron_after.n)}`;
            } else {
                const last = sc.transfers.filter(tr => tr.t1 <= t).pop();
                if (last && t < sc.tPull) {
                    const got = derive(sc.states[last.to].find(z => z.t === last.t1).atom), was = derive(last.recip_before);
                    headline = `${pl.nonmetal} takes it into its ${last.to_subshell} (${shellName(last.electron_after.n)}): now ${got.species}`;
                    subline = `same outermost shell, but now ${got.electrons} electrons on ${got.protons} protons: they push each other out, so it grows`;
                    if (n === 2) {
                        const dm = derive(sc.final[0]), dm0 = derive(sc.atoms[0]);
                        subline2 = `${dm0.species}: ${dm0.radius_pm} → ${dm.radius_pm} pm (lost its ${SHELL[dm0.outer_shell - 1]} shell)   ${was.species}: ${was.radius_pm} → ${got.radius_pm} pm`;
                    }
                }
            }
            if (t >= sc.tPull) {
                // Coulomb's law: the pull grows as q₊·q₋ / d²; drawn as arrows on both ions, pointing at each other
                const qq = Math.abs(pl.give * pl.take), contact = (pl.r_cation.pm + pl.r_anion.pm) * k;
                for (let i = 0; i < n - 1; i++) {
                    const d = cx[i + 1] - cx[i], len = clamp(34 * qq * (contact / d) ** 2, 22, 90);
                    if (t < sc.tBond) {
                        const ea = cx[i] + geoms[i].g.R, eb = cx[i + 1] - geoms[i + 1].g.R, y = cy - Math.min(geoms[i].g.R, geoms[i + 1].g.R) - 16;
                        s += arrowLine(ea - len, y, ea, y, C.green, 3.2) + arrowLine(eb + len, y, eb, y, C.green, 3.2)
                            + tx((ea + eb) / 2, y - 10, 'pull', { size: 14, anchor: 'middle', color: C.green, weight: 700 });
                    } else {
                        s += bondDrawing(id, cx[i], cx[i + 1], cy, geoms[i].g.R, geoms[i + 1].g.R, i === 0 ? pl : null, ease((t - sc.tBond) / 0.8), p.values !== false);
                    }
                }
                if (t < sc.tBond) {
                    headline = `opposite charges attract: ${pl.cation} and ${pl.anion} pull together`;
                    subline = 'the arrows grow as they get closer: the pull goes as charge × charge ÷ distance²';
                } else {
                    headline = `ionic bond: ${pl.formula_text}, held by the attraction of + and −`;
                    subline = 'no electron is shared; they stop where the pull of the charges equals the push of their full shells';
                }
            }            s += tx(16, 28, headline, { size: 19, weight: 700 });
            if (subline) s += tx(16, 50, subline, { size: 14, color: C.pencil });
            if (subline2) s += tx(16, 68, subline2, { size: 14, color: C.pencil });
            s += orbitalLegend(16, H - 30, [0, 1]);
            s += tx(W - 12, H - 8, 'Bohr shells; sizes to one scale (atom: covalent/metallic radius, ion: ionic radius, as NCERT compares them)', { size: 12, anchor: 'end', color: C.pencil });
            return svgWrap(id, W, H, s, label || `${pl.metal} and ${pl.nonmetal} form ${pl.formula}`);
        }
    });

    /* ================================================================ tool: bond_energy
       Why two ions stop at the bond length. A model with two parts, both labelled:
         attraction  Coulomb's law, E = −k·|q₊q₋| / r, with k·N_A = 138 935 kJ mol⁻¹ pm
         repulsion   the full shells resist overlapping, E = B / rⁿ (Born); n from the noble gas each ion matches
                     (Pauling: He 5, Ne 7, Ar 9, Kr 10, Xe 12; the pair uses the average)
       B is fixed so that the total is lowest at r₀ = r₊ + r₋ (the ionic radii in the data): the model is built
       to stop where the data say the ions touch, and shows why there, and how deep the dip is. */
    const KC = 138935.5;
    const BORN = { He: 5, Ne: 7, Ar: 9, Kr: 10, Xe: 12 };
    function bondEnergy(p) {
        need();
        const pl = planTransfer(p.metal, p.nonmetal);
        const qq = pl.give * pl.take, r0 = pl.r_cation.pm + pl.r_anion.pm;
        const nB = (BORN[pl.cation_like] + BORN[pl.anion_like]) / 2;
        const B = KC * qq * r0 ** (nB - 1) / nB;
        const att = r => -KC * qq / r, rep = r => B / r ** nB, tot = r => att(r) + rep(r);
        const r = p.r || r0;
        const force = -(KC * qq / r ** 2 - nB * B / r ** (nB + 1));      // −dE/dr: + pushes apart, − pulls together
        return {
            plan: pl, r0, born_n: nB, r, attraction: att(r), repulsion: rep(r), total: tot(r), well: tot(r0),
            atoms_level: pl.energy ? -pl.energy.ion_pair_cost : null, att, rep, tot,
            force: Math.abs(r - r0) < 2 ? 'balanced' : force > 0 ? 'push apart' : 'pull together',
            model: 'Coulomb attraction + Born repulsion; r₀ from ionic radii (crystal values), Born exponents from Pauling'
        };
    }
    F.register('bond_energy', {
        title: 'Why ions stop at the bond length: energy against distance',
        use_when: 'An ionic pair (NaCl, KF, MgO …): attraction (Coulomb), repulsion of the full shells, and their sum, '
            + 'lowest at the bond length r₊ + r₋. Slide the distance and watch the ions and the energy.',
        subjects: ['Chemistry'],
        params: {
            metal: { type: 'string', required: true, desc: 'metal symbol' },
            nonmetal: { type: 'string', required: true, desc: 'non-metal symbol' },
            r: { type: 'number', min: 150, max: 900, desc: 'distance between the nuclei, pm (default: the bond length)' },
            values: { type: 'boolean', desc: 'false hides the numbers' }
        },
        parts: 'cation, anion, total, attraction, repulsion, minimum',
        example: { metal: 'Na', nonmetal: 'Cl', r: 450 },
        validate(p) {
            const errs = F.validate('electron_transfer', { metal: p.metal, nonmetal: p.nonmetal });
            if (errs.length) return errs;
            const pl = planTransfer(p.metal, p.nonmetal);
            if (pl.n_metal !== 1 || pl.n_nonmetal !== 1) return [`the curve is for one pair of ions; ${pl.formula} is not 1:1`];
            if (!BORN[pl.cation_like] || !BORN[pl.anion_like]) return ['no Born exponent for these ions'];
            return checkParams(this.params, p);
        },
        controls(p) {
            const r0 = bondEnergy(p).r0;
            return [{ param: 'r', label: 'distance', min: Math.round(r0 * 0.78), max: Math.round(r0 * 3), step: 2, unit: 'pm' }];
        },
        compute(p) { const f = bondEnergy(p); ['att', 'rep', 'tot', 'plan'].forEach(k => delete f[k]); return f; },
        readout(p) {
            const f = bondEnergy(p), e = v => `${v > 0 ? '+' : ''}${minus(fmtInt(v))} kJ/mol`;
            return [['distance', `${fmtInt(f.r)} pm (bond length ${fmtInt(f.r0)} pm)`], ['attraction', e(f.attraction)],
                ['repulsion', e(f.repulsion)], ['total', e(f.total), f.force === 'balanced' ? 'good' : null],
                ['the ions', f.force === 'balanced' ? 'stay: pull and push balance' : f.force === 'push apart' ? 'are pushed apart: shells overlap' : 'are pulled together', f.force === 'push apart' ? 'warn' : null]];
        },
        render(p, id, label) {
            const f = bondEnergy(p), pl = f.plan;
            const W = 600, H = 530;
            // the two ions at this distance, drawn by the engine, on one scale
            const k = 0.34, ycat = 132, cat = makeAtom(pl.metal, { charge: pl.give }), an = makeAtom(pl.nonmetal, { charge: -pl.take });
            const rc = pl.r_cation.pm * k, ra = pl.r_anion.pm * k, xm = W / 2, xc = xm - f.r * k / 2, xa = xm + f.r * k / 2;
            let s = drawAtom(id, cat, geometry(cat, rc), xc, ycat, {}) + drawAtom(id, an, geometry(an, ra), xa, ycat, {});
            s += ionLabel(xc - rc - 22, ycat + 8, pl.metal, pl.give, 22) + ionLabel(xa + ra + 24, ycat + 8, pl.nonmetal, -pl.take, 22);
            if (f.force === 'push apart') s += tx(xm, ycat + Math.max(rc, ra) + 20, 'shells overlap: pushed apart', { size: 14, anchor: 'middle', color: C.plus, weight: 700 });
            // the energy graph
            const x0 = 70, x1 = W - 20, y0 = 250, y1 = H - 64, rMin = f.r0 * 0.78, rMax = f.r0 * 3;
            const eMin = f.well * 1.25, eMax = -f.well * 0.9;
            const X = r => x0 + (r - rMin) / (rMax - rMin) * (x1 - x0), Y = e => y0 + (eMax - clamp(e, eMin, eMax)) / (eMax - eMin) * (y1 - y0);
            s += line(x0, y0, x0, y1, C.ink, 1.4) + line(x0, Y(0), x1, Y(0), C.ink, 1.2);
            s += tx(x0 - 6, Y(0) + 4, '0', { size: 13, anchor: 'end', color: C.pencil }) + tx(x1, Y(0) - 6, 'ions far apart', { size: 13, anchor: 'end', color: C.pencil });
            s += tx(x0 + 6, y0 + 12, 'energy, kJ/mol', { size: 13, color: C.pencil }) + tx(x1, y1 + 22, 'distance between the nuclei, pm →', { size: 13, anchor: 'end', color: C.pencil });
            const path = (fn, n = 140) => { let d = ''; for (let i = 0; i <= n; i++) { const r = rMin + (rMax - rMin) * i / n; d += `${i ? 'L' : 'M'}${num(X(r), 1)},${num(Y(fn(r)), 1)}`; } return d; };
            s += `<path data-figpart="${id}:attraction" d="${path(f.att)}" style="fill:none;stroke:${C.minusC}" stroke-width="2" stroke-dasharray="6 4"/>`;
            s += `<path data-figpart="${id}:repulsion" d="${path(f.rep)}" style="fill:none;stroke:${C.plus}" stroke-width="2" stroke-dasharray="6 4"/>`;
            s += `<path data-figpart="${id}:total" d="${path(f.tot)}" style="fill:none;stroke:${C.ink}" stroke-width="3"/>`;
            s += tx(X(rMax * 0.92), Y(f.att(rMax * 0.92)) + 18, 'attraction (+ and −)', { size: 13.5, anchor: 'end', color: C.minusC, weight: 700 });
            s += tx(X(f.r0 * 0.83) + 8, Y(f.rep(f.r0 * 0.83)) + 4, 'repulsion (full shells)', { size: 13.5, color: C.plus, weight: 700 });
            s += tx(X(f.r0 * 1.6), Y(f.tot(f.r0 * 1.6)) + 22, 'total', { size: 15, color: C.ink, weight: 700 });
            // the bottom of the dip: the bond length
            s += `<g data-figpart="${id}:minimum">${line(X(f.r0), Y(f.well), X(f.r0), Y(0), C.green, 1.5, '4 4')}${circle(X(f.r0), Y(f.well), 6, C.green, C.ink, 1.2)}`
                + tx(X(f.r0) + 10, Y(f.well) + 22, `lowest energy at ${fmtInt(f.r0)} pm = the bond length`, { size: 14, color: C.green, weight: 700 })
                + (p.values !== false ? tx(X(f.r0) + 10, Y(f.well) + 40, `${minus(fmtInt(f.well))} kJ/mol below the free ions (model)`, { size: 13, color: C.green }) : '') + '</g>';
            if (f.atoms_level != null) {
                s += line(x0, Y(f.atoms_level), x1, Y(f.atoms_level), C.pencil, 1.2, '2 4')
                    + tx(x1, Y(f.atoms_level) - 6, `${pl.metal} + ${pl.nonmetal} atoms (${minus(fmtInt(f.atoms_level))}: making the ions costs ${fmtInt(-f.atoms_level)})`, { size: 12.5, anchor: 'end', color: C.pencil });
            }
            // where the slider is
            s += line(X(f.r), y0, X(f.r), y1, C.pencil, 1, '2 3') + circle(X(f.r), Y(f.total), 6.5, C.paper, C.ink, 2.4);
            s += tx(16, 26, `${pl.cation} and ${pl.anion}: why they stop at ${fmtInt(f.r0)} pm`, { size: 19, weight: 700 });
            s += tx(W - 12, H - 6, `model: Coulomb attraction + Born repulsion (n = ${f.born_n}, Pauling); r₀ = ${pl.r_cation.pm} + ${pl.r_anion.pm} pm from the data`, { size: 12, anchor: 'end', color: C.pencil });
            return svgWrap(id, W, H, s, label || `${pl.formula}: energy against distance`);
        }
    });

    const arrowLine = (x1, y1, x2, y2, c, w = 2.4) => {
        const a = Math.atan2(y2 - y1, x2 - x1), h = 8;
        return line(x1, y1, x2, y2, c, w)
            + `<path d="M${num(x2 - h * Math.cos(a - 0.45), 1)},${num(y2 - h * Math.sin(a - 0.45), 1)} L${num(x2, 1)},${num(y2, 1)} L${num(x2 - h * Math.cos(a + 0.45), 1)},${num(y2 - h * Math.sin(a + 0.45), 1)}" style="fill:none;stroke:${c}" stroke-width="${w}" stroke-linejoin="round"/>`;
    };
    /* The bond between a cation (left) and an anion (right) that touch: field lines from + to − (the attraction
       itself), the pull and the push balanced at the contact, and the bond length from the two ionic radii. */
    function bondDrawing(id, xa, xb, cy, ra, rb, pl, u, values) {
        let s = `<g data-figpart="${id}:bond" opacity="${num(u, 2)}">`;
        // field lines leave the + ion and end on the − ion: the attraction itself, drawn over and under the pair
        [-1, 1].forEach(side => [22, 46, 70].forEach((deg, i) => {
            const a = deg * Math.PI / 180, b = Math.PI - a * 0.8;
            const x0 = xa + ra * Math.cos(a), y0 = cy + side * ra * Math.sin(a);
            const x1 = xb + rb * Math.cos(b), y1 = cy + side * rb * Math.sin(b);
            const qx = (x0 + x1) / 2, qy = cy + side * (Math.max(ra, rb) * 0.55 + 20 + 22 * i);
            const mx = 0.25 * x0 + 0.5 * qx + 0.25 * x1, my = 0.25 * y0 + 0.5 * qy + 0.25 * y1;
            const tdx = x1 - x0, tdy = (y1 - y0) * 0.5, tl = Math.hypot(tdx, tdy) || 1, ux = tdx / tl, uy = tdy / tl;
            s += `<path d="M${num(x0, 1)},${num(y0, 1)} Q${num(qx, 1)},${num(qy, 1)} ${num(x1, 1)},${num(y1, 1)}" style="fill:none;stroke:${C.green}" stroke-width="1.8" stroke-dasharray="5 4"/>`;
            s += `<path d="M${num(mx - 7 * ux - 4 * uy, 1)},${num(my - 7 * uy + 4 * ux, 1)} L${num(mx, 1)},${num(my, 1)} L${num(mx - 7 * ux + 4 * uy, 1)},${num(my - 7 * uy - 4 * ux, 1)}" style="fill:none;stroke:${C.green}" stroke-width="2"/>`;
        }));
        if (pl) {
            s += tx((xa + xb) / 2, cy - Math.max(ra, rb) * 0.55 - 74, 'attraction of + and − (field lines from + to −)', { size: 14.5, anchor: 'middle', color: C.green, weight: 700 });
            if (values) {
                const yd = cy + Math.max(ra, rb) + 66;
                s += line(xa, yd, xb, yd, C.ink, 1.3) + line(xa, yd - 6, xa, yd + 6, C.ink, 1.3) + line(xb, yd - 6, xb, yd + 6, C.ink, 1.3);
                s += tx((xa + xb) / 2, yd - 7, `bond length ${pl.r_cation.pm} + ${pl.r_anion.pm} = ${fmtInt(pl.r_cation.pm + pl.r_anion.pm)} pm`, { size: 14, anchor: 'middle' });
            }
        }
        return s + '</g>';
    }
    /* The pair steps back into a slice of its crystal: in rock salt the ions alternate along every row and column, so
       each ion touches four of the other kind in this slice, plus one above and one below it. */
    function renderCrystal(id, sc, t, zoom, k, cx, cy, W, H, label, p) {
        const pl = sc.plan, coord = sc.crystal.coordination.value;
        const a = (pl.r_cation.pm + pl.r_anion.pm) * k;                 // centre to centre, touching
        const zf = Math.min(0.5, (W - 40) / (6 * a + 2 * pl.r_anion.pm * k)), z = lerp(1, zf, zoom);
        const mid = (cx[0] + cx[1]) / 2, ox = lerp(mid, W / 2, zoom), oy = cy + 10 * zoom;
        const cat = sc.final[0], an = sc.final[1], rot = turn(t);
        let s = '';
        for (let j = -1; j <= 1; j++) for (let i = -3; i <= 4; i++) {
            const isCat = ((i + j) % 2 + 2) % 2 === 0, atom = isCat ? cat : an;
            const r = (isCat ? pl.r_cation.pm : pl.r_anion.pm) * k * z;
            const x = ox + (i - 0.5) * a * z, y = oy + j * a * z;
            if (x + r < 0 || x - r > W) continue;
            const pair = j === 0 && (i === 0 || i === 1);
            if (pair) {
                s += `<g data-figpart="${id}:atom-${i}">${drawAtom(id, atom, geometry(atom, r), x, y, { rot })}</g>` + circle(x, y, r + 3, 'none', C.green, 2.6);
            } else {
                s += `<g opacity="${num(zoom, 2)}">${circle(x, y, r, isCat ? C.plusFill : C.minusFill, isCat ? C.plus : C.minusC, 1.6)}`
                    + tx(x, y + 6, isCat ? pl.cation : pl.anion, { size: clamp(r * 0.62, 12, 22), anchor: 'middle', weight: 700, color: isCat ? C.plus : C.minusC }) + '</g>';
            }
        }
        s += tx(16, 28, `solid ${pl.formula_text}: every ${pl.cation} is held by ${coord} ${pl.anion}`, { size: 19, weight: 700 });
        s += tx(16, 50, `${coord - 2} around it in this slice, one above and one below; the bond pulls every way, not along one line`, { size: 14, color: C.pencil, opacity: zoom });
        s += tx(W - 12, H - 8, `${sc.crystal.structure.value} structure (NCERT Class 11 §4.2); ringed: the pair we followed`, { size: 12.5, anchor: 'end', color: C.pencil });
        return svgWrap(id, W, H, s, label || `${pl.formula} crystal`);
    }

    /* ================================================================ tool: electron_sharing (covalent bonds)
       Atoms whose electronegativities are close (ΔEN below about 1.7) share instead of hand over. The engine decides:
         how many bonds   each atom pairs up until it matches a noble gas: 8 electrons (H: 2), counting shared ones
         which electrons  each atom's own unpaired electrons, one from each side, pair up between the nuclei
                          (opposite spins); if an atom has fewer unpaired electrons than bonds it needs (C, Si) one
                          s electron is first promoted into the empty p orbital (NCERT Class 11 §4.6)
         where the pair sits  nearer the more electronegative atom (δ+ / δ−) when ΔEN ≥ 0.4
       The picture is flat: partners sit where the central atom's unpaired electrons are; the real 3-D shape (H₂O bent,
       CH₄ tetrahedral) is the shape lab's job, and the figure says so. */
    const covR = e => (e.atomic_radius && /^k1/.test(e.atomic_radius.source) ? e.atomic_radius : e.covalent_radius || e.atomic_radius);
    const valenceOf = e => V(e, 'valence_electrons');
    const needOf = e => (e.z === 1 ? 2 : 8) - valenceOf(e);
    function unpairedOuter(atom) {
        const nMax = Math.max(...atom.electrons.map(x => x.n)), cnt = {};
        atom.electrons.filter(x => x.n === nMax).forEach(x => { const k = `${x.l}.${x.m}`; cnt[k] = (cnt[k] || 0) + 1; });
        return atom.electrons.filter(x => x.n === nMax && cnt[`${x.l}.${x.m}`] === 1).sort((a, b) => (a.l - b.l) || (a.m - b.m));
    }
    // excite one paired s electron into an empty p orbital of the same shell (2s² 2p² → 2s¹ 2p³)
    function promote(atom) {
        const nMax = Math.max(...atom.electrons.map(x => x.n));
        const sDown = atom.electrons.find(x => x.n === nMax && x.l === 0 && x.s < 0);
        const pm = [0, 1, 2].find(m => !atom.electrons.some(x => x.n === nMax && x.l === 1 && x.m === m));
        if (!sDown || pm == null) return null;
        const moved = Object.assign({}, sDown, { l: 1, m: pm, s: 1 });
        return { atom: Object.assign({}, atom, { electrons: atom.electrons.map(x => (x === sDown ? moved : x)), excited: true }), from: sDown, to: moved };
    }
    function planShare(a, b) {
        need();
        const A = BY[a], B = BY[b];
        const out = { a, b };
        const ea = V(A, 'electronegativity'), eb = V(B, 'electronegativity');
        out.delta_en = ea != null && eb != null ? Math.round(Math.abs(ea - eb) * 100) / 100 : null;
        const na = needOf(A), nb = needOf(B);
        let central, partner, nPartners, order;
        if (a === b) { central = a; partner = b; nPartners = 1; order = na; }
        else if (na === 1 && nb === 1) { central = ea <= eb ? a : b; partner = central === a ? b : a; nPartners = 1; order = 1; }
        else if (na === 1 || nb === 1) { central = na === 1 ? b : a; partner = central === a ? b : a; nPartners = needOf(BY[central]); order = 1; }
        else return Object.assign(out, { unsupported: `${a} and ${b} both need more than one electron (like CO₂): multiple bonds to several partners come later` });
        const C0 = BY[central], P0 = BY[partner];
        const hFirst = partner === 'H' && [16, 17].includes(V(C0, 'group'));
        const formula = a === b ? `${a}2` : hFirst ? `H${nPartners > 1 ? nPartners : ''}${central}` : `${central}${partner}${nPartners > 1 ? nPartners : ''}`;
        const cAtom = makeAtom(central), needPromote = unpairedOuter(cAtom).length < (a === b ? order : nPartners);
        Object.assign(out, {
            central, partner, partners: nPartners, bond_order: order, formula, formula_text: subs(formula),
            kind: out.delta_en == null ? 'covalent' : out.delta_en >= 1.7 ? 'ionic' : out.delta_en >= 0.4 ? 'polar covalent' : 'non-polar covalent',
            promotion: needPromote, more_en: ea === eb ? null : (ea > eb ? a : b),
            r_central: covR(C0), r_partner: covR(P0)
        });
        out.bond_length = order === 1 && out.r_central && out.r_partner ? out.r_central.value + out.r_partner.value : null;
        if (formula === 'O2') out.note = 'the Lewis picture pairs every electron, but O₂ is attracted by a magnet (two unpaired electrons): molecular orbital theory explains it (NCERT Class 11 §4.7)';
        return out;
    }
    const S_SHOW = 0.8, S_PROMO = 1.2, S_APPROACH = 1.3, S_PAIR = 1.0, S_GAP = 0.25, S_HOLD = 2.4;
    // the whole story as data: atoms, where they end up, which electrons pair, and when
    function shareScene(p) {
        const pl = planShare(p.a, p.b);
        let central = makeAtom(pl.central, { key: `${pl.central}c` });
        let promo = null;
        if (pl.promotion) { promo = promote(central); central = promo.atom; }
        const partners = Array.from({ length: pl.partners }, (_, i) => makeAtom(pl.partner, { key: `${pl.partner}${i}` }));
        const cU = unpairedOuter(central);
        const angleOf = (atom, x) => { const ls = shellOrbitals(atom, x.n), O = ls.reduce((s, l) => s + 2 * l + 1, 0); let j = 0; for (const l of ls) { if (l === x.l) break; j += 2 * l + 1; } return -Math.PI / 2 + 2 * Math.PI * (j + x.m) / O; };
        const pairs = [];
        const tStart = S_SHOW + (promo ? S_PROMO : 0) + S_APPROACH;
        if (pl.a === pl.b) {                 // X₂: k pairs between the same two atoms
            const pU = unpairedOuter(partners[0]);
            for (let i = 0; i < pl.bond_order; i++) pairs.push({ partner: 0, ec: cU[i], ep: pU[i], t0: tStart + i * (S_PAIR + S_GAP) });
        } else {
            for (let i = 0; i < pl.partners; i++) pairs.push({ partner: i, ec: cU[i], ep: unpairedOuter(partners[i])[0], t0: tStart + i * (S_PAIR + S_GAP) });
        }
        // directions: X₂ and 1:1 along the line; otherwise towards the central atom's unpaired orbitals
        const dirs = pl.partners === 1 ? [0] : pairs.map(q => angleOf(central, q.ec));
        const tEnd = (pairs.length ? pairs[pairs.length - 1].t0 + S_PAIR : tStart) + S_HOLD;
        return { plan: pl, central, partners, promo, pairs, dirs, angleOf, tStart, tEnd };
    }
    F.register('electron_sharing', {
        title: 'Covalent bond: atoms share electron pairs (any two non-metals)',
        use_when: 'How a covalent bond forms (H₂, Cl₂, O₂, N₂, HCl, H₂O, NH₃, CH₄, PCl₃, CCl₄ …): each atom\'s own unpaired '
            + 'electrons pair up between the nuclei until every atom matches a noble gas; promotion for C; δ+/δ− for polar '
            + 'bonds. Play it with "at".',
        subjects: ['Chemistry'],
        params: {
            a: { type: 'string', required: true, desc: 'first element, e.g. "H"' },
            b: { type: 'string', required: true, desc: 'second element, e.g. "Cl" (same as a for Cl₂, O₂, N₂)' },
            at: { type: 'number', min: 0, max: 30, desc: 'time in the animation, s' },
            stage: { type: 'string', enum: ['atoms', 'molecule'], desc: 'still picture without "at" (default molecule)' },
            values: { type: 'boolean', desc: 'false hides counts and lengths' }
        },
        parts: 'central, partner-0 … , pair-0 …',
        example: { a: 'H', b: 'Cl', stage: 'molecule' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            const A = BY[p.a], B = BY[p.b];
            if (!A || !B) return [`unknown element "${!A ? p.a : p.b}"`];
            for (const e of [A, B]) {
                if (e.z !== 1 && V(e, 'metal_type') === 'metal') return [`${e.symbol} is a metal: metals give electrons away (electron_transfer)`];
                if (V(e, 'group') === 18) return [`${e.symbol} is a noble gas: it already matches itself`];
                if (e.z !== 1 && (valenceOf(e) < 4 || !['p'].includes(V(e, 'block')))) return [`${e.symbol} has too few outer electrons for an octet by sharing (octet exceptions come later)`];
            }
            const pl = planShare(p.a, p.b);
            if (pl.unsupported) return [pl.unsupported];
            if (pl.kind === 'ionic') return [`ΔEN = ${pl.delta_en}: ${p.a} and ${p.b} transfer electrons instead (electron_transfer)`];
            if (pl.partners > 4 || pl.bond_order > 3) return ['more than four bonds is not drawn'];
            if (!pl.r_central || !pl.r_partner) return ['no covalent radius in the data'];
            return errs;
        },
        animate: { param: 'at', end: p => { try { return shareScene(p).tEnd; } catch (e) { return 0; } }, label: 't' },
        compute(p) {
            const sc = shareScene(p), pl = Object.assign({}, sc.plan);
            pl.r_central = pl.r_central.value; pl.r_partner = pl.r_partner.value;
            const cUsed = sc.pairs.length;
            return Object.assign(pl, {
                pairs: sc.pairs.map(q => ({ central_electron: subKey(q.ec.n, q.ec.l), partner_electron: subKey(q.ep.n, q.ep.l) })),
                lone_pairs_central: (derive(sc.central).outer_electrons - cUsed) / 2,
                lone_pairs_partner: (derive(sc.partners[0]).outer_electrons - (pl.a === pl.b ? cUsed : 1)) / 2,
                promoted: sc.promo ? `${subKey(sc.promo.from.n, sc.promo.from.l)} → ${subKey(sc.promo.to.n, sc.promo.to.l)}` : null
            });
        },
        readout(p) {
            const sc = shareScene(p), pl = sc.plan, t = p.at == null ? sc.tEnd : p.at;
            const formed = sc.pairs.filter(q => q.t0 + S_PAIR <= t).length;
            const rows = [['ΔEN', `${pl.delta_en}: ${pl.kind}`, pl.kind === 'non-polar covalent' ? 'good' : null],
                ['shared pairs', `${formed} of ${sc.pairs.length}${pl.bond_order > 1 ? ` (${['', 'single', 'double', 'triple'][pl.bond_order]} bond)` : ''}`]];
            if (formed === sc.pairs.length) rows.push(['molecule', pl.formula_text, 'good']);
            if (pl.bond_length && formed) rows.push(['bond length', `≈ ${pl.r_central.value} + ${pl.r_partner.value} = ${pl.bond_length} pm (covalent radii)`]);
            if (pl.note && formed === sc.pairs.length) rows.push(['beyond', pl.note, 'warn']);
            return rows;
        },
        render(p, id, label) {
            const sc = shareScene(p), pl = sc.plan, cE = BY[pl.central], pE = BY[pl.partner];
            const t = p.at == null ? ((p.stage || 'molecule') === 'atoms' ? 0 : sc.tEnd) : clamp(p.at, 0, sc.tEnd);
            const W = 600, H = 540, cx0 = W / 2, cy0 = 300;
            const doneAll = sc.pairs.every(q => t >= q.t0 + S_PAIR), polar = doneAll && pl.delta_en >= 0.4;
            const deltaOf = sym => (!polar ? '' : sym === pl.more_en ? 'δ−' : 'δ+');
            const atomLabel = (x, y, sym) => tx(x, y, sym, { size: 22, anchor: 'middle', weight: 700 })
                + (deltaOf(sym) ? tx(x + 16, y - 12, deltaOf(sym), { size: 16, weight: 700, color: deltaOf(sym) === 'δ−' ? C.minusC : C.plus }) : '');
            const rc = pl.r_central.value, rp = pl.r_partner.value, d = rc + rp, GROW = 1.32;     // shells drawn a little wider so they overlap where shared
            const span = pl.partners === 1 ? (d + GROW * (rc + rp)) : 2 * (d + GROW * rp);
            const k = Math.min(1.5, (W - 60) / span, (H - 170) / (pl.partners === 1 ? 2 * GROW * Math.max(rc, rp) : 2 * (d + GROW * rp)));
            const app = ease((t - S_SHOW - (sc.promo ? S_PROMO : 0)) / S_APPROACH), gap = 80;
            // final positions
            const sep = d * k + gap * (1 - app);
            const cPos = pl.partners === 1 ? [cx0 - sep / 2, cy0] : [cx0, cy0];
            const pPos = sc.dirs.map(a => {
                const ux = Math.cos(a), uy = Math.sin(a), dd = d * k + gap * (1 - app);
                return pl.partners === 1 ? [cPos[0] + dd, cy0] : [cPos[0] + ux * dd, cPos[1] + uy * dd];
            });
            const toward = (from, to) => Math.atan2(to[1] - from[1], to[0] - from[0]);
            const shared = new Set(), skip = new Set();
            sc.pairs.forEach(q => { if (t >= q.t0) { skip.add(q.ec.uid); skip.add(q.ep.uid); } });
            let s = '';
            // the central atom (promotion animates its moving electron)
            const cAtom = sc.central, gC = geometry(cAtom, rc * k * GROW);
            const cRot = pl.partners === 1 ? (() => { const a0 = sc.angleOf(cAtom, sc.pairs[0].ec); return () => -a0; })() : () => 0;
            const promoing = sc.promo && t >= S_SHOW && t < S_SHOW + S_PROMO;
            const beforePromo = sc.promo && t < S_SHOW;
            const showC = beforePromo ? makeAtom(pl.central, { key: `${pl.central}c` }) : cAtom;
            if (promoing) skip.add(sc.promo.to.uid);
            s += `<g data-figpart="${id}:central">${drawAtom(id, showC, gC, cPos[0], cPos[1], { rot: cRot, skip, holes: t < sc.tStart && !promoing })}</g>`;
            if (promoing) {
                const u = ease((t - S_SHOW) / S_PROMO), gc0 = geometry(makeAtom(pl.central), rc * k * GROW);
                const [x0, y0] = electronXY(makeAtom(pl.central, { key: `${pl.central}c` }), gc0, cPos[0], cPos[1], sc.promo.from, cRot(sc.promo.from.n));
                const [x1, y1] = electronXY(cAtom, gC, cPos[0], cPos[1], sc.promo.to, cRot(sc.promo.to.n));
                s += circle(lerp(x0, x1, u), lerp(y0, y1, u) - Math.sin(Math.PI * u) * 22, dotSize(gC.rings[2] || 20, [0, 1]) * 1.4, ORB[u < 0.5 ? 0 : 1], C.ink, 2);
            }
            // partners, turned so their unpaired electron faces the central atom
            sc.partners.forEach((pa, i) => {
                const q = sc.pairs.find(z => z.partner === i), a0 = sc.angleOf(pa, q.ep), face = toward(pPos[i], cPos);
                const g = geometry(pa, rp * k * GROW);
                s += `<g data-figpart="${id}:partner-${i}">${drawAtom(id, pa, g, pPos[i][0], pPos[i][1], { rot: () => face - a0, skip, holes: t < sc.tStart })}</g>`;
                s += atomLabel(pPos[i][0] + Math.cos(face + Math.PI) * (g.R + 20), pPos[i][1] + Math.sin(face + Math.PI) * (g.R + 20) + 7, pl.partner);
            });
            // the central label sits where no partner is: on the diagonal between two bond directions
            s += pl.partners === 1 ? atomLabel(cPos[0] - gC.R - 20, cPos[1] + 7, pl.central)
                : atomLabel(cPos[0] - gC.R * 0.78 - 14, cPos[1] - gC.R * 0.78 - 8, pl.central);
            // the shared pairs: each electron travels from its own slot to the place between the nuclei
            const enC = V(cE, 'electronegativity'), enP = V(pE, 'electronegativity');
            sc.pairs.forEach((q, i) => {
                if (t < q.t0) return;
                const u = ease((t - q.t0) / S_PAIR), P = pPos[q.partner];
                const pa = sc.partners[q.partner], a0 = sc.angleOf(pa, q.ep), face = toward(P, cPos);
                const [xc, yc] = electronXY(cAtom, gC, cPos[0], cPos[1], q.ec, cRot(q.ec.n));
                const [xp, yp] = electronXY(pa, geometry(pa, rp * k * GROW), P[0], P[1], q.ep, face - a0);
                // where the pair sits: at the touching point of the two covalent radii, moved toward the more electronegative atom
                let f = rc / d;
                if (pl.delta_en >= 0.4 && enC !== enP) f += (enP > enC ? 1 : -1) * Math.min(0.22, 0.11 * pl.delta_en);
                const mx = lerp(cPos[0], P[0], f), my = lerp(cPos[1], P[1], f);
                const ang = toward(cPos, P), nx = -Math.sin(ang), ny = Math.cos(ang);
                // one pair: its two electrons side by side across the bond; several pairs (double, triple bond): each
                // pair lies along the bond and the pairs stack across it
                const multi = pl.a === pl.b && sc.pairs.length > 1, stack = multi ? (i - (sc.pairs.length - 1) / 2) * 14 : 0;
                const ax = multi ? Math.cos(ang) : nx, ay = multi ? Math.sin(ang) : ny;
                const tx1 = mx + nx * stack - ax * 5.5, ty1 = my + ny * stack - ay * 5.5, tx2 = mx + nx * stack + ax * 5.5, ty2 = my + ny * stack + ay * 5.5;
                const dot = 5.2;
                s += `<g data-figpart="${id}:pair-${i}">${circle(lerp(xc, tx1, u), lerp(yc, ty1, u), dot, ORB[q.ec.l], C.ink, 1.6)}${circle(lerp(xp, tx2, u), lerp(yp, ty2, u), dot, ORB[q.ep.l], C.ink, 1.6)}</g>`;
                if (u >= 1 && i === 0) s += tx(mx + nx * (40 + (pl.a === pl.b ? 14 * (sc.pairs.length - 1) : 0)), my + ny * (40 + (pl.a === pl.b ? 14 * (sc.pairs.length - 1) : 0)) + 4, sc.pairs.length > 1 && pl.a === pl.b ? `${sc.pairs.length} shared pairs` : 'shared pair', { size: 13, anchor: 'middle', color: C.green, weight: 700 });
            });
            // polarity
            const done = sc.pairs.every(q => t >= q.t0 + S_PAIR);

            // headline: what is happening now
            let head = `${pl.a === pl.b ? `two ${pl.a} atoms` : `${pl.central} and ${pl.partners > 1 ? `${pl.partners} ${pl.partner} atoms` : pl.partner}`}: unpaired electrons, each with a dotted empty place beside it`, sub = '';
            if (promoing) { head = `promotion: one ${subKey(sc.promo.from.n, sc.promo.from.l)} electron moves up to the empty ${subKey(sc.promo.to.n, sc.promo.to.l)} orbital`; sub = `now ${pl.central} has ${unpairedOuter(cAtom).length} unpaired electrons, one for each bond (NCERT Class 11 §4.6)`; }
            const now = sc.pairs.filter(q => t >= q.t0).pop();
            if (now && !done) { head = `one unpaired electron from each atom: they pair up between the nuclei (opposite spins)`; sub = `${pl.central}'s ${subKey(now.ec.n, now.ec.l)} + ${pl.partner}'s ${subKey(now.ep.n, now.ep.l)}: the pair belongs to both atoms`; }
            if (done) {
                const own = derive(cAtom).outer_electrons, sh = sc.pairs.length;
                head = `covalent bond${sc.pairs.length > 1 ? 's' : ''}: ${pl.formula_text}${pl.bond_order > 1 ? ` (${['', '', 'double', 'triple'][pl.bond_order]} bond)` : ''}`;
                const target = cE.z === 1 ? 2 : 8;
                sub = `${pl.central}: ${own} of its own + ${sh} from partners = ${own + sh} (like ${nobleLike(occupancy(makeAtom(pl.central, { charge: -sh })))}), ` +
                    (pl.a === pl.b ? 'the same for the other atom' : `each ${pl.partner}: ${derive(sc.partners[0]).outer_electrons} + 1 = ${derive(sc.partners[0]).outer_electrons + 1} (like ${nobleLike(occupancy(makeAtom(pl.partner, { charge: -1 })))})`);
                if (own + sh !== target) sub += ' (check!)';
            }
            s += tx(16, 28, head, { size: 17, weight: 700 }) + (sub ? tx(16, 50, sub, { size: 14, color: C.pencil }) : '');
            if (done && pl.partners > 1) s += tx(16, 70, 'drawn flat, where the unpaired electrons sit; the real shape comes from the shape lab', { size: 13, color: C.pencil });
            if (done && pl.delta_en >= 0.4) s += tx(16, pl.partners > 1 ? 88 : 70, `the pair sits nearer ${pl.more_en} (higher electronegativity, ΔEN = ${pl.delta_en}): ${pl.more_en} end δ−`, { size: 13, color: C.pencil });
            s += orbitalLegend(16, H - 30, [...cAtom.electrons, ...sc.partners[0].electrons].map(x => x.l));
            s += tx(W - 12, H - 8, 'Bohr shells drawn overlapping where electrons are shared; nuclei apart by the covalent radii', { size: 12, anchor: 'end', color: C.pencil });
            return svgWrap(id, W, H, s, label || `${pl.formula}: covalent bond`);
        }
    });

    /* ---------------------------------------------------------------- facts for text placeholders
       Element text never contains digits: it says {{ie1}}, and the number (with its unit) comes from here, so text and
       figures always agree. Each fact carries its source key for the hover. */
    const WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
    const word = n => (n >= 0 && n <= 10 ? WORDS[n] : String(n));
    function colourOf(nm) {
        return nm < 380 ? 'ultraviolet' : nm < 450 ? 'violet' : nm < 495 ? 'blue' : nm < 570 ? 'green'
            : nm < 590 ? 'yellow' : nm < 620 ? 'orange' : nm < 750 ? 'red' : 'infrared';
    }
    function facts(sym, partnerSym) {
        need();
        const e = BY[sym], a = atomFacts({ element: sym }), out = {};
        const put = (k, text, src, raw) => { out[k] = { text: String(text), source: src || null, value: raw !== undefined ? raw : text }; };
        const unit = (f, u, fmt = v => v) => (e[f] ? [fmt(e[f].value) + (u ? ` ${u}` : ''), e[f].source, e[f].value] : null);
        const set = (k, arr) => { if (arr) put(k, arr[0], arr[1], arr[2]); };
        put('name', V(e, 'name'), e.name.source); put('symbol', e.symbol, null); put('Z', e.z, 'computed');
        put('group', V(e, 'group'), 'computed'); put('period', V(e, 'period'), 'computed'); put('block', V(e, 'block'), 'computed');
        put('family', String(V(e, 'family')).toLowerCase(), e.family.source);
        put('shells', a.shells.join(', '), 'computed', a.shells); put('config', V(e, 'configuration').replace(/(\d)([spdf])(\d+)/g, (m, n, l, k) => n + l + sup(k)), e.configuration.source);
        put('valence_e', word(V(e, 'valence_electrons')), 'computed', V(e, 'valence_electrons'));
        put('neutrons', a.neutrons, 'nist-iso'); put('mass_number', a.mass_number, 'nist-iso');
        set('mass', unit('atomic_mass', 'g/mol'));
        set('radius', unit('atomic_radius', 'pm'));
        // the ion it forms: the engine's own answer for s/p elements, else the smallest charge with a radius
        const ions = e.ionic_radii || {};
        let mainQ = null;
        if (['s', 'p'].includes(V(e, 'block')) && V(e, 'group') !== 18) {
            const lose = toNobleGas(sym, +1), gain = V(e, 'metal_type') === 'metal' ? null : toNobleGas(sym, -1);
            mainQ = gain && ions[String(-gain)] ? -gain : lose && ions[String(lose)] ? lose : null;
        }
        if (mainQ == null) mainQ = Object.keys(ions).map(Number).sort((x, y) => Math.abs(x) - Math.abs(y))[0];
        if (mainQ != null) {
            const r = ions[String(mainQ)];
            put('ion', speciesName(sym, mainQ), 'computed'); put('ion_radius', `${r.value} pm`, r.source, r.value);
            if (r.alt) put('ion_radius_alt', `${r.alt.value} pm`, r.alt.source, r.alt.value);
            put('ion_like', nobleLike(occupancy(makeAtom(sym, { charge: mainQ }))) || '—', 'computed');
        }
        const ie = ieFacts({ element: sym });
        set('ie1', unit('ie1', 'kJ/mol', fmtInt));
        if (ie.ies[1]) put('ie2', `${fmtInt(ie.ies[1])} kJ/mol`, 'nist-ie', ie.ies[1]);
        if (ie.jump_ratio) put('jump_ratio', String(ie.jump_ratio), 'computed', ie.jump_ratio);
        set('egh', unit('electron_gain_enthalpy', 'kJ/mol', v => minus(fmtInt(v))));
        set('en', unit('electronegativity', '', en1));
        const eo = (V(e, 'electrode_potentials') || []).find(c => new RegExp(`^${sym}\\d*\\+ \\+ \\d*e- -> ${sym}\\(s\\)`).test(c.couple));
        if (eo) put('e0', `${minus(eo.E.toFixed(2))} V`, eo.source, eo.E);
        if (e.work_function) {
            const nm = Math.round(1239.84 / e.work_function.value);
            set('work_function', unit('work_function', 'eV'));
            put('threshold_nm', `${nm} nm`, 'computed', nm); put('threshold_colour', colourOf(nm), 'computed');
        }
        if (e.melting_point) put('mp', `${Math.round(e.melting_point.value - 273.15)} °C`, e.melting_point.source, e.melting_point.value - 273.15);
        if (e.boiling_point) put('bp', `${Math.round(e.boiling_point.value - 273.15)} °C`, e.boiling_point.source, e.boiling_point.value - 273.15);
        if (e.density) {
            set('density', unit('density', 'g/cm³'));
            put('floats', e.density.value < 1 ? 'floats on water' : 'sinks in water', 'computed');
        }
        put('discovered', V(e, 'discovered'), e.discovered.source);
        if (a.zeff_outer) { put('zeff', String(a.zeff_outer.Zeff), 'computed', a.zeff_outer.Zeff); put('shielding', String(a.zeff_outer.S), 'computed', a.zeff_outer.S); }
        if (mainQ > 0) {
            const fi = atomFacts({ element: sym, charge: mainQ });
            if (fi.zeff_outer) put('zeff_ion', String(fi.zeff_outer.Zeff), 'computed', fi.zeff_outer.Zeff);
            if (fi.zeff_outer && a.zeff_outer) put('zeff_factor', word(Math.round(fi.zeff_outer.Zeff / a.zeff_outer.Zeff)), 'computed');
        }
        put('core_e', word(e.z - a.outer_electrons), 'computed', e.z - a.outer_electrons);
        if (a.atom_to_nucleus) {
            put('nucleus_ratio', fmtInt(Math.round(a.atom_to_nucleus / 500) * 500), 'computed', a.atom_to_nucleus);
            put('ground_mm', `${num(150000 / a.atom_to_nucleus, 1)} mm`, 'computed', 150000 / a.atom_to_nucleus);
        }
        const iso = V(e, 'isotopes') || [];
        put('stable_isotopes', word(iso.length), 'nist-iso', iso.length);
        if (iso[0]) put('main_isotope', `${String(V(e, 'name')).toLowerCase()}-${iso[0].A}`, 'nist-iso');
        if (partnerSym) {
            const pf = planTransfer(sym, partnerSym), x = BY[partnerSym];
            put('p_name', V(x, 'name'), x.name.source); put('p_symbol', partnerSym, null);
            if (pf.anion) { put('p_ion', pf.anion, 'computed'); put('p_like', pf.anion_like, 'computed'); }
            put('p_en', en1(pf.en_nonmetal), x.electronegativity.source, pf.en_nonmetal);
            put('delta_en', String(pf.delta_en), 'computed', pf.delta_en); put('bond', pf.bond, 'computed');
            if (pf.formula) put('formula', pf.formula_text, 'computed');
            set('p_egh', [minus(fmtInt(V(x, 'electron_gain_enthalpy'))) + ' kJ/mol', x.electron_gain_enthalpy.source, V(x, 'electron_gain_enthalpy')]);
            if (pf.r_nonmetal) set('p_radius', [`${pf.r_nonmetal.pm} pm`, pf.r_nonmetal.source, pf.r_nonmetal.pm]);
            if (pf.r_anion) set('p_ion_radius', [`${pf.r_anion.pm} pm`, pf.r_anion.source, pf.r_anion.pm]);
            if (pf.r_cation && pf.r_anion) put('bond_length', `${fmtInt(pf.r_cation.pm + pf.r_anion.pm)} pm`, 'computed', pf.r_cation.pm + pf.r_anion.pm);
            const cc = pf.formula && DATA.compounds && DATA.compounds[pf.formula];
            if (cc && cc.coordination) put('coordination', word(cc.coordination.value), cc.coordination.source, cc.coordination.value);
            if (pf.energy) {
                put('pair_cost', `+${fmtInt(pf.energy.ion_pair_cost)} kJ/mol`, 'computed', pf.energy.ion_pair_cost);
                const c = DATA.compounds && DATA.compounds[pf.formula];
                if (c && c.lattice_enthalpy) put('lattice', `${fmtInt(c.lattice_enthalpy.value)} kJ/mol`, c.lattice_enthalpy.source, c.lattice_enthalpy.value);
            }
        }
        return out;
    }
    // fill {{key}} placeholders; unknown keys stay visible as ⟦key⟧ so a check (and a reader) can see them
    const fill = (text, f, wrap) => String(text).replace(/\{\{(\w+)\}\}/g, (m, k) => (f[k] ? (wrap ? wrap(k, f[k]) : f[k].text) : `⟦${k}⟧`));

    /* ---------------------------------------------------------------- equations: balanced or rejected */
    // a formula as the book prints it (2H₂O, CuSO₄·5H₂O, Fe³⁺, e⁻) → atom counts times its coefficient; charge is left out
    const SUBN = '₀₁₂₃₄₅₆₇₈₉', SUPN0 = '⁰¹²³⁴⁵⁶⁷⁸⁹';
    const asciiFormula = f => String(f).replace(/[₀-₉]/g, c => String(SUBN.indexOf(c)))
        .replace(/([⁰¹²³⁴⁵⁶⁷⁸⁹]*)([⁺⁻])$/, (m, n, sg) => `^${[...n].map(c => SUPN0.indexOf(c)).join('')}${sg === '⁺' ? '+' : '-'}`);
    function countAtoms(formula) {
        const C = chemCore(), sp = C.splitSpecies(asciiFormula(formula)), k = sp.coef ? sp.coef.n / sp.coef.d : 1, a = C.parse(sp.formula);
        return Object.fromEntries(Object.keys(a).filter(el => el !== '+').map(el => [el, a[el] * k]));
    }
    function balanced(eq) {
        const [lhs, rhs] = eq.split(/→|->/).map(side => side.split(/\s\+\s/).map(s => s.trim()).filter(Boolean));
        if (!lhs || !rhs) return { ok: false, why: 'needs an arrow' };
        const sum = side => side.reduce((acc, f) => { Object.entries(countAtoms(f)).forEach(([k, v]) => { acc[k] = (acc[k] || 0) + v; }); return acc; }, {});
        let a, b;
        try { a = sum(lhs); b = sum(rhs); } catch (e) { return { ok: false, why: e.message }; }
        const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
        const bad = [...keys].filter(k => a[k] !== b[k]);
        // charge: superscript charges on ions, e⁻ for an electron, each times its coefficient
        const SUPN = '⁰¹²³⁴⁵⁶⁷⁸⁹';
        const chargeOf = f => {
            const t = f.replace(/\((?:s|l|g|aq)\)/g, '').trim(), co = /^(\d*)/.exec(t)[1], k = co ? +co : 1;
            const m = /([⁰¹²³⁴⁵⁶⁷⁸⁹]*)([⁺⁻])$/.exec(t);
            if (!m) return 0;
            const n = m[1] ? +m[1].split('').map(c => SUPN.indexOf(c)).join('') : 1;
            return k * n * (m[2] === '⁺' ? 1 : -1);
        };
        const qa = lhs.reduce((s, f) => s + chargeOf(f), 0), qb = rhs.reduce((s, f) => s + chargeOf(f), 0);
        if (qa !== qb) bad.push(`charge ${qa} → ${qb}`);
        return { ok: !bad.length, left: a, right: b, why: bad.length ? `unbalanced: ${bad.join(', ')}` : '' };
    }

    /* ================================================================ ORBITAL BOXES (Class 11, Structure of Atom)
       One box per orbital, one arrow per electron (↑ and ↓ = opposite spins). Rows are atoms or ions from the engine
       (so Cr and Cu come out as the data says) or a configuration written out ("3d4 4s2"), filled by Hund's rule.
       Columns line up across rows like the book's Li … Ne table; "inline" puts the atoms side by side (H, He).
       Exchange: every pair of same-spin electrons in one subshell can swap places; the arcs count those pairs. */
    function parseConfig(text) {
        const SUPN = '⁰¹²³⁴⁵⁶⁷⁸⁹';
        const toks = String(text || '').replace(/[⁰-⁹]/g, c => String(SUPN.indexOf(c))).trim().split(/[\s.]+/).filter(Boolean);
        if (!toks.length) throw new Error('empty configuration');
        const o = {};
        toks.forEach(t => {
            const m = /^([1-7])([spdf])(\d{1,2})$/.exec(t);
            if (!m) throw new Error(`"${t}" is not a subshell with a count, like 2p3`);
            const n = +m[1], l = L.indexOf(m[2]), k = +m[3];
            if (l >= n) throw new Error(`there is no ${n}${m[2]} subshell`);
            if (k > CAP[m[2]]) throw new Error(`${n}${m[2]} holds at most ${CAP[m[2]]} electrons`);
            if (o[`${n}${m[2]}`] != null) throw new Error(`${n}${m[2]} is written twice`);
            o[`${n}${m[2]}`] = k;
        });
        return o;
    }
    // a row of the figure: its label, its electrons (n, l, m, s) in filling order, and its subshell counts
    function boxRow(r, i) {
        if (r.element) {
            const guess = r.aufbau === 1 || r.aufbau === true;
            const a = guess ? aufbauAtom(r.element, r.charge || 0, `r${i}`) : makeAtom(r.element, { charge: r.charge || 0, key: `r${i}` }), d = derive(a);
            return { key: speciesCode(r.element, r.charge || 0), label: r.label != null ? r.label : d.species + (guess ? ' (aufbau guess)' : ''), labelColour: chargeColour(d.charge),
                electrons: a.electrons, occ: d.occupancy, config: d.configuration, species: d.species, guess };
        }
        if (r.subshell) {
            const n = +r.subshell[0], l = L.indexOf(r.subshell[1]), k = r.electrons || 0, electrons = [];
            for (let j = 0; j < k; j++) electrons.push(Object.assign({ n, l }, hundSlot(l, j)));
            const occ = k ? { [r.subshell]: k } : {};
            return { key: `row${i + 1}`, label: r.label != null ? r.label : `${r.subshell[1]}${sup(k)}`, labelColour: C.ink, electrons, occ, config: k ? configText(occ) : `${r.subshell}⁰`, species: null };
        }
        const occ = parseConfig(r.config), electrons = [];
        subsSorted(occ).forEach(k => { const n = +k[0], l = L.indexOf(k[1]); for (let j = 0; j < occ[k]; j++) electrons.push(Object.assign({ n, l }, hundSlot(l, j))); });
        return { key: `row${i + 1}`, label: r.label != null ? r.label : '', labelColour: C.ink, electrons, occ, config: configText(occ), species: null };
    }
    // same-spin pairs inside each subshell: the exchanges that steady half-filled and filled subshells
    function exchangeCount(row, only) {             // only: the subshells drawn (core electrons are not shown, so not counted)
        const by = {};
        row.electrons.forEach(e => {
            if (only && !only.includes(subKey(e.n, e.l))) return;
            const k = `${subKey(e.n, e.l)}${e.s > 0 ? '+' : '-'}`; by[k] = (by[k] || 0) + 1;
        });
        const per = {};
        Object.entries(by).forEach(([k, c]) => { const sub = k.slice(0, -1); per[sub] = (per[sub] || 0) + c * (c - 1) / 2; });
        return { per_subshell: per, total: Object.values(per).reduce((a, b) => a + b, 0) };
    }
    // the atom aufbau alone would give: Z − q electrons put in, one by one, in (n + l) order with Hund's rule
    function aufbauAtom(sym, q = 0, key = sym) {
        need();
        const e = BY[sym];
        let a = { sym, Z: e.z, A: massNumber(e), key, electrons: [] };
        for (let i = 0; i < e.z - q; i++) a = addElectron(a, { uid: `${key}.${i}` }).atom;
        return a;
    }
    const pairsOf = (k, orb) => { const up = Math.min(k, orb), dn = Math.max(0, k - orb); return up * (up - 1) / 2 + dn * (dn - 1) / 2; };
    const mlOf = e => e.m - e.l;                          // the engine numbers orbitals 0 … 2l; the book's mₗ is −l … +l
    const half = '½';
    const signed = v => (v > 0 ? `+${v}` : minus(String(v)));
    // [Ne] 3s¹: the largest noble-gas core inside the configuration, then what is outside it
    function shorthand(o) {
        const n = Object.values(o).reduce((a, b) => a + b, 0);
        const core = NOBLE.filter(([z]) => z < n).pop();
        if (!core || !BY[core[1]]) return null;
        const co = occupancy(makeAtom(core[1]));
        if (Object.keys(co).some(k => (o[k] || 0) < co[k])) return null;
        const rest = subsSorted(o).filter(k => o[k] !== co[k]);
        return { core: core[1], valence: rest, text: `[${core[1]}] ${rest.map(k => k + sup(o[k])).join(' ')}`.trim() };
    }
    const ORDER_KEYS = ORDER.map(([n, l]) => subKey(n, l));
    const nPlusL = k => +k[0] + L.indexOf(k[1]);
    /* Why the last electron of element Z sits where it does. The book's building-up: aufbau puts electron Z in the
       next free place in (n + l) order (Hund, Pauli); when the real atom differs from that (Cr, Cu …) it says how. */
    function explainLast(Z) {
        const cur = makeAtom(BY[Z].symbol), oc = occupancy(cur);
        const guess = occupancy(aufbauAtom(BY[Z].symbol)), gp = Z > 1 ? occupancy(aufbauAtom(BY[Z - 1].symbol)) : {};
        const keys = [...new Set([...Object.keys(oc), ...Object.keys(guess)])];
        const same = keys.every(k => (oc[k] || 0) === (guess[k] || 0));
        const up = Object.keys(guess).filter(k => (guess[k] || 0) > (gp[k] || 0));
        if (same && up.length === 1) {
            const X = up[0], l = L.indexOf(X[1]), orb = 2 * l + 1, k = oc[X];
            const slot = hundSlot(l, k - 1), e = cur.electrons.find(x => subKey(x.n, x.l) === X && x.m === slot.m && x.s === slot.s);
            let why, rule;
            if (k === 1) {
                const i = ORDER_KEYS.indexOf(X), before = i > 0 ? ORDER_KEYS[i - 1] : null, after = ORDER_KEYS[i + 1];
                rule = 'aufbau';
                why = !before ? `Electron 1 goes into 1s, the orbital of lowest energy.`
                    : `${before} is full, so electron ${Z} starts ${X}, the next subshell up: n + l = ${nPlusL(X)}`
                      + (after ? (nPlusL(after) === nPlusL(X) ? ` (${after} has n + l = ${nPlusL(after)} too, but a larger n, so it comes later).` : ` (${after} comes later: n + l = ${nPlusL(after)}).`) : '.');
            } else if (k <= orb) {
                rule = 'hund';
                why = `Hund's rule: ${X} still has an empty orbital, so electron ${Z} goes in alone, with the same spin as the others.`;
            } else {
                rule = 'pauli';
                why = orb === 1 ? `The ${X} orbital has room for one more: electron ${Z} pairs up with the opposite spin (Pauli).`
                    : `Every ${X} orbital already has one electron, so electron ${Z} must pair up: same orbital, opposite spin (Pauli).`;
            }
            if (k === 2 * orb) why += ` ${X} is now full.`;
            else if (k === orb && orb > 1) why += ` ${X} is now half-filled.`;
            return { rule, subshell: X, electron: e, text: why };
        }
        // an exception: the real atom is not what aufbau gives (Cr, Cu, Nb, Pd …)
        const diff = keys.filter(k => (guess[k] || 0) !== (oc[k] || 0)).sort(byNL);
        const gText = diff.map(k => k + sup(guess[k] || 0)).join(' '), rText = diff.map(k => k + sup(oc[k] || 0)).join(' ');
        const gain = diff.filter(k => (oc[k] || 0) > (guess[k] || 0)), lose = diff.filter(k => (oc[k] || 0) < (guess[k] || 0));
        const to = gain[0], orbTo = to ? 2 * L.indexOf(to[1]) + 1 : 0;
        const xG = diff.reduce((s, k) => s + pairsOf(guess[k] || 0, 2 * L.indexOf(k[1]) + 1), 0), xR = diff.reduce((s, k) => s + pairsOf(oc[k] || 0, 2 * L.indexOf(k[1]) + 1), 0);
        const shape = to && oc[to] === 2 * orbTo ? 'completely filled' : to && oc[to] === orbTo ? 'half-filled' : null;
        const moved = gain.reduce((s, k) => s + (oc[k] || 0) - (guess[k] || 0), 0);
        const lTo = to ? L.indexOf(to[1]) : 0, slot = to ? hundSlot(lTo, oc[to] - 1) : null;
        const eMoved = to ? cur.electrons.find(x => subKey(x.n, x.l) === to && x.m === slot.m && x.s === slot.s) : null;
        const text = `Aufbau alone gives ${gText}, but the real ${BY[Z].symbol} is ${rText}: ${lose.join(', ')} gives up ${moved > 1 ? `${moved} electrons` : 'an electron'} to ${gain.join(', ')}`
            + (shape ? `, so ${to} is ${shape}. Same-spin exchanges go from ${xG} to ${xR}: extra stability.` : `. ${diff.join(' and ')} are so close in energy that the real atom differs (marked * in Table 2.6).`);
        return { rule: 'exception', subshell: to || null, electron: eMoved || null, text, guess: gText, real: rText, exchanges: { guess: xG, real: xR } };
    }
    /* Orbital states for the puzzle: one token per orbital, "" empty, "u" ↑, "d" ↓, "ud" ↑↓, "uu" ↑↑ (breaks Pauli). */
    const STATES = ['', 'u', 'ud', 'd', 'uu'];
    function placeOf(p) {
        const out = {};
        Object.entries(p.place || {}).forEach(([k, v]) => { out[k] = (Array.isArray(v) ? v : [v]).map(s => String(s || '')); });
        return out;
    }
    function checkPlace(place, target) {
        const occ = {}, pauli = [], hund = [], aufbau = [];
        let count = 0;
        Object.entries(place).forEach(([k, orbs]) => {
            orbs.forEach((s, m) => { count += s.length; if (s === 'uu' || s === 'dd') pauli.push(`${k}:${m}`); });
            const c = orbs.reduce((a, s) => a + s.length, 0);
            if (c) occ[k] = c;
            const singles = orbs.filter(s => s.length === 1), empty = orbs.filter(s => !s).length, pairs = orbs.filter(s => s.length === 2).length;
            if (pairs && empty) hund.push({ subshell: k, why: `${k}: a pair while an orbital is still empty` });
            else if (singles.length > 1 && new Set(singles).size > 1) hund.push({ subshell: k, why: `${k}: single electrons with opposite spins (they should be parallel)` });
        });
        Object.keys(occ).forEach(k => {
            const lower = ORDER_KEYS.slice(0, ORDER_KEYS.indexOf(k)).find(j => (occ[j] || 0) < CAP[j[1]]);
            if (lower) aufbau.push({ subshell: k, lower, why: `${k} is used while ${lower} has room` });
        });
        const el = count >= 1 && count <= 118 ? BY[count] : null;
        let ground = false;
        if (el && !pauli.length && !hund.length) {
            const want = occupancy(makeAtom(el.symbol));
            ground = Object.keys(want).length === Object.keys(occ).length && Object.keys(want).every(k => want[k] === occ[k]);
        }
        const t = target ? BY[target] : null;
        return { count, occupancy: occ, element: el ? el.symbol : null, pauli, hund, aufbau, ground,
            target: t ? t.symbol : null, target_electrons: t ? t.z : null, done: !!t && ground && el && el.symbol === t.symbol };
    }
    /* The energy ladder: subshells stacked in (n + l) order from the bottom, s, p, d in their own columns, so the
       eye sees electrons filling from the lowest step up. orbs: {subshell: [token per orbital]} as in the puzzle. */
    function drawLadder(id, levels, orbs, o = {}) {
        const bw = 40, bh = 30, rowH = 44, colX = [96, 196, 376, 600], top = o.top || 0, N = levels.length;
        const red = 'var(--red, #C0392B)', amberSoft = 'var(--amber-soft, rgba(183,121,31,.13))';
        const yOf = i => top + (N - 1 - i) * rowH;
        let s = '';
        // the energy arrow
        s += line(40, yOf(0) + bh, 40, yOf(N - 1) - 12, C.pencil, 1.6) + `<path d="M34,${yOf(N - 1) - 6} L40,${yOf(N - 1) - 18} L46,${yOf(N - 1) - 6}" style="fill:${C.pencil}"/>`;
        s += `<text transform="translate(28 ${num((yOf(0) + yOf(N - 1)) / 2 + bh / 2, 1)}) rotate(-90)" font-size="15" text-anchor="middle" style="fill:${C.pencil}">energy</text>`;
        levels.forEach((k, i) => {
            const l = L.indexOf(k[1]), orb = 2 * l + 1, x0 = colX[l], y = yOf(i), st = orbs[k] || [];
            const bad = (o.badSub || {})[k], val = (o.valence || []).includes(k);
            let g = '';
            for (let m = 0; m < orb; m++) {
                const tok = st[m] || '', key = `${k}:${m}`, isBad = (o.badBox || []).includes(key);
                const act = o.acts ? ` data-act="cycle:${k}:${m}" tabindex="0" role="button" aria-label="${k} orbital ${m + 1}: ${tok ? tok.split('').map(c => (c === 'u' ? 'up' : 'down')).join(' and ') : 'empty'}" style="cursor:pointer"` : '';
                g += `<g${act}><rect x="${x0 + m * bw}" y="${y}" width="${bw}" height="${bh}" style="fill:${val ? amberSoft : C.paper};stroke:${isBad ? red : C.ink}" stroke-width="${isBad ? 2.6 : 1.4}"/>`;
                tok.split('').forEach((c, j) => {
                    const hasGhost = o.ghost && o.ghost.key === key;
                    const off = tok.length === 2 ? (j ? 6 : -6) : hasGhost ? -6 : 0, cx = x0 + m * bw + bw / 2 + off;
                    const isNew = o.newest && o.newest.key === key && o.newest.s === (c === 'u' ? 1 : -1);
                    if (isNew) g += circle(cx, y + bh / 2, 12, 'none', C.val, 2);
                    g += arrowGlyph(cx, y + bh / 2 + (isNew && o.drop ? o.drop : 0), c === 'u', ORB[l], `${id}:${k}`);
                });
                if (o.ghost && o.ghost.key === key) {
                    const cx = x0 + m * bw + bw / 2 + (tok.length ? 6 : 0), up = o.ghost.s > 0, d = up ? -1 : 1;
                    g += `<g style="opacity:.45"><line x1="${cx}" y1="${y + bh / 2 - d * 10}" x2="${cx}" y2="${y + bh / 2 + d * 10}" style="stroke:${ORB[l]}" stroke-width="2" stroke-dasharray="3 2"/>`
                        + `<path d="M${cx - 4},${y + bh / 2 + d * 5} L${cx},${y + bh / 2 + d * 10} L${cx + 4},${y + bh / 2 + d * 5}" style="fill:none;stroke:${ORB[l]}" stroke-width="2"/></g>`;
                }
                g += '</g>';
            }
            if (bad) g += `<rect x="${x0 - 5}" y="${y - 5}" width="${orb * bw + 10}" height="${bh + 10}" rx="6" style="fill:none;stroke:${red}" stroke-width="2" stroke-dasharray="6 4"/>`;
            g += subLabel(x0 - 24, y + bh / 2 + 7, k, { size: 17, color: ORB[l] });
            if (o.nl) g += tx(x0 + orb * bw + 10, y + bh / 2 + 5, `n + l = ${nPlusL(k)}`, { size: 12, color: C.pencil });
            s += `<g data-figpart="${id}:${k}">${g}</g>`;
        });
        return { svg: s, height: N * rowH, width: Math.max(...levels.map(k => colX[L.indexOf(k[1])] + (2 * L.indexOf(k[1]) + 1) * bw)) + (o.nl ? 80 : 20) };
    }
    // engine electrons → orbital tokens ("u", "ud" …), and where each electron sits
    function tokensOf(electrons) {
        const t = {};
        electrons.slice().sort((a, b) => b.s - a.s).forEach(e => {
            const k = subKey(e.n, e.l);
            t[k] = t[k] || Array.from({ length: 2 * e.l + 1 }, () => '');
            t[k][e.m] += e.s > 0 ? 'u' : 'd';
        });
        return t;
    }
    // the steps to show: every subshell up to the highest one used (and one more for the next electron)
    function ladderLevels(occ, extra = 1, atLeast = '2p') {
        const used = Object.keys(occ).map(k => ORDER_KEYS.indexOf(k));
        const hi = Math.max(ORDER_KEYS.indexOf(atLeast), ...used) + extra;
        return ORDER_KEYS.slice(0, Math.min(hi, ORDER_KEYS.length - 1) + 1).filter(k => L.indexOf(k[1]) < 3);
    }
    // wrap a sentence into lines of about `w` characters
    function wrap(text, w) {
        const out = [];
        let cur = '';
        String(text).split(' ').forEach(word => { if ((cur + ' ' + word).trim().length > w && cur) { out.push(cur); cur = word; } else cur = (cur + ' ' + word).trim(); });
        if (cur) out.push(cur);
        return out;
    }
    const BUILD_STEP = 0.7;                              // seconds per electron when the builder plays from H
    const RULE = { aufbau: ['Aufbau', 'var(--fig-v, #2B59C3)'], hund: ['Hund\'s rule', 'var(--orb-p, #E69F00)'], pauli: ['Pauli', 'var(--orb-s, #0E9AA7)'],
        exception: ['Exception', 'var(--red, #C0392B)'] };
    /* Builder: the atom with Z electrons on the energy ladder. Played, it builds up from H (each step is the next
       element, so Cr and Cu visibly rearrange); the newest electron is ringed and the next one's place is dashed. */
    function renderBuilder(p, id, label) {
        const Zmax = p.electrons, t = p.at;
        const Z = t == null ? Zmax : clamp(Math.floor(t / BUILD_STEP) + 1, 1, Zmax);
        const u = t == null ? 1 : clamp((t - (Z - 1) * BUILD_STEP) / (BUILD_STEP * 0.7), 0, 1);
        const e = BY[Z], a = makeAtom(e.symbol), d = derive(a), ex = explainLast(Z), sh = shorthand(d.occupancy);
        const ns = p.next !== false && Z < 54 ? nextSlot(a) : null;    // where aufbau puts one more electron in this atom
        const nx = ns ? { subshell: subKey(ns.n, ns.l), electron: ns } : null;
        const lines = wrap(ex.text.replace(/^Hund's rule: /, ''), 66), headH = 92 + lines.length * 21;
        const lad = drawLadder(id, ladderLevels(nx ? Object.assign({ [nx.subshell]: 1 }, d.occupancy) : d.occupancy, nx ? 0 : 1), tokensOf(a.electrons), {
            top: headH + 14, nl: true, valence: sh ? sh.valence : Object.keys(d.occupancy),
            newest: ex.electron ? { key: `${ex.subshell}:${ex.electron.m}`, s: ex.electron.s } : null, drop: -(1 - ease(u)) * 26,
            ghost: nx && nx.electron ? { key: `${nx.subshell}:${nx.electron.m}`, s: nx.electron.s } : null });
        const W = Math.max(600, lad.width), [rule, rc] = RULE[ex.rule];
        let s = tx(16, 40, e.symbol, { size: 38, weight: 700 }) + tx(16 + e.symbol.length * 24 + 10, 40, `${V(e, 'name')}: ${Z} electron${Z > 1 ? 's' : ''}`, { size: 19 });
        s += tx(16, 66, sh ? `${d.configuration}   =   ${sh.text}` : d.configuration, { size: 17, color: C.pencil });
        s += `<rect x="16" y="${78}" width="${rule.length * 9 + 18}" height="22" rx="11" style="fill:${rc};opacity:.16"/>` + tx(25, 94, rule, { size: 14, weight: 700, color: rc });
        lines.forEach((ln, i) => { s += tx(16 + (i ? 0 : rule.length * 9 + 26), 94 + i * 21, ln, { size: 15 }); });
        s += lad.svg;
        const yL = headH + 14 + lad.height + 18;
        s += circle(22, yL - 5, 8, 'none', C.val, 2) + tx(36, yL, `electron ${Z}`, { size: 13, color: C.pencil });
        if (nx && nx.electron) s += line(130, yL - 13, 130, yL + 3, C.pencil, 2, '3 2') + tx(140, yL, `electron ${Z + 1} by aufbau`, { size: 13, color: C.pencil });
        if (sh) s += `<rect x="330" y="${yL - 14}" width="16" height="14" style="fill:var(--amber-soft, rgba(183,121,31,.13));stroke:${C.ink}" stroke-width="1"/>` + tx(352, yL, `valence (outside the [${sh.core}] core)`, { size: 13, color: C.pencil });
        return svgWrap(id, W, yL + 12, s, label || `${e.symbol} built up on the energy ladder: ${d.configuration}`);
    }
    /* Puzzle: the student taps boxes; each mistake is marked where it is and named. */
    function renderPuzzle(p, id, label) {
        const place = placeOf(p), c = checkPlace(place, p.target), marks = p.check !== false;
        const tgt = c.target ? occupancy(makeAtom(c.target)) : {};
        const levels = ladderLevels(Object.assign({}, tgt, c.occupancy), c.target ? 0 : 1);
        const badSub = {};
        if (marks) { c.hund.forEach(h => { badSub[h.subshell] = 1; }); if (!c.ground) c.aufbau.forEach(a => { badSub[a.subshell] = 1; }); }
        const msgs = [];
        if (marks) {
            msgs.push(c.pauli.length ? ['✗', `Pauli: two electrons with the same spin in one ${c.pauli[0].split(':')[0]} orbital`, 'bad'] : ['✓', 'Pauli: at most two electrons per orbital, opposite spins', 'good']);
            msgs.push(c.hund.length ? ['✗', `Hund: ${c.hund[0].why}`, 'bad'] : ['✓', 'Hund: no pairing while an orbital of the subshell is empty', 'good']);
            msgs.push(c.aufbau.length && !c.ground ? ['✗', `Aufbau: ${c.aufbau[0].why} (fill lower energy first)`, 'bad']
                : c.aufbau.length ? ['✓', `Aufbau: ${c.element} is an exception (${c.aufbau[0].subshell} before ${c.aufbau[0].lower} is full)`, 'good'] : ['✓', 'Aufbau: lower steps filled first', 'good']);
        }
        const goal = c.target ? `Build ${c.target} (${V(BY[c.target], 'name')}): ${c.target_electrons} electrons` : 'Place electrons in the boxes';
        const status = !marks ? '' : c.done ? `✓ This is the ground state of ${c.target}.`
            : c.target && c.count < c.target_electrons ? `${c.count} of ${c.target_electrons} electrons placed`
            : c.target && c.count > c.target_electrons ? `${c.count} electrons: ${c.count - c.target_electrons} too many for ${c.target}`
            : c.ground ? `✓ The ground state of ${c.element}.` : c.count ? `${c.count} electrons, not yet the ground state` : '';
        const headH = 64 + (marks ? 3 * 22 + 18 : 0);
        const lad = drawLadder(id, levels, place, { top: headH + 12, acts: true, badBox: marks ? c.pauli : [], badSub });
        const W = Math.max(600, lad.width);
        let s = tx(16, 30, goal, { size: 20, weight: 700 }) + tx(16, 54, 'tap a box: empty → ↑ → ↑↓ → ↓ → ↑↑ → empty', { size: 14, color: C.pencil });
        msgs.forEach(([mk, m, tone], i) => { const col = tone === 'good' ? C.green : 'var(--red, #C0392B)'; s += tx(16, 82 + i * 22, mk, { size: 17, weight: 700, color: col }) + tx(36, 82 + i * 22, m, { size: 15, color: tone === 'good' ? C.ink : col }); });
        s += lad.svg;
        const yS = headH + 12 + lad.height + 22;
        if (status) s += tx(16, yS, status, { size: 18, weight: 700, color: c.done || (c.ground && !c.target) ? C.green : C.ink });
        return svgWrap(id, W, yS + 14, s, label || goal);
    }
    // exchanges against electrons in one subshell: the bars climb by 0, 1, 2 … and the first paired electron adds none
    function exchangeChart(k, sub, x0, y0, W) {
        const l = L.indexOf(sub[1]), orb = 2 * l + 1, cap = 2 * orb, max = pairsOf(cap, orb), red = 'var(--red, #C0392B)';
        const bw = Math.min(40, (W - 60) / cap - 6), h = 120, base = y0 + h + 24;
        let s = tx(x0, y0 - 8, `same-spin exchanges in ${sub} against the number of electrons`, { size: 14, color: C.pencil });
        s += line(x0 + 30, base, x0 + 30 + cap * (bw + 6) + 6, base, C.pencil, 1.2);
        for (let j = 1; j <= cap; j++) {
            const v = pairsOf(j, orb), g = v - pairsOf(j - 1, orb), x = x0 + 36 + (j - 1) * (bw + 6), bh = max ? v / max * h : 0;
            const cur = j === k, mark = j === orb || j === cap;
            s += `<rect x="${num(x, 1)}" y="${num(base - bh, 1)}" width="${num(bw, 1)}" height="${num(bh, 1)}" style="fill:${cur ? C.val : j <= k ? 'var(--orb-d, #7E57C2)' : C.soft};opacity:${j <= k ? 0.85 : 1};stroke:${mark ? C.ink : 'none'}" stroke-width="${mark ? 1.4 : 0}"/>`;
            s += tx(x + bw / 2, base - bh - 6, String(v), { size: 13, anchor: 'middle', color: cur ? C.ink : C.pencil, weight: cur ? 700 : 400 });
            s += tx(x + bw / 2, base + 17, String(j), { size: 13, anchor: 'middle', color: C.ink });
            s += tx(x + bw / 2, base + 34, `+${g}`, { size: 12, anchor: 'middle', color: g === 0 && j > 1 ? red : C.pencil, weight: g === 0 && j > 1 ? 700 : 400 });
        }
        s += tx(x0, base + 17, 'e⁻', { size: 13, color: C.pencil }) + tx(x0, base + 34, 'adds', { size: 12, color: C.pencil });
        const xh = x0 + 36 + (orb - 1) * (bw + 6) + bw / 2, xf = x0 + 36 + (cap - 1) * (bw + 6) + bw / 2;
        s += tx(xh, base + 52, 'half-filled', { size: 12, anchor: 'middle', color: C.ink }) + tx(xf, base + 52, 'filled', { size: 12, anchor: 'middle', color: C.ink });
        const why = !k ? `Move the slider to add electrons to ${sub}.`
            : k === 1 ? `One electron: nothing to exchange with.`
            : k <= orb ? `Electron ${k} enters an empty orbital with the same spin, so it can swap with all ${k - 1} before it: +${k - 1}.`
            : k === orb + 1 ? `Electron ${k} must pair (opposite spin), and an electron swaps only with same-spin ones: +0. That is why ${sub}${sup(orb)} is so stable.`
            : `Electron ${k} has the opposite spin; it swaps only with the ${k - orb - 1} other opposite-spin electron${k - orb - 1 > 1 ? 's' : ''}: +${k - orb - 1}.`;
        wrap(why, 70).forEach((ln, i) => { s += tx(x0, base + 80 + i * 20, ln, { size: 15 }); });
        return { svg: s, height: h + 24 + 80 + wrap(why, 70).length * 20 };
    }
    function boxPlan(p) {
        if (p.blank) return { blank: p.blank };
        const rows = p.rows.map(boxRow);
        let cols = p.subshells && p.subshells.length ? p.subshells.slice()
            : [...new Set(rows.flatMap(r => Object.keys(r.occ)))].sort(byNL);
        return { rows, cols };
    }
    const BOX_STEP = 0.55;                               // seconds per electron when the figure plays
    const subLabel = (x, y, k, o = {}) => `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${o.size || 18}" text-anchor="middle" style="fill:${o.color || C.ink}">${esc(k.slice(0, -1))}<tspan font-style="italic">${esc(k.slice(-1))}</tspan></text>`;
    function exchangeArc(id, x1, x2, yTop, rise, col) {
        const h = rise, d = `M${num(x1, 1)},${num(yTop, 1)} C${num(x1 + (x2 - x1) * 0.15, 1)},${num(yTop - h, 1)} ${num(x2 - (x2 - x1) * 0.15, 1)},${num(yTop - h, 1)} ${num(x2, 1)},${num(yTop, 1)}`;
        return `<path d="${d}" style="fill:none;stroke:${col}" stroke-width="1.7" marker-start="url(#${id}-xh)" marker-end="url(#${id}-xh)"/>`;
    }

    F.register('orbital_boxes', {
        title: 'Orbital boxes (orbital diagram): one box per orbital, ↑↓ for electrons, with exchange arcs',
        use_when: 'Orbital diagrams of atoms and ions (Hund\'s rule, Pauli principle, aufbau) in a table with the '
            + 'subshells lined up (Li … Ne), atoms side by side (H, He), the empty s, p, d boxes, any written '
            + 'configuration ("3d4 4s2"), and exchange energy: arcs between same-spin electrons (d⁵ has 10 exchanges, '
            + 'why Cr is 3d⁵4s¹). Play adds the electrons one at a time. For understanding: "electrons" builds any '
            + 'atom on an energy ladder and says why the last electron went where it did (aufbau, Hund, Pauli, '
            + 'exceptions); "place" is a puzzle (tap boxes; it marks Pauli, Hund and aufbau mistakes, or shows a '
            + 'wrong diagram for a question); a {subshell, electrons} row with chart shows exchanges against electrons.',
        subjects: ['Chemistry'],
        params: {
            rows: { type: 'array', desc: '1–12 rows, each {element: "C", charge?: 0, aufbau?: 0|1, label?} (the real configuration from the data, ions by the engine; aufbau: 1 = what the (n + l) order alone would give, a slider between them) or {config: "3d5", label?} or {subshell: "3d", electrons: 5} (a slider; filled by Hund\'s rule)' },
            electrons: { type: 'number', min: 1, max: 54, desc: 'builder: the neutral atom with this many electrons on an energy ladder (a slider), with why its last electron went there and its four quantum numbers' },
            place: { type: 'object', desc: 'puzzle: {subshell: [one token per orbital]}, tokens "" (empty), "u" ↑, "d" ↓, "ud" ↑↓, "uu" ↑↑; tapping a box cycles it. Marks Pauli, Hund and aufbau mistakes' },
            target: { type: 'string', desc: 'puzzle: the element to build, e.g. "N"' },
            check: { type: 'boolean', desc: 'puzzle: false hides the rule marks (a question: "which rule is broken?")' },
            next: { type: 'boolean', desc: 'builder: false hides where the next electron would go (default shown)' },
            chart: { type: 'boolean', desc: 'with one {subshell, electrons} row: a bar chart of same-spin exchanges against the number of electrons' },
            blank: { type: 'array', items: { enum: ['s', 'p', 'd', 'f'] }, desc: 'instead of rows: empty box groups, e.g. ["s","p","d"] (how s, p, d subshells are drawn)' },
            subshells: { type: 'array', desc: 'columns, e.g. ["1s","2s","2p"]; default every subshell any row uses. A row without electrons there gets empty boxes' },
            layout: { type: 'string', enum: ['table', 'inline'], desc: '"table": rows under each other, subshell names once at the bottom (default); "inline": rows side by side, each with its own names' },
            exchange: { type: 'string', enum: ['none', 'all', 'stacked'], desc: '"all": arcs for every same-spin pair in each row, with the count; "stacked": one row with one subshell drawn once per electron, its arcs to the electrons after it (NCERT Fig 2.18)' },
            show_config: { type: 'boolean', desc: 'write each row\'s configuration at its right (default false)' },
            values: { type: 'boolean', desc: 'false hides the exchange counts (for a question)' },
            at: { type: 'number', min: 0, desc: 'time when played, s: electrons arrive one by one (set by Play)' }
        },
        parts: '<row species or row1…> for each row, <subshell> (1s, 2p …) for every box group of that subshell, exchange (arcs)',
        example: { rows: [{ element: 'Li' }, { element: 'Be' }, { element: 'B' }, { element: 'C' }, { element: 'N' }, { element: 'O' }, { element: 'F' }, { element: 'Ne' }], subshells: ['1s', '2s', '2p'] },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            if ([p.rows, p.blank, p.electrons, p.place].filter(v => v != null).length !== 1) return ['give one of rows, blank, electrons or place'];
            if (p.blank) return p.blank.length && p.blank.length <= 4 ? [] : ['blank needs 1–4 of s, p, d, f'];
            if (p.electrons != null) return Number.isInteger(p.electrons) ? [] : ['electrons must be a whole number'];
            if (p.place) {
                if (typeof p.place !== 'object' || Array.isArray(p.place)) return ['place must be {subshell: [tokens]}'];
                Object.entries(p.place).forEach(([k, v]) => {
                    const i = ORDER_KEYS.indexOf(k);
                    if (i < 0 || i > ORDER_KEYS.indexOf('5p') || k[1] === 'f') return errs.push(`place: "${k}" is not a subshell from 1s to 5p`);
                    const toks = Array.isArray(v) ? v : [v];
                    if (toks.length !== 2 * L.indexOf(k[1]) + 1) errs.push(`place: ${k} has ${2 * L.indexOf(k[1]) + 1} orbitals`);
                    toks.forEach(t => { if (![...STATES, 'dd'].includes(String(t || ''))) errs.push(`place: "${t}" is not one of "", u, d, ud, uu`); });
                });
                if (p.target != null && (!BY[p.target] || BY[p.target].z > 54)) errs.push(`target "${p.target}" must be an element up to Xe`);
                return errs;
            }
            if (!p.rows.length || p.rows.length > 12) return ['rows needs 1–12 rows'];
            p.rows.forEach((r, i) => {
                if (!r || typeof r !== 'object') return errs.push(`row ${i + 1} must be {element}, {config} or {subshell, electrons}`);
                if ([r.element, r.config, r.subshell].filter(Boolean).length !== 1) return errs.push(`row ${i + 1}: give element, config or subshell`);
                if (r.subshell) {
                    if (!/^[1-7][spdf]$/.test(r.subshell) || L.indexOf(r.subshell[1]) >= +r.subshell[0]) return errs.push(`row ${i + 1}: "${r.subshell}" is not a subshell`);
                    if (!Number.isInteger(r.electrons) || r.electrons < 0 || r.electrons > CAP[r.subshell[1]]) errs.push(`row ${i + 1}: ${r.subshell} holds 0 to ${CAP[r.subshell[1]]} electrons`);
                    return;
                }
                if (r.aufbau != null && ![0, 1, true, false].includes(r.aufbau)) errs.push(`row ${i + 1}: aufbau is 0 (real) or 1 (aufbau guess)`);
                if (r.element) {
                    const e = BY[r.element];
                    if (!e) return errs.push(`row ${i + 1}: unknown element "${r.element}"`);
                    const q = r.charge || 0;
                    if (!Number.isInteger(q) || q < -4 || q >= e.z || q > 8) errs.push(`row ${i + 1}: charge must be a whole number from −4 to ${Math.min(8, e.z - 1)}`);
                    if (e.z - q > 36 && !(p.subshells && p.subshells.length)) errs.push(`row ${i + 1}: more than 36 electrons, give the subshells to show`);
                } else { try { parseConfig(r.config); } catch (e) { errs.push(`row ${i + 1}: ${e.message}`); } }
            });
            (p.subshells || []).forEach(k => { if (!/^[1-7][spdf]$/.test(k) || L.indexOf(k[1]) >= +k[0]) errs.push(`"${k}" is not a subshell`); });
            if (errs.length) return errs;
            const pl = boxPlan(p);
            if (pl.cols.length > 8) errs.push('at most 8 subshell columns: give subshells');
            if (p.chart && (pl.rows.length !== 1 || !p.rows[0].subshell)) errs.push('chart needs one {subshell, electrons} row');
            if (p.exchange === 'stacked') {
                if (pl.rows.length !== 1 || pl.cols.length !== 1) errs.push('exchange "stacked" needs one row and one subshell');
                else if (exchangeCount(pl.rows[0]).total < 1) errs.push('exchange "stacked" needs at least two same-spin electrons');
            }
            return errs;
        },
        animate: { param: 'at', end: p => {
            try {
                if (p.electrons != null) return p.electrons * BUILD_STEP + 0.8;
                if (p.place) return 0;
                const pl = boxPlan(p); return pl.blank ? 0 : Math.max(1, ...pl.rows.map(r => r.electrons.length)) * BOX_STEP + 0.6;
            } catch (e) { return 0; }
        }, label: 't' },
        controls(p) {
            if (p.electrons != null) return [{ param: 'electrons', label: 'electrons (= atomic number Z)', min: 1, max: 54, step: 1 }];
            return (p.rows || []).flatMap((r, i) => r && r.subshell ? [{ param: `rows.${i}.electrons`, label: `electrons in ${r.subshell}`, min: 0, max: CAP[r.subshell[1]], step: 1 }]
                : r && r.element && typeof r.aufbau === 'number' ? [{ param: `rows.${i}.aufbau`, label: r.element, min: 0, max: 1, step: 1, names: ['real atom', 'aufbau guess'] }] : []);
        },
        // puzzle: a tap on a box moves it to its next state: empty → ↑ → ↑↓ → ↓ → ↑↑ → empty
        act(p, action) {
            const m = /^cycle:([1-7][spd]):(\d)$/.exec(action || '');
            if (!m || !p.place) return null;
            const k = m[1], i = +m[2], orb = 2 * L.indexOf(k[1]) + 1;
            const place = placeOf(p), cur = (place[k] || Array.from({ length: orb }, () => ''));
            const next = cur.slice();
            next[i] = STATES[(STATES.indexOf(cur[i] || '') + 1) % STATES.length];
            place[k] = next;
            return Object.assign({}, p, { place });
        },
        compute(p) {
            if (p.electrons != null) {
                const Z = p.electrons, a = makeAtom(BY[Z].symbol), d = derive(a), ex = explainLast(Z), sh = shorthand(d.occupancy);
                return { element: BY[Z].symbol, name: V(BY[Z], 'name'), Z, configuration: d.configuration, shorthand: sh ? sh.text : d.configuration,
                    core: sh ? sh.core : null, unpaired: d.unpaired, rule: ex.rule, why: ex.text,
                    last_electron: ex.electron ? { subshell: ex.subshell, n: ex.electron.n, l: ex.electron.l, ml: mlOf(ex.electron), ms: ex.electron.s > 0 ? '+1/2' : '-1/2' } : null,
                    exception: ex.rule === 'exception' ? { aufbau_guess: ex.guess, real: ex.real, exchanges: ex.exchanges } : null };
            }
            if (p.place) {
                const c = checkPlace(placeOf(p), p.target);
                return Object.assign(c, { pauli_ok: !c.pauli.length, hund_ok: !c.hund.length, aufbau_ok: !c.aufbau.length || c.ground });
            }
            const pl = boxPlan(p);
            if (pl.blank) return { groups: pl.blank.map(k => ({ subshell: k, orbitals: CAP[k] / 2, holds: CAP[k] })) };
            return {
                columns: pl.cols,
                rows: pl.rows.map(r => {
                    const orb = {};
                    r.electrons.forEach(e => { const k = `${e.n}.${e.l}.${e.m}`; orb[k] = (orb[k] || 0) + 1; });
                    const x = exchangeCount(r, pl.cols);
                    return { row: r.label || r.key, configuration: r.config, electrons: r.electrons.length,
                        unpaired: Object.values(orb).filter(v => v === 1).length, exchange_pairs: x.total, exchange_by_subshell: x.per_subshell,
                        exchange_pairs_all_subshells: exchangeCount(r).total };
                })
            };
        },
        readout(p) {
            const c = this.compute(p);
            if (p.electrons != null) {
                const rows = [['atom', `${c.element} (${c.name}), Z = ${c.Z}`], ['configuration', c.configuration]];
                if (c.core) rows.push(['with a noble-gas core', c.shorthand]);
                if (c.last_electron) rows.push([c.exception ? 'the electron that moved' : `electron ${c.Z}`, `${c.last_electron.subshell}: n = ${c.last_electron.n}, l = ${c.last_electron.l}, mₗ = ${signed(c.last_electron.ml)}, mₛ = ${c.last_electron.ms.replace('1/2', half).replace('-', '−')}`]);
                if (c.exception) rows.push(['exception', `aufbau guess ${c.exception.aufbau_guess}, real ${c.exception.real}`, 'good']);
                rows.push(['unpaired electrons', String(c.unpaired)]);
                return rows;
            }
            if (p.place) {
                const rows = [['electrons placed', `${c.count}${c.element ? ` (as many as ${c.element})` : ''}`]];
                rows.push(['Pauli', c.pauli_ok ? 'kept' : 'broken', c.pauli_ok ? 'good' : 'bad']);
                rows.push(['Hund', c.hund_ok ? 'kept' : 'broken', c.hund_ok ? 'good' : 'bad']);
                rows.push(['aufbau', c.aufbau_ok ? 'kept' : 'not the lowest energy', c.aufbau_ok ? 'good' : 'bad']);
                if (c.ground) rows.push(['ground state', c.element, 'good']);
                return rows;
            }
            if (c.groups) return c.groups.map(g => [`${g.subshell} subshell`, `${g.orbitals} orbital${g.orbitals > 1 ? 's' : ''}, ${g.holds} electrons`]);
            return c.rows.map(r => [r.row, `${r.configuration}; ${r.unpaired} unpaired${p.exchange && p.exchange !== 'none' ? `; ${r.exchange_pairs} exchanges` : ''}`]);
        },
        render(p, id, label) {
            if (p.electrons != null) return renderBuilder(p, id, label);
            if (p.place) return renderPuzzle(p, id, label);
            const pl = boxPlan(p);
            const bw = 58, bh = 30, gap = 26, red = 'var(--red, #C0392B)';
            const arcDefs = `<defs><marker id="${id}-xh" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" style="fill:${red}"/></marker></defs>`;
            const boxGroup = (x, y, l, part, fill = C.paper) => {
                let s = '';
                for (let m = 0; m <= 2 * l; m++) s += `<rect x="${x + m * bw}" y="${y}" width="${bw}" height="${bh}" style="fill:${fill};stroke:${C.ink}" stroke-width="1.4"/>`;
                return part ? `<g data-figpart="${id}:${part}">${s}</g>` : s;
            };
            if (pl.blank) {
                // the book: s, p and d groups on one line, the letter under each
                let x = 20, s = '';
                pl.blank.forEach(k => {
                    const l = L.indexOf(k), w = (2 * l + 1) * bw;
                    s += `<g data-figpart="${id}:${k}">${boxGroup(x, 20, l)}${subLabel(x + w / 2, 20 + bh + 26, ` ${k}`, { size: 20 })}</g>`;
                    x += w + 70;
                });
                return svgWrap(id, x - 70 + 20, 20 + bh + 40, s, label || `empty orbital boxes: ${pl.blank.join(', ')}`);
            }
            const t = p.at, showAll = t == null;
            // electron i of a row: hidden before i × step, dropping in during its step, then still
            const state = i => {
                if (showAll) return { show: true, dy: 0, op: 1 };
                const t0 = i * BOX_STEP;
                if (t < t0) return { show: false };
                const u = clamp((t - t0) / (BOX_STEP * 0.8), 0, 1);
                return { show: true, dy: -(1 - ease(u)) * 22, op: 0.25 + 0.75 * ease(u) };
            };
            const drawElectrons = (row, x0OfCol, y) => {
                let s = '';
                row.electrons.forEach((e, i) => {
                    const k = subKey(e.n, e.l), x0 = x0OfCol(k);
                    if (x0 == null) return;
                    const st = state(i);
                    if (!st.show) return;
                    const pairHere = row.electrons.filter((f, j) => f.n === e.n && f.l === e.l && f.m === e.m && (showAll || j * BOX_STEP <= t)).length === 2;
                    const cx = x0 + e.m * bw + bw / 2 + (pairHere ? (e.s > 0 ? -6 : 6) : 0);
                    s += `<g style="opacity:${num(st.op, 2)}">${arrowGlyph(cx, y + bh / 2 + st.dy, e.s > 0, ORB[e.l], `${id}:${k}`)}</g>`;
                });
                return s;
            };
            const arcsFor = (row, x0OfCol, y, onlyFrom) => {
                let s = '';
                const groups = {};
                row.electrons.forEach(e => { const g = `${subKey(e.n, e.l)}${e.s}`; (groups[g] = groups[g] || []).push(e); });
                Object.values(groups).forEach(list => {
                    const x0 = x0OfCol(subKey(list[0].n, list[0].l));
                    if (x0 == null) return;
                    list.sort((a, b) => a.m - b.m);
                    list.forEach((a, i) => list.slice(i + 1).forEach(b => {
                        if (onlyFrom != null && i !== onlyFrom) return;
                        const xa = x0 + a.m * bw + bw / 2 - (onlyFrom != null ? 8 : 0), xb = x0 + b.m * bw + bw / 2;
                        s += exchangeArc(id, xa, xb, y - 2, 16 + 13 * (b.m - a.m), red);
                    }));
                });
                return `<g data-figpart="${id}:exchange">${s}</g>`;
            };
            const values = p.values !== false;
            if (p.exchange === 'stacked') {
                // NCERT Fig 2.18: the subshell once per electron; electron k's arcs go to every same-spin electron after it
                const row = pl.rows[0], k = pl.cols[0], l = L.indexOf(k[1]);
                const ups = row.electrons.filter(e => subKey(e.n, e.l) === k && e.s > 0).length;
                const panels = ups - 1, W = 2 * 40 + (2 * l + 1) * bw, ph = bh + 110;
                let s = arcDefs;
                for (let j = 0; j < panels; j++) {
                    const y = 20 + j * ph + 74, x0 = 40;
                    const shownArcs = showAll || t >= j * 1.2;
                    s += boxGroup(x0, y, l, k);
                    s += drawElectrons({ electrons: row.electrons.filter(e => subKey(e.n, e.l) === k) }, () => x0, y);
                    if (shownArcs) {
                        s += arcsFor({ electrons: row.electrons.filter(e => subKey(e.n, e.l) === k && e.s > 0) }, () => x0, y, j);
                        s += tx(x0 + j * bw + 6, y - 6, String(j + 1), { size: 13 });
                    }
                    if (values) s += tx(W / 2, y + bh + 26, `${panels - j} exchange${panels - j > 1 ? 's' : ''} by electron ${j + 1}`, { size: 17, anchor: 'middle' });
                }
                if (values) s += tx(W / 2, 20 + panels * ph + 40, `total: ${ups * (ups - 1) / 2} exchanges`, { size: 17, anchor: 'middle', weight: 700 });
                return svgWrap(id, W, 20 + panels * ph + (values ? 52 : 10), s, label || `possible exchanges for a ${k}${sup(row.occ[k])} configuration`);
            }
            const all = p.exchange === 'all', maxL = Math.max(0, ...pl.cols.map(k => L.indexOf(k[1]))), rise = all ? 26 + 13 * 2 * maxL : 0;
            if (p.layout === 'inline') {
                // H [↑]  He [↑↓]: each row with its own subshell names under its boxes
                let x = 14, s = arcDefs;
                pl.rows.forEach(row => {
                    const cols = p.subshells && p.subshells.length ? pl.cols : Object.keys(row.occ).sort(byNL);
                    const lw = Math.max(26, String(row.label).length * 11 + 10);
                    s += `<g data-figpart="${id}:${row.key}">` + tx(x, 18 + rise + bh / 2 + 7, row.label, { size: 20, color: row.labelColour });
                    x += lw;
                    const at = {};
                    cols.forEach(k => { const l = L.indexOf(k[1]); at[k] = x; s += boxGroup(x, 18 + rise, l, k); s += subLabel(x + (2 * l + 1) * bw / 2, 18 + rise + bh + 22, k, { size: 17 }); x += (2 * l + 1) * bw + 12; });
                    s += drawElectrons(row, k => at[k], 18 + rise);
                    if (all) s += arcsFor(row, k => at[k], 18 + rise);
                    s += '</g>';
                    x += 34;
                });
                return svgWrap(id, x - 20, 18 + rise + bh + 32, s, label || `orbital diagrams: ${pl.rows.map(r => r.label).join(', ')}`);
            }
            // table: rows under each other, columns lined up, subshell names once at the bottom (NCERT p 35)
            const lw = Math.max(34, ...pl.rows.map(r => String(r.label).length * 11 + 12));
            const colX = {};
            let x = 14 + lw;
            pl.cols.forEach(k => { colX[k] = x; x += (2 * L.indexOf(k[1]) + 1) * bw + gap; });
            const W0 = x - gap + 14, rowH = bh + 10 + rise;
            const cfgW = p.show_config ? 14 + Math.max(...pl.rows.map(r => r.config.length)) * 9 : 0;
            const xcW = all && values ? 110 : 0;
            let s = arcDefs;
            pl.rows.forEach((row, i) => {
                const y = 14 + rise + i * rowH;
                s += `<g data-figpart="${id}:${row.key}">` + tx(14, y + bh / 2 + 7, row.label, { size: 19, color: row.labelColour });
                pl.cols.forEach(k => { s += boxGroup(colX[k], y, L.indexOf(k[1]), k); });
                s += drawElectrons(row, k => colX[k], y);
                if (all) s += arcsFor(row, k => colX[k], y);
                if (p.show_config) s += tx(W0 + 4, y + bh / 2 + 6, row.config, { size: 15, color: C.pencil });
                if (all && values) s += tx(W0 + cfgW + 6, y + bh / 2 + 6, `${exchangeCount(row, pl.cols).total} exchanges`, { size: 15, color: red });
                s += '</g>';
            });
            const yLab = 14 + rise + (pl.rows.length - 1) * rowH + bh + 24;
            pl.cols.forEach(k => { s += `<g data-figpart="${id}:${k}">${subLabel(colX[k] + (2 * L.indexOf(k[1]) + 1) * bw / 2, yLab, k)}</g>`; });
            if (p.chart) {
                const Wc = Math.max(W0 + cfgW + xcW, 600), ch = exchangeChart(p.rows[0].electrons, p.rows[0].subshell, 16, yLab + 30, Wc);
                return svgWrap(id, Wc, yLab + 30 + ch.height, s + `<g data-figpart="${id}:chart">${ch.svg}</g>`, label || `exchanges in ${p.rows[0].subshell}`);
            }
            return svgWrap(id, W0 + cfgW + xcW, yLab + 12, s, label || `orbital diagrams: ${pl.rows.map(r => r.label || r.config).join(', ')}`);
        }
    });

    /* ================================================================ FILLING ORDER (NCERT Fig 2.17)
       Subshells in a grid (row n, column l). Every diagonal running from top right to bottom left holds the
       subshells with one value of n + l, top first (lower n); the dashed loops lead on to the next diagonal. The
       order is the engine's own ORDER, so the figure and the atoms it builds can never disagree. */
    const FILL_KEYS = ORDER_KEYS.filter(k => L.indexOf(k[1]) <= 3 && nPlusL(k) <= 8);     // 1s … 7p, as in the book
    const capOf = k => CAP[k[1]];
    function fillPlan(p) {
        const last = FILL_KEYS.indexOf(p.upto || '7p'), keys = FILL_KEYS.slice(0, last + 1);
        let cum = 0;
        const steps = keys.map((k, i) => { cum += capOf(k); return { key: k, i: i + 1, n: +k[0], l: L.indexOf(k[1]), nl: nPlusL(k), total: cum }; });
        return { keys, steps };
    }
    // why subshell `k` comes where it does, in the book's words (Table 2.5)
    function fillWhy(k) {
        const i = FILL_KEYS.indexOf(k), prev = FILL_KEYS[i - 1], next = FILL_KEYS[i + 1], v = nPlusL(k);
        if (!prev) return '1s: n + l = 1, the lowest of all.';
        const tiePrev = nPlusL(prev) === v, tieNext = next && nPlusL(next) === v;
        let s = `${k}: n + l = ${+k[0]} + ${L.indexOf(k[1])} = ${v}.`;
        if (tiePrev) s += ` ${prev} has n + l = ${v} too, but a lower n (${prev[0]}), so ${prev} came first.`;
        else s += ` Every subshell with n + l below ${v} is already filled.`;
        if (tieNext) s += ` Next comes ${next}, also n + l = ${v}, with a higher n.`;
        return s;
    }
    function quizHint(tapped, expected, picked) {
        if (picked.includes(tapped)) return `${tapped} is already filled.`;
        const a = nPlusL(tapped), b = nPlusL(expected);
        if (a > b) return `Not yet: ${tapped} has n + l = ${a}, but ${expected} has n + l = ${b}, lower, so it fills first.`;
        return `Not yet: ${tapped} and ${expected} both have n + l = ${a}; the one with lower n (${expected}) fills first.`;
    }
    const FILL_STEP = 0.6;
    F.register('filling_order', {
        title: 'Order of filling of orbitals: the diagonal (n + l) diagram',
        use_when: 'The aufbau order 1s 2s 2p 3s 3p 4s 3d 4p 5s … and the (n + l) rule (lower n + l first; equal n + l, lower n '
            + 'first): NCERT Fig 2.17. To understand it: step through the order with the reason for each subshell and the '
            + 'running electron count (which element ends there); fill the path with any element\'s electrons (exceptions '
            + 'such as Cr and Cu marked); or a tap quiz where the student picks the order and gets an n + l hint when wrong.',
        subjects: ['Chemistry'],
        params: {
            upto: { type: 'string', enum: FILL_KEYS, desc: 'last subshell drawn (default "7p", as in the book)' },
            step: { type: 'number', min: 0, max: FILL_KEYS.length, desc: 'number the first `step` subshells and explain the last one (a slider)' },
            electrons: { type: 'number', min: 1, max: 118, desc: 'fill the path with this many electrons (the neutral atom of that Z, real configuration; a slider)' },
            quiz: { type: 'boolean', desc: 'the student taps the subshells in filling order (picked, wrong hold the progress)' },
            picked: { type: 'array', desc: 'quiz: the subshells tapped correctly so far, in order' },
            wrong: { type: 'string', desc: 'quiz: the last wrong tap (gets a hint)' },
            show_nl: { type: 'boolean', desc: 'write n + l beside every subshell' },
            at: { type: 'number', min: 0, desc: 'time when played, s: the arrows are traced one subshell at a time (set by Play)' }
        },
        parts: 'diagonal-<n + l> (each arrow), <subshell> (each circle), order (the written order)',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if ([p.step, p.electrons, p.quiz ? 1 : null].filter(v => v != null).length > 1) return ['give only one of step, electrons or quiz'];
            if (p.step != null && !Number.isInteger(p.step)) errs.push('step must be a whole number');
            if (p.electrons != null) {
                if (!Number.isInteger(p.electrons)) errs.push('electrons must be a whole number');
                else if (!DATA) errs.push('element data not loaded');
                else if (fillPlan(p).steps.slice(-1)[0].total < p.electrons) errs.push(`up to ${p.upto} there is room for only ${fillPlan(p).steps.slice(-1)[0].total} electrons`);
            }
            if (p.step != null && p.step > fillPlan(p).keys.length) errs.push(`only ${fillPlan(p).keys.length} subshells up to ${p.upto}`);
            (p.picked || []).forEach((k, i) => { if (k !== FILL_KEYS[i]) errs.push(`picked: "${k}" is not subshell ${i + 1} in the order`); });
            if (p.wrong != null && !FILL_KEYS.includes(p.wrong)) errs.push(`wrong: "${p.wrong}" is not in the diagram`);
            return errs;
        },
        controls(p) {
            if (p.electrons != null) return [{ param: 'electrons', label: 'electrons (= Z)', min: 1, max: fillPlan(p).steps.slice(-1)[0].total, step: 1 }];
            if (p.step != null) return [{ param: 'step', label: 'subshells filled', min: 0, max: fillPlan(p).keys.length, step: 1 }];
            return [];
        },
        animate: { param: 'at', end: p => (p.quiz || p.electrons != null ? 0 : fillPlan(p).keys.length * FILL_STEP + 0.6), label: 't' },
        act(p, action) {
            const m = /^pick:([1-7][spdf])$/.exec(action || '');
            if (!m || !p.quiz) return null;
            const picked = (p.picked || []).slice(), expected = FILL_KEYS[picked.length];
            if (m[1] === expected) { picked.push(expected); return Object.assign({}, p, { picked, wrong: null }); }
            return Object.assign({}, p, { wrong: m[1] });
        },
        compute(p) {
            const pl = fillPlan(p), out = { order: pl.keys.join(' '), steps: pl.steps.map(s => ({ subshell: s.key, n_plus_l: s.nl, electrons_so_far: s.total })) };
            if (p.step) {
                const s = pl.steps[p.step - 1], el = s.total <= 118 && DATA ? BY[s.total] : null;
                Object.assign(out, { current: s.key, why: fillWhy(s.key), electrons_so_far: s.total, element_ending_here: el ? el.symbol : null });
            }
            if (p.electrons != null) {
                const a = makeAtom(BY[p.electrons].symbol), real = occupancy(a), guess = occupancy(aufbauAtom(BY[p.electrons].symbol));
                const differ = [...new Set([...Object.keys(real), ...Object.keys(guess)])].filter(k => (real[k] || 0) !== (guess[k] || 0)).sort(byNL);
                Object.assign(out, { element: BY[p.electrons].symbol, configuration_by_order: configText(guess), real_configuration: configText(real), exception: differ.length ? differ : null });
            }
            if (p.quiz) {
                const picked = p.picked || [];
                Object.assign(out, { picked: picked.length, of: pl.keys.length, next: pl.keys[picked.length] || null, done: picked.length >= pl.keys.length,
                    hint: p.wrong ? quizHint(p.wrong, pl.keys[picked.length], picked) : null });
            }
            return out;
        },
        readout(p) {
            const c = this.compute(p);
            if (p.quiz) return [['in order so far', `${c.picked} of ${c.of}`, c.done ? 'good' : undefined]].concat(c.hint ? [['hint', c.hint, 'bad']] : []);
            if (p.electrons != null) {
                const r = [['element', `${c.element}, Z = ${p.electrons}`], ['by the order', c.configuration_by_order]];
                if (c.exception) r.push(['real atom (exception)', c.real_configuration, 'good']);
                return r;
            }
            if (p.step) return [['subshell', `${c.current} (number ${p.step})`], ['electrons so far', `${c.electrons_so_far}${c.element_ending_here ? ` (${c.element_ending_here})` : ''}`]];
            return [['order', c.order]];
        },
        render(p, id, label) {
            const pl = fillPlan(p), r = 18, dx = 78, dy = 88, x0 = 60, y0 = 110;
            const pos = k => [x0 + L.indexOf(k[1]) * dx, y0 + (+k[0] - 1) * dy];
            const len = Math.hypot(dx, dy), u = [-dx / len, dy / len];
            const red = 'var(--red, #C0392B)', interactive = p.step != null || p.electrons != null || p.quiz || p.at != null;
            // how far the figure has got: subshells numbered, or the trace when played
            const tShown = p.at != null ? Math.min(pl.keys.length, Math.floor(p.at / FILL_STEP) + 1) : null;
            const upto = p.quiz ? (p.picked || []).length : p.step != null ? p.step : tShown;
            const lit = upto == null ? pl.keys.length : upto;            // arrows drawn up to here
            let real = null, guess = null, differ = [];
            if (p.electrons != null) {
                real = occupancy(makeAtom(BY[p.electrons].symbol)); guess = occupancy(aufbauAtom(BY[p.electrons].symbol));
                differ = [...new Set([...Object.keys(real), ...Object.keys(guess)])].filter(k => (real[k] || 0) !== (guess[k] || 0));
            }
            const lastFilled = guess ? pl.keys.filter(k => guess[k]).length : lit;
            // the diagonals: one solid arrow per n + l, dashed loops on to the next
            const diags = {};
            pl.keys.forEach(k => { (diags[nPlusL(k)] = diags[nPlusL(k)] || []).push(k); });
            let s = `<defs><marker id="${id}-ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,1 L10,5 L0,9 z" style="fill:${C.ink}"/></marker></defs>`;
            const vs = Object.keys(diags).map(Number).sort((a, b) => a - b);
            const ends = {};
            vs.forEach(v => {
                const ks = diags[v], first = pos(ks[0]), last = pos(ks[ks.length - 1]);
                ends[v] = { S: [first[0] - u[0] * len * 0.82, first[1] - u[1] * len * 0.82], E: [last[0] + u[0] * (v === Math.max(...Object.keys(diags).map(Number)) ? len * 0.95 : r + 26), last[1] + u[1] * (v === Math.max(...Object.keys(diags).map(Number)) ? len * 0.95 : r + 26)] };
            });
            vs.forEach((v, j) => {
                const ks = diags[v], firstIdx = pl.keys.indexOf(ks[0]) + 1, lastIdx = pl.keys.indexOf(ks[ks.length - 1]) + 1;
                const filledTo = guess ? lastFilled : lit;
                if (firstIdx > filledTo && interactive) return;
                const { S, E } = ends[v];
                // a partly traced diagonal stops at its last lit circle
                let Ee = E;
                if (filledTo < lastIdx) { const q = pos(pl.keys[filledTo - 1]); Ee = [q[0] + u[0] * (r + 4), q[1] + u[1] * (r + 4)]; }
                s += `<g data-figpart="${id}:diagonal-${v}"><line x1="${num(S[0], 1)}" y1="${num(S[1], 1)}" x2="${num(Ee[0], 1)}" y2="${num(Ee[1], 1)}" style="stroke:${C.ink}" stroke-width="1.6"${filledTo >= lastIdx ? ` marker-end="url(#${id}-ah)"` : ''}/></g>`;
                const nx = vs[j + 1];
                if (nx && filledTo >= lastIdx && (!interactive || pl.keys.indexOf(diags[nx][0]) + 1 <= filledTo)) {
                    const A = E, B = ends[nx].S, h = [dx / 2, 0];
                    const M1 = [A[0] + h[0] - u[0] * 6, A[1] + h[1] - u[1] * 6], M2 = [B[0] - h[0] + u[0] * 6, B[1] - h[1] + u[1] * 6];
                    const c1 = [(A[0] + M1[0]) / 2 + u[0] * 30, (A[1] + M1[1]) / 2 + u[1] * 30], c2 = [(M2[0] + B[0]) / 2 - u[0] * 30, (M2[1] + B[1]) / 2 - u[1] * 30];
                    s += `<path d="M${num(A[0], 1)},${num(A[1], 1)} Q${num(c1[0], 1)},${num(c1[1], 1)} ${num(M1[0], 1)},${num(M1[1], 1)} L${num(M2[0], 1)},${num(M2[1], 1)} Q${num(c2[0], 1)},${num(c2[1], 1)} ${num(B[0], 1)},${num(B[1], 1)}" style="fill:none;stroke:${C.ink}" stroke-width="1.2" stroke-dasharray="5 4"/>`;
                }
            });
            // the circles
            pl.keys.forEach((k, i) => {
                const [x, y] = pos(k), l = L.indexOf(k[1]), idx = i + 1;
                const done = guess ? !!guess[k] : interactive ? idx <= lit : true, cur = !p.quiz && !guess && interactive && idx === lit;
                const act = p.quiz ? ` data-act="pick:${k}" tabindex="0" role="button" aria-label="${k}" style="cursor:pointer"` : '';
                const isWrong = p.quiz && p.wrong === k, isDiff = differ.includes(k);
                let g = `<g data-figpart="${id}:${k}"${act}>`;
                if (cur) g += circle(x, y, r + 6, 'none', C.val, 2.4);
                g += circle(x, y, r, C.paper, null);
                if (done) g += `<circle cx="${x}" cy="${y}" r="${r}" style="fill:${ORB[l]};fill-opacity:.22"/>`;
                g += circle(x, y, r, 'none', isWrong || isDiff ? red : done ? ORB[l] : C.pencil, isWrong || isDiff ? 2.6 : 1.5);
                const cnt = real ? real[k] || 0 : null;
                const txt = cnt ? `${k}${sup(cnt)}` : k;
                g += tx(x, y + 5, txt, { size: cnt && cnt > 9 ? 12 : 14, anchor: 'middle', color: done || !interactive ? C.ink : C.pencil, weight: cur ? 700 : 400 });
                if (interactive && !guess && idx <= lit) g += `<text x="${x - r - 2}" y="${y - r + 4}" font-size="12" text-anchor="end" font-weight="700" style="fill:${C.val};stroke:${C.paper};stroke-width:3.5;paint-order:stroke">${idx}</text>`;
                if (p.show_nl) g += tx(x, y + r + 13, `n + l = ${nPlusL(k)}`, { size: 10, anchor: 'middle', color: C.pencil });
                s += g + '</g>';
            });
            const gridW = x0 + 3 * dx + len * 0.6 + 30, gridH = y0 + 6 * dy + r + (p.upto && p.upto !== '7p' ? 50 : 50 + len * 0.6);
            if (!interactive) return svgWrap(id, gridW, gridH, s, label || 'Order of filling of orbitals');
            // the side panel: what this state means
            const X = gridW + 6, W = X + 330;
            let side = '';
            const put = (txt, y, o = {}) => { const ls = wrap(txt, o.w || 40); ls.forEach((ln, i) => { side += tx(X, y + i * 19, ln, Object.assign({ size: 15 }, o)); }); return y + ls.length * 19 + 8; };
            let y = 40;
            if (p.quiz) {
                const picked = p.picked || [], done = picked.length >= pl.keys.length;
                y = put('Tap the subshells in the order they fill', y, { size: 17, weight: 700 });
                y = put(picked.length ? picked.join('  ') : '(start with the lowest energy)', y + 4, { color: C.pencil, w: 36 });
                if (p.wrong) y = put(quizHint(p.wrong, pl.keys[picked.length], picked), y + 6, { color: red });
                if (done) y = put('✓ All in order: the arrows of Fig 2.17.', y + 6, { color: C.green, weight: 700 });
            } else if (guess) {
                const el = BY[p.electrons];
                y = put(`${el.symbol} (${V(el, 'name')}): ${p.electrons} electrons`, y, { size: 18, weight: 700 });
                y = put(`Following the arrows: ${configText(guess)}`, y + 4, { w: 38 });
                if (differ.length) y = put(`The real ${el.symbol} is ${configText(real)}: an exception (red). The order is a rough guide; ${differ.sort(byNL).join(' and ')} are close in energy.`, y + 6, { color: red, w: 38 });
                else y = put('The real atom matches the order.', y + 6, { color: C.green });
            } else if (lit) {
                const st = pl.steps[lit - 1], el = st.total <= 118 && DATA ? BY[st.total] : null;
                y = put(`${lit}. ${st.key}`, y, { size: 22, weight: 700 });
                y = put(fillWhy(st.key), y + 4, { w: 38 });
                y = put(`Room so far: ${st.total} electrons${el ? ` (${el.symbol}, ${V(el, 'name')}, when every subshell up to ${st.key} is full)` : ''}.`, y + 6, { color: C.pencil, w: 38 });
                y = put(pl.keys.slice(0, lit).join(' '), y + 8, { color: C.ink, w: 36, size: 14 });
            } else y = put('Move the slider to fill the subshells in order.', y, { color: C.pencil });
            return svgWrap(id, W, Math.max(gridH, y + 10), s + side, label || 'Order of filling of orbitals');
        }
    });

    /* ================================================================ ENERGY LEVELS (NCERT Figs 2.11 and 2.16)
       transitions  Bohr's levels of a hydrogen-like atom, Eₙ = −R_H Z²/n², drawn to scale (n = ∞ at 0), and the jumps
                    between them; every number from QXFigures.sci (R_H, h, c), so 5 → 2 gives the book's 434 nm.
       subshells    Fig 2.16: hydrogen (energy set by n alone: 2s = 2p) beside a many-electron atom (s < p < d, 4s below
                    3d). The book's diagram is schematic and so is this one; a slider turns the electron–electron
                    repulsion on, moving (a) into (b). */
    const SCI = F.sci, HY = SCI.H;
    const SERIES_REGION = { 1: 'ultraviolet', 2: 'visible', 3: 'infrared', 4: 'infrared', 5: 'infrared', 6: 'infrared' };
    function colourName(nm) {                            // the usual bands; outside 380–750 nm, the region
        if (nm < 380) return 'ultraviolet';
        if (nm > 750) return 'infrared';
        return nm < 450 ? 'violet' : nm < 495 ? 'blue' : nm < 570 ? 'green' : nm < 590 ? 'yellow' : nm < 620 ? 'orange' : 'red';
    }
    const BOOK_BALMER = { 3: 'Red', 4: 'Green', 5: 'Blue', 6: 'Violet' };   // the names NCERT prints under its Balmer arrows
    function jump(ni, nf, Z) {
        const hi = Math.max(ni, nf), lo = Math.min(ni, nf), t = HY.transition(hi, lo, Z), nm = t.wavelength_nm;
        return { n_i: ni, n_f: nf, kind: ni > nf ? 'emission' : 'absorption', series: HY.SERIES[lo] || `n = ${lo}`,
            region: nm < 380 ? 'ultraviolet' : nm > 750 ? 'infrared' : 'visible', dE_J: (ni > nf ? -1 : 1) * t.energy_J, dE_eV: (ni > nf ? -1 : 1) * t.energy_eV,
            frequency_hz: t.frequency_hz, wavelength_nm: nm, wavelength_air_nm: t.wavelength_air_nm, wavenumber_per_cm: t.wavenumber_per_m / 100,
            colour: SCI.wavelengthColour(nm), colour_name: colourName(nm) };
    }
    const sciText = (v, d = 3) => {                      // 4.58 × 10⁻¹⁹
        if (!v) return '0';
        const e = Math.floor(Math.log10(Math.abs(v))), m = v / Math.pow(10, e);
        return `${minus(m.toFixed(d - 1))} × 10${sup(String(e)).replace('-', '⁻')}`;
    };
    const ION_NAME = { 1: 'H', 2: 'He⁺', 3: 'Li²⁺', 4: 'Be³⁺', 5: 'B⁴⁺' };
    const EL_STEP = 2.6;                                 // seconds a jump takes when played
    // Fig 2.16 positions (fraction of the height above 1s): (a) by n alone, (b) the book's many-electron order
    const LEV_A = { 1: 0, 2: 0.45, 3: 0.78, 4: 0.95 };
    const LEV_B = { '1s': 0, '2s': 0.23, '2p': 0.33, '3s': 0.43, '3p': 0.53, '4s': 0.65, '3d': 0.71, '4p': 0.82 };
    function renderSubshells(p, id, label) {
        const split = p.split, two = split == null, W = two ? 560 : 380, H = 470, base = 420, top = 70, h = base - top;
        const keysA = ['1s', '2s', '2p', '3s', '3p', '3d'], keysB = ['1s', '2s', '2p', '3s', '3p', '4s', '3d'];
        const red = 'var(--red, #C0392B)';
        const panel = (x0, keys, u, tag, fadeIn) => {
            let s = line(x0 + 10, base + 14, x0 + 10, top - 18, C.ink, 1.6) + `<path d="M${x0 + 4},${top - 12} L${x0 + 10},${top - 24} L${x0 + 16},${top - 12}" style="fill:${C.ink}"/>`;
            keys.forEach(k => {
                const n = +k[0], l = L.indexOf(k[1]), f = lerp(LEV_A[n], LEV_B[k] != null ? LEV_B[k] : LEV_A[n], u), y = base - f * h;
                const x = x0 + 30 + l * 70 + (u > 0.5 && k === '3d' ? 30 : 0), orb = 2 * l + 1, dw = 11;
                let g = line(x0 + 10, y, x0 + 16, y, red, 1.6);
                for (let m = 0; m < orb; m++) g += line(x + m * (dw + 3), y, x + m * (dw + 3) + dw, y, ORB[l], 2.6);
                g += subLabel(x + (orb * (dw + 3)) / 2, y + 20, k, { size: 16, color: ORB[l] });
                s += `<g data-figpart="${id}:${k}"${fadeIn && fadeIn[k] != null ? ` style="opacity:${num(fadeIn[k], 2)}"` : ''}>${g}</g>`;
            });
            if (tag) s += tx(x0 + 10, base + 40, tag, { size: 16 });
            return s;
        };
        let s;
        if (two) s = panel(20, keysA, 0, '(a) hydrogen') + panel(300, keysB, 1, '(b) many electrons');
        else s = panel(30, keysB, split, split < 0.02 ? 'hydrogen: energy set by n alone' : split > 0.98 ? 'many electrons: s < p < d' : 'repulsion switching on …', { '4s': clamp(split * 1.6, 0, 1) });
        s += tx(W - 10, 18, 'schematic: the order is real, the spacing is not to scale', { size: 12, anchor: 'end', color: C.pencil });
        s += tx(two ? 30 : 40, top - 34, 'energy', { size: 14, color: C.pencil });
        return svgWrap(id, W, H, s, label || 'Energy level diagrams: hydrogen and a many-electron atom');
    }
    function renderTransitions(p, id, label) {
        const Z = p.Z || 1, nmax = p.n_max || 6, E1 = HY.energy(1, Z).eV;
        const book = p.n_i == null, W = 640, H = book ? 560 : 640, top = 54, bot = 500, xL = 80, xR = 540;
        const y = n => top + (HY.energy(n, Z).eV / E1) * (bot - top);       // E = 0 at the top, E₁ at the bottom
        const ink = 'var(--ink, #22357A)', arrowCol = '#2E3A9A';
        // one arrowhead per colour (context-stroke is not drawn everywhere)
        const heads = new Map(), mk = col => { if (!heads.has(col)) heads.set(col, `${id}-a${heads.size}`); return `marker-end="url(#${heads.get(col)})"`; };
        const withHeads = body => `<defs>${[...heads].map(([col, mid]) => `<marker id="${mid}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1 L10,5 L0,9 z" style="fill:${col}"/></marker>`).join('')}</defs>${body}`;
        let s = '';
        s += `<rect x="${xL}" y="${top - 18}" width="${xR - xL}" height="${bot - top + 34}" style="fill:#FBE3CF;opacity:.8"/>`;
        // the levels
        // labels never closer than 14 px: from n = 1 upwards each is pushed up if needed (the book staggers them too)
        const labY = {}, gap = 14;
        let last = Infinity;
        for (let n = 1; n <= nmax; n++) { labY[n] = Math.min(y(n) + 5, last - gap); last = labY[n]; }
        labY.inf = Math.min(top + 5, last - gap);
        s += `<g data-figpart="${id}:levels">` + `<line x1="${xL}" y1="${top}" x2="${xR}" y2="${top}" style="stroke:${ink}" stroke-width="1.3" stroke-dasharray="7 5"/>` + tx(xR + 8, labY.inf, 'n = ∞', { size: 14 }) + tx(xL - 10, top + 5, '0', { size: 15, anchor: 'end' });
        for (let n = 1; n <= nmax; n++) {
            s += line(xL, y(n), xR, y(n), ink, n <= 3 ? 1.6 : 1.2) + tx(xR + 8, labY[n], `n = ${n}`, { size: n > 3 ? 13 : 15 });
            if (!book && p.values !== false && n <= 4) s += tx(xL - 8, y(n) + 4, `${minus(HY.energy(n, Z).eV.toFixed(2))} eV`, { size: 11, anchor: 'end', color: C.pencil });
        }
        s += '</g>';
        s += `<text transform="translate(26 ${num((top + bot) / 2 + 100, 1)}) rotate(-90)" font-size="15" style="fill:${ink}">Energy</text>`
            + `<line x1="22" y1="${(top + bot) / 2 + 30}" x2="22" y2="${(top + bot) / 2 - 20}" style="stroke:${ink}" stroke-width="1.4" ${mk(ink)}/>`;
        // the series (book: Lyman at the left, Balmer in the middle, Paschen at the right)
        const series = p.series || [1, 2, 3], band = { 1: [104, 30], 2: [250, 28], 3: [384, 22], 4: [452, 14], 5: [486, 10] };
        const fade = !book ? 0.28 : 1;
        series.forEach(lo => {
            const [x0, dx] = band[lo] || [400, 12];
            let g = '';
            for (let hi = lo + 1; hi <= nmax; hi++) {
                const j = jump(hi, lo, Z), x = x0 + (hi - lo - 1) * dx, col = j.region === 'visible' ? j.colour : arrowCol;
                g += `<line x1="${x}" y1="${num(y(hi), 1)}" x2="${x}" y2="${num(y(lo) - 2, 1)}" style="stroke:${col}" stroke-width="2.2" ${mk(col)}/>`;
                if (lo === 2 && Z === 1 && hi <= 6 && book) {
                    const mode = p.colour_names || 'nm';
                    const nm = mode === 'nm' ? `${Math.round(j.wavelength_air_nm)} nm` : mode === 'bands' ? colourName(j.wavelength_air_nm) : BOOK_BALMER[hi];
                    g += `<text transform="translate(${x + 4} ${num(y(lo) + 8, 1)}) rotate(90)" font-size="13" style="fill:${ink}">${esc(nm[0].toUpperCase() + nm.slice(1))}</text>`;
                }
            }
            const name = `${HY.SERIES[lo]} series (${SERIES_REGION[lo]})`;
            const ly = lo === 1 ? (y(1) + y(2)) / 2 + 40 : lo === 2 ? (y(2) + y(3)) / 2 + 12 : y(lo) + 18 + (lo - 3) * 16;
            const lx = lo === 1 ? x0 + 6 * dx + 10 : lo === 2 ? x0 + 4 * dx + 16 : xR - 6;
            g += tx(lx, ly, name, { size: 14, anchor: lo >= 3 ? 'end' : 'start' });
            s += `<g data-figpart="${id}:${HY.SERIES[lo].toLowerCase()}" style="opacity:${fade}">${g}</g>`;
        });
        if (book) return svgWrap(id, W, H, withHeads(s), label || 'Transitions of the electron in the hydrogen atom');
        // one jump, drawn bold, with its photon
        const j = jump(p.n_i, p.n_f, Z), x = xR - 84, yi = y(p.n_i), yf = y(p.n_f), col = j.region === 'visible' ? j.colour : arrowCol;
        const t = p.at, u = t == null ? 1 : clamp(t / EL_STEP, 0, 1);
        const em = j.kind === 'emission';
        // emission: the electron falls (first half), then the photon leaves; absorption: the photon arrives, then it rises
        const uMove = em ? clamp(u / 0.5, 0, 1) : clamp((u - 0.5) / 0.5, 0, 1), uPh = em ? clamp((u - 0.5) / 0.5, 0, 1) : clamp(u / 0.5, 0, 1);
        const ye = lerp(yi, yf, ease(uMove));
        s += `<g data-figpart="${id}:jump"><line x1="${x}" y1="${num(yi, 1)}" x2="${x}" y2="${num(yf + (em ? -3 : 3), 1)}" style="stroke:${col}" stroke-width="3.4" ${mk(col)}/>`;
        s += circle(x, ye, 7, C.e, '#173A80', 1) + `<text x="${x}" y="${num(ye + 4, 1)}" font-size="11" text-anchor="middle" style="fill:#fff">−</text>`;
        // the photon: a short wave packet moving out (emission) or in (absorption), its wavelength drawn to taste
        const yP = (yi + yf) / 2, along = em ? lerp(x + 40, x + 66, uPh) : lerp(x + 66, x + 40, uPh);
        if ((em && u > 0.5) || (!em && u < 0.999) || t == null) {
            let d = '';
            for (let k = 0; k <= 40; k++) { const xx = along + k * 1.0 - 20, env = Math.sin(Math.PI * k / 40); d += `${k ? 'L' : 'M'}${num(xx, 1)},${num(yP + 9 * env * Math.sin(k * 0.9), 1)} `; }
            s += `<path d="${d}" style="fill:none;stroke:${col}" stroke-width="2"/>`;
            s += `<line x1="${num(along + (em ? 22 : -22), 1)}" y1="${yP}" x2="${num(along + (em ? 32 : -32), 1)}" y2="${yP}" style="stroke:${col}" stroke-width="2" ${mk(col)}/>`;
        }
        const lowest = Math.min(p.n_i, p.n_f), labelY = lowest === 1 ? (y(1) + y(2)) / 2 : Math.max(yi, yf) + 24;
        s += `<text x="${x - 12}" y="${num(labelY, 1)}" font-size="15" font-weight="700" text-anchor="end" style="fill:${ink};stroke:#FBE3CF;stroke-width:4;paint-order:stroke">${p.n_i} → ${p.n_f}: ${j.kind}</text></g>`;
        // where the photon lands: a strip from 50 nm (UV) to 5000 nm (IR), log scale, with the visible band in colour
        const sx0 = 80, sx1 = 600, sy = 580, lmin = Math.log10(10), lmax = Math.log10(5000), X = nm => sx0 + (Math.log10(nm) - lmin) / (lmax - lmin) * (sx1 - sx0);
        let strip = `<rect x="${sx0}" y="${sy}" width="${num(X(380) - sx0, 1)}" height="18" style="fill:#5B4B8A;opacity:.25"/><rect x="${num(X(750), 1)}" y="${sy}" width="${num(sx1 - X(750), 1)}" height="18" style="fill:#8A3B2B;opacity:.25"/>`;
        for (let nm = 380; nm < 750; nm += 4) strip += `<rect x="${num(X(nm), 1)}" y="${sy}" width="${num(X(nm + 4) - X(nm) + 0.6, 2)}" height="18" style="fill:${SCI.wavelengthColour(nm)}"/>`;
        strip += tx((sx0 + X(380)) / 2, sy + 34, 'ultraviolet', { size: 12, anchor: 'middle', color: C.pencil }) + tx((X(380) + X(750)) / 2, sy + 34, 'visible', { size: 12, anchor: 'middle', color: C.pencil })
            + tx((X(750) + sx1) / 2, sy + 34, 'infrared', { size: 12, anchor: 'middle', color: C.pencil });
        [10, 100, 1000].forEach(nm => { strip += line(X(nm), sy + 18, X(nm), sy + 23, C.pencil, 1) + tx(X(nm), sy - 4, `${nm} nm`, { size: 11, anchor: 'middle', color: C.pencil }); });
        series.forEach(lo => { for (let hi = lo + 1; hi <= nmax; hi++) { const nm = HY.transition(hi, lo, Z).wavelength_nm; if (nm > 10 && nm < 5000) strip += line(X(nm), sy - 2, X(nm), sy + 20, C.ink, 0.8); } });
        const jx = X(clamp(j.wavelength_nm, 10, 5000)), off = j.wavelength_nm < 10 || j.wavelength_nm > 5000;
        strip += `<path d="M${num(jx, 1)},${sy - 3} l-6,-10 h12 z" style="fill:${C.ink}"/>` + tx(jx, sy - 16, `${off ? (j.wavelength_nm < 10 ? '← ' : '') : ''}${j.wavelength_nm < 100 ? j.wavelength_nm.toFixed(1) : Math.round(j.wavelength_nm)} nm${off && j.wavelength_nm > 5000 ? ' →' : ''}`, { size: 13, anchor: 'middle', weight: 700 });
        s += `<g data-figpart="${id}:spectrum">${strip}</g>`;
        s += tx(W - 10, 24, `${ION_NAME[Z]}${Z > 1 ? ` (Z = ${Z})` : ''}: Eₙ = −${Math.abs(HY.energy(1, Z).eV).toFixed(1)} eV × 1/n²`, { size: 15, anchor: 'end' });
        return svgWrap(id, W, H, withHeads(s), label || `${ION_NAME[Z]}: ${p.n_i} → ${p.n_f}`);
    }
    F.register('energy_levels', {
        title: 'Energy levels: Bohr\'s hydrogen levels with spectral transitions; orbital energies in H and many-electron atoms',
        use_when: 'NCERT Fig 2.11 (Lyman, Balmer, Paschen transitions; Eₙ = −2.18 × 10⁻¹⁸ J Z²/n², to scale) and Fig 2.16 '
            + '(hydrogen: 2s = 2p; many electrons: s < p < d, 4s < 3d). To understand them: pick n_i and n_f (and Z for He⁺, '
            + 'Li²⁺): the figure gives ΔE, ν, λ, the wavenumber, emission or absorption, the series and where the photon '
            + 'falls in the spectrum, and Play shows the jump; in Fig 2.16 a slider switches on electron–electron repulsion.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            mode: { type: 'string', enum: ['transitions', 'subshells'], desc: '"transitions" Fig 2.11 (default); "subshells" Fig 2.16' },
            Z: { type: 'number', min: 1, max: 5, desc: 'hydrogen-like species: 1 H, 2 He⁺, 3 Li²⁺, 4 Be³⁺ (a slider)' },
            n_max: { type: 'number', min: 3, max: 8, desc: 'highest level drawn (default 6)' },
            series: { type: 'array', desc: 'lower levels of the series to draw: [1, 2, 3] = Lyman, Balmer, Paschen (default); 4 Brackett, 5 Pfund' },
            n_i: { type: 'number', min: 1, max: 8, desc: 'one jump: the starting level (a slider); with n_f' },
            n_f: { type: 'number', min: 1, max: 8, desc: 'one jump: the final level (a slider)' },
            colour_names: { type: 'string', enum: ['nm', 'book', 'bands'], desc: 'Balmer labels: "nm" the wavelengths 656, 486, 434, 410 nm (default); "book" Red, Green, Blue, Violet as printed; "bands" the colour name of the real wavelength' },
            split: { type: 'number', min: 0, max: 1, desc: 'subshells: one panel, electron–electron repulsion from 0 (hydrogen) to 1 (many electrons) (a slider); without it both panels' },
            values: { type: 'boolean', desc: 'false hides energies and the numbers of the jump (for a question)' },
            at: { type: 'number', min: 0, desc: 'time when played, s: the electron jumps and the photon leaves or arrives' }
        },
        parts: 'levels, lyman, balmer, paschen (series arrows), jump, spectrum; 1s, 2s, 2p … (subshells mode)',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            ['Z', 'n_max', 'n_i', 'n_f'].forEach(k => { if (p[k] != null && !Number.isInteger(p[k])) errs.push(`${k} must be a whole number`); });
            const nmax = p.n_max || 6;
            if ((p.n_i == null) !== (p.n_f == null)) errs.push('give both n_i and n_f');
            if (p.n_i != null && (p.n_i > nmax || p.n_f > nmax)) errs.push(`n_i and n_f must be at most n_max (${nmax})`);
            if (p.n_i != null && p.n_i === p.n_f) errs.push('n_i and n_f must differ');
            (p.series || []).forEach(v => { if (!Number.isInteger(v) || v < 1 || v >= nmax) errs.push(`series ${v}: a lower level from 1 to ${nmax - 1}`); });
            if (p.mode === 'subshells' && (p.n_i != null || p.Z > 1)) errs.push('subshells mode has no jump or Z');
            return errs;
        },
        controls(p) {
            if (p.mode === 'subshells') return p.split != null ? [{ param: 'split', label: 'electron–electron repulsion', min: 0, max: 1, step: 0.05 }] : [];
            const nmax = p.n_max || 6, c = [];
            if (p.n_i != null) c.push({ param: 'n_i', label: 'from level n', min: 1, max: nmax, step: 1 }, { param: 'n_f', label: 'to level n', min: 1, max: nmax, step: 1 });
            if (p.Z != null) c.push({ param: 'Z', label: 'Z (H, He⁺, Li²⁺ …)', min: 1, max: 4, step: 1 });
            return c;
        },
        animate: { param: 'at', end: p => (p.mode !== 'subshells' && p.n_i != null && p.n_i !== p.n_f ? EL_STEP : 0), label: 't' },
        compute(p) {
            const Z = p.Z || 1;
            if (p.mode === 'subshells') return { hydrogen: '1s < 2s = 2p < 3s = 3p = 3d < 4s = 4p = 4d = 4f', many_electron: 's < p < d within a shell; 4s < 3d (the (n + l) rule)', split: p.split == null ? null : p.split };
            const levels = [];
            for (let n = 1; n <= (p.n_max || 6); n++) { const e = HY.energy(n, Z); levels.push({ n, E_J: e.J, E_eV: e.eV, r_pm: Math.round(SCI.K.a0 * 1e12 * n * n / Z * 10) / 10 }); }
            const out = { species: ION_NAME[Z], Z, levels };
            if (p.n_i != null && p.n_i !== p.n_f) out.jump = jump(p.n_i, p.n_f, Z);
            return out;
        },
        readout(p) {
            const c = this.compute(p);
            if (p.mode === 'subshells') return [['hydrogen', c.hydrogen], ['many electrons', c.many_electron]];
            if (!c.jump) return [['E₁', `${minus(c.levels[0].E_eV.toFixed(2))} eV = ${sciText(c.levels[0].E_J)} J`]];
            const j = c.jump, ion = -c.levels[Math.min(p.n_i, p.n_f) - 1].E_eV;
            return [['jump', `${p.n_i} → ${p.n_f}: ${j.kind}${j.series ? `, ${j.series} series` : ''}`],
                ['ΔE', `${sciText(j.dE_J)} J (${minus(j.dE_eV.toFixed(2))} eV)`], ['frequency ν = |ΔE|/h', `${sciText(j.frequency_hz)} Hz`],
                ['wavelength λ = c/ν', `${j.wavelength_nm < 1000 ? j.wavelength_nm.toFixed(1) : Math.round(j.wavelength_nm)} nm (${j.region}${j.region === 'visible' ? `, ${j.colour_name}` : ''})`],
                ['wavenumber', `${Math.round(j.wavenumber_per_cm).toLocaleString('en-US').replace(/,/g, ' ')} cm⁻¹`],
                [`radius of orbit n = ${p.n_f}`, `${c.levels[p.n_f - 1].r_pm} pm`], [`to ionise from n = ${Math.min(p.n_i, p.n_f)}`, `${ion.toFixed(2)} eV`]];
        },
        render(p, id, label) { return p.mode === 'subshells' ? renderSubshells(p, id, label) : renderTransitions(p, id, label); }
    });

    /* ================================================================ LINE SPECTRA (NCERT Fig 2.10)
       Emission: excited atoms → slit → prism → film: bright lines on dark. Absorption: white light through the cold
       gas → slit → prism → film: the same wavelengths missing from a bright band. The lines are computed (Rydberg,
       QXFigures.sci) for hydrogen-like species; other elements wait for line data with sources (NIST ASD).
       The prism bends each wavelength by the real amount for BK7 glass (Sellmeier; 60° prism at minimum deviation);
       the spread is only about a degree, so the drawing widens the fan and says so. */
    const LINE_SPECIES = { H: 1, 'He+': 2, 'Li2+': 3 };
    const SPECIES_NAME = { H: 'hydrogen', 'He+': 'He⁺', 'Li2+': 'Li²⁺' };
    function linesOf(species, lo = 380, hi = 750) {
        const Z = LINE_SPECIES[species], out = [];
        for (let nl = 1; nl <= 11; nl++) for (let nh = nl + 1; nh <= 12; nh++) {
            const t = HY.transition(nh, nl, Z), nm = t.wavelength_air_nm;
            if (nm >= lo && nm <= hi) out.push({ nm, n_upper: nh, n_lower: nl, series: HY.SERIES[nl] || `n = ${nl}`, colour: SCI.wavelengthColour(nm) });
        }
        // brighter for the strong low-n jumps (a guide to the eye, not measured intensities)
        out.forEach(l => { l.strength = Math.max(0.25, 1 / Math.pow(l.n_upper - l.n_lower, 0.9)); });
        return out.sort((a, b) => a.nm - b.nm);
    }
    function bk7(nm) {                                   // refractive index of BK7 (Schott Sellmeier)
        const L2 = Math.pow(nm / 1000, 2);
        return Math.sqrt(1 + 1.03961212 * L2 / (L2 - 0.00600069867) + 0.231792344 * L2 / (L2 - 0.0200179144) + 1.01046945 * L2 / (L2 - 103.560653));
    }
    const deviation = nm => 2 * Math.asin(bk7(nm) * Math.sin(Math.PI / 6)) * 180 / Math.PI - 60;   // 60° prism, minimum deviation
    const LS_PLAY = 3.2;
    function renderLineSpectrum(p, id, label) {
        const sp = p.species || 'H', lines = linesOf(sp), setup = p.absorb != null ? (p.absorb ? 'absorption' : 'emission') : p.setup || 'both', t = p.at, u = t == null ? 1 : clamp(t / LS_PLAY, 0, 1);
        const sel = p.selected != null ? lines[p.selected] : null;
        const W = 940, rowH = 200, rows = setup === 'both' ? ['emission', 'absorption'] : [setup];
        const H = 30 + rows.length * rowH + (sel ? 150 : 10);
        const ink = 'var(--ink, #22357A)', slitFill = '#9AA0AA';
        let s = `<defs><linearGradient id="${id}-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F4F8FC"/><stop offset="0.6" stop-color="#D5E2EE"/><stop offset="1" stop-color="#AFC3D6"/></linearGradient>`
            + `<radialGradient id="${id}-glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFE9F5"/><stop offset="0.5" stop-color="#F3A6D3"/><stop offset="1" stop-color="#C0579A"/></radialGradient>`
            + `<linearGradient id="${id}-white" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFDF0"/><stop offset="1" stop-color="#FFF3B8"/></linearGradient></defs>`;
        const xs = 520, sw = 400, sh = 46, nm0 = 380, nm1 = 750, X = nm => xs + (nm - nm0) / (nm1 - nm0) * sw;
        const phase = (a, b) => clamp((u - a) / (b - a), 0, 1);
        rows.forEach((kind, ri) => {
            const y0 = 30 + ri * rowH, cy = y0 + 70, em = kind === 'emission';
            let g = tx(14, y0 + 20, em ? '(a) emission' : '(b) absorption', { size: 22, weight: 700 });
            // source
            if (em) {
                g += `<g data-figpart="${id}:excited_sample"><circle cx="70" cy="${cy}" r="30" style="fill:url(#${id}-glow);stroke:#8E3C72" stroke-width="1.5"/>${line(70, cy - 40, 70, cy + 40, ink, 1.2)}${tx(70, cy + 56, 'excited', { size: 19, anchor: 'middle' })}${tx(70, cy + 77, SPECIES_NAME[sp], { size: 19, anchor: 'middle' })}</g>`;
            } else {
                g += `<g data-figpart="${id}:white_light"><rect x="34" y="${cy - 20}" width="40" height="40" rx="3" style="fill:#E6E8EC;stroke:${ink}" stroke-width="1.3"/><circle cx="78" cy="${cy}" r="6" style="fill:url(#${id}-white);stroke:${ink}" stroke-width="1"/>${tx(54, cy + 42, 'white', { size: 19, anchor: 'middle' })}${tx(54, cy + 63, 'light', { size: 19, anchor: 'middle' })}</g>`;
                g += `<g data-figpart="${id}:absorbing_sample"><circle cx="150" cy="${cy}" r="18" style="fill:rgba(243,166,211,.25);stroke:${ink}" stroke-width="1.2"/>${tx(150, cy + 42, 'cold', { size: 19, anchor: 'middle' })}${tx(150, cy + 63, SPECIES_NAME[sp], { size: 19, anchor: 'middle' })}</g>`;
            }
            // slit and prism
            g += `<g data-figpart="${id}:slit"><rect x="198" y="${cy - 34}" width="10" height="28" style="fill:${slitFill}"/><rect x="198" y="${cy + 6}" width="10" height="28" style="fill:${slitFill}"/>${tx(203, cy - 44, 'slit', { size: 19, anchor: 'middle' })}</g>`;
            const P = [[280, cy - 50], [250, cy + 30], [310, cy + 30]];
            g += `<g data-figpart="${id}:prism"><path d="M${P.map(q => q.join(',')).join(' L')} Z" style="fill:url(#${id}-glass);stroke:${ink}" stroke-width="1.4"/>${tx(280, cy + 56, 'prism', { size: 19, anchor: 'middle' })}</g>`;
            // film, tilted like the book's
            const fx = 430, fy = cy - 30;
            g += `<g data-figpart="${id}:film"><path d="M${fx},${fy - 30} l26,-12 v80 l-26,12 z" style="fill:#F4F2EE;stroke:${ink}" stroke-width="1.3"/>${tx(fx + 14, fy - 50, 'film', { size: 19, anchor: 'middle' })}</g>`;
            // light in: source → slit → prism
            const inEnd = lerp(90, 270, phase(0, 0.3));
            g += `<line x1="${em ? 100 : 84}" y1="${cy}" x2="${num(inEnd, 1)}" y2="${cy}" style="stroke:#F2C230" stroke-width="5" stroke-linecap="round" opacity=".85"/>`;
            // rays out of the prism to the film, fanned by the (exaggerated) deviation
            // more deviation = bent further towards the prism's base (down): red lands highest on the film, violet lowest
            const f = phase(0.3, 0.65), dRed = deviation(750), dVio = deviation(380);
            const rayTo = nm => { const yEnd = fy - 22 + (deviation(nm) - dRed) / (dVio - dRed) * 62; return [lerp(296, fx + 8, f), lerp(cy + 2, yEnd, f)]; };
            const raySet = em ? lines.map(l => [l.nm, l.colour, l.strength]) : Array.from({ length: 38 }, (_, i) => { const nm = 380 + i * 10; return [nm, SCI.wavelengthColour(nm), 1]; });
            if (f > 0) raySet.forEach(([nm, col, st]) => { const [x2, y2] = rayTo(nm); g += `<line x1="296" y1="${cy + 2}" x2="${num(x2, 1)}" y2="${num(y2, 1)}" style="stroke:${col}" stroke-width="${em ? 2.4 : 2}" opacity="${num(em ? 0.4 + 0.6 * st : 0.5, 2)}"/>`; });
            // the strip
            const sy = cy - 20, shown = phase(0.65, 0.95);
            g += tx(xs + sw / 2, sy - 30, 'increasing wavelength →', { size: 18, anchor: 'middle', color: C.pencil });
            let strip = `<rect x="${xs}" y="${sy}" width="${sw}" height="${sh}" style="fill:#0E0E12"/>`;
            if (!em) for (let nm = nm0; nm < nm1; nm += 2) strip += `<rect x="${num(X(nm), 1)}" y="${sy}" width="${num(X(nm + 2) - X(nm) + 0.5, 2)}" height="${sh}" style="fill:${SCI.wavelengthColour(nm)};opacity:${num(shown, 2)}"/>`;
            lines.forEach((l, i) => {
                const x = X(l.nm), isSel = p.selected === i;
                const mark = em ? `<rect x="${num(x - 1.6, 1)}" y="${sy}" width="3.2" height="${sh}" style="fill:${l.colour};opacity:${num(shown * (0.35 + 0.65 * l.strength), 2)}"/>`
                    : `<rect x="${num(x - 1.4, 1)}" y="${sy}" width="2.8" height="${sh}" style="fill:#0E0E12;opacity:${num(shown, 2)}"/>`;
                const act = ` data-act="line:${i}" tabindex="0" role="button" aria-label="line at ${Math.round(l.nm)} nm" style="cursor:pointer"`;
                strip += `<g${act}><rect x="${num(x - 7, 1)}" y="${sy - 4}" width="14" height="${sh + 8}" style="fill:transparent"/>${mark}${isSel ? `<rect x="${num(x - 5, 1)}" y="${sy - 4}" width="10" height="${sh + 8}" style="fill:none;stroke:${C.val}" stroke-width="2"/>` : ''}</g>`;
            });
            strip += `<rect x="${xs}" y="${sy}" width="${sw}" height="${sh}" style="fill:none;stroke:${ink}" stroke-width="1"/>`;
            [400, 500, 600, 700].forEach(nm => { strip += line(X(nm), sy + sh, X(nm), sy + sh + 5, C.pencil, 1) + tx(X(nm), sy + sh + 22, String(nm), { size: 17, anchor: 'middle', color: C.pencil }); });
            if (p.values !== false && shown > 0.5) lines.filter(l => l.strength > 0.3).forEach(l => { strip += tx(X(l.nm), sy - 6, String(Math.round(l.nm)), { size: 16, anchor: 'middle', color: C.ink }); });
            g += `<g data-figpart="${id}:${kind}_spectrum">${strip}</g>` + tx(xs + sw / 2, sy + sh + 46, em ? 'Emission spectrum (nm)' : 'Absorption spectrum (nm)', { size: 19, anchor: 'middle' });
            s += g;
        });
        s += tx(W - 10, H - 6, 'prism fan widened ×8 for clarity (real spread about 1.4°)', { size: 16, anchor: 'end', color: C.pencil });
        if (sel) {
            // which jump made the tapped line: a small level ladder
            const y0 = 30 + rows.length * rowH, Z = LINE_SPECIES[sp], top = y0 + 6, bot = y0 + 120, xL = 520, xR = 700;
            const yy = n => top + (HY.energy(n, Z).eV / HY.energy(1, Z).eV) * (bot - top) * 2.6 - 0;
            const lvl = n => Math.min(bot, yy(n));
            let g = '';
            for (let n = 2; n <= Math.max(7, sel.n_upper); n++) g += line(xL, lvl(n), xR, lvl(n), C.pencil, n === sel.n_upper || n === sel.n_lower ? 1.6 : 0.8) + (n <= 4 || n === sel.n_upper ? tx(xR + 6, lvl(n) + 4, `n = ${n}`, { size: 11, color: C.pencil }) : '');
            const up = setup === 'absorption', ya = lvl(up ? sel.n_lower : sel.n_upper), yb = lvl(up ? sel.n_upper : sel.n_lower), dir = up ? -1 : 1;
            g += `<line x1="610" y1="${num(ya, 1)}" x2="610" y2="${num(yb - dir * 3, 1)}" style="stroke:${sel.colour}" stroke-width="3"/>`;
            g += `<path d="M604,${num(yb - dir * 9, 1)} L610,${num(yb - dir, 1)} L616,${num(yb - dir * 9, 1)}" style="fill:${sel.colour}"/>`;
            g += tx(30, y0 + 40, `${Math.round(sel.nm * 10) / 10} nm: the jump n = ${setup === 'absorption' ? `${sel.n_lower} → ${sel.n_upper}` : `${sel.n_upper} → ${sel.n_lower}`} (${sel.series} series)`, { size: 16, weight: 700 });
            g += tx(30, y0 + 64, setup === 'absorption' ? 'In absorption the same jump runs upwards: the atom takes this photon out of the white light.' : 'Every atom making this jump gives out a photon of exactly this wavelength.', { size: 14 });
            s += `<g data-figpart="${id}:jump">${g}</g>`;
        }
        return svgWrap(id, W, H, s, label || `Atomic ${setup === 'both' ? 'emission and absorption' : setup} spectra of ${SPECIES_NAME[sp]}`);
    }
    F.register('line_spectrum', {
        title: 'Line spectra: emission and absorption through a slit and prism (NCERT Fig 2.10)',
        use_when: 'Emission spectrum (excited atoms give bright lines), absorption spectrum (white light through a gas: dark lines at '
            + 'the same wavelengths, the "photographic negative"), how a prism spreads light (shorter wavelengths bend more), '
            + 'line spectra as fingerprints. Lines computed for hydrogen and hydrogen-like ions; tap a line to see the jump that '
            + 'made it; Play sends the light through.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            setup: { type: 'string', enum: ['both', 'emission', 'absorption'], desc: '"both" as in the book (default)' },
            species: { type: 'string', enum: Object.keys(LINE_SPECIES), desc: 'whose lines: H (default), He+, Li2+' },
            absorb: { type: 'number', min: 0, max: 1, desc: 'one setup with a switch: 0 emission, 1 absorption (a slider; overrides setup)' },
            selected: { type: 'number', min: 0, desc: 'index of the tapped line (set by a tap): shows the jump that made it' },
            values: { type: 'boolean', desc: 'false hides the wavelength numbers (for a question)' },
            at: { type: 'number', min: 0, desc: 'time when played, s: the light goes through the slit and prism and the lines appear' }
        },
        parts: 'excited_sample, white_light, absorbing_sample, slit, prism, film, emission_spectrum, absorption_spectrum, jump',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (p.selected != null && (!Number.isInteger(p.selected) || p.selected >= linesOf(p.species || 'H').length)) errs.push('selected must be the index of a visible line');
            return errs;
        },
        controls(p) { return p.absorb != null ? [{ param: 'absorb', label: 'spectrum', min: 0, max: 1, step: 1, names: ['emission', 'absorption'] }] : []; },
        animate: { param: 'at', end: () => LS_PLAY, label: 't' },
        act(p, action) {
            const m = /^line:(\d+)$/.exec(action || '');
            if (!m) return null;
            const i = +m[1];
            return Object.assign({}, p, { selected: p.selected === i ? null : i });
        },
        compute(p) {
            const sp = p.species || 'H', lines = linesOf(sp);
            return { species: sp, lines: lines.map(l => ({ nm: Math.round(l.nm * 10) / 10, jump: `${l.n_upper} → ${l.n_lower}`, series: l.series, colour: colourName(l.nm) })),
                prism: { glass: 'BK7, 60°, minimum deviation', deviation_656nm_deg: Math.round(deviation(656.3) * 100) / 100, deviation_410nm_deg: Math.round(deviation(410.2) * 100) / 100 },
                selected: p.selected != null && lines[p.selected] ? { nm: lines[p.selected].nm, jump: (p.absorb === 1 || (p.absorb == null && p.setup === 'absorption'))
                    ? `${lines[p.selected].n_lower} → ${lines[p.selected].n_upper} (absorbed)` : `${lines[p.selected].n_upper} → ${lines[p.selected].n_lower}` } : null };
        },
        readout(p) {
            const c = this.compute(p);
            const rows = [['visible lines', c.lines.slice().reverse().slice(0, 5).map(l => `${Math.round(l.nm)}`).join(', ') + ' nm …'],
                ['prism bends', `656 nm by ${c.prism.deviation_656nm_deg}°, 410 nm by ${c.prism.deviation_410nm_deg}°: violet most`]];
            if (c.selected) rows.push(['tapped line', `${Math.round(c.selected.nm)} nm from the jump ${c.selected.jump}`, 'good']);
            else rows.push(['try', 'tap a line in a spectrum']);
            return rows;
        },
        render: renderLineSpectrum
    });

    /* ================================================================ RADIAL PLOTS (NCERT Fig 2.12)
       ψ(r), ψ²(r) and the radial probability 4πr²ψ² of a hydrogen orbital, from the real wave function (QXFigures.sci.H),
       in nm units: ψ₁ₛ(0) = 1/√(π a₀³) = 46.4 nm⁻³ᐟ², ψ₁ₛ²(0) = 2150 nm⁻³. For l > 0, ψ is taken along the lobe's axis.
       The "why" marks: where ψ changes sign, ψ² is zero — a radial node, n − l − 1 of them. */
    const A0 = SCI.K.a0_nm;
    const RP_NAMES = { psi: 'ψ(r)', psi2: 'ψ²(r)', radial: '4πr²ψ²(r)' };
    const RP_UNITS = { psi: 'nm⁻³ᐟ²', psi2: 'nm⁻³', radial: 'nm⁻¹' };
    const AXIS_OF = { s: [0, 0, 1], pz: [0, 0, 1], px: [1, 0, 0], py: [0, 1, 0], dz2: [0, 0, 1] };
    function rpValue(orb, q, r_nm) {
        const o = HY.parseOrbital(orb), ax = AXIS_OF[o.shape] || [0, 0, 1], ra = r_nm / A0;
        // ψ along the axis (for s, any direction); for d orbitals other than dz2 along the first lobe direction
        const dir = o.shape === 'dxy' ? [Math.SQRT1_2, Math.SQRT1_2, 0] : o.shape === 'dxz' ? [Math.SQRT1_2, 0, Math.SQRT1_2] : o.shape === 'dyz' ? [0, Math.SQRT1_2, Math.SQRT1_2]
            : o.shape === 'dx2-y2' ? [1, 0, 0] : ax;
        const psi = HY.psi(o, dir[0] * ra, dir[1] * ra, dir[2] * ra) * Math.pow(A0, -1.5);
        if (q === 'psi') return psi;
        if (q === 'psi2') return psi * psi;
        const R = HY.R(o.n, o.l, ra) * Math.pow(A0, -1.5);                          // radial probability uses R only
        return r_nm * r_nm * R * R;                                                 // P(r) = r²R² (= 4πr²ψ² for s), ∫P dr = 1
    }
    const niceStep = span => { const raw = span / 4, mag = Math.pow(10, Math.floor(Math.log10(raw))); return [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => s >= raw); };
    function rpPanel(id, orb, q, x0, y0, w, h, o = {}) {
        const rmax = o.rmax || 1, N = 400, vals = [];
        for (let i = 0; i <= N; i++) { const r = rmax * i / N; vals.push([r, rpValue(orb, q, Math.max(r, 1e-6))]); }
        let lo = Math.min(0, ...vals.map(v => v[1])), hi = Math.max(...vals.map(v => v[1]));
        const top = hi, cut = o.cap != null && o.cap < hi;                       // zoom: the axis stops at cap, the curve runs off the top
        if (cut) hi = o.cap;
        const step = niceStep(hi - lo);
        lo = Math.floor(lo / step) * step; hi = Math.ceil(hi / step) * step;
        const X = r => x0 + r / rmax * w, Y = v => y0 + h - (v - lo) / (hi - lo) * h;
        let s = line(x0, y0 + h, x0, y0, C.ink, 1.4) + line(x0, Y(0), x0 + w, Y(0), C.ink, 1.4);
        for (let v = lo; v <= hi + 1e-9; v += step) s += line(x0 - 5, Y(v), x0, Y(v), C.ink, 1) + tx(x0 - 8, Y(v) + 4, minus(String(+v.toFixed(6))), { size: 12, anchor: 'end' });
        const rs = niceStep(rmax);
        for (let r = 0; r <= rmax + 1e-9; r += rs) s += line(X(r), Y(0), X(r), Y(0) + 5, C.ink, 1) + tx(X(r), Math.max(Y(0), y0 + h) + 18, String(+r.toFixed(3)), { size: 12, anchor: 'middle' });
        s += tx(x0 + w / 2, y0 + h + 38, 'r (nm)', { size: 14, anchor: 'middle' });
        s += `<text transform="translate(${x0 - 46} ${y0 + h / 2}) rotate(-90)" font-size="14" text-anchor="middle" style="fill:${C.ink}">${esc(RP_NAMES[q])}${o.units ? ` (${RP_UNITS[q]})` : ''}</text>`;
        const d = vals.map(([r, v], i) => `${i ? 'L' : 'M'}${num(X(r), 1)},${num(Y(Math.max(lo, Math.min(hi, v))), 1)}`).join(' ');
        s += `<path d="${d}" style="fill:none;stroke:var(--red, #D7263D)" stroke-width="2.8"/>`;
        if (cut) {   // a break mark on the axis and the true value at r = 0, so the zoom is never mistaken for the real height
            s += `<path d="M${x0 - 7},${y0 + 10} l14,-5 M${x0 - 7},${y0 + 16} l14,-5" style="stroke:${C.ink}" stroke-width="1.4"/>`
                + tx(x0 + 10, y0 + 4, `↑ goes up to ${Math.round(top)} at r = 0 (zoomed ×${Math.round(top / hi)})`, { size: 12, color: C.pencil });
        }
        // the "why": nodes (ψ changes sign, ψ² touches zero); the most probable radius for 4πr²ψ²
        if (o.why) {
            const o2 = HY.parseOrbital(orb);
            HY.radialNodes(o2.n, o2.l).map(a => a * A0).filter(r => r < rmax).forEach((r, k) => {
                s += line(X(r), y0, X(r), y0 + h, C.pencil, 1, '4 3') + circle(X(r), Y(0), 4, C.paper, C.ink, 1.5) + tx(X(r) + 4, y0 + 12 + k * 15, `node ${Math.round(r * 1000)} pm`, { size: 11, color: C.pencil });
            });
            if (q === 'radial') { const pk = vals.reduce((a, b) => (b[1] > a[1] ? b : a)); s += circle(X(pk[0]), Y(pk[1]), 4, C.val) + tx(X(pk[0]) + 6, Y(pk[1]) - 6, `most likely r = ${Math.round(pk[0] * 1000)} pm`, { size: 12, color: C.val }); }
        }
        return `<g data-figpart="${id}:${orb}-${q}">${s}</g>`;
    }
    F.register('radial_plot', {
        title: 'Hydrogen orbital: ψ(r), ψ²(r) and radial probability against distance r',
        use_when: 'NCERT Fig 2.12 (ψ and ψ² for 1s and 2s): the wave function and probability density against r, from the real '
            + 'hydrogen functions (nm units). To understand them: pick n and l (sliders), switch to the radial probability '
            + '4πr²ψ² (1s peaks at a₀ = 52.9 pm), mark the nodes — ψ changes sign, ψ² is zero, n − l − 1 of them.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            orbitals: { type: 'array', desc: 'orbitals as columns, e.g. ["1s","2s"] (default, as in the book); "2pz", "3dz2" …' },
            quantities: { type: 'array', items: { enum: ['psi', 'psi2', 'radial'] }, desc: 'rows: "psi", "psi2", "radial" (default ["psi","psi2"])' },
            n: { type: 'number', min: 1, max: 5, desc: 'one orbital by sliders: n (with l)' },
            l: { type: 'number', min: 0, max: 3, desc: 'one orbital by sliders: l (s, p, d, f along the lobe axis)' },
            rmax_nm: { type: 'number', min: 0.1, max: 4, desc: 'right end of the r axis, nm (default 1, as in the book)' },
            why: { type: 'boolean', desc: 'mark the nodes (and the most likely r on 4πr²ψ²)' },
            units: { type: 'boolean', desc: 'write the units on the ψ axes (default true)' },
            zoom: { type: 'object', desc: 'cut a panel\'s y axis to show small features, e.g. {"2s-psi2": 30} (the curve runs off the top, marked with its true value)' }
        },
        parts: '<orbital>-<quantity> for each panel, e.g. 1s-psi, 2s-psi2',
        example: {},
        validate(p) {
            const e = checkParams(this.params, p);
            (p.orbitals || []).forEach(o => { try { HY.parseOrbital(o); } catch (x) { e.push(x.message); } });
            if (p.n != null && (p.l == null || !Number.isInteger(p.n) || !Number.isInteger(p.l))) e.push('n and l are whole numbers, given together');
            if (p.n != null && p.l != null && p.l >= p.n) e.push('l must be less than n');
            return e;
        },
        controls: p => (p.n != null ? [{ param: 'n', label: 'n', min: 1, max: 5, step: 1 }, { param: 'l', label: 'l (0 s, 1 p, 2 d)', min: 0, max: 2, step: 1 }] : []),
        compute(p) {
            const orbs = p.n != null ? [`${p.n}${'spdf'[Math.min(p.l, p.n - 1)]}${p.l === 1 ? 'z' : p.l === 2 ? 'z2' : p.l === 3 ? 'z3' : ''}`] : (p.orbitals || ['1s', '2s']);
            return { orbitals: orbs.map(o => { const q = HY.parseOrbital(o); return { orbital: o, psi0_nm: q.l ? 0 : rpValue(o, 'psi', 1e-9), radial_nodes_pm: HY.radialNodes(q.n, q.l).map(a => Math.round(a * A0 * 1000 * 10) / 10), angular_nodes: q.l, total_nodes: q.n - 1 }; }) };
        },
        readout(p) {
            return this.compute(p).orbitals.flatMap(o => [[`${o.orbital}: radial nodes`, o.radial_nodes_pm.length ? o.radial_nodes_pm.map(r => `${r} pm`).join(', ') : 'none'],
                [`${o.orbital}: nodes`, `${o.radial_nodes_pm.length} radial + ${o.angular_nodes} angular = n − 1 = ${o.total_nodes}`]]);
        },
        render(p, id, label) {
            const valid = p.n != null && p.l != null && p.l < p.n;
            const orbs = valid ? this.compute(p).orbitals.map(o => o.orbital) : (p.orbitals || ['1s', '2s']), qs = p.quantities || (valid ? ['psi', 'psi2', 'radial'] : ['psi', 'psi2']);
            const rmax = p.rmax_nm || (valid ? Math.max(1, 0.12 * p.n * p.n + 0.2) : 1);
            const pw = 250, ph = 150, gx = 110, gy = 80;
            // the book: orbitals across, quantities down; one orbital: its quantities side by side
            const cells = [];
            if (orbs.length === 1) qs.forEach((q, i) => cells.push([orbs[0], q, i, 0, `(${'abc'[i]})`]));
            else qs.forEach((q, j) => orbs.forEach((o, i) => cells.push([o, q, i, j, i === 0 ? `(${'abc'[j]})` : null])));
            const cols = Math.max(...cells.map(c => c[2])) + 1, rows = Math.max(...cells.map(c => c[3])) + 1;
            const W = 70 + cols * (pw + gx), H = 30 + rows * (ph + gy);
            let s = '';
            cells.forEach(([o, q, i, j, tag]) => {
                const x = 90 + i * (pw + gx), y = 30 + j * (ph + gy);
                s += rpPanel(id, o, q, x, y, pw, ph, { rmax, why: p.why, units: p.units !== false, cap: (p.zoom || {})[`${o}-${q}`] });
                if (tag) s += tx(x - 76, y + 10, tag, { size: 16 });
                if (j === 0 && (orbs.length > 1 || i === 0)) s += tx(x + pw - 4, y - 4, o, { size: 16, anchor: 'end', weight: 700 });
            });
            return svgWrap(id, W, H, s, label || `ψ and ψ² for ${orbs.join(' and ')}`);
        }
    });

    /* ================================================================ 3D ORBITALS (NCERT Figs 2.13, 2.14, 2.15)
       The boundary surface is the level of |ψ| that holds 90% of the probability, found from the real hydrogen ψ on a
       grid; marching tetrahedra turn it into triangles, each shaded from the field's gradient (so the surface looks smooth
       on a coarse grid) and drawn back to front. Plain SVG, so it renders anywhere, also in Node. "phase" colours each
       lobe by the sign of ψ (the nodal planes appear between colours); "dots" is the book's density plot: a slice through
       the nucleus with dots placed in proportion to ψ² (fixed seed). */
    const ORB_CACHE = {};
    function orbitalMesh(name, N = 30) {
        const key = `${name}/${N}`;
        if (ORB_CACHE[key]) return ORB_CACHE[key];
        const o = HY.parseOrbital(name), Lh = 1.5 * o.n * o.n + 2 * o.n + 3;       // half the box, in a0
        const f = (x, y, z) => HY.psi(o, x, y, z), h = 2 * Lh / N, at = i => -Lh + i * h;
        const V = new Float64Array((N + 1) ** 3), idx = (i, j, k) => (i * (N + 1) + j) * (N + 1) + k;
        for (let i = 0; i <= N; i++) for (let j = 0; j <= N; j++) for (let k = 0; k <= N; k++) V[idx(i, j, k)] = Math.abs(f(at(i), at(j), at(k)));
        // the 90% level: densities at cell centres, largest first, until 90% of the total is inside
        const dens = [];
        let total = 0;
        for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) for (let k = 0; k < N; k++) { const v = f(at(i) + h / 2, at(j) + h / 2, at(k) + h / 2), d = v * v; dens.push(d); total += d; }
        dens.sort((a, b) => b - a);
        let acc = 0, iso2 = dens[0];
        for (const d of dens) { acc += d; if (acc >= 0.9 * total) { iso2 = d; break; } }
        const iso = Math.sqrt(iso2);
        // marching tetrahedra (6 per cube, sharing the 0–6 diagonal)
        const C = [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]];
        const TETS = [[0, 5, 1, 6], [0, 1, 2, 6], [0, 2, 3, 6], [0, 3, 7, 6], [0, 7, 4, 6], [0, 4, 5, 6]];
        const tris = [];
        const lerpP = (p, q, vp, vq) => { const t = (iso - vp) / (vq - vp); return [p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]), p[2] + t * (q[2] - p[2])]; };
        for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) for (let k = 0; k < N; k++) {
            const P = C.map(c => [at(i + c[0]), at(j + c[1]), at(k + c[2])]), v = C.map(c => V[idx(i + c[0], j + c[1], k + c[2])]);
            if (v.every(x => x < iso) || v.every(x => x >= iso)) continue;
            TETS.forEach(t => {
                const ins = t.filter(a => v[a] >= iso), out = t.filter(a => v[a] < iso);
                if (!ins.length || !out.length) return;
                const e = (a, b) => lerpP(P[a], P[b], v[a], v[b]);
                if (ins.length === 1) tris.push([e(ins[0], out[0]), e(ins[0], out[1]), e(ins[0], out[2])]);
                else if (ins.length === 3) tris.push([e(out[0], ins[0]), e(out[0], ins[1]), e(out[0], ins[2])]);
                else { const a = e(ins[0], out[0]), b = e(ins[0], out[1]), c = e(ins[1], out[1]), d = e(ins[1], out[0]); tris.push([a, b, c], [a, c, d]); }
            });
        }
        // outward normal from the gradient of |ψ| at the centroid, and the sign of ψ there
        const g = 1e-3 * Lh;
        const mesh = tris.map(t => {
            const c = [(t[0][0] + t[1][0] + t[2][0]) / 3, (t[0][1] + t[1][1] + t[2][1]) / 3, (t[0][2] + t[1][2] + t[2][2]) / 3];
            const a = (x, y, z) => Math.abs(f(x, y, z));
            let n = [a(c[0] + g, c[1], c[2]) - a(c[0] - g, c[1], c[2]), a(c[0], c[1] + g, c[2]) - a(c[0], c[1] - g, c[2]), a(c[0], c[1], c[2] + g) - a(c[0], c[1], c[2] - g)].map(x => -x);
            const m = Math.hypot(...n) || 1;
            return { p: t, c, n: n.map(x => x / m), sign: f(...c) >= 0 ? 1 : -1 };
        });
        const extent = Math.max(...tris.flat().map(q => Math.hypot(...q)), 1);
        // shells inside the outermost radial node are enclosed by the outer surface: never seen, so not kept
        const nodes = HY.radialNodes(o.n, o.l), inner = nodes.length ? nodes[nodes.length - 1] : 0;
        const kept = mesh.filter(t => Math.hypot(...t.c) > inner);
        return (ORB_CACHE[key] = { orbital: name, o, iso, mesh: kept, Lh, extent_a0: extent });
    }
    const ORB_COL = { pink: [236, 120, 178], grey: [150, 150, 150], plus: [222, 86, 96], minus: [70, 132, 220] };
    function renderOrbital(p, id, label, size = 360) {
        const M = orbitalMesh(p.orbital, p.grid || 30), view = p.view || 'surface';
        const yaw = ((p.turn != null ? p.turn : -35) + (p.at != null ? p.at * 45 : 0)) * Math.PI / 180, pitch = (p.tilt != null ? p.tilt : 18) * Math.PI / 180;
        const span = p.extent_pm ? p.extent_pm / 1000 / SCI.K.a0_nm : M.extent_a0;   // a shared scale makes sizes comparable (1s vs 2s)
        const S = size / 2 / (span * 1.25), cx = size / 2, cy = size / 2 + 6;
        const rot = q => { const x1 = q[0] * Math.cos(yaw) - q[1] * Math.sin(yaw), y1 = q[0] * Math.sin(yaw) + q[1] * Math.cos(yaw);
            const y2 = y1 * Math.cos(pitch) - q[2] * Math.sin(pitch), z2 = y1 * Math.sin(pitch) + q[2] * Math.cos(pitch); return [x1, y2, z2]; };   // y2 = depth (away)
        const scr = q => { const r = rot(q); return [cx + r[0] * S, cy - r[2] * S, r[1]]; };
        const items = [];
        // the axes, cut into short pieces so the surface can hide the parts behind it
        const AX = M.extent_a0 * 1.15, axes = { x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1] };
        Object.entries(axes).forEach(([nm, d]) => {
            for (let k = -10; k < 10; k++) {
                const a = d.map(v => v * AX * k / 10), b = d.map(v => v * AX * (k + 1) / 10), A = scr(a), B = scr(b);
                items.push({ z: (A[2] + B[2]) / 2, svg: line(A[0], A[1], B[0], B[1], C.ink, 1.2) });
            }
            const E = scr(d.map(v => v * AX * 1.05));
            items.push({ z: E[2] - 1e3, svg: tx(E[0] + 4, E[1] + 6, nm, { size: 24 }) });
        });
        if (view === 'surface') {
            const L = (() => { const v = [-0.45, -0.7, 0.55], m = Math.hypot(...v); return v.map(x => x / m); })();   // light from upper-left, front
            const colour = p.colour || 'pink';
            M.mesh.forEach(t => {
                const P3 = t.p.map(scr), nr = rot(t.n);
                const ndl = Math.max(0, nr[0] * L[0] + nr[1] * L[1] + nr[2] * L[2]);   // L points to the light: left, towards the viewer, up
                if (nr[1] > 0.05) return;                                         // facing away: hidden by the front of the surface
                const base = ORB_COL[colour === 'phase' ? (t.sign > 0 ? 'plus' : 'minus') : colour];
                const k = 0.5 + 0.62 * ndl, spec = Math.pow(ndl, 12) * 110;
                const col = '#' + base.map(c => Math.min(255, Math.round(c * k + spec)).toString(16).padStart(2, '0')).join('');
                const d = 'M' + P3.map(q => `${Math.round(q[0])} ${Math.round(q[1])}`).join('L');
                items.push({ z: (P3[0][2] + P3[1][2] + P3[2][2]) / 3, svg: `<path d="${d}" fill="${col}" stroke="${col}"/>` });   // same-colour stroke closes the seams
            });
        }
        items.sort((a, b) => b.z - a.z);                                          // far first
        let s = `<g stroke-width="0.9" stroke-linejoin="round">${items.map(i => i.svg).join('')}</g>`;
        if (view === 'dots') s = renderDots(M, size, p) ;
        const sub = (p.orbital.slice(2) || '').replace('x2-y2', 'x²−y²').replace(/z2$/, 'z²').replace('z3', 'z³');
        const title = p.title !== false ? `<text x="12" y="32" font-size="28" font-weight="700" style="fill:var(--red, #C0392B)">${esc(p.orbital.slice(0, 2))}${sub ? `<tspan dy="7" font-size="20">${esc(sub)}</tspan>` : ''}</text>` : '';
        return `<g data-figpart="${id}:${p.orbital}">${s}${title}</g>`;
    }
    // Fig 2.13 a: a slice through the nucleus, dots in proportion to ψ² there, and the 90% boundary for s orbitals
    function renderDots(M, size, p) {
        const o = M.o, Lv = (p.extent_pm ? p.extent_pm / 1000 / SCI.K.a0_nm : M.extent_a0) * 1.25, S = size / 2 / Lv, cx = size / 2, cy = size / 2 + 6;
        const rnd = prng(12345 + o.n * 97 + o.l * 7);
        let pmax = 0;
        for (let i = 0; i < 4000; i++) { const x = (rnd() * 2 - 1) * Lv, z = (rnd() * 2 - 1) * Lv, v = HY.psi(o, x, 0, z) ** 2; if (v > pmax) pmax = v; }
        pmax = Math.max(pmax, HY.psi(o, 0, 0, 1e-6) ** 2);
        let s = '', n = 0, tries = 0;
        const want = p.dots || 2600;
        while (n < want && tries < want * 400) {
            tries++;
            const x = (rnd() * 2 - 1) * Lv, z = (rnd() * 2 - 1) * Lv, v = HY.psi(o, x, 0, z) ** 2;
            if (rnd() * pmax < v) { s += `<circle cx="${num(cx + x * S, 1)}" cy="${num(cy - z * S, 1)}" r="0.9" style="fill:#555"/>`; n++; }
        }
        if (o.l === 0) {          // the boundary circle: where |ψ| equals the 90% level, outermost crossing
            let r = M.extent_a0;
            for (let rr = M.extent_a0 * 1.2; rr > 0; rr -= 0.01) { if (Math.abs(HY.psi(o, rr, 0, 0)) >= M.iso) { r = rr; break; } }
            s += circle(cx, cy, r * S, 'none', C.ink, 1.6);
        }
        return s;
    }
    F.register('orbital_3d', {
        title: '3D orbital: the 90% boundary surface of a hydrogen orbital (or its dot-density slice)',
        use_when: 'NCERT Figs 2.13 (1s, 2s dot density and boundary surfaces), 2.14 (2pₓ, 2pᵧ, 2p_z), 2.15 (the five 3d): shapes '
            + 'computed from the real wave functions. Use panels for several orbitals. To understand them: turn and tilt '
            + '(sliders) or Play to spin; "phase" colours lobes by the sign of ψ so the nodal planes show; the readout counts '
            + 'radial and angular nodes and the size.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            orbital: { type: 'string', required: true, desc: 'e.g. "1s", "2s", "2px", "2pz", "3dxy", "3dz2", "3dx2-y2", "4fxyz"' },
            view: { type: 'string', enum: ['surface', 'dots'], desc: '"surface" the 90% boundary surface (default); "dots" a density slice (Fig 2.13 a)' },
            colour: { type: 'string', enum: ['pink', 'grey', 'phase'], desc: '"pink" as Figs 2.14–2.15 (default), "grey" as Fig 2.13 b, "phase": + and − lobes in two colours' },
            turn: { type: 'number', min: -360, max: 360, desc: 'turn about z, degrees (a slider; default −35)' },
            tilt: { type: 'number', min: -90, max: 90, desc: 'tilt towards the viewer, degrees (a slider; default 18)' },
            grid: { type: 'number', min: 16, max: 64, desc: 'grid cells per side (default 30): finer is smoother and slower' },
            extent_pm: { type: 'number', min: 50, max: 5000, desc: 'half-width of the view, pm: give panels the same value to compare sizes (1s vs 2s)' },
            title: { type: 'boolean', desc: 'false hides the orbital name' },
            at: { type: 'number', min: 0, desc: 'time when played: the orbital spins' }
        },
        parts: '<orbital> (the surface)',
        example: { orbital: '2pz' },
        validate(p) {
            const e = checkParams(this.params, p);
            try { HY.parseOrbital(p.orbital); } catch (x) { e.push(x.message); }
            return e;
        },
        controls: p => (p.turn != null || p.tilt != null ? [{ param: 'turn', label: 'turn', min: -180, max: 180, step: 5, unit: '°' }, { param: 'tilt', label: 'tilt', min: -80, max: 80, step: 5, unit: '°' }] : []),
        animate: { param: 'at', end: () => 8, label: 't' },
        compute(p) {
            const M = orbitalMesh(p.orbital, p.grid || 30), o = M.o;
            const planes = { px: 'yz', py: 'xz', pz: 'xy', dxy: 'xz and yz', dxz: 'xy and yz', dyz: 'xy and xz', 'dx2-y2': 'the planes x = ±y', dz2: 'two cones (54.7° from z)' };
            return { orbital: p.orbital, n: o.n, l: o.l, radial_nodes: o.n - o.l - 1, angular_nodes: o.l, nodal_planes: planes[o.shape] || (o.l ? `${o.l} angular nodes` : 'none'),
                boundary_90_pm: Math.round(M.extent_a0 * SCI.K.a0_nm * 1000), triangles: M.mesh.length };
        },
        readout(p) {
            const c = this.compute(p);
            return [['n, l', `${c.n}, ${c.l}`], ['nodes', `${c.radial_nodes} radial + ${c.angular_nodes} angular = ${c.n - 1}`], ['angular nodes lie in', c.nodal_planes],
                ['90% surface reaches', `${c.boundary_90_pm} pm from the nucleus`]];
        },
        render(p, id, label) {
            const size = 380;
            return svgWrap(id, size, size + 12, renderOrbital(p, id, label, size), label || `${p.orbital} orbital, boundary surface`);
        }
    });

    /* ================================================================ tool: orbital_lab (NCERT Figs 2.13–2.15, explained)
       The book draws the shapes; this tool shows WHY they look like that, from the same hydrogen ψ:
         boundary  (Fig 2.13) one s orbital three ways, linked by one "enclose" slider: the dot picture (3-D samples of
                   ψ², a thin slice through the nucleus), the radial probability 4πr²ψ² with the area under it up to r
                   shaded, and the boundary sphere of that radius cut open. At 90 % the circle on the dots is the book's
                   boundary surface; towards 100 % the radius runs away (ψ² never reaches zero). n = 1–3 shows the
                   n − 1 radial nodes (empty rings in the dots, zeros of the curve) and the growth 1s < 2s < 3s.
         p         (Fig 2.14) a 2p orbital with its nodal plane drawn between the lobes (the far lobe, the plane, then
                   the near lobe), a slice coloured by the sign of ψ with the 90 % outline and the node line, and a
                   probe at an angle θ from the lobe axis: ψ ∝ cos θ, ψ² ∝ cos²θ. "all": the three densities add up to
                   the same value in every direction (Unsöld), so a full p subshell is spherical.
         d         (Fig 2.15) a 3d orbital with its two nodal planes (or, for d_z², the two cones at 54.7°), its slice
                   in the plane of its lobes, and the two families: lobes between the axes (xy, yz, xz) or on them
                   (x² − y², z²).
       The s spheres here enclose the stated share of the probability (cumulative ∫₀ʳ R²r² dr); orbital_3d's surfaces
       are surfaces of constant |ψ| holding 90 % (the same sphere for 1s). */
    const LAB_PROB = {};
    function sProb(n) {                                             // cumulative radial probability of ns, r in a0
        if (LAB_PROB[n]) return LAB_PROB[n];
        const top = 6 * n * n + 14, h = 0.004 * n, rs = [0], P = [0];
        let acc = 0, prev = 0;
        for (let r = h; r <= top; r += h) { const f = HY.R(n, 0, r) ** 2 * r * r; acc += (prev + f) / 2 * h; prev = f; rs.push(r); P.push(acc); }
        return (LAB_PROB[n] = { rs, P, total: acc });
    }
    function sRadius(n, frac) {                                     // radius (a0) holding this share of the probability
        const t = sProb(n), want = frac * t.total;
        for (let i = 1; i < t.P.length; i++) if (t.P[i] >= want) { const k = (want - t.P[i - 1]) / (t.P[i] - t.P[i - 1]); return t.rs[i - 1] + k * (t.rs[i] - t.rs[i - 1]); }
        return t.rs[t.rs.length - 1];
    }
    const LAB_RGB = { base: [252, 250, 244], plus: [214, 69, 69], minus: [52, 114, 201], sum: [46, 140, 96] };
    const rgbHex = c => '#' + c.map(v => clamp(Math.round(v), 0, 255).toString(16).padStart(2, '0')).join('');
    const mixRGB = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
    // an orbital name with its subscript: 2p + z, 3d + x²−y²
    function orbText(x, y, name, o = {}) {
        const m = /^(\d?[spdf])(.*)$/.exec(name), sub = (m[2] || '').replace('x2-y2', 'x²−y²').replace(/z2$/, 'z²');
        const size = o.size || 16;
        return `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${size}"${o.anchor ? ` text-anchor="${o.anchor}"` : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${o.color || C.ink}">${esc(m[1])}${sub ? `<tspan dy="${num(size * 0.28, 1)}" font-size="${num(size * 0.72, 1)}">${esc(sub)}</tspan>` : ''}</text>`;
    }
    function labView(turn, tilt, S, cx, cy) {                     // the same projection as renderOrbital
        const yaw = turn * Math.PI / 180, pitch = tilt * Math.PI / 180;
        const rot = q => { const x1 = q[0] * Math.cos(yaw) - q[1] * Math.sin(yaw), y1 = q[0] * Math.sin(yaw) + q[1] * Math.cos(yaw);
            return [x1, y1 * Math.cos(pitch) - q[2] * Math.sin(pitch), y1 * Math.sin(pitch) + q[2] * Math.cos(pitch)]; };   // [1] = depth (away)
        return { rot, scr: q => { const r = rot(q); return [cx + r[0] * S, cy - r[2] * S, r[1]]; } };
    }
    // shaded triangles of a boundary surface, each {z, c (centre), svg}; colourOf(t) → [r, g, b]
    function labMesh(M, V, colourOf) {
        const L = (() => { const v = [-0.45, -0.7, 0.55], m = Math.hypot(...v); return v.map(x => x / m); })();
        const out = [];
        M.mesh.forEach(t => {
            const P3 = t.p.map(V.scr), nr = V.rot(t.n);
            if (nr[1] > 0.05) return;
            const ndl = Math.max(0, nr[0] * L[0] + nr[1] * L[1] + nr[2] * L[2]), k = 0.5 + 0.62 * ndl, spec = Math.pow(ndl, 12) * 110;
            const col = rgbHex(colourOf(t).map(c => Math.min(255, c * k + spec)));
            out.push({ z: (P3[0][2] + P3[1][2] + P3[2][2]) / 3, c: t.c, svg: `<path d="M${P3.map(q => `${Math.round(q[0])} ${Math.round(q[1])}`).join('L')}" fill="${col}" stroke="${col}"/>` });
        });
        return out;
    }
    function labAxes(V, AX) {
        const out = [];
        [['x', [1, 0, 0]], ['y', [0, 1, 0]], ['z', [0, 0, 1]]].forEach(([nm, d]) => {
            for (let k = -10; k < 10; k++) {
                const a = d.map(v => v * AX * k / 10), b = d.map(v => v * AX * (k + 1) / 10), A = V.scr(a), B = V.scr(b);
                out.push({ z: (A[2] + B[2]) / 2, c: a.map((v, i) => (v + b[i]) / 2), svg: line(A[0], A[1], B[0], B[1], C.ink, 1.2) });
            }
            const E = V.scr(d.map(v => v * AX * 1.06));
            out.push({ z: -1e9, c: [0, 0, 0], svg: tx(E[0] + 4, E[1] + 4, nm, { size: 15, weight: 700 }) });
        });
        return out;
    }
    function labPlane(V, nrm, half, label) {                        // a see-through square through the nucleus
        const n = (() => { const m = Math.hypot(...nrm); return nrm.map(v => v / m); })();
        const u0 = Math.abs(n[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0];
        let u = [u0[1] * n[2] - u0[2] * n[1], u0[2] * n[0] - u0[0] * n[2], u0[0] * n[1] - u0[1] * n[0]];
        const um = Math.hypot(...u); u = u.map(v => v / um);
        const v = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]];
        const P = [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([a, b]) => V.scr(u.map((x, i) => (a * x + b * v[i]) * half)));
        const top = P.reduce((a, b) => (b[1] < a[1] ? b : a));
        return `<path d="M${P.map(q => `${num(q[0], 1)} ${num(q[1], 1)}`).join('L')}Z" style="fill:rgba(120,128,148,0.2);stroke:${C.pencil}" stroke-width="1.3" stroke-dasharray="6 4"/>`
            + (label ? tx(top[0] + 6, top[1] - 6, label, { size: 13, color: C.pencil }) : '');
    }
    // a slice through the nucleus coloured by ψ (or by a density), its |ψ| = boundary outline and node lines
    function labSlice(x0, y0, size, L, f, o = {}) {
        const N = 64, h = 2 * L / N, cell = size / N, vals = [];
        let vmax = 0;
        for (let i = 0; i <= N; i++) { vals.push([]); for (let j = 0; j <= N; j++) { const v = f(-L + i * h, L - j * h); vals[i].push(v); vmax = Math.max(vmax, Math.abs(v)); } }
        let s = `<rect x="${x0}" y="${y0}" width="${size}" height="${size}" style="fill:${rgbHex(LAB_RGB.base)};stroke:${C.ink}" stroke-width="1.2"/>`;
        for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
            const v = (vals[i][j] + vals[i + 1][j] + vals[i][j + 1] + vals[i + 1][j + 1]) / 4, t = Math.pow(Math.abs(v) / vmax, 0.55);
            if (t < 0.02) continue;
            const col = rgbHex(mixRGB(LAB_RGB.base, o.density ? LAB_RGB.sum : v >= 0 ? LAB_RGB.plus : LAB_RGB.minus, t));
            s += `<rect x="${num(x0 + i * cell, 2)}" y="${num(y0 + j * cell, 2)}" width="${num(cell + 0.4, 2)}" height="${num(cell + 0.4, 2)}" fill="${col}"/>`;
        }
        if (o.iso) {   // marching squares on |ψ| = the 90 % level: the boundary surface cut through the nucleus
            const g = (i, j) => Math.abs(vals[i][j]) - o.iso, P = (i, j) => [x0 + i * cell, y0 + j * cell];
            let d = '';
            for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
                const c = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]], v = c.map(([a, b]) => g(a, b)), pts = [];
                for (let k = 0; k < 4; k++) { const a = k, b = (k + 1) % 4; if ((v[a] >= 0) !== (v[b] >= 0)) { const t = v[a] / (v[a] - v[b]), A = P(...c[a]), B = P(...c[b]); pts.push([A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])]); } }
                for (let k = 0; k + 1 < pts.length; k += 2) d += `M${num(pts[k][0], 1)} ${num(pts[k][1], 1)}L${num(pts[k + 1][0], 1)} ${num(pts[k + 1][1], 1)}`;
            }
            s += `<path d="${d}" style="fill:none;stroke:${C.ink}" stroke-width="1.6"/>`;
        }
        const cx = x0 + size / 2, cy = y0 + size / 2;
        (o.nodes || []).forEach(([a, b]) => { const m = Math.hypot(a, b), k = size / 2 / m; s += line(cx - a * k, cy + b * k, cx + a * k, cy - b * k, C.ink, 1.6, '7 5'); });
        s += line(x0, cy, x0 + size, cy, C.pencil, 0.8) + line(cx, y0, cx, y0 + size, C.pencil, 0.8) + circle(cx, cy, 3, C.ink);
        if (o.axes) s += tx(x0 + size - 4, cy - 6, o.axes[0], { size: 14, weight: 700, anchor: 'end' }) + tx(cx + 6, y0 + 15, o.axes[1], { size: 14, weight: 700 });
        return s;
    }
    function labChips(x, y, items, on) {                           // tap targets: [[action, name, text?], ...]
        let s = '', xx = x;
        items.forEach(([act, name, text]) => {
            const w = text ? 12 + text.length * 7.6 : 26 + name.replace('x2-y2', 'xxy').length * 8, sel = on === act;
            s += `<g data-act="${esc(act)}" tabindex="0" role="button" aria-pressed="${sel}" style="cursor:pointer"><rect x="${num(xx, 1)}" y="${y}" width="${num(w, 1)}" height="26" rx="13" style="fill:${sel ? 'var(--chem-chip-on, #2B59C3)' : C.paper};stroke:${C.ink}" stroke-width="1.2"/>`
                + (text ? tx(xx + w / 2, y + 18, text, { size: 14, anchor: 'middle', weight: 700, color: sel ? '#fff' : C.ink }) : orbText(xx + w / 2, y + 17, name, { size: 15, anchor: 'middle', weight: 700, color: sel ? '#fff' : C.ink })) + '</g>';
            xx += w + 8;
        });
        return s;
    }
    const P_INFO = { px: { axis: 'x', plane: 'yz', normal: [1, 0, 0], slice: 'xz' }, py: { axis: 'y', plane: 'xz', normal: [0, 1, 0], slice: 'yz' }, pz: { axis: 'z', plane: 'xy', normal: [0, 0, 1], slice: 'xz' } };
    const CONE = Math.atan(Math.SQRT2);                              // 54.74°: where 3cos²θ = 1
    const D_INFO = {
        dxy: { family: 'between', lobes: 'between the x and y axes', nodes: 'the xz and yz planes', planes: [[0, 1, 0], [1, 0, 0]], slice: 'xy', lines: [[1, 0], [0, 1]] },
        dyz: { family: 'between', lobes: 'between the y and z axes', nodes: 'the xy and xz planes', planes: [[0, 0, 1], [0, 1, 0]], slice: 'yz', lines: [[1, 0], [0, 1]] },
        dxz: { family: 'between', lobes: 'between the x and z axes', nodes: 'the xy and yz planes', planes: [[0, 0, 1], [1, 0, 0]], slice: 'xz', lines: [[1, 0], [0, 1]] },
        'dx2-y2': { family: 'on', lobes: 'along the x and y axes', nodes: 'the planes x = y and x = −y', planes: [[1, -1, 0], [1, 1, 0]], slice: 'xy', lines: [[1, 1], [1, -1]], note: 'the same shape as d_xy, turned 45°' },
        dz2: { family: 'on', lobes: 'two big lobes along z (+) and a ring round its middle (−)', nodes: 'two cones, 54.7° from the z axis', cones: true, slice: 'xz', lines: [[Math.sin(CONE), Math.cos(CONE)], [-Math.sin(CONE), Math.cos(CONE)]], note: 'ψ ∝ 3z² − r²: + where z is large, − near the xy plane' }
    };
    const SLICE_AXES = { xy: [[1, 0, 0], [0, 1, 0]], xz: [[1, 0, 0], [0, 0, 1]], yz: [[0, 1, 0], [0, 0, 1]] };
    function labBoundaryFacts(p) {
        const n = p.n || 2, enc = p.enclose != null ? p.enclose : 90, pm = a => Math.round(a * A0 * 1000);
        const t = sProb(n);
        let rpk = 0, fpk = 0;
        t.rs.forEach(r => { const f = HY.R(n, 0, r) ** 2 * r * r; if (f > fpk) { fpk = f; rpk = r; } });
        return { orbital: `${n}s`, n, enclose: enc, r_a0: sRadius(n, enc / 100), r_pm: pm(sRadius(n, enc / 100)), r90_pm: pm(sRadius(n, 0.9)), r99_pm: pm(sRadius(n, 0.99)),
            r999_pm: pm(sRadius(n, 0.999)), nodes_pm: HY.radialNodes(n, 0).map(pm), most_likely_pm: pm(rpk) };
    }
    function renderLabBoundary(p, id) {
        const f = labBoundaryFacts(p), n = f.n, L = sRadius(n, 0.999) * 1.06, R0 = 150, S = R0 / L, nodes = HY.radialNodes(n, 0);
        const T = sProb(n), rnd = prng(4242 + n);
        let s = tx(20, 30, `From dots to a boundary surface: the ${n}s orbital`, { size: 24, weight: 700 })
            + tx(20, 56, `one slider, three pictures: the sphere that holds ${f.enclose.toFixed(1)}% of the electron's probability`, { size: 16, color: C.pencil });
        // (a) dots: 3-D positions sampled from ψ², those in a thin slab through the nucleus, dark inside the sphere
        const A = { cx: 190, cy: 262 }, slab = 0.08 * L, rA = f.r_a0 * S;
        let dots = '', got = 0, tries = 0;
        const draw = (r) => { let lo = 0, hi = T.P.length - 1; const w = r * T.total; while (lo < hi) { const m = (lo + hi) >> 1; if (T.P[m] < w) lo = m + 1; else hi = m; } return T.rs[lo]; };
        while (got < 2200 && tries < 90000) {
            tries++;
            const r = draw(rnd()), z = 2 * rnd() - 1, ph = 2 * Math.PI * rnd(), q = Math.sqrt(1 - z * z), y = r * q * Math.sin(ph);
            if (Math.abs(y) > slab) continue;
            const x = r * q * Math.cos(ph), zz = r * z;
            if (Math.abs(x) > L || Math.abs(zz) > L) continue;
            dots += `<circle cx="${num(A.cx + x * S, 1)}" cy="${num(A.cy - zz * S, 1)}" r="1.2" style="fill:${r <= f.r_a0 ? '#343A52' : '#C4C7D0'}"/>`;
            got++;
        }
        s += `<g data-figpart="${id}:dots">${dots}</g>`;
        nodes.forEach((r, k) => { s += circle(A.cx, A.cy, r * S, 'none', C.green, 1.6, ' stroke-dasharray="5 3"'); if (!k) s += line(A.cx + r * S * 0.71, A.cy + r * S * 0.71, A.cx + 120, A.cy + 128, C.green, 1) + tx(A.cx + 122, A.cy + 140, 'node: no dots', { size: 14, color: C.green }); });
        s += circle(A.cx, A.cy, rA, 'none', C.val, 3) + tx(A.cx, 452, '(a) dots: where the electron was found', { size: 16, anchor: 'middle' })
            + tx(A.cx, 96, `${f.enclose.toFixed(1)}% of the dots are inside the circle`, { size: 15, anchor: 'middle', color: C.val, weight: 700 });
        // (b) radial probability, area shaded up to r
        const B = { x0: 96, y0: 500, w: 620, h: 165 }, rX = r => B.x0 + r / L * B.w;
        const pts = [];
        let fmax = 0;
        for (let i = 0; i <= 240; i++) { const r = L * i / 240, v = HY.R(n, 0, r) ** 2 * r * r; pts.push([r, v]); fmax = Math.max(fmax, v); }
        const Yv = v => B.y0 + B.h - v / fmax * (B.h - 14);
        const area = pts.filter(([r]) => r <= f.r_a0);
        s += `<path d="M${num(rX(0), 1)} ${num(Yv(0), 1)}${area.map(([r, v]) => `L${num(rX(r), 1)} ${num(Yv(v), 1)}`).join('')}L${num(rX(f.r_a0), 1)} ${num(Yv(0), 1)}Z" style="fill:rgba(168,106,18,0.28)"/>`
            + `<path d="M${pts.map(([r, v]) => `${num(rX(r), 1)} ${num(Yv(v), 1)}`).join('L')}" style="fill:none;stroke:var(--red, #D7263D)" stroke-width="2.6"/>`
            + line(B.x0, B.y0 + B.h, B.x0 + B.w, B.y0 + B.h, C.ink, 1.4) + line(B.x0, B.y0, B.x0, B.y0 + B.h, C.ink, 1.4)
            + line(rX(f.r_a0), B.y0, rX(f.r_a0), B.y0 + B.h, C.val, 2, '5 4');
        const step = niceStep(L * A0 * 1000);
        for (let r = 0; r <= L * A0 * 1000 + 1e-6; r += step) s += line(rX(r / 1000 / A0), B.y0 + B.h, rX(r / 1000 / A0), B.y0 + B.h + 5, C.ink, 1) + tx(rX(r / 1000 / A0), B.y0 + B.h + 21, String(Math.round(r)), { size: 14, anchor: 'middle' });
        const rLab = rX(f.r_a0) > B.x0 + B.w - 150;
        s += tx(B.x0 + B.w, B.y0 + B.h + 40, 'r (pm) →', { size: 15, anchor: 'end' })
            + `<text transform="translate(${B.x0 - 16} ${B.y0 + B.h / 2}) rotate(-90)" font-size="14" text-anchor="middle" style="fill:${C.ink}">4πr²ψ²</text>`
            + tx(rX(f.r_a0) + (rLab ? -6 : 6), B.y0 + 16, `r = ${f.r_pm} pm`, { size: 16, color: C.val, weight: 700, anchor: rLab ? 'end' : 'start' })
            + tx(rX(f.r_a0) + (rLab ? -6 : 6), B.y0 + 36, `shaded area = ${f.enclose.toFixed(1)}% of the total`, { size: 15, color: C.val, anchor: rLab ? 'end' : 'start' });
        nodes.forEach(r => { s += circle(rX(r), Yv(0), 4.5, C.paper, C.green, 2); });
        if (nodes.length) s += tx(rX(nodes[0]) + 8, Yv(0) - 8, nodes.length > 1 ? 'nodes: curve touches 0' : 'node: curve touches 0', { size: 14, color: C.green });
        s += tx(B.x0 - 6, B.y0 - 14, '(b) how likely the electron is at each distance r: the shaded area is the same share', { size: 16 });
        // (c) the boundary sphere of that radius, a quarter cut away to show inside
        const Cc = { cx: 570, cy: 262 }, rC = rA, gid = `${id}-sph`;
        s += `<defs><radialGradient id="${gid}" cx="0.38" cy="0.34" r="0.75"><stop offset="0" stop-color="#E9EDF5"/><stop offset="0.65" stop-color="#9DA6BB"/><stop offset="1" stop-color="#5E6782"/></radialGradient></defs>`;
        s += `<path d="M${Cc.cx} ${Cc.cy}L${Cc.cx} ${num(Cc.cy - rC, 1)}A${num(rC, 1)} ${num(rC, 1)} 0 1 0 ${num(Cc.cx + rC, 1)} ${Cc.cy}Z" fill="url(#${gid})" style="stroke:${C.ink}" stroke-width="1.2"/>`;
        const bands = 36;
        let psiMax = 0;
        for (let k = 0; k < bands; k++) psiMax = Math.max(psiMax, HY.R(n, 0, (k + 0.5) / bands * f.r_a0) ** 2);
        for (let k = 0; k < bands; k++) {
            const r1 = k / bands * rC, r2 = (k + 1) / bands * rC, t = Math.pow(HY.R(n, 0, (k + 0.5) / bands * f.r_a0) ** 2 / psiMax, 0.22);
            s += `<path d="M${num(Cc.cx, 1)} ${num(Cc.cy - r2, 1)}A${num(r2, 1)} ${num(r2, 1)} 0 0 1 ${num(Cc.cx + r2, 1)} ${Cc.cy}L${num(Cc.cx + r1, 1)} ${Cc.cy}A${num(r1, 1)} ${num(r1, 1)} 0 0 0 ${num(Cc.cx, 1)} ${num(Cc.cy - r1, 1)}Z" fill="${rgbHex(mixRGB([250, 247, 238], [58, 63, 82], t))}"/>`;
        }
        nodes.filter(r => r < f.r_a0).forEach((r, k) => {
            s += `<path d="M${Cc.cx} ${num(Cc.cy - r * S, 1)}A${num(r * S, 1)} ${num(r * S, 1)} 0 0 1 ${num(Cc.cx + r * S, 1)} ${Cc.cy}" style="fill:none;stroke:${C.green}" stroke-width="2.4" stroke-dasharray="5 3"/>`;
            if (!k) s += line(Cc.cx + r * S * 0.71, Cc.cy - r * S * 0.71, 700, Cc.cy - 140, C.green, 1) + tx(748, Cc.cy - 146, 'node: an empty shell inside', { size: 14, color: C.green, anchor: 'end' });
        });
        s += circle(Cc.cx, Cc.cy, rC, 'none', C.val, 3) + tx(Cc.cx, 452, '(c) the boundary surface, cut open', { size: 16, anchor: 'middle' });
        s += tx(Cc.cx, 96, f.enclose >= 89.95 && f.enclose <= 90.05 ? 'at 90%: the book\'s boundary surface' : f.enclose > 99 ? 'towards 100% the sphere keeps growing' : `the sphere for ${f.enclose.toFixed(1)}%`, { size: 15, anchor: 'middle', color: C.val, weight: 700 });
        // the three s orbitals' 90 % spheres to one scale
        const r90 = [1, 2, 3].map(k => sRadius(k, 0.9)), k90 = 26 / r90[2];
        s += tx(96, 728, '90% spheres to one scale:', { size: 15, color: C.pencil });
        let xs = 290;
        [1, 2, 3].forEach((k, i) => {
            const r = r90[i] * k90, x = xs + r;
            s += circle(x, 722, r, k === n ? 'rgba(168,106,18,0.25)' : 'none', k === n ? C.val : C.pencil, k === n ? 2 : 1.2) + tx(x + r + 5, 727, `${k}s`, { size: 15, weight: k === n ? 700 : 400 });
            xs = x + r + 34;
        });
        s += tx(xs + 6, 728, f.nodes_pm.length ? `${f.nodes_pm.length} node${f.nodes_pm.length > 1 ? 's' : ''} (n − 1)` : 'no node (n − 1 = 0)', { size: 15, color: C.pencil });
        return svgWrap(id, 760, 760, s, `${n}s orbital: dots, radial probability and the boundary sphere holding ${f.enclose}%`);
    }
    function renderLabP(p, id) {
        const orb = p.orbital || 'pz', all = orb === 'all', info = P_INFO[all ? 'pz' : orb], turn = p.turn != null ? p.turn : -35, tilt = p.tilt != null ? p.tilt : 18;
        const meshes = (all ? ['px', 'py', 'pz'] : [orb]).map(k => orbitalMesh(`2${k}`, 30));
        const ext = meshes[0].extent_a0, S = 165 / (ext * 1.25), V = labView(turn, tilt, S, 190, 300);
        let s = tx(20, 30, all ? 'All three 2p orbitals together' : 'Where is a 2p electron never found?', { size: 24, weight: 700 })
            + tx(20, 56, all ? 'their densities add up to the same value in every direction' : 'on the nodal plane between the two lobes, where ψ changes sign', { size: 16, color: C.pencil });
        s += tx(20, 90, 'tap:', { size: 15, color: C.pencil }) + labChips(58, 72, [['orb:px', '2px'], ['orb:py', '2py'], ['orb:pz', '2pz'], ['orb:all', null, 'all three']], `orb:${orb}`);
        // (a) 3-D: far lobe, the nodal plane, near lobe (the plane really lies between them)
        const COLS = { px: [230, 150, 40], py: [46, 150, 100], pz: [126, 87, 194] };
        let items = [], axes = labAxes(V, ext * 1.15);
        if (all) {
            meshes.forEach((M, i) => { items.push(...labMesh(M, V, () => COLS[['px', 'py', 'pz'][i]])); });
            items.push(...axes);
            items.sort((a, b) => b.z - a.z);
            s += `<g stroke-width="0.9" stroke-linejoin="round">${items.map(i => i.svg).join('')}</g>`;
        } else {
            const n = info.normal, farSide = V.rot(n)[1] > 0 ? 1 : -1;   // the +normal side is away from the viewer when its depth is positive
            items = labMesh(meshes[0], V, t => (t.sign > 0 ? LAB_RGB.plus : LAB_RGB.minus)).concat(axes);
            const side = it => Math.sign(it.c[0] * n[0] + it.c[1] * n[1] + it.c[2] * n[2]) || farSide;
            const far = items.filter(it => side(it) === farSide).sort((a, b) => b.z - a.z), near = items.filter(it => side(it) !== farSide).sort((a, b) => b.z - a.z);
            s += `<g stroke-width="0.9" stroke-linejoin="round">${far.map(i => i.svg).join('')}</g>` + labPlane(V, n, ext * 0.95, '') + tx(24, 128, `grey sheet: the nodal plane (${info.plane}), ψ = 0`, { size: 15, color: C.pencil })
                + `<g stroke-width="0.9" stroke-linejoin="round">${near.map(i => i.svg).join('')}</g>`;
            s += tx(24, 478, '+', { size: 20, weight: 700, color: rgbHex(LAB_RGB.plus) }) + tx(40, 478, 'ψ > 0', { size: 15 }) + tx(100, 478, '−', { size: 20, weight: 700, color: rgbHex(LAB_RGB.minus) }) + tx(116, 478, 'ψ < 0: same density, opposite sign', { size: 15 });
        }
        s += tx(190, 506, '(a) the 90% boundary surface', { size: 16, anchor: 'middle' });
        // (b) the slice through the nucleus, with the probe
        const B = { x0: 400, y0: 132, size: 340 }, L = ext * 1.25, [U, W] = SLICE_AXES[info.slice];
        const at = (a, b) => [a * U[0] + b * W[0], a * U[1] + b * W[1], a * U[2] + b * W[2]];
        if (all) s += labSlice(B.x0, B.y0, B.size, L, (a, b) => meshes.reduce((acc, M) => acc + HY.psi(M.o, ...at(a, b)) ** 2, 0), { density: true, axes: info.slice.split('') });
        else s += labSlice(B.x0, B.y0, B.size, L, (a, b) => HY.psi(meshes[0].o, ...at(a, b)), { iso: meshes[0].iso, nodes: [info.slice.indexOf(info.axis) === 0 ? [0, 1] : [1, 0]], axes: info.slice.split('') });
        const th = (p.theta != null ? p.theta : 30) * Math.PI / 180, axU = info.slice.indexOf(info.axis) === 0;
        const rp = 4, cx = B.x0 + B.size / 2, cy = B.y0 + B.size / 2, k = B.size / 2 / L;
        const da = axU ? [Math.cos(th), Math.sin(th)] : [Math.sin(th), Math.cos(th)];
        const px = cx + da[0] * rp * k, py = cy - da[1] * rp * k;
        if (!all) {
            const a0 = axU ? 0 : -Math.PI / 2, a1 = axU ? -th : -Math.PI / 2 + th;
            s += line(cx, cy, px, py, C.ink, 1.6) + `<path d="M${num(cx + 26 * Math.cos(a0), 1)} ${num(cy + 26 * Math.sin(a0), 1)}A26 26 0 0 ${a1 > a0 ? 1 : 0} ${num(cx + 26 * Math.cos(a1), 1)} ${num(cy + 26 * Math.sin(a1), 1)}" style="fill:none;stroke:${C.ink}" stroke-width="1.2"/>`
                + circle(px, py, 6, C.val, C.ink, 1.5) + tx(cx + 30 * Math.cos((a0 + a1) / 2) + 2, cy + 30 * Math.sin((a0 + a1) / 2) + 4, 'θ', { size: 14, weight: 700 });
        }
        s += tx(B.x0 + B.size / 2, B.y0 - 10, all ? 'density px² + py² + pz² (xz plane)' : `slice through the nucleus (${info.slice} plane)`, { size: 15, anchor: 'middle' })
            + tx(B.x0 + B.size / 2, 506, all ? '(b) the sum: one round cloud' : '(b) colour = sign of ψ; dashed = node', { size: 16, anchor: 'middle' });
        // (c) what it means: the m_l fact on the left, the probe (or the sum) on the right
        const cosT = Math.cos(th);
        s += line(20, 528, 740, 528, C.soft, 1.2);
        ['Three values of mₗ (−1, 0, +1)', 'give three 2p orbitals: the same', 'shape and energy, along x, y, z.', all ? '' : `This one: lobes along ${info.axis},`, all ? '' : `node in the ${info.plane} plane.`]
            .forEach((t, i) => { s += tx(24, 556 + i * 24, t, { size: 16, weight: i ? 400 : 700 }); });
        const right = all ? ['Add the three densities:', 'px² + py² + pz² ∝ R(r)²', 'the same in every direction.', 'So a full 2p⁶ (or half-full 2p³)', 'subshell is spherical.']
            : [`Probe at θ = ${Math.round(th * 180 / Math.PI)}° from the ${info.axis} axis:`, `ψ ∝ cos θ = ${minus(cosT.toFixed(2))}`, `density ψ² ∝ cos²θ = ${(cosT * cosT).toFixed(2)}`,
                Math.abs(cosT) < 0.02 ? 'on the nodal plane: never found here' : cosT > 0 ? 'in the + lobe' : 'in the − lobe: same density as +'];
        right.forEach((t, i) => { s += tx(400, 556 + i * 24, t, { size: 16, weight: i ? (i === 3 ? 700 : 400) : 700, color: i && !all ? C.val : C.ink }); });
        if (!all) {   // a bar for the density at the probe
            const bw = 300;
            s += `<rect x="400" y="${556 + 4 * 24 - 8}" width="${bw}" height="14" rx="7" style="fill:${C.soft};stroke:${C.ink}" stroke-width="0.8"/><rect x="400" y="${556 + 4 * 24 - 8}" width="${num(Math.max(0.01, bw * cosT * cosT), 1)}" height="14" rx="7" style="fill:${C.val}"/>`
                + tx(400, 556 + 5 * 24 + 4, 'density at the probe (1 = on the axis)', { size: 14, color: C.pencil });
        }
        return svgWrap(id, 760, 690, s, all ? 'the three 2p orbitals together' : `2${orb} orbital with its nodal plane`);
    }
    function renderLabD(p, id) {
        const orb = p.orbital || 'dxy', info = D_INFO[orb], turn = p.turn != null ? p.turn : -35, tilt = p.tilt != null ? p.tilt : 18;
        const M = orbitalMesh(`3${orb}`, 30), ext = M.extent_a0, S = 165 / (ext * 1.25), V = labView(turn, tilt, S, 190, 300);
        let s = tx(20, 30, 'The five 3d orbitals: two angular nodes each', { size: 24, weight: 700 })
            + tx(20, 56, 'l = 2, so mₗ = −2 … +2: five orbitals, the same energy in a free atom', { size: 16, color: C.pencil });
        s += tx(20, 90, 'tap:', { size: 15, color: C.pencil }) + labChips(58, 72, ['dxy', 'dyz', 'dxz', 'dx2-y2', 'dz2'].map(k => [`orb:${k}`, `3${k}`]), `orb:${orb}`);
        const items = labMesh(M, V, t => (t.sign > 0 ? LAB_RGB.plus : LAB_RGB.minus)).concat(labAxes(V, ext * 1.15)).sort((a, b) => b.z - a.z);
        s += `<g stroke-width="0.9" stroke-linejoin="round">${items.map(i => i.svg).join('')}</g>`;
        if (info.cones) {   // the two nodal cones, as dashed rims and edges
            [1, -1].forEach(sg => {
                const h = ext * 0.7 * sg, rr = Math.abs(h) * Math.tan(CONE), ring = [];
                for (let k = 0; k <= 48; k++) { const a = k / 48 * 2 * Math.PI; ring.push(V.scr([rr * Math.cos(a), rr * Math.sin(a), h])); }
                s += `<path d="M${ring.map(q => `${num(q[0], 1)} ${num(q[1], 1)}`).join('L')}" style="fill:rgba(120,128,148,0.14);stroke:${C.pencil}" stroke-width="1.3" stroke-dasharray="6 4"/>`;
                const O = V.scr([0, 0, 0]);
                [0, Math.PI].forEach(a => { const E = V.scr([rr * Math.cos(a + turn * Math.PI / 180), rr * Math.sin(a + turn * Math.PI / 180), h]); s += line(O[0], O[1], E[0], E[1], C.pencil, 1.2, '6 4'); });
            });
            s += tx(24, 478, 'dashed: the two nodal cones, 54.7° from z', { size: 15, color: C.pencil });
        } else { info.planes.forEach(n => { s += labPlane(V, n, ext * 0.95, ''); }); s += tx(24, 478, 'grey sheets: the two nodal planes, ψ = 0', { size: 15, color: C.pencil }); }
        s += tx(190, 506, '(a) the 90% surface and its two nodes', { size: 16, anchor: 'middle' });
        // (b) slice in the plane of the lobes
        const B = { x0: 400, y0: 132, size: 340 }, L = ext * 1.25, [U, W] = SLICE_AXES[info.slice];
        s += labSlice(B.x0, B.y0, B.size, L, (a, b) => HY.psi(M.o, a * U[0] + b * W[0], a * U[1] + b * W[1], a * U[2] + b * W[2]), { iso: M.iso, nodes: info.lines, axes: info.slice.split('') });
        s += tx(B.x0 + B.size / 2, B.y0 - 10, `slice through the nucleus (${info.slice} plane)`, { size: 15, anchor: 'middle' })
            + tx(B.x0 + B.size / 2, 506, '(b) colour = sign of ψ; dashed = nodes', { size: 16, anchor: 'middle' });
        // (c) the two families, and this orbital
        s += line(20, 528, 740, 528, C.soft, 1.2);
        const box = (x, title, keys, on) => {
            let t = `<rect x="${x}" y="542" width="232" height="72" rx="10" style="fill:${on ? 'rgba(168,106,18,0.12)' : C.paper};stroke:${on ? C.val : C.ink}" stroke-width="${on ? 2.2 : 1}"/>` + tx(x + 12, 564, title, { size: 15, weight: 700 });
            keys.forEach((k, i) => { t += orbText(x + 16 + i * 70, 598, `3${k}`, { size: 18, weight: k === orb ? 700 : 400, color: k === orb ? C.val : C.ink }); });
            return t;
        };
        s += box(20, 'lobes BETWEEN the axes', ['dxy', 'dyz', 'dxz'], info.family === 'between') + box(266, 'lobes ON the axes', ['dx2-y2', 'dz2'], info.family === 'on');
        const wrap = (t, w) => { const out = []; let cur = ''; t.split(' ').forEach(word => { if ((cur + ' ' + word).trim().length > w) { out.push(cur); cur = word; } else cur = (cur + ' ' + word).trim(); }); if (cur) out.push(cur); return out; };
        const lines = [...wrap(`Lobes: ${info.lobes}.`, 24), ...wrap(`Nodes: ${info.nodes}.`, 24), ...(info.note ? wrap(`${info.note[0].toUpperCase()}${info.note.slice(1)}.`, 24) : [])];
        lines.forEach((t, i) => { s += tx(514, 556 + i * 21, t, { size: 15, color: C.val }); });
        return svgWrap(id, 760, Math.max(640, 570 + lines.length * 21), s, `3${orb} orbital with its nodes`);
    }
    F.register('orbital_lab', {
        title: 'Orbital lab: why s, p and d orbitals look as they do (dots → boundary surface, nodal planes, the d families)',
        use_when: 'Explaining NCERT Figs 2.13–2.15 instead of only showing them. "boundary": one s orbital as dots, radial '
            + 'probability and boundary sphere, linked by an "enclose %" slider (90 % = the book\'s surface; 100 % has no finite '
            + 'radius); n = 1–3 for the nodes and sizes. "p": a 2p orbital with its nodal plane between the lobes, a slice coloured '
            + 'by the sign of ψ and a probe at angle θ (ψ ∝ cos θ); "all" adds the three into a sphere. "d": a 3d orbital with its '
            + 'two nodal planes (cones for d_z²), its slice and the two families (lobes between / on the axes). Taps choose the orbital.',
        subjects: ['Chemistry'],
        params: {
            mode: { type: 'string', required: true, enum: ['boundary', 'p', 'd'], desc: '"boundary" (Fig 2.13), "p" (Fig 2.14), "d" (Fig 2.15)' },
            n: { type: 'number', min: 1, max: 3, desc: 'boundary: the s orbital, 1s–3s (a slider; default 2)' },
            enclose: { type: 'number', min: 50, max: 99.9, desc: 'boundary: share of the probability inside the sphere, % (a slider; default 90)' },
            orbital: { type: 'string', enum: ['px', 'py', 'pz', 'all', 'dxy', 'dyz', 'dxz', 'dx2-y2', 'dz2'], desc: 'p: px, py, pz or "all"; d: dxy, dyz, dxz, dx2-y2, dz2 (a tap)' },
            theta: { type: 'number', min: 0, max: 180, desc: 'p: the probe angle from the lobe axis, degrees (a slider)' },
            turn: { type: 'number', min: -180, max: 180, desc: 'p, d: turn about z, degrees (a slider)' },
            tilt: { type: 'number', min: -80, max: 80, desc: 'p, d: tilt towards the viewer, degrees (a slider)' }
        },
        parts: 'dots (boundary)',
        example: { mode: 'boundary', n: 2, enclose: 90 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (p.n != null && !Number.isInteger(p.n)) e.push('n is a whole number');
            if (p.mode === 'p' && p.orbital && !P_INFO[p.orbital] && p.orbital !== 'all') e.push('p mode: orbital is px, py, pz or all');
            if (p.mode === 'd' && p.orbital && !D_INFO[p.orbital]) e.push('d mode: orbital is dxy, dyz, dxz, dx2-y2 or dz2');
            return e;
        },
        controls: p => (p.mode === 'boundary' ? [{ param: 'enclose', label: 'enclose', min: 50, max: 99.9, step: 0.1, unit: '%' }, { param: 'n', label: 'n (1s, 2s, 3s)', min: 1, max: 3, step: 1 }]
            : [...(p.mode === 'p' ? [{ param: 'theta', label: 'probe angle θ', min: 0, max: 180, step: 5, unit: '°' }] : []),
                { param: 'turn', label: 'turn', min: -180, max: 180, step: 5, unit: '°' }, { param: 'tilt', label: 'tilt', min: -80, max: 80, step: 5, unit: '°' }]),
        act(p, action) {
            const m = /^orb:(.+)$/.exec(action || '');
            if (!m) return null;
            if (p.mode === 'p' && (P_INFO[m[1]] || m[1] === 'all')) return Object.assign({}, p, { orbital: m[1] });
            if (p.mode === 'd' && D_INFO[m[1]]) return Object.assign({}, p, { orbital: m[1] });
            return null;
        },
        compute(p) {
            if (p.mode === 'boundary') return labBoundaryFacts(p);
            if (p.mode === 'p') {
                const orb = p.orbital || 'pz', th = p.theta != null ? p.theta : 30, c = Math.cos(th * Math.PI / 180);
                if (orb === 'all') return { orbital: 'all', sum: 'px² + py² + pz² is the same in every direction (spherical)' };
                return { orbital: `2${orb}`, nodal_plane: P_INFO[orb].plane, theta: th, psi_rel: Math.round(c * 1000) / 1000, density_rel: Math.round(c * c * 1000) / 1000 };
            }
            const orb = p.orbital || 'dxy', i = D_INFO[orb];
            return { orbital: `3${orb}`, family: i.family === 'on' ? 'lobes on the axes' : 'lobes between the axes', lobes: i.lobes, nodes: i.nodes, angular_nodes: 2 };
        },
        readout(p) {
            const c = this.compute(p);
            if (p.mode === 'boundary') return [['sphere', `holds ${c.enclose.toFixed(1)}% of ${c.orbital}: r = ${c.r_pm} pm`], ['90% (the book)', `${c.r90_pm} pm`], ['99% / 99.9%', `${c.r99_pm} pm / ${c.r999_pm} pm`],
                ['100%', 'no finite radius: ψ² never reaches zero'], ['radial nodes', c.nodes_pm.length ? `${c.nodes_pm.length} (n − 1) at ${c.nodes_pm.join(', ')} pm` : 'none (n − 1 = 0)'], ['most likely distance', `${c.most_likely_pm} pm`]];
            if (p.mode === 'p') return c.orbital === 'all' ? [['three 2p together', c.sum], ['so', 'a full 2p⁶ or half-full 2p³ subshell is spherical']]
                : [['nodal plane', `${c.nodal_plane}: ψ = 0, never found there`], ['probe', `θ = ${c.theta}°: ψ ∝ cos θ = ${minus(c.psi_rel.toFixed(2))}`], ['density', `ψ² ∝ cos²θ = ${c.density_rel.toFixed(2)} of the value on the axis`], ['energy', 'the same for all three 2p (degenerate)']];
            return [['family', c.family], ['lobes', c.lobes], ['angular nodes', `2 (= l): ${c.nodes}`], ['energy', 'all five 3d the same in a free atom']];
        },
        render(p, id) {
            if (p.mode === 'boundary') return renderLabBoundary(p, id);
            if (p.mode === 'p') return renderLabP(p, id);
            return renderLabD(p, id);
        }
    });

    /* ================================================================ tool: particles (NCERT Chem 11 Fig 1.1)
       Solid, liquid and gas as particles. The book view is the book's three containers. The understanding view is ONE
       substance in one closed jar with a temperature slider, so the same particles are seen to vibrate, then slide past
       each other, then fly apart, and the jar shows the chapter's three characteristics: a solid keeps its shape, a
       liquid takes the jar's shape but keeps its volume, a gas fills the jar. The numbers are real:
         state        from the substance's melting and boiling points (1 atm): elements from data/elements.json; water
                      from WATER below
         speed        the average (root-mean-square) speed of the particles, v = √(3RT/M), the same formula in every
                      state; the drawing moves ~10⁻¹¹ times slower (real vibrations take ~10⁻¹³ s)
         vibration    the solid's particles shake by up to 0.15 of their spacing at the melting point (Lindemann's rule:
                      a solid melts when the shaking reaches about a tenth of the spacing), growing as √T
         spacing      gas spacing ÷ liquid spacing = (ρ liquid ÷ ρ gas)^⅓, the gas density from pV = nRT (1 atm); the jar
                      cannot show ~12×, so the readout says it
       The liquid's particles are carried by a slow, swirling, incompressible flow (they stay close but move around); the
       gas's fly straight and bounce off the walls with speeds spread as in a real gas (Maxwell's 2-D distribution). */
    const RGAS = 8.314462618;
    // CRC Handbook of Chemistry and Physics: ice 0.9167 g/cm³ (0 °C); water 0.9584 g/cm³ (100 °C); steam 0.598 g/L
    // (100 °C, 1 atm). NCERT gives the melting and boiling points as 273.15 K and 373 K (Fig 1.8): 373.15 K used here.
    const WATER = { key: 'water', name: 'water', formula: 'H₂O', mp: 273.15, bp: 373.15, rho_s: 0.9167, rho_l: 0.9584, rho_g_bp: 0.000598, colour: '#3D7DD8',
        solid_name: 'ice', gas_name: 'water vapour (steam)', source: 'CRC Handbook (densities); NCERT Fig 1.8 (melting and boiling points)' };
    const ATOMICITY = { H: 2, N: 2, O: 2, F: 2, Cl: 2, Br: 2, I: 2, P: 4, S: 8 };
    function substanceOf(p) {
        need();
        if (!p.substance || p.substance === 'water') {
            const M = 2 * V(BY.H, 'atomic_mass') + V(BY.O, 'atomic_mass');
            return Object.assign({}, WATER, { M });
        }
        const e = BY[p.substance];
        if (!e) throw new Error(`unknown substance "${p.substance}"`);
        const mp = V(e, 'melting_point'), bp = V(e, 'boiling_point');
        if (mp == null || bp == null) throw new Error(`${p.substance}: no melting or boiling point in the data`);
        const n = ATOMICITY[e.symbol] || 1, st = V(e, 'state'), rho = V(e, 'density');
        const cond = st && st !== 'gas' && rho ? rho : null;
        let colour = V(e, 'cpk_colour') || '#8C8C8C';
        if (paintKit().lum(colour) > 0.8) colour = paintKit().mix(colour, '#7C8794', 0.45);
        return { key: e.symbol, name: V(e, 'name').toLowerCase(), formula: n > 1 ? e.symbol + subs(n) : e.symbol, mp, bp, M: n * V(e, 'atomic_mass'),
            rho_s: cond, rho_l: cond, liquid_density_note: cond ? 'no liquid density in the data: taken as the 298 K density' : null, colour,
            solid_name: `solid ${V(e, 'name').toLowerCase()}`, gas_name: `${V(e, 'name').toLowerCase()} gas`, source: 'data/elements.json (PubChem)' };
    }
    const paintKit = () => F.paint;
    function particleFacts(p) {
        const s = substanceOf(p), T = p.T;
        const state = T < s.mp ? 'solid' : T < s.bp ? 'liquid' : 'gas';
        const v = Math.sqrt(3 * RGAS * T / (s.M / 1000));
        const rhoGas = 101325 * s.M / (RGAS * T) / 1e6;              // g/cm³ at 1 atm, ideal gas
        const ratio = s.rho_l ? Math.cbrt(s.rho_l / rhoGas) : null;
        return { substance: s.name, formula: s.formula, T, celsius: Math.round((T - 273.15) * 100) / 100, state, M: Math.round(s.M * 1000) / 1000,
            melting_point: s.mp, boiling_point: s.bp, v_rms: v, vibration: state === 'solid' ? 0.15 * Math.sqrt(T / s.mp) : null,
            gas_density: rhoGas, gas_spacing_vs_liquid: ratio, liquid_vs_solid_spacing: s.rho_s && s.rho_l ? Math.cbrt(s.rho_s / s.rho_l) : 1,
            s };
    }
    const STATE_TEXT = {
        solid: ['Solid: definite volume and definite shape', 'particles held very close to each other in an orderly fashion; not much freedom of movement: they only vibrate about fixed places'],
        liquid: ['Liquid: definite volume, but takes the shape of its container', 'particles close to each other, but they can move around and slide past one another'],
        gas: ['Gas: neither definite volume nor definite shape', 'particles far apart; their movement is easy and fast, and they fill the whole container']
    };
    // where each particle is at time t in a jar (x0..x1, top..bottom), for the substance's state at this temperature
    function particlePositions(f, jar, N, r, t) {
        const rnd = paintKit().rand(7), s0 = 2 * r * 1.04;
        const out = [];
        if (f.state === 'solid') {
            const cols = 6, A = f.vibration * s0, homes = [];
            const w = cols * s0 + s0 / 2, xa = (jar.x0 + jar.x1) / 2 - w / 2 + s0 / 2;
            for (let i = 0; i < N; i++) {
                const row = Math.floor(i / cols), c = i % cols;
                const w1 = 2 * Math.PI * (1.1 + 0.7 * rnd()), w2 = 2 * Math.PI * (1.1 + 0.7 * rnd()), p1 = 6.283 * rnd(), p2 = 6.283 * rnd();
                // the block rests on the floor with room for its largest shake (0.15 spacing, at the melting point)
                const hx = xa + c * s0 + (row % 2) * s0 / 2, hy = jar.bottom - r - 0.15 * s0 - row * s0 * 0.866;
                homes.push([hx, hy]);
                out.push([hx + A * Math.sin(w1 * t + p1), hy + A * Math.sin(w2 * t + p2)]);
            }
            return { pts: out, homes };
        }
        if (f.state === 'gas') {
            const vpx = Math.min(420, 0.25 * f.v_rms), W = jar.x1 - jar.x0 - 2 * r, H = jar.bottom - jar.top - 2 * r;
            const refl = (u, L) => { const m = ((u % (2 * L)) + 2 * L) % (2 * L); return m > L ? 2 * L - m : m; };
            for (let i = 0; i < N; i++) {
                const x0 = rnd() * W, y0 = rnd() * H, sp = vpx / Math.SQRT2 * Math.sqrt(-2 * Math.log(1 - rnd() * 0.999)), a = 6.283 * rnd();
                out.push([jar.x0 + r + refl(x0 + sp * Math.cos(a) * t, W), jar.top + r + refl(y0 + sp * Math.sin(a) * t, H)]);
            }
            return { pts: out };
        }
        // liquid: rows from the bottom, the jar's full width, then carried by a swirling incompressible flow
        const sL = s0 * f.liquid_vs_solid_spacing, w = jar.x1 - jar.x0, cols = Math.max(1, Math.floor((w - sL * 0.5) / sL));
        const rows = Math.ceil(N / cols), h = rows * sL * 0.866 + sL * 0.15, top = jar.bottom - h;
        for (let i = 0; i < N; i++) {
            const row = Math.floor(i / cols), c = i % cols;
            out.push([jar.x0 + sL / 2 + c * sL + (row % 2) * sL / 2 + (rnd() - 0.5) * 2, jar.bottom - sL / 2 - row * 0.866 * sL + (rnd() - 0.5) * 2]);
        }
        const U = 16 * Math.sqrt(f.T / f.melting_point);
        const modes = [[1, 1], [2, 1], [1, 2], [3, 1]].map(([m, n]) => ({ m, n, w: 0.5 + rnd(), ph: 6.283 * rnd(), a: U / (Math.PI * Math.hypot(m / w, n / h)) * (0.5 + 0.5 * rnd()) }));
        const dt = 1 / 30, steps = Math.round(t / dt), lo = [jar.x0 + r, top + r], hi = [jar.x1 - r, jar.bottom - r];
        out.forEach(q => { q[0] = clamp(q[0], lo[0], hi[0]); q[1] = clamp(q[1], lo[1], hi[1]); });
        for (let k = 0; k < steps; k++) {
            const tt = k * dt;
            out.forEach(q => {
                const X = (q[0] - jar.x0) / w, Y = (q[1] - top) / h;
                let u = 0, v = 0;
                modes.forEach(M => {
                    const c = Math.cos(M.w * tt + M.ph);
                    u += M.a * Math.sin(M.m * Math.PI * X) * (M.n * Math.PI / h) * Math.cos(M.n * Math.PI * Y) * c;
                    v -= M.a * (M.m * Math.PI / w) * Math.cos(M.m * Math.PI * X) * Math.sin(M.n * Math.PI * Y) * c;
                });
                q[0] += (u + (rnd() - 0.5) * U * 1.2) * dt;
                q[1] += (v + (rnd() - 0.5) * U * 1.2) * dt;
            });
            for (let pass = 0; pass < 2; pass++) for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
                const a = out[i], b = out[j], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 0.01, need = sL * 0.93;
                if (d < need) { const push = (need - d) / 2, ux = dx / d, uy = dy / d; a[0] -= ux * push; a[1] -= uy * push; b[0] += ux * push; b[1] += uy * push; }
            }
            out.forEach(q => { q[0] = clamp(q[0], lo[0], hi[0]); q[1] = clamp(q[1], lo[1], hi[1]); });
        }
        return { pts: out, top };
    }
    function renderParticleBook(id, label) {
        const P = paintKit();
        let s = `<defs>${P.glassDefs(id)}${P.ballDef(`${id}-sol`, '#E8603C')}${P.ballDef(`${id}-liq`, '#6553C8')}${P.ballDef(`${id}-liqb`, '#4C3FA0')}${P.ballDef(`${id}-gas`, '#F39A4C')}</defs>`;
        // solid: a cube of touching spheres, drawn back to front
        // seen as the book sees it: the front face, the top and a little of the right side (depth j runs up and right)
        const n = 5, sp = 25, r = 12.8, cx = 112, base = 252, x0 = cx - (n - 1) * sp * 0.5 - (n - 1) * sp * 0.24;
        const cube = [];
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) for (let k = 0; k < n; k++) {
            if (j && i < n - 1 && k < n - 1) continue;    // hidden behind the front, top and right faces
            cube.push({ x: x0 + i * sp + j * sp * 0.48, y: base - k * sp - j * sp * 0.36, d: -j * 100 + k + i * 0.01 });
        }
        cube.sort((a, b) => a.d - b.d);
        s += `<g data-figpart="${esc(id)}:solid">${cube.map(b => P.ball(`${id}-sol`, b.x, b.y, r)).join('')}</g>`;
        // liquid: a beaker three-quarters full of close particles
        const bx = 252, bw = 132, by = 78, bh = 168, bk = P.beaker(id, bx, by, bw, bh);
        let liq = P.beakerLiquid(bk, bx, bw, bh, bh * 0.74, 'rgba(160,190,235,.35)', 'rgba(185,210,245,.55)');
        const rnd = P.rand(11), sL = 16.5, rr = 8.2, surface = by + bh + bk.inner.ry * 0.6 - bk.inner.ry * 0.6 - bh * 0.74;
        [0, 1].forEach(layer => {
            for (let row = 0; row < 12; row++) for (let c = 0; c < 8; c++) {
                const x = bx + 15 + c * sL + (row % 2) * sL / 2 + layer * sL / 4 + (rnd() - 0.5) * 3, y = by + bh + bk.inner.ry * 0.3 - 9 - row * sL * 0.86 - layer * 4 + (rnd() - 0.5) * 3;
                if (x > bx + bw - 12 || y < surface + rr * 0.6) continue;
                liq += P.ball(layer ? `${id}-liq` : `${id}-liqb`, x, y, layer ? rr : rr * 0.92);
            }
        });
        s += `<g data-figpart="${esc(id)}:liquid">${bk.back}${liq}${bk.front}</g>`;
        // gas: a stoppered flask with a few particles far apart
        const fk = P.flask(id, 548, 48, 78, 34, 74, { stopper: true }), pts = [], rg = P.rand(5);
        for (let tries = 0; tries < 4000 && pts.length < 26; tries++) {
            const x = 548 + (rg() - 0.5) * 160, y = 60 + rg() * 240;
            if (fk.inside(x, y, 9) && pts.every(q => Math.hypot(q[0] - x, q[1] - y) > 24)) pts.push([x, y]);
        }
        s += `<g data-figpart="${esc(id)}:gas">${fk.back}${pts.map(q => P.ball(`${id}-gas`, q[0], q[1], 6)).join('')}${fk.front}</g>`;
        [['Solid', cx, 'solid'], ['Liquid', bx + bw / 2, 'liquid'], ['Gas', 548, 'gas']].forEach(([t, x, part]) => {
            s += `<g data-figpart="${esc(id)}:${part}">${tx(x, 296, t, { size: 21, anchor: 'middle', weight: 700 })}</g>`;
        });
        return svgWrap(id, 660, 310, s, label || 'Arrangement of particles in solid, liquid and gaseous state');
    }
    F.register('particles', {
        title: 'Particles in a solid, a liquid and a gas (with a temperature slider)',
        use_when: 'States of matter (NCERT Chem 11 Fig 1.1, Ch 5 States of Matter): how the particles are arranged and move in '
            + 'each state. Without T: the book\'s three containers. With T (a slider): one substance (water or any element) in a '
            + 'closed jar, its state from the real melting and boiling points; particles vibrate, then slide, then fly apart; '
            + 'the readout gives the real average speed √(3RT/M) and spacing. Play to watch them move.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            T: { type: 'number', min: 1, max: 6000, desc: 'temperature, K: switches to the one-jar view (a slider)' },
            substance: { type: 'string', desc: '"water" (default) or an element symbol with melting and boiling points in the data' },
            at: { type: 'number', min: 0, desc: 'time when played, s (one-jar view)' },
            values: { type: 'boolean', desc: 'false hides the numbers in the one-jar view' }
        },
        parts: 'solid, liquid, gas (book view); jar, particles, scale (one-jar view)',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (p.T == null) return p.substance ? ['substance needs T (the one-jar view)'] : [];
            try { substanceOf(p); } catch (e) { return [e.message]; }
            return [];
        },
        controls(p) {
            if (p.T == null) return [];
            const s = substanceOf(p);
            return [{ param: 'T', label: 'temperature', min: Math.max(1, Math.round(s.mp * 0.5)), max: Math.round(s.bp * 1.35), step: 1, unit: 'K' }];
        },
        animate: { param: 'at', end: p => (p.T == null ? 0 : 10), label: 't' },
        compute(p) {
            if (p.T == null) return { view: 'book', states: ['solid', 'liquid', 'gas'] };
            const f = particleFacts(p); delete f.s;
            return Object.assign(f, { shape: STATE_TEXT[f.state][0], arrangement: STATE_TEXT[f.state][1] });
        },
        readout(p) {
            if (p.T == null) return [];
            const f = particleFacts(p), s = f.s, c = x => `${num(x - 273.15, 2)} °C`;
            const name = f.state === 'solid' ? s.solid_name : f.state === 'gas' ? s.gas_name : `liquid ${s.name}`;
            const rows = [['temperature', `${num(f.T, 1)} K = ${c(f.T)}`], ['state', `${name} (melts at ${num(s.mp, 2)} K, boils at ${num(s.bp, 2)} K)`, 'good'],
                ['average speed', `√(3RT/M) = ${fmtInt(f.v_rms)} m/s (M = ${num(f.M, 3)} g/mol)`]];
            if (f.state === 'solid') rows.push(['shaking', `up to ${num(f.vibration * 100, 0)}% of the spacing (15% at the melting point)`]);
            if (f.state === 'gas' && f.gas_spacing_vs_liquid) rows.push(['spacing', `about ${num(f.gas_spacing_vs_liquid, 1)}× the liquid's (ρ ${num(s.rho_l, 3)} g/cm³ ÷ ${num(f.gas_density * 1000, 3)} g/L, cube root)`]);
            if (f.state === 'liquid' && s.key === 'water') rows.push(['note', 'liquid water is denser than ice (0.958 vs 0.917 g/cm³): ice floats']);
            return rows;
        },
        render(p, id, label) {
            if (p.T == null) return renderParticleBook(id, label);
            const P = paintKit(), f = particleFacts(p), s = f.s, t = p.at || 0;
            const W = 640, H = 460, jar = { x0: 72, x1: 272, top: 92, bottom: 350 }, N = 36, r = 11;
            const pos = particlePositions(f, jar, N, r, t);
            let b = `<defs>${P.glassDefs(id)}${P.ballDef(`${id}-pt`, s.colour)}</defs>`;
            const [head, desc] = STATE_TEXT[f.state];
            b += tx(20, 30, head, { size: 21, weight: 700 }) + tx(20, 52, `${f.state === 'solid' ? s.solid_name : f.state === 'gas' ? s.gas_name : 'liquid ' + s.name} at ${num(f.T, 0)} K (${num(f.T - 273.15, 0)} °C)`, { size: 15, color: C.pencil });
            // the jar: glass walls and a lid, so the gas has somewhere to stop
            const gx = jar.x0 - 6, gw = jar.x1 - jar.x0 + 12, gy = jar.top - 8, gh = jar.bottom - jar.top + 14;
            b += `<g data-figpart="${esc(id)}:jar"><rect x="${gx}" y="${gy}" width="${gw}" height="${gh}" rx="10" style="fill:url(#${id}-glback)"/></g>`;
            if (f.state === 'liquid') b += `<rect x="${jar.x0 - 1}" y="${num(pos.top - 2, 1)}" width="${jar.x1 - jar.x0 + 2}" height="${num(jar.bottom - pos.top + 5, 1)}" rx="4" style="fill:rgba(120,165,230,.18)"/>`
                + `<line x1="${jar.x0}" y1="${num(pos.top - 2, 1)}" x2="${jar.x1}" y2="${num(pos.top - 2, 1)}" style="stroke:rgba(40,90,160,.45)" stroke-width="1.4" stroke-dasharray="5 4"/>`;
            b += `<g data-figpart="${esc(id)}:particles">${pos.pts.map(q => P.ball(`${id}-pt`, q[0], q[1], r)).join('')}</g>`;
            // a solid's particles shake about fixed places: the places, as dots on top
            if (pos.homes) b += `<g data-figpart="${esc(id)}:places">${pos.homes.map(q => circle(q[0], q[1], 2.2, C.ink, 'var(--paper, #fff)', 0.8)).join('')}</g>`;
            b += `<g data-figpart="${esc(id)}:jar"><rect x="${gx}" y="${gy}" width="${gw}" height="${gh}" rx="10" style="fill:url(#${id}-gl);stroke:${P.EDGE}" stroke-width="2"/>`
                + `<rect x="${gx - 8}" y="${gy - 12}" width="${gw + 16}" height="14" rx="4" style="fill:#4A505A;stroke:#2A2D33" stroke-width="1"/>`
                + `<path d="M${gx + 12},${gy + 18} V${gy + gh - 18}" style="stroke:#fff;stroke-linecap:round" stroke-width="7" opacity=".55"/></g>`;
            b += tx((jar.x0 + jar.x1) / 2, jar.bottom + 24, f.state === 'solid' ? 'a closed jar (dots: each particle\'s fixed place)' : 'a closed jar', { size: 13, anchor: 'middle', color: C.pencil });
            // the temperature scale: the substance's own melting and boiling points split it into the three states
            const sx = 360, sy0 = 96, sy1 = 350, Tmin = Math.max(1, s.mp * 0.5), Tmax = s.bp * 1.35;
            const Y = T => sy1 - (clamp(T, Tmin, Tmax) - Tmin) / (Tmax - Tmin) * (sy1 - sy0);
            b += `<g data-figpart="${esc(id)}:scale"><rect x="${sx}" y="${num(Y(s.mp), 1)}" width="22" height="${num(sy1 - Y(s.mp), 1)}" style="fill:#C9D8EA"/>`
                + `<rect x="${sx}" y="${num(Y(s.bp), 1)}" width="22" height="${num(Y(s.mp) - Y(s.bp), 1)}" style="fill:#7FAAE0"/>`
                + `<rect x="${sx}" y="${sy0}" width="22" height="${num(Y(s.bp) - sy0, 1)}" style="fill:#F4E3C8"/>`
                + `<rect x="${sx}" y="${sy0}" width="22" height="${sy1 - sy0}" style="fill:none;stroke:${C.ink}" stroke-width="1.3"/>`
                + [['solid', (Y(s.mp) + sy1) / 2], ['liquid', (Y(s.bp) + Y(s.mp)) / 2], ['gas', (sy0 + Y(s.bp)) / 2]].map(([k, y]) => tx(sx + 11, y + 4, k[0].toUpperCase(), { size: 13, anchor: 'middle', weight: 700, color: f.state === k ? C.ink : C.pencil })).join('')
                + line(sx + 22, Y(s.mp), sx + 34, Y(s.mp), C.ink, 1.3) + tx(sx + 38, Y(s.mp) + 5, `melts ${num(s.mp, 2)} K`, { size: 14 })
                + line(sx + 22, Y(s.bp), sx + 34, Y(s.bp), C.ink, 1.3) + tx(sx + 38, Y(s.bp) + 5, `boils ${num(s.bp, 2)} K`, { size: 14 })
                + `<path d="M${sx - 4},${num(Y(f.T), 1)} l-12,-7 v14 z" style="fill:${C.plus}"/>` + line(sx - 4, Y(f.T), sx + 26, Y(f.T), C.plus, 2.2)
                + tx(sx - 18, Y(f.T) + 5, `${num(f.T, 0)} K`, { size: 14, anchor: 'end', color: C.plus, weight: 700 }) + '</g>';
            if (p.values !== false) {
                b += tx(sx + 38, sy0 + 2, 'average speed', { size: 13, color: C.pencil }) + tx(sx + 38, sy0 + 20, `${fmtInt(f.v_rms)} m/s`, { size: 17, weight: 700 });
                if (f.state === 'gas' && f.gas_spacing_vs_liquid) b += tx(sx + 38, sy0 + 42, `~${num(f.gas_spacing_vs_liquid, 0)}× farther apart`, { size: 14, color: C.pencil }) + tx(sx + 38, sy0 + 58, 'than in the liquid', { size: 14, color: C.pencil });
            }
            wrap(desc, 78).forEach((ln, i) => { b += tx(20, 404 + i * 20, ln, { size: 15.5 }); });
            b += tx(W - 12, H - 8, f.state === 'liquid' && s.liquid_density_note ? s.liquid_density_note : 'particles drawn far slower than real: a real vibration takes about 10⁻¹³ s', { size: 12, anchor: 'end', color: C.pencil });
            return svgWrap(id, W, H, b, label || `${s.name} at ${num(f.T, 0)} K: ${f.state}`);
        }
    });

    /* ================================================================ tool: molecule (NCERT Chem 11 Figs 1.3, 1.4)
       Space-filling atoms and molecules. Every ball's size is the element's van der Waals radius (data/elements.json:
       how close another atom can come), its colour the element's CPK colour, and in a molecule the centres sit at the
       measured bond lengths and angles (gas phase; CRC Handbook / NIST CCCBDB), so the balls overlap by exactly as much
       as real bonded atoms do. Water is bent at 104.5° and carbon dioxide straight (180°) because that is where the
       measured atoms are, not because the drawing says so. A 3-D molecule (NH₃, CH₄) turns with a slider. */
    const MOLS = {
        H2: { name: 'hydrogen', bonds: [['H', 'H', 74.14]], shape: 'diatomic' },
        O2: { name: 'oxygen', bonds: [['O', 'O', 120.75]], shape: 'diatomic' },
        N2: { name: 'nitrogen', bonds: [['N', 'N', 109.77]], shape: 'diatomic' },
        Cl2: { name: 'chlorine', bonds: [['Cl', 'Cl', 198.8]], shape: 'diatomic' },
        HCl: { name: 'hydrogen chloride', bonds: [['Cl', 'H', 127.46]], shape: 'diatomic' },
        H2O: { name: 'water', centre: 'O', arm: ['H', 95.84], n: 2, angle: 104.45, shape: 'bent' },
        CO2: { name: 'carbon dioxide', centre: 'C', arm: ['O', 116.0], n: 2, angle: 180, shape: 'linear' },
        NH3: { name: 'ammonia', centre: 'N', arm: ['H', 101.2], n: 3, angle: 106.7, shape: 'pyramidal' },
        CH4: { name: 'methane', centre: 'C', arm: ['H', 108.7], n: 4, angle: 109.47, shape: 'tetrahedral' }
    };
    // atoms of a molecule with 3-D centres in pm (x right, y up, z towards the viewer); the central atom first
    function moleculeAtoms(key) {
        const m = MOLS[key];
        if (!m) throw new Error(`no molecule "${key}" (known: ${Object.keys(MOLS).join(', ')})`);
        if (m.bonds) { const [a, b, d] = m.bonds[0]; return [{ el: a, p: [-d / 2, 0, 0] }, { el: b, p: [d / 2, 0, 0] }]; }
        const [el, d] = m.arm, th = m.angle * Math.PI / 180, out = [{ el: m.centre, p: [0, 0, 0] }];
        if (m.n === 2) [-1, 1].forEach(sg => out.push({ el, p: [sg * d * Math.sin(th / 2), -d * Math.cos(th / 2), 0] }));
        if (m.n === 3) {                                  // cos θ = cos²α − ½ sin²α for three arms at 120° round the axis
            const ca = Math.sqrt((Math.cos(th) + 0.5) / 1.5), sa = Math.sqrt(1 - ca * ca);
            // one arm points away from the viewer, two towards the viewer on either side, so N is never hidden
            [0, 1, 2].forEach(k => { const f = 2 * Math.PI * k / 3 - Math.PI / 2; out.push({ el, p: [d * sa * Math.cos(f), -d * ca, d * sa * Math.sin(f)] }); });
        }
        if (m.n === 4) [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]].forEach(v => out.push({ el, p: v.map(c => c * d / Math.sqrt(3)) }));
        return out;
    }
    const vdw = sym => { const e = BY[sym], r = e && V(e, 'vdw_radius'); if (!r) throw new Error(`no van der Waals radius for ${sym}`); return r; };
    function moleculeFacts(key) {
        need();
        const m = MOLS[key], atoms = moleculeAtoms(key);
        const count = {};
        atoms.forEach(a => { count[a.el] = (count[a.el] || 0) + 1; });
        const order = key.match(/[A-Z][a-z]?/g);           // as the formula is written: H₂O, CO₂, NH₃
        const mass = order.map(s => count[s] * V(BY[s], 'atomic_mass')), M = mass.reduce((a, b) => a + b, 0);
        const d = (i, j) => Math.hypot(...[0, 1, 2].map(k => atoms[i].p[k] - atoms[j].p[k]));
        const angleAt = (c, i, j) => { const u = [0, 1, 2].map(k => atoms[i].p[k] - atoms[c].p[k]), v = [0, 1, 2].map(k => atoms[j].p[k] - atoms[c].p[k]); return Math.acos(Math.max(-1, Math.min(1, (u[0] * v[0] + u[1] * v[1] + u[2] * v[2]) / (Math.hypot(...u) * Math.hypot(...v))))) * 180 / Math.PI; };
        const formula = order.map(s => s + (count[s] > 1 ? subs(count[s]) : '')).join('');
        const small = Math.min(...mass);
        return {
            key, name: m.name, formula, shape: m.shape, atoms: atoms.length, count, M: Math.round(M * 1000) / 1000,
            atom_ratio: order.map(s => `${count[s]} ${s}`).join(' : '),
            mass_ratio: order.map((s, i) => `${s} ${num(mass[i], 3)}`).join(' : '), mass_ratio_simple: order.map((s, i) => num(mass[i] / small, 2)).join(' : '),
            bond_pm: atoms.length > 1 ? Math.round((m.bonds ? m.bonds[0][2] : m.arm[1]) * 100) / 100 : null,
            bond_angle: m.n ? Math.round(angleAt(0, 1, 2) * 100) / 100 : null,
            radii_pm: Object.fromEntries(order.map(s => [s, vdw(s)])), elements: order
        };
    }
    // the screen picture of a set of atoms: rotate (turn about the vertical axis, then a tilt), project, far ones first
    function placeAtoms(atoms, k, cx, cy, turn = 0, tilt = 0) {
        const a = turn * Math.PI / 180, b = tilt * Math.PI / 180;
        return atoms.map((at, i) => {
            const [x, y, z] = at.p, x1 = x * Math.cos(a) + z * Math.sin(a), z1 = -x * Math.sin(a) + z * Math.cos(a);
            const y2 = y * Math.cos(b) - z1 * Math.sin(b), z2 = y * Math.sin(b) * -1 + z1 * Math.cos(b);
            return { el: at.el, x: cx + x1 * k, y: cy - y2 * k, z: z2 + (i === 0 ? 1e-6 : 0), r: vdw(at.el) * k };
        }).sort((u, v) => u.z - v.z);
    }
    function ballGrads(id, els) {
        const P = F.paint;
        return [...new Set(els)].map(s => P.ballDef(`${id}-el-${s}`, V(BY[s], 'cpk_colour') || '#909090')).join('');
    }
    /* Overlapping spheres: what shows of each is the part on its own side of the plane where the two spheres' surfaces
       meet (the radical plane, at x = (d² + rA² − rB²) / 2d from A's centre). For centres at about the same depth that
       plane is seen edge-on, so each ball is clipped to its side of a straight line: exact for flat molecules seen face
       on. Balls at clearly different depths are simply drawn far ones first. */
    function drawBalls(id, placed, o = {}) {
        const P = F.paint, tag = `${id}-c${placed.length ? `${Math.round(placed[0].x)}-${Math.round(placed[0].y)}` : ''}`;
        let defs = '';
        const out = placed.map((b, i) => {
            const col = V(BY[b.el], 'cpk_colour') || '#909090', dark = P.lum(col) < 0.45;
            let ballSvg = P.ball(`${id}-el-${b.el}`, b.x, b.y, b.r, { stroke: 'rgba(0,0,0,.22)', sw: 0.8 });
            let lx = 0, ly = 0;                            // the symbol moves into the part of the ball that shows
            placed.forEach((q, j) => {
                if (j === i) return;
                const dx = q.x - b.x, dy = q.y - b.y, d = Math.hypot(dx, dy);
                if (!(d > 0.5) || d >= b.r + q.r || Math.abs((b.z - q.z) * (b.r / (vdw(b.el) || 1))) > 0.35 * Math.min(b.r, q.r)) return;
                const ux = dx / d, uy = dy / d, x = (d * d + b.r * b.r - q.r * q.r) / (2 * d), Lx = b.x + ux * x, Ly = b.y + uy * x, B = 4 * (b.r + q.r);
                const cut = Math.max(0, 1 - x / b.r);
                lx -= ux * cut; ly -= uy * cut;
                const pts = [[Lx - uy * B, Ly + ux * B], [Lx - uy * B - ux * B, Ly + ux * B - uy * B], [Lx + uy * B - ux * B, Ly - ux * B - uy * B], [Lx + uy * B, Ly - ux * B]];
                const cid = `${tag}-${i}-${j}`;
                defs += `<clipPath id="${cid}"><polygon points="${pts.map(pt => `${num(pt[0], 1)},${num(pt[1], 1)}`).join(' ')}"/></clipPath>`;
                ballSvg = `<g clip-path="url(#${cid})">${ballSvg}</g>`;
            });
            const ll = Math.hypot(lx, ly), sx = b.x + (ll > 0.01 ? lx / ll * Math.min(0.45, ll) * b.r : 0), sy = b.y + (ll > 0.01 ? ly / ll * Math.min(0.45, ll) * b.r : 0);
            return ballSvg + (o.symbols === false ? '' : `<text x="${num(sx, 1)}" y="${num(sy + b.r * 0.22, 1)}" font-size="${num(Math.max(11, Math.min(22, b.r * 0.62)), 1)}" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" style="fill:${dark ? '#FFFFFF' : '#1B1F2A'}">${esc(b.el)}</text>`);
        }).join('');
        return (defs ? `<defs>${defs}</defs>` : '') + out;
    }
    const atomName = s => V(BY[s], 'name').toLowerCase();
    function renderMoleculeRows(p, id, label) {
        const k = p.scale || 0.2, rows = p.rows, W = p.width || 620;
        const els = new Set();
        rows.forEach(r => { (r.atoms || []).forEach(s => els.add(s)); [r.join, ...(r.molecules || [])].filter(Boolean).forEach(f => moleculeAtoms(f).forEach(a => els.add(a.el))); });
        let s = `<defs>${ballGrads(id, [...els])}</defs>`, y = 14;
        const caption = (x, yy, lines, size = 16) => lines.map((ln, i) => tx(x, yy + i * 19, ln, { size, anchor: 'middle' })).join('');
        rows.forEach((r, ri) => {
            if (r.atoms) {
                const rs = r.atoms.map(sym => vdw(sym) * k), gap = 28, tot = rs.reduce((a, b) => a + 2 * b, 0) + gap * (rs.length - 1);
                let x = (W - tot) / 2, h = 2 * Math.max(...rs), cy = y + h / 2;
                r.atoms.forEach((sym, i) => { x += rs[i]; s += `<g data-figpart="${esc(id)}:atom-${esc(sym)}">${drawBalls(id, [{ el: sym, x, y: cy, r: rs[i], z: 0 }])}</g>`; x += rs[i] + gap; });
                y += h + 8;
                if (r.caption !== '') { s += caption(W / 2, y + 14, [r.caption || 'Atoms of different elements']); y += 30; }
            } else if (r.join) {
                const f = moleculeFacts(r.join), at = moleculeAtoms(r.join), mol = placeAtoms(at, k, 0, 0, 0, 12);
                const molW = Math.max(...mol.map(b => b.x + b.r)) - Math.min(...mol.map(b => b.x - b.r)), molH = Math.max(...mol.map(b => b.y + b.r)) - Math.min(...mol.map(b => b.y - b.r));
                // each atom gets a slot wide enough for its two-line caption
                const parts = at.map(a => vdw(a.el) * k), half = parts.map(r => Math.max(r, 54)), plus = 22, arrowW = 96;
                const tot = half.reduce((a, b) => a + 2 * b, 0) + plus * (parts.length - 1) + arrowW + Math.max(molW, 108);
                const h = Math.max(molH, 2 * Math.max(...parts)), cy = y + h / 2;
                let x = Math.max(10, (W - tot) / 2);
                const seen = {};
                at.forEach((a, i) => {
                    x += half[i];
                    s += `<g data-figpart="${esc(id)}:atom-${i}">${drawBalls(id, [{ el: a.el, x, y: cy, r: parts[i], z: 0 }])}</g>`;
                    s += caption(x, cy + h / 2 + 22, [seen[a.el] ? 'Another atom' : 'An atom of', seen[a.el] ? `of ${atomName(a.el)} (${a.el})` : `${atomName(a.el)} (${a.el})`]);
                    seen[a.el] = 1;
                    x += half[i];
                    if (i < at.length - 1) { s += tx(x + plus / 2, cy + 7, '+', { size: 24, anchor: 'middle' }); x += plus; }
                });
                x += Math.max(0, (108 - molW) / 2);
                s += `<line x1="${num(x + 16, 1)}" y1="${num(cy, 1)}" x2="${num(x + arrowW - 16, 1)}" y2="${num(cy, 1)}" style="stroke:${C.ink}" stroke-width="1.6"/><path d="M${num(x + arrowW - 16, 1)},${num(cy, 1)} l-10,-5 v10 z" style="fill:${C.ink}"/>`;
                x += arrowW;
                const mcx = x + molW / 2;
                s += `<g data-figpart="${esc(id)}:molecule">${drawBalls(id, placeAtoms(at, k, mcx, cy, 0, 12))}</g>`;
                s += caption(mcx, cy + h / 2 + 22, ['A molecule of', `${f.name} (${f.formula})`]);
                y += h + 62;
            } else if (r.molecules) {
                const ms = r.molecules.map(fk => ({ fk, f: moleculeFacts(fk), pl: placeAtoms(moleculeAtoms(fk), k, 0, 0, 0, 12) }));
                ms.forEach(m => { m.w = Math.max(...m.pl.map(b => b.x + b.r)) - Math.min(...m.pl.map(b => b.x - b.r)); m.h = Math.max(...m.pl.map(b => b.y + b.r)) - Math.min(...m.pl.map(b => b.y - b.r)); m.ox = -Math.min(...m.pl.map(b => b.x - b.r)); m.oy = -Math.min(...m.pl.map(b => b.y - b.r)); });
                const gap = 90, tot = ms.reduce((a, m) => a + m.w, 0) + gap * (ms.length - 1), h = Math.max(...ms.map(m => m.h));
                let x = (W - tot) / 2;
                ms.forEach((m, i) => {
                    const top = y + (h - m.h) / 2;
                    s += `<g data-figpart="${esc(id)}:mol-${esc(m.fk)}">${drawBalls(id, m.pl.map(b => Object.assign({}, b, { x: b.x + x + m.ox, y: b.y + top + m.oy })))}</g>`;
                    const nm = m.f.name.charAt(0).toUpperCase() + m.f.name.slice(1);
                    s += caption(x + m.w / 2, y + h + 26, (r.captions && r.captions[i]) ? [r.captions[i]] : [`${nm} molecule`, `(${m.f.formula})`], 18);
                    x += m.w + gap;
                });
                y += h + 70;
            }
            if (ri < rows.length - 1) y += 10;
        });
        s += tx(W - 8, y + 6, 'sizes: van der Waals radii; centres at measured bond lengths', { size: 11.5, anchor: 'end', color: C.pencil });
        return svgWrap(id, W, y + 14, s, label || 'Atoms and molecules');
    }
    const JOIN_END = 3.2;
    const tiltOf = key => (MOLS[key].n >= 3 ? 28 : 14);          // a 3-D molecule is seen more from above
    F.register('molecule', {
        title: 'Atoms and molecules as space-filling balls (real sizes, bond lengths and angles)',
        use_when: 'Atoms of elements and molecules of elements and compounds (NCERT Chem 11 Figs 1.3, 1.4; Ch 4 bonding): '
            + 'H₂, O₂, N₂, Cl₂, HCl, H₂O, CO₂, NH₃, CH₄. Ball size = van der Waals radius, colour = CPK, centres at the measured '
            + 'bond lengths and angles (water bent 104.5°, CO₂ straight). rows draws a book layout (a row of atoms, '
            + '"atom + atom → molecule", molecules side by side); formula draws one molecule: Play joins its atoms, a slider '
            + 'turns it to show its 3-D shape; the readout gives the fixed ratio of atoms and of masses.',
        subjects: ['Chemistry'],
        params: {
            formula: { type: 'string', enum: Object.keys(MOLS), desc: 'one molecule, large (the understanding view)' },
            rows: { type: 'array', desc: 'book layout: rows of {atoms: ["H","O",…], caption} | {join: "H2"} | {molecules: ["H2O","CO2"], captions?}' },
            turn: { type: 'number', min: 0, max: 360, desc: 'formula: turn about the vertical axis, degrees (a slider)' },
            angles: { type: 'boolean', desc: 'formula: mark the bond angle and length (default true)' },
            scale: { type: 'number', min: 0.05, max: 0.6, desc: 'rows: px per pm (default 0.2)' },
            at: { type: 'number', min: 0, desc: 'formula: time when played, s: the atoms come together' }
        },
        parts: 'atom-<symbol> or atom-<i>, molecule, mol-<formula> (rows); atom-<i>, angle, bond (formula)',
        example: { formula: 'H2O' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            if (!!p.formula === !!p.rows) return ['give formula or rows'];
            (p.rows || []).forEach((r, i) => {
                if (!r || typeof r !== 'object') return errs.push(`rows[${i}] must be an object`);
                (r.atoms || []).forEach(s => { if (!BY[s] || !V(BY[s], 'vdw_radius')) errs.push(`rows[${i}]: no van der Waals radius for "${s}"`); });
                [r.join, ...(r.molecules || [])].filter(Boolean).forEach(f => { if (!MOLS[f]) errs.push(`rows[${i}]: no molecule "${f}"`); });
                if (!r.atoms && !r.join && !r.molecules) errs.push(`rows[${i}] needs atoms, join or molecules`);
            });
            return errs;
        },
        controls: p => (p.formula && MOLS[p.formula].n >= 2 && p.turn != null ? [{ param: 'turn', label: 'turn it', min: 0, max: 360, step: 2, unit: '°' }] : []),
        animate: { param: 'at', end: p => (p.formula ? JOIN_END : 0), label: 't' },
        compute(p) {
            if (p.rows) return { rows: p.rows.map(r => r.atoms ? { atoms: r.atoms, radii_pm: r.atoms.map(vdw) } : r.join ? moleculeFacts(r.join) : { molecules: r.molecules.map(moleculeFacts) }) };
            return moleculeFacts(p.formula);
        },
        readout(p) {
            if (!p.formula) return [];
            const f = moleculeFacts(p.formula), joined = p.at == null || p.at >= JOIN_END - 0.6;
            const rows = [['molecule', `${f.formula}, ${f.name}: ${f.atoms} atoms (${f.atom_ratio})`]];
            if (!joined) return rows.concat([['now', 'separate atoms coming together']]);
            rows.push(['by mass', `${f.mass_ratio} = ${f.mass_ratio_simple} (always: a fixed ratio)`, 'good']);
            rows.push(['bond', `${f.bond_pm} pm between centres; the balls overlap`]);
            if (f.bond_angle != null) rows.push(['angle', `${num(f.bond_angle, 1)}°: ${f.shape}`]);
            rows.push(['molar mass', `${num(f.M, 3)} g/mol`]);
            return rows;
        },
        render(p, id, label) {
            if (p.rows) return renderMoleculeRows(p, id, label);
            const f = moleculeFacts(p.formula), at = moleculeAtoms(p.formula);
            const W = 600, H = 420, k = Math.min(0.62, 300 / (2 * Math.max(...at.map(a => Math.hypot(...a.p) + vdw(a.el))))), cx = W / 2, cy = 214;
            const t = p.at == null ? JOIN_END : clamp(p.at, 0, JOIN_END), u = ease((t - 0.3) / 2.2);
            // apart at the start (each atom on its own, as in "atom + atom"), then each moves straight to its place
            const moving = at.map((a, i) => {
                if (at.length === 2 && MOLS[p.formula].bonds) { const dir = Math.sign(a.p[0]); return { el: a.el, p: [a.p[0] + dir * (1 - u) * 1.3 * vdw(a.el), 0, 0] }; }
                if (i === 0) return a;
                const L = Math.hypot(...a.p), extra = (1 - u) * 1.6 * vdw(a.el);
                return { el: a.el, p: a.p.map(c => c * (L + extra) / L) };
            });
            const pl = placeAtoms(moving, k, cx, cy, p.turn || 0, tiltOf(p.formula));
            let s = `<defs>${ballGrads(id, at.map(a => a.el))}</defs>`;
            const nm = f.name.charAt(0).toUpperCase() + f.name.slice(1);
            s += tx(20, 30, `${nm} (${f.formula})`, { size: 22, weight: 700 }) + tx(20, 52, u < 1 ? `${f.atom_ratio.replace(/ : /g, ' + ')}: atoms coming together` : `${f.atom_ratio.replace(/ : /g, ' and ')} atoms, joined in a fixed ratio`, { size: 15, color: C.pencil });
            s += `<g data-figpart="${esc(id)}:atoms">${drawBalls(id, pl)}</g>`;
            if (u >= 1 && p.angles !== false && at.length > 1) {
                // the centres and bonds as a thin skeleton on top, with the measured angle and length
                const ctr = placeAtoms([at[0]], k, cx, cy, p.turn || 0, tiltOf(p.formula))[0], arms = placeAtoms(at.slice(1), k, cx, cy, p.turn || 0, tiltOf(p.formula));
                let sk = '';
                if (MOLS[p.formula].bonds) { const [A, B] = placeAtoms(at, k, cx, cy, p.turn || 0, tiltOf(p.formula)); sk += line(A.x, A.y, B.x, B.y, C.ink, 1.6, '4 3') + circle(A.x, A.y, 3, C.ink) + circle(B.x, B.y, 3, C.ink); }
                else arms.forEach(b => { sk += line(ctr.x, ctr.y, b.x, b.y, C.ink, 1.6, '4 3') + circle(b.x, b.y, 3, C.ink); });
                sk += circle(ctr.x, ctr.y, 3, C.ink);
                s += `<g data-figpart="${esc(id)}:bond" opacity=".9">${sk}</g>`;
                if (MOLS[p.formula].n && !(p.turn % 180) && MOLS[p.formula].n === 2) {
                    const [b1, b2] = arms, a1 = Math.atan2(b1.y - ctr.y, b1.x - ctr.x), a2 = Math.atan2(b2.y - ctr.y, b2.x - ctr.x), R = 34;
                    const big = f.bond_angle > 179;
                    const arc = big ? `M${num(ctr.x + R * Math.cos(a1), 1)},${num(ctr.y + R * Math.sin(a1), 1)} A${R},${R} 0 0 1 ${num(ctr.x + R * Math.cos(a2), 1)},${num(ctr.y + R * Math.sin(a2), 1)}`
                        : `M${num(ctr.x + R * Math.cos(a1), 1)},${num(ctr.y + R * Math.sin(a1), 1)} A${R},${R} 0 0 0 ${num(ctr.x + R * Math.cos(a2), 1)},${num(ctr.y + R * Math.sin(a2), 1)}`;
                    s += `<g data-figpart="${esc(id)}:angle"><path d="${arc}" style="fill:none;stroke:${C.val}" stroke-width="2.4"/>`
                        + `<text x="${num(ctr.x, 1)}" y="${num(big ? ctr.y - R - 10 : ctr.y + R + 50, 1)}" font-size="20" font-weight="700" text-anchor="middle" style="fill:${C.val};stroke:#fff;stroke-width:4;paint-order:stroke">${num(f.bond_angle, 1)}°</text></g>`;
                }
            }
            const yb = H - 70;
            if (u >= 1) {
                s += tx(20, yb, `bond length ${f.bond_pm} pm (centre to centre)${f.bond_angle != null ? `; angle ${num(f.bond_angle, 1)}°, ${f.shape}` : ''}`, { size: 15 });
                s += tx(20, yb + 22, `by mass ${f.mass_ratio} = ${f.mass_ratio_simple}: every ${f.name} molecule, so every sample`, { size: 15, color: C.green });
            }
            s += tx(W - 10, H - 8, 'balls: van der Waals radii (data); centres: measured gas-phase bond lengths and angles', { size: 11.5, anchor: 'end', color: C.pencil });
            return svgWrap(id, W, H, s, label || `${f.name} molecule`);
        }
    });

    /* ================================================================ tool: gas_volumes (NCERT Chem 11 Fig 1.9)
       Gay-Lussac's law of gaseous volumes explained by Avogadro: every box of one volume holds the same number of
       molecules (same temperature and pressure), so a balanced equation's coefficients ARE the volume ratio: 2 H₂ + O₂ →
       2 H₂O is 2 volumes + 1 volume → 2 volumes. Play breaks each molecule into its atoms and builds the products from
       exactly those atoms (none made, none lost). The Dalton model (gases as single atoms, as Dalton believed) shows why
       he could not explain it: 2 volumes of H and 1 of O atoms can make only 1 volume of H₂O, but experiment gives 2.
       The number in each box is real: N = pV/(k_B T) at the chosen volume, 373.15 K (water is a vapour) and 1 atm. */
    const REACTIONS = {
        water: { name: 'hydrogen + oxygen → water vapour', reactants: [['H2', 2], ['O2', 1]], products: [['H2O', 2]], dalton: { H2: 'H', O2: 'O' } },
        hcl: { name: 'hydrogen + chlorine → hydrogen chloride', reactants: [['H2', 1], ['Cl2', 1]], products: [['HCl', 2]], dalton: { H2: 'H', Cl2: 'Cl' } },
        ammonia: { name: 'nitrogen + hydrogen → ammonia', reactants: [['N2', 1], ['H2', 3]], products: [['NH3', 2]], dalton: { N2: 'N', H2: 'H' } }
    };
    const GAS_T = 373.15, ATM = 101325;
    const gasName = key => (MOLS[key] ? MOLS[key].name : atomName(key)) + (key === 'H2O' ? ' vapour' : '');
    // one scene: boxes, each molecule's atoms before (in the reactant boxes) and after (in the product box)
    function gasScene(p) {
        need();
        const R = REACTIONS[p.reaction || 'water'], n = p.per_volume || 6, dalton = p.model === 'dalton';
        const BW = 150, BH = 150;
        // one scale for the whole figure: the largest molecule must fit a grid cell in every box (see fill below)
        const keys = R.reactants.map(([q]) => q).concat(R.products.map(([q]) => q));
        const extMax = Math.max(...keys.map(q => Math.max(...moleculeAtoms(q).map(a => Math.hypot(...a.p) + vdw(a.el)))));
        const cellOf = (count, w, h) => { const cols = Math.max(1, Math.round(Math.sqrt(count * w / h) + 0.49)), rows = Math.ceil(count / cols); return { cols, rows, cw: (w - 8) / cols, ch: (h - 8) / rows }; };
        const prodN = n * R.products[0][1], cells = [cellOf(n, BW, BH), cellOf(prodN, BW * R.products[0][1], BH), cellOf(n, BW, BH)];
        const k = Math.min(0.1, Math.min(...cells.map(c => Math.min(c.cw, c.ch))) / 2 / (extMax + 25));
        const DX = 26, DY = 20, PLUS = 44, ARROW = 70, top = dalton ? 104 : (p.at != null || p.counts) ? 84 : 30;
        const rnd = F.paint.rand(29);
        const boxes = [];
        let x = 16;
        R.reactants.forEach(([key, vols]) => {
            for (let v = 0; v < vols; v++) {
                boxes.push({ x, y: top + DY, w: BW, h: BH, key: dalton ? R.dalton[key] : key, vols: 1, side: 'in', caption: ['1 volume of', gasName(key)] });
                x += BW + DX + PLUS;
            }
        });
        x += ARROW - PLUS;
        // products: Avogadro gives the coefficients as volumes; Dalton's single atoms give what the atoms can make
        const prodKey = R.products[0][0];
        const atomsIn = {};
        R.reactants.forEach(([key, vols]) => moleculeAtoms(key).forEach(a => { atomsIn[a.el] = (atomsIn[a.el] || 0) + vols * n * (dalton ? 1 / moleculeAtoms(key).length : 1); }));
        const need1 = {};
        moleculeAtoms(prodKey).forEach(a => { need1[a.el] = (need1[a.el] || 0) + 1; });
        const nProd = Math.floor(Math.min(...Object.keys(need1).map(el => atomsIn[el] / need1[el])) + 1e-9);
        const prodVols = nProd / n;
        boxes.push({ x, y: top + DY, w: BW * Math.max(1, prodVols), h: BH, key: prodKey, vols: prodVols, side: 'out', caption: [`${prodVols === 1 ? '1 volume' : `${num(prodVols, 2)} volumes`} of`, gasName(prodKey)] });
        const W = x + BW * Math.max(1, prodVols) + DX + 16, H = top + DY + BH + 66;
        // place molecules in a box: a grid of cells (enough for the count), a random choice of cells, a random shift and
        // turn inside each cell, so they look scattered but never touch
        const fill = (b, key, count) => {
            const at = MOLS[key] ? moleculeAtoms(key) : [{ el: key, p: [0, 0, 0] }];
            const ext = Math.max(...at.map(a => Math.hypot(...a.p) + vdw(a.el))) * k;
            const { cols, rows, cw, ch } = cellOf(count, b.w, b.h);
            const cells = [];
            for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) cells.push([c, r]);
            for (let i = cells.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [cells[i], cells[j]] = [cells[j], cells[i]]; }
            return cells.slice(0, count).map(([c, r]) => {
                const sx = Math.max(0, cw / 2 - ext - 2), sy = Math.max(0, ch / 2 - ext - 2);
                return { cx: b.x + 4 + (c + 0.5) * cw + (rnd() - 0.5) * 2 * sx, cy: b.y + 4 + (r + 0.5) * ch + (rnd() - 0.5) * 2 * sy, ext, th: rnd() * 2 * Math.PI, key, at };
            });
        };
        const before = [], after = [];
        boxes.filter(b => b.side === 'in').forEach(b => fill(b, b.key, n).forEach(m => before.push(m)));
        fill(boxes[boxes.length - 1], prodKey, nProd).forEach(m => after.push(m));
        // where each atom is drawn: rotate the molecule's atoms in the page, scaled
        const atomXY = m => m.at.map(a => ({ el: a.el, x: m.cx + (a.p[0] * Math.cos(m.th) - a.p[1] * Math.sin(m.th)) * k, y: m.cy - (a.p[0] * Math.sin(m.th) + a.p[1] * Math.cos(m.th)) * k, z: a.p[2], r: vdw(a.el) * k }));
        const src = [];
        before.forEach((m, mi) => atomXY(m).forEach(a => src.push(Object.assign(a, { mol: mi }))));
        // each product atom takes the next unused reactant atom of its element, so whole molecules stay together where they can
        const used = new Set(), moves = [];
        after.forEach((m, mi) => atomXY(m).forEach(a => {
            const j = src.findIndex((s, i) => !used.has(i) && s.el === a.el);
            if (j >= 0) { used.add(j); moves.push({ from: src[j], to: a, mol: mi }); }
        }));
        const left = src.filter((s, i) => !used.has(i));
        const vol_L = (p.volume_mL || 100) / 1000;
        return { R, n, dalton, k, boxes, before, after, src, moves, left, nProd, prodVols, W, H, top, DX, DY, atomXY,
            molecules_per_volume: ATM * vol_L / 1000 / (SCI.K.kB * GAS_T) };
    }
    function drawGasBox(id, b, DX, DY, inner) {
        const { x, y, w, h } = b;
        const gid = `${id}-box`;
        let s = `<path d="M${x + DX},${y - DY} H${num(x + w + DX, 1)} V${num(y + h - DY, 1)} H${x + DX} Z" style="fill:url(#${gid})"/>`
            + `<path d="M${x},${y} L${x + DX},${y - DY} M${x},${y + h} L${x + DX},${y + h - DY} V${y - DY}" style="fill:none;stroke:#8A929C" stroke-width="1.1"/>`
            + `<path d="M${x},${y + h} H${num(x + w, 1)} L${num(x + w + DX, 1)},${num(y + h - DY, 1)} H${x + DX} Z" style="fill:#C9CED5;opacity:.55"/>`;
        s += inner;
        s += `<path d="M${num(x + w, 1)},${y} L${num(x + w + DX, 1)},${y - DY} V${num(y + h - DY, 1)} L${num(x + w, 1)},${y + h} Z" style="fill:#AEB5BE;opacity:.55;stroke:#4A525C" stroke-width="1.4"/>`
            + `<path d="M${x},${y} L${x + DX},${y - DY} H${num(x + w + DX, 1)} L${num(x + w, 1)},${y} Z" style="fill:#E4E7EB;opacity:.6;stroke:#4A525C" stroke-width="1.4"/>`
            + `<rect x="${x}" y="${y}" width="${num(w, 1)}" height="${h}" style="fill:rgba(255,255,255,.08);stroke:#3A4250" stroke-width="1.8"/>`;
        return s;
    }
    const GAS_SPLIT = 1, GAS_FLY = 2.6, GAS_END = GAS_SPLIT + GAS_FLY + 0.8;
    F.register('gas_volumes', {
        title: 'Gay-Lussac and Avogadro: molecules in equal volumes of gas',
        use_when: 'Law of gaseous volumes and Avogadro\'s law (NCERT Chem 11 Fig 1.9; Ch 5): two volumes of hydrogen + one '
            + 'of oxygen give two volumes of water vapour because every volume holds the same number of molecules. Play: the '
            + 'molecules break into atoms and the atoms rebuild the products (counted). model "dalton" (gases as single '
            + 'atoms) shows why Dalton could not explain it. Also H₂ + Cl₂ → 2 HCl and N₂ + 3 H₂ → 2 NH₃.',
        subjects: ['Chemistry'],
        params: {
            reaction: { type: 'string', enum: Object.keys(REACTIONS), desc: 'default "water"' },
            model: { type: 'string', enum: ['avogadro', 'dalton'], desc: '"dalton": gases as single atoms (what Dalton believed)' },
            per_volume: { type: 'number', min: 2, max: 8, desc: 'molecules drawn in each volume (default 6, as the book)' },
            counts: { type: 'boolean', desc: 'write the number of molecules on each box and a headline' },
            volume_mL: { type: 'number', min: 1, max: 1000, desc: 'what one volume is, mL (a slider; default 100, as the book\'s 100 mL)' },
            at: { type: 'number', min: 0, desc: 'time when played, s: the molecules break up and rebuild' }
        },
        parts: 'box-<i> (left to right), molecules, atoms',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            if (p.per_volume != null && !Number.isInteger(p.per_volume)) return ['per_volume must be a whole number'];
            return [];
        },
        controls: p => (p.volume_mL != null ? [{ param: 'volume_mL', label: 'one volume', min: 10, max: 1000, step: 10, unit: 'mL' }] : []),
        animate: { param: 'at', end: () => GAS_END, label: 't' },
        compute(p) {
            const sc = gasScene(p), count = list => { const c = {}; list.forEach(a => { c[a.el] = (c[a.el] || 0) + 1; }); return c; };
            const vols = sc.R.reactants.map(([, v]) => v).concat([sc.prodVols]);
            return {
                reaction: sc.R.name, model: sc.dalton ? 'dalton' : 'avogadro', volumes: vols, volume_ratio: vols.map(v => num(v, 2)).join(' : '),
                molecules_drawn: sc.boxes.map(b => (b.side === 'in' ? sc.n : sc.nProd)), atoms_before: count(sc.src), atoms_after: count(sc.moves.map(m => m.to)),
                atoms_left_over: sc.left.length, experiment_volumes: sc.R.products[0][1], explains_experiment: Math.abs(sc.prodVols - sc.R.products[0][1]) < 1e-9 && !sc.left.length,
                one_volume_mL: p.volume_mL || 100, molecules_per_volume: sc.molecules_per_volume, temperature_K: GAS_T, pressure_Pa: ATM
            };
        },
        readout(p) {
            const c = this.compute(p), sci = v => { const e = Math.floor(Math.log10(v)); return `${num(v / 10 ** e, 2)} × 10${sup(e)}`; };
            const rows = [['volumes', `${c.volume_ratio} (experiment: ${c.volumes.slice(0, -1).join(' : ')} : ${c.experiment_volumes})`, c.explains_experiment ? 'good' : 'bad'],
                ['atoms', Object.keys(c.atoms_before).map(el => `${el} ${c.atoms_before[el]} → ${c.atoms_after[el] || 0}`).join(', ') + (c.atoms_left_over ? ` (${c.atoms_left_over} would have to split)` : ': none made, none lost')]];
            rows.push(['in each volume', `${c.one_volume_mL} mL holds ${sci(c.molecules_per_volume)} molecules (pV = Nk_BT at 373 K, 1 atm)`]);
            return rows;
        },
        render(p, id, label) {
            const sc = gasScene(p), t = p.at == null ? null : clamp(p.at, 0, GAS_END), P = F.paint;
            const els = new Set(sc.src.map(a => a.el));
            let s = `<defs><linearGradient id="${id}-box" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9AA1AB"/><stop offset="0.55" stop-color="#D5D9DE"/><stop offset="1" stop-color="#F4F5F7"/></linearGradient>${ballGrads(id, [...els])}</defs>`;
            const u = t == null ? 0 : ease((t - GAS_SPLIT) / GAS_FLY), split = t != null && t >= GAS_SPLIT, done = t != null && t >= GAS_SPLIT + GAS_FLY;
            const inside = {};
            sc.boxes.forEach((b, i) => { inside[i] = ''; });
            const boxOf = (x, y) => sc.boxes.findIndex(b => x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h);
            let flying = '';
            const last = sc.boxes.length - 1, mol = m => drawBalls(id, placeAtomsFlat(sc.atomXY(m)));
            // the book shows both sides; played: reactants first, then atoms in flight, then the products
            if (t == null || !split) sc.before.forEach(m => { inside[boxOf(m.cx, m.cy)] += mol(m); });
            if (t == null || done) sc.after.forEach(m => { inside[last] += mol(m); });
            if (split && !done) {
                // each atom travels from its place in a reactant molecule to its place in a product molecule
                sc.moves.forEach((mv, i) => {
                    const lift = 40 + 30 * Math.sin(i * 1.7);
                    const x = lerp(mv.from.x, mv.to.x, u), y = lerp(mv.from.y, mv.to.y, u) - Math.sin(Math.PI * u) * lift;
                    flying += drawBalls(id, [{ el: mv.from.el, x, y, r: mv.from.r, z: 0 }], { symbols: false });
                });
            }
            // atoms no product could use (never for these reactions, by the atom count) stay, ringed
            if (split) sc.left.forEach(a => { flying += drawBalls(id, [Object.assign({}, a, { z: 0 })], { symbols: false }) + circle(a.x, a.y, a.r + 3, 'none', C.plus, 2); });
            sc.boxes.forEach((b, i) => {
                s += `<g data-figpart="${esc(id)}:box-${i}">${drawGasBox(id, b, sc.DX, sc.DY, inside[i])}`;
                s += b.caption.map((ln, j) => tx(b.x + b.w / 2 + sc.DX / 2, b.y + b.h + 26 + j * 19, ln, { size: 17, anchor: 'middle' })).join('');
                if (p.counts || p.at != null || sc.dalton) {
                    const nIn = b.side === 'in' ? sc.n : sc.nProd;
                    s += tx(b.x + b.w / 2 + sc.DX / 2, b.y - sc.DY - 8, `${nIn} ${sc.dalton && b.side === 'in' ? 'atoms' : 'molecules'}`, { size: 14, anchor: 'middle', weight: 700, color: C.ink });
                }
                s += '</g>';
                const nb = sc.boxes[i + 1];
                if (nb) {
                    const gx = (b.x + b.w + sc.DX + nb.x) / 2, gy = b.y + b.h / 2;
                    s += nb.side === 'out' ? `<path d="M${num(gx - 18, 1)},${gy} H${num(gx + 12, 1)}" style="stroke:${C.ink}" stroke-width="2.4"/><path d="M${num(gx + 20, 1)},${gy} l-12,-7 v14 z" style="fill:${C.ink}"/>` : tx(gx, gy + 10, '+', { size: 30, anchor: 'middle' });
                }
            });
            s += `<g data-figpart="${esc(id)}:atoms">${flying}</g>`;
            if (p.counts || p.at != null || sc.dalton) {
                const c = this.compute(p);
                const head = sc.dalton ? 'Dalton: gases made of single atoms' : 'Avogadro: equal volumes hold equal numbers of molecules';
                const sub = sc.dalton
                    ? (c.explains_experiment ? '' : `the atoms can make only ${num(sc.prodVols, 2)} volume of ${gasName(sc.R.products[0][0])}; experiment gives ${c.experiment_volumes}. To get ${c.experiment_volumes}, each atom would have to split in two: but atoms are indivisible`)
                    : `${sc.R.reactants.map(([k, v]) => `${v > 1 ? v + ' ' : ''}${moleculeFacts(k).formula}`).join(' + ')} → ${sc.R.products.map(([k, v]) => `${v > 1 ? v + ' ' : ''}${moleculeFacts(k).formula}`).join(' + ')}: the coefficients are the volumes, ${c.volume_ratio}`;
                s += tx(16, 26, head, { size: 20, weight: 700, color: sc.dalton && !c.explains_experiment ? C.plus : C.ink });
                wrap(sub, 110).slice(0, 2).forEach((ln, i) => { s += tx(16, 46 + i * 17, ln, { size: 14.5, color: sc.dalton ? C.plus : C.pencil }); });
            }
            return svgWrap(id, sc.W, sc.H, s, label || 'Two volumes of hydrogen react with one volume of oxygen to give two volumes of water vapour');
        }
    });
    // atoms already laid out flat on the page: far ones first (for 3-D molecules), as drawBalls expects
    const placeAtomsFlat = list => list.slice().sort((a, b) => a.z - b.z);

    /* ================================================================ tool: mole_samples (NCERT Chem 11 Fig 1.11, Option A)
       One mole of several substances side by side, drawn to ONE scale: the same number of particles, 6.022 × 10²³, in
       very different masses and volumes. Mass = n × molar mass, the molar mass added up from data/elements.json (the
       book's atomic masses); volume = mass ÷ density (elements: the data's density; compounds: COMPOUNDS below, CRC
       Handbook, 25 °C unless noted). A solid is drawn as its own volume (crystal density; a loose powder takes more
       room), as a heap with a 31° slope (a typical angle of repose); a metal as a cube; a liquid in a 100 mL beaker. */
    const COMPOUNDS = {
        H2O: { name: 'water', density: 0.9970, look: 'liquid', colour: '#BFE0F7', entity: 'molecules', note: '25 °C' },
        NaCl: { name: 'sodium chloride', density: 2.165, look: 'crystals', colour: '#F4F4F2', entity: 'formula units (Na⁺Cl⁻)' },
        C12H22O11: { name: 'sucrose (sugar)', density: 1.587, look: 'crystals', colour: '#FBFAF5', entity: 'molecules' },
        'CuSO4·5H2O': { name: 'copper sulfate (blue vitriol)', density: 2.286, look: 'crystals', colour: '#2F7FD6', entity: 'formula units' },
        C6H12O6: { name: 'glucose', density: 1.562, look: 'powder', colour: '#FAF8F0', entity: 'molecules', note: 'α-D-glucose' },
        C2H5OH: { name: 'ethanol', density: 0.7893, look: 'liquid', colour: '#EAF4FB', entity: 'molecules', note: '20 °C' }
    };
    const MOLE_DEFAULT = ['H2O', 'NaCl', 'C12H22O11', 'CuSO4·5H2O', 'Fe', 'S'];
    // CuSO4·5H2O → CuSO₄·5H₂O: a number at the start of a part counts the part, every other number is a subscript
    const fmtFormula = f => f.split('·').map(pt => { const m = /^(\d*)(.*)$/.exec(pt); return m[1] + subs(m[2]); }).join('·');
    function moleSample(key, n) {
        need();
        let name, rho, look, colour, entity, M, src;
        if (COMPOUNDS[key]) {
            const c = COMPOUNDS[key];
            M = chemCore().molarMass(key);
            ({ name, look, colour, entity } = c); rho = c.density; src = `CRC Handbook${c.note ? ` (${c.note})` : ''}`;
        } else {
            const e = BY[key];
            if (!e) throw new Error(`unknown substance "${key}"`);
            const st = V(e, 'state');
            if (st === 'gas' || !V(e, 'density')) throw new Error(`${key} is a gas at room temperature: one mole fills about 24.8 L (see gas_volumes)`);
            name = V(e, 'name').toLowerCase(); rho = V(e, 'density'); M = V(e, 'atomic_mass'); entity = 'atoms'; src = 'data/elements.json';
            look = st === 'liquid' ? 'liquid' : V(e, 'metal_type') === 'metal' ? 'metal' : 'powder';
            colour = V(e, 'cpk_colour') || '#9AA0A8';
        }
        const mass = n * M, vol = mass / rho;
        return { key, formula: COMPOUNDS[key] ? fmtFormula(key) : key, name, molar_mass: Math.round(M * 1000) / 1000, moles: n, mass_g: mass, volume_cm3: vol, density: rho,
            particles: n * SCI.K.NA, entity, look, colour, source: src };
    }
    // size on the page at 1 px per cm: a heap (radius r, height 0.6 r), a cube (side a) or a beaker (fixed, 5 cm across)
    const heapR = v => Math.cbrt(3 * v / (Math.PI * 0.6));
    const footprint = s => (s.look === 'liquid' ? 6 : s.look === 'metal' ? 1.5 * Math.cbrt(s.volume_cm3) + 1.5 : 2 * heapR(s.volume_cm3) + 1.6);
    F.register('mole_samples', {
        title: 'One mole of various substances, drawn to scale (same number of particles, different mass and volume)',
        use_when: 'The mole and molar mass (NCERT Chem 11 Fig 1.11, §1.8; Ch 1 problems): one mole of water, salt, sugar, '
            + 'copper sulfate, iron, sulfur … each 6.022 × 10²³ particles, mass = molar mass (from the data), volume = mass ÷ '
            + 'density, all drawn to one scale. A slider changes the number of moles; tap the chips to choose substances.',
        subjects: ['Chemistry'],
        params: {
            substances: { type: 'array', desc: `up to 6: compounds ${Object.keys(COMPOUNDS).join(', ')} or any solid or liquid element symbol (default ${MOLE_DEFAULT.join(', ')})` },
            moles: { type: 'number', min: 0.1, max: 3, desc: 'amount of each, mol (a slider; default 1)' },
            chips: { type: 'boolean', desc: 'show the substance chips to tap (the understanding view)' },
            values: { type: 'boolean', desc: 'false hides the masses and volumes' }
        },
        parts: 'sample-<key> for each sample, scale',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            const list = p.substances || MOLE_DEFAULT;
            if (!list.length || list.length > 6) return ['substances: 1 to 6'];
            if (new Set(list).size !== list.length) return ['substances: each once'];
            list.forEach(k => { try { moleSample(k, 1); } catch (e) { errs.push(e.message); } });
            return errs;
        },
        controls: p => (p.moles != null ? [{ param: 'moles', label: 'amount', min: 0.1, max: 3, step: 0.1, unit: 'mol' }] : []),
        act(p, action) {
            const m = /^sub:(.+)$/.exec(action || '');
            if (!m || !p.chips) return null;
            const list = (p.substances || MOLE_DEFAULT).slice(), i = list.indexOf(m[1]);
            if (i >= 0) { if (list.length > 1) list.splice(i, 1); else return null; } else if (list.length < 6) list.push(m[1]); else return null;
            return Object.assign({}, p, { substances: list });
        },
        compute(p) {
            const n = p.moles || 1, list = (p.substances || MOLE_DEFAULT).map(k => moleSample(k, n));
            return { moles: n, avogadro: SCI.K.NA, samples: list.map(s => Object.assign({}, s, { mass_g: Math.round(s.mass_g * 1000) / 1000, volume_cm3: Math.round(s.volume_cm3 * 100) / 100 })) };
        },
        readout(p) {
            const c = this.compute(p), sci = v => { const e = Math.floor(Math.log10(v)); return `${(v / 10 ** e).toFixed(3)} × 10${sup(e)}`; };
            return [['each', `${num(c.moles, 1)} mol = ${sci(c.moles * c.avogadro)} particles`]].concat(c.samples.map(s => [s.formula, `${num(s.mass_g, 2)} g, ${num(s.volume_cm3, 1)} cm³`]));
        },
        render(p, id, label) {
            const n = p.moles || 1, list = (p.substances || MOLE_DEFAULT).map(k => moleSample(k, n)), P = F.paint;
            const cols = 3, cw = 220, chH = p.chips ? 56 : 0, top = (p.moles != null || p.chips ? 62 : 14) + chH, rows = Math.ceil(list.length / cols), chh = 222;
            const W = cols * cw + 20, H = top + rows * chh + 34;
            const k = Math.min(14, 172 / Math.max(...list.map(footprint)));            // px per cm, the same for every sample
            let s = `<defs>${P.glassDefs(id)}</defs>`;
            const sci = v => { const e = Math.floor(Math.log10(v)); return `${num(v / 10 ** e, 3)} × 10${sup(e)}`; };
            list.forEach((smp, i) => {
                const cx = 10 + (i % cols) * cw + cw / 2, base = top + Math.floor(i / cols) * chh + 128;
                const gid = `${id}-s${i}`;
                let g = '';
                if (smp.look === 'liquid') {
                    // a 100 mL beaker drawn to scale: 5 cm across inside, 7 cm tall
                    const bw = 5 * k, bh = 7 * k, bx = cx - bw / 2, by = base - bh, bk = P.beaker(gid, bx, by, bw, bh, { marks: 4 });
                    const level = smp.volume_cm3 / (Math.PI * 2.5 * 2.5) * k;
                    g += `<defs>${P.glassDefs(gid)}</defs>${bk.back}${P.beakerLiquid(bk, bx, bw, bh, Math.min(level, bh - 2), ...(COMPOUNDS[smp.key] ? [P.mix(smp.colour, '#4C93D6', 0.55) + 'D8', P.mix(smp.colour, '#9CC8EE', 0.4)] : [P.mix(smp.colour, '#6E7480', 0.45), P.mix(smp.colour, '#FFFFFF', 0.3)]))}${bk.front}`;
                    if (level > bh) g += tx(cx, by - 8, 'more than the beaker holds', { size: 12, anchor: 'middle', color: C.plus });
                } else if (smp.look === 'metal') {
                    const a = Math.cbrt(smp.volume_cm3) * k, d = a * 0.45, x0 = cx - (a + d) / 2, y0 = base - 6;
                    const col = smp.colour;
                    g += `<ellipse cx="${num(cx, 1)}" cy="${num(base - 2, 1)}" rx="${num(Math.max(a, 20) * 0.9 + 12, 1)}" ry="7" style="fill:url(#${id}-gl);stroke:${P.EDGE}" stroke-width="1"/>`;
                    g += `<path d="M${num(x0, 1)},${num(y0, 1)} h${num(a, 1)} v${num(-a, 1)} h${num(-a, 1)} Z" style="fill:${P.mix(col, '#9AA0A8', 0.35)};stroke:${P.mix(col, '#000000', 0.5)}" stroke-width="1"/>`
                        + `<path d="M${num(x0, 1)},${num(y0 - a, 1)} l${num(d, 1)},${num(-d * 0.6, 1)} h${num(a, 1)} l${num(-d, 1)},${num(d * 0.6, 1)} Z" style="fill:${P.mix(col, '#FFFFFF', 0.35)};stroke:${P.mix(col, '#000000', 0.5)}" stroke-width="1"/>`
                        + `<path d="M${num(x0 + a, 1)},${num(y0, 1)} l${num(d, 1)},${num(-d * 0.6, 1)} v${num(-a, 1)} l${num(-d, 1)},${num(d * 0.6, 1)} Z" style="fill:${P.mix(col, '#000000', 0.3)};stroke:${P.mix(col, '#000000', 0.5)}" stroke-width="1"/>`;
                } else {
                    // a heap on a watch glass, its volume the sample's: r³ = 3V / (0.6 π)
                    const r = heapR(smp.volume_cm3) * k, h = 0.6 * r, ry = Math.max(4, r * 0.22), col = smp.colour, rnd = P.rand(17 + i);
                    g += `<defs><radialGradient id="${gid}-h" cx="40%" cy="30%" r="80%"><stop offset="0" stop-color="${P.mix(col, '#FFFFFF', 0.55)}"/><stop offset="0.6" stop-color="${col}"/><stop offset="1" stop-color="${P.mix(col, '#000000', P.lum(col) > 0.85 ? 0.22 : 0.35)}"/></radialGradient></defs>`;
                    g += `<ellipse cx="${num(cx, 1)}" cy="${num(base, 1)}" rx="${num(r + 0.8 * k + 6, 1)}" ry="${num(ry + 4, 1)}" style="fill:url(#${id}-gl);stroke:${P.EDGE}" stroke-width="1.1"/>`;
                    g += `<path d="M${num(cx - r, 1)},${num(base - 2, 1)} C${num(cx - r * 0.55, 1)},${num(base - h * 0.75, 1)} ${num(cx - r * 0.18, 1)},${num(base - h, 1)} ${num(cx, 1)},${num(base - h, 1)} C${num(cx + r * 0.18, 1)},${num(base - h, 1)} ${num(cx + r * 0.55, 1)},${num(base - h * 0.75, 1)} ${num(cx + r, 1)},${num(base - 2, 1)} A${num(r, 1)},${num(ry, 1)} 0 0 1 ${num(cx - r, 1)},${num(base - 2, 1)} Z" style="fill:url(#${gid}-h);stroke:${P.mix(col, '#000000', 0.3)}" stroke-width=".8"/>`;
                    // grains or crystals on the surface
                    const nG = Math.round(40 * r / 60) + 8;
                    for (let j = 0; j < nG; j++) {
                        const u = rnd() * 2 - 1, v = rnd(), x = cx + u * r * 0.9 * (1 - v * 0.6), y = base - 4 - v * h * 0.9 * (1 - Math.abs(u) * 0.5);
                        const z = smp.look === 'crystals' ? 1.6 + rnd() * 2.2 : 1 + rnd();
                        g += smp.look === 'crystals' ? `<path d="M${num(x, 1)},${num(y - z, 1)} l${num(z, 1)},${num(z, 1)} l${num(-z, 1)},${num(z, 1)} l${num(-z, 1)},${num(-z, 1)} Z" style="fill:${P.mix(col, rnd() > 0.5 ? '#FFFFFF' : '#000000', 0.25)};opacity:.8"/>`
                            : `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${num(z, 1)}" style="fill:${P.mix(col, rnd() > 0.5 ? '#FFFFFF' : '#000000', 0.2)};opacity:.7"/>`;
                    }
                }
                const ty = base + 38;
                g += tx(cx, ty, smp.name.charAt(0).toUpperCase() + smp.name.slice(1), { size: 15.5, anchor: 'middle', weight: 700 }) + tx(cx, ty + 18, smp.formula, { size: 15, anchor: 'middle' });
                if (p.values !== false) g += tx(cx, ty + 36, `${num(smp.mass_g, 2)} g · ${num(smp.volume_cm3, 1)} cm³`, { size: 13.5, anchor: 'middle', color: C.ink })
                    + tx(cx, ty + 52, `${sci(smp.particles)} ${smp.entity.replace(/ \(.*\)$/, '')}`, { size: 12.5, anchor: 'middle', color: C.pencil });
                s += `<g data-figpart="${esc(id)}:sample-${esc(smp.key)}">${g}</g>`;
            });
            // the scale: every sample is drawn at k px per cm
            const sy = H - 14;
            s += `<g data-figpart="${esc(id)}:scale">${line(W - 30 - 2 * k, sy, W - 30, sy, C.ink, 2)}${line(W - 30 - 2 * k, sy - 5, W - 30 - 2 * k, sy + 5, C.ink, 1.4)}${line(W - 30, sy - 5, W - 30, sy + 5, C.ink, 1.4)}`
                + tx(W - 36 - 2 * k, sy + 4, 'all to one scale: 2 cm', { size: 12.5, anchor: 'end', color: C.pencil }) + '</g>';
            if (p.moles != null || p.chips) {
                s += tx(16, 28, `${num(n, 1)} mol of each: the same number of particles, ${sci(n * SCI.K.NA)}`, { size: 19, weight: 700 })
                    + tx(16, 49, 'mass = moles × molar mass; volume = mass ÷ density', { size: 14, color: C.pencil });
            }
            if (p.chips) {
                const pool = Object.keys(COMPOUNDS).concat(['Fe', 'Cu', 'Al', 'S', 'C', 'Hg', 'Au', 'Pb']), chosen = new Set(list.map(x => x.key));
                let x = 16, y = 62;
                pool.forEach(key => {
                    const lbl = COMPOUNDS[key] ? fmtFormula(key) : key, w = lbl.length * 8 + 22, on = chosen.has(key);
                    if (x + w > W - 10) { x = 16; y += 28; }
                    s += `<g data-act="sub:${esc(key)}" tabindex="0" role="button" aria-label="${esc(lbl)}" style="cursor:pointer"><rect x="${x}" y="${y}" width="${w}" height="22" rx="11" style="fill:${on ? C.ink : 'var(--paper, #fff)'};stroke:${C.ink}" stroke-width="1"/>`
                        + tx(x + w / 2, y + 16, lbl, { size: 13, anchor: 'middle', color: on ? 'var(--paper, #fff)' : C.ink }) + '</g>';
                    x += w + 6;
                });
            }
            return svgWrap(id, W, H, s, label || 'One mole of various substances');
        }
    });

    /* ================================================================ tool: crystal (NCERT Chem 11 Fig 1.10; Ch 4; Class 12 Solid State)
       The rock-salt packing of an ionic solid in 3-D, from the same data as electron_transfer: the ions' sizes are their
       ionic radii (Na⁺ 102 pm, the 6-coordinate value; Cl⁻ 181 pm), next-door ions of opposite charge touch, so the
       centres are r₊ + r₋ apart and the cube's edge (lattice constant) is 2(r₊ + r₋). Colours follow the chemistry
       pack (cation red, anion blue). To understand it: turn it (a slider), spread the ions apart to see inside, and
       light one ion with its nearest neighbours: six of the other kind, counted from the positions, not stated. The
       density follows from it too: 4 formula units per cube of edge a. */
    const CRYSTALS = { NaCl: { metal: 'Na', nonmetal: 'Cl', cation_r: 'alt' } };
    function crystalFacts(p) {
        need();
        const key = p.compound || 'NaCl', cr = CRYSTALS[key], cd = (DATA.compounds || {})[key] || {};
        const rc = BY[cr.metal].ionic_radii['1'], ra = BY[cr.nonmetal].ionic_radii['-1'];
        const rp = cr.cation_r === 'alt' && rc.alt ? rc.alt.value : rc.value, rm = ra.value, d = rp + rm, a = 2 * d;
        const M = V(BY[cr.metal], 'atomic_mass') + V(BY[cr.nonmetal], 'atomic_mass');
        const density = 4 * M / (SCI.K.NA * Math.pow(a * 1e-10, 3));          // g/cm³ (a in pm → cm)
        const n = p.size || (p.highlight ? 3 : 4);
        const ions = [];
        // ions alternate along every row: odd cubes put the cation (or, with centre "anion", the anion) at the centre;
        // even cubes start from an anion at the corner
        const c = (n - 1) / 2;
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) for (let k = 0; k < n; k++) {
            const even = n % 2 ? Math.abs(i + j + k - 3 * c) % 2 === 0 : (i + j + k) % 2 === 1;
            ions.push({ i, j, k, cation: n % 2 && p.centre === 'anion' ? !even : even });
        }
        const centre = n % 2 ? ions.find(o => o.i === (n - 1) / 2 && o.j === (n - 1) / 2 && o.k === (n - 1) / 2) : null;
        const neighbours = centre ? ions.filter(o => o !== centre && Math.abs(Math.hypot(o.i - centre.i, o.j - centre.j, o.k - centre.k) - 1) < 1e-9) : [];
        return { compound: key, cation: `${cr.metal}⁺`, anion: `${cr.nonmetal}⁻`, r_cation_pm: rp, r_anion_pm: rm, distance_pm: d, lattice_pm: a, structure: cd.structure ? cd.structure.value : 'rock salt',
            coordination_data: cd.coordination ? cd.coordination.value : 6, density_g_cm3: density, molar_mass: M, size: n, ions, centre, neighbours,
            neighbour_count: neighbours.length, neighbours_opposite: neighbours.every(o => o.cation !== (centre || {}).cation),
            cations: ions.filter(o => o.cation).length, anions: ions.filter(o => !o.cation).length };
    }
    F.register('crystal', {
        title: 'Ionic crystal (rock salt, NaCl) in 3-D: packing, nearest neighbours, turn and spread',
        use_when: 'Packing of Na⁺ and Cl⁻ ions in sodium chloride (NCERT Chem 11 Fig 1.10, formula mass §1.7.4; Ch 4; Class 12 '
            + 'Solid State): sizes from ionic radii, ions touching at r₊ + r₋, each ion with six nearest neighbours of the '
            + 'other kind. Sliders turn the cube and spread the ions; highlight lights one ion and its six neighbours.',
        subjects: ['Chemistry'],
        params: {
            compound: { type: 'string', enum: Object.keys(CRYSTALS), desc: 'default "NaCl"' },
            size: { type: 'number', min: 2, max: 6, desc: 'ions along each edge (default 4; 3 with highlight)' },
            turn: { type: 'number', min: 0, max: 360, desc: 'turn about the vertical axis, degrees (a slider)' },
            spread: { type: 'number', min: 1, max: 2.5, desc: 'centres drawn this many times farther apart, to see inside (a slider)' },
            highlight: { type: 'boolean', desc: 'light the centre ion and its nearest neighbours (odd sizes); tap to switch Na⁺ / Cl⁻' },
            centre: { type: 'string', enum: ['cation', 'anion'], desc: 'which ion sits at the centre (highlight)' },
            values: { type: 'boolean', desc: 'false hides the numbers' }
        },
        parts: 'cations, anions, centre, neighbours',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            if (p.size != null && !Number.isInteger(p.size)) errs.push('size must be a whole number');
            if (p.highlight && (p.size || 3) % 2 === 0) errs.push('highlight needs an odd size, so one ion sits at the centre');
            return errs;
        },
        controls: p => [p.turn != null ? { param: 'turn', label: 'turn it', min: 0, max: 360, step: 2, unit: '°' } : null, p.spread != null ? { param: 'spread', label: 'spread apart', min: 1, max: 2.5, step: 0.05, unit: '×' } : null].filter(Boolean),
        act(p, action) { return action === 'swap' && p.highlight ? Object.assign({}, p, { centre: p.centre === 'anion' ? 'cation' : 'anion' }) : null; },
        compute(p) { const f = crystalFacts(p); ['ions', 'centre', 'neighbours'].forEach(k => delete f[k]); return f; },
        readout(p) {
            const f = crystalFacts(p), c = f.centre;
            const rows = [['touching', `${f.cation} ${f.r_cation_pm} pm + ${f.anion} ${f.r_anion_pm} pm = ${f.distance_pm} pm between centres`],
                ['cube edge', `a = 2 × ${f.distance_pm} = ${f.lattice_pm} pm (measured 564 pm)`],
                ['density', `4 × ${num(f.molar_mass, 2)} g ÷ (N_A × a³) = ${num(f.density_g_cm3, 3)} g/cm³ (measured 2.165)`]];
            if (c) rows.unshift(['neighbours', `this ${c.cation ? f.cation : f.anion} touches ${f.neighbour_count} ${c.cation ? f.anion : f.cation}${f.neighbours_opposite ? '' : ' (mixed!)'}: above, below, left, right, front, back`, 'good']);
            return rows;
        },
        render(p, id, label) {
            const f = crystalFacts(p), n = f.size, P = F.paint, sp = p.spread || 1;
            const W = 560, H = p.highlight || p.turn != null || p.spread != null ? 560 : 480, top = H === 560 ? 80 : 20;
            const ext = (n - 1) * f.distance_pm * sp + 2 * f.r_anion_pm, k = Math.min(1.1, 300 / (ext * 1.25));
            const yaw = (p.turn != null ? p.turn : 35) * Math.PI / 180, tilt = 22 * Math.PI / 180, cx = W / 2, cy = top + (H - top - 60) / 2;
            const c0 = (n - 1) / 2;
            const placed = f.ions.map(o => {
                const x = (o.i - c0) * f.distance_pm * sp, y = (o.k - c0) * f.distance_pm * sp, z = (o.j - c0) * f.distance_pm * sp;
                const x1 = x * Math.cos(yaw) + z * Math.sin(yaw), z1 = -x * Math.sin(yaw) + z * Math.cos(yaw);
                const y2 = y * Math.cos(tilt) - z1 * Math.sin(tilt), z2 = y * Math.sin(tilt) + z1 * Math.cos(tilt);
                return { o, x: cx + x1 * k, y: cy - y2 * k, z: -z2, r: (o.cation ? f.r_cation_pm : f.r_anion_pm) * k };
            }).sort((a, b) => a.z - b.z);
            const lit = new Set(p.highlight && f.centre ? [f.centre, ...f.neighbours] : []);
            let s = `<defs>${P.ballDef(`${id}-cat`, '#D9604C')}${P.ballDef(`${id}-an`, '#4C8FD6')}</defs>`;
            placed.forEach(b => {
                const faded = lit.size && !lit.has(b.o), ball = P.ball(b.o.cation ? `${id}-cat` : `${id}-an`, b.x, b.y, b.r, { stroke: 'rgba(0,0,0,.18)', sw: 0.6, extra: faded ? ' opacity="0.13"' : '' });
                const part = b.o === f.centre && lit.size ? 'centre' : lit.has(b.o) ? 'neighbours' : b.o.cation ? 'cations' : 'anions';
                s += `<g data-figpart="${esc(id)}:${part}">${ball}</g>`;
            });
            if (lit.size) {
                const ctr = placed.find(b => b.o === f.centre);
                placed.filter(b => f.neighbours.includes(b.o)).forEach(b => { s += line(ctr.x, ctr.y, b.x, b.y, C.green, 2, '5 4'); });
                s += `<g data-act="swap" tabindex="0" role="button" aria-label="swap the centre ion" style="cursor:pointer"><rect x="${W - 190}" y="${top - 20}" width="174" height="28" rx="14" style="fill:var(--paper, #fff);stroke:${C.ink}" stroke-width="1.2"/>`
                    + tx(W - 103, top - 1, `centre: ${f.centre.cation ? f.cation : f.anion} (tap to swap)`, { size: 13.5, anchor: 'middle' }) + '</g>';
            }
            if (H === 560) {
                const c = f.centre;
                s += tx(16, 28, c && lit.size ? `each ${c.cation ? f.cation : f.anion} touches ${f.neighbour_count} ${c.cation ? f.anion : f.cation}, and each ${c.cation ? f.anion : f.cation} ${f.neighbour_count} ${c.cation ? f.cation : f.anion}` : `${f.compound}: ${f.cation} and ${f.anion} packed in a cube`, { size: 19, weight: 700 })
                    + tx(16, 50, 'no NaCl molecules: each ion is held by all its neighbours (hence formula mass)', { size: 13.5, color: C.pencil });
            }
            // a key: the two ions at their true sizes
            const ky = H - 32;
            s += P.ball(`${id}-cat`, 30, ky, f.r_cation_pm * k * 0.5) + tx(30 + f.r_cation_pm * k * 0.5 + 6, ky + 5, `${f.cation} (${f.r_cation_pm} pm)`, { size: 14 })
                + P.ball(`${id}-an`, 170, ky, f.r_anion_pm * k * 0.5) + tx(170 + f.r_anion_pm * k * 0.5 + 6, ky + 5, `${f.anion} (${f.r_anion_pm} pm)`, { size: 14 });
            if (p.values !== false) s += tx(W - 12, ky + 5, `centres ${f.distance_pm} pm apart${sp > 1.001 ? ` (drawn ${num(sp, 2)}× apart)` : ''}`, { size: 13, anchor: 'end', color: C.pencil });
            return svgWrap(id, W, H, s, label || 'Packing of Na⁺ and Cl⁻ ions in sodium chloride');
        }
    });

    /* ================================================================ Chapter 3: the periodic table
       periodic_table    the long form (Fig 3.2), the four blocks (Fig 3.3) and the trends map (Fig 3.7): every cell from
                         data/elements.json (Z, symbol, outer configuration, block, group, period, NCERT values)
       mendeleev_table   Mendeleev's table as the book prints it (Fig 3.1), with his gaps (eka-aluminium, eka-silicon),
                         the Te/I swap and the late noble-gas column
       trend_plot        a property against Z with labelled points (Figs 3.4–3.6); tap a point for the reason */
    const PT_INK = '#1E2747';                       // cells are light in both themes, so their text is a fixed dark ink
    // NCERT Fig 3.3's division: metalloids along the zig-zag line (the text names Si, Ge, As, Sb, Te; the figure also
    // shades Po and At), non-metals at the top right, noble gases apart; everything else is a metal
    const PT_METALLOID = new Set(['Si', 'Ge', 'As', 'Sb', 'Te', 'Po', 'At']);
    const PT_NONMETAL = new Set(['H', 'B', 'C', 'N', 'O', 'F', 'P', 'S', 'Cl', 'Se', 'Br', 'I']);
    const PT_NOBLE = new Set(['He', 'Ne', 'Ar', 'Kr', 'Xe', 'Rn', 'Og']);
    // the book's colours (Figs 3.2 and 3.3): metals blue (s, p), peach (d, lanthanoids), pink (actinoids)
    const PT_FILL = { s: '#BFE0F2', p_metal: '#BFE0F2', d: '#FAD7A6', lan: '#F8CDB4', act: '#F1BCD7', nonmetal: '#CDE6B5',
                      metalloid: '#F3A88E', noble: '#F49AB2', none: '#E7EAEF' };
    const PT_BLOCK_FILL = { s: 'rgba(14,154,167,.30)', p: 'rgba(230,159,0,.32)', d: 'rgba(126,87,194,.28)', f: 'rgba(107,142,35,.30)' };
    const PT_OLD = { 1: 'IA', 2: 'IIA', 3: 'III A', 4: 'IV A', 5: 'V A', 6: 'VI A', 7: 'VII A', 11: 'I B', 12: 'II B',
                     13: 'III B', 14: 'IV B', 15: 'V B', 16: 'VI B', 17: 'VII B', 18: '0' };
    // the properties a table or a graph can show, with NCERT's names and units
    const PT_PROPS = {
        atomic_radius: { name: 'atomic radius', unit: 'pm', lo: '#E6F0FF', hi: '#1F5FBF',
                         get: e => (PT_NOBLE.has(e.symbol) ? null : V(e, 'atomic_radius')), src: e => (e.atomic_radius || {}).source },
        ie1: { name: 'first ionization enthalpy', unit: 'kJ mol⁻¹', lo: '#FFF4DC', hi: '#C2410C',
               get: e => V(e, 'ie1') != null ? V(e, 'ie1') : ((V(e, 'ionization_enthalpies') || [])[0] ?? null),
               src: e => (V(e, 'ie1') != null ? e.ie1.source : (e.ionization_enthalpies || {}).source) },
        electronegativity: { name: 'electronegativity (Pauling)', unit: '', lo: '#FFEFEF', hi: '#B4232A',
                             get: e => V(e, 'electronegativity'), src: e => (e.electronegativity || {}).source },
        electron_gain: { name: 'electron gain enthalpy', unit: 'kJ mol⁻¹', lo: '#E7F6F1', hi: '#0F7A5C', invert: true,
                         get: e => V(e, 'electron_gain_enthalpy'), src: e => (e.electron_gain_enthalpy || {}).source }
    };
    // a short source name for a readout: "NCERT 11, Table 3.6", "PubChem", "NIST"
    const srcName = k => {
        const s = (DATA && DATA.meta && DATA.meta.sources && DATA.meta.sources[k]) || '', m = /Class (\d+).*?((?:Table|Fig\.) [\d.]+(?:\s?\([a-z]\))?|§[\d.]+(?:\([a-z]\))?|Appendix \w+)/.exec(s);
        if (m) return `NCERT ${m[1]}, ${m[2]}`;
        const t = `${k} ${s}`.toLowerCase();
        return /pubchem/.test(t) ? 'PubChem' : /nist/.test(t) ? 'NIST' : /slater/.test(t) ? 'Slater 1964' : /pyykk/.test(t) ? 'Pyykkö 2009' : (k || 'data');
    };
    const hexMix = (a, b, u) => { const h = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)); const A = h(a), B = h(b);
        return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * u).toString(16).padStart(2, '0')).join(''); };
    const wrapText = (t, n) => { const out = []; let cur = ''; String(t).split(' ').forEach(w => { if (cur && (cur + ' ' + w).length > n) { out.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w; }); if (cur) out.push(cur); return out; };
    const supCfg = c => String(c).replace(/(\d)([spdf])(\d+)/g, (m, n, l, k) => n + l + sup(k));
    function ptCategory(e) {
        if (PT_NOBLE.has(e.symbol)) return 'noble';
        if (PT_METALLOID.has(e.symbol)) return 'metalloid';
        if (PT_NONMETAL.has(e.symbol)) return 'nonmetal';
        return 'metal';
    }
    function ptFillBook(e) {
        const c = ptCategory(e), b = V(e, 'block');
        if (c !== 'metal') return PT_FILL[c];
        if (b === 'f') return e.z >= 90 ? PT_FILL.act : PT_FILL.lan;
        if (e.symbol === 'La') return PT_FILL.lan;
        if (e.symbol === 'Ac') return PT_FILL.act;
        return b === 'd' ? PT_FILL.d : b === 'p' ? PT_FILL.p_metal : PT_FILL.s;
    }
    // where a cell sits: main body (period, group) or one of the two f rows; La and Ac stay in group 3 as in the book
    function ptSlot(e) {
        if (e.z >= 58 && e.z <= 71) return { row: 'lan', col: e.z - 58 };
        if (e.z >= 90 && e.z <= 103) return { row: 'act', col: e.z - 90 };
        return { row: V(e, 'period'), col: V(e, 'group') - 1 };
    }
    // the outer configuration as Fig 3.2 prints it: ns; ns np; (n−1)d ns; (n−2)f (n−1)d ns (5d⁰ shown); none past Z 103
    function outerConfig(e) {
        if (e.z > 103) return '';
        const m = {};
        e.configuration.subshells.forEach(([k, c]) => { m[k] = c; });
        if (e.z <= 2) return `1s${sup(e.z)}`;
        const n = Math.max(...e.configuration.subshells.map(([k]) => +k[0])), b = V(e, 'block');
        const t = (k, always) => (m[k] || always ? `${k}${sup(m[k] || 0)}` : '');
        if (b === 's') return t(`${n}s`);
        if (b === 'p') return t(`${n}s`) + t(`${n}p`);
        if (b === 'd') return e.symbol === 'Pd' ? '4d¹⁰' : t(`${n - 1}d`) + t(`${n}s`);
        return t(`${n - 2}f`, true) + t(`${n - 1}d`, true) + t(`${n}s`);
    }
    // which named groups a part id stands for (highlight and checks share this)
    function ptMembers(key) {
        need();
        const els = DATA.elements.filter(e => e.z <= 118);
        let m;
        if ((m = /^period-(\d)$/.exec(key))) return els.filter(e => V(e, 'period') === +m[1]).map(e => e.symbol);
        if ((m = /^group-(\d+)$/.exec(key))) return els.filter(e => V(e, 'group') === +m[1]).map(e => e.symbol);
        if ((m = /^([spdf])_block$/.exec(key))) return els.filter(e => ptBlock(e) === m[1]).map(e => e.symbol);
        if ((m = /^el-([a-z]+)$/.exec(key))) return els.filter(e => e.symbol.toLowerCase() === m[1]).map(e => e.symbol);
        const cat = { metals: 'metal', nonmetals: 'nonmetal', metalloids: 'metalloid', noble_gases: 'noble' }[key];
        if (cat) return els.filter(e => ptCategory(e) === cat).map(e => e.symbol);
        if (key === 'lanthanoids') return els.filter(e => e.z >= 58 && e.z <= 71).map(e => e.symbol);
        if (key === 'actinoids') return els.filter(e => e.z >= 90 && e.z <= 103).map(e => e.symbol);
        return [];
    }
    // the block a cell is drawn in: He sits with the p block (full shell, NCERT §3.6); La and Ac in d, Ce–Lu and Th–Lr in f
    const ptBlock = e => (e.symbol === 'He' ? 'p' : V(e, 'block'));
    function ptFacts(p) {
        need();
        const e = p.selected ? BY[p.selected] : null;
        const out = { view: p.view || 'long', color: p.color || 'book', count: DATA.elements.filter(x => x.z <= 118).length };
        if (p.at != null) { out.shown_upto = Math.min(118, Math.floor(p.at * PT_RATE)); out.period_now = out.shown_upto ? V(BY[Math.max(1, out.shown_upto)], 'period') : 0; }
        if (e) {
            const vals = {};
            Object.entries(PT_PROPS).forEach(([k, P]) => { const v = P.get(e); if (v != null) vals[k] = { value: v, unit: P.unit, source: srcName(P.src(e)) }; });
            Object.assign(out, { symbol: e.symbol, name: V(e, 'name'), Z: e.z, period: V(e, 'period'), group: V(e, 'group'), block: V(e, 'block'),
                configuration: V(e, 'configuration'), outer: outerConfig(e), category: ptCategory(e), values: vals });
        }
        return out;
    }
    const PT_RATE = 12;                 // elements a second when the table fills by Play
    const PT_PERIOD_LEN = [2, 8, 8, 18, 18, 32, 32];
    function ptHeat(prop) {
        const P = PT_PROPS[prop], vals = DATA.elements.filter(e => e.z <= 118).map(e => P.get(e)).filter(v => v != null);
        const lo = Math.min(...vals), hi = Math.max(...vals);
        return { P, lo, hi, fill: e => { const v = P.get(e); if (v == null) return PT_FILL.none; const u = (v - lo) / (hi - lo || 1); return hexMix(P.lo, P.hi, P.invert ? 1 - u : u); } };
    }
    function ptCell(id, e, x, y, w, h, o) {
        const fill = o.fill(e), sel = o.selected === e.symbol, faded = o.lit && !o.lit.has(e.symbol);
        const showOuter = o.show === 'config', val = o.show === 'value' && o.heat ? o.heat.P.get(e) : null;
        let s = `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(w, 1)}" height="${num(h, 1)}" style="fill:${fill};stroke:#5B647A" stroke-width="0.8"/>`;
        s += `<text x="${num(x + w / 2, 1)}" y="${num(y + 15, 1)}" font-size="13" text-anchor="middle" style="fill:${PT_INK}">${e.z}</text>`;
        s += `<text x="${num(x + w / 2, 1)}" y="${num(y + h / 2 + (showOuter || val != null ? 9 : 12), 1)}" font-size="${o.symSize || 24}" font-weight="700" text-anchor="middle" style="fill:${PT_INK}">${esc(e.symbol)}</text>`;
        if (showOuter) {
            const c = outerConfig(e), fs = Math.min(12.5, (w - 4) / Math.max(1, c.length * 0.5));
            if (c) s += `<text x="${num(x + w / 2, 1)}" y="${num(y + h - 7, 1)}" font-size="${num(fs, 1)}" text-anchor="middle" style="fill:${PT_INK}">${esc(c)}</text>`;
        }
        if (val != null) s += `<text x="${num(x + w / 2, 1)}" y="${num(y + h - 7, 1)}" font-size="13" text-anchor="middle" style="fill:${PT_INK}">${esc(minus(String(+(+val).toFixed(1))))}</text>`;
        if (sel) s += `<rect x="${num(x - 2, 1)}" y="${num(y - 2, 1)}" width="${num(w + 4, 1)}" height="${num(h + 4, 1)}" style="fill:none;stroke:${C.val}" stroke-width="4"/>`;
        const act = o.tap ? ` data-act="el:${esc(e.symbol)}" tabindex="0" role="button" aria-label="${esc(V(e, 'name'))}" style="cursor:pointer"` : '';
        return `<g data-figpart="${id}:el-${e.symbol.toLowerCase()}"${act}${faded ? ' opacity="0.25"' : ''}>${s}</g>`;
    }
    function ptOptions(p) {
        const color = p.color || 'book', heat = PT_PROPS[color] ? ptHeat(color) : null;
        const fill = heat ? heat.fill : color === 'block' ? (e => PT_BLOCK_FILL[V(e, 'block')] || PT_FILL.none) : ptFillBook;
        const lit = p.highlight ? new Set([].concat(p.highlight).flatMap(ptMembers)) : null;
        const upto = p.at != null ? Math.floor(p.at * PT_RATE) : 118;
        return { fill, heat, lit, upto, selected: p.selected, show: p.show || (heat ? 'value' : 'config'), tap: p.tap !== false };
    }
    // a colour key for a heat map, or the book's legend
    function ptKey(x, y, o, color) {
        if (o.heat) {
            const { P, lo, hi } = o.heat, w = 240;
            let s = `<defs><linearGradient id="ptk-${color}" x1="0" x2="1"><stop offset="0" stop-color="${P.invert ? P.hi : P.lo}"/><stop offset="1" stop-color="${P.invert ? P.lo : P.hi}"/></linearGradient></defs>`;
            s += tx(x, y - 10, `${P.name}${P.unit ? ` / ${P.unit}` : ''}`, { size: 17, weight: 700 });
            s += `<rect x="${x}" y="${y}" width="${w}" height="16" style="fill:url(#ptk-${color});stroke:#5B647A" stroke-width="0.8"/>`;
            s += tx(x, y + 36, minus(String(Math.round(lo * 10) / 10)), { size: 15 }) + tx(x + w, y + 36, minus(String(Math.round(hi * 10) / 10)), { size: 15, anchor: 'end' });
            s += `<rect x="${x + w + 18}" y="${y}" width="16" height="16" style="fill:${PT_FILL.none};stroke:#5B647A" stroke-width="0.8"/>` + tx(x + w + 40, y + 14, 'no value', { size: 15 });
            return s;
        }
        if (color === 'block') {
            let s = '', xx = x;
            ['s', 'p', 'd', 'f'].forEach(b => { s += `<rect x="${xx}" y="${y}" width="22" height="18" style="fill:${PT_BLOCK_FILL[b]};stroke:#5B647A" stroke-width="0.8"/>` + tx(xx + 28, y + 15, `${b}-block`, { size: 16 }); xx += 104; });
            return s;
        }
        const items = [['', PT_FILL.s], ['', PT_FILL.d], ['metals', PT_FILL.act], ['non-metals', PT_FILL.nonmetal], ['metalloids', PT_FILL.metalloid], ['noble gases', PT_FILL.noble]];
        let s = '', xx = x;
        items.forEach(([t, f]) => { s += `<rect x="${xx}" y="${y}" width="18" height="18" style="fill:${f};stroke:#5B647A" stroke-width="0.8"/>`; xx += 22; if (t) { s += tx(xx + 2, y + 15, t, { size: 16 }); xx += t.length * 8 + 18; } });
        return s;
    }
    // chips to change the colouring (only in the understanding version: tap = recolour)
    function ptChips(x, y, color) {
        const list = [['book', 'book colours'], ['block', 's p d f blocks'], ['atomic_radius', 'atomic radius'], ['ie1', 'ionization enthalpy'], ['electronegativity', 'electronegativity'], ['electron_gain', 'electron gain']];
        let s = '', xx = x;
        list.forEach(([k, t]) => {
            const w = t.length * 8.6 + 22, on = k === color;
            s += `<g data-act="color:${k}" tabindex="0" role="button" aria-label="colour by ${t}" style="cursor:pointer"><rect x="${num(xx, 1)}" y="${y}" width="${num(w, 1)}" height="30" rx="15" style="fill:${on ? C.ink : C.paper};stroke:${C.ink}" stroke-width="1.2"/>`
                + tx(xx + w / 2, y + 21, t, { size: 15.5, anchor: 'middle', color: on ? C.paper : C.ink, weight: on ? 700 : null }) + '</g>';
            xx += w + 8;
        });
        return s;
    }
    function renderLongTable(p, id, label) {
        const o = ptOptions(p), CW = 58, CH = 66, X0 = 70, top = p.chips ? 196 : 150, Y = r => top + (r - 1) * CH;
        const xCol = c => X0 + c * CW, fGap = 26, fy = Y(8) + fGap, W = X0 + 18 * CW + 24;
        const els = DATA.elements.filter(e => e.z <= 118 && e.z <= o.upto);
        const H = fy + 2 * CH + 70;
        let s = p.chips ? ptChips(16, 14, p.color || 'book') : '';
        const ky = p.chips ? 74 : 28;
        // headings: group numbers (new over old) above each group's top cell, the book's family labels, period numbers
        const topRow = g => (g === 1 ? 2 : g === 2 ? 2 : g === 18 ? 1 : g >= 13 ? 2 : 4);
        for (let g = 1; g <= 18; g++) {
            const x = xCol(g - 1) + CW / 2, y = Y(topRow(g)) - 10;
            s += `<g data-figpart="${id}:group-${g}-label">` + tx(x, y - 20, String(g), { size: 18, anchor: 'middle', weight: 700 })
                + (PT_OLD[g] ? tx(x, y - 2, PT_OLD[g], { size: 14, anchor: 'middle', color: C.pencil }) : '') + '</g>';
        }
        s += tx(xCol(8) + CW * 1.5, Y(4) - 12, '← VIII →', { size: 14, anchor: 'middle', color: C.pencil });
        s += tx(xCol(0), Y(2) - 58, 'Representative elements', { size: 15, color: C.pencil }) + tx(xCol(12), Y(2) - 58, 'Representative elements', { size: 15, color: C.pencil });
        s += tx(xCol(17) + CW / 2, Y(1) - 50, 'Noble gases', { size: 15, anchor: 'middle', color: C.pencil });
        s += tx(xCol(2), Y(4) - 50, 'd-Transition elements', { size: 15, color: C.pencil });
        for (let r = 1; r <= 7; r++) s += `<g data-figpart="${id}:period-${r}-label">${tx(X0 - 14, Y(r) + CH / 2 + 7, String(r), { size: 18, anchor: 'end', weight: 700 })}</g>`;
        s += `<text transform="translate(22 ${num(Y(4) + CH / 2, 1)}) rotate(-90)" font-size="15" text-anchor="middle" style="fill:${C.pencil}">PERIOD NUMBER</text>`;
        // cells, nested block > group so a link to "s_block" or "group-17" lights all its cells; H stands apart, as in the book
        const blocks = { s: {}, p: {}, d: {}, f: { lanthanoids: [], actinoids: [] } };
        let hCell = '';
        els.forEach(e => {
            const sl = ptSlot(e);
            if (e.symbol === 'H' && p.hydrogen !== 'group1') { hCell = ptCell(id, e, xCol(8), Y(1) + 10, CW, CH, o); return; }
            if (sl.row === 'lan' || sl.row === 'act') {
                blocks.f[sl.row === 'lan' ? 'lanthanoids' : 'actinoids'].push(ptCell(id, e, xCol(3 + sl.col), fy + (sl.row === 'act' ? CH : 0), CW, CH, o));
                return;
            }
            const b = ptBlock(e), g = sl.col + 1;
            (blocks[b][`group-${g}`] = blocks[b][`group-${g}`] || []).push(ptCell(id, e, xCol(sl.col), Y(sl.row), CW, CH, o));
        });
        Object.entries(blocks).forEach(([b, gs]) => {
            s += `<g data-figpart="${id}:${b}_block">` + Object.entries(gs).map(([k, cells]) => (cells.length ? `<g data-figpart="${id}:${k}">${cells.join('')}</g>` : '')).join('') + '</g>';
        });
        s += hCell;
        s += tx(xCol(3), fy - 8, 'f-Inner transition elements', { size: 15, color: C.pencil });
        s += tx(xCol(3) - 10, fy + CH / 2 - 2, '*Lanthanoids', { size: 16, anchor: 'end' }) + tx(xCol(3) - 10, fy + CH / 2 + 18, '4fⁿ5d⁰⁻¹6s²', { size: 14, anchor: 'end', color: C.pencil });
        s += tx(xCol(3) - 10, fy + CH * 1.5 - 2, '**Actinoids', { size: 16, anchor: 'end' }) + tx(xCol(3) - 10, fy + CH * 1.5 + 18, '5fⁿ6d⁰⁻²7s²', { size: 14, anchor: 'end', color: C.pencil });
        if (o.upto >= 57) s += tx(xCol(2) + CW - 6, Y(6) + 14, '*', { size: 18, anchor: 'end' });
        if (o.upto >= 89) s += tx(xCol(2) + CW - 6, Y(7) + 14, '**', { size: 18, anchor: 'end' });
        s += ptKey(W - 470, ky, o, p.color || 'book');
        if (p.at != null) {
            const n = Math.max(0, Math.min(118, o.upto)), per = n ? V(BY[n], 'period') : 0;
            const done = PT_PERIOD_LEN.slice(0, per).reduce((a, b) => a + b, 0), inPer = per ? n - (done - PT_PERIOD_LEN[per - 1]) : 0;
            s += tx(16, H - 22, n ? `Z = ${n} (${V(BY[n], 'name')}): period ${per} has ${inPer} of its ${PT_PERIOD_LEN[per - 1]} elements so far` : 'Play: the elements arrive in order of Z', { size: 19, weight: 700 });
        }
        if (p.note) s += tx(W - 12, H - 10, p.note, { size: 14, anchor: 'end', color: C.pencil });
        return svgWrap(id, W, H, s, label || 'Long form of the Periodic Table');
    }
    function renderBlocks(p, id, label) {
        const o = ptOptions(Object.assign({ show: 'symbol' }, p)), c = 50, W = 1210, H = 700;
        const els = DATA.elements.filter(e => e.z <= 118);
        let s = '';
        const box = (x, y, w, h, title, tx0) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" style="fill:none;stroke:${C.pencil}" stroke-width="1.2"/>` + tx(tx0 != null ? tx0 : x + 12, y + 26, title, { size: 19, weight: 700 });
        const cell = (e, x, y) => ptCell(id, e, x, y, c, c, Object.assign({}, o, { symSize: 20, show: 'symbol' }));
        const group = (k, cells) => `<g data-figpart="${id}:${k}">${cells.join('')}</g>`;
        // s block: groups 1-2, rows 2s … 7s (1s: hydrogen, placed apart)
        const sx = 70, sy = 180;
        s += box(sx - 50, sy - 70, 170, 6 * c + 90, 's-BLOCK');
        s += tx(sx + c / 2, sy - 8, '1', { size: 16, anchor: 'middle' }) + tx(sx + 1.5 * c, sy - 8, '2', { size: 16, anchor: 'middle' });
        const sCells = { 1: [], 2: [] };
        els.filter(e => ptBlock(e) === 's' && e.symbol !== 'H').forEach(e => { const g = V(e, 'group'), r = V(e, 'period') - 2; sCells[g].push(cell(e, sx + (g - 1) * c, sy + r * c)); });
        for (let r = 0; r < 6; r++) s += tx(sx - 10, sy + r * c + 31, `${r + 2}s`, { size: 16, anchor: 'end', color: C.pencil });
        s += `<g data-figpart="${id}:s_block">${group('group-1', sCells[1])}${group('group-2', sCells[2])}</g>`;
        // H on its own, as in the book
        const hx = 480, hy = 120;
        s += cell(BY.H, hx, hy) + tx(hx + c / 2, hy - 8, '1s', { size: 16, anchor: 'middle', color: C.pencil });
        // d block: groups 3-12, rows 3d … 6d
        const dx = 270, dy = 280;
        s += box(dx - 50, dy - 70, 10 * c + 70, 4 * c + 90, 'd-BLOCK');
        const dCells = {};
        els.filter(e => ptBlock(e) === 'd').forEach(e => { const g = V(e, 'group'), r = V(e, 'period') - 4; (dCells[g] = dCells[g] || []).push(cell(e, dx + (g - 3) * c, dy + r * c)); });
        for (let g = 3; g <= 12; g++) s += tx(dx + (g - 3) * c + c / 2, dy - 8, String(g), { size: 16, anchor: 'middle' });
        for (let r = 0; r < 4; r++) s += tx(dx - 10, dy + r * c + 31, `${r + 3}d`, { size: 16, anchor: 'end', color: C.pencil });
        s += `<g data-figpart="${id}:d_block">${Object.entries(dCells).map(([g, cs]) => group(`group-${g}`, cs)).join('')}</g>`;
        // p block: groups 13-18, rows 2p … 7p, He on top of group 18
        const px = 870, py = 130;
        s += box(px - 50, py - 100, 6 * c + 70, 7 * c + 120, 'p-BLOCK');
        const pCells = {};
        els.filter(e => ptBlock(e) === 'p').forEach(e => { const g = V(e, 'group'), r = V(e, 'period') - 1; (pCells[g] = pCells[g] || []).push(cell(e, px + (g - 13) * c, py + r * c)); });
        for (let g = 13; g <= 18; g++) s += tx(px + (g - 13) * c + c / 2, py + (g === 18 ? -8 : c - 8), String(g), { size: 16, anchor: 'middle' });
        for (let r = 1; r < 7; r++) s += tx(px - 10, py + r * c + 31, `${r + 1}p`, { size: 16, anchor: 'end', color: C.pencil });
        s += `<g data-figpart="${id}:p_block">${Object.entries(pCells).map(([g, cs]) => group(`group-${g}`, cs)).join('')}</g>`;
        // f block: lanthanoids 4f, actinoids 5f
        const fx = 380, fy = 580;
        s += box(fx - 160, fy - 60, 14 * c + 180, 2 * c + 76, 'f-BLOCK');
        const fl = els.filter(e => e.z >= 58 && e.z <= 71).map(e => cell(e, fx + (e.z - 58) * c, fy));
        const fa = els.filter(e => e.z >= 90 && e.z <= 103).map(e => cell(e, fx + (e.z - 90) * c, fy + c));
        s += tx(fx - 12, fy + 22, 'Lanthanoids', { size: 16, anchor: 'end' }) + tx(fx - 12, fy + 42, '4f', { size: 15, anchor: 'end', color: C.pencil });
        s += tx(fx - 12, fy + c + 22, 'Actinoids', { size: 16, anchor: 'end' }) + tx(fx - 12, fy + c + 42, '5f', { size: 15, anchor: 'end', color: C.pencil });
        s += `<g data-figpart="${id}:f_block">${group('lanthanoids', fl)}${group('actinoids', fa)}</g>`;
        s += ptKey(16, 30, o, p.color || 'book');
        if (p.note) s += tx(W - 12, H - 10, p.note, { size: 14, anchor: 'end', color: C.pencil });
        return svgWrap(id, W, H + 20, s, label || 'The s, p, d and f blocks of the Periodic Table');
    }
    // Fig 3.7: a small table with the six trend arrows; an arrow points the way the property increases
    const PT_TRENDS = {
        electron_gain_enthalpy: { name: 'Electron Gain Enthalpy', col: '#5BB7E8', prop: 'electron_gain' },
        ionization_enthalpy: { name: 'Ionization Enthalpy', col: '#F2D43A', prop: 'ie1' },
        atomic_radius: { name: 'Atomic Radius', col: '#F08A2C', prop: 'atomic_radius' },
        electronegativity: { name: 'Electronegativity', col: '#E8455A', prop: 'electronegativity' },
        nonmetallic_character: { name: 'Nonmetallic Character', col: '#2BB673', prop: null },
        metallic_character: { name: 'Metallic Character', col: '#3C7DD9', prop: null }
    };
    function renderTrends(p, id, label) {
        const W = 980, H = 640, c = 26, gx = 260, gy = 230, on = p.trend || null;
        let s = '';
        // the grid: the real table's shape; coloured by the chosen trend's data (or metal / non-metal) when one is chosen
        const T = on ? PT_TRENDS[on] : null, heat = T && T.prop ? ptHeat(T.prop) : null;
        const fillOf = e => (!T ? '#FFFFFF' : heat ? heat.fill(e) : ({ metal: '#C9DAF5', metalloid: PT_FILL.metalloid, nonmetal: PT_FILL.nonmetal, noble: '#E7EAEF' })[ptCategory(e)]);
        let g = '';
        DATA.elements.filter(e => e.z <= 118).forEach(e => {
            const sl = ptSlot(e);
            if (sl.row === 'lan' || sl.row === 'act') return;
            g += `<rect x="${gx + sl.col * c}" y="${gy + (sl.row - 1) * c}" width="${c}" height="${c}" style="fill:${fillOf(e)};stroke:#4A5266" stroke-width="0.9"><title>${esc(e.symbol)}</title></rect>`;
        });
        s += `<g data-figpart="${id}:table">${g}</g>`;
        const gw = 18 * c, gh = 7 * c;
        // a broad arrow with its name written along it
        const arrow = (k, x1, y1, x2, y2, wdt = 26) => {
            const A = PT_TRENDS[k], dx = x2 - x1, dy = y2 - y1, Lr = Math.hypot(dx, dy), ux = dx / Lr, uy = dy / Lr, nx = -uy, ny = ux, hw = wdt / 2, head = 34;
            const bx = x2 - ux * head, by = y2 - uy * head;
            const P = [[x1 + nx * hw, y1 + ny * hw], [bx + nx * hw, by + ny * hw], [bx + nx * (hw + 10), by + ny * (hw + 10)], [x2, y2], [bx - nx * (hw + 10), by - ny * (hw + 10)], [bx - nx * hw, by - ny * hw], [x1 - nx * hw, y1 - ny * hw]];
            let ang = Math.atan2(dy, dx) * 180 / Math.PI; if (ang > 90) ang -= 180; if (ang < -90) ang += 180;
            const mx = (x1 + bx) / 2, my = (y1 + by) / 2;
            return `<path d="M${P.map(q => `${num(q[0], 1)} ${num(q[1], 1)}`).join('L')}Z" style="fill:${A.col};stroke:#3A4256" stroke-width="1" opacity="0.9"/>`
                + `<text transform="translate(${num(mx, 1)} ${num(my, 1)}) rotate(${num(ang, 1)})" y="6" font-size="17" text-anchor="middle" style="fill:${PT_INK}">${esc(A.name)}</text>`;
        };
        const parts = {
            electron_gain_enthalpy: [arrow('electron_gain_enthalpy', gx - 10, 48, gx + gw + 60, 48), arrow('electron_gain_enthalpy', W - 50, gy + gh + 120, W - 50, 40)],
            ionization_enthalpy: [arrow('ionization_enthalpy', gx - 10, 100, gx + gw + 60, 100), arrow('ionization_enthalpy', W - 104, gy + gh + 120, W - 104, 40)],
            atomic_radius: [arrow('atomic_radius', gx + gw + 60, H - 104, gx - 10, H - 104), arrow('atomic_radius', 136, 40, 136, gy + gh + 120)],
            electronegativity: [arrow('electronegativity', gx - 10, H - 50, gx + gw + 60, H - 50), arrow('electronegativity', 70, gy + gh + 120, 70, 40)],
            nonmetallic_character: [arrow('nonmetallic_character', gx + 40, gy + gh - 40, gx + gw - 10, gy + 30)],
            metallic_character: [arrow('metallic_character', gx + gw + 10, gy + 80, gx + 40, gy + gh + 30)]
        };
        Object.entries(parts).forEach(([k, a]) => {
            const act = p.tap !== false ? ` data-act="trend:${k}" tabindex="0" role="button" aria-label="${esc(PT_TRENDS[k].name)}" style="cursor:pointer"` : '';
            s += `<g data-figpart="${id}:${k}"${act}${on && on !== k ? ' opacity="0.22"' : ''}>${a.join('')}</g>`;
        });
        if (T) {
            const why = {
                atomic_radius: 'Across a period the nuclear charge grows while the electrons stay in one shell, so they are pulled in; down a group a new shell is added each period.',
                ionization_enthalpy: 'Across a period the effective nuclear charge rises, so the outer electron is held more tightly; down a group it is farther out and better shielded.',
                electron_gain_enthalpy: 'Across a period atoms get smaller and pull harder on an added electron (more negative); down a group the added electron is farther from the nucleus.',
                electronegativity: 'Electronegativity follows the pull of the nucleus on the bonding pair: up across a period, down a group as the atoms get bigger.',
                nonmetallic_character: 'Non-metals gain electrons easily: high electronegativity, at the top right.',
                metallic_character: 'Metals lose electrons easily: low ionization enthalpy, at the bottom left.'
            }[on];
            s += tx(gx - 10, gy + gh + 50, heat ? `colours: real ${heat.P.name} (${minus(String(Math.round(heat.lo)))} to ${minus(String(Math.round(heat.hi)))}${heat.P.unit ? ' ' + heat.P.unit : ''}; darker = more)` : 'colours: metals blue, metalloids orange, non-metals green', { size: 15, color: C.pencil });
            wrapText(why, 72).forEach((l, i) => { s += tx(gx - 10, gy + gh + 74 + i * 20, l, { size: 15 }); });
        }
        return svgWrap(id, W, H, s, label || 'The periodic trends of elements in the periodic table');
    }
    F.register('periodic_table', {
        title: 'The Periodic Table: long form, the s p d f blocks, and the periodic trends',
        use_when: 'NCERT Figs 3.2, 3.3 and 3.7 and any question about where an element sits. Long form with atomic numbers and '
            + 'outer configurations; the four blocks; the trend arrows. Colour by the book\'s metal / non-metal / metalloid '
            + 'scheme, by block, or by real data (atomic radius, ionization enthalpy, electronegativity, electron gain enthalpy). '
            + 'Tap an element for its configuration and values; Play fills the table in order of Z (2, 8, 8, 18, 18, 32, 32).',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['long', 'blocks', 'trends'], desc: 'long form (Fig 3.2, default), the four blocks (Fig 3.3), the trend arrows (Fig 3.7)' },
            color: { type: 'string', enum: ['book', 'block', 'atomic_radius', 'ie1', 'electronegativity', 'electron_gain'], desc: 'cell colours (default book: metals, non-metals, metalloids, noble gases)' },
            show: { type: 'string', enum: ['config', 'symbol', 'value'], desc: 'what each cell shows under the symbol (long form)' },
            highlight: { type: 'array', desc: 'part ids to keep bright, the rest fade: "period-3", "group-17", "s_block", "metalloids", "lanthanoids", "el-na"' },
            selected: { type: 'string', desc: 'an element symbol, ringed (a tap selects)' },
            trend: { type: 'string', enum: Object.keys(PT_TRENDS), desc: 'trends view: the trend to light, with the table coloured by its real data' },
            hydrogen: { type: 'string', enum: ['book', 'group1'], desc: 'H apart above the table (book) or in group 1' },
            chips: { type: 'boolean', desc: 'show tap chips that recolour the table (understanding version)' },
            tap: { type: 'boolean', desc: 'false: cells do not respond to taps' },
            note: { type: 'string', desc: 'a small note at the bottom' },
            at: { type: 'number', min: 0, desc: 'time when played, s: the table fills in order of Z' }
        },
        parts: 'el-<symbol> (el-na), group-1 … group-18, s_block, p_block, d_block, f_block, lanthanoids, actinoids; period-N-label, group-N-label; trends view: atomic_radius, ionization_enthalpy, electron_gain_enthalpy, electronegativity, metallic_character, nonmetallic_character, table',
        example: { view: 'long' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            if (p.selected && !BY[p.selected]) errs.push(`unknown element "${p.selected}"`);
            [].concat(p.highlight || []).forEach(h => { if (!ptMembers(h).length) errs.push(`highlight "${h}" names no elements`); });
            return errs;
        },
        animate: { param: 'at', end: p => ((p.view || 'long') === 'long' && p.at != null ? 118 / PT_RATE + 1 : 0), label: 't' },
        tappable: p => p.tap !== false,
        act(p, action) {
            const [k, v] = action.split(':');
            if (k === 'el') return Object.assign({}, p, { selected: p.selected === v ? undefined : v });
            if (k === 'color') return Object.assign({}, p, { color: v, show: PT_PROPS[v] ? 'value' : 'config' });
            if (k === 'trend') return Object.assign({}, p, { trend: p.trend === v ? undefined : v });
            return null;
        },
        compute(p) { return ptFacts(p); },
        readout(p) {
            const f = ptFacts(p);
            if (!f.symbol) return (p.view || 'long') === 'trends' ? [] : [['tap an element', 'its configuration and values']];
            const rows = [[`${f.name} (${f.symbol})`, `Z = ${f.Z}, period ${f.period}${f.group ? `, group ${f.group}` : ''}, ${f.block}-block`], ['configuration', f.configuration.replace(/(\d)([spdf])(\d+)/g, (m, n, l, c) => n + l + sup(c))],
                ['type', { metal: 'metal', nonmetal: 'non-metal', metalloid: 'metalloid', noble: 'noble gas' }[f.category]]];
            Object.entries(f.values).forEach(([k, v]) => rows.push([PT_PROPS[k].name, `${minus(String(v.value))}${v.unit ? ' ' + v.unit : ''}  (${v.source})`]));
            return rows;
        },
        render(p, id, label) {
            need();
            const v = p.view || 'long';
            return v === 'blocks' ? renderBlocks(p, id, label) : v === 'trends' ? renderTrends(p, id, label) : renderLongTable(p, id, label);
        }
    });

    /* ---------------------------------------------------------------- tool: mendeleev_table (Fig 3.1) */
    // the table as the book prints it (Mendeleev, 1905): [series, group, name, symbol, atomic weight]; Fe Co Ni etc. share
    // group VIII. Even series sit to the left of a cell, odd ones (and series 1) to the right, as in the book.
    const MENDELEEV = [
        [1, 'I', 'Hydrogen', 'H', '1.008'],
        [2, '0', 'Helium', 'He', '4.0'], [2, 'I', 'Lithium', 'Li', '7.03'], [2, 'II', 'Beryllium', 'Be', '9.1'], [2, 'III', 'Boron', 'B', '11.0'],
        [2, 'IV', 'Carbon', 'C', '12.0'], [2, 'V', 'Nitrogen', 'N', '14.04'], [2, 'VI', 'Oxygen', 'O', '16.00'], [2, 'VII', 'Fluorine', 'F', '19.0'],
        [3, '0', 'Neon', 'Ne', '19.9'], [3, 'I', 'Sodium', 'Na', '23.5'], [3, 'II', 'Magnesium', 'Mg', '24.3'], [3, 'III', 'Aluminium', 'Al', '27.0'],
        [3, 'IV', 'Silicon', 'Si', '28.4'], [3, 'V', 'Phosphorus', 'P', '31.0'], [3, 'VI', 'Sulphur', 'S', '32.06'], [3, 'VII', 'Chlorine', 'Cl', '35.45'],
        [4, '0', 'Argon', 'Ar', '38'], [4, 'I', 'Potassium', 'K', '39.1'], [4, 'II', 'Calcium', 'Ca', '40.1'], [4, 'III', 'Scandium', 'Sc', '44.1'],
        [4, 'IV', 'Titanium', 'Ti', '48.1'], [4, 'V', 'Vanadium', 'V', '51.4'], [4, 'VI', 'Chromium', 'Cr', '52.1'], [4, 'VII', 'Manganese', 'Mn', '55.0'],
        [4, 'VIII', 'Iron', 'Fe', '55.9'], [4, 'VIII', 'Cobalt', 'Co', '59'], [4, 'VIII', 'Nickel', 'Ni', '59'],
        [5, 'I', 'Copper', 'Cu', '63.6'], [5, 'II', 'Zinc', 'Zn', '65.4'], [5, 'III', 'Gallium', 'Ga', '70.0'], [5, 'IV', 'Germanium', 'Ge', '72.3'],
        [5, 'V', 'Arsenic', 'As', '75'], [5, 'VI', 'Selenium', 'Se', '79'], [5, 'VII', 'Bromine', 'Br', '79.95'],
        [6, '0', 'Krypton', 'Kr', '81.8'], [6, 'I', 'Rubidium', 'Rb', '85.4'], [6, 'II', 'Strontium', 'Sr', '87.6'], [6, 'III', 'Yttrium', 'Y', '89.0'],
        [6, 'IV', 'Zirconium', 'Zr', '90.6'], [6, 'V', 'Niobium', 'Nb', '94.0'], [6, 'VI', 'Molybdenum', 'Mo', '96.0'],
        [6, 'VIII', 'Ruthenium', 'Ru', '101.7'], [6, 'VIII', 'Rhodium', 'Rh', '103.0'], [6, 'VIII', 'Palladium', 'Pd', '106.5'],
        [7, 'I', 'Silver', 'Ag', '107.9'], [7, 'II', 'Cadmium', 'Cd', '112.4'], [7, 'III', 'Indium', 'In', '114.0'], [7, 'IV', 'Tin', 'Sn', '119.0'],
        [7, 'V', 'Antimony', 'Sb', '120.0'], [7, 'VI', 'Tellurium', 'Te', '127.6'], [7, 'VII', 'Iodine', 'I', '126.9'],
        [8, '0', 'Xenon', 'Xe', '128'], [8, 'I', 'Caesium', 'Cs', '132.9'], [8, 'II', 'Barium', 'Ba', '137.4'], [8, 'III', 'Lanthanum', 'La', '139'], [8, 'IV', 'Cerium', 'Ce', '140'],
        [10, 'III', 'Ytterbium', 'Yb', '173'], [10, 'V', 'Tantalum', 'Ta', '183'], [10, 'VI', 'Tungsten', 'W', '184'],
        [10, 'VIII', 'Osmium', 'Os', '191'], [10, 'VIII', 'Iridium', 'Ir', '193'], [10, 'VIII', 'Platinum', 'Pt', '194.9'],
        [11, 'I', 'Gold', 'Au', '197.2'], [11, 'II', 'Mercury', 'Hg', '200.0'], [11, 'III', 'Thallium', 'Tl', '204.1'], [11, 'IV', 'Lead', 'Pb', '206.9'], [11, 'V', 'Bismuth', 'Bi', '208'],
        [12, 'II', 'Radium', 'Ra', '224'], [12, 'IV', 'Thorium', 'Th', '232'], [12, 'VI', 'Uranium', 'U', '239']
    ];
    const MEND_GROUPS = ['0', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII'];
    const MEND_OXIDE = ['R', 'R₂O', 'RO', 'R₂O₃', 'RO₂', 'R₂O₅', 'RO₃', 'R₂O₇', 'RO₄'];
    const MEND_HYDRIDE = ['', '', '', '', 'RH₄', 'RH₃', 'RH₂', 'RH', ''];
    // NCERT Table 3.3: what Mendeleev predicted for the gaps under aluminium and silicon, and what was found
    const EKA = {
        Ga: { eka: 'Eka-aluminium', rows: [['atomic weight', '68', '70'], ['density / g cm⁻³', '5.9', '5.94'], ['melting point / K', 'low', '302.93'], ['formula of oxide', 'E₂O₃', 'Ga₂O₃'], ['formula of chloride', 'ECl₃', 'GaCl₃']] },
        Ge: { eka: 'Eka-silicon', rows: [['atomic weight', '72', '72.6'], ['density / g cm⁻³', '5.5', '5.36'], ['melting point / K', 'high', '1231'], ['formula of oxide', 'EO₂', 'GeO₂'], ['formula of chloride', 'ECl₄', 'GeCl₄']] }
    };
    function mendFacts(p) {
        const gaps = p.gaps ? ['Ga', 'Ge'] : [];
        const sel = p.selected ? MENDELEEV.find(r => r[3] === p.selected) : null;
        return { elements: MENDELEEV.length, gaps, noble_column: p.noble !== false,
                 selected: sel ? { series: sel[0], group: sel[1], name: sel[2], symbol: sel[3], weight: sel[4], eka: gaps.includes(sel[3]) ? EKA[sel[3]] : null } : null,
                 inversion: { Te: 127.6, I: 126.9, note: 'Te is heavier than I but sits before it: Mendeleev put properties first' } };
    }
    F.register('mendeleev_table', {
        title: 'Mendeleev\'s Periodic Table (as printed in the book, Fig 3.1)',
        use_when: 'NCERT Fig 3.1, and why Mendeleev mattered: elements by atomic weight in series (rows) and groups 0, I … VIII, '
            + 'with the higher oxides and hydrides each group forms. Show his gaps for gallium and germanium (eka-aluminium, '
            + 'eka-silicon) with the predicted and found properties (Table 3.3), the Te / I swap, and that group 0 came later.',
        subjects: ['Chemistry'],
        params: {
            gaps: { type: 'boolean', desc: 'show Ga and Ge as Mendeleev\'s gaps (eka-aluminium, eka-silicon)' },
            inversion: { type: 'boolean', desc: 'mark tellurium (127.6) placed before iodine (126.9)' },
            noble: { type: 'boolean', desc: 'false: grey out group 0, added after the noble gases were found in the 1890s' },
            selected: { type: 'string', desc: 'a symbol in the table (a tap selects; a gap shows its predictions)' },
            highlight: { type: 'array', desc: 'part ids to keep bright: "group-vii", "series-3", "el-te"' }
        },
        parts: 'el-<symbol>, group-0 … group-viii (columns), series-1 … series-12 (row labels), oxides, hydrides, eka_aluminium, eka_silicon, inversion',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (p.selected && !MENDELEEV.some(r => r[3] === p.selected)) errs.push(`"${p.selected}" is not in Mendeleev's table`);
            return errs;
        },
        tappable: () => true,
        act(p, action) { const [k, v] = action.split(':'); return k === 'el' ? Object.assign({}, p, { selected: p.selected === v ? undefined : v }) : null; },
        compute(p) { return mendFacts(p); },
        readout(p) {
            const f = mendFacts(p), s = f.selected;
            if (!s) return [['tap an element', 'its series, group and atomic weight']];
            if (s.eka) return [[s.eka.eka, 'predicted → found'], ...s.eka.rows.map(r => [r[0], `${r[1]} → ${r[2]}`])];
            return [[`${s.name} (${s.symbol})`, `series ${s.series}, group ${s.group}`], ['atomic weight (as printed)', s.weight]];
        },
        render(p, id, label) {
            const f = mendFacts(p), SW = 70, GW = 112, VW = 336, RH = 50, X0 = 16, Y0 = 92;
            const colX = g => X0 + SW + (g === 'VIII' ? 8 * GW : MEND_GROUPS.indexOf(g) * GW);
            const colW = g => (g === 'VIII' ? VW : GW);
            const W = X0 + SW + 8 * GW + VW + 16, rowsY = s => Y0 + (s - 1) * RH, H = Y0 + 12 * RH + 136;
            const lit = p.highlight ? new Set([].concat(p.highlight)) : null;
            let s = tx(W / 2, 30, 'PERIODIC SYSTEM OF THE ELEMENTS IN GROUPS AND SERIES', { size: 19, anchor: 'middle', weight: 700 });
            s += `<rect x="${X0}" y="${Y0 - 46}" width="${W - 2 * X0}" height="${12 * RH + 46 + 2 * 56 - 6}" style="fill:none;stroke:${C.ink}" stroke-width="1.4"/>`;
            s += tx(X0 + SW / 2, Y0 - 16, 'SERIES', { size: 14, anchor: 'middle', weight: 700 });
            // columns: header, background, cells (each element nested in its group so "group-vii" lights the column)
            MEND_GROUPS.forEach((g, gi) => {
                const x = colX(g), w = colW(g), late = g === '0' && p.noble === false;
                let col = `<rect x="${x}" y="${Y0 - 46}" width="${w}" height="${12 * RH + 46}" style="fill:${gi % 2 ? '#F5E0EA' : '#DCEBD2'};stroke:${C.ink}" stroke-width="0.8" opacity="${late ? 0.35 : 0.85}"/>`;
                col += tx(x + w / 2, Y0 - 16, g, { size: 18, anchor: 'middle', weight: 700, color: PT_INK });
                MENDELEEV.filter(r => r[1] === g).forEach(r => {
                    const [ser, , name, sym, wt] = r, k = MENDELEEV.filter(q => q[0] === ser && q[1] === g).indexOf(r);
                    const right = ser === 1 || ser % 2 === 1, cw = g === 'VIII' ? VW / 3 : GW;
                    const x0 = g === 'VIII' ? x + k * cw : x, y = rowsY(ser);
                    const anchor = g === 'VIII' ? 'start' : right ? 'end' : 'start', xx = g === 'VIII' ? x0 + 8 : right ? x0 + cw - 8 : x0 + 8;
                    const gap = f.gaps.includes(sym), sel = p.selected === sym;
                    let c = '';
                    if (gap) {
                        c += `<rect x="${x0 + 4}" y="${y + 3}" width="${cw - 8}" height="${RH - 6}" rx="6" style="fill:#FFF7E0;stroke:${C.val}" stroke-width="2" stroke-dasharray="6 4"/>`
                            + `<text x="${x0 + cw / 2}" y="${y + 21}" font-size="14" text-anchor="middle" style="fill:${PT_INK}">${EKA[sym].eka}</text>`
                            + `<text x="${x0 + cw / 2}" y="${y + 40}" font-size="17" font-weight="700" text-anchor="middle" style="fill:${C.val}">? ${EKA[sym].rows[0][1]}</text>`;
                    } else {
                        c += `<text x="${xx}" y="${y + 19}" font-size="14" text-anchor="${anchor}" style="fill:${PT_INK}">${esc(name)}</text>`
                            + `<text x="${xx}" y="${y + 40}" font-size="17" text-anchor="${anchor}" style="fill:${PT_INK}"><tspan font-weight="700">${esc(sym)}</tspan> ${esc(wt)}</text>`;
                    }
                    if (sel) c += `<rect x="${x0 + 2}" y="${y + 1}" width="${cw - 4}" height="${RH - 2}" style="fill:none;stroke:${C.val}" stroke-width="3.5"/>`;
                    const fade = lit && !lit.has(`el-${sym.toLowerCase()}`) && !lit.has(`group-${g.toLowerCase()}`) && !lit.has(`series-${ser}`);
                    col += `<g data-figpart="${id}:${gap ? (sym === 'Ga' ? 'eka_aluminium' : 'eka_silicon') : `el-${sym.toLowerCase()}`}" data-act="el:${sym}" tabindex="0" role="button" aria-label="${esc(name)}" style="cursor:pointer"${fade ? ' opacity="0.25"' : ''}><rect x="${x0}" y="${y}" width="${cw}" height="${RH}" style="fill:transparent"/>${c}</g>`;
                });
                if (g === 'VIII') ['(Cu)', '(Ag)', '(Au)'].forEach((t, i) => { col += tx(x + VW - 6, rowsY([4, 6, 10][i]) + 19, t, { size: 14, anchor: 'end', color: PT_INK }); });
                s += `<g data-figpart="${id}:group-${g.toLowerCase()}">${col}</g>`;
            });
            for (let r = 1; r <= 12; r++) {
                s += `<g data-figpart="${id}:series-${r}">${tx(X0 + SW / 2, rowsY(r) + 32, String(r), { size: 17, anchor: 'middle' })}</g>`;
                if ([1, 3, 5, 7, 9, 11, 12].includes(r)) s += line(X0, rowsY(r) + RH, W - X0, rowsY(r) + RH, C.ink, r === 12 ? 1.4 : 0.8);
            }
            // the formulas of the higher oxides and hydrides
            const yo = rowsY(13) + 46, yh = yo + 56;
            s += `<g data-figpart="${id}:oxides">${tx(W / 2, yo - 24, 'HIGHER SALINE OXIDES', { size: 14, anchor: 'middle', color: C.pencil })}${MEND_GROUPS.map((g, i) => tx(colX(g) + colW(g) / 2, yo, MEND_OXIDE[i], { size: 17, anchor: 'middle' })).join('')}</g>`;
            s += `<g data-figpart="${id}:hydrides">${tx(W / 2, yh - 24, 'HIGHER GASEOUS HYDROGEN COMPOUNDS', { size: 14, anchor: 'middle', color: C.pencil })}${MEND_GROUPS.map((g, i) => (MEND_HYDRIDE[i] ? tx(colX(g) + colW(g) / 2, yh, MEND_HYDRIDE[i], { size: 17, anchor: 'middle' }) : '')).join('')}</g>`;
            if (p.inversion) {
                const xt = colX('VI') + GW - 30, xi = colX('VII') + GW - 30, y = rowsY(7) + RH + 14;
                s += `<g data-figpart="${id}:inversion">` + `<path d="M${xt},${y - 12} Q${(xt + xi) / 2},${y + 22} ${xi},${y - 12}" style="fill:none;stroke:${C.plus}" stroke-width="2.4"/>`
                    + `<path d="M${xi - 9},${y - 6} L${xi},${y - 13} L${xi + 1},${y - 2}" style="fill:none;stroke:${C.plus}" stroke-width="2.4"/>`
                    + tx((xt + xi) / 2, y + 30, 'Te 127.6 before I 126.9: properties first', { size: 15, anchor: 'middle', color: C.plus, weight: 700 }) + '</g>';
            }
            if (p.noble === false) s += tx(colX('0') + GW / 2, rowsY(12) + RH - 8, 'added later', { size: 14, anchor: 'middle', color: C.plus, weight: 700 });
            const sel = f.selected && f.selected.eka;
            if (sel) {
                const bx = colX('I') + 6, by = rowsY(9) + 4;
                let t = `<rect x="${bx}" y="${by}" width="${3 * GW + 40}" height="${RH * 2 - 4}" rx="8" style="fill:${C.paper};stroke:${C.val}" stroke-width="2"/>`;
                t += tx(bx + 12, by + 22, `${sel.eka}: predicted → found (${f.selected.symbol === 'Ga' ? 'gallium' : 'germanium'})`, { size: 15, weight: 700 });
                sel.rows.slice(0, 4).forEach((r, i) => { t += tx(bx + 12 + (i % 2) * 188, by + 46 + Math.floor(i / 2) * 22, `${r[0]}: ${r[1]} → ${r[2]}`, { size: 14 }); });
                s += `<g data-figpart="${id}:prediction">${t}</g>`;
            }
            return svgWrap(id, W, H, s, label || 'Mendeleev\'s Periodic Table');
        }
    });

    /* ---------------------------------------------------------------- tool: trend_plot (Figs 3.4–3.6) */
    // why a point sits where it does, from the configurations (the reasons NCERT §3.7 gives)
    function trendWhy(prop, e, prev) {
        const P = V(e, 'period'), G = V(e, 'group'), cfg = supCfg(V(e, 'configuration')), sym = e.symbol;
        const last = e.configuration.subshells.slice().sort((a, b) => byNL(a[0], b[0])).pop();
        if (prop === 'ie1') {
            if (PT_NOBLE.has(sym)) return `${sym} has a closed shell (${cfg}): its electrons are held very tightly, so ΔᵢH is a peak.`;
            if (G === 1 && sym !== 'H') return `${sym} has a single ${last[0]} electron outside a noble-gas core: far out and well shielded, so it leaves easily (a minimum).`;
            if (prev && V(prev, 'period') === P) {
                const pl = prev.configuration.subshells.slice().sort((a, b) => byNL(a[0], b[0])).pop(), up = PT_PROPS.ie1.get(e) > PT_PROPS.ie1.get(prev);
                if (!up && last[0][1] === 'p' && last[1] === 1) return `${sym} loses a ${last[0]} electron, ${prev.symbol} a ${pl[0]} electron. A p electron penetrates less towards the nucleus and is more shielded, so it is easier to remove, though ${sym} has the larger nuclear charge.`;
                if (!up && last[0][1] === 'p' && last[1] === 4) return `In ${sym} two of the four ${last[0]} electrons share one orbital. Their repulsion makes one easy to remove; ${prev.symbol} has three unpaired ${pl[0]} electrons (half-filled, Hund's rule).`;
                if (up) return `Across period ${P}: one more proton, but the new electron joins the same shell, so the effective nuclear charge rises and ΔᵢH goes up.`;
            }
            if (prev && V(prev, 'group') === G) return `Down group ${G}: each step adds a shell; the outer electron is farther out and better shielded, so ΔᵢH falls.`;
        }
        if (prop === 'atomic_radius') {
            if (prev && V(prev, 'period') === P) return `Across period ${P}: the electrons stay in shell n = ${P} while the nuclear charge grows, so they are pulled closer: smaller.`;
            if (prev && V(prev, 'group') === G) return `Down group ${G}: ${sym} has one more shell (n = ${P}) than ${prev.symbol}, so it is larger.`;
        }
        if (prop === 'electronegativity') {
            if (prev && V(prev, 'period') === P) return `Across period ${P}: smaller atoms with a larger effective nuclear charge pull the bonding pair harder.`;
            if (prev && V(prev, 'group') === G) return `Down group ${G}: a larger atom holds the bonding pair farther from its nucleus, so the pull is weaker.`;
        }
        return `${V(e, 'name')}: ${cfg}`;
    }
    const tpStep = span => { const r = span / 5, p10 = 10 ** Math.floor(Math.log10(r)), m = r / p10; return (m < 1.5 ? 1 : m < 3 ? 2 : m < 7 ? 5 : 10) * p10; };
    function trendFacts(p) {
        need();
        const P = PT_PROPS[p.property || 'ie1'];
        const series = (p.series || []).map(list => list.map(sym => BY[sym]).filter(Boolean));
        if (p.z_range) { const [a, b] = p.z_range, list = []; for (let z = a; z <= b; z++) if (BY[z]) list.push(BY[z]); series.push(list); }
        const pts = series.map(list => list.map(e => ({ symbol: e.symbol, Z: e.z, value: P.get(e), source: srcName(P.src(e)) })).filter(q => q.value != null));
        const out = { property: p.property || 'ie1', name: P.name, unit: P.unit, series: pts };
        if (p.selected) {
            const e = BY[p.selected], si = series.findIndex(l => l.includes(e)), i = si >= 0 ? series[si].indexOf(e) : -1;
            if (i >= 0) out.selected = { symbol: e.symbol, value: P.get(e), source: srcName(P.src(e)), why: trendWhy(out.property, e, i > 0 ? series[si][i - 1] : null) };
        }
        return out;
    }
    F.register('trend_plot', {
        title: 'A periodic property against atomic number (atomic radius, ionization enthalpy, electronegativity)',
        use_when: 'NCERT Figs 3.4(a), 3.4(b), 3.5, 3.6(a), 3.6(b): atomic radius across period 2 or down groups 1 and 17; first '
            + 'ionization enthalpy for Z = 1–60, across period 2, down group 1. Values from the data (NCERT first). Tap a point: '
            + 'the reason (shielding, a new shell, the 2p electron of B, the paired 2p electron of O).',
        subjects: ['Chemistry'],
        params: {
            property: { type: 'string', enum: Object.keys(PT_PROPS), desc: 'what to plot (default ie1)' },
            series: { type: 'array', desc: 'lists of symbols, one line each, e.g. [["Li","Na","K","Rb","Cs"],["F","Cl","Br","I"]]' },
            z_range: { type: 'array', desc: '[first Z, last Z]: one line through every element (Fig 3.5)' },
            labels: { type: 'string', enum: ['symbol', 'value', 'peaks', 'none'], desc: 'point labels: "Li", "Li(520)", only noble gases and alkali metals, none' },
            x: { type: 'array', desc: '[min, max, step] of the Z axis' },
            y: { type: 'array', desc: '[min, max, step] of the value axis' },
            selected: { type: 'string', desc: 'a symbol on the plot (a tap selects; the reason shows)' },
            note: { type: 'string', desc: 'a small note under the plot (e.g. where the book prints a different value)' }
        },
        parts: 'line-1, line-2 (each series), pt-<symbol> (pt-li), axes',
        example: { property: 'ie1', series: [['Li', 'Be', 'B', 'C', 'N', 'O', 'F', 'Ne']], labels: 'value' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length) return errs;
            if (!DATA) return ['element data not loaded'];
            if (!(p.series || []).length && !p.z_range) errs.push('give series or z_range');
            (p.series || []).forEach(l => l.forEach(s => { if (!BY[s]) errs.push(`unknown element "${s}"`); else if (PT_PROPS[p.property || 'ie1'].get(BY[s]) == null) errs.push(`no ${p.property || 'ie1'} for ${s}`); }));
            return errs;
        },
        tappable: () => true,
        act(p, action) { const [k, v] = action.split(':'); return k === 'pt' ? Object.assign({}, p, { selected: p.selected === v ? undefined : v }) : null; },
        compute(p) { return trendFacts(p); },
        readout(p) {
            const f = trendFacts(p);
            if (!f.selected) return [['tap a point', 'why it sits there']];
            return [[f.selected.symbol, `${minus(String(f.selected.value))}${f.unit ? ' ' + f.unit : ''} (${f.selected.source})`], ['why', f.selected.why]];
        },
        render(p, id, label) {
            const f = trendFacts(p), all = f.series.flat();
            const W = 680, H = 520, x0 = 104, y0 = 430, w = 530, h = 350;
            const zs = all.map(q => q.Z), vs = all.map(q => q.value);
            const xs = p.x || (() => { const st = tpStep(Math.max(...zs) - Math.min(...zs) || 10); return [Math.max(0, Math.floor((Math.min(...zs) - 1) / st) * st), Math.ceil((Math.max(...zs) + 1) / st) * st, st]; })();
            const ys = p.y || (() => { const st = tpStep(Math.max(...vs) - Math.min(...vs) || 10); return [Math.floor(Math.min(...vs) / st) * st, Math.ceil(Math.max(...vs) / st) * st, st]; })();
            const X = z => x0 + (z - xs[0]) / (xs[1] - xs[0]) * w, Y = v => y0 - (v - ys[0]) / (ys[1] - ys[0]) * h;
            let s = `<rect x="${x0}" y="${y0 - h}" width="${w}" height="${h}" style="fill:var(--fig-plot, #FFF8DC)"/>`;
            let ax = line(x0, y0, x0 + w, y0, C.ink, 1.6) + line(x0, y0, x0, y0 - h - 8, C.ink, 1.6);
            for (let v = ys[0]; v <= ys[1] + 1e-9; v += ys[2]) ax += line(x0 - 6, Y(v), x0, Y(v), C.ink, 1.2) + tx(x0 - 10, Y(v) + 6, minus(String(+v.toFixed(3))), { size: 17, anchor: 'end' });
            for (let z = xs[0]; z <= xs[1] + 1e-9; z += xs[2]) ax += line(X(z), y0, X(z), y0 + 6, C.ink, 1.2) + tx(X(z), y0 + 26, String(z), { size: 17, anchor: 'middle' });
            ax += tx(x0 + w / 2, y0 + 58, 'Atomic number (Z)', { size: 19, anchor: 'middle' });
            const ylab = f.property === 'atomic_radius' ? 'Atomic radius / pm' : f.property === 'ie1' ? 'ΔᵢH / kJ mol⁻¹' : f.property === 'electron_gain' ? 'ΔegH / kJ mol⁻¹' : 'Electronegativity';
            ax += `<text transform="translate(${x0 - 70} ${y0 - h / 2}) rotate(-90)" font-size="19" text-anchor="middle" style="fill:${C.ink}">${esc(ylab)}</text>`;
            s += `<g data-figpart="${id}:axes">${ax}</g>`;
            const cols = ['var(--chem-minusC, #1F6FB2)', C.plus, C.green];
            const boxes = [];
            const free = b => b.x >= x0 + 2 && b.x + b.w <= x0 + w + 60 && b.y >= y0 - h - 30 && b.y + b.h <= y0 - 2 && !boxes.some(q => b.x < q.x + q.w && q.x < b.x + b.w && b.y < q.y + q.h && q.y < b.y + b.h);
            // points first (so labels can avoid them), then lines, then labels
            f.series.forEach(list => list.forEach(q => boxes.push({ x: X(q.Z) - 5, y: Y(q.value) - 5, w: 10, h: 10 })));
            f.series.forEach((list, si) => {
                const col = f.series.length > 1 ? cols[si % 3] : C.plus;
                let g = `<polyline points="${list.map(q => `${num(X(q.Z), 1)},${num(Y(q.value), 1)}`).join(' ')}" style="fill:none;stroke:${col}" stroke-width="2.4" stroke-linejoin="round"/>`;
                list.forEach((q, i) => {
                    const e = BY[q.symbol], lab = p.labels || 'symbol';
                    const show = lab === 'none' ? false : lab === 'peaks' ? (PT_NOBLE.has(q.symbol) || (V(e, 'group') === 1 && q.symbol !== 'H')) : true;
                    const text = lab === 'value' ? `${q.symbol}(${minus(String(q.value))})` : q.symbol;
                    const sel = p.selected === q.symbol;
                    let pt = circle(X(q.Z), Y(q.value), sel ? 7 : 4.5, sel ? C.val : PT_INK, null) + `<circle cx="${num(X(q.Z), 1)}" cy="${num(Y(q.value), 1)}" r="14" style="fill:transparent"/>`;
                    if (show) {
                        const fs = lab === 'peaks' ? 16 : 18, tw = text.length * fs * 0.52, th = fs;
                        const up = i > 0 && i < list.length - 1 ? (q.value >= list[i - 1].value && q.value >= list[i + 1].value) : null;
                        const cand = [[8, -8], [8, 8 + th], [-8 - tw, -8], [-8 - tw, 8 + th], [-tw / 2, -12], [-tw / 2, 14 + th]];
                        if (up === true) cand.unshift([-tw / 2, -12]); else if (up === false) cand.unshift([-tw / 2, 14 + th]);
                        const pick = cand.map(([dx, dy]) => ({ x: X(q.Z) + dx, y: Y(q.value) + dy - th, w: tw, h: th })).find(free) || { x: X(q.Z) + 8, y: Y(q.value) - 8 - th, w: tw, h: th };
                        boxes.push(pick);
                        pt += tx(pick.x, pick.y + th - 3, text, { size: fs, color: sel ? C.val : PT_INK, weight: sel ? 700 : null });
                    }
                    g += `<g data-figpart="${id}:pt-${q.symbol.toLowerCase()}" data-act="pt:${q.symbol}" tabindex="0" role="button" aria-label="${esc(q.symbol)}" style="cursor:pointer">${pt}</g>`;
                });
                s += `<g data-figpart="${id}:line-${si + 1}">${g}</g>`;
            });
            if (f.selected) {
                const ls = wrapText(f.selected.why, 74);
                ls.forEach((l, i) => { s += tx(16, 22 + i * 19, l, { size: 15, color: C.val, weight: 700 }); });
            }
            if (p.note) s += tx(W - 10, H - 8, p.note, { size: 14, anchor: 'end', color: C.pencil });
            return svgWrap(id, W, H, s, label || `${f.name} against atomic number`);
        }
    });

    /* ---------------------------------------------------------------- the engine and helpers, for pages and checks */
    F.chem = {
        atom: { make: makeAtom, aufbau: aufbauAtom, remove: removeElectron, add: addElectron, nextSlot, derive, rules, occupancy, toNobleGas, promote, unpairedOuter,
                geometry, blendGeometry, draw: drawAtom, electronXY },
        facts, fill, balanced, countAtoms, planTransfer, transferScene, planShare, shareScene,
        setData, element: s => BY[s] || null, data: () => DATA, parseSpecies, speciesName, configText,
        slaterZeff: (s, q, key) => { const a = makeAtom(s, { charge: q || 0 }); return slaterZeff(a.Z, occupancy(a), key); },
        atomFacts, ieFacts, pairFacts, sup, subs, fmtInt,
        particles: { facts: particleFacts, positions: particlePositions, substance: substanceOf, WATER },
        molecule: { atoms: moleculeAtoms, facts: moleculeFacts, place: placeAtoms, balls: drawBalls, grads: ballGrads, vdw, MOLS },
        gas: { scene: gasScene, REACTIONS },
        mole: { sample: moleSample, heapR, COMPOUNDS, DEFAULT: MOLE_DEFAULT },
        crystal: { facts: crystalFacts },
        periodic: { facts: ptFacts, members: ptMembers, outer: outerConfig, category: ptCategory, mendeleev: MENDELEEV, eka: EKA, trend: trendFacts, why: trendWhy }
    };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
