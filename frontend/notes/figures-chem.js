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
     bond_radii, resonance, vsepr, h2_bond, orbital_overlap, hybrid_orbitals, mo_diagram, h_bond   Chapter 4 (Figs 4.1–4.22)
     thermo_system, pv_work, gas_box, calorimeter, enthalpy_diagram, gas_mixing                    Chapter 5 (Figs 5.1–5.11)

   Pages load the data first:  QXFigures.chem.setData(await (await fetch('data/elements.json')).json())
   In Node (figtools.js) the data file is read automatically. Species are written "Na", "Na+", "Mg2+", "Cl-", "O2-".
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.register) throw new Error('figures-chem.js needs figures.js loaded first');
    const { esc, num, checkParams } = F.kit;
    const supRaise = F.kit.superscripts || (t => t);   // 10⁻⁶, K⁻¹: raised digits (the handwriting font has no superscript glyphs)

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
    const tx = (x, y, s, o = {}) => `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${o.size || 18}"${o.anchor ? ` text-anchor="${o.anchor}"` : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${o.color || C.ink}${o.opacity != null ? `;opacity:${num(o.opacity, 2)}` : ''}">${supRaise(esc(s))}</text>`;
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

    /* ================================================================ Chapter 4: chemical bonding
       bond_radii        bond length R = rA + rB (Fig 4.1); covalent and van der Waals radii of Cl₂ (Fig 4.2)
       resonance         Lewis structures, canonical forms and the hybrid (Figs 4.3–4.5); formal charges are counted
       vsepr             shapes from electron pairs, ball and stick or polyhedron (Figs 4.6, 4.17, 4.18)
       h2_bond           attraction and repulsion as two H atoms meet (Fig 4.7) and the potential energy curve (Fig 4.8)
       orbital_overlap   positive, negative and zero overlap of s and p orbitals (Fig 4.9)
       hybrid_orbitals   sp, sp², sp³ hybrids and the molecules they make: BeCl₂, BCl₃, CH₄, NH₃, H₂O, C₂H₄, C₂H₂
                         (Figs 4.10–4.16)
       mo_diagram        bonding and antibonding MOs (Figs 4.19, 4.20) and B₂ … Ne₂ occupancy and properties (Fig 4.21)
       h_bond            intramolecular H bond in o-nitrophenol (Fig 4.22), intermolecular in p-nitrophenol and HF */
    const BK = { blue: '#8FCBEE', blueDk: '#3E8DC4', grey: '#C9CDD4', greyDk: '#7D8390', ink: '#1E2747', pale: '#FFF8DC' };
    // an arrow with a filled head, from (x1, y1) to (x2, y2)
    function arrowTo(x1, y1, x2, y2, col = C.ink, w = 1.6, head = 10) {
        const a = Math.atan2(y2 - y1, x2 - x1), hx = x2 - head * Math.cos(a), hy = y2 - head * Math.sin(a);
        const p1 = [hx - head * 0.45 * Math.sin(a), hy + head * 0.45 * Math.cos(a)], p2 = [hx + head * 0.45 * Math.sin(a), hy - head * 0.45 * Math.cos(a)];
        return line(x1, y1, hx, hy, col, w) + `<path d="M${num(x2, 1)},${num(y2, 1)} L${num(p1[0], 1)},${num(p1[1], 1)} L${num(p2[0], 1)},${num(p2[1], 1)} Z" style="fill:${col}"/>`;
    }
    const dblArrow = (x1, y1, x2, y2, col = C.ink, w = 1.6) => arrowTo((x1 + x2) / 2, (y1 + y2) / 2, x2, y2, col, w) + arrowTo((x1 + x2) / 2, (y1 + y2) / 2, x1, y1, col, w);
    // a p-like lobe from (x, y) pointing at angle a (radians, screen), length L, half-width w
    function lobePath(x, y, a, L, w) {
        const c = Math.cos(a), s = Math.sin(a), P = (u, v) => `${num(x + u * c - v * s, 1)},${num(y + u * s + v * c, 1)}`;
        return `M${P(0, 0)} C${P(L * 0.1, -w * 1.15)} ${P(L * 1.02, -w * 1.05)} ${P(L, 0)} C${P(L * 1.02, w * 1.05)} ${P(L * 0.1, w * 1.15)} ${P(0, 0)} Z`;
    }
    const lobe = (x, y, a, L, w, fill, stroke = '#3A4256', extra = '') => `<path d="${lobePath(x, y, a, L, w)}" style="fill:${fill};stroke:${stroke}" stroke-width="1.1"${extra}/>`;
    function chipRow(x, y, list) {
        let s = '', xx = x;
        list.forEach(([act, t, on]) => {
            const w = t.length * 8.4 + 22;
            s += `<g data-act="${esc(act)}" tabindex="0" role="button" aria-label="${esc(t)}" style="cursor:pointer"><rect x="${num(xx, 1)}" y="${y}" width="${num(w, 1)}" height="28" rx="14" style="fill:${on ? C.ink : C.paper};stroke:${C.ink}" stroke-width="1.2"/>`
                + tx(xx + w / 2, y + 19, t, { size: 15, anchor: 'middle', color: on ? C.paper : C.ink, weight: on ? 700 : null }) + '</g>';
            xx += w + 8;
        });
        return s;
    }
    // text with a subscript: H_A → H with a lowered A
    const txs = (x, y, base, sub, o = {}) => `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${o.size || 18}"${o.anchor ? ` text-anchor="${o.anchor}"` : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${o.color || C.ink}">${esc(base)}<tspan dy="${num((o.size || 18) * 0.3, 1)}" font-size="${num((o.size || 18) * 0.7, 1)}">${esc(sub)}</tspan></text>`;
    const sign = (x, y, plus, size = 15) => tx(x, y + size * 0.35, plus ? '+' : '−', { size, anchor: 'middle', weight: 700, color: BK.ink });

    /* ---------------------------------------------------------------- tool: bond_radii (Figs 4.1, 4.2) */
    // NCERT Table 4.4: covalent radii / pm (single bonds), and Table 4.2: some measured bond lengths / pm
    const COV_R = { H: 37, C: 77, N: 74, O: 66, F: 64, P: 110, S: 104, Cl: 99, Br: 114, I: 133, Si: 118 };
    const BOND_LEN = { 'H-H': 74, 'F-F': 144, 'Cl-Cl': 199, 'Br-Br': 228, 'I-I': 267, 'H-F': 92, 'H-Cl': 127, 'H-Br': 141, 'H-I': 160, 'C-H': 107, 'O-H': 96, 'C-C': 154 };
    function radiiFacts(p) {
        const a = p.a || 'H', b = p.b || 'Cl', ra = COV_R[a], rb = COV_R[b];
        const meas = BOND_LEN[`${a}-${b}`] ?? BOND_LEN[`${b}-${a}`] ?? null;
        return { a, b, r_a_pm: ra, r_b_pm: rb, sum_pm: ra + rb, measured_pm: meas, cl: { covalent_pm: 99, bond_pm: 198, vdw_pm: 180, vdw_contact_pm: 360 } };
    }
    F.register('bond_radii', {
        title: 'Bond length and atomic radii: R = rA + rB; covalent and van der Waals radii of Cl₂',
        use_when: 'NCERT Figs 4.1 and 4.2: a bond length is the sum of the covalent radii; the van der Waals radius is half the '
            + 'distance between atoms of neighbouring molecules. Pick two atoms to compare rA + rB with the measured bond length.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['bond_length', 'chlorine'], desc: 'R = rA + rB (Fig 4.1, default) or Cl₂ radii (Fig 4.2)' },
            a: { type: 'string', enum: Object.keys(COV_R), desc: 'atom A for the bond-length view (drawn to scale when given)' },
            b: { type: 'string', enum: Object.keys(COV_R), desc: 'atom B' },
            values: { type: 'boolean', desc: 'show the radii in pm' },
            chips: { type: 'boolean', desc: 'tap chips: choose a bond (bond-length view) or a radius (chlorine view)' },
            focus: { type: 'string', enum: ['covalent', 'vdw'], desc: 'chlorine view: the radius to light' }
        },
        parts: 'atom_a, atom_b, r_a, r_b (Fig 4.1); covalent, vdw, bond, contact, space_filling (Fig 4.2)',
        tappable: p => !!p.chips,
        act(p, a) {
            const [k, v] = a.split(':');
            if (k === 'pair') { const [x, y] = v.split('-'); return Object.assign({}, p, { a: x, b: y }); }
            if (k === 'focus') return Object.assign({}, p, { focus: p.focus === v ? undefined : v });
            return null;
        },
        example: { view: 'bond_length' },
        validate(p) { return checkParams(this.params, p); },
        compute: radiiFacts,
        readout(p) {
            const f = radiiFacts(p);
            if (p.view === 'chlorine') return [['covalent radius of Cl', '99 pm (half of the Cl–Cl bond, 198 pm)'], ['van der Waals radius', '180 pm (half of 360 pm between molecules)']];
            if (!p.a) return [];
            const rows = [[`r(${f.a}) + r(${f.b})`, `${f.r_a_pm} + ${f.r_b_pm} = ${f.sum_pm} pm (Table 4.4)`]];
            if (f.measured_pm) rows.push(['measured bond length', `${f.measured_pm} pm (Table 4.2)`, Math.abs(f.measured_pm - f.sum_pm) > 4 ? 'note' : 'good']);
            if (f.measured_pm && f.sum_pm - f.measured_pm > 4) rows.push(['why shorter', 'a polar bond: the partial charges pull the atoms closer']);
            return rows;
        },
        render(p, id, label) {
            const W = p.view === 'chlorine' ? 640 : 600, H = p.view === 'chlorine' ? 420 : 440;
            let s = `<rect x="0" y="0" width="${W}" height="${H}" style="fill:${BK.pale}"/>`;
            if (p.view === 'chlorine') {
                // to scale, 0.45 px per pm: atoms 198 pm apart in a molecule, 360 pm apart between molecules
                const k = 0.45, u = [Math.SQRT1_2, Math.SQRT1_2], n = [-Math.SQRT1_2, Math.SQRT1_2], A1 = [430, 104];
                const at = (q, d1, d2) => [q[0] + u[0] * d1 + n[0] * d2, q[1] + u[1] * d1 + n[1] * d2];
                const mols = [[A1, at(A1, 198 * k, 0)], [at(A1, 0, 360 * k), at(A1, 198 * k, 360 * k)]];
                // left: the same two molecules as space-filling balls
                s += `<defs>${F.paint.ballDef(`${id}-cl`, '#9C9CE6')}</defs><g data-figpart="${id}:space_filling">`;
                mols.forEach(m => m.forEach(([x, y]) => { s += F.paint.ball(`${id}-cl`, x - 262, y + 14, 180 * k * 0.6); }));
                s += '</g>';
                let vdw = '', cov = '';
                mols.forEach(m => { m.forEach(([x, y]) => { vdw += circle(x, y, 180 * k, BK.pale, '#3A4256', 1.6); }); m.forEach(([x, y]) => { vdw += circle(x, y, 180 * k - 1.2, BK.pale); }); });
                mols.flat().forEach(([x, y]) => { const r = 99 * k; cov += circle(x, y, r, '#C9CDD4', '#3A4256', 1.3) + line(x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6, '#3A4256', 1.2) + line(x - r * 0.6, y + r * 0.6, x + r * 0.6, y - r * 0.6, '#3A4256', 1.2); });
                s += `<g data-figpart="${id}:vdw">${vdw}</g><g data-figpart="${id}:covalent">${cov}</g>`;
                const [p1, p2] = mols[0], [, p4] = mols[1];
                const off = (q, d) => [q[0] - n[0] * d, q[1] - n[1] * d];            // move to the upper right, away from molecule 2
                const b1 = off(p1, 120), b2 = off(p2, 120);
                s += `<g data-figpart="${id}:bond">${dblArrow(b1[0], b1[1], b2[0], b2[1], BK.ink, 1.4)}${line(p1[0], p1[1], b1[0], b1[1], BK.ink, 0.8, '3 4')}${line(p2[0], p2[1], b2[0], b2[1], BK.ink, 0.8, '3 4')}`
                    + tx((b1[0] + b2[0]) / 2 + 12, (b1[1] + b2[1]) / 2 - 10, '198 pm', { size: 18, weight: 700 }) + '</g>';
                s += `<g data-figpart="${id}:covalent-label">${txs(p1[0] - 70, p1[1] - 52, 'r', 'c', { size: 18, weight: 700 })}${tx(p1[0] - 52, p1[1] - 52, '= 99 pm', { size: 18, weight: 700 })}${line(p1[0] - 20, p1[1] - 44, p1[0] - 6, p1[1] - 8, BK.ink, 1)}</g>`;
                const c1 = [p2[0] + u[0] * 60, p2[1] + u[1] * 60], c2 = [p4[0] + u[0] * 60, p4[1] + u[1] * 60], cm = [(c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2];
                s += `<g data-figpart="${id}:contact">${dblArrow(c1[0], c1[1], c2[0], c2[1], BK.ink, 1.4)}${line(p2[0], p2[1], c1[0], c1[1], BK.ink, 0.8, '3 4')}${line(p4[0], p4[1], c2[0], c2[1], BK.ink, 0.8, '3 4')}`
                    + tx(cm[0] + 16, cm[1] + 12, '360 pm', { size: 18, weight: 700 }) + txs(cm[0] + 16, cm[1] + 36, 'r', 'vdw', { size: 18, weight: 700 }) + tx(cm[0] + 46, cm[1] + 36, '= 180 pm', { size: 18, weight: 700 }) + '</g>';
                if (p.chips) s += chipRow(12, 10, [['focus:covalent', 'covalent radius', p.focus === 'covalent'], ['focus:vdw', 'van der Waals radius', p.focus === 'vdw']]);
                if (p.focus) s = s.replace(`data-figpart="${id}:${p.focus === 'vdw' ? 'covalent' : 'vdw'}"`, `data-figpart="${id}:${p.focus === 'vdw' ? 'covalent' : 'vdw'}" opacity="0.25"`).replace(`data-figpart="${id}:${p.focus === 'vdw' ? 'bond' : 'contact'}"`, `data-figpart="${id}:${p.focus === 'vdw' ? 'bond' : 'contact'}" opacity="0.25"`);
                return svgWrap(id, W, H, s, label || 'Covalent and van der Waals radii in a chlorine molecule');
            }
            // Fig 4.1: two atoms, the radii meeting where the atoms touch
            const f = radiiFacts(p), scaled = !!p.a, k = scaled ? 118 / Math.max(f.r_a_pm, f.r_b_pm) : 1;
            const ra = scaled ? f.r_a_pm * k : 62, rb = scaled ? f.r_b_pm * k : 92, cy = 262, xa = 300 - (ra + rb) / 2, xb = xa + ra + rb;
            s += `<g data-figpart="${id}:atom_a">${circle(xa, cy, ra, 'none', '#22264A', 2)}${tx(xa, cy + ra + 30, scaled ? f.a : 'A', { size: 22, anchor: 'middle' })}</g>`;
            s += `<g data-figpart="${id}:atom_b">${circle(xb, cy, rb, 'none', '#22264A', 2)}${tx(xb, cy + rb + 30, scaled ? f.b : 'B', { size: 22, anchor: 'middle' })}</g>`;
            const top = cy - Math.max(ra, rb) - 34;
            [xa, xa + ra, xb].forEach(x => { s += line(x, top - 10, x, cy, '#22264A', 1.4, '7 5'); });
            s += `<g data-figpart="${id}:r_a">${line(xa, cy, xa + ra, cy, '#D0442F', 1.8, '7 4')}${dblArrow(xa, top, xa + ra, top, '#D0442F', 1.6)}${scaled && p.values !== false ? tx(xa + ra, top - 30, `r(${f.a}) = ${f.r_a_pm} pm`, { size: 18, anchor: 'end', color: '#D0442F', weight: 700 }) : txs(xa + ra / 2, top - 12, 'r', 'A', { size: 22, anchor: 'middle', color: '#D0442F', weight: 700 })}</g>`;
            s += `<g data-figpart="${id}:r_b">${line(xa + ra, cy, xb, cy, '#2B59C3', 1.8, '7 4')}${dblArrow(xa + ra, top, xb, top, '#2B59C3', 1.6)}${scaled && p.values !== false ? tx(xa + ra + 8, top - 10, `r(${f.b}) = ${f.r_b_pm} pm`, { size: 18, color: '#2B59C3', weight: 700 }) : txs(xa + ra + rb / 2, top - 12, 'r', 'B', { size: 22, anchor: 'middle', color: '#2B59C3', weight: 700 })}</g>`;
            s += tx(W / 2, H - 14, scaled ? `R = ${f.r_a_pm} + ${f.r_b_pm} = ${f.sum_pm} pm${f.measured_pm ? `; measured ${f.measured_pm} pm` : ''}` : 'R = rA + rB', { size: 19, anchor: 'middle', weight: 700 });
            if (p.chips) s += chipRow(12, 10, ['H-H', 'Cl-Cl', 'H-F', 'H-Cl', 'H-Br', 'H-I', 'C-C'].map(k => [`pair:${k}`, k.replace('-', '–'), `${f.a}-${f.b}` === k]));
            return svgWrap(id, W, H, s, label || 'The bond length in a covalent molecule AB');
        }
    });

    /* ---------------------------------------------------------------- tool: resonance (Figs 4.3, 4.4, 4.5) */
    // canonical forms: atoms [symbol, x, y, lone pairs], bonds [i, j, order]; valence electrons give the formal charges
    const VAL_E = { H: 1, C: 4, N: 5, O: 6, F: 7, S: 6, Cl: 7 };
    const RES = {
        O3: { name: 'ozone, O₃', atoms: [['O', 0, -40], ['O', -78, 40], ['O', 78, 40]], forms: [
                { lp: [1, 3, 2], bonds: [[0, 1, 1], [0, 2, 2]] }, { lp: [1, 2, 3], bonds: [[0, 1, 2], [0, 2, 1]] }],
              lengths: { 1: 148, 2: 121 }, hybrid_pm: 128, note: 'both O–O bonds 128 pm: between a single (148) and a double (121)' },
        CO3: { name: 'carbonate ion, CO₃²⁻', charge: -2, atoms: [['C', 0, 0], ['O', 0, -74], ['O', -66, 40], ['O', 66, 40]], forms: [
                { lp: [0, 2, 3, 3], bonds: [[0, 1, 2], [0, 2, 1], [0, 3, 1]] }, { lp: [0, 3, 2, 3], bonds: [[0, 1, 1], [0, 2, 2], [0, 3, 1]] },
                { lp: [0, 3, 3, 2], bonds: [[0, 1, 1], [0, 2, 1], [0, 3, 2]] }], note: 'all three C–O bonds are equal' },
        CO2: { name: 'carbon dioxide, CO₂', atoms: [['O', -84, 0], ['C', 0, 0], ['O', 84, 0]], forms: [
                { lp: [2, 0, 2], bonds: [[0, 1, 2], [1, 2, 2]] }, { lp: [3, 0, 1], bonds: [[0, 1, 1], [1, 2, 3]] }, { lp: [1, 0, 3], bonds: [[0, 1, 3], [1, 2, 1]] }],
              lengths: { 2: 121, 3: 110 }, hybrid_pm: 115, note: 'both C–O bonds 115 pm: between C=O (121) and C≡O (110)' }
    };
    function formalCharges(m, form) {
        return m.atoms.map(([el], i) => {
            const bonds = form.bonds.reduce((a, [x, y, o]) => a + (x === i || y === i ? o : 0), 0);
            return VAL_E[el] - 2 * form.lp[i] - bonds;
        });
    }
    function resFacts(p) {
        const m = RES[p.molecule || 'O3'];
        const forms = m.forms.map(f => ({ formal: formalCharges(m, f), electrons: f.lp.reduce((a, b) => a + 2 * b, 0) + 2 * f.bonds.reduce((a, b) => a + b[2], 0) }));
        const order = m.forms[0].bonds.map((b, k) => m.forms.reduce((a, f) => a + f.bonds[k][2], 0) / m.forms.length);
        const want = m.atoms.reduce((a, [el]) => a + VAL_E[el], 0) - (m.charge || 0);
        return { molecule: p.molecule || 'O3', name: m.name, forms, valence_electrons: want, average_bond_order: order, hybrid_pm: m.hybrid_pm || null, note: m.note };
    }
    // one Lewis structure: atoms, lone-pair dots, bonds as lines (or as pairs of dots), formal charges
    function lewisSvg(m, form, ox, oy, o = {}) {
        let s = '';
        const P = m.atoms.map(([el, x, y]) => [ox + x, oy + y]), gx = P.reduce((a, q) => a + q[0], 0) / P.length, gy = P.reduce((a, q) => a + q[1], 0) / P.length;
        // a bond length written beside its bond, on the side away from the molecule's centre (above for a straight molecule)
        const lenLabel = (a, b, nx, ny, t, col) => {
            const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, out = (mx - gx) * nx + (my - gy) * ny, sg = Math.abs(out) < 1 ? (ny < 0 ? 1 : -1) : out > 0 ? 1 : -1;
            const x = mx + nx * sg * 24, y = my + ny * sg * 24;
            return tx(x, y + 5, t, { size: 16, anchor: Math.abs(nx) < 0.3 ? 'middle' : nx * sg > 0 ? 'start' : 'end', color: col });
        };
        const fc = form ? formalCharges(m, form) : null;
        const bonds = form ? form.bonds : m.forms[0].bonds.map((b, k) => [b[0], b[1], null, k]);
        bonds.forEach(([i, j, ord, k]) => {
            const [x1, y1] = P[i], [x2, y2] = P[j], L = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L, uy = (y2 - y1) / L, nx = -uy, ny = ux, cut = 15;
            const a = [x1 + ux * cut, y1 + uy * cut], b = [x2 - ux * cut, y2 - uy * cut];
            if (ord == null) {          // the hybrid: one full line and one dashed (a partial second bond)
                s += line(a[0] + nx * 3, a[1] + ny * 3, b[0] + nx * 3, b[1] + ny * 3, BK.ink, 2) + line(a[0] - nx * 3, a[1] - ny * 3, b[0] - nx * 3, b[1] - ny * 3, BK.ink, 2, '5 4');
                if (m.hybrid_pm && o.lengths) s += lenLabel(a, b, nx, ny, `${m.hybrid_pm} pm`, C.val);
                return;
            }
            if (o.dots) {
                for (let q = 0; q < ord; q++) {
                    const t = 0.5 + (q - (ord - 1) / 2) * 0.16, cx = a[0] + (b[0] - a[0]) * t, cy = a[1] + (b[1] - a[1]) * t;
                    s += circle(cx + nx * 3.5, cy + ny * 3.5, 2.3, BK.ink) + circle(cx - nx * 3.5, cy - ny * 3.5, 2.3, BK.ink);
                }
            } else {
                for (let q = 0; q < ord; q++) { const off = (q - (ord - 1) / 2) * 6; s += line(a[0] + nx * off, a[1] + ny * off, b[0] + nx * off, b[1] + ny * off, BK.ink, 2); }
            }
            if (o.lengths && m.lengths && m.lengths[ord]) s += lenLabel(a, b, nx, ny, `${m.lengths[ord]} pm`, C.pencil);
        });
        m.atoms.forEach(([el], i) => {
            const [x, y] = P[i];
            s += tx(x, y + 8, el, { size: 24, anchor: 'middle', weight: 700, color: BK.ink });
            if (!form) return;
            // lone pairs: placed in the directions away from this atom's bonds
            const dirs = form.bonds.filter(b => b[0] === i || b[1] === i).map(b => { const j = b[0] === i ? b[1] : b[0]; return Math.atan2(P[j][1] - y, P[j][0] - x); });
            const cand = [-Math.PI / 2, Math.PI / 2, Math.PI, 0, -Math.PI / 4 * 3, -Math.PI / 4, Math.PI / 4 * 3, Math.PI / 4];
            const free = cand.map(a => ({ a, gap: Math.min(...dirs.map(d => Math.abs(Math.atan2(Math.sin(a - d), Math.cos(a - d))))) })).sort((u, v) => v.gap - u.gap);
            free.slice(0, form.lp[i]).forEach(({ a }) => {
                const cx = x + 17 * Math.cos(a), cy = y + 17 * Math.sin(a) + 1, px = -Math.sin(a) * 4, py = Math.cos(a) * 4;
                s += circle(cx + px, cy + py, 2.3, BK.ink) + circle(cx - px, cy - py, 2.3, BK.ink);
            });
            if (fc && fc[i] && o.charges !== false) s += tx(x + 15, y - 12, fc[i] > 0 ? '+' : fc[i] < -1 ? `${-fc[i]}−` : '−', { size: 17, weight: 700, color: fc[i] > 0 ? C.plus : C.minusC });
        });
        return s;
    }
    F.register('resonance', {
        title: 'Resonance: canonical Lewis structures and the resonance hybrid (O₃, CO₃²⁻, CO₂)',
        use_when: 'NCERT Figs 4.3, 4.4, 4.5 and §4.3.5: one Lewis structure cannot show the real molecule; draw its canonical '
            + 'forms (formal charges counted from the structure) and the hybrid with its measured bond lengths.',
        subjects: ['Chemistry'],
        params: {
            molecule: { type: 'string', enum: Object.keys(RES), desc: 'O3 (Fig 4.3, default), CO3 (Fig 4.4), CO2 (Fig 4.5)' },
            show: { type: 'string', enum: ['forms', 'hybrid', 'both'], desc: 'the canonical forms, the hybrid, or both (default: both for O₃, forms otherwise)' },
            style: { type: 'string', enum: ['lines', 'dots'], desc: 'bonds as lines (default) or as electron-pair dots (Fig 4.5)' },
            lengths: { type: 'boolean', desc: 'write the bond lengths (O₃, CO₂)' },
            charges: { type: 'boolean', desc: 'false hides the formal charges' },
            selected: { type: 'number', min: 0, max: 2, desc: 'a canonical form to ring (a tap selects)' }
        },
        parts: 'form-1, form-2, form-3, hybrid',
        example: { molecule: 'O3' },
        validate(p) { return checkParams(this.params, p); },
        tappable: () => true,
        act(p, a) { const [k, v] = a.split(':'); return k === 'form' ? Object.assign({}, p, { selected: p.selected === +v ? undefined : +v }) : null; },
        compute: resFacts,
        readout(p) {
            const f = resFacts(p), m = RES[f.molecule], rows = [['valence electrons', `${f.valence_electrons} in every form`]];
            const sel = p.selected != null ? p.selected : null;
            if (sel != null && f.forms[sel]) rows.push([`form ${['I', 'II', 'III'][sel]}: formal charges`, m.atoms.map(([el], i) => `${el} ${f.forms[sel].formal[i] > 0 ? '+' : ''}${minus(String(f.forms[sel].formal[i]))}`).join(', ')]);
            rows.push(['average bond order', f.average_bond_order.map(v => num(v, 2)).join(', ')]);
            rows.push(['the real molecule', f.note]);
            return rows;
        },
        render(p, id, label) {
            const key = p.molecule || 'O3', m = RES[key], show = p.show || (key === 'O3' ? 'both' : 'forms'), n = m.forms.length;
            const W = key === 'CO2' ? 900 : 660, H = show === 'both' && n === 2 ? 470 : 250;
            let s = '';
            const fx = n === 2 ? [160, 500] : key === 'CO2' ? [140, 450, 760] : [110, 330, 550], fy = 110, o = { lengths: p.lengths !== false && !!m.lengths, dots: p.style === 'dots', charges: p.charges };
            if (show !== 'hybrid') {
                m.forms.forEach((form, k) => {
                    const sel = p.selected === k;
                    s += `<g data-figpart="${id}:form-${k + 1}" data-act="form:${k}" tabindex="0" role="button" aria-label="form ${k + 1}" style="cursor:pointer"><rect x="${fx[k] - (key === 'CO2' ? 140 : 100)}" y="${fy - 85}" width="${key === 'CO2' ? 280 : 200}" height="170" style="fill:transparent${sel ? `;stroke:${C.val};stroke-width:3` : ''}" rx="10"/>`
                        + lewisSvg(m, form, fx[k], fy, Object.assign({}, o, { flip: k === 1 })) + tx(fx[k], fy + 110, ['I', 'II', 'III'][k], { size: 20, anchor: 'middle' }) + '</g>';
                    if (k < n - 1) s += dblArrow(fx[k] + (n === 2 ? 90 : key === 'CO2' ? 116 : 60), fy, fx[k + 1] - (n === 2 ? 90 : key === 'CO2' ? 116 : 60), fy, BK.ink, 2);
                });
            }
            if (show !== 'forms') {
                const hy = show === 'both' ? 360 : 110;
                if (show === 'both' && n === 2) s += `<path d="M${fx[0] + 50},${fy + 128} l18,${hy - fy - 190} M${fx[0] + 58},${fy + 128} l18,${hy - fy - 190} M${fx[0] + 66},${fy + 128} l18,${hy - fy - 190}" style="stroke:${BK.ink}" stroke-width="2"/>`
                    + `<path d="M${fx[1] - 50},${fy + 128} l-18,${hy - fy - 190} M${fx[1] - 58},${fy + 128} l-18,${hy - fy - 190} M${fx[1] - 66},${fy + 128} l-18,${hy - fy - 190}" style="stroke:${BK.ink}" stroke-width="2"/>`;
                s += `<g data-figpart="${id}:hybrid">${lewisSvg(m, null, W / 2, hy, o)}${tx(W / 2, hy + 80, show === 'both' ? 'III (resonance hybrid)' : 'resonance hybrid', { size: 18, anchor: 'middle' })}</g>`;
            }
            return svgWrap(id, W, H, s, label || `Resonance in ${m.name}`);
        }
    });

    /* ---------------------------------------------------------------- tool: vsepr (Figs 4.6, 4.17, 4.18) */
    // central atom, its valence electrons and monovalent ligands: lone pairs = (valence − ligands) / 2 (NCERT §4.4.3)
    const VS_MOL = {
        BeCl2: ['Be', 2, 'Cl', 2], BF3: ['B', 3, 'F', 3], CH4: ['C', 4, 'H', 4], PCl5: ['P', 5, 'Cl', 5], SF6: ['S', 6, 'F', 6],
        NH3: ['N', 5, 'H', 3], H2O: ['O', 6, 'H', 2], SF4: ['S', 6, 'F', 4], ClF3: ['Cl', 7, 'F', 3], XeF2: ['Xe', 8, 'F', 2], XeF4: ['Xe', 8, 'F', 4], BrF5: ['Br', 7, 'F', 5]
    };
    // measured bond angles where NCERT gives them (the lone pairs squeeze the bonds together)
    const VS_ANGLE = { NH3: 107, H2O: 104.5 };
    const VS_SHAPE = { '2,0': 'linear', '3,0': 'trigonal planar', '4,0': 'tetrahedral', '5,0': 'trigonal bipyramidal', '6,0': 'octahedral',
        '3,1': 'trigonal pyramidal', '2,2': 'bent (angular)', '4,1': 'see-saw', '3,2': 'T-shape', '2,3': 'linear', '5,1': 'square pyramidal', '4,2': 'square planar' };
    const VS_GEOM = { 2: 'linear', 3: 'trigonal planar', 4: 'tetrahedral', 5: 'trigonal bipyramidal', 6: 'octahedral' };
    function domainDirs(n) {                       // unit vectors, z up
        const r3 = Math.sqrt(3);
        if (n === 2) return [[1, 0, 0], [-1, 0, 0]];
        if (n === 3) return [[1, 0, 0], [-0.5, r3 / 2, 0], [-0.5, -r3 / 2, 0]];
        if (n === 4) { const t = [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]].map(v => v.map(c => c / r3)); return [[0, 0, 1]].concat(t.map(v => rotTo(v, t[0]))).slice(1); }
        if (n === 5) return [[0, 0, 1], [0, 0, -1], [1, 0, 0], [-0.5, r3 / 2, 0], [-0.5, -r3 / 2, 0]];
        return [[0, 0, 1], [0, 0, -1], [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]];
    }
    // turn a tetrahedron so its first vertex points straight up (CH₄ drawn as in the book)
    function rotTo(v, top) {
        const a = top, b = [0, 0, 1], c = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], sn = Math.hypot(...c), cs = a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
        if (sn < 1e-9) return v;
        const k = c.map(x => x / sn), dot = k[0] * v[0] + k[1] * v[1] + k[2] * v[2], cr = [k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0]];
        return v.map((x, i) => x * cs + cr[i] * sn + k[i] * dot * (1 - cs));
    }
    function vseprFacts(p) {
        const key = p.molecule || 'CH4', [cen, val, lig, n] = VS_MOL[key], lp = (val - n) / 2, dom = n + lp;
        let dirs = domainDirs(dom), lpIdx;
        // where the lone pairs go: equatorial for five pairs, opposite each other for six, any for fewer
        if (dom === 5) lpIdx = [2, 3, 4].slice(0, lp).concat(lp > 3 ? [0] : []);
        else if (dom === 6) lpIdx = lp === 1 ? [0] : lp === 2 ? [0, 1] : [];
        else lpIdx = dirs.map((_, i) => i).slice(0, lp);
        let bonds = dirs.filter((_, i) => !lpIdx.includes(i)), lps = dirs.filter((_, i) => lpIdx.includes(i));
        // NH₃ and H₂O: close the bonds to the measured angle, keeping their symmetry about the lone pairs
        if (VS_ANGLE[key]) {
            const axis = lps.reduce((a, v) => a.map((x, i) => x - v[i]), [0, 0, 0]), m = Math.hypot(...axis), ax = axis.map(x => x / m);
            const target = VS_ANGLE[key] * Math.PI / 180, cur = Math.acos(bonds[0].reduce((a, x, i) => a + x * bonds[1][i], 0));
            let lo = 0, hi = 1;
            const squeeze = t => bonds.map(v => { const w = v.map((x, i) => x + ax[i] * t), L = Math.hypot(...w); return w.map(x => x / L); });
            for (let it = 0; it < 50; it++) { const mid = (lo + hi) / 2, b = squeeze(mid), ang = Math.acos(b[0].reduce((a, x, i) => a + x * b[1][i], 0)); if ((ang > target) === (cur > target)) lo = mid; else hi = mid; }
            bonds = squeeze((lo + hi) / 2);
        }
        const angles = [];
        for (let i = 0; i < bonds.length; i++) for (let j = i + 1; j < bonds.length; j++) angles.push(+(Math.acos(Math.max(-1, Math.min(1, bonds[i].reduce((a, x, k) => a + x * bonds[j][k], 0)))) * 180 / Math.PI).toFixed(1));
        return { molecule: key, central: cen, ligand: lig, bond_pairs: n, lone_pairs: lp, electron_pairs: dom, electron_geometry: VS_GEOM[dom], shape: VS_SHAPE[`${n},${lp}`],
                 angles: [...new Set(angles)].sort((a, b) => a - b), bonds, lps };
    }
    // Play: the electron pairs start crowded on one side of the central atom and push one another apart until
    // they are as far apart as they can be (VSEPR, NCERT §4.4.3). u = 0 crowded … 1 settled.
    const VS_PLAY = 5, VS_REST = 0.9, VS_CHIPS = [['BeCl2', 'BF3', 'CH4', 'PCl5'], ['SF6', 'NH3', 'H2O']];
    const vsSpread = p => (p.at > 0 && p.at < VS_PLAY ? ease(p.at / (VS_PLAY - VS_REST)) : 1);
    function vsNow(f, u) {
        const w = [0.12, -0.3, 0.95], K = 2.4 * (1 - u);
        const go = v => { const q = v.map((x, i) => x + w[i] * K), L = Math.hypot(...q) || 1; return q.map(x => x / L); };
        return { bonds: f.bonds.map(go), lps: f.lps.map(go) };
    }
    const vsAngle = (a, b) => Math.acos(Math.max(-1, Math.min(1, a.reduce((s2, x, k) => s2 + x * b[k], 0)))) * 180 / Math.PI;
    function vsMinAngle(dirs) { let m = 180; dirs.forEach((a, i) => dirs.slice(i + 1).forEach(b => { m = Math.min(m, vsAngle(a, b)); })); return m; }
    F.register('vsepr', {
        title: 'VSEPR shapes: electron pairs push apart until they are as far apart as possible',
        use_when: 'NCERT Figs 4.6, 4.17, 4.18 and Tables 4.6–4.8: BeCl₂ linear, BF₃ trigonal planar, CH₄ tetrahedral, PCl₅ '
            + 'trigonal bipyramidal, SF₆ octahedral, and lone-pair shapes (NH₃, H₂O, SF₄, ClF₃, XeF₂, XeF₄, BrF₅). Lone pairs are '
            + 'counted from the valence electrons. Play: the pairs start crowded together and repel one another until they '
            + 'settle at the shape; angles from the geometry (NH₃ 107°, H₂O 104.5° measured).',
        subjects: ['Chemistry'],
        params: {
            molecule: { type: 'string', enum: Object.keys(VS_MOL), desc: 'which molecule (default CH4)' },
            view: { type: 'string', enum: ['ball_stick', 'polyhedron'], desc: 'ball and stick (Fig 4.6) or the polyhedron with symbols (Figs 4.17, 4.18)' },
            turn: { type: 'number', min: 0, max: 360, desc: 'rotation about the vertical axis, degrees' },
            tilt: { type: 'number', min: -40, max: 60, desc: 'tilt towards the viewer, degrees' },
            angles: { type: 'boolean', desc: 'false hides the bond-angle marks' },
            lone_pairs: { type: 'boolean', desc: 'false hides the lone pairs' },
            chips: { type: 'boolean', desc: 'tap chips to choose BeCl₂, BF₃, CH₄, PCl₅, SF₆, NH₃, H₂O' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${VS_PLAY}): the pairs push apart from a crowd; 0 or absent draws the settled shape` }
        },
        parts: 'central, ligand-1 … ligand-n, lone_pair-1 …, angle, push',
        example: { molecule: 'CH4' },
        validate(p) { return checkParams(this.params, p); },
        controls: [{ param: 'turn', label: 'turn', min: 0, max: 360, step: 5, unit: '°' }],
        animate: { param: 'at', end: p => (p.at != null ? VS_PLAY : 0), label: 't' },
        tappable: p => !!p.chips,
        act(p, a) { const [k, v] = a.split(':'); return k === 'mol' && VS_MOL[v] ? Object.assign({}, p, { molecule: v }) : null; },
        compute(p) { const f = vseprFacts(p); delete f.bonds; delete f.lps; return f; },
        readout(p) {
            const f = vseprFacts(p), u = vsSpread(p), rows = [['electron pairs', `${f.bond_pairs} bond + ${f.lone_pairs} lone = ${f.electron_pairs}: ${f.electron_geometry}`]];
            if (u < 1) { const n = vsNow(f, u); rows.push(['right now', `pairs ${Math.round(vsMinAngle(n.bonds.concat(n.lps)))}° apart and still pushing`, 'bad']); }
            rows.push(['shape', f.shape, 'good'], ['bond angles', f.angles.map(a => `${a}°`).join(', ')]);
            if (f.lone_pairs && VS_ANGLE[f.molecule]) rows.push(['why less than 109.5°', `the lone pair${f.lone_pairs > 1 ? 's push' : ' pushes'} harder than a bond pair (lp–bp > bp–bp)`, 'note']);
            return rows;
        },
        render(p, id, label) {
            const f = vseprFacts(p), poly = p.view === 'polyhedron', u = vsSpread(p), now = vsNow(f, u);
            const top = p.chips ? 84 : 0, gap = p.at != null ? 30 : 0, W = 360, H = (poly ? 380 : 340) + top + gap, R = poly ? 118 : 105;
            const V3 = labView(p.turn != null ? p.turn : poly ? 20 : 25, p.tilt != null ? p.tilt : 12, R, W / 2, top + gap + (poly ? 380 : 340) / 2 - (poly ? 6 : -6) + (1 - u) * 70);
            const cen = V3.scr([0, 0, 0]), items = [];
            let s0 = '';
            const P = F.paint;
            let defs = P.ballDef(`${id}-cen`, '#3B8EC4') + P.ballDef(`${id}-lig`, f.ligand === 'H' ? '#E6E6E6' : '#F08A6C');
            now.bonds.forEach((v, i) => {
                const q = V3.scr(v);
                if (poly) items.push({ z: q[2], svg: `<g data-figpart="${id}:ligand-${i + 1}">${tx(q[0] + (q[0] - cen[0]) * 0.12, q[1] + (q[1] - cen[1]) * 0.12 + 8, f.ligand, { size: 22, anchor: 'middle', color: BK.ink })}</g>` });
                else {
                    items.push({ z: (q[2] + cen[2]) / 2 + 1e-3, svg: line(cen[0], cen[1], q[0], q[1], '#5D6475', 5) });
                    items.push({ z: q[2], svg: `<g data-figpart="${id}:ligand-${i + 1}">${P.ball(`${id}-lig`, q[0], q[1], f.ligand === 'H' ? 15 : 17)}</g>` });
                }
            });
            if (poly && u === 1) {         // the polyhedron: edges between neighbouring ligands (the shortest separations)
                const B = now.bonds, d = (a, b) => Math.hypot(...a.map((x, i) => x - b[i]));
                const min = Math.min(...B.flatMap((a, i) => B.slice(i + 1).map(b => d(a, b))));
                let e = '';
                B.forEach((a, i) => B.slice(i + 1).forEach(b => { if (d(a, b) < min * 1.25) { const qa = V3.scr(a), qb = V3.scr(b); e += line(qa[0], qa[1], qb[0], qb[1], '#2A3A8C', 1.6); } }));
                B.forEach(a => { const q = V3.scr(a); e += line(cen[0], cen[1], q[0], q[1], '#2A3A8C', 1.2); });
                s0 = `<g data-figpart="${id}:edges">${e}</g>`;
            } else if (poly) now.bonds.forEach(a => { const q = V3.scr(a); s0 += line(cen[0], cen[1], q[0], q[1], '#2A3A8C', 1.2); });
            if (p.lone_pairs !== false) now.lps.forEach((v, i) => {
                const q = V3.scr(v.map(x => x * 0.8)), a = Math.atan2(q[1] - cen[1], q[0] - cen[0]), L = Math.hypot(q[0] - cen[0], q[1] - cen[1]) + 12;
                items.push({ z: q[2], svg: `<g data-figpart="${id}:lone_pair-${i + 1}">${lobe(cen[0], cen[1], a, Math.max(30, L), 17, 'rgba(143,203,238,.55)', '#3E8DC4')}${circle(cen[0] + Math.cos(a) * L * 0.62 - Math.sin(a) * 4, cen[1] + Math.sin(a) * L * 0.62 + Math.cos(a) * 4, 2.6, BK.ink)}${circle(cen[0] + Math.cos(a) * L * 0.62 + Math.sin(a) * 4, cen[1] + Math.sin(a) * L * 0.62 - Math.cos(a) * 4, 2.6, BK.ink)}</g>` });
            });
            items.push({ z: cen[2], svg: `<g data-figpart="${id}:central">${poly ? tx(cen[0], cen[1] + 8, f.central, { size: 24, anchor: 'middle', weight: 700, color: BK.ink }) : P.ball(`${id}-cen`, cen[0], cen[1], 21)}</g>` });
            let s = `<defs>${defs}</defs>` + s0;
            items.sort((a, b) => b.z - a.z).forEach(it => { s += it.svg; });
            // while the pairs are crowded: red arrows push each pair away from its nearest neighbour
            if (u < 1) {
                const all = now.bonds.concat(now.lps), k = 1 - u;
                let g = '';
                all.forEach((a, i) => {
                    let j = -1, best = 1e9;
                    all.forEach((b, jj) => { if (jj !== i) { const d = vsAngle(a, b); if (d < best) { best = d; j = jj; } } });
                    const qa = V3.scr(a.map(x => x * (i < now.bonds.length ? 1.22 : 1.02))), qb = V3.scr(all[j]);
                    const dx = qa[0] - qb[0], dy = qa[1] - qb[1], m = Math.hypot(dx, dy) || 1, L = 14 + 30 * k;
                    if (m > 2) g += arrowTo(qa[0], qa[1], qa[0] + dx / m * L, qa[1] + dy / m * L, C.plus, 2.6, 10);
                });
                s += `<g data-figpart="${id}:push">${g}</g>` + tx(W / 2, top + 24, 'electron pairs repel: they push apart', { size: 17, anchor: 'middle', weight: 700, color: C.plus });
            }
            // one angle mark between two bonds that are not opposite (the book's labels)
            if (p.angles !== false && !poly && now.bonds.length >= 2 && u > 0.45) {
                const idx = now.bonds.length === 5 ? [[2, 3], [0, 2]] : now.bonds.length === 6 ? [[0, 2]] : [[0, 1]];
                let a = '';
                idx.forEach(([i, j]) => {
                    const qa = V3.scr(now.bonds[i].map(x => x * 0.5)), qb = V3.scr(now.bonds[j].map(x => x * 0.5));
                    const ang = vsAngle(now.bonds[i], now.bonds[j]);
                    const mx = (qa[0] + qb[0]) / 2, my = (qa[1] + qb[1]) / 2, out = Math.abs(ang - 180) < 1 ? [0, -26] : [(mx - cen[0]) * 0.9, (my - cen[1]) * 0.9];
                    a += `<path d="M${num(qa[0], 1)},${num(qa[1], 1)} Q${num(mx + out[0] * 0.5, 1)},${num(my + out[1] * 0.5, 1)} ${num(qb[0], 1)},${num(qb[1], 1)}" style="fill:none;stroke:${BK.ink}" stroke-width="1.2"/>`
                        + tx(mx + out[0] * 1.25 + (out[0] >= 0 ? 6 : -6), my + out[1] * 1.25 + 6, `${u < 1 ? Math.round(ang) : +ang.toFixed(1)}°`, { size: 20, anchor: out[0] >= 0 ? 'start' : 'end', color: u < 1 ? C.plus : C.val, weight: 700 });
                });
                s += `<g data-figpart="${id}:angle">${a}</g>`;
            }
            if (p.chips) VS_CHIPS.forEach((row, r) => { s += chipRow(r ? 52 : 18, 8 + r * 36, row.map(k => [`mol:${k}`, subs(k), k === f.molecule])); });
            s += tx(W / 2, H - 6, u < 1 ? `${subs(f.molecule)}: ${f.electron_pairs} pairs settling …` : `${subs(f.molecule)}: ${f.shape}`, { size: 18, anchor: 'middle', color: u < 1 ? C.plus : C.pencil });
            return svgWrap(id, W, H, s, label || `${f.molecule}: ${f.shape}`);
        }
    });

    /* ---------------------------------------------------------------- tool: h2_bond (Figs 4.7, 4.8) */
    // the H₂ curve: a Morse function through the measured minimum, 74 pm and −435.8 kJ mol⁻¹ (NCERT §4.5.1);
    // a = 0.0194 pm⁻¹ is the Morse width that fits H₂'s vibration (4401 cm⁻¹)
    const H2 = { re: 74, De: 435.8, a: 0.0194 };
    const h2E = r => H2.De * (Math.pow(1 - Math.exp(-H2.a * (r - H2.re)), 2) - 1);
    // the two parts of the Morse curve: attraction (−2De e^(−ax)) and repulsion (De e^(−2ax)); their slopes are the
    // forces on atom B, equal at the bond length. Play: B comes in from far away, gets too close, is pushed back to 74 pm.
    const h2Att = r => 2 * H2.a * H2.De * Math.exp(-H2.a * (r - H2.re)), h2Rep = r => 2 * H2.a * H2.De * Math.exp(-2 * H2.a * (r - H2.re));
    const H2_PLAY = 7;
    function h2R(p) {
        if (p.at > 0 && p.at < H2_PLAY) { const t = p.at; return t < 4.2 ? lerp(320, 56, ease(t / 4.2)) : lerp(56, 74, ease((t - 4.2) / 1.8)); }
        return p.r_pm != null ? p.r_pm : 74;
    }
    function h2Facts(p) {
        const r = Math.round(h2R(p) * 10) / 10, E = h2E(r), att = h2Att(r), rep = h2Rep(r);
        const net = att / h2Att(H2.re) < 0.08 ? 'far apart: almost no force yet' : Math.abs(r - H2.re) < 2 ? 'balanced: the bond length' : att > rep ? 'attraction wins: the atoms pull together' : 'repulsion wins: the atoms push apart';
        return { r_pm: r, energy_kJ: +E.toFixed(1), attraction: +(att / h2Att(H2.re)).toFixed(3), repulsion: +(rep / h2Att(H2.re)).toFixed(3), net,
                 bond_length_pm: H2.re, bond_enthalpy_kJ: H2.De };
    }
    F.register('h2_bond', {
        title: 'Forming H₂: attraction and repulsion, and the potential energy curve',
        use_when: 'NCERT §4.5.1, Figs 4.7 and 4.8: as two H atoms approach, new attractions (each nucleus pulls the other '
            + 'electron) and repulsions (nucleus–nucleus, electron–electron) appear; the energy falls to −435.8 kJ mol⁻¹ at '
            + '74 pm. With a distance the atoms are drawn above the curve at that distance, with the force arrows on atom B; '
            + 'Play brings B in from far away, too close, and back to the bond length.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['forces', 'energy', 'both'], desc: 'Fig 4.7, Fig 4.8, or both (default energy); with r_pm every view shows the moving atoms over the curve' },
            r_pm: { type: 'number', min: 40, max: 400, desc: 'distance between the nuclei, pm (marked on the curve)' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${H2_PLAY}); 0 or absent: the distance r_pm` }
        },
        parts: 'nucleus_a, nucleus_b, electron_a, electron_b, attraction, repulsion, curve, minimum, point, net',
        example: { view: 'energy' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return p.r_pm != null ? [{ param: 'r_pm', label: 'distance', min: 40, max: 400, step: 2, unit: 'pm' }] : []; },
        animate: { param: 'at', end: p => (p.at != null && p.r_pm != null ? H2_PLAY : 0), label: 't' },
        compute: h2Facts,
        readout(p) {
            if (p.r_pm == null) return [];
            const f = h2Facts(p);
            return [['distance', `${Math.round(f.r_pm)} pm`], ['energy', `${minus(String(Math.round(f.energy_kJ)))} kJ mol⁻¹`],
                    ['pull vs push on B', `attraction ${num(f.attraction, 2)}, repulsion ${num(f.repulsion, 2)} (1 = each at 74 pm)`],
                    ['net force', f.net, Math.abs(f.r_pm - 74) < 2 ? 'good' : f.attraction < f.repulsion ? 'bad' : null]];
        },
        render(p, id, label) {
            const view = p.view || 'energy', f = h2Facts(p), live = p.r_pm != null;
            const forces = (ox, oy, w) => {
                const d = Math.min(1, Math.max(0.35, (f.r_pm - 40) / 260)), half = w * 0.18 + d * w * 0.22;
                const A = [ox + w / 2 - half, oy], B = [ox + w / 2 + half, oy], eA = [A[0] + 30, oy - 120 * d - 20], eB = [B[0] - 30, oy + 120 * d + 20];
                let s = '';
                const nuc = (q, l, k) => `<g data-figpart="${id}:nucleus_${k}">${circle(q[0], q[1], 13, '#FFFFFF', BK.ink, 1.6)}${tx(q[0], q[1] + 6, '+', { size: 18, anchor: 'middle', weight: 700 })}${txs(q[0] - 6, q[1] + 38, l[0], l.slice(2), { size: 19, anchor: 'middle' })}</g>`;
                const ele = (q, l, k) => `<g data-figpart="${id}:electron_${k}">${circle(q[0], q[1], 12, '#FFFFFF', BK.ink, 1.6)}${tx(q[0], q[1] + 6, '−', { size: 18, anchor: 'middle', weight: 700 })}${txs(q[0] + 17, q[1] + 6, l[0], l.slice(2), { size: 18 })}</g>`;
                s += `<g data-figpart="${id}:attraction">${line(A[0], A[1], eA[0], eA[1], BK.ink, 1.4, '6 5')}${line(B[0], B[1], eB[0], eB[1], BK.ink, 1.4, '6 5')}${line(A[0], A[1], eB[0], eB[1], C.plus, 2)}${line(B[0], B[1], eA[0], eA[1], C.plus, 2)}</g>`;
                s += `<g data-figpart="${id}:repulsion">${line(A[0], A[1], B[0], B[1], C.minusC, 2)}${arrowTo(A[0] - 14, A[1], A[0] - 46, A[1], C.minusC, 2)}${arrowTo(B[0] + 14, B[1], B[0] + 46, B[1], C.minusC, 2)}`
                    + `${line(eA[0], eA[1], eB[0], eB[1], C.minusC, 2)}${arrowTo(eA[0] - 6, eA[1] - 10, eA[0] - 18, eA[1] - 36, C.minusC, 2)}${arrowTo(eB[0] + 6, eB[1] + 10, eB[0] + 18, eB[1] + 36, C.minusC, 2)}</g>`;
                s += nuc(A, 'H_A', 'a') + nuc(B, 'H_B', 'b') + ele(eA, 'e_A', 'a') + ele(eB, 'e_B', 'b');
                s += tx(ox + 10, oy - 150, 'Attractive forces', { size: 17, color: C.plus, weight: 700 }) + tx(ox + 10, oy + 175, 'Repulsive forces', { size: 17, color: C.minusC, weight: 700 });
                s += line(ox + w - 170, oy - 160, ox + w - 130, oy - 160, BK.ink, 1.4, '6 5') + tx(ox + w - 122, oy - 155, 'old forces', { size: 15 }) + line(ox + w - 170, oy - 136, ox + w - 130, oy - 136, BK.ink, 2) + tx(ox + w - 122, oy - 131, 'new forces', { size: 15 });
                return s;
            };
            const X = (ox, w) => r => ox + 70 + r / 400 * (w - 90);
            // the moving atoms: A sits at r = 0, B at r, so B stands right above its point on the curve
            const atoms = (ox, oy, w, h) => {
                const x = X(ox, w), ya = oy + 80, A = [x(0), ya], B = [x(f.r_pm), ya], eA = [A[0] + 22, ya - 26], eB = [B[0] - 22, ya + 26];
                const att = f.attraction, rep = f.repulsion, vis = clamp(att * 1.6, 0, 1);
                const len = v => clamp(46 * Math.sqrt(v), 0, 130);
                let s = `<rect x="${ox}" y="${oy}" width="${w}" height="${h}" style="fill:#EEF6FB"/>`;
                s += `<ellipse cx="${num(A[0], 1)}" cy="${ya}" rx="56" ry="42" style="fill:rgba(91,183,232,.35);stroke:#2C6FA8" stroke-width="1"/>`
                    + `<ellipse cx="${num(B[0], 1)}" cy="${ya}" rx="56" ry="42" style="fill:rgba(124,198,238,.35);stroke:#2C6FA8" stroke-width="1"/>`;
                // the new forces, as in Fig 4.7: nucleus–other electron (attraction), nucleus–nucleus and electron–electron (repulsion)
                s += `<g data-figpart="${id}:attraction" opacity="${num(0.15 + 0.85 * vis, 2)}">${line(A[0], A[1], eB[0], eB[1], C.green, 1.6, '5 4')}${line(B[0], B[1], eA[0], eA[1], C.green, 1.6, '5 4')}</g>`;
                s += `<g data-figpart="${id}:repulsion" opacity="${num(0.15 + 0.85 * clamp(rep * 1.6, 0, 1), 2)}">${line(eA[0], eA[1], eB[0], eB[1], C.plus, 1.6, '5 4')}</g>`;
                const nuc = (q, k) => `<g data-figpart="${id}:nucleus_${k}">${circle(q[0], q[1], 10, '#FFFFFF', BK.ink, 1.4)}${tx(q[0], q[1] + 5, '+', { size: 15, anchor: 'middle', weight: 700 })}</g>`;
                const ele = (q, k) => `<g data-figpart="${id}:electron_${k}">${circle(q[0], q[1], 8, '#FFFFFF', BK.ink, 1.2)}${tx(q[0], q[1] + 5, '−', { size: 14, anchor: 'middle', weight: 700 })}</g>`;
                s += nuc(A, 'a') + nuc(B, 'b') + ele(eA, 'a') + ele(eB, 'b') + txs(A[0], ya + 62, 'H', 'A', { size: 17, anchor: 'middle', weight: 700 }) + txs(B[0], ya + 62, 'H', 'B', { size: 17, anchor: 'middle', weight: 700 });
                // forces on B: the pull towards A (green) and the push away from A (red), arrow length grows with the force
                const La = len(att), Lr = len(rep);
                if (La > 4) s += arrowTo(B[0] - 11, ya, B[0] - 11 - La, ya, C.green, 4, 13);
                if (Lr > 4) s += arrowTo(B[0] + 11, ya, B[0] + 11 + Lr, ya, C.plus, 4, 13);
                const tone = Math.abs(f.r_pm - 74) < 2 ? C.green : att < 0.08 ? C.pencil : att > rep ? C.green : C.plus;
                s += `<g data-figpart="${id}:net">${tx(ox + 12, oy + h - 10, f.net, { size: 16, weight: 700, color: tone })}</g>`;
                s += tx(ox + w - 12, oy + h - 10, 'on B: green pull, red push', { size: 14, anchor: 'end', color: C.pencil });
                return s;
            };
            const energy = (ox, oy, w, h, top) => {
                const r0 = 0, r1 = 400, x = X(ox, w), y0 = oy + 70, Y = E => y0 + (-E / 500) * (h - 110);
                let s = `<rect x="${ox}" y="${oy}" width="${w}" height="${h}" style="fill:${BK.pale}"/>`;
                s += line(x(0), Y(-520), x(0), oy + 20, BK.ink, 1.6) + arrowTo(x(0), y0, x(r1) + 10, y0, BK.ink, 1.6);
                s += `<text transform="translate(${ox + 30} ${num(Y(-250), 1)}) rotate(-90)" font-size="16" text-anchor="middle" style="fill:${BK.ink}">Energy / kJ mol⁻¹</text>`;
                s += tx(x(0) - 6, y0 + 5, '0', { size: 15, anchor: 'end' }) + tx(x(0) - 6, Y(-435.8) + 5, '−435.8', { size: 15, anchor: 'end' });
                s += tx(x(r1) - 4, y0 - 10, 'Internuclear distance (pm) →', { size: 16, anchor: 'end' });
                const pts = []; for (let r = 46; r <= r1; r += 2) { const E = h2E(r); if (E < 120) pts.push(`${num(x(r), 1)},${num(Y(E), 1)}`); }
                s += `<g data-figpart="${id}:curve"><polyline points="${pts.join(' ')}" style="fill:none;stroke:${C.plus}" stroke-width="2.4"/></g>`;
                s += `<g data-figpart="${id}:minimum">${line(x(74), Y(-435.8), x(74), oy + 26, BK.ink, 1, '4 4')}${tx(x(74) + 6, Y(-435.8) + 22, 'bond length 74 pm', { size: 15 })}${arrowTo(x(130), Y(-380), x(78), Y(-430), BK.ink, 1.2)}${tx(x(132), Y(-375), 'bond energy', { size: 15 })}</g>`;
                if (!live) [74, 160, 300].forEach(r => { const d = (r / 400) * 46; s += circle(x(r) - d / 2, oy + 30, 11, '#5BB7E8', '#2C6FA8', 1) + circle(x(r) + d / 2, oy + 30, 11, '#7CC6EE', '#2C6FA8', 1); });
                else {
                    const py = Y(Math.min(100, f.energy_kJ));
                    s += line(x(f.r_pm), top, x(f.r_pm), py, C.val, 1.4, '5 4');
                    s += `<g data-figpart="${id}:point">${circle(x(f.r_pm), py, 8, C.val)}${tx(ox + w - 16, oy + h - 20, `r = ${Math.round(f.r_pm)} pm: E = ${minus(String(Math.round(f.energy_kJ)))} kJ mol⁻¹`, { size: 17, anchor: 'end', color: C.val, weight: 700 })}</g>`;
                }
                return s;
            };
            let s = '', W = 620, H = 440;
            if (live) { H = 620; s = atoms(0, 0, W, 190) + energy(0, 190, W, 430, 80); }
            else if (view === 'forces') s = `<rect width="${W}" height="${H}" style="fill:${BK.pale}"/>` + forces(10, 220, 600);
            else if (view === 'energy') s = energy(0, 0, W, H);
            else { H = 820; s = `<rect width="${W}" height="400" style="fill:${BK.pale}"/>` + forces(10, 205, 600) + energy(0, 400, W, 420); }
            return svgWrap(id, W, H, s, label || (view === 'forces' ? 'Forces of attraction and repulsion during the formation of H₂' : 'The potential energy curve for the formation of H₂'));
        }
    });

    /* ---------------------------------------------------------------- tool: orbital_overlap (Fig 4.9) */
    // one pair of orbitals on the z axis (left atom at x1, right at x2); phases: +1 / −1 for each lobe set
    const OV_PAIRS = {
        s_s: 's and s', s_pz: 's and pz (end on)', pz_pz: 'pz and pz (end on)', py_py: 'py and py (side by side)', s_py: 's and py', pz_py: 'pz and py'
    };
    function overlapSign(kind, flip, angle) {
        if (kind === 's_py' || kind === 'pz_py') return 0;                    // + and − halves cancel: zero overlap
        const c = kind === 'pz_pz' || kind === 's_pz' ? Math.cos((angle || 0) * Math.PI / 180) : 1;
        const v = (flip ? -1 : 1) * c;
        return Math.abs(v) < 0.05 ? 0 : v;
    }
    function drawP(x, y, a, L, wd, plusFirst = true) {          // a p orbital: + lobe along a, − lobe opposite
        return lobe(x, y, a, L, wd, plusFirst ? BK.blue : BK.grey) + lobe(x, y, a + Math.PI, L, wd, plusFirst ? BK.grey : BK.blue)
            + sign(x + Math.cos(a) * L * 0.6, y + Math.sin(a) * L * 0.6, plusFirst) + sign(x - Math.cos(a) * L * 0.6, y - Math.sin(a) * L * 0.6, !plusFirst);
    }
    function overlapPanel(id, k, kind, flip, angle, ox, oy, w) {
        const y = oy, xa = ox + w * 0.36, xb = ox + w * 0.64, L = 52, wd = 20;
        let s = arrowTo(ox + 6, y, ox + w - 6, y, '#6B6F7A', 1.2, 8) + tx(ox + w - 4, y - 8, 'z', { size: 15, anchor: 'end', color: C.pencil });
        const sA = kind.startsWith('s'), plus = !flip;
        if (sA) s += circle(xa + (kind === 's_s' ? 6 : 10), y, 30, BK.blue, '#3A4256', 1.1) + sign(xa + (kind === 's_s' ? -2 : 4), y, true);
        else s += drawP(xa, y, 0, L, wd, true);                                       // left: pz with + towards the right
        const ang = (angle || 0) * Math.PI / 180;
        if (kind === 's_s') s += circle(xb - 6, y, 30, plus ? BK.blue : BK.grey, '#3A4256', 1.1) + sign(xb + 2, y, plus);
        else if (kind === 's_pz' || kind === 'pz_pz') s += drawP(xb, y, Math.PI + ang, L, wd, plus);
        else if (kind === 'py_py') s = arrowTo(ox + 6, y + 60, ox + w - 6, y + 60, '#6B6F7A', 1.2, 8) + drawP(xa, y, -Math.PI / 2, L, wd, true) + drawP(xb, y, -Math.PI / 2, L, wd, plus);
        else s += drawP(xb - 10, y, -Math.PI / 2, L, wd, true);                     // s_py / pz_py: perpendicular, + above, − below
        const S = overlapSign(kind, flip, angle);
        const tag = S > 0 ? 'positive overlap' : S < 0 ? 'negative overlap' : 'zero overlap';
        return `<g data-figpart="${id}:pair-${k}">${s}${tx(ox + w / 2, oy + 92, `${OV_PAIRS[kind]}`, { size: 15, anchor: 'middle', color: BK.ink })}${tx(ox + w / 2, oy + 112, tag, { size: 15, anchor: 'middle', weight: 700, color: S > 0 ? C.green : S < 0 ? C.plus : C.pencil })}</g>`;
    }
    const OV_BOOK = [['Positive overlap (same sign, same direction)', [['s_s', false], ['s_pz', false], ['pz_pz', false], ['py_py', false]]],
                     ['Negative overlap (opposite sign)', [['s_pz', true], ['pz_pz', true], ['py_py', true]]],
                     ['Zero overlap (different orientation)', [['s_py', false], ['pz_py', false]]]];
    F.register('orbital_overlap', {
        title: 'Overlap of atomic orbitals: positive, negative and zero',
        use_when: 'NCERT §4.5.3, Fig 4.9: a bond needs positive overlap, the same sign (phase) meeting in the same direction. '
            + 'Show the book\'s set, or one pair: flip one orbital\'s phase, or turn it until the overlap falls to zero.',
        subjects: ['Chemistry'],
        params: {
            pair: { type: 'string', enum: Object.keys(OV_PAIRS), desc: 'one pair only (default: the book\'s whole set)' },
            flip: { type: 'boolean', desc: 'one pair: reverse the right orbital\'s phase' },
            angle: { type: 'number', min: 0, max: 180, desc: 'one end-on pair: turn the right p orbital, degrees (overlap ∝ cos angle)' }
        },
        parts: 'pair-1 … (the book set), row-positive, row-negative, row-zero',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return p.pair && (p.pair === 'pz_pz' || p.pair === 's_pz') ? [{ param: 'angle', label: 'turn', min: 0, max: 180, step: 5, unit: '°' }] : []; },
        tappable: p => !!p.pair,
        act(p, a) { return a === 'flip' ? Object.assign({}, p, { flip: !p.flip }) : null; },
        compute(p) { if (!p.pair) return { panels: OV_BOOK.reduce((a, r) => a + r[1].length, 0) }; const S = overlapSign(p.pair, p.flip, p.angle); return { pair: p.pair, overlap: +S.toFixed(3), kind: S > 0 ? 'positive' : S < 0 ? 'negative' : 'zero' }; },
        readout(p) {
            if (!p.pair) return [];
            const S = overlapSign(p.pair, p.flip, p.angle);
            return [['overlap', `${S > 0 ? 'positive' : S < 0 ? 'negative' : 'zero'}${p.angle ? ` (∝ cos ${p.angle}° = ${num(Math.cos(p.angle * Math.PI / 180), 2)})` : ''}`, S > 0 ? 'good' : S < 0 ? 'bad' : null],
                    ['a bond?', S > 0 ? 'yes: the electron density builds up between the nuclei' : S < 0 ? 'no: opposite signs cancel between the nuclei' : 'no: the + and − parts cancel exactly']];
        },
        render(p, id, label) {
            if (p.pair) {
                const W = 420, H = 230;
                let s = overlapPanel(id, 1, p.pair, p.flip, p.angle, 20, 90, 380);
                s += `<g data-act="flip" tabindex="0" role="button" aria-label="flip the phase" style="cursor:pointer"><rect x="${W - 170}" y="8" width="160" height="30" rx="15" style="fill:${C.paper};stroke:${C.ink}" stroke-width="1.2"/>${tx(W - 90, 28, 'tap: flip the phase', { size: 15, anchor: 'middle' })}</g>`;
                return svgWrap(id, W, H, s, label || 'Overlap of two atomic orbitals');
            }
            const W = 900, cw = 220, H = 3 * 190 + 10;
            let s = '', k = 0;
            OV_BOOK.forEach(([title, list], r) => {
                const y0 = 10 + r * 190;
                s += `<g data-figpart="${id}:row-${['positive', 'negative', 'zero'][r]}">${tx(10, y0 + 22, title, { size: 17, weight: 700 })}</g>`;
                list.forEach(([kind, flip], c) => { k++; s += overlapPanel(id, k, kind, flip, 0, 10 + c * cw, y0 + 80, cw - 10); });
            });
            return svgWrap(id, W, H, s, label || 'Positive, negative and zero overlaps of s and p atomic orbitals');
        }
    });

    /* ---------------------------------------------------------------- tool: hybrid_orbitals (Figs 4.10–4.16) */
    const HY_MOL = {
        BeCl2: { centre: 'Be', type: 'sp', bonds: 2, lp: 0, ligand: 'Cl', angle: 180, config: [['2s', 2], ['2p', 0]], excited: [['2s', 1], ['2p', 1]] },
        BCl3: { centre: 'B', type: 'sp²', bonds: 3, lp: 0, ligand: 'Cl', angle: 120, config: [['2s', 2], ['2p', 1]], excited: [['2s', 1], ['2p', 2]] },
        CH4: { centre: 'C', type: 'sp³', bonds: 4, lp: 0, ligand: 'H', angle: 109.5, config: [['2s', 2], ['2p', 2]], excited: [['2s', 1], ['2p', 3]] },
        NH3: { centre: 'N', type: 'sp³', bonds: 3, lp: 1, ligand: 'H', angle: 107, config: [['2s', 2], ['2p', 3]], excited: null },
        H2O: { centre: 'O', type: 'sp³', bonds: 2, lp: 2, ligand: 'H', angle: 104.5, config: [['2s', 2], ['2p', 4]], excited: null },
        C2H4: { centre: 'C', type: 'sp²', bonds: 3, lp: 0, ligand: 'H', angle: 120, config: [['2s', 2], ['2p', 2]], excited: [['2s', 1], ['2p', 3]], pi: 1 },
        C2H2: { centre: 'C', type: 'sp', bonds: 2, lp: 0, ligand: 'H', angle: 180, config: [['2s', 2], ['2p', 2]], excited: [['2s', 1], ['2p', 3]], pi: 2 }
    };
    function hybFacts(p) {
        const key = p.molecule || 'CH4', m = HY_MOL[key], n = { sp: 2, 'sp²': 3, 'sp³': 4 }[m.type];
        const sChar = Math.round(100 / n * 10) / 10;
        return { molecule: key, centre: m.centre, hybridisation: m.type, hybrids: n, s_character_pct: sChar, p_character_pct: +(100 - sChar).toFixed(1),
                 sigma_bonds: key === 'C2H4' ? 5 : key === 'C2H2' ? 3 : m.bonds, pi_bonds: m.pi || 0, lone_pairs: m.lp, angle: m.angle };
    }
    // hybrid directions (z up, x right, y into the page) for each molecule's centre
    function hybDirs(key) {
        const m = HY_MOL[key], r3 = Math.sqrt(3);
        if (m.type === 'sp') return [[1, 0, 0], [-1, 0, 0]];
        if (m.type === 'sp²') return key === 'C2H4' ? [[1, 0, 0], [-0.5, r3 / 2, 0], [-0.5, -r3 / 2, 0]] : [[0, 0, 1], [r3 / 2, 0, -0.5], [-r3 / 2, 0, -0.5]];
        const t = vseprFacts({ molecule: key === 'CH4' ? 'CH4' : key });
        return t.lps.concat(t.bonds).length === 4 ? t.bonds.concat(t.lps) : t.bonds;
    }
    // orbital boxes: ground state, promoted, hybridised (why the centre makes this many equal bonds)
    function hybBoxes(id, key, ox, oy) {
        const m = HY_MOL[key], f = hybFacts({ molecule: key }), bw = 40, bh = 34;
        const box = (x, y, n, col) => `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" style="fill:${col};stroke:${BK.ink}" stroke-width="1.2"/>` + (n ? tx(x + bw / 2, y + 25, n === 2 ? '↑↓' : '↑', { size: 20, anchor: 'middle', weight: 700 }) : '');
        const row = (y, label, cells) => { let s = tx(ox, y + 24, label, { size: 17, color: C.pencil }), x = ox + 150; cells.forEach(([name, ns, col]) => { s += tx(x, y - 6, name, { size: 16, color: C.pencil }); ns.forEach(n => { s += box(x, y, n, col); x += bw; }); x += 14; }); return s; };
        const split = (cfg) => cfg.map(([k, c]) => { const n = k.endsWith('s') ? 1 : 3, out = Array(n).fill(0); for (let i = 0; i < c; i++) out[i < n ? i : i - n] += 1; return [k, out, k.endsWith('s') ? 'rgba(14,154,167,.18)' : 'rgba(230,159,0,.18)']; });
        let s = row(oy, 'ground state', split(m.config));
        if (m.excited) s += row(oy + 70, 'excited state', split(m.excited));
        const nh = f.hybrids, elect = m.config.reduce((a, b) => a + b[1], 0), hy = Array(nh).fill(0);
        const used = (m.pi || 0);
        for (let i = 0; i < elect - used; i++) hy[i % nh] += 1;
        const cells = [[`${m.type} hybrids`, hy, 'rgba(126,87,194,.18)']];
        if (m.pi) cells.push(['unhybridised 2p', Array(m.pi).fill(1), 'rgba(230,159,0,.18)']);
        s += row(oy + (m.excited ? 140 : 70), 'hybridised', cells);
        return `<g data-figpart="${id}:boxes">${s}</g>`;
    }
    function hybMolecule(id, key, W, H, turn, tilt) {
        const m = HY_MOL[key], R = key === 'BeCl2' ? 104 : 118, items = [];
        const two = key === 'C2H4' || key === 'C2H2', sep = two ? (key === 'C2H4' ? 1.0 : 0.9) : 0;
        const V3 = labView(turn, tilt, R, W / 2, H / 2 + 10);
        const centres = two ? [[-sep / 2, 0, 0], [sep / 2, 0, 0]] : [[0, 0, 0]];
        centres.forEach((c0, ci) => {
            const dirs0 = hybDirs(key).map(v => (two && ci === 1 ? [-v[0], v[1], v[2]] : v));
            dirs0.forEach((v, i) => {
                const isLp = !two && i >= m.bonds, toPartner = two && i === 0;
                const c = V3.scr(c0), tip = V3.scr(c0.map((x, k) => x + v[k] * (toPartner ? sep / 2 : 0.75))), a = Math.atan2(tip[1] - c[1], tip[0] - c[0]);
                const Lp = Math.max(18, Math.hypot(tip[0] - c[0], tip[1] - c[1]));
                let g = lobe(c[0], c[1], a, Lp, 19, isLp ? 'rgba(143,203,238,.75)' : BK.blue) + lobe(c[0], c[1], a + Math.PI, Lp * 0.28, 9, BK.grey);
                if (isLp) g += circle(c[0] + Math.cos(a) * Lp * 0.6 - Math.sin(a) * 4, c[1] + Math.sin(a) * Lp * 0.6 + Math.cos(a) * 4, 2.4, BK.ink) + circle(c[0] + Math.cos(a) * Lp * 0.6 + Math.sin(a) * 4, c[1] + Math.sin(a) * Lp * 0.6 - Math.cos(a) * 4, 2.4, BK.ink) + tx(tip[0] + Math.cos(a) * 12, tip[1] + Math.sin(a) * 12 + 5, 'lp', { size: 15, anchor: 'middle' });
                else if (!toPartner) {
                    const lg = V3.scr(c0.map((x, k) => x + v[k] * (m.ligand === 'Cl' ? 1.25 : 1.0)));
                    if (m.ligand === 'H') g += F.paint.ball(`${id}-h`, lg[0], lg[1], 15) + tx(lg[0] + Math.cos(a) * 24, lg[1] + Math.sin(a) * 24 + 5, 'H', { size: 16, anchor: 'middle' });
                    else g += lobe(lg[0], lg[1], a + Math.PI, Lp * 0.62, 17, BK.blue) + lobe(lg[0], lg[1], a, Lp * 0.62, 17, BK.grey) + tx(lg[0] + Math.cos(a) * (Lp * 0.62 + 18), lg[1] + Math.sin(a) * (Lp * 0.62 + 18) + 6, 'Cl', { size: 19, anchor: 'middle' });
                    g += tx((c[0] + lg[0]) / 2 - Math.sin(a) * 18, (c[1] + lg[1]) / 2 + Math.cos(a) * 18 + 5, 'σ', { size: 17, anchor: 'middle', weight: 700, color: C.plus });
                }
                items.push({ z: (V3.scr(c0.map((x, k) => x + v[k] * 0.5)))[2], svg: `<g data-figpart="${id}:${isLp ? 'lone_pair' : 'sigma'}">${g}</g>` });
            });
            const c = V3.scr(c0);
            items.push({ z: c[2] - 0.01, svg: `<g data-figpart="${id}:centre">${circle(c[0], c[1], 5, BK.ink)}${tx(c[0] + 8, c[1] - 8, m.centre, { size: 18, weight: 700 })}</g>` });
        });
        if (two) {        // the C–C σ label and the π bond(s): unhybridised p orbitals side by side
            const a = V3.scr(centres[0]), b = V3.scr(centres[1]);
            items.push({ z: -5, svg: tx((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 12, 'σ', { size: 17, anchor: 'middle', weight: 700, color: C.plus }) });
            const pdirs = key === 'C2H4' ? [[0, 0, 1]] : [[0, 1, 0], [0, 0, 1]];
            pdirs.forEach((d, j) => {
                let g = '';
                centres.forEach(c0 => { const c = V3.scr(c0), up = V3.scr(c0.map((x, k) => x + d[k] * 0.62)), aa = Math.atan2(up[1] - c[1], up[0] - c[0]), L = Math.max(16, Math.hypot(up[0] - c[0], up[1] - c[1]));
                    g += lobe(c[0], c[1], aa, L, 15, 'rgba(143,203,238,.85)') + lobe(c[0], c[1], aa + Math.PI, L, 15, 'rgba(201,205,212,.85)'); });
                const u0 = V3.scr(centres[0].map((x, k) => x + d[k] * 0.5)), u1 = V3.scr(centres[1].map((x, k) => x + d[k] * 0.5));
                const l0 = V3.scr(centres[0].map((x, k) => x - d[k] * 0.5)), l1 = V3.scr(centres[1].map((x, k) => x - d[k] * 0.5));
                g += line(u0[0], u0[1], u1[0], u1[1], '#9AA0AA', 6) + line(l0[0], l0[1], l1[0], l1[1], '#9AA0AA', 6);
                g += tx((u0[0] + u1[0]) / 2, (u0[1] + u1[1]) / 2 - 10, 'π', { size: 18, anchor: 'middle', weight: 700, color: C.minusC }) + tx((l0[0] + l1[0]) / 2, (l0[1] + l1[1]) / 2 + 22, 'π', { size: 18, anchor: 'middle', weight: 700, color: C.minusC });
                items.push({ z: V3.scr(d)[2] * 0.2 + (j ? -0.3 : 0.3), svg: `<g data-figpart="${id}:pi${pdirs.length > 1 ? `-${j + 1}` : ''}">${g}</g>` });
            });
        }
        let s = `<defs>${F.paint.ballDef(`${id}-h`, '#BFC4CC')}</defs>`;
        items.sort((a, b) => b.z - a.z).forEach(it => { s += it.svg; });
        return s;
    }
    // the formation picture: s and p outlines → the set of hybrids with its angle (Figs 4.10(a), 4.11, 4.12 top)
    function hybFormation(id, key, ox, oy) {
        const m = HY_MOL[key], cx = ox + 110, cy = oy + 110, n = { sp: 1, 'sp²': 2, 'sp³': 3 }[m.type];
        let s = circle(cx, cy, 40, 'none', '#1C8FD0', 1.6);
        [0, Math.PI / 2, Math.PI / 4].slice(0, n).forEach(a => { s += `<path d="${lobePath(cx, cy, a, 70, 26)}" style="fill:none;stroke:#1C8FD0" stroke-width="1.4"/><path d="${lobePath(cx, cy, a + Math.PI, 70, 26)}" style="fill:none;stroke:#1C8FD0" stroke-width="1.4"/>`; });
        s += tx(cx, cy + 112, `s${['', ' + p', ' + 2 p', ' + 3 p'][n]}`, { size: 21, anchor: 'middle', weight: 700 });
        s += arrowTo(ox + 230, cy, ox + 300, cy, '#1C8FD0', 2.4);
        const hx = ox + 420, dirs = m.type === 'sp' ? [0, Math.PI] : m.type === 'sp²' ? [-Math.PI / 2, Math.PI / 6, Math.PI * 5 / 6] : [-Math.PI / 2, 0.35, Math.PI - 0.35, Math.PI / 2 + 0.05];
        dirs.forEach((a, i) => { const L = m.type === 'sp³' && i === 3 ? 48 : 70; s += lobe(hx, cy, a, L, 20, BK.blue) + lobe(hx, cy, a + Math.PI, L * 0.28, 8, BK.grey); });
        s += tx(hx, cy + 112, `${m.type} hybrids`, { size: 21, anchor: 'middle', weight: 700 }) + tx(hx + 80, cy - 74, `${m.angle === 180 ? 180 : m.type === 'sp²' ? 120 : 109.5}°`, { size: 21, color: C.val, weight: 700 });
        return `<g data-figpart="${id}:formation">${s}</g>`;
    }
    /* the story view (Play): ground state → promote an electron → mix s and p into hybrids → ligands come in and
       overlap (σ) → the last step: lone pairs squeeze the angle (NH₃, H₂O) or the left-over p orbitals overlap side
       by side (π, C₂H₄ and C₂H₂). The orbital boxes on top follow the same steps. */
    const X3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
    const HY_MIXP = { BeCl2: [[1, 0, 0]], BCl3: [[0, 0, 1], [1, 0, 0]], CH4: X3, NH3: X3, H2O: X3, C2H4: [[1, 0, 0], [0, 1, 0]], C2H2: [[1, 0, 0]] };
    const HY_FREE = { C2H4: [[0, 0, 1]], C2H2: [[0, 1, 0], [0, 0, 1]] };
    const HY_STAGE = ['ground', 'promote', 'mix', 'bond', 'final'];
    const hyTimeline = key => [['ground', 2.2], ['promote', HY_MOL[key].excited ? 2.4 : 0], ['mix', 3], ['bond', 3], ['final', 3]].filter(x => x[1] > 0);
    const hyEnd = key => hyTimeline(key).reduce((a, x) => a + x[1], 0) + 0.6;
    function hyStage(key, at) {
        const tl = hyTimeline(key);
        if (at == null) return { stage: 'final', u: 1, step: tl.length, steps: tl.length };
        let t = at;
        for (let i = 0; i < tl.length; i++) { if (t < tl[i][1] || i === tl.length - 1) return { stage: tl[i][0], u: clamp(t / tl[i][1], 0, 1), step: i + 1, steps: tl.length }; t -= tl[i][1]; }
    }
    function hyProgress(key, at) {
        const st = hyStage(key, at), k = HY_STAGE.indexOf(st.stage), e = ease(st.u);
        const at_ = n => (k < n ? 0 : k === n ? e : 1);
        return Object.assign(st, { so: 1 - at_(2), g: at_(2), a: at_(3), e: at_(4) });
    }
    const unit = v => { const L = Math.hypot(...v) || 1; return v.map(x => x / L); };
    function hybDirsNow(key, e) {
        const d = hybDirs(key);
        if (key !== 'NH3' && key !== 'H2O') return d;
        const m = HY_MOL[key], t = domainDirs(4), lp = m.lp, tet = t.slice(lp).concat(t.slice(0, lp));   // bonds first, then lone pairs
        return d.map((v, i) => (i < m.bonds ? unit(v.map((x, k) => lerp(tet[i][k], x, e))) : v));
    }
    const HY_TEXT = {
        BeCl2: { ground: 'Be is 2s² 2p⁰: no unpaired electron, yet Be makes two bonds.', bond: 'Each sp hybrid overlaps a Cl p orbital end on: two Be–Cl σ bonds.', final: 'BeCl₂ is linear: Cl–Be–Cl is 180°.' },
        BCl3: { ground: 'B is 2s² 2p¹: one unpaired electron, yet B makes three bonds.', bond: 'Each sp² hybrid overlaps a Cl p orbital end on: three B–Cl σ bonds.', final: 'BCl₃ is trigonal planar: every Cl–B–Cl angle is 120°.' },
        CH4: { ground: 'C is 2s² 2p²: two unpaired electrons, yet C makes four bonds.', bond: 'Each sp³ hybrid overlaps an H 1s orbital: four equal C–H σ bonds.', final: 'CH₄ is tetrahedral: every H–C–H angle is 109.5°.' },
        NH3: { ground: 'N is 2s² 2p³: three unpaired electrons and one pair.', bond: 'Three hybrids overlap H 1s orbitals: three N–H σ bonds. The fourth keeps the lone pair.', final: 'The lone pair repels the bond pairs more than they repel each other: H–N–H closes from 109.5° to 107°. NH₃ is pyramidal.' },
        H2O: { ground: 'O is 2s² 2p⁴: two unpaired electrons and two pairs.', bond: 'Two hybrids overlap H 1s orbitals: two O–H σ bonds. The other two keep the lone pairs.', final: 'Two lone pairs push harder still: H–O–H closes from 109.5° to 104.5°. H₂O is bent.' },
        C2H4: { ground: 'Each C is 2s² 2p²: two unpaired electrons, yet C makes four bonds.', bond: 'One sp² hybrid on each C overlaps head on: the C–C σ bond. The other two bond to H: C–H σ bonds.', final: 'The left-over 2p orbitals overlap side by side, above and below the plane: a π bond. C=C is one σ plus one π.' },
        C2H2: { ground: 'Each C is 2s² 2p²: two unpaired electrons, yet C makes four bonds.', bond: 'One sp hybrid on each C overlaps head on: the C–C σ bond. The other bonds to H: a C–H σ bond.', final: 'Both pairs of left-over 2p orbitals overlap side by side, in two planes at right angles: two π bonds. C≡C is one σ plus two π.' }
    };
    function hyCaption(key, stage) {
        const m = HY_MOL[key], f = hybFacts({ molecule: key }), np = f.hybrids - 1, free = m.pi || 0, T = HY_TEXT[key];
        if (stage === 'promote') return `One 2s electron moves up into the empty 2p orbital: now ${m.excited.reduce((a, c) => a + c[1], 0)} unpaired electrons, one for each bond.`;
        if (stage === 'mix') return `The 2s and ${np === 1 ? 'one 2p orbital' : `${['', '', 'two', 'three'][np]} 2p orbitals`} mix into ${f.hybrids} equal ${m.type} hybrids (${f.s_character_pct}% s), as far apart as possible: ${m.type === 'sp' ? 180 : m.type === 'sp²' ? 120 : 109.5}°.`
            + (free ? ` ${free === 1 ? 'One 2p orbital stays' : 'Two 2p orbitals stay'} unhybridised.` : '');
        return T[stage];
    }
    // the orbital boxes for the current step: ground, excited (with the promotion arrow) or hybridised
    function hyBoxes(id, key, stage, u, ox, oy) {
        const m = HY_MOL[key], f = hybFacts({ molecule: key }), bw = 38, bh = 32;
        const box = (x, y, n, col) => `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" style="fill:${col};stroke:${BK.ink}" stroke-width="1.2"/>` + (n ? tx(x + bw / 2, y + 24, n === 2 ? '↑↓' : '↑', { size: 19, anchor: 'middle', weight: 700 }) : '');
        const split = cfg => cfg.map(([k, c]) => { const n = k.endsWith('s') ? 1 : 3, out = Array(n).fill(0); for (let i = 0; i < c; i++) out[i < n ? i : i - n] += 1; return [k, out, k.endsWith('s') ? 'rgba(14,154,167,.18)' : 'rgba(230,159,0,.18)']; });
        let cells, name;
        if (stage === 'ground' || (stage === 'promote' && u < 0.45)) { cells = split(m.config); name = 'ground state'; }
        else if (stage === 'promote') { cells = split(m.excited); name = 'excited state'; }
        else {
            const elect = m.config.reduce((a, b) => a + b[1], 0), hy = Array(f.hybrids).fill(0);
            for (let i = 0; i < elect - (m.pi || 0); i++) hy[i % f.hybrids] += 1;
            cells = [[`${m.type} hybrids`, hy, 'rgba(126,87,194,.18)']];
            if (m.pi) cells.push(['2p left', Array(m.pi).fill(1), 'rgba(230,159,0,.18)']);
            name = 'hybridised';
        }
        let s = tx(ox, oy + 22, name, { size: 17, weight: 700, color: C.pencil }), x = ox + 130;
        const pos = {};
        cells.forEach(([nm, ns, col]) => { s += tx(x, oy - 6, nm, { size: 15, color: C.pencil }); pos[nm] = x; ns.forEach(n => { s += box(x, oy, n, col); x += bw; }); x += 14; });
        if (stage === 'promote') {      // the electron's jump: from the 2s box to the first empty 2p box
            const p0 = m.config[1][1], xs = pos['2s'] + bw / 2, xp = pos['2p'] + p0 * bw + bw / 2;
            s += `<path d="M${xs},${oy + bh + 4} Q${(xs + xp) / 2},${oy + bh + 40} ${xp},${oy + bh + 4}" style="fill:none;stroke:${C.plus}" stroke-width="2"/>` + arrowTo(xp - 6, oy + bh + 14, xp, oy + bh + 4, C.plus, 2, 9)
                + tx((xs + xp) / 2, oy + bh + 46, 'promote', { size: 15, anchor: 'middle', color: C.plus, weight: 700 });
        }
        return `<g data-figpart="${id}:boxes">${s}</g>`;
    }
    const two0 = key => key === 'C2H4' || key === 'C2H2';
    function hybScene(id, key, W, cy, turn, tilt, pr) {
        const m = HY_MOL[key], R = key === 'BeCl2' ? 124 : two0(key) ? 128 : 142, items = [];
        const two = key === 'C2H4' || key === 'C2H2', sep0 = key === 'C2H4' ? 1.0 : 0.9, sep = sep0 + (1 - pr.a) * 0.75;
        const V3 = labView(turn, tilt, R, W / 2, cy);
        const centres = two ? [[-sep / 2, 0, 0], [sep / 2, 0, 0]] : [[0, 0, 0]];
        const dirsAll = hybDirsNow(key, pr.e);
        centres.forEach((c0, ci) => {
            const c = V3.scr(c0), flip = v => (two && ci === 1 ? [-v[0], v[1], v[2]] : v);
            // before mixing: the 2s (circle) and the 2p orbitals that will mix (outlines)
            if (pr.so > 0.02) {
                let g = circle(c[0], c[1], R * 0.26, 'rgba(28,143,208,.10)', '#1C8FD0', 1.6);
                HY_MIXP[key].forEach(v => { const tip = V3.scr(c0.map((x, k) => x + v[k] * 0.62)), a = Math.atan2(tip[1] - c[1], tip[0] - c[0]), L = Math.max(16, Math.hypot(tip[0] - c[0], tip[1] - c[1]));
                    g += `<path d="${lobePath(c[0], c[1], a, L, 17)}" style="fill:none;stroke:#1C8FD0" stroke-width="1.5"/><path d="${lobePath(c[0], c[1], a + Math.PI, L, 17)}" style="fill:none;stroke:#1C8FD0" stroke-width="1.5"/>`; });
                if (ci === 0) g += tx(c[0] - R * 0.26 - 4, c[1] + R * 0.26 + 16, '2s', { size: 16, anchor: 'end', color: '#1C8FD0', weight: 700 }) + tx(c[0] + R * 0.62, c[1] - 16, '2p', { size: 16, color: '#1C8FD0', weight: 700 });
                items.push({ z: 5, svg: `<g data-figpart="${id}:atomic" opacity="${num(pr.so, 2)}">${g}</g>` });
            }
            if (pr.g > 0.02) dirsAll.forEach((v0, i) => {
                const v = flip(v0), isLp = !two && i >= m.bonds, toPartner = two && i === 0;
                const tip = V3.scr(c0.map((x, k) => x + v[k] * (toPartner ? sep0 / 2 : 0.75))), a = Math.atan2(tip[1] - c[1], tip[0] - c[0]);
                const Lp = Math.max(18, Math.hypot(tip[0] - c[0], tip[1] - c[1])) * (0.35 + 0.65 * pr.g);
                let g = lobe(c[0], c[1], a, Lp, 19 * Math.min(1, 0.4 + pr.g), isLp ? 'rgba(143,203,238,.75)' : BK.blue) + lobe(c[0], c[1], a + Math.PI, Lp * 0.28, 9, BK.grey);
                if (isLp && pr.g > 0.6) g += circle(c[0] + Math.cos(a) * Lp * 0.6 - Math.sin(a) * 4, c[1] + Math.sin(a) * Lp * 0.6 + Math.cos(a) * 4, 2.4, BK.ink) + circle(c[0] + Math.cos(a) * Lp * 0.6 + Math.sin(a) * 4, c[1] + Math.sin(a) * Lp * 0.6 - Math.cos(a) * 4, 2.4, BK.ink) + tx(tip[0] + Math.cos(a) * 14, tip[1] + Math.sin(a) * 14 + 5, 'lone pair', { size: 15, anchor: 'middle' });
                else if (!isLp && !toPartner && pr.a > 0.01) {
                    const lg = V3.scr(c0.map((x, k) => x + v[k] * ((m.ligand === 'Cl' ? 1.25 : 1.0) + (1 - pr.a) * 0.5))), op = num(clamp(pr.a * 2.5, 0, 1), 2);
                    let L = '';
                    if (m.ligand === 'H') L = F.paint.ball(`${id}-h`, lg[0], lg[1], 15) + tx(lg[0] + Math.cos(a) * 24, lg[1] + Math.sin(a) * 24 + 5, 'H', { size: 16, anchor: 'middle' });
                    else L = lobe(lg[0], lg[1], a + Math.PI, 40, 15, BK.blue) + lobe(lg[0], lg[1], a, 40, 15, BK.grey) + tx(lg[0] + Math.cos(a) * 58, lg[1] + Math.sin(a) * 58 + 6, 'Cl', { size: 19, anchor: 'middle' });
                    g += `<g opacity="${op}">${L}</g>`;
                    if (pr.a > 0.9) g += tx((c[0] + lg[0]) / 2 - Math.sin(a) * 18, (c[1] + lg[1]) / 2 + Math.cos(a) * 18 + 5, 'σ', { size: 18, anchor: 'middle', weight: 700, color: C.plus });
                }
                items.push({ z: (V3.scr(c0.map((x, k) => x + v[k] * 0.5)))[2], svg: `<g data-figpart="${id}:${isLp ? 'lone_pair' : 'sigma'}">${g}</g>` });
            });
            items.push({ z: c[2] - 0.01, svg: `<g data-figpart="${id}:centre">${circle(c[0], c[1], 5, BK.ink)}${tx(c[0] + 8, c[1] - 8, m.centre, { size: 18, weight: 700 })}</g>` });
        });
        if (two) {        // the p orbitals left out of the mixing, and the π bond(s) when they overlap side by side
            const a0 = V3.scr(centres[0]), b0 = V3.scr(centres[1]);
            if (pr.a > 0.9) items.push({ z: -5, svg: tx((a0[0] + b0[0]) / 2, (a0[1] + b0[1]) / 2 - 12, 'σ', { size: 18, anchor: 'middle', weight: 700, color: C.plus }) });
            HY_FREE[key].forEach((d, j) => {
                let g = '';
                centres.forEach(c0 => { const c = V3.scr(c0), up = V3.scr(c0.map((x, k) => x + d[k] * 0.62)), aa = Math.atan2(up[1] - c[1], up[0] - c[0]), L = Math.max(16, Math.hypot(up[0] - c[0], up[1] - c[1]));
                    g += lobe(c[0], c[1], aa, L, 15, pr.e > 0.5 ? 'rgba(143,203,238,.85)' : 'rgba(240,190,110,.75)') + lobe(c[0], c[1], aa + Math.PI, L, 15, 'rgba(201,205,212,.85)'); });
                if (pr.e > 0.02) {
                    const u0 = V3.scr(centres[0].map((x, k) => x + d[k] * 0.5)), u1 = V3.scr(centres[1].map((x, k) => x + d[k] * 0.5));
                    const l0 = V3.scr(centres[0].map((x, k) => x - d[k] * 0.5)), l1 = V3.scr(centres[1].map((x, k) => x - d[k] * 0.5));
                    g += `<g opacity="${num(pr.e, 2)}">${line(u0[0], u0[1], u1[0], u1[1], '#9AA0AA', 6)}${line(l0[0], l0[1], l1[0], l1[1], '#9AA0AA', 6)}`
                        + tx((u0[0] + u1[0]) / 2, (u0[1] + u1[1]) / 2 - 10, 'π', { size: 19, anchor: 'middle', weight: 700, color: C.minusC }) + tx((l0[0] + l1[0]) / 2, (l0[1] + l1[1]) / 2 + 22, 'π', { size: 19, anchor: 'middle', weight: 700, color: C.minusC }) + '</g>';
                } else if (pr.g > 0.5 && j === 0) { const up = V3.scr(centres[0].map((x, k) => x + d[k] * 0.7)); g += tx(up[0] - 8, up[1] - 6, '2p (not mixed)', { size: 15, anchor: 'end', color: '#A86A12' }); }
                items.push({ z: V3.scr(d)[2] * 0.2 + (j ? -0.3 : 0.3), svg: `<g data-figpart="${id}:pi${HY_FREE[key].length > 1 ? `-${j + 1}` : ''}">${g}</g>` });
            });
        }
        let s = `<defs>${F.paint.ballDef(`${id}-h`, '#BFC4CC')}</defs>`;
        items.sort((a, b) => b.z - a.z).forEach(it => { s += it.svg; });
        return s;
    }
    function hybStory(id, key, at, turn, tilt) {
        const m = HY_MOL[key], pr = hyProgress(key, at), W = 560, H = 600;
        const names = { ground: 'Ground state', promote: 'Promote an electron', mix: 'Mix: hybrid orbitals', bond: 'Overlap: σ bonds', final: key === 'NH3' || key === 'H2O' ? 'Lone pairs push' : m.pi ? 'Side by side: π bond' + (m.pi > 1 ? 's' : '') : 'The molecule' };
        let s = `<rect width="${W}" height="${H}" style="fill:${BK.pale}"/>`;
        s += tx(14, 28, `Step ${pr.step} of ${pr.steps}: ${names[pr.stage]}`, { size: 19, weight: 700, color: C.ink });
        s += hyBoxes(id, key, pr.stage, pr.u, 14, 66);
        s += hybScene(id, key, W, 318, turn, tilt, pr);
        if (pr.g >= 1) {
            const ang = key === 'NH3' || key === 'H2O' ? lerp(109.5, m.angle, pr.e) : m.type === 'sp' ? 180 : m.type === 'sp²' ? 120 : 109.5;
            s += `<g data-figpart="${id}:angle">${tx(W - 14, 150, 'bond angle', { size: 15, anchor: 'end', color: C.pencil })}${tx(W - 14, 176, `${+ang.toFixed(1)}°`, { size: 24, anchor: 'end', weight: 700, color: C.val })}</g>`;
        }
        wrap(hyCaption(key, pr.stage), 58).forEach((ln, i) => { s += tx(14, 508 + i * 22, ln, { size: 17, color: BK.ink }); });
        return svgWrap(id, W, H, s, `${subs(key)}: ${m.type} hybridisation, step by step`);
    }
    F.register('hybrid_orbitals', {
        title: 'Hybrid orbitals (sp, sp², sp³) and the bonds they make',
        use_when: 'NCERT §4.6, Figs 4.10–4.16: how s and p orbitals mix into equal hybrids, the orbital boxes (promotion, '
            + 'hybridisation) and the molecule: BeCl₂ (sp), BCl₃ (sp²), CH₄ (sp³), NH₃ and H₂O (sp³ with lone pairs), '
            + 'C₂H₄ (sp², one π) and C₂H₂ (sp, two π). σ bonds along the axes, π from side-by-side p orbitals.',
        subjects: ['Chemistry'],
        params: {
            molecule: { type: 'string', enum: Object.keys(HY_MOL), desc: 'which molecule (default CH4)' },
            view: { type: 'string', enum: ['molecule', 'formation', 'boxes', 'all', 'story'], desc: 'the bonded molecule (default), s + p → hybrids, the orbital boxes, all three, or the story step by step (Play)' },
            turn: { type: 'number', min: 0, max: 360, desc: 'rotation, degrees' },
            tilt: { type: 'number', min: -40, max: 60, desc: 'tilt, degrees' },
            at: { type: 'number', min: 0, desc: 'story view: Play time, s (ground state → promote → mix → σ bonds → lone pairs or π)' }
        },
        parts: 'sigma, lone_pair, pi (pi-1, pi-2 for C₂H₂), centre, formation, boxes, atomic, angle (story)',
        example: { molecule: 'CH4' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return ['molecule', 'all', 'story'].includes(p.view || 'molecule') ? [{ param: 'turn', label: 'turn', min: 0, max: 360, step: 5, unit: '°' }] : []; },
        animate: { param: 'at', end: p => (p.view === 'story' ? hyEnd(p.molecule || 'CH4') : 0), label: 't' },
        compute: hybFacts,
        readout(p) {
            const f = hybFacts(p);
            return [[`${f.centre} in ${subs(f.molecule)}`, `${f.hybridisation}: ${f.hybrids} hybrids, ${f.s_character_pct}% s, ${f.p_character_pct}% p`],
                    ['bonds', `${f.sigma_bonds} σ${f.pi_bonds ? ` + ${f.pi_bonds} π` : ''}${f.lone_pairs ? `, ${f.lone_pairs} lone pair${f.lone_pairs > 1 ? 's' : ''}` : ''}`], ['bond angle', `${f.angle}°`]];
        },
        render(p, id, label) {
            const key = p.molecule || 'CH4', view = p.view || 'molecule', m = HY_MOL[key];
            const turn = p.turn != null ? p.turn : key === 'C2H4' || key === 'C2H2' ? 20 : 25, tilt = p.tilt != null ? p.tilt : 15;
            if (view === 'story') return hybStory(id, key, p.at, turn, tilt);
            if (view === 'formation') return svgWrap(id, 560, 260, hybFormation(id, key, 0, 0), label || `Formation of ${m.type} hybrids`);
            if (view === 'boxes') return svgWrap(id, 560, m.excited ? 220 : 150, hybBoxes(id, key, 10, 30), label || `${m.centre}: orbital boxes and ${m.type} hybridisation`);
            const mol = hybMolecule(id, key, 560, 400, turn, tilt) + tx(280, 392, `${subs(key)}: ${m.type}`, { size: 19, anchor: 'middle', color: C.pencil });
            if (view === 'molecule') return svgWrap(id, 560, 400, mol, label || `${subs(key)}: ${m.type} hybrid orbitals`);
            const s = mol + hybBoxes(id, key, 20, 440);
            return svgWrap(id, 560, m.excited ? 640 : 570, s, label || `${subs(key)}: ${m.type} hybridisation`);
        }
    });

    /* ---------------------------------------------------------------- tool: mo_diagram (Figs 4.19–4.21) */
    // second-row homonuclear diatomics (NCERT §4.8, Fig 4.21): valence MOs in energy order; for B₂, C₂, N₂ the π2p pair
    // lies below σ2pz, from O₂ on above it. Bond energies and lengths as Fig 4.21 prints them.
    const MO_DIAT = {
        B2: { ve: 6, be: 290, bl: 159 }, C2: { ve: 8, be: 620, bl: 131 }, N2: { ve: 10, be: 945, bl: 110 },
        O2: { ve: 12, be: 495, bl: 121 }, F2: { ve: 14, be: 155, bl: 141 }, Ne2: { ve: 16, be: null, bl: null }
    };
    const MO_ORDER = { light: [['σ2s', 1], ['σ*2s', 1], ['π2p', 2], ['σ2pz', 1], ['π*2p', 2], ['σ*2pz', 1]],
                       heavy: [['σ2s', 1], ['σ*2s', 1], ['σ2pz', 1], ['π2p', 2], ['π*2p', 2], ['σ*2pz', 1]] };
    function moFill(key) {
        const ord = MO_ORDER[['B2', 'C2', 'N2'].includes(key) ? 'light' : 'heavy'];
        let e = MO_DIAT[key].ve;
        const occ = ord.map(([name, deg]) => { const take = Math.min(e, 2 * deg); e -= take; const boxes = Array(deg).fill(0); for (let i = 0; i < take; i++) boxes[i < deg ? i : i - deg] += 1; return { name, deg, electrons: take, boxes }; });
        const nb = occ.filter(o => !o.name.includes('*')).reduce((a, o) => a + o.electrons, 0) + 4, na = occ.filter(o => o.name.includes('*')).reduce((a, o) => a + o.electrons, 0) + 4;   // + σ1s², σ*1s²
        const unpaired = occ.reduce((a, o) => a + o.boxes.filter(b => b === 1).length, 0);
        return { molecule: key, occupancy: occ, bonding: nb, antibonding: na, bond_order: (nb - na) / 2, unpaired, magnetic: unpaired ? 'paramagnetic' : 'diamagnetic',
                 configuration: occ.filter(o => o.electrons).map(o => `(${o.name})${sup(o.electrons)}`).join(' '), bond_energy: MO_DIAT[key].be, bond_length: MO_DIAT[key].bl };
    }
    const MO_PAIR = { H2: 2, 'H2+': 1, He2: 4, 'He2+': 3 };
    function moPairFacts(key) { const e = MO_PAIR[key], sb = Math.min(2, e), sa = e - sb; return { molecule: key, electrons: e, sigma: sb, sigma_star: sa, bond_order: (sb - sa) / 2 }; }
    function moShape(kind, cx, cy, s0 = 1) {       // MO / AO outlines for Fig 4.20
        const B = BK.blue, G = BK.grey, k = s0;
        const ell = (x, y, rx, ry, f) => `<ellipse cx="${num(x, 1)}" cy="${num(y, 1)}" rx="${num(rx * k, 1)}" ry="${num(ry * k, 1)}" style="fill:${f};stroke:#3A4256" stroke-width="1.1"/>`;
        const nucl = (dx) => circle(cx + dx * k, cy, 2.6, BK.ink);
        switch (kind) {
            case '1s_1s': return ell(cx - 34, cy, 28, 28, B) + ell(cx + 34, cy, 28, 28, B) + nucl(-34) + nucl(34);
            case 'σ1s': return ell(cx, cy, 64, 34, B) + nucl(-26) + nucl(26);
            case 'σ*1s': return ell(cx - 40, cy, 30, 30, B) + ell(cx + 40, cy, 30, 30, G) + line(cx, cy - 40, cx, cy + 40, BK.ink, 1.2, '4 4') + nucl(-26) + nucl(26) + sign(cx - 46, cy, true) + sign(cx + 46, cy, false);
            case '2pz_2pz': return lobe(cx - 40, cy, 0, 34 * k, 13 * k, B) + lobe(cx - 40, cy, Math.PI, 34 * k, 13 * k, G) + lobe(cx + 40, cy, Math.PI, 34 * k, 13 * k, B) + lobe(cx + 40, cy, 0, 34 * k, 13 * k, G);
            case 'σ2pz': return lobe(cx - 30, cy, Math.PI, 30 * k, 12 * k, G) + lobe(cx + 30, cy, 0, 30 * k, 12 * k, G) + ell(cx, cy, 44, 24, B) + nucl(-26) + nucl(26);
            case 'σ*2pz': return lobe(cx - 30, cy, Math.PI, 34 * k, 13 * k, G) + lobe(cx - 30, cy, 0, 26 * k, 12 * k, B) + lobe(cx + 30, cy, Math.PI, 26 * k, 12 * k, G) + lobe(cx + 30, cy, 0, 34 * k, 13 * k, B) + line(cx, cy - 40, cx, cy + 40, BK.ink, 1.2, '4 4');
            case '2px_2px': return lobe(cx - 34, cy, -Math.PI / 2, 34 * k, 14 * k, B) + lobe(cx - 34, cy, Math.PI / 2, 34 * k, 14 * k, G) + lobe(cx + 34, cy, -Math.PI / 2, 34 * k, 14 * k, B) + lobe(cx + 34, cy, Math.PI / 2, 34 * k, 14 * k, G);
            case 'π2px': return ell(cx, cy - 26, 62, 20, B) + ell(cx, cy + 26, 62, 20, G) + line(cx - 80, cy, cx + 80, cy, BK.ink, 1, '4 4') + nucl(-26) + nucl(26) + sign(cx, cy - 26, true) + sign(cx, cy + 26, false);
            case 'π*2px': return ell(cx - 32, cy - 26, 26, 20, B) + ell(cx + 32, cy - 26, 26, 20, G) + ell(cx - 32, cy + 26, 26, 20, G) + ell(cx + 32, cy + 26, 26, 20, B) + line(cx, cy - 52, cx, cy + 52, BK.ink, 1.2, '4 4') + line(cx - 70, cy, cx + 70, cy, BK.ink, 1, '4 4');
        }
        return '';
    }
    /* LCAO, computed (view lcao): ψA and ψB on two nuclei at ±d/2 on the axis, added or subtracted on a grid. The map
       colours the sign (+ blue, − grey) and the size of ψ; the profile below follows the axis (just above it for 2px,
       whose axis is a node). The two levels split by an amount that grows with the overlap S, worked out on the same grid.
       Play brings the atoms in from far apart (no overlap, no splitting) to bonding distance. */
    const LC_PLAY = 5, LC_D0 = 1.4, LC_FAR = 6;
    const lcD0 = orb => (orb === '1s' ? LC_D0 : 2.6);
    const lcD = p => { const d0 = lcD0(p.orbital || '1s'); return p.at > 0 && p.at < LC_PLAY ? lerp(LC_FAR, d0, ease(p.at / (LC_PLAY - 0.8))) : d0; };
    function lcPsi(orb, x, y, xa, xb) {
        const ra = Math.hypot(x - xa, y), rb = Math.hypot(x - xb, y);
        if (orb === '1s') return [Math.exp(-ra), Math.exp(-rb)];
        const fa = Math.exp(-ra / 1.2), fb = Math.exp(-rb / 1.2);
        if (orb === '2pz') return [(x - xa) * fa, -(x - xb) * fb];      // each atom's + lobe faces the other atom
        return [y * fa, y * fb];                                           // 2px: + above the axis on both atoms
    }
    const LC_NAME = { '1s': ['σ1s', 'σ*1s'], '2pz': ['σ2pz', 'σ*2pz'], '2px': ['π2px', 'π*2px'] };
    function lcFacts(p) {
        const orb = p.orbital || '1s', d = lcD(p), anti = p.combo === 'antibonding';
        const ov = dd => { let sab = 0, saa = 0; for (let x = -8; x <= 8; x += 0.1) for (let y = -4; y <= 4; y += 0.1) { const [a, b] = lcPsi(orb, x, y, -dd / 2, dd / 2); sab += a * b; saa += a * a; } return Math.abs(sab / saa); };
        const S = ov(d), rel = Math.min(1, S / ov(lcD0(orb)));
        return { orbital: orb, separation: +d.toFixed(2), overlap: +S.toFixed(3), combination: anti ? 'ψA − ψB' : 'ψA + ψB', mo: LC_NAME[orb][anti ? 1 : 0],
                 kind: anti ? 'antibonding' : 'bonding', split: rel > 0.08, splitting: +rel.toFixed(3), node_between: anti };
    }
    function lcaoSvg(p, id, label) {
        const f = lcFacts(p), orb = f.orbital, d = f.separation, anti = f.kind === 'antibonding', xa = -d / 2, xb = d / 2, sg = anti ? -1 : 1;
        const W = 600, H = 610, mx0 = 250, my0 = 56, mw = 336, mh = 196, ux = mw / 8, uy = mh / 4.6;
        let s = `<rect width="${W}" height="${H}" style="fill:${BK.pale}"/>`;
        // the map
        const cell = 6, vals = [];
        let mxv = 1e-9;
        for (let j = 0; j < mh / cell; j++) for (let i = 0; i < mw / cell; i++) {
            const x = -4 + (i + 0.5) * cell / ux, y = 2.3 - (j + 0.5) * cell / uy, [a, b] = lcPsi(orb, x, y, xa, xb), v = a + sg * b;
            vals.push([i, j, v]); mxv = Math.max(mxv, Math.abs(v));
        }
        let m = '';
        vals.forEach(([i, j, v]) => { const k = Math.pow(Math.abs(v) / mxv, 0.75); if (k > 0.04) m += `<rect x="${mx0 + i * cell}" y="${my0 + j * cell}" width="${cell + 0.3}" height="${cell + 0.3}" style="fill:${v > 0 ? '#2C8FD6' : '#7D8390'}" opacity="${num(k, 2)}"/>`; });
        const X = x => mx0 + (x + 4) * ux, Ym = y => my0 + (2.3 - y) * uy;
        s += `<rect x="${mx0}" y="${my0}" width="${mw}" height="${mh}" style="fill:#FFFFFF;stroke:#B9BEC8"/>`;
        s += `<g data-figpart="${id}:map">${m}</g>` + line(mx0, Ym(0), mx0 + mw, Ym(0), BK.ink, 0.8, '4 4');
        s += circle(X(xa), Ym(0), 4, BK.ink) + circle(X(xb), Ym(0), 4, BK.ink) + tx(X(xa), my0 + mh + 18, 'A', { size: 15, anchor: 'middle', weight: 700 }) + tx(X(xb), my0 + mh + 18, 'B', { size: 15, anchor: 'middle', weight: 700 });
        if (anti && f.split) s += `<g data-figpart="${id}:node">${line(X(0), my0 + 4, X(0), my0 + mh - 4, C.plus, 1.6, '5 4')}${tx(X(0) + 6, my0 + 18, 'node', { size: 15, color: C.plus, weight: 700 })}</g>`;
        s += tx(mx0, my0 - 12, `${f.split ? `${f.mo}: ${f.combination}` : 'far apart: no overlap'}`, { size: 18, weight: 700 }) + tx(mx0 + mw, my0 - 12, '+ blue  − grey', { size: 14, anchor: 'end', color: C.pencil });
        // the profile along the axis (2px: along a line just above it)
        const py0 = 300, ph = 120, yl = orb === '2px' ? 0.9 : 0, Yp = v => py0 + ph / 2 - v / (orb === '1s' ? 1.25 : 0.9) * (ph / 2);
        const path = fn => { const pts = []; for (let x = -4; x <= 4.001; x += 0.05) pts.push(`${num(X(x), 1)},${num(Yp(fn(x)), 1)}`); return pts.join(' '); };
        s += `<rect x="${mx0}" y="${py0}" width="${mw}" height="${ph}" style="fill:#FFFFFF;stroke:#B9BEC8"/>` + line(mx0, Yp(0), mx0 + mw, Yp(0), BK.ink, 0.8);
        s += `<polyline points="${path(x => lcPsi(orb, x, yl, xa, xb)[0])}" style="fill:none;stroke:#7FB3DA" stroke-width="1.6" stroke-dasharray="5 4"/>`
            + `<polyline points="${path(x => sg * lcPsi(orb, x, yl, xa, xb)[1])}" style="fill:none;stroke:#E39A5B" stroke-width="1.6" stroke-dasharray="5 4"/>`;
        s += `<g data-figpart="${id}:wave"><polyline points="${path(x => { const [a, b] = lcPsi(orb, x, yl, xa, xb); return a + sg * b; })}" style="fill:none;stroke:${anti ? C.plus : C.green}" stroke-width="2.6"/></g>`;
        s += tx(mx0, py0 + ph + 17, orb === '2px' ? 'ψ just above the axis' : 'ψ along the axis', { size: 14, color: C.pencil })
            + tx(mx0 + mw, py0 + ph + 17, `ψA, ${anti ? '−' : '+'}ψB dashed; sum solid`, { size: 14, anchor: 'end', color: C.pencil });
        // the energy levels: split by the overlap
        const ex = 20, ew = 210, yA = 220, D = 100 * f.splitting, ys = yA + D, ya = yA - D * 1.15;
        const bx = (x, y, n, on) => `<rect x="${x - 14}" y="${y - 14}" width="28" height="28" style="fill:#F6C6DC;stroke:${on ? C.val : BK.ink}" stroke-width="${on ? 3 : 1.2}"/>` + (n ? tx(x, y + 7, n === 2 ? '↑↓' : '↑', { size: 16, anchor: 'middle', weight: 700 }) : '');
        const cx = ex + ew / 2;
        s += arrowTo(ex, 430, ex, 70, BK.ink, 1.4) + `<text transform="translate(${ex + 14} 250) rotate(-90)" font-size="14" text-anchor="middle" style="fill:${BK.ink}">energy</text>`;
        if (f.split) s += `<path d="M${ex + 44},${yA} L${cx - 26},${num(ya, 1)} M${ex + 44},${yA} L${cx - 26},${num(ys, 1)} M${ex + ew - 20},${yA} L${cx + 26},${num(ya, 1)} M${ex + ew - 20},${yA} L${cx + 26},${num(ys, 1)}" style="fill:none;stroke:#1C8FD0" stroke-width="1.3" stroke-dasharray="4 3"/>`;
        s += bx(ex + 44, yA, f.split ? 0 : 1) + bx(ex + ew - 20, yA, f.split ? 0 : 1).replace('↑<', '↓<') + tx(ex + 44, yA + 34, 'ψA', { size: 15, anchor: 'middle' }) + tx(ex + ew - 20, yA + 34, 'ψB', { size: 15, anchor: 'middle' });
        if (f.split) s += `<g data-figpart="${id}:antibonding" data-act="mo:antibonding" tabindex="0" role="button" aria-label="antibonding" style="cursor:pointer">${bx(cx, ya, 0, anti)}${tx(cx, ya - 22, LC_NAME[orb][1], { size: 16, anchor: 'middle', weight: 700 })}</g>`;
        if (f.split) s += `<g data-figpart="${id}:bonding" data-act="mo:bonding" tabindex="0" role="button" aria-label="bonding" style="cursor:pointer">${bx(cx, ys, f.split ? 2 : 0, !anti)}${tx(cx, ys + 36, LC_NAME[orb][0], { size: 16, anchor: 'middle', weight: 700 })}</g>`;
        s += tx(ex, 40, 'tap a level', { size: 14, color: C.pencil });
        // what it means
        const say = !f.split ? 'Far apart the orbitals do not overlap: the two levels stay equal and nothing holds the atoms together. Press Play to bring them closer.'
            : anti ? `ψA − ψB: the waves cancel midway (destructive interference), so there is a node with no electron density between the nuclei. The nuclei repel: an antibonding MO, higher in energy than the atomic orbitals.`
            : `ψA + ψB: the waves add up between the nuclei (constructive interference), so electron density piles up there and holds both nuclei: a bonding MO, lower in energy than the atomic orbitals.`;
        const extra = !f.split ? '' : orb === '2px' ? ' π: the density lies above and below the axis, none on it.' : ' σ: the same all round the axis.';
        wrap(say + extra, 66).forEach((ln, k) => { s += tx(16, 462 + k * 21, ln, { size: 16 }); });
        s += chipRow(16, 568, [['orb:1s', '1s + 1s', orb === '1s'], ['orb:2pz', '2pz + 2pz', orb === '2pz'], ['orb:2px', '2px + 2px', orb === '2px'], ['mo:bonding', 'ψA + ψB', !anti], ['mo:antibonding', 'ψA − ψB', anti]]);
        return svgWrap(id, W, H, s, label || 'Bonding and antibonding molecular orbitals from two atomic orbitals');
    }
    F.register('mo_diagram', {
        title: 'Molecular orbitals: bonding and antibonding, shapes, and B₂ … Ne₂',
        use_when: 'NCERT §4.7–4.8, Figs 4.19–4.21: two atomic orbitals give a bonding MO (lower) and an antibonding MO '
            + '(higher); σ and π shapes; the second-row diatomics filled by aufbau, Pauli and Hund, with bond order '
            + '(Nb − Na)/2 and magnetism computed, bond energies and lengths as the book prints them.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['pair', 'contours', 'second_row', 'lcao'], desc: 'Fig 4.19 (default), Fig 4.20, Fig 4.21, or lcao: ψA ± ψB computed, with the energy levels and the shapes together (Play brings the atoms in)' },
            orbital: { type: 'string', enum: ['1s', '2pz', '2px'], desc: 'lcao: which atomic orbitals combine (the rows of Fig 4.20)' },
            combo: { type: 'string', enum: ['bonding', 'antibonding'], desc: 'lcao: ψA + ψB (default) or ψA − ψB' },
            at: { type: 'number', min: 0, desc: `lcao: Play time, s (0–${LC_PLAY}); 0 or absent: bonded` },
            molecule: { type: 'string', enum: Object.keys(MO_PAIR).concat(Object.keys(MO_DIAT)), desc: 'pair: H2, H2+, He2, He2+; second_row: one to ring' },
            labels: { type: 'boolean', desc: 'false hides the book\'s explanations' },
            chips: { type: 'boolean', desc: 'pair view: tap chips to choose H₂, H₂⁺, He₂⁺, He₂' },
            row: { type: 'string', enum: ['1s', '2pz', '2px'], desc: 'contours: the row to light (a tap selects)' }
        },
        parts: 'pair: ao_a, ao_b, sigma, sigma_star; contours: row-1s, row-2pz, row-2px; second_row: col-B2 … col-Ne2, bars; lcao: map, wave, node, bonding, antibonding',
        example: { view: 'pair' },
        validate(p) {
            const e = checkParams(this.params, p);
            if ((p.view || 'pair') === 'pair' && p.molecule && !MO_PAIR[p.molecule]) e.push('pair view: molecule is H2, H2+, He2 or He2+');
            return e;
        },
        tappable: p => p.view === 'second_row' || !!p.chips || p.view === 'contours' || p.view === 'lcao',
        animate: { param: 'at', end: p => (p.view === 'lcao' && p.at != null ? LC_PLAY : 0), label: 't' },
        act(p, a) {
            const [k, v] = a.split(':');
            if (k === 'mol') return Object.assign({}, p, { molecule: p.molecule === v && p.view === 'second_row' ? undefined : v });
            if (k === 'row') return Object.assign({}, p, { row: p.row === v ? undefined : v });
            if (k === 'mo') return Object.assign({}, p, { combo: v });
            if (k === 'orb') return Object.assign({}, p, { orbital: v });
            return null;
        },
        compute(p) { const v = p.view || 'pair'; if (v === 'lcao') return lcFacts(p); if (v === 'pair') return moPairFacts(p.molecule || 'H2'); if (v === 'second_row') return Object.keys(MO_DIAT).map(moFill); return {}; },
        readout(p) {
            const v = p.view || 'pair';
            if (v === 'lcao') { const f = lcFacts(p); return [['molecular orbital', `${f.mo} = ${f.combination}`], ['overlap S', `${num(f.overlap, 2)}${f.split ? '' : ': too far apart to bond'}`, f.split ? null : 'note'], ['between the nuclei', f.kind === 'bonding' ? 'density piles up: bonding, lower energy' : 'a node: antibonding, higher energy', f.kind === 'bonding' ? 'good' : 'bad']]; }
            if (v === 'pair') { const f = moPairFacts(p.molecule || 'H2'); return [[subs(f.molecule.replace('+', '')) + (f.molecule.endsWith('+') ? '⁺' : ''), `σ${sup(f.sigma)}${f.sigma_star ? ` σ*${sup(f.sigma_star)}` : ''}`], ['bond order', `(${f.sigma} − ${f.sigma_star}) / 2 = ${f.bond_order}`, f.bond_order > 0 ? 'good' : 'bad']]; }
            if (v === 'contours') return p.row ? [[`${p.row} + ${p.row}`, { '1s': 'σ1s: density piles up between the nuclei; σ*1s: a node between them', '2pz': 'head-on overlap along the axis: σ2pz and σ*2pz, round about the axis', '2px': 'side-by-side overlap: π2px above and below the axis; π*2px adds a node between the nuclei' }[p.row]]] : [['tap a row', 'what each combination gives']];
            if (v === 'second_row' && p.molecule && MO_DIAT[p.molecule]) { const f = moFill(p.molecule); return [[subs(f.molecule), f.configuration], ['bond order', `(${f.bonding} − ${f.antibonding}) / 2 = ${f.bond_order}`], ['magnetism', `${f.magnetic} (${f.unpaired} unpaired)`, f.unpaired ? 'note' : null]]; }
            return [];
        },
        render(p, id, label) {
            const v = p.view || 'pair';
            if (v === 'lcao') return lcaoSvg(p, id, label);
            if (v === 'pair') {
                const f = moPairFacts(p.molecule || 'H2'), W = 600, H = 420, eA = Math.ceil(f.electrons / 2), eB = f.electrons - eA;
                const bx = (x, y, n) => `<rect x="${x - 15}" y="${y - 15}" width="30" height="30" style="fill:#F6C6DC;stroke:${BK.ink}" stroke-width="1.2"/>` + (n ? tx(x, y + 8, n === 2 ? '↑↓' : '↑', { size: 18, anchor: 'middle', weight: 700 }) : '');
                const yA = 230, ys = 330, ya = 130, xA = 110, xB = 490, xM = 300;
                let s = `<rect width="${W}" height="${H}" style="fill:${BK.pale}"/>` + arrowTo(40, 380, 40, 60, BK.ink, 1.6) + `<text transform="translate(28 220) rotate(-90)" font-size="16" text-anchor="middle" style="fill:${BK.ink}">Increasing energy</text>`;
                s += `<path d="M${xA + 16},${yA} L${xM - 60},${ya} L${xM + 60},${ya} L${xB - 16},${yA} M${xA + 16},${yA} L${xM - 60},${ys} L${xM + 60},${ys} L${xB - 16},${yA}" style="fill:none;stroke:#1C8FD0" stroke-width="1.6"/>`;
                s += `<g data-figpart="${id}:ao_a">${bx(xA, yA, eA)}${tx(xA, yA + 34, 'ψA', { size: 18, anchor: 'middle' })}${tx(xA, yA - 60, 'Atomic', { size: 16, anchor: 'middle' })}${tx(xA, yA - 40, 'orbital', { size: 16, anchor: 'middle' })}</g>`;
                s += `<g data-figpart="${id}:ao_b">${bx(xB, yA, eB ? Math.min(2, eB) : 0).replace('↑<', eB === 1 ? '↓<' : '↑<')}${tx(xB, yA + 34, 'ψB', { size: 18, anchor: 'middle' })}${tx(xB, yA - 60, 'Atomic', { size: 16, anchor: 'middle' })}${tx(xB, yA - 40, 'orbital', { size: 16, anchor: 'middle' })}</g>`;
                s += `<g data-figpart="${id}:sigma_star">${bx(xM, ya, f.sigma_star)}${tx(xM + 26, ya + 6, 'σ* = ψA − ψB', { size: 18 })}${p.labels !== false ? tx(xM, ya - 66, 'Antibonding orbital: higher energy', { size: 15, anchor: 'middle' }) + tx(xM, ya - 46, 'than the atomic orbitals', { size: 15, anchor: 'middle' }) : ''}${tx(xM, ya - 24, 'Molecular orbitals', { size: 16, anchor: 'middle', weight: 700 })}</g>`;
                s += `<g data-figpart="${id}:sigma">${bx(xM, ys, f.sigma)}${tx(xM - 26, ys + 40, 'σ = ψA + ψB', { size: 17, anchor: 'end' })}${p.labels !== false ? tx(xM + 30, ys + 38, 'Bonding orbital: lower energy', { size: 15 }) + tx(xM + 30, ys + 58, 'than the atomic orbitals', { size: 15 }) : ''}</g>`;
                s += tx(W - 12, 24, `${f.molecule.replace(/2/, '₂').replace('+', '⁺')}: bond order ${f.bond_order}`, { size: 17, anchor: 'end', weight: 700, color: f.bond_order > 0 ? C.green : C.plus });
                if (p.chips) s += chipRow(60, 386, Object.keys(MO_PAIR).map(k => [`mol:${k}`, k.replace(/2/, '₂').replace('+', '⁺'), f.molecule === k]));
                return svgWrap(id, W, H, s, label || 'Formation of bonding and antibonding molecular orbitals');
            }
            if (v === 'contours') {
                const W = 720, rowH = 170, H = 3 * rowH + 20;
                let s = '';
                [['1s', '1s_1s', 'σ1s', 'σ*1s', 'σ1s', 'σ*1s'], ['2pz', '2pz_2pz', 'σ2pz', 'σ*2pz', 'σ2pz', 'σ*2pz'], ['2px', '2px_2px', 'π2px', 'π*2px', 'π2px', 'π*2px']].forEach(([n, ao, b, a, bl, al], r) => {
                    const y = 20 + r * rowH + 70;
                    let g = tx(10, y - 56, `(${'abc'[r]}) ${n} + ${n}`, { size: 19, weight: 700 }) + moShape(ao, 130, y) + tx(130, y + 72, `${n}  +  ${n}`, { size: 17, anchor: 'middle', color: C.pencil });
                    g += arrowTo(240, y - 10, 300, y - 40, BK.ink, 1.4) + arrowTo(240, y + 10, 300, y + 40, BK.ink, 1.4);
                    g += moShape(a, 410, y - 32, 0.8) + tx(500, y - 26, `${al}: antibonding`, { size: 18 });
                    g += moShape(b, 410, y + 40, 0.8) + tx(500, y + 46, `${bl}: bonding`, { size: 18 });
                    s += `<g data-figpart="${id}:row-${n}" data-act="row:${n}" tabindex="0" role="button" aria-label="${n} row" style="cursor:pointer"${p.row && p.row !== n ? ' opacity="0.25"' : ''}><rect x="0" y="${y - 80}" width="${W}" height="${rowH}" style="fill:transparent"/>${g}</g>`;
                });
                return svgWrap(id, W, H, s, label || 'Contours of bonding and antibonding molecular orbitals');
            }
            // Fig 4.21: B₂ … Ne₂
            const keys = Object.keys(MO_DIAT), W = 1000, colW = 124, H = 640, levY = [404, 352, 292, 238, 168, 104];
            let s = `<rect width="${W}" height="${H}" style="fill:#FCE7D6"/>`;
            const groups = [[keys.slice(0, 3), 'light', 130], [keys.slice(3), 'heavy', 616]];
            groups.forEach(([ks, kind, gx]) => {
                MO_ORDER[kind].forEach(([name], i) => { s += tx(gx - 12, levY[i] + 7, name, { size: 18, anchor: 'end' }); });
                ks.forEach((k, c) => {
                    const f = moFill(k), x0 = gx + c * colW, sel = p.molecule === k;
                    let g = `<rect x="${x0}" y="20" width="${colW - 8}" height="${H - 30}" rx="6" style="fill:${sel ? 'rgba(255,190,40,.18)' : 'transparent'};stroke:${sel ? C.val : 'transparent'}" stroke-width="2"/>` + tx(x0 + colW / 2 - 4, 46, subs(k), { size: 20, anchor: 'middle', weight: 700 });
                    f.occupancy.forEach((o, i) => {
                        const bw = 36, tot = o.deg * bw, xs = x0 + (colW - 8 - tot) / 2;
                        o.boxes.forEach((n, j) => { g += `<rect x="${xs + j * bw}" y="${levY[i] - 16}" width="${bw}" height="32" style="fill:#F6C6DC;stroke:${BK.ink}" stroke-width="1.1"/>` + (n ? tx(xs + j * bw + bw / 2, levY[i] + 8, n === 2 ? '↑↓' : '↑', { size: 19, anchor: 'middle', weight: 700 }) : ''); });
                    });
                    // bars: bond energy (yellow) and bond length (red), to one scale (the book's 0–900 axis)
                    const base = 560, sc = 110 / 945;
                    if (f.bond_energy) g += `<rect x="${x0 + 18}" y="${base - f.bond_energy * sc}" width="34" height="${f.bond_energy * sc}" style="fill:#F8E71C;stroke:${BK.ink}" stroke-width="1"/>` + tx(x0 + 35, base - f.bond_energy * sc - 4, String(f.bond_energy), { size: 16, anchor: 'middle' });
                    if (f.bond_length) g += `<rect x="${x0 + 58}" y="${base - f.bond_length * sc * 2.6}" width="34" height="${f.bond_length * sc * 2.6}" style="fill:#F28B6E;stroke:${BK.ink}" stroke-width="1"/>` + tx(x0 + 75, base - f.bond_length * sc * 2.6 - 4, String(f.bond_length), { size: 16, anchor: 'middle' });
                    if (!f.bond_energy) g += tx(x0 + colW / 2 - 4, base - 20, 'not formed', { size: 14, anchor: 'middle', color: C.plus });
                    g += tx(x0 + colW / 2 - 4, base + 26, `order ${f.bond_order}`, { size: 18, anchor: 'middle', weight: 700 }) + tx(x0 + colW / 2 - 4, base + 50, f.magnetic, { size: 15.5, anchor: 'middle', color: f.unpaired ? C.plus : C.pencil });
                    s += `<g data-figpart="${id}:col-${k}" data-act="mol:${k}" tabindex="0" role="button" aria-label="${k}" style="cursor:pointer">${g}</g>`;
                });
            });
            s += `<g data-figpart="${id}:bars">${tx(14, 470, 'bond energy', { size: 16, color: '#8A7A00' })}${tx(14, 490, '/ kJ mol⁻¹', { size: 14, color: '#8A7A00' })}${tx(14, 514, 'bond length', { size: 16, color: '#C0392B' })}${tx(14, 534, '/ pm', { size: 14, color: '#C0392B' })}</g>`;
            return svgWrap(id, W, H, s, label || 'MO occupancy and molecular properties for B₂ through Ne₂');
        }
    });

    /* ---------------------------------------------------------------- tool: h_bond (Fig 4.22) */
    function hexRing(cx, cy, r, inner = true) {
        const P = [0, 1, 2, 3, 4, 5].map(i => [cx + r * Math.cos(Math.PI / 6 + i * Math.PI / 3), cy + r * Math.sin(Math.PI / 6 + i * Math.PI / 3)]);
        let s = `<path d="M${P.map(q => q.map(v => num(v, 1)).join(',')).join(' L')} Z" style="fill:none;stroke:${BK.ink}" stroke-width="2"/>`;
        if (inner) [0, 2, 4].forEach(i => { const a = P[i], b = P[(i + 1) % 6], k = 0.8; s += line(cx + (a[0] - cx) * k, cy + (a[1] - cy) * k, cx + (b[0] - cx) * k, cy + (b[1] - cy) * k, BK.ink, 2); });
        return { s, P };
    }
    // a nitrophenol: ring, OH at vertex `oh`, NO₂ at vertex `no`; returns the svg and the H and O positions
    function nitrophenol(id, cx, cy, ohV, noV, tag) {
        const r = 58, ring = hexRing(cx, cy, r), P = ring.P;
        let s = ring.s;
        const out = (i, d) => { const a = Math.atan2(P[i][1] - cy, P[i][0] - cx); return [P[i][0] + d * Math.cos(a), P[i][1] + d * Math.sin(a), a]; };
        const [ox, oy, aO] = out(ohV, 52), [nx, ny, aN] = out(noV, 52);
        s += line(P[ohV][0], P[ohV][1], ox - 12 * Math.cos(aO), oy - 12 * Math.sin(aO), BK.ink, 2) + tx(ox, oy + 8, 'O', { size: 22, anchor: 'middle' });
        s += line(P[noV][0], P[noV][1], nx - 12 * Math.cos(aN), ny - 12 * Math.sin(aN), BK.ink, 2) + tx(nx, ny + 8, 'N', { size: 22, anchor: 'middle' });
        return { s, O: [ox, oy, aO], N: [nx, ny, aN] };
    }
    F.register('h_bond', {
        title: 'Hydrogen bonds: intramolecular (o-nitrophenol), intermolecular (p-nitrophenol, HF)',
        use_when: 'NCERT §4.9, Fig 4.22: an H atom between two strongly electronegative atoms (F, O, N). In o-nitrophenol '
            + 'the H bond is inside one molecule; in p-nitrophenol it joins molecules; in HF it makes zig-zag chains.',
        subjects: ['Chemistry'],
        params: { view: { type: 'string', enum: ['ortho', 'para', 'hf'], desc: 'o-nitrophenol (Fig 4.22, default), p-nitrophenol, HF chain' },
                  chips: { type: 'boolean', desc: 'tap chips to switch between the three' } },
        parts: 'h_bond, ring, oh, no2',
        tappable: p => !!p.chips,
        act(p, a) { const [k, v] = a.split(':'); return k === 'view' ? Object.assign({}, p, { view: v }) : null; },
        example: { view: 'ortho' },
        validate(p) { return checkParams(this.params, p); },
        compute(p) { return { view: p.view || 'ortho', kind: (p.view || 'ortho') === 'ortho' ? 'intramolecular' : 'intermolecular' }; },
        readout(p) {
            const v = p.view || 'ortho';
            return [['H bond', v === 'ortho' ? 'intramolecular: within one molecule' : 'intermolecular: between molecules'],
                    ['effect', v === 'ortho' ? 'molecules stay apart: o-nitrophenol is more volatile than p-nitrophenol' : v === 'para' ? 'molecules are held together: higher boiling point' : 'HF molecules link into chains: HF boils far above HCl']];
        },
        render(p, id, label) {
            const v = p.view || 'ortho', dot = (x1, y1, x2, y2) => line(x1, y1, x2, y2, C.plus, 2.4, '3 6');
            const chips = W => (p.chips ? chipRow(12, 8, [['view:ortho', 'o-nitrophenol', v === 'ortho'], ['view:para', 'p-nitrophenol', v === 'para'], ['view:hf', 'HF', v === 'hf']]) : '');
            if (v === 'hf') {
                const W = 640, H = 220;
                let s = '';
                for (let i = 0; i < 4; i++) {
                    const x = 60 + i * 150, up = i % 2 === 0, yH = up ? 80 : 140, yF = up ? 140 : 80;
                    s += tx(x, yH + 8, 'H', { size: 24, anchor: 'middle' }) + tx(x + 60, yF + 8, 'F', { size: 24, anchor: 'middle' }) + line(x + 12, yH + (up ? 8 : -8), x + 46, yF + (up ? -10 : 10), BK.ink, 2.2);
                    s += tx(x - 2, yH - 14, 'δ+', { size: 15, anchor: 'middle', color: C.plus }) + tx(x + 62, yF + (up ? 32 : -18), 'δ−', { size: 15, anchor: 'middle', color: C.minusC });
                    if (i < 3) s += `<g data-figpart="${id}:h_bond">${dot(x + 78, yF + (up ? -4 : 4), x + 138, yF + (up ? -52 : 52))}</g>`;
                }
                s += tx(W / 2, H - 14, 'hydrogen bonds (dotted) link HF molecules into zig-zag chains', { size: 16, anchor: 'middle', color: C.pencil });
                s += chips(W); return svgWrap(id, W, H, s, label || 'Intermolecular hydrogen bonding in HF');
            }
            if (v === 'para') {
                const W = 760, H = 300;
                let s = '';
                [[150, 150], [520, 150]].forEach(([cx, cy], k) => {
                    const m = nitrophenol(id, cx, cy, 0, 3);
                    s += `<g data-figpart="${id}:ring">${m.s}</g>`;
                    const [ox, oy] = m.O, [nx, ny] = m.N;
                    s += `<g data-figpart="${id}:oh">${line(ox + 12, oy, ox + 40, oy, BK.ink, 2)}${tx(ox + 52, oy + 8, 'H', { size: 22, anchor: 'middle' })}</g>`;
                    s += `<g data-figpart="${id}:no2">${line(nx - 8, ny - 12, nx - 26, ny - 44, BK.ink, 2)}${line(nx - 2, ny - 14, nx - 20, ny - 46, BK.ink, 2)}${tx(nx - 28, ny - 52, 'O', { size: 22, anchor: 'middle' })}${line(nx - 8, ny + 12, nx - 26, ny + 44, BK.ink, 2)}${tx(nx - 30, ny + 62, 'O', { size: 22, anchor: 'middle' })}${tx(nx - 12, ny - 30, '+', { size: 15, color: C.plus })}${tx(nx - 46, ny + 70, '−', { size: 17, color: C.minusC })}</g>`;
                });
                s += `<g data-figpart="${id}:h_bond">${dot(150 + 58 * Math.cos(Math.PI / 6) + 52 * Math.cos(Math.PI / 6) + 64, 150 + 58 * Math.sin(Math.PI / 6) + 26, 520 - 58 - 52 - 30, 150 + 34)}</g>`;
                s += tx(W / 2, H - 12, 'p-nitrophenol: the H bond joins two molecules (intermolecular)', { size: 16, anchor: 'middle', color: C.pencil });
                s += chips(W); return svgWrap(id, W, H, s, label || 'Intermolecular hydrogen bonding in p-nitrophenol');
            }
            // Fig 4.22: o-nitrophenol; ring on the left, NO₂ at the upper right vertex, OH at the lower right one
            const W = 420, H = 340, cx = 140, cy = 175, r = 58, ring = hexRing(cx, cy, r), P = ring.P;
            let s = `<g data-figpart="${id}:ring">${ring.s}</g>`;
            const vN = P[5], vO = P[0];
            const N = [vN[0] + 56, vN[1] - 30], O1 = [N[0], N[1] - 64], O2 = [N[0] + 50, N[1] + 40], Oh = [vO[0] + 56, vO[1] + 30], Hh = [Oh[0] + 48, Oh[1] - 24];
            s += `<g data-figpart="${id}:no2">${line(vN[0], vN[1], N[0] - 12, N[1] + 6, BK.ink, 2)}${tx(N[0], N[1] + 8, 'N', { size: 22, anchor: 'middle' })}`
                + `${line(N[0] - 4, N[1] - 14, O1[0] - 4, O1[1] + 14, BK.ink, 2)}${line(N[0] + 4, N[1] - 14, O1[0] + 4, O1[1] + 14, BK.ink, 2)}${tx(O1[0], O1[1] + 6, 'O', { size: 22, anchor: 'middle' })}`
                + `${arrowTo(N[0] + 10, N[1] + 8, O2[0] - 10, O2[1] - 10, BK.ink, 2, 9)}${tx(O2[0] + 4, O2[1] + 10, 'O', { size: 22, anchor: 'middle' })}</g>`;
            s += `<g data-figpart="${id}:oh">${line(vO[0], vO[1], Oh[0] - 12, Oh[1] - 6, BK.ink, 2)}${tx(Oh[0], Oh[1] + 8, 'O', { size: 22, anchor: 'middle' })}${line(Oh[0] + 12, Oh[1] - 6, Hh[0] - 10, Hh[1] + 4, BK.ink, 2)}${tx(Hh[0], Hh[1] + 8, 'H', { size: 22, anchor: 'middle' })}</g>`;
            s += `<g data-figpart="${id}:h_bond">${dot(Hh[0] + 2, Hh[1] - 14, O2[0] + 4, O2[1] + 16)}</g>`;
            s += tx(W / 2, H - 12, 'o-nitrophenol: the H bond stays inside the molecule', { size: 15, anchor: 'middle', color: C.pencil });
            s += chips(W); return svgWrap(id, W, H, s, label || 'Intramolecular hydrogen bonding in o-nitrophenol');
        }
    });

    /* ================================================================ Chapter 5: thermodynamics
       thermo_system     system and surroundings; open, closed, isolated, adiabatic and heat-conducting walls (Figs 5.1–5.4)
       pv_work           pressure–volume work on compression: one step, several steps, reversible (Fig 5.5)
       gas_box           a gas at V and T, then split: extensive and intensive properties (Fig 5.6)
       calorimeter       bomb calorimeter (ΔU, Fig 5.7) and constant-pressure coffee-cup calorimeter (ΔH, Fig 5.8)
       enthalpy_diagram  Born–Haber cycle for NaCl (Fig 5.9); exothermic and endothermic reactions (Fig 5.10)
       gas_mixing        two gases diffusing into each other: ΔH = 0, entropy rises (Fig 5.11) */
    const TH = { R: 8.314, water_c: 4.184 };
    // the book's green "surroundings" blob around a system
    function blob(cx, cy, rx, ry, id) {
        const N = 28, pts = [];
        for (let i = 0; i < N; i++) { const a = i / N * 2 * Math.PI, wob = 1 + 0.06 * Math.sin(5 * a + 1) + 0.04 * Math.sin(9 * a + 2); pts.push([cx + rx * wob * Math.cos(a), cy + ry * wob * Math.sin(a)]); }
        const d = pts.map((q, i) => { const n = pts[(i + 1) % N], m = [(q[0] + n[0]) / 2, (q[1] + n[1]) / 2]; return `${i ? '' : `M${num(m[0], 1)},${num(m[1], 1)} `}Q${num(n[0], 1)},${num(n[1], 1)} ${num((n[0] + pts[(i + 2) % N][0]) / 2, 1)},${num((n[1] + pts[(i + 2) % N][1]) / 2, 1)}`; }).join(' ');
        return `<defs><radialGradient id="${id}-sur" cx="50%" cy="45%" r="60%"><stop offset="0" stop-color="#E9F6D8"/><stop offset="0.7" stop-color="#B9DE8E"/><stop offset="1" stop-color="#7DBB55"/></radialGradient></defs><path d="${d} Z" style="fill:url(#${id}-sur);stroke:#5E9A3C" stroke-width="1.2"/>`;
    }
    // a beaker as a cylinder; lid for closed, thick insulation for isolated and adiabatic walls
    function beaker(id, cx, top, w, h, o = {}) {
        const ry = w * 0.16, bot = top + h, x0 = cx - w / 2;
        const fillY = top + h * (o.level != null ? 1 - o.level : 0.45);
        let s = `<defs><linearGradient id="${id}-gl" x1="0" x2="1"><stop offset="0" stop-color="#2E5FAE" stop-opacity=".55"/><stop offset=".5" stop-color="#9FC3EE" stop-opacity=".35"/><stop offset="1" stop-color="#2E5FAE" stop-opacity=".6"/></linearGradient>`
            + `<linearGradient id="${id}-liq" x1="0" x2="1"><stop offset="0" stop-color="${o.hot ? '#B4232A' : '#1F4FA0'}"/><stop offset=".5" stop-color="${o.hot ? '#E8455A' : '#4A86D8'}"/><stop offset="1" stop-color="${o.hot ? '#B4232A' : '#1F4FA0'}"/></linearGradient></defs>`;
        if (o.insulated) s += `<rect x="${x0 - 12}" y="${top - 6}" width="${w + 24}" height="${h + ry + 12}" rx="14" style="fill:#F5E6C8;stroke:#8A6D3B" stroke-width="2"/>` + `<rect x="${x0 - 12}" y="${top - 6}" width="${w + 24}" height="${h + ry + 12}" rx="14" style="fill:url(#${id}-hatch)"/>`
            + `<defs><pattern id="${id}-hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" style="stroke:#C9A86A" stroke-width="2"/></pattern></defs>`;
        s += `<path d="M${x0},${fillY} L${x0},${bot} A${w / 2},${ry} 0 0 0 ${x0 + w},${bot} L${x0 + w},${fillY} Z" style="fill:url(#${id}-liq)"/>`;
        s += `<ellipse cx="${cx}" cy="${fillY}" rx="${w / 2}" ry="${ry}" style="fill:${o.hot ? '#F07C8A' : '#6FA3E6'};stroke:#1F4FA0" stroke-width="1"/>`;
        s += `<path d="M${x0},${top} L${x0},${bot} A${w / 2},${ry} 0 0 0 ${x0 + w},${bot} L${x0 + w},${top}" style="fill:url(#${id}-gl);stroke:#1E3F7A" stroke-width="1.6"/>`;
        s += `<ellipse cx="${cx}" cy="${top}" rx="${w / 2}" ry="${ry}" style="fill:${o.lid ? '#2F7DD1' : 'rgba(255,255,255,.25)'};stroke:#1E3F7A" stroke-width="1.6"/>`;
        return s;
    }
    // a white block arrow across the wall; blocked = a red cross on it
    function blockArrow(x1, y1, x2, y2, label, blocked) {
        const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1), c = Math.cos(a), s0 = Math.sin(a), hw = 8, hh = 16, hl = 16;
        const P = (u, v) => `${num(x1 + u * c - v * s0, 1)},${num(y1 + u * s0 + v * c, 1)}`;
        let s = `<path d="M${P(0, 0)} L${P(hl, -hh)} L${P(hl, -hw)} L${P(L - hl, -hw)} L${P(L - hl, -hh)} L${P(L, 0)} L${P(L - hl, hh)} L${P(L - hl, hw)} L${P(hl, hw)} L${P(hl, hh)} Z" style="fill:#FFFFFF;stroke:#2B3550" stroke-width="1.4"/>`;
        if (blocked) { const mx = x1 + c * L * 0.55, my = y1 + s0 * L * 0.55; s += line(mx - 10, my - 10, mx + 10, my + 10, C.plus, 3.2) + line(mx - 10, my + 10, mx + 10, my - 10, C.plus, 3.2); }
        if (label) s += tx(x2 + (c >= 0 ? 8 : -8), y2 + 6, label, { size: 17, anchor: c >= 0 ? 'start' : 'end', color: '#1E2747', weight: 700 });
        return s;
    }
    const SYS = {
        surroundings: { name: 'system and surroundings', matter: null, heat: null, work: null },
        open: { name: 'open system', matter: true, heat: true, work: true },
        closed: { name: 'closed system', matter: false, heat: true, work: true, lid: true },
        isolated: { name: 'isolated system', matter: false, heat: false, work: false, lid: true, insulated: true },
        adiabatic: { name: 'adiabatic system', matter: false, heat: false, work: true, lid: true, insulated: true },
        diathermic: { name: 'closed system with conducting walls', matter: false, heat: true, work: true, lid: true }
    };
    function sysFacts(p) {
        const k = p.kind || 'surroundings', S = SYS[k];
        const q = S.heat === false ? 0 : (p.q || 0), w = S.work === false ? 0 : (p.w || 0), dU = q + w;
        return { kind: k, name: S.name, exchanges: { matter: !!S.matter, heat: !!S.heat, work: !!S.work }, q_J: q, w_J: w, dU_J: dU,
                 water_g: 100, dT_K: +(dU / (100 * TH.water_c)).toFixed(2), T_K: +(298.15 + dU / (100 * TH.water_c)).toFixed(2) };
    }
    F.register('thermo_system', {
        title: 'System and surroundings: open, closed, isolated, adiabatic and conducting walls',
        use_when: 'NCERT §5.1, Figs 5.1–5.4: what the boundary lets through (matter, heat, work). Give heat q and work w to see '
            + 'the first law ΔU = q + w and the temperature of 100 g of water rise; an adiabatic wall forces q = 0, an isolated '
            + 'system allows neither.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            kind: { type: 'string', enum: Object.keys(SYS), desc: 'surroundings (Fig 5.1, default), open / closed / isolated (Fig 5.2), adiabatic (5.3), diathermic (5.4)' },
            q: { type: 'number', min: -4000, max: 4000, desc: 'heat given to the system, J (sliders)' },
            w: { type: 'number', min: -4000, max: 4000, desc: 'work done on the system, J' }
        },
        parts: 'system, surroundings, boundary, matter, heat, work',
        example: { kind: 'closed' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) {
            const S = SYS[p.kind || 'surroundings'], c = [];
            if (p.q != null && S.heat !== false) c.push({ param: 'q', label: 'heat q', min: -4000, max: 4000, step: 100, unit: 'J' });
            if (p.w != null && S.work !== false) c.push({ param: 'w', label: 'work w', min: -4000, max: 4000, step: 100, unit: 'J' });
            return c;
        },
        compute: sysFacts,
        readout(p) {
            const f = sysFacts(p);
            if (p.q == null && p.w == null) return [];
            return [['ΔU = q + w', `${minus(String(f.q_J))} + ${minus(String(f.w_J))} = ${minus(String(f.dU_J))} J`], ['100 g of water', `ΔT = ${minus(String(f.dT_K))} K, T = ${f.T_K} K`],
                    ['the wall lets through', ['matter', 'heat', 'work'].filter(k => f.exchanges[k]).join(', ') || 'nothing']];
        },
        render(p, id, label) {
            const k = p.kind || 'surroundings', S = SYS[k], f = sysFacts(p), W = 440, H = 340, cx = 190, top = 120;
            let s = `<g data-figpart="${id}:surroundings">${blob(205, 175, 175, 150, id)}${tx(cx, 52, 'Surroundings', { size: 19, anchor: 'middle', color: '#1E2747' })}</g>`;
            s += `<g data-figpart="${id}:system">${beaker(id, cx, top, 130, 140, { lid: S.lid, insulated: S.insulated, hot: (k === 'adiabatic' || k === 'diathermic') || f.dU_J > 0 })}${tx(cx, top + 120, 'System', { size: 19, anchor: 'middle', color: '#FFFFFF', weight: 700 })}</g>`;
            const ex = [];
            if (k !== 'surroundings') {
                if (S.matter != null) ex.push(['matter', 'Matter', !S.matter]);
                ex.push(['heat', S.heat ? 'Heat' : 'q = 0', !S.heat]);
                if (k !== 'diathermic') ex.push(['work', 'Work', !S.work]);
            }
            ex.forEach(([key, t, blocked], i) => {
                const y = top + 30 + i * 46;
                s += `<g data-figpart="${id}:${key}">${blockArrow(cx + 30, y, cx + 120, y, t, blocked)}</g>`;
            });
            if (p.q != null || p.w != null) s += tx(W - 10, H - 12, `ΔU = ${minus(String(f.dU_J))} J, T = ${f.T_K} K`, { size: 17, anchor: 'end', weight: 700, color: C.val });
            return svgWrap(id, W, H, s, label || S.name);
        }
    });

    /* ---------------------------------------------------------------- tool: pv_work (Fig 5.5) */
    // the external pressure at volume V during the compression: one step (the final pressure from the start), N equal
    // steps (each step's end pressure), or reversible (always just above the gas pressure, pex = pin + dp)
    function pvPex(mode, N, Vi, Vf, V, pOf) {
        if (mode === 'reversible') return pOf(V);
        if (mode === 'single') return pOf(Vf);
        const dV = (Vi - Vf) / N, k = Math.min(N, Math.max(1, Math.ceil((Vi - V) / dV - 1e-9)));
        return pOf(Vi - k * dV);
    }
    function pvFacts(p) {
        const n = 1, T = 298.15, R = 0.08314, Vi = p.Vi || 20, Vf = p.Vf || 10, mode = p.mode || 'single', k = p.steps || 3;
        const pOf = V => n * R * T / V, N = mode === 'single' ? 1 : k;
        const workTo = V => {          // L bar of work done on the gas from Vi down to V
            if (mode === 'reversible') return n * R * T * Math.log(Vi / V);
            const dV = (Vi - Vf) / N; let w = 0;
            for (let i = 1; i <= N; i++) { const hi = Vi - (i - 1) * dV, lo = Vi - i * dV; if (V >= hi) break; w += pOf(lo) * (hi - Math.max(lo, V)); }
            return w;
        };
        const w = workTo(Vf), wrev = -n * R * T * Math.log(Vf / Vi);
        const out = { mode, steps: mode === 'steps' ? k : mode === 'single' ? 1 : 'infinite', Vi_L: Vi, Vf_L: Vf, p_final_bar: +pOf(Vf).toFixed(3), work_J: Math.round(w * 100), reversible_work_J: Math.round(wrev * 100) };
        if (p.pushed != null) {
            const V = Math.max(Vf, Vi - p.pushed);
            Object.assign(out, { V_L: +V.toFixed(2), p_gas_bar: +pOf(V).toFixed(3), p_ex_bar: +pvPex(mode, N, Vi, Vf, V, pOf).toFixed(3), work_so_far_J: Math.round(workTo(V) * 100), done: V <= Vf + 1e-9 });
        }
        return out;
    }
    const PV_MODES = [['single', 'one step'], ['steps', '3 steps'], ['reversible', 'reversible']];
    F.register('pv_work', {
        title: 'Pressure–volume work on a gas compressed in a cylinder',
        use_when: 'NCERT §5.2.1, Fig 5.5: work done on 1 mol of ideal gas (298 K) compressed from Vi to Vf. One step against a '
            + 'constant pex: w = −pex ΔV, the shaded rectangle. More steps, less work; infinitely many (reversible): '
            + 'w = −nRT ln(Vf/Vi), the area under the isotherm. With pushed, slide the piston in and watch the area fill.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            mode: { type: 'string', enum: ['single', 'steps', 'reversible'], desc: 'one step (Fig 5.5(a), default), several steps, reversible' },
            steps: { type: 'number', min: 1, max: 30, desc: 'number of steps (mode steps)' },
            Vi: { type: 'number', min: 5, max: 24, desc: 'initial volume, L (default 20)' },
            Vf: { type: 'number', min: 2, max: 20, desc: 'final volume, L (default 10)' },
            isotherm: { type: 'boolean', desc: 'draw the isotherm pV = nRT (default: not in one-step mode)' },
            pushed: { type: 'number', min: 0, max: 22, desc: 'how far the piston has been pushed in, L (a slider): the area fills as it moves' },
            chips: { type: 'boolean', desc: 'tap chips: one step, 3 steps, reversible' }
        },
        parts: 'area, isotherm, cylinder, piston, axes, now',
        example: { mode: 'single' },
        validate(p) { const e = checkParams(this.params, p); if ((p.Vf || 10) >= (p.Vi || 20)) e.push('compression: Vf must be below Vi'); return e; },
        controls(p) {
            const c = [];
            if (p.pushed != null) c.push({ param: 'pushed', label: 'push the piston', min: 0, max: (p.Vi || 20) - (p.Vf || 10), step: 0.25, unit: 'L' });
            if (p.mode === 'steps') c.push({ param: 'steps', label: 'steps', min: 1, max: 30, step: 1 });
            return c;
        },
        tappable: p => !!p.chips,
        act(p, a) { const [k, v] = a.split(':'); return k === 'mode' ? Object.assign({}, p, { mode: v }, v === 'steps' && !p.steps ? { steps: 3 } : {}) : null; },
        compute: pvFacts,
        readout(p) {
            const f = pvFacts(p);
            if (p.pushed == null) return [['work done on the gas', `${f.work_J} J`], ['reversible (the least)', `${f.reversible_work_J} J`], ['pex at the end', `${f.p_final_bar} bar`]];
            return [['gas volume', `${num(f.V_L, 2)} L`], ['pressure: outside vs inside', `pex ${num(f.p_ex_bar, 2)} bar, gas ${num(f.p_gas_bar, 2)} bar`],
                    ['work done on the gas so far', `${f.work_so_far_J} J`, f.done ? 'good' : null], [f.done ? 'total' : 'at the end it will be', `${f.work_J} J (reversible, the least: ${f.reversible_work_J} J)`]];
        },
        render(p, id, label) {
            const f = pvFacts(p), live = p.pushed != null, top = p.chips ? 44 : 0, W = 560, H = 520 + top, x0 = 90, y0 = 250 + top, w = 420, h = 210, Vmax = 24, pmax = 3;
            const X = V => x0 + V / Vmax * w, Y = q => y0 - q / pmax * h, R = 0.08314, T = 298.15, pOf = V => R * T / V;
            const Vnow = live ? f.V_L : f.Vf_L, N = f.mode === 'single' ? 1 : f.steps;
            let s = '';
            let a = '', ghost = '';
            const rect = (lo, hi, q, style) => `<rect x="${num(X(lo), 1)}" y="${num(Y(q), 1)}" width="${num(X(hi) - X(lo), 1)}" height="${num(y0 - Y(q), 1)}" style="${style}"/>`;
            const FILL = 'fill:rgba(46,160,90,.28);stroke:#2E8B57;stroke-width:1', GHOST = 'fill:none;stroke:#2E8B57;stroke-width:1;stroke-dasharray:4 3';
            if (f.mode === 'reversible') {
                const poly = (lo, hi) => { const pts = []; for (let V = lo; V <= hi + 1e-9; V += 0.25) pts.push(`${num(X(V), 1)},${num(Y(pOf(V)), 1)}`); pts.push(`${num(X(hi), 1)},${num(Y(pOf(hi)), 1)}`); return `M${num(X(lo), 1)},${y0} L${pts.join(' L')} L${num(X(hi), 1)},${y0} Z`; };
                a = `<path d="${poly(Vnow, f.Vi_L)}" style="${FILL}"/>`; if (live && Vnow > f.Vf_L) ghost = `<path d="${poly(f.Vf_L, f.Vi_L)}" style="${GHOST}"/>`;
            } else {
                const dV = (f.Vi_L - f.Vf_L) / N;
                for (let i = 1; i <= N; i++) { const hi = f.Vi_L - (i - 1) * dV, lo = f.Vi_L - i * dV, q = pOf(lo); ghost += live ? rect(lo, hi, q, GHOST) : ''; if (Vnow < hi) a += rect(Math.max(lo, Vnow), hi, q, FILL + (live ? '' : ';stroke-dasharray:4 3')); }
            }
            s += ghost + `<g data-figpart="${id}:area">${a}</g>`;
            if (p.isotherm || f.mode !== 'single' || live) { const pts = []; for (let V = 6; V <= Vmax; V += 0.25) pts.push(`${num(X(V), 1)},${num(Y(pOf(V)), 1)}`); s += `<g data-figpart="${id}:isotherm"><polyline points="${pts.join(' ')}" style="fill:none;stroke:${C.plus}" stroke-width="2"/>${tx(X(22), Y(pOf(22)) - 10, 'gas: pV = nRT', { size: 15, anchor: 'middle', color: C.plus })}</g>`; }
            let ax = line(x0, y0, x0 + w, y0, BK.ink, 1.6) + line(x0, y0, x0, y0 - h - 10, BK.ink, 1.6);
            ax += `<text transform="translate(${x0 - 58} ${y0 - h / 2 - 20}) rotate(-90)" font-size="19" text-anchor="middle" style="fill:${BK.ink}">Pressure, p</text>` + tx(x0 + w, y0 + 50, 'Volume, V →', { size: 19, anchor: 'end' });
            ax += txs(X(f.Vf_L) - 6, y0 + 26, 'V', 'f', { size: 19, anchor: 'middle' }) + txs(X(f.Vi_L) - 6, y0 + 26, 'V', 'i', { size: 19, anchor: 'middle' });
            if (f.mode === 'single' && !live) { const pe = Y(pOf(f.Vf_L)); ax += line(x0, pe, X(f.Vi_L) + 30, pe, BK.ink, 1.4) + txs(x0 - 40, pe + 6, 'p', 'ex', { size: 19 }) + `<text x="${num((X(f.Vf_L) + X(f.Vi_L)) / 2, 1)}" y="${num((pe + y0) / 2 + 6, 1)}" font-size="19" text-anchor="middle" style="fill:${BK.ink}">Area = p<tspan dy="5" font-size="13">ex</tspan><tspan dy="-5"> ΔV</tspan></text>`; }
            s += `<g data-figpart="${id}:axes">${ax}</g>`;
            if (live) {      // where the gas is now: its own pressure on the isotherm, and the outside pressure pushing
                const pg = Y(f.p_gas_bar), pe = Y(f.p_ex_bar);
                s += `<g data-figpart="${id}:now">${line(X(Vnow), y0, X(Vnow), 400 + top - 40, C.val, 1.4, '5 4')}${line(x0, pe, X(Vnow), pe, '#1E7B4E', 2)}${txs(x0 - 40, pe + 6, 'p', 'ex', { size: 19, color: '#1E7B4E' })}`
                    + `${circle(X(Vnow), pe, 6, '#1E7B4E')}${circle(X(Vnow), pg, 6, C.plus)}${tx(X(Vnow) + 10, pg - 8, 'gas', { size: 15, color: C.plus, weight: 700 })}</g>`;
                s += tx(x0 + 10, top + 20, f.done ? `pex = p of the gas: the piston stops.` : `pex > p of the gas: the piston moves in`, { size: 16, weight: 700, color: f.done ? C.green : '#1E7B4E' });
            }
            s += line(X(f.Vf_L), y0, X(f.Vf_L), H - 40, BK.ink, 1, '3 4') + line(X(f.Vi_L), y0, X(f.Vi_L), H - 40, BK.ink, 1, '3 4');
            // the cylinder: gas from the closed end to the piston; the piston's starting place dashed
            const cy = 400 + top, r = 40, xc0 = X(0) + 20;
            const cyl = (x1, x2, fill) => `<rect x="${x1}" y="${cy - r}" width="${x2 - x1}" height="${2 * r}" style="fill:${fill};stroke:#2B3550" stroke-width="1.4"/>`;
            let c = cyl(xc0, X(Vmax) + 10, 'rgba(255,255,255,.6)') + cyl(xc0, X(Vnow), '#7FD3D3') + `<ellipse cx="${xc0}" cy="${cy}" rx="14" ry="${r}" style="fill:#3DB3B3;stroke:#2B3550" stroke-width="1.4"/>`;
            c += `<rect x="${X(f.Vi_L) - 10}" y="${cy - r}" width="20" height="${2 * r}" style="fill:none;stroke:#2B3550" stroke-width="1.2" stroke-dasharray="4 3"/>`;
            s += `<g data-figpart="${id}:cylinder">${c}</g>`;
            s += `<g data-figpart="${id}:piston"><rect x="${X(Vnow) - 6}" y="${cy - r}" width="20" height="${2 * r}" style="fill:#4A4F5C"/><rect x="${X(Vnow) + 14}" y="${cy - 8}" width="70" height="16" style="fill:#4A4F5C"/>${arrowTo(X(Vnow) + 150, cy, X(Vnow) + 92, cy, '#1E7B4E', 8, 18)}${txs(X(Vnow) + 104, cy - 20, 'p', 'ex', { size: 19 })}</g>`;
            if (Vnow < f.Vi_L - 0.2) s += dblArrow(X(Vnow), H - 32, X(f.Vi_L), H - 32, BK.ink, 1.4) + tx((X(Vnow) + X(f.Vi_L)) / 2, H - 10, 'l', { size: 18, anchor: 'middle' });
            const wNow = live ? f.work_so_far_J : f.work_J;
            s += tx(W - 10, top + 24 + (live ? 22 : 0), `w = ${wNow} J${f.mode === 'steps' ? ` (${f.steps} steps)` : f.mode === 'reversible' ? ' (reversible)' : ''}`, { size: 18, anchor: 'end', weight: 700, color: C.val });
            if (p.chips) s = chipRow(10, 8, PV_MODES.map(([k, t]) => [`mode:${k}`, k === 'steps' && p.steps && p.steps !== 3 ? `${p.steps} steps` : t, f.mode === k])) + s;
            return svgWrap(id, W, H, s, label || 'Work done on an ideal gas compressed by a constant external pressure');
        }
    });

    /* ---------------------------------------------------------------- tool: gas_box (Fig 5.6) */
    function rnd(seed) { let x = seed >>> 0 || 1; return () => { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }
    function boxPath(x, y, w, h, d) {   // a wire box drawn in oblique projection, depth d up and to the right
        const f = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]], b = f.map(([u, v]) => [u + d, v - d * 0.6]);
        let s = '';
        [[0, 1], [1, 2], [2, 3], [3, 0]].forEach(([i, j]) => { s += line(f[i][0], f[i][1], f[j][0], f[j][1], '#3A3FA0', 1.6) + line(b[i][0], b[i][1], b[j][0], b[j][1], '#3A3FA0', 1.6); });
        f.forEach((q, i) => { s += line(q[0], q[1], b[i][0], b[i][1], '#3A3FA0', 1.6); });
        return s;
    }
    F.register('gas_box', {
        title: 'A gas at volume V and temperature T, split in two: extensive and intensive properties',
        use_when: 'NCERT §5.1.4(b), Fig 5.6: halve the container with a partition; volume, amount and energy halve (extensive), '
            + 'temperature, pressure and density stay the same (intensive).',
        subjects: ['Chemistry', 'Physics'],
        params: {
            partition: { type: 'boolean', desc: 'put the partition in (Fig 5.6(b))' },
            molecules: { type: 'boolean', desc: 'draw the gas molecules' }
        },
        parts: 'box, partition, left, right',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        tappable: () => true,
        act(p, a) { return a === 'partition' ? Object.assign({}, p, { partition: !p.partition }) : null; },
        compute(p) { return { partition: !!p.partition, extensive: ['volume', 'amount n', 'mass', 'internal energy U', 'heat capacity'], intensive: ['temperature', 'pressure', 'density', 'molar volume'] }; },
        readout(p) { return p.partition ? [['each half: halved (extensive)', 'V/2, n/2, mass/2, U/2'], ['each half: unchanged (intensive)', 'T, p, density']] : [['tap the box', 'put a partition in']]; },
        render(p, id, label) {
            const W = 460, H = 300, x = 90, y = 110, w = 250, h = 130, d = 70;
            let s = `<g data-figpart="${id}:box" data-act="partition" tabindex="0" role="button" aria-label="partition" style="cursor:pointer"><rect x="${x}" y="${y - d * 0.6}" width="${w + d}" height="${h + d * 0.6}" style="fill:transparent"/>${boxPath(x, y, w, h, d)}</g>`;
            if (p.molecules) { const r = rnd(7); let g = ''; for (let i = 0; i < 40; i++) g += circle(x + 10 + r() * (w - 20) + r() * d * 0.8, y + 10 + r() * (h - 20) - r() * d * 0.5, 3.4, '#4A4FC0'); s += g; }
            if (p.partition) {
                const xm = x + w / 2;
                s += `<g data-figpart="${id}:partition"><path d="M${xm},${y} L${xm + d},${y - d * 0.6} L${xm + d},${y + h - d * 0.6} L${xm},${y + h} Z" style="fill:rgba(58,63,160,.18);stroke:#3A3FA0" stroke-width="2"/></g>`;
                s += `<g data-figpart="${id}:left"><text x="${x + w / 4 + 16}" y="${y + h / 2 + 6}" font-size="20" text-anchor="middle" style="fill:${BK.ink}">V/2, T</text></g>`;
                s += `<g data-figpart="${id}:right"><text x="${x + 3 * w / 4 + 22}" y="${y + h / 2 + 6}" font-size="20" text-anchor="middle" style="fill:${BK.ink}">V/2, T</text></g>`;
            } else s += tx(x + w / 2 + d / 2, y + h / 2 + 4, 'V, T', { size: 22, anchor: 'middle' });
            return svgWrap(id, W, H, s, label || (p.partition ? 'Partition, each part having half the volume of the gas' : 'A gas at volume V and temperature T'));
        }
    });

    /* ---------------------------------------------------------------- tool: calorimeter (Figs 5.7, 5.8) */
    // NCERT Problem 5.6: 1 g graphite burnt in a bomb calorimeter (C = 20.7 kJ K⁻¹), temperature 298 → 299 K
    const CAL = { C_kJ_K: 20.7, dT: 1, mass_g: 1, M: 12 };
    const CAL_PLAY = 6;
    function calFacts(p) {
        const kind = p.kind || 'bomb', u = p.at == null ? 1 : clamp(p.at / CAL_PLAY, 0, 1);
        if (kind === 'bomb') {
            const dT = CAL.dT * ease(u), q = -CAL.C_kJ_K * dT;
            return { kind, measures: 'ΔU (constant volume)', T_K: +(298 + dT).toFixed(2), dT_K: +dT.toFixed(2), q_kJ: +q.toFixed(2), dU_per_mol_kJ: +(-CAL.C_kJ_K * CAL.dT * CAL.M / CAL.mass_g).toFixed(1) };
        }
        const exo = (p.reaction || 'exothermic') === 'exothermic';
        return { kind, measures: 'ΔH (constant pressure)', reaction: exo ? 'exothermic' : 'endothermic', T_change: exo ? 'rises' : 'falls', q_sign: exo ? 'qp < 0, ΔrH < 0' : 'qp > 0, ΔrH > 0', dT_K: +((exo ? 5 : -5) * ease(u)).toFixed(2) };
    }
    F.register('calorimeter', {
        title: 'Calorimeters: bomb calorimeter (ΔU) and coffee-cup calorimeter (ΔH)',
        use_when: 'NCERT §5.3, Figs 5.7 and 5.8. Bomb: the sample burns in O₂ inside a sealed steel bomb in water: constant '
            + 'volume, so q = ΔU; Play the book\'s Problem 5.6 (1 g graphite, 20.7 kJ K⁻¹, +1 K: ΔU = −248 kJ mol⁻¹). '
            + 'Cup: an open polystyrene cup at atmospheric pressure, so q = ΔH; exothermic warms, endothermic cools.',
        subjects: ['Chemistry'],
        params: {
            kind: { type: 'string', enum: ['bomb', 'cup'], desc: 'bomb (Fig 5.7, default) or cup (Fig 5.8)' },
            reaction: { type: 'string', enum: ['exothermic', 'endothermic'], desc: 'cup: which kind of reaction' },
            at: { type: 'number', min: 0, desc: 'time when played, s' }
        },
        parts: 'bomb: stirrer, firing_leads, oxygen_inlet, thermometer, sample, bomb, water; cup: thermometer, cup, mixture',
        example: { kind: 'bomb' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? CAL_PLAY : 0), label: 't' },
        tappable: p => p.kind === 'cup' && p.at != null,
        act(p, a) { return a === 'swap' ? Object.assign({}, p, { reaction: (p.reaction || 'exothermic') === 'exothermic' ? 'endothermic' : 'exothermic' }) : null; },
        compute: calFacts,
        readout(p) {
            const f = calFacts(p);
            if (p.at == null) return [];
            if (f.kind === 'bomb') return [['water', `${f.T_K} K (ΔT = ${f.dT_K} K)`], ['q = −C ΔT', `${minus(String(f.q_kJ))} kJ for 1 g of graphite`], ['ΔU per mole (× 12)', `${minus(String(f.dU_per_mol_kJ))} kJ mol⁻¹`, 'good']];
            return [['reaction', f.reaction], ['temperature', `${f.T_change} (${f.dT_K > 0 ? '+' : ''}${minus(String(f.dT_K))} K)`], ['sign', f.q_sign]];
        },
        render(p, id, label) {
            const f = calFacts(p), kind = f.kind, lab = (x, y, t, x2, y2, key) => `<g data-figpart="${id}:${key}">${line(x2, y2, x + (x < x2 ? 4 : -4), y - 6, BK.ink, 1)}${tx(x, y, t, { size: 17, anchor: x < x2 ? 'end' : 'start' })}</g>`;
            const therm = (x, y1, y2, level) => `<g data-figpart="${id}:thermometer"><rect x="${x - 4}" y="${y1}" width="8" height="${y2 - y1}" rx="4" style="fill:#F4F6F8;stroke:#6B6F7A" stroke-width="1.2"/><rect x="${x - 2}" y="${num(y2 - (y2 - y1) * level, 1)}" width="4" height="${num((y2 - y1) * level, 1)}" style="fill:${C.plus}"/>${circle(x, y2 + 6, 8, C.plus, '#6B6F7A', 1.2)}</g>`;
            if (kind === 'bomb') {
                const W = 560, H = 470, u = p.at == null ? 0 : clamp(p.at / CAL_PLAY, 0, 1), hot = ease(u);
                let s = `<rect x="100" y="140" width="290" height="300" style="fill:#DCEEFB;stroke:#7CA9CF" stroke-width="1.4"/>` + `<rect x="80" y="122" width="330" height="18" style="fill:#E5E7EB;stroke:#8A8F99" stroke-width="1.2"/>`;
                s += `<g data-figpart="${id}:water"><rect x="102" y="150" width="286" height="288" style="fill:rgba(${Math.round(150 + 80 * hot)},${Math.round(200 - 40 * hot)},${Math.round(240 - 80 * hot)},.45)"/>${tx(255, 420, 'Water', { size: 18, anchor: 'middle' })}</g>`;
                s += `<g data-figpart="${id}:bomb"><rect x="180" y="190" width="150" height="190" style="fill:#7E838C;stroke:#4A4F5C" stroke-width="2"/><rect x="196" y="190" width="118" height="174" style="fill:#F3F4F6"/><rect x="164" y="160" width="182" height="30" style="fill:#9AA0AA;stroke:#4A4F5C" stroke-width="1.6"/>${tx(255, 330, 'Oxygen', { size: 16, anchor: 'middle' })}${tx(255, 350, 'under pressure', { size: 16, anchor: 'middle' })}</g>`;
                s += `<g data-figpart="${id}:sample"><rect x="230" y="276" width="50" height="16" style="fill:${u > 0.05 && u < 0.6 ? '#F2A33A' : '#3E8DC4'};stroke:#2B3550" stroke-width="1"/>${u > 0.05 && u < 0.6 ? `<path d="M240,276 Q245,250 255,262 Q262,240 270,276 Z" style="fill:#F28B2C;opacity:.85"/>` : ''}</g>`;
                s += `<g data-figpart="${id}:firing_leads">${line(238, 160, 238, 60, '#4A4F5C', 4)}${line(270, 160, 270, 60, '#4A4F5C', 4)}${line(238, 180, 250, 274, '#4A4F5C', 1.6)}${line(270, 180, 258, 274, '#4A4F5C', 1.6)}</g>`;
                s += `<g data-figpart="${id}:oxygen_inlet">${line(205, 160, 205, 128, '#4A4F5C', 3)}${line(205, 128, 225, 128, '#4A4F5C', 3)}</g>`;
                s += `<g data-figpart="${id}:stirrer">${line(140, 70, 140, 400, '#4A4F5C', 3)}<rect x="122" y="394" width="36" height="10" style="fill:#4A4F5C"/></g>`;
                s += therm(360, 50, 400, 0.45 + 0.08 * hot);
                s += lab(70, 64, 'Stirrer', 140, 80, 'stirrer_label') + lab(210, 40, 'Firing leads', 245, 60, 'leads_label') + lab(104, 186, 'Oxygen inlet', 205, 132, 'inlet_label') + lab(410, 40, 'Thermometer', 362, 70, 'thermometer_label');
                s += lab(70, 260, 'Sample', 232, 282, 'sample_label') + lab(70, 310, 'Bomb', 182, 300, 'bomb_label');
                if (p.at != null) s += tx(W - 12, H - 6, `T = ${f.T_K} K`, { size: 19, anchor: 'end', weight: 700, color: C.val });
                return svgWrap(id, W, H, s, label || 'Bomb calorimeter');
            }
            const W = 600, H = 440, u = p.at == null ? 0 : clamp(p.at / CAL_PLAY, 0, 1), exo = f.reaction === 'exothermic';
            let s = `<g data-figpart="${id}:cup"><path d="M110,110 L340,110 L310,400 L140,400 Z" style="fill:#EEEEF2;stroke:#8A8F99" stroke-width="2"/><ellipse cx="225" cy="110" rx="115" ry="18" style="fill:#F7F7FA;stroke:#8A8F99" stroke-width="2"/><path d="M130,128 L320,128 L292,380 L158,380 Z" style="fill:#E3E4EA;stroke:#A3A8B2" stroke-width="1.2"/></g>`;
            s += `<g data-figpart="${id}:mixture"><path d="M170,250 L290,250 L282,370 L176,370 Z" style="fill:${p.at == null ? '#A9CFE8' : exo ? `rgba(232,69,90,${0.25 + 0.4 * u})` : `rgba(43,89,195,${0.3 + 0.4 * u})`};stroke:#5B7FA6" stroke-width="1.2"/></g>`;
            s += therm(232, 20, 330, p.at == null ? 0.5 : 0.5 + (exo ? 0.18 : -0.18) * ease(u));
            s += lab(360, 60, 'Thermometer', 236, 80, 'thermometer_label') + lab(360, 160, 'Foamed polystyrene cup', 322, 132, 'cup_label') + lab(360, 300, 'Reaction mixture', 286, 300, 'mixture_label');
            if (p.at != null) s += `<g data-act="swap" tabindex="0" role="button" aria-label="switch reaction" style="cursor:pointer"><rect x="10" y="${H - 44}" width="220" height="32" rx="16" style="fill:${C.paper};stroke:${C.ink}" stroke-width="1.2"/>${tx(120, H - 22, `${f.reaction} (tap)`, { size: 16, anchor: 'middle' })}</g>` + tx(W - 10, H - 20, `temperature ${f.T_change}`, { size: 17, anchor: 'end', weight: 700, color: exo ? C.plus : C.minusC });
            return svgWrap(id, W, H, s, label || 'Calorimeter for measuring heat changes at constant pressure');
        }
    });

    /* ---------------------------------------------------------------- tool: enthalpy_diagram (Figs 5.9, 5.10) */
    // Born–Haber cycle for NaCl with the book's values (§5.5(d)); the lattice enthalpy is worked out from them (Hess's law)
    const BH = { sub: 108.4, ie: 495.6, halfBond: 121, eg: -348.6, f: -411.2 };
    const RXN = {
        h2o: { eq: 'H₂(g) + ½O₂(g) → H₂O(l)', dH: -285.8 }, hcl: { eq: '½H₂(g) + ½Cl₂(g) → HCl(g)', dH: -92.32 },
        no2: { eq: '½N₂(g) + O₂(g) → NO₂(g)', dH: 33.2 }, cs2: { eq: 'C(graphite) + 2S(l) → CS₂(l)', dH: 128.5 }
    };
    function bhFacts() {
        const L = -BH.f + BH.sub + BH.ie + BH.halfBond + BH.eg;
        return { steps: BH, lattice_kJ: +L.toFixed(1), book_lattice_kJ: 788,
                 levels: { 'NaCl(s)': 0, 'Na(s) + ½Cl₂(g)': -BH.f, 'Na(g) + ½Cl₂(g)': -BH.f + BH.sub, 'Na⁺(g) + e⁻ + ½Cl₂(g)': -BH.f + BH.sub + BH.ie, 'Na⁺(g) + e⁻ + Cl(g)': -BH.f + BH.sub + BH.ie + BH.halfBond, 'Na⁺(g) + Cl⁻(g)': L } };
    }
    const BH_PLAY = 7;
    F.register('enthalpy_diagram', {
        title: 'Enthalpy diagrams: the Born–Haber cycle for NaCl; exothermic and endothermic reactions',
        use_when: 'NCERT §5.5(d) Fig 5.9: the lattice enthalpy of NaCl from Hess\'s law (sublimation, ionization, half the Cl–Cl '
            + 'bond, electron gain, formation), drawn to scale; Play builds the cycle step by step. §5.6 Fig 5.10: reactants '
            + 'above products (exothermic, ΔrH < 0) or below (endothermic, ΔrH > 0), with the book\'s reactions to scale.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['born_haber', 'reaction'], desc: 'Fig 5.9 or Fig 5.10 (default born_haber)' },
            kind: { type: 'string', enum: ['exothermic', 'endothermic'], desc: 'reaction view without numbers: Fig 5.10(a) or (b)' },
            reaction: { type: 'string', enum: Object.keys(RXN), desc: 'reaction view with a real reaction, to scale' },
            chips: { type: 'boolean', desc: 'tap chips to choose the reaction' },
            at: { type: 'number', min: 0, desc: 'Born–Haber: time when played, s (the steps appear one by one)' }
        },
        parts: 'born_haber: sublimation, ionization, dissociation, electron_gain, formation, lattice, levels; reaction: reactants, products, delta_h',
        example: { view: 'born_haber' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => ((p.view || 'born_haber') === 'born_haber' && p.at != null ? BH_PLAY : 0), label: 't' },
        tappable: p => !!p.chips,
        act(p, a) { const [k, v] = a.split(':'); return k === 'rxn' ? Object.assign({}, p, { reaction: v }) : null; },
        compute(p) { if ((p.view || 'born_haber') === 'born_haber') return bhFacts(); const r = RXN[p.reaction]; return r ? { reaction: r.eq, dH_kJ: r.dH, kind: r.dH < 0 ? 'exothermic' : 'endothermic' } : { kind: p.kind || 'exothermic' }; },
        readout(p) {
            if ((p.view || 'born_haber') === 'born_haber') { const f = bhFacts(); return [['ΔlatticeH = −ΔfH + ΔsubH + ΔiH + ½ΔbondH + ΔegH', `411.2 + 108.4 + 495.6 + 121 − 348.6 = ${f.lattice_kJ} kJ mol⁻¹`], ['the book', '+788 kJ mol⁻¹', 'good']]; }
            const r = RXN[p.reaction];
            return r ? [[r.eq, `ΔrH = ${r.dH > 0 ? '+' : '−'}${Math.abs(r.dH)} kJ mol⁻¹`], ['so', r.dH < 0 ? 'products lie lower: heat is given out (exothermic)' : 'products lie higher: heat is taken in (endothermic)', r.dH < 0 ? 'good' : 'note']] : [];
        },
        render(p, id, label) {
            if ((p.view || 'born_haber') === 'born_haber') {
                const f = bhFacts(), W = 700, H = 620, y0 = 570, k = 0.42, Y = v => y0 - v * k, Lv = f.levels;
                const nShow = p.at == null ? 6 : Math.floor(clamp(p.at / BH_PLAY, 0, 1) * 6 + 1e-9);
                let s = `<rect width="${W}" height="${H}" style="fill:${BK.pale}"/>`;
                const lev = (name, x1, x2) => line(x1, Y(Lv[name]), x2, Y(Lv[name]), BK.ink, 2) + tx(x1 + 4, Y(Lv[name]) - 8, name, { size: 17 });
                s += `<g data-figpart="${id}:levels">${lev('NaCl(s)', 60, 670)}${lev('Na(s) + ½Cl₂(g)', 60, 340)}${nShow >= 2 ? lev('Na(g) + ½Cl₂(g)', 60, 340) : ''}${nShow >= 3 ? lev('Na⁺(g) + e⁻ + ½Cl₂(g)', 60, 390) : ''}${nShow >= 4 ? lev('Na⁺(g) + e⁻ + Cl(g)', 370, 640) : ''}${nShow >= 5 ? lev('Na⁺(g) + Cl⁻(g)', 430, 670) : ''}</g>`;
                const step = (key, x, from, to, t, col) => {
                    const y1 = Y(from), y2 = Y(to);
                    return `<g data-figpart="${id}:${key}">${arrowTo(x, y1, x, y2, col, 2.2, 12)}${tx(x + 10, (y1 + y2) / 2 + 6, t, { size: 17, color: col, weight: 700 })}</g>`;
                };
                s += step('formation', 230, Lv['Na(s) + ½Cl₂(g)'], 0, 'ΔfH −411.2', C.minusC);
                if (nShow >= 2) s += step('sublimation', 300, Lv['Na(s) + ½Cl₂(g)'], Lv['Na(g) + ½Cl₂(g)'], 'ΔsubH +108.4', C.plus);
                if (nShow >= 3) s += step('ionization', 300, Lv['Na(g) + ½Cl₂(g)'], Lv['Na⁺(g) + e⁻ + ½Cl₂(g)'], 'ΔiH +495.6', C.plus);
                if (nShow >= 4) s += step('dissociation', 380, Lv['Na⁺(g) + e⁻ + ½Cl₂(g)'], Lv['Na⁺(g) + e⁻ + Cl(g)'], '½ΔbondH +121', C.plus);
                if (nShow >= 5) s += step('electron_gain', 600, Lv['Na⁺(g) + e⁻ + Cl(g)'], Lv['Na⁺(g) + Cl⁻(g)'], '', C.minusC) + tx(590, Y((Lv['Na⁺(g) + e⁻ + Cl(g)'] + Lv['Na⁺(g) + Cl⁻(g)']) / 2) + 6, 'ΔegH −348.6', { size: 17, anchor: 'end', color: C.minusC, weight: 700 });
                if (nShow >= 6) s += step('lattice', 650, Lv['Na⁺(g) + Cl⁻(g)'], 0, '', '#7E57C2') + tx(640, Y(f.lattice_kJ / 2), `ΔlatticeH`, { size: 17, anchor: 'end', color: '#7E57C2', weight: 700 }) + tx(640, Y(f.lattice_kJ / 2) + 22, `= +${f.lattice_kJ}`, { size: 17, anchor: 'end', color: '#7E57C2', weight: 700 });
                s += `<text transform="translate(26 ${Y(500)}) rotate(-90)" font-size="17" text-anchor="middle" style="fill:${BK.ink}">enthalpy / kJ mol⁻¹ (to scale)</text>`;
                return svgWrap(id, W, H, s, label || 'Enthalpy diagram for the lattice enthalpy of NaCl');
            }
            const r = RXN[p.reaction], exo = r ? r.dH < 0 : (p.kind || 'exothermic') === 'exothermic', W = 640, H = 380;
            const hiY = 90, loY = r ? 90 + Math.min(200, Math.abs(r.dH) * 0.62 + 30) : 220, yR = exo ? hiY : loY, yP = exo ? loY : hiY;
            let s = `<rect width="${W}" height="${H}" style="fill:${BK.pale}"/>` + arrowTo(110, 330, 110, 40, BK.ink, 1.6) + arrowTo(110, 330, 520, 330, BK.ink, 1.6) + tx(100, 190, 'H', { size: 22, anchor: 'end' }) + tx(320, 366, 'Reaction coordinate', { size: 17, anchor: 'middle' });
            s += `<g data-figpart="${id}:reactants">${line(120, yR, 300, yR, BK.ink, 2.2)}${tx(205, 352, 'Reactants', { size: 17, anchor: 'middle' })}${txs(96, yR + 6, 'H', 'r', { size: 18, anchor: 'end' })}</g>`;
            s += `<g data-figpart="${id}:products">${line(300, yR, 360, yR, BK.ink, 1.4, '5 4')}${line(360, yP, 500, yP, BK.ink, 2.2)}${tx(430, 352, 'Products', { size: 17, anchor: 'middle' })}${txs(96, yP + 6, 'H', 'p', { size: 18, anchor: 'end' })}</g>`;
            s += `<g data-figpart="${id}:delta_h">${arrowTo(390, yR, 390, yP, exo ? C.minusC : C.plus, 2.4, 12)}${tx(402, (yR + yP) / 2 - 4, r ? `ΔrH = ${r.dH > 0 ? '+' : '−'}${Math.abs(r.dH)} kJ mol⁻¹` : 'ΔrH', { size: 18, weight: 700, color: exo ? C.minusC : C.plus })}${tx(402, (yR + yP) / 2 + 18, exo ? 'heat evolved' : 'heat absorbed', { size: 16, color: C.pencil })}</g>`;
            if (r) s += tx(W / 2 + 40, p.chips ? 62 : 30, r.eq, { size: 18, anchor: 'middle', weight: 700 });
            if (p.chips) s += chipRow(120, 8, Object.keys(RXN).map(k => [`rxn:${k}`, { h2o: 'water', hcl: 'HCl', no2: 'NO₂', cs2: 'CS₂' }[k], p.reaction === k]));
            return svgWrap(id, W, H, s, label || `Enthalpy diagram for ${exo ? 'exothermic' : 'endothermic'} reactions`);
        }
    });

    /* ---------------------------------------------------------------- tool: gas_mixing (Fig 5.11) */
    const MIX_N = 24, MIX_PLAY = 8;
    function mixState(p) {
        const u = p.at == null ? (p.mixed ? 1 : 0) : 1 - Math.exp(-clamp(p.at, 0, 99) / 2.2), r = rnd(11), parts = [];
        for (let i = 0; i < 2 * MIX_N; i++) {
            const A = i < MIX_N, x0 = A ? r() * 0.45 : 0.55 + r() * 0.45, y0 = r(), x1 = r(), y1 = r(), z = r();
            parts.push({ A, x: x0 + (x1 - x0) * u, y: y0 + (y1 - y0) * u, z });
        }
        const leftA = parts.filter(q => q.A && q.x < 0.5).length;
        return { mixed_fraction: +u.toFixed(2), A_on_left: leftA, parts };
    }
    F.register('gas_mixing', {
        title: 'Diffusion of two gases: spontaneous with ΔH = 0, because entropy rises',
        use_when: 'NCERT §5.6(b), Fig 5.11: gas A (black) and gas B (white) on either side of a partition in an isolated box; '
            + 'remove it and they mix. No enthalpy change, yet it happens: there are far more mixed arrangements. ΔmixS for '
            + '1 mol of each = 2R ln 2 = 11.5 J K⁻¹; the chance that all A molecules gather on one side again is (½)ᴺ.',
        subjects: ['Chemistry'],
        params: {
            mixed: { type: 'boolean', desc: 'after mixing (Fig 5.11(b)); default before (a)' },
            at: { type: 'number', min: 0, desc: 'time when played, s (the partition is lifted at 0)' }
        },
        parts: 'box, partition, gas_a, gas_b',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? MIX_PLAY : 0), label: 't' },
        compute(p) { const f = mixState(p); delete f.parts; return Object.assign(f, { dH: 0, dS_mix_J_K: +(2 * TH.R * Math.log(2)).toFixed(2), chance_all_back: Math.pow(0.5, MIX_N) }); },
        readout(p) {
            const f = mixState(p);
            return [['A molecules on the left', `${f.A_on_left} of ${MIX_N}`], ['ΔH', '0: no heat in or out'], ['ΔmixS (1 mol each)', `2R ln 2 = ${num(2 * TH.R * Math.log(2), 3)} J K⁻¹`, 'good'],
                    ['all A back on the left by chance', `(½)²⁴ ≈ ${num(Math.pow(0.5, MIX_N) * 1e8, 1)} × 10⁻⁸`]];
        },
        render(p, id, label) {
            const f = mixState(p), W = 480, H = 340, x = 110, y = 110, w = 250, h = 140, d = 70, showPart = p.at == null ? !p.mixed : p.at <= 0;
            let s = blob(240, 175, 225, 160, id);
            s += `<g data-figpart="${id}:box"><path d="M${x},${y} L${x + d},${y - d * 0.6} L${x + w + d},${y - d * 0.6} L${x + w + d},${y + h - d * 0.6} L${x + w},${y + h} L${x},${y + h} Z" style="fill:rgba(160,170,180,.35)"/>${boxPath(x, y, w, h, d).replace(/#3A3FA0/g, '#4A5266')}</g>`;
            let a = '', b = '';
            f.parts.sort((u, v) => v.z - u.z).forEach(q => {
                const px = x + 8 + q.x * (w - 16) + q.z * d * 0.85, py = y + 8 + q.y * (h - 16) - q.z * d * 0.5;
                if (q.A) a += circle(px, py, 4.6, '#1B1B1F'); else b += circle(px, py, 4.6, '#FFFFFF', '#1B1B1F', 1.2);
            });
            s += `<g data-figpart="${id}:gas_a">${a}</g><g data-figpart="${id}:gas_b">${b}</g>`;
            if (showPart) { const xm = x + w / 2; s += `<g data-figpart="${id}:partition"><path d="M${xm},${y} L${xm + d},${y - d * 0.6} L${xm + d},${y + h - d * 0.6} L${xm},${y + h} Z" style="fill:rgba(40,170,170,.45);stroke:#1F7A7A" stroke-width="1.6"/></g>`; }
            if (p.at != null) s += tx(W / 2, H - 10, showPart ? 'gas A | gas B: press Play to lift the partition' : `${f.mixed_fraction >= 0.95 ? 'mixed' : 'mixing'}: A on the left ${f.A_on_left} of ${MIX_N}`, { size: 17, anchor: 'middle', color: BK.ink });
            return svgWrap(id, W, H, s, label || 'Diffusion of two gases');
        }
    });

    /* ==========================================================================
       Chapter 6 (Equilibrium) and Chapter 7 (Redox Reactions), NCERT Chemistry 11
         vapour_pressure    water evaporating in a closed box until condensation keeps pace (Fig 6.1)
         eq_kinetics        concentrations and the two rates against time: A + B ⇌ C + D, N₂ + 3H₂ ⇌ 2NH₃, H₂ + I₂ ⇌ 2HI
                            from either side, H₂ added to an equilibrium (Figs 6.2, 6.4, 6.5, 6.8)
         water_transfer     the two-cylinder activity: tubes of different bore carry water both ways (Fig 6.3)
         kc_extent          the size of Kc and the extent of reaction; Qc against Kc predicts the direction (Figs 6.6, 6.7)
         no2_temperature    2NO₂ ⇌ N₂O₄ in cold, room-temperature and hot baths, Kp worked out from ΔH and ΔS (Fig 6.9)
         hydration          NaCl dissolving: water pulls ions off the crystal and surrounds them (Fig 6.10)
         proton_transfer    Brönsted acids and bases: HCl + H₂O, NH₃ + H₂O, the hydrated proton H₉O₄⁺ (p 23, 24)
         ph_paper           four-strip pH paper, colours from the book's chart; [H⁺] = 10^−pH (Fig 6.11)
         redox_transfer     sodium giving electrons to Cl₂, O₂ and S (Ch 7 p 3)
         metal_displacement Zn in Cu²⁺, Cu in Ag⁺ (and Cu in Zn²⁺: nothing), decided by E° (Figs 7.1, 7.2)
         daniell_cell       the Daniell cell: switch, electron flow, salt bridge, E from the Nernst equation (Fig 7.3)
         oxidation_states   C₃O₂, Br₃O₈, S₄O₆²⁻: each atom's oxidation number from its bonds, and the average (Ch 7 p 11)
       ========================================================================== */
    const EQ = { pale: '#FFF8DC', glass: '#5F86A3', water: 'rgba(96,165,230,.55)', waterDk: '#3C7FC0' };
    // a plain glass box/beaker outline with liquid to a level (0–1) and optional fill colour
    function glassBeaker(x, y, w, h, level, fill, o = {}) {
        let s = '';
        if (level > 0) s += `<path d="M${x + 2},${num(y + h - level * (h - 6), 1)} V${y + h - 8} Q${x + 2},${y + h - 2} ${x + 10},${y + h - 2} H${x + w - 10} Q${x + w - 2},${y + h - 2} ${x + w - 2},${y + h - 8} V${num(y + h - level * (h - 6), 1)} Z" style="fill:${fill}"/>`;
        s += `<path d="M${x},${y} V${y + h - 8} Q${x},${y + h} ${x + 10},${y + h} H${x + w - 10} Q${x + w},${y + h} ${x + w},${y + h - 8} V${y}" style="fill:none;stroke:${o.stroke || EQ.glass}" stroke-width="${o.sw || 2}"/>`;
        return s;
    }

    /* ---------------------------------------------------------------- tool: vapour_pressure (Fig 6.1) */
    // water's vapour pressure, Buck's equation (t in °C, taking 298 K as 25 °C as the book does): 3.17 kPa at 298 K, 101 kPa at 373 K
    const vpWater = T => { const t = T - 273; return 0.61121 * Math.exp((18.678 - t / 234.5) * (t / (257.14 + t))); };      // kPa
    const VP_DRY = 1.6, VP_TAU = 1.5, VP_PLAY = 9;
    function vpFacts(p) {
        const T = p.T || 298, peq = vpWater(T), t = p.at != null ? Math.max(0, p.at - VP_DRY) : null;
        const frac = t == null ? 1 : 1 - Math.exp(-t / VP_TAU), dry = p.at != null && p.at < VP_DRY;
        return { T_K: T, equilibrium_kPa: +peq.toFixed(2), pressure_kPa: +(dry ? 0 : peq * frac).toFixed(2), evaporation: dry ? 0 : 1, condensation: dry ? 0 : +frac.toFixed(3),
                 stage: dry ? 'drying' : frac > 0.97 ? 'equilibrium' : 'evaporating' };
    }
    F.register('vapour_pressure', {
        title: 'Liquid–vapour equilibrium: water evaporating in a closed box until condensation keeps pace',
        use_when: 'NCERT §6.1, Fig 6.1: the air in a closed box is first dried (anhydrous CaCl₂), then a dish of water is put in. '
            + 'Molecules leave the water at a steady rate; as vapour builds up, more return to the liquid; the manometer reading '
            + 'rises and then stays constant at the equilibrium vapour pressure (3.17 kPa at 298 K), with both processes going on.',
        subjects: ['Chemistry'],
        params: {
            T: { type: 'number', min: 273, max: 363, desc: 'temperature, K (default 298): the equilibrium vapour pressure rises with it' },
            dish: { type: 'string', enum: ['both', 'calcium_chloride', 'water'], desc: 'the book shows both boxes (default); or one' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${VP_PLAY}): dry air first, then the water dish; absent: the book's two boxes` }
        },
        parts: 'box, dish, vapour, manometer, evaporation, condensation, graph',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return p.T != null ? [{ param: 'T', label: 'temperature', min: 273, max: 363, step: 1, unit: 'K' }] : []; },
        animate: { param: 'at', end: p => (p.at != null ? VP_PLAY : 0), label: 't' },
        compute: vpFacts,
        readout(p) {
            if (p.at == null) return [];
            const f = vpFacts(p);
            return [['vapour pressure now', `${num(f.pressure_kPa, 2)} kPa`], ['equilibrium value at ' + f.T_K + ' K', `${num(f.equilibrium_kPa, 2)} kPa`],
                    ['rates', f.stage === 'drying' ? 'no water yet: the CaCl₂ keeps the air dry' : f.stage === 'equilibrium' ? 'evaporation = condensation: the level stays, molecules still move both ways' : 'evaporation faster than condensation: the pressure rises', f.stage === 'equilibrium' ? 'good' : null]];
        },
        render(p, id, label) {
            const box = (ox, oy, w, h, water, frac, seed, pTxt, mm) => {
                let s = `<rect x="${ox}" y="${oy}" width="${w}" height="${h}" style="fill:#F7FBFF;stroke:#2B3550" stroke-width="2.4"/>` + line(ox - 8, oy + h, ox + w + 8, oy + h, '#4E6E86', 5);
                const dx = ox + w * 0.42, dy = oy + h - 6;
                s += `<g data-figpart="${id}:dish"><path d="M${dx - 46},${dy - 30} Q${dx - 44},${dy} ${dx},${dy} Q${dx + 44},${dy} ${dx + 46},${dy - 30} Z" style="fill:${water ? 'rgba(96,165,230,.45)' : '#FFFFFF'};stroke:#2B3550" stroke-width="1.6"/>`;
                if (!water) { const r = rnd(7); for (let i = 0; i < 14; i++) s += circle(dx - 36 + r() * 72, dy - 22 + r() * 16, 4.5, '#FFFFFF', '#55606E', 1); }
                s += '</g>';
                // vapour molecules: how many and where (seeded, drifting)
                const n = Math.round(frac * 26), r = rnd(seed), t = p.at || 0;
                let v = '';
                for (let i = 0; i < n; i++) { const x0 = r(), y0 = r(), vx = r() - 0.5, vy = r() - 0.5; const fx = ((x0 + vx * t * 0.12) % 1 + 1) % 1, fy = ((y0 + vy * t * 0.12) % 1 + 1) % 1; v += circle(ox + 12 + fx * (w - 24), oy + 12 + fy * (h - 70), 4, '#2C8FD6'); }
                s += `<g data-figpart="${id}:vapour">${v}</g>`;
                // manometer: a U tube on the right wall; the arm towards the box goes down by the pressure
                const mx = ox + w + 10, my = oy + 18, d = Math.min(46, mm);
                s += `<g data-figpart="${id}:manometer"><rect x="${mx - 10}" y="${my - 8}" width="20" height="16" style="fill:#B9C3CE;stroke:#2B3550"/>${line(mx + 10, my, mx + 26, my, '#2B3550', 6)}`
                    + `<path d="M${mx + 26},${my} V${my + 70} Q${mx + 26},${my + 82} ${mx + 37},${my + 82} Q${mx + 48},${my + 82} ${mx + 48},${my + 70} V${my - 28}" style="fill:none;stroke:#2B3550" stroke-width="7"/>`
                    + `<path d="M${mx + 26},${num(my + 40 + d / 2, 1)} V${my + 70} Q${mx + 26},${my + 82} ${mx + 37},${my + 82} Q${mx + 48},${my + 82} ${mx + 48},${my + 70} V${num(my + 40 - d / 2, 1)}" style="fill:none;stroke:#8A2BE2" stroke-width="4.5"/>`
                    + (pTxt ? tx(mx + 60, my + 40, pTxt, { size: 15, color: C.val, weight: 700 }) : '') + '</g>';
                return s;
            };
            if (p.at == null) {
                const W = 640, H = 300;
                let s = box(20, 30, 220, 200, false, 0, 3, '', 0) + box(340, 30, 220, 200, true, 1, 5, '', 30);
                s += tx(130, 270, 'Anhydrous calcium chloride', { size: 16, anchor: 'middle' }) + tx(450, 270, 'dish of water', { size: 16, anchor: 'middle' });
                return svgWrap(id, W, H, s, label || 'Measuring equilibrium vapour pressure of water at constant temperature');
            }
            const f = vpFacts(p), W = 600, H = 560, dry = f.stage === 'drying', mm = f.pressure_kPa / 8 * 46;
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>`;
            s += box(30, 40, 330, 250, !dry, f.pressure_kPa / Math.max(0.5, f.equilibrium_kPa) * Math.min(1, f.equilibrium_kPa / 3.17 * 0.6 + 0.4), 11, `${num(f.pressure_kPa, 2)} kPa`, mm);
            s += tx(30, 26, dry ? 'Step 1: CaCl₂ dries the air (no vapour)' : f.stage === 'equilibrium' ? 'Equilibrium: the pressure stays constant' : 'Step 2: water evaporates into the box', { size: 18, weight: 700 });
            // the two rates beside the dish: evaporation steady, condensation grows with the vapour
            if (!dry) {
                const ex = 330, ey = 250, ue = 44, uc = 44 * f.condensation;
                s += `<g data-figpart="${id}:evaporation">${arrowTo(ex - 150, ey - 6, ex - 150, ey - 6 - ue - 10, C.plus, 5, 13)}${tx(ex - 162, ey - 60, 'evaporation', { size: 15, anchor: 'end', color: C.plus, weight: 700 })}</g>`;
                if (uc > 3) s += `<g data-figpart="${id}:condensation">${arrowTo(ex - 110, ey - 16 - uc, ex - 110, ey - 6, C.minusC, 5, 13)}${tx(ex - 98, ey - 60, 'condensation', { size: 15, color: C.minusC, weight: 700 })}</g>`;
            }
            // the graph: pressure against time, drawn up to now
            const gx = 70, gy = 340, gw = 490, gh = 150, Pm = Math.max(4, f.equilibrium_kPa * 1.25), X = t => gx + t / VP_PLAY * gw, Y = q => gy + gh - q / Pm * gh;
            let g = line(gx, gy + gh, gx + gw, gy + gh, BK.ink, 1.4) + line(gx, gy + gh, gx, gy - 6, BK.ink, 1.4);
            g += `<text transform="translate(${gx - 40} ${gy + gh / 2}) rotate(-90)" font-size="15" text-anchor="middle" style="fill:${BK.ink}">pressure / kPa</text>` + tx(gx + gw, gy + gh + 22, 'time →', { size: 15, anchor: 'end' });
            g += line(gx, Y(f.equilibrium_kPa), gx + gw, Y(f.equilibrium_kPa), C.green, 1.2, '5 4') + tx(gx + gw, Y(f.equilibrium_kPa) - 6, `equilibrium ${num(f.equilibrium_kPa, 2)} kPa`, { size: 14, anchor: 'end', color: C.green });
            const pts = []; for (let t = 0; t <= p.at + 1e-9; t += 0.1) { const q = vpFacts(Object.assign({}, p, { at: t })); pts.push(`${num(X(t), 1)},${num(Y(q.pressure_kPa), 1)}`); }
            g += `<polyline points="${pts.join(' ')}" style="fill:none;stroke:${C.plus}" stroke-width="2.4"/>` + circle(X(Math.min(p.at, VP_PLAY)), Y(f.pressure_kPa), 6, C.val);
            g += line(X(VP_DRY), gy + gh, X(VP_DRY), gy - 4, C.pencil, 1, '3 4') + tx(X(VP_DRY) + 4, gy + 6, 'water in', { size: 13, color: C.pencil });
            s += `<g data-figpart="${id}:graph">${g}</g>`;
            s += tx(30, H - 14, `At ${f.T_K} K water's equilibrium vapour pressure is ${num(f.equilibrium_kPa, 2)} kPa.`, { size: 15, color: C.pencil });
            return svgWrap(id, W, H, s, label || 'Water vapour reaching equilibrium in a closed box');
        }
    });

    /* ---------------------------------------------------------------- tool: eq_kinetics (Figs 6.2, 6.4, 6.5, 6.8) */
    /* Each reaction is integrated with its forward and reverse rate laws (rate = k[..]), kf / kr = Kc, so the curves
       level off exactly where the equilibrium law says. HI uses the book's Kc = 46.4 at 731 K (Table 6.3) and Table 6.2's
       experiment 5 (3.04 × 10⁻² M HI → 0.345, 0.345, 2.35); the other two are drawn to the book's shapes. */
    const EK = {
        generic: { names: ['A', 'B', 'C', 'D'], nu: [-1, -1, 1, 1], kf: 1.1, Kc: 4, c0: [1, 1, 0, 0], unit: 'mol L⁻¹', T: 6, title: 'A + B ⇌ C + D' },
        haber: { names: ['N₂', 'H₂', 'NH₃'], nu: [-1, -3, 2], kf: 0.3, Kc: 0.06, c0: [0.5, 1, 0], unit: 'mol L⁻¹', T: 6, title: 'N₂ + 3H₂ ⇌ 2NH₃' },
        hi: { names: ['H₂', 'I₂', 'HI'], nu: [-1, -1, 2], kf: 1.6, Kc: 46.4, c0: [1.52, 1.52, 0], c0r: [0, 0, 3.04], unit: '10⁻² mol L⁻¹', T: 6, title: 'H₂ + I₂ ⇌ 2HI (731 K)' },
        hi_add: { names: ['H₂', 'I₂', 'HI'], nu: [-1, -1, 2], kf: 2.2, Kc: 46.4, c0: [0.345, 0.345, 2.35], add: [1, 0, 0], dose: 0.8, t1: 1.5, unit: '10⁻² mol L⁻¹', T: 7, title: 'H₂ added to H₂ + I₂ ⇌ 2HI' }
    };
    const EK_COL = ['#D0392B', '#1F6FB2', '#1E7B4E', '#7E57C2'];
    function ekRates(R, c) {
        let f = R.kf, b = R.kf / R.Kc;
        R.nu.forEach((v, i) => { if (v < 0) f *= Math.pow(Math.max(0, c[i]), -v); else b *= Math.pow(Math.max(0, c[i]), v); });
        return [f, b];
    }
    function ekQ(R, c) { let q = 1; R.nu.forEach((v, i) => { q *= Math.pow(Math.max(1e-12, c[i]), v); }); return q; }
    // the whole run, sampled every dt: [{t, c, rf, rb}]
    function ekRun(key, reverse) {
        const R = EK[key], dt = 0.01, out = [];
        let c = (reverse ? R.c0r : R.c0).slice();
        const step = cc => { const [f, b] = ekRates(R, cc), r = f - b; return R.nu.map(v => v * r); };
        for (let t = 0; t <= R.T + 1e-9; t += dt) {
            if (R.add && Math.abs(t - R.t1) < dt / 2) c = c.map((x, i) => x + R.add[i] * R.dose);
            const [rf, rb] = ekRates(R, c);
            out.push({ t: +t.toFixed(2), c: c.slice(), rf, rb });
            const k1 = step(c), k2 = step(c.map((x, i) => x + k1[i] * dt / 2)), k3 = step(c.map((x, i) => x + k2[i] * dt / 2)), k4 = step(c.map((x, i) => x + k3[i] * dt));
            c = c.map((x, i) => x + dt / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]));
        }
        return out;
    }
    const EK_CACHE = {};
    const ekGet = (key, rev) => EK_CACHE[key + rev] || (EK_CACHE[key + rev] = ekRun(key, rev));
    function ekAt(key, rev, t) { const run = ekGet(key, rev); return run[Math.max(0, Math.min(run.length - 1, Math.round(t / 0.01)))]; }
    function ekFacts(p) {
        const key = p.reaction || 'generic', R = EK[key], rev = p.from === 'products' && !!R.c0r, end = ekGet(key, rev)[ekGet(key, rev).length - 1];
        const now = p.at != null ? ekAt(key, rev, Math.min(p.at, R.T)) : end, q = ekQ(R, now.c);
        const eq = Math.abs(now.rf - now.rb) < 0.01 * Math.max(now.rf, 1e-9) + 1e-6;
        return { reaction: R.title, time: now.t, concentrations: Object.fromEntries(R.names.map((n, i) => [n, +now.c[i].toFixed(3)])), unit: R.unit,
                 forward_rate: +now.rf.toFixed(4), reverse_rate: +now.rb.toFixed(4), Qc: +q.toPrecision(3), Kc: R.Kc, at_equilibrium: eq,
                 equilibrium: Object.fromEntries(R.names.map((n, i) => [n, +end.c[i].toFixed(3)])) };
    }
    F.register('eq_kinetics', {
        title: 'Reaching chemical equilibrium: concentrations and the forward and reverse rates against time',
        use_when: 'NCERT §6.2–6.3 and 6.8, Figs 6.2, 6.4, 6.5, 6.8: reactants fall and products rise until the forward and '
            + 'reverse rates are equal; then nothing changes although both reactions go on. H₂ + I₂ ⇌ 2HI reaches the same mixture '
            + 'from either side (Kc = 46.4 at 731 K); adding H₂ upsets it and a new equilibrium forms with the same Kc. Play '
            + 'draws the curves in time with the two rates beside them.',
        subjects: ['Chemistry'],
        params: {
            reaction: { type: 'string', enum: Object.keys(EK), desc: 'generic (Fig 6.2, default), haber (Fig 6.4), hi (Fig 6.5), hi_add (Fig 6.8)' },
            from: { type: 'string', enum: ['reactants', 'products', 'both'], desc: 'hi: start from H₂ + I₂, from HI, or both (Fig 6.5, the book draws both)' },
            at: { type: 'number', min: 0, desc: 'Play time, s: the curves are drawn up to this time, with the rates; absent: the whole figure' }
        },
        parts: 'curve-<species>, rates, forward, reverse, equilibrium, quotient',
        example: { reaction: 'generic' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? EK[p.reaction || 'generic'].T : 0), label: 't' },
        tappable: p => (p.reaction === 'hi' && p.at != null),
        act(p, a) { const [k, v] = a.split(':'); return k === 'from' ? Object.assign({}, p, { from: v }) : null; },
        compute: ekFacts,
        readout(p) {
            if (p.at == null) return [];
            const f = ekFacts(p), R = EK[p.reaction || 'generic'];
            return [['concentrations', `${Object.entries(f.concentrations).map(([k, v]) => `[${k}] ${num(v, 3)}`).join(', ')} (${f.unit})`],
                    ['forward vs reverse rate', `${num(f.forward_rate, 3)} vs ${num(f.reverse_rate, 3)}`, f.at_equilibrium ? 'good' : null],
                    ['Qc vs Kc', `${num(f.Qc, 3)} vs ${R.Kc}${f.at_equilibrium ? ': equal, at equilibrium' : f.Qc < R.Kc ? ': Qc < Kc, net forward' : ': Qc > Kc, net reverse'}`]];
        },
        render(p, id, label) {
            const key = p.reaction || 'generic', R = EK[key], live = p.at != null, both = key === 'hi' && (p.from === 'both' || (!live && !p.from));
            const W = 620, gx = 70, gy = 40, gw = 520, gh = 300, H = live ? 560 : 400;
            const all = both ? [ekGet(key, false), ekGet(key, true)] : [ekGet(key, p.from === 'products')];
            const cmax = Math.max(...all.flatMap(run => run.flatMap(r => r.c))) * 1.12;
            const Y = c => gy + gh - c / cmax * gh;
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` + line(gx, gy + gh, gx + gw, gy + gh, BK.ink, 1.6) + line(gx, gy + gh, gx, gy - 10, BK.ink, 1.6);
            s += `<text transform="translate(${gx - 34} ${gy + gh / 2}) rotate(-90)" font-size="17" text-anchor="middle" style="fill:${BK.ink}">Concentration${key.startsWith('hi') ? ' / 10⁻² M' : ''}</text>`;
            const tNow = live ? Math.min(p.at, R.T) : R.T;
            const curve = (run, i, X) => { const pts = []; run.forEach(r => { if (r.t <= tNow + 1e-9 && r.t % 0.05 < 0.011) pts.push(`${num(X(r.t), 1)},${num(Y(r.c[i]), 1)}`); }); return pts.join(' '); };
            // where the curves level off: the first time the rates agree to 1%
            const eqT = run => { const r = run.find(q => q.t > (R.t1 || 0) + 0.05 && Math.abs(q.rf - q.rb) < 0.01 * Math.max(q.rf, q.rb)); return r ? r.t : R.T; };
            if (both) {
                const half = gw / 2, XL = t => gx + t / R.T * half * 1.0, XR = t => gx + gw - t / R.T * half * 1.0;
                [[all[0], XL], [all[1], XR]].forEach(([run, X]) => R.names.forEach((n, i) => {
                    if (run === all[0] && i === 1) return; if (run === all[1] && i === 1) return;     // I₂ equals H₂ in both runs: one curve, labelled "H₂, I₂"
                    s += `<g data-figpart="${id}:curve-${i}"><polyline points="${curve(run, i, X)}" style="fill:none;stroke:${i === 2 ? '#1F3FA0' : '#D0392B'}" stroke-width="2.6"/></g>`; }));
                s += line(gx + half, gy, gx + half, gy + gh, BK.ink, 1.2, '3 5') + tx(gx + half, gy + gh + 24, 'Equilibrium', { size: 16, anchor: 'middle' });
                s += tx(gx + 10, gy + gh + 24, 'Time →', { size: 16 }) + tx(gx + gw - 10, gy + gh + 24, '← Time', { size: 16, anchor: 'end' });
                const e = all[0][all[0].length - 1].c;
                s += tx(gx + half * 0.55, Y(e[2]) - 14, 'HI', { size: 17, anchor: 'middle' }) + tx(gx + half * 0.55, Y(e[0]) - 12, 'H₂, I₂', { size: 17, anchor: 'middle' })
                    + tx(gx + gw - half * 0.4, Y(e[2]) - 50, 'HI', { size: 17, anchor: 'middle' }) + tx(gx + gw - half * 0.4, Y(e[0]) - 12, 'H₂, I₂', { size: 17, anchor: 'middle' });
                s += tx(gx + 6, 22, 'from H₂ + I₂', { size: 15, color: C.pencil }) + tx(gx + gw - 6, 22, 'from HI', { size: 15, anchor: 'end', color: C.pencil });
            } else {
                const run = all[0], X = t => gx + t / R.T * gw;
                R.names.forEach((n, i) => {
                    if ((key === 'generic' && (i === 1 || i === 3)) || (key === 'hi' && i === 1)) return;       // the book draws "A or B", "C or D"; [I₂] = [H₂] when both start equal
                    const c = key === 'generic' ? '#D0392B' : EK_COL[i];
                    const lab = key === 'generic' ? (i === 0 ? 'A or B' : 'C or D') : key === 'haber' ? `${['Dinitrogen', 'Dihydrogen', 'Ammonia'][i]} (${n})` : key === 'hi' && i === 0 ? '[H₂], [I₂]' : `[${n}]`;
                    const last = run.filter(r => r.t <= tNow + 1e-9).pop();
                    s += `<g data-figpart="${id}:curve-${i}"><polyline points="${curve(run, i, X)}" style="fill:none;stroke:${key === 'generic' && i === 2 ? '#1F3FA0' : c}" stroke-width="2.6"/>`
                        + (key === 'hi_add' ? (tNow > R.t1 + 0.3 ? tx(Math.min(X(last.t), gx + gw) - 4, Y(last.c[i]) - 8, lab, { size: 15, anchor: 'end', color: c }) : tx(gx + 8 + i * 40, Y(run[0].c[i]) - 8, lab, { size: 15, color: c })) : tx(Math.min(X(last.t), gx + gw - 4) - 6, Y(last.c[i]) - 10, lab, { size: 16, anchor: 'end', color: key === 'generic' ? BK.ink : c }))
                        + '</g>';
                });
                if (key === 'hi_add') {
                    s += line(X(R.t1), gy - 10, X(R.t1), gy + gh, BK.ink, 1.2, '3 4') + tx(X(R.t1), gy + gh + 22, 'H₂ added (t₁)', { size: 15, anchor: 'middle', color: C.plus });
                    const t2 = eqT(run); if (tNow >= t2) s += line(X(t2), gy - 10, X(t2), gy + gh, BK.ink, 1.2, '3 4') + tx(X(t2) + 4, gy - 14, 't₂: equilibrium re-established', { size: 15 });
                } else {
                    const te = eqT(run); if (tNow >= te) s += `<g data-figpart="${id}:equilibrium">${line(X(te), gy, X(te), gy + gh, BK.ink, 1.2, '4 5')}${tx(Math.max(X(te), gx + 150), gy + gh + 24, 'Equilibrium', { size: 16, anchor: 'middle' })}</g>`;
                    s += tx(gx + 6, gy + gh + 24, 'Time →', { size: 16 });
                }
            }
            if (live) {        // the two rates: arrows that become equal (dynamic equilibrium), and Qc creeping to Kc
                const f = ekFacts(Object.assign({}, p, both ? { from: 'reactants' } : {})), rmax = Math.max(...ekGet(key, false).map(r => Math.max(r.rf, r.rb)), ...(R.c0r ? ekGet(key, true).map(r => Math.max(r.rf, r.rb)) : [])) || 1;
                const L = v => 18 + 200 * Math.sqrt(v / rmax), ry = 400;
                s += `<g data-figpart="${id}:rates">${tx(20, ry, 'rates now', { size: 16, weight: 700 })}`
                    + `<g data-figpart="${id}:forward">${arrowTo(120, ry - 5, 120 + L(f.forward_rate), ry - 5, C.green, 6, 14)}${tx(130 + L(f.forward_rate), ry, `forward ${num(f.forward_rate, 3)}`, { size: 15, color: C.green, weight: 700 })}</g>`
                    + `<g data-figpart="${id}:reverse">${arrowTo(120 + L(f.reverse_rate), ry + 30, 120, ry + 30, C.plus, 6, 14)}${tx(130 + L(f.reverse_rate), ry + 35, `reverse ${num(f.reverse_rate, 3)}`, { size: 15, color: C.plus, weight: 700 })}</g></g>`;
                s += `<g data-figpart="${id}:quotient">${tx(20, ry + 76, `Qc = ${num(f.Qc, 3)},  Kc = ${R.Kc}`, { size: 17, weight: 700, color: C.val })}`
                    + tx(20, ry + 102, f.at_equilibrium ? 'Equal rates: no further change, but both reactions go on.' : key === 'hi_add' && f.time < R.t1 ? 'At equilibrium. H₂ will be added at t₁.' : f.Qc < R.Kc ? 'Forward faster: reactants still being used up.' : 'Reverse faster: products turning back.', { size: 16, color: f.at_equilibrium ? C.green : BK.ink }) + '</g>';
                if (key === 'hi') s += chipRow(20, H - 40, [['from:reactants', 'from H₂ + I₂', p.from !== 'products' && p.from !== 'both'], ['from:products', 'from HI', p.from === 'products'], ['from:both', 'both', p.from === 'both']]);
            }
            return svgWrap(id, W, H, s, label || { generic: 'Attainment of chemical equilibrium', haber: 'Depiction of equilibrium for N₂ + 3H₂ ⇌ 2NH₃', hi: 'Equilibrium in H₂ + I₂ ⇌ 2HI attained from either direction', hi_add: 'Effect of adding H₂ on the H₂ + I₂ ⇌ 2HI equilibrium' }[key]);
        }
    });

    /* ---------------------------------------------------------------- tool: water_transfer (Fig 6.3) */
    // NCERT activity: 100 mL cylinders (area 5 cm²), 50 mL of water in cylinder 1; tube 1 (5 mm bore) carries a tube-full
    // of cylinder 1's depth to cylinder 2, tube 2 (4 mm) carries cylinder 2's depth back. Levels stop changing when
    // a₁h₁ = a₂h₂, although water still moves both ways.
    const WT = { A: 5, V: 50, a1: Math.PI * 0.25 * 0.25, a2: Math.PI * 0.2 * 0.2, PLAY: 16 };
    const wtRounds = t => (t < 4 ? t / 0.8 : 5 + (t - 4) * 10);
    function wtState(n) {
        let h1 = WT.V / WT.A, h2 = 0, m1 = 0, m2 = 0;
        const N = Math.floor(n);
        for (let i = 0; i < N; i++) { m1 = WT.a1 * h1; h1 -= m1 / WT.A; h2 += m1 / WT.A; m2 = WT.a2 * h2; h2 -= m2 / WT.A; h1 += m2 / WT.A; }
        if (!N) { m1 = WT.a1 * h1; m2 = 0; }
        return { round: N, h1, h2, v1: h1 * WT.A, v2: h2 * WT.A, moved12: m1, moved21: m2 };
    }
    function wtFacts(p) {
        const n = p.at != null ? wtRounds(p.at) : 80, s = wtState(n), e = wtState(400);
        return { round: s.round, cylinder1_mL: +s.v1.toFixed(1), cylinder2_mL: +s.v2.toFixed(1), per_round_1to2_mL: +s.moved12.toFixed(2), per_round_2to1_mL: +s.moved21.toFixed(2),
                 equilibrium_1_mL: +e.v1.toFixed(1), equilibrium_2_mL: +e.v2.toFixed(1), steady: Math.abs(s.moved12 - s.moved21) < 0.01 };
    }
    F.register('water_transfer', {
        title: 'Dynamic equilibrium modelled with two cylinders and two glass tubes',
        use_when: 'NCERT §6.2, Fig 6.3: water is carried from cylinder 1 to 2 with one tube and back with another of different '
            + 'bore. Each tube carries water in proportion to the depth it dips into, so the transfers become equal and the '
            + 'levels stop changing, at different heights, while water keeps moving both ways (levels = concentrations, '
            + 'transfers = rates). Play moves the tubes and plots the levels.',
        subjects: ['Chemistry'],
        params: { at: { type: 'number', min: 0, desc: `Play time, s (0–${WT.PLAY}); absent: the book's initial and final stages` } },
        parts: 'cylinder-1, cylinder-2, tube-1, tube-2, graph',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? WT.PLAY : 0), label: 't' },
        compute: wtFacts,
        readout(p) {
            if (p.at == null) return [];
            const f = wtFacts(p);
            return [['transfer round', String(f.round)], ['cylinder 1 / cylinder 2', `${num(f.cylinder1_mL, 1)} mL / ${num(f.cylinder2_mL, 1)} mL`],
                    ['each round carries', `1 → 2: ${num(f.per_round_1to2_mL, 2)} mL, 2 → 1: ${num(f.per_round_2to1_mL, 2)} mL`, f.steady ? 'good' : null]];
        },
        render(p, id, label) {
            const cyl = (x, y, vol, k, tag, h = 230) => {
                const w = 56, lv = vol / 100;
                let s = `<g data-figpart="${id}:cylinder-${k}">${glassBeaker(x, y, w, h, lv, 'rgba(200,60,160,.45)', { stroke: '#4E5A6A' })}`;
                for (let i = 1; i < 10; i++) s += line(x + 4, y + h - i * h / 10, x + (i % 5 ? 14 : 22), y + h - i * h / 10, '#4E5A6A', 1);
                s += `<path d="M${x - 16},${y + h + 4} H${x + w + 16} L${x + w + 8},${y + h + 12} H${x - 8} Z" style="fill:#8E99A8"/>` + tx(x + w / 2, y + h + 32, tag, { size: 16, anchor: 'middle' }) + '</g>';
                return s;
            };
            if (p.at == null) {
                const W = 600, H = 330, f = wtFacts({});
                let s = cyl(40, 40, 50, 1, '1') + cyl(150, 40, 0, 2, '2') + cyl(360, 40, f.cylinder1_mL, 1, '1') + cyl(470, 40, f.cylinder2_mL, 2, '2');
                s += tx(130, 322, '(a) initial stage', { size: 16, anchor: 'middle' }) + tx(450, 322, '(b) final stage', { size: 16, anchor: 'middle' });
                return svgWrap(id, W, H, s, label || 'Demonstrating dynamic nature of equilibrium');
            }
            const f = wtFacts(p), W = 600, H = 660, n = wtRounds(p.at), ph = n - Math.floor(n), cy = 230, ch = 180;
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` + cyl(110, cy, f.cylinder1_mL, 1, 'cylinder 1', ch) + cyl(290, cy, f.cylinder2_mL, 2, 'cylinder 2', ch);
            // the tubes: tube 1 dips in 1 and moves to 2 in the first half of a round, tube 2 the other way in the second half
            const TL = 185, down = cy + ch - 4, up = cy - 14;
            const tube = (k, x, yb, full, bore) => `<g data-figpart="${id}:tube-${k}"><rect x="${num(x - bore / 2, 1)}" y="${num(yb - TL, 1)}" width="${bore}" height="${TL}" style="fill:${full ? 'rgba(200,60,160,.45)' : 'rgba(255,255,255,.6)'};stroke:#2B3550" stroke-width="1.2"/>${tx(x + bore / 2 + 4, yb - TL + 14, `tube ${k} (${k === 1 ? 5 : 4} mm)`, { size: 13 })}</g>`;
            const u = n < 5 ? ph : 0.25, mv = q => ease(clamp(q, 0, 1));
            const lift = (a, b) => (u < a || u > b ? down : up + (down - up) * (1 - Math.min(1, Math.min(u - a, b - u) / 0.06)));
            const x1 = lerp(132, 312, mv((u - 0.1) / 0.3)), x2 = lerp(318, 144, mv((u - 0.6) / 0.3));
            s += tube(1, x1, n < 5 ? lift(0.06, 0.44) : down, u >= 0.05 && u <= 0.42, 10) + tube(2, x2, n < 5 ? lift(0.56, 0.94) : down, u >= 0.55 && u <= 0.92, 8);
            s += tx(20, 24, n < 5 ? `Round ${f.round + 1}: tube 1 takes 1 → 2, tube 2 takes 2 → 1` : `Round ${f.round}: the transfers keep going`, { size: 17, weight: 700 });
            // the level graph against round number
            const gx = 420, gy = 220, gw = 160, gh = 190, N = 125, X = r => gx + r / N * gw, Y = v => gy + gh - v / 50 * gh;
            let g = line(gx, gy + gh, gx + gw, gy + gh, BK.ink, 1.2) + line(gx, gy + gh, gx, gy, BK.ink, 1.2) + tx(gx + gw, gy + gh + 18, 'rounds →', { size: 13, anchor: 'end' }) + tx(gx, gy - 8, 'mL in each', { size: 13 });
            const a = [], b = []; for (let r = 0; r <= Math.min(N, f.round); r++) { const q = wtState(r); a.push(`${num(X(r), 1)},${num(Y(q.v1), 1)}`); b.push(`${num(X(r), 1)},${num(Y(q.v2), 1)}`); }
            g += `<polyline points="${a.join(' ')}" style="fill:none;stroke:#B0307A" stroke-width="2.2"/><polyline points="${b.join(' ')}" style="fill:none;stroke:#1F6FB2" stroke-width="2.2"/>`;
            g += tx(gx + gw - 2, Y(f.equilibrium_1_mL) + 16, '1', { size: 14, anchor: 'end', color: '#B0307A', weight: 700 }) + tx(gx + gw - 2, Y(f.equilibrium_2_mL) - 6, '2', { size: 14, anchor: 'end', color: '#1F6FB2', weight: 700 });
            s += `<g data-figpart="${id}:graph">${g}</g>`;
            const L = v => 12 + v * 90;
            s += tx(20, 500, 'carried each round', { size: 16, weight: 700 }) + arrowTo(30, 530, 30 + L(f.per_round_1to2_mL), 530, '#B0307A', 6, 14) + tx(40 + L(f.per_round_1to2_mL), 535, `1 → 2: ${num(f.per_round_1to2_mL, 2)} mL`, { size: 15, color: '#B0307A' })
                + arrowTo(30 + L(f.per_round_2to1_mL), 565, 30, 565, '#1F6FB2', 6, 14) + tx(40 + L(f.per_round_2to1_mL), 570, `2 → 1: ${num(f.per_round_2to1_mL, 2)} mL`, { size: 15, color: '#1F6FB2' });
            s += tx(20, 614, f.steady ? 'Equal amounts each way: the levels stay, but water still moves.' : 'The wider tube carries more while cylinder 1 is deeper.', { size: 16, color: f.steady ? C.green : BK.ink });
            s += tx(20, 640, 'Levels stand for concentrations, transfers for the two rates.', { size: 15, color: C.pencil });
            return svgWrap(id, W, H, s, label || 'Two cylinders reaching dynamic equilibrium');
        }
    });

    /* ---------------------------------------------------------------- tool: kc_extent (Figs 6.6, 6.7) */
    // Fig 6.6 for A ⇌ B: fraction converted = K / (1 + K). Fig 6.7 with the book's Problem: H₂ + I₂ ⇌ 2HI at 700 K,
    // Kc = 57.0, [H₂] 0.10, [I₂] 0.20, [HI] 0.40 M → Qc 8.0 < Kc; the mixture is solved for the amount x that reacts.
    const KC_HI = 57.0, KC_START = { less: [0.10, 0.20, 0.40], equal: null, more: [0.10, 0.20, 1.60] };
    function kcSolve(c0) {        // x reacting forward (negative: reverse) so that (HI + 2x)² / ((H₂ − x)(I₂ − x)) = Kc
        const g = x => (c0[2] + 2 * x) ** 2 - KC_HI * (c0[0] - x) * (c0[1] - x);
        let lo = -c0[2] / 2 + 1e-9, hi = Math.min(c0[0], c0[1]) - 1e-9;
        for (let i = 0; i < 80; i++) { const m = (lo + hi) / 2; if (g(m) > 0) hi = m; else lo = m; }
        return (lo + hi) / 2;
    }
    const KC_PLAY = 5;
    function kcFacts(p) {
        if ((p.view || 'scale') === 'scale') {
            const lg = p.log_k != null ? p.log_k : 0, K = Math.pow(10, lg), fr = K / (1 + K);
            return { Kc: +K.toPrecision(3), product_fraction: +fr.toFixed(4), extent: lg < -3 ? 'reaction hardly proceeds' : lg > 3 ? 'reaction proceeds almost to completion' : 'both reactants and products present at equilibrium' };
        }
        const k = p.case || 'less', c0 = KC_START[k] || (() => { const x = kcSolve(KC_START.less); return [0.10 - x, 0.20 - x, 0.40 + 2 * x]; })();
        const xe = kcSolve(c0), u = p.at != null ? ease(clamp(p.at / (KC_PLAY - 1), 0, 1)) : 0, x = xe * u, c = [c0[0] - x, c0[1] - x, c0[2] + 2 * x], Q = c[2] ** 2 / (c[0] * c[1]);
        return { case: k, start: c0.map(v => +v.toFixed(3)), now: c.map(v => +v.toFixed(3)), Qc: +Q.toPrecision(3), Kc: KC_HI, direction: Math.abs(xe) < 1e-4 ? 'none: at equilibrium' : xe > 0 ? 'forward (more HI)' : 'reverse (more H₂ and I₂)', at_equilibrium: Math.abs(Q - KC_HI) / KC_HI < 0.01 };
    }
    const KC_EX = [['NO from N₂ + O₂, 298 K', 4.8e-31], ['N₂O₄ ⇌ 2NO₂, 298 K', 4.64e-3], ['H₂ + I₂ ⇌ 2HI, 700 K', 57.0]];
    F.register('kc_extent', {
        title: 'What Kc tells: the extent of a reaction, and Qc against Kc for its direction',
        use_when: 'NCERT §6.6, Figs 6.6 and 6.7: a large Kc (> 10³) means products dominate, a small one (< 10⁻³) that the reaction '
            + 'hardly goes, in between both are present. Compare Qc with Kc: Qc < Kc goes forward, Qc > Kc backward, Qc = Kc no '
            + 'change. Uses the book\'s H₂ + I₂ ⇌ 2HI (Kc = 57.0 at 700 K, Qc = 8.0) and solves for where the mixture ends.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['scale', 'direction'], desc: 'Fig 6.6 (default) or Fig 6.7' },
            log_k: { type: 'number', min: -8, max: 8, desc: 'scale: log₁₀ Kc (slider)' },
            case: { type: 'string', enum: ['less', 'equal', 'more'], desc: 'direction: the starting mixture, Qc < Kc (the book\'s problem), = or >' },
            at: { type: 'number', min: 0, desc: `direction: Play time, s (0–${KC_PLAY}): the mixture moves to equilibrium` }
        },
        parts: 'scale, marker, mixture, qc, kc, arrow',
        example: { view: 'scale' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return (p.view || 'scale') === 'scale' && p.log_k != null ? [{ param: 'log_k', label: 'log₁₀ Kc', min: -8, max: 8, step: 0.5 }] : []; },
        animate: { param: 'at', end: p => (p.view === 'direction' && p.at != null ? KC_PLAY : 0), label: 't' },
        tappable: p => p.view === 'direction' || p.log_k != null,
        act(p, a) { const [k, v] = a.split(':'); if (k === 'case') return Object.assign({}, p, { case: v }); if (k === 'k') return Object.assign({}, p, { log_k: +v }); return null; },
        compute: kcFacts,
        readout(p) {
            const f = kcFacts(p);
            if ((p.view || 'scale') === 'scale') return p.log_k == null ? [] : [['Kc', `${num(f.Kc, 3)}`], ['for A ⇌ B at equilibrium', `${num(f.product_fraction * 100, 1)}% is B`], ['so', f.extent, 'note']];
            return [['now', `[H₂] ${num(f.now[0], 3)}, [I₂] ${num(f.now[1], 3)}, [HI] ${num(f.now[2], 3)} M`], ['Qc vs Kc', `${num(f.Qc, 3)} vs ${f.Kc}`, f.at_equilibrium ? 'good' : null], ['net reaction', f.direction]];
        },
        render(p, id, label) {
            const f = kcFacts(p);
            if ((p.view || 'scale') === 'scale') {
                const live = p.log_k != null, W = 620, H = live ? 400 : 200, sx = 120, sw = 380, y = 70, X = lg => sx + (clamp(lg, -8, 8) + 8) / 16 * sw;
                let s = `<g data-figpart="${id}:scale"><path d="M${sx},${y - 18} H${sx + sw - 20} V${y - 30} L${sx + sw + 20},${y} L${sx + sw - 20},${y + 30} V${y + 18} H${sx} Z" style="fill:#E3F4DF;stroke:${BK.ink}" stroke-width="1.4"/>`
                    + tx(sx + sw / 2, y + 6, 'Kc', { size: 19, anchor: 'middle', weight: 700 }) + tx(sx - 8, y + 6, 'Negligible', { size: 16, anchor: 'end' }) + tx(sx + sw + 26, y - 4, 'Extremely', { size: 16 }) + tx(sx + sw + 26, y + 16, 'large', { size: 16 });
                [[-3, '10⁻³'], [0, '1'], [3, '10³']].forEach(([lg, t]) => { s += line(X(lg), y + 18, X(lg), y + 30, BK.ink, 1.4) + tx(X(lg), y + 48, t, { size: 15, anchor: 'middle' }); });
                s += tx(sx - 20, y + 84, 'Reaction hardly', { size: 15 }) + tx(sx - 20, y + 102, 'proceeds', { size: 15 }) + tx(X(0), y + 84, 'Both reactants and products', { size: 15, anchor: 'middle' }) + tx(X(0), y + 102, 'present at equilibrium', { size: 15, anchor: 'middle' })
                    + tx(sx + sw + 70, y + 84, 'Reaction proceeds', { size: 15, anchor: 'end' }) + tx(sx + sw + 70, y + 102, 'almost to completion', { size: 15, anchor: 'end' }) + '</g>';
                if (!live) return svgWrap(id, W, H, s, label || 'Dependence of extent of reaction on Kc');
                s += `<g data-figpart="${id}:marker">${line(X(p.log_k), y - 34, X(p.log_k), y + 30, C.plus, 3)}${tx(X(p.log_k), y - 40, `Kc = ${num(f.Kc, 3)}`, { size: 16, anchor: 'middle', weight: 700, color: C.plus })}</g>`;
                // 40 molecules of A ⇌ B at equilibrium: how many are B
                const nB = Math.round(f.product_fraction * 40);
                let m = tx(20, 200, `A ⇌ B at equilibrium: ${40 - nB} A (red), ${nB} B (blue) out of 40`, { size: 16, weight: 700 });
                for (let i = 0; i < 40; i++) m += circle(40 + (i % 20) * 28, 230 + Math.floor(i / 20) * 28, 10, i < 40 - nB ? '#E57373' : '#5C9BE0', BK.ink, 1);
                s += `<g data-figpart="${id}:mixture">${m}</g>` + tx(20, 310, 'examples (tap):', { size: 15, color: C.pencil });
                s += chipRow(20, 322, KC_EX.slice(0, 2).map(([t, K]) => [`k:${clamp(Math.round(Math.log10(K) * 2) / 2, -8, 8)}`, t, false])) + chipRow(20, 358, KC_EX.slice(2).map(([t, K]) => [`k:${Math.round(Math.log10(K) * 2) / 2}`, t, false]));
                return svgWrap(id, W, H, s, label || 'Dependence of extent of reaction on Kc');
            }
            // Fig 6.7: Qc and Kc as bars (log scale), the reaction arrow, and the concentrations moving
            const W = 620, H = 520, by = 300, bh = 220, Yl = v => by - (Math.log10(v) + 1) / 4 * bh, live = p.at != null;
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>`;
            if (!live) {
                [[0.6, 57], [3, 57], [12, 57]].forEach(([q, k], i) => {
                    const x0 = 40 + i * 195, qq = [8, 57, 230][i];
                    s += `<rect x="${x0}" y="${Yl(qq)}" width="56" height="${by - Yl(qq)}" style="fill:#C8EBC8;stroke:${BK.ink}"/><rect x="${x0 + 60}" y="${Yl(57)}" width="56" height="${by - Yl(57)}" style="fill:#2C9CDB;stroke:${BK.ink}"/>`
                        + tx(x0 + 28, Yl(qq) - 8, 'Qc', { size: 16, anchor: 'middle', weight: 700 }) + tx(x0 + 88, Yl(57) - 8, 'Kc', { size: 16, anchor: 'middle', weight: 700 })
                        + tx(x0 + 58, by + 24, ['Reactants → Products', 'at equilibrium', 'Reactants ← Products'][i], { size: 15, anchor: 'middle' });
                });
                return svgWrap(id, W, H - 180, s, label || 'Predicting the direction of the reaction');
            }
            const x0 = 80;
            s += `<g data-figpart="${id}:qc"><rect x="${x0}" y="${num(Yl(f.Qc), 1)}" width="80" height="${num(by - Yl(f.Qc), 1)}" style="fill:#C8EBC8;stroke:${BK.ink}"/>${tx(x0 + 40, Yl(f.Qc) - 8, `Qc = ${num(f.Qc, 3)}`, { size: 17, anchor: 'middle', weight: 700 })}</g>`;
            s += `<g data-figpart="${id}:kc"><rect x="${x0 + 100}" y="${Yl(KC_HI)}" width="80" height="${by - Yl(KC_HI)}" style="fill:#2C9CDB;stroke:${BK.ink}"/>${tx(x0 + 140, Yl(KC_HI) - 8, `Kc = ${KC_HI}`, { size: 17, anchor: 'middle', weight: 700 })}</g>`;
            s += line(40, by, 300, by, BK.ink, 1.4) + tx(40, by + 22, 'bars on a log scale', { size: 13, color: C.pencil });
            const dirTxt = f.at_equilibrium ? 'Qc = Kc: no net change' : f.Qc < KC_HI ? 'Qc < Kc: net reaction forward →' : 'Qc > Kc: net reaction ← backward';
            s += `<g data-figpart="${id}:arrow">${tx(320, 70, dirTxt, { size: 18, weight: 700, color: f.at_equilibrium ? C.green : C.plus })}</g>`;
            // concentration bars
            const vm = Math.max(...f.start, kcSolve(f.start) * 2 + f.start[2]) * 1.1;
            const cb = (v, i, n) => `<rect x="${330 + i * 90}" y="${num(280 - v / vm * 150, 1)}" width="60" height="${num(v / vm * 150, 1)}" style="fill:${EK_COL[i]};opacity:.75"/>` + tx(360 + i * 90, 300, n, { size: 16, anchor: 'middle' }) + tx(360 + i * 90, 274 - v / vm * 150, num(v, 3), { size: 15, anchor: 'middle' });
            s += tx(330, 100, 'H₂ + I₂ ⇌ 2HI, mol L⁻¹', { size: 15, color: C.pencil }) + f.now.map((v, i) => cb(v, i, ['H₂', 'I₂', 'HI'][i])).join('');
            s += tx(20, 360, `Start: [H₂] ${f.start[0]}, [I₂] ${f.start[1]}, [HI] ${f.start[2]} M`, { size: 16 });
            s += tx(20, 388, `Qc = [HI]² / ([H₂][I₂]) = ${num(f.Qc, 3)}`, { size: 16 });
            s += tx(20, 416, f.at_equilibrium ? 'The mixture has reached Kc: equilibrium.' : 'Press Play: the mixture changes until Qc reaches Kc.', { size: 16, color: f.at_equilibrium ? C.green : C.pencil });
            s += chipRow(20, 460, [['case:less', 'Qc < Kc', f.case === 'less'], ['case:equal', 'Qc = Kc', f.case === 'equal'], ['case:more', 'Qc > Kc', f.case === 'more']]);
            return svgWrap(id, W, H, s, label || 'Predicting the direction of the reaction');
        }
    });

    /* ---------------------------------------------------------------- tool: no2_temperature (Fig 6.9) */
    // 2NO₂ ⇌ N₂O₄: ΔH° = −57.2 kJ mol⁻¹ (the book), ΔS° = −176.1 J K⁻¹ mol⁻¹ (from ΔG° = −4.73 kJ at 298 K, standard
    // tables), so Kp(T) = exp(−(ΔH − TΔS)/RT) in bar⁻¹; at a total of 1 bar the NO₂ part x solves Kp = (1 − x)/x².
    const NO2 = { dH: -57200, dS: -176.1 };
    function no2Facts(T) {
        const Kp = Math.exp(-(NO2.dH - T * NO2.dS) / (8.314 * T)), x = (-1 + Math.sqrt(1 + 4 * Kp)) / (2 * Kp);
        return { T_K: T, Kp_per_bar: +Kp.toPrecision(3), p_NO2_bar: +x.toFixed(3), p_N2O4_bar: +(1 - x).toFixed(3), brown: +x.toFixed(3) };
    }
    const NO2_BATH = [[270, 'Beaker filled with freezing mixture at 270 K'], [298, 'Water at room temperature 298 K'], [363, 'Water at 363 K']];
    F.register('no2_temperature', {
        title: 'Effect of temperature on 2NO₂ ⇌ N₂O₄: brown NO₂ fades in the cold and deepens in the heat',
        use_when: 'NCERT §6.8, Fig 6.9: the dimerisation of brown NO₂ to colourless N₂O₄ gives out heat (ΔH = −57.2 kJ mol⁻¹), so '
            + 'cooling favours N₂O₄ (paler) and heating favours NO₂ (browner); unlike a concentration change, temperature changes '
            + 'K itself. Kp and the mixture are worked out from ΔH and ΔS at 1 bar; slide the temperature or tap a bath.',
        subjects: ['Chemistry'],
        params: {
            T: { type: 'number', min: 250, max: 380, desc: 'temperature of the tube, K (a slider; absent: the book\'s three baths)' },
            molecules: { type: 'boolean', desc: 'false hides the molecule view' }
        },
        parts: 'bath-270, bath-298, bath-363, tube, molecules, constant',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return p.T != null ? [{ param: 'T', label: 'temperature', min: 250, max: 380, step: 1, unit: 'K' }] : []; },
        tappable: p => p.T != null,
        act(p, a) { const [k, v] = a.split(':'); return k === 'T' ? Object.assign({}, p, { T: +v }) : null; },
        compute(p) { return no2Facts(p.T || 298); },
        readout(p) {
            if (p.T == null) return [];
            const f = no2Facts(p.T), r = no2Facts(298);
            return [['Kp at ' + f.T_K + ' K', `${num(f.Kp_per_bar, 3)} bar⁻¹ (${num(r.Kp_per_bar, 3)} at 298 K)`], ['at 1 bar', `NO₂ ${num(f.p_NO2_bar * 100, 0)}%, N₂O₄ ${num(f.p_N2O4_bar * 100, 0)}%`],
                    ['so', p.T < 298 ? 'colder: the exothermic forward reaction is favoured, less brown' : p.T > 298 ? 'hotter: the endothermic back reaction is favoured, more brown' : 'room temperature', 'note']];
        },
        render(p, id, label) {
            const live = p.T != null, W = 620;
            const tubeAt = (x, y, T, k, wide) => {
                const f = no2Facts(T), bw = wide ? 180 : 150, bh = 150, cold = T < 285, hot = T > 330;
                const bath = cold ? '#FFFFFF' : hot ? 'rgba(130,190,240,.85)' : 'rgba(150,200,240,.6)';
                let s = `<g data-figpart="${id}:bath-${k}"${live ? ` data-act="T:${k}" tabindex="0" role="button" aria-label="${k} K" style="cursor:pointer"` : ''}>`;
                s += glassBeaker(x, y + 40, bw, bh, 0.8, bath, { stroke: '#4E5A6A' });
                if (cold) { const r = rnd(5); for (let i = 0; i < 40; i++) s += circle(x + 8 + r() * (bw - 16), y + 80 + r() * (bh - 50), 3 + r() * 3, '#EEF2F6', '#C3CCD6', 0.8); }
                if (hot) for (let i = 0; i < 3; i++) s += `<path d="M${x + 30 + i * 50},${y + 30} q8,-10 0,-20 q-8,-10 0,-20" style="fill:none;stroke:#D0392B" stroke-width="2"/>`;
                const n = wide ? 1 : (k === 298 ? 2 : 1), tw = 22;
                for (let j = 0; j < n; j++) {
                    const tx0 = x + bw / 2 - (n * 34) / 2 + j * 34 + 6;
                    s += `<rect x="${tx0}" y="${y + 10}" width="${tw}" height="150" rx="11" style="fill:rgba(140,70,20,${num(0.08 + 0.85 * f.brown, 2)});stroke:#5A3A20" stroke-width="1.4"/><rect x="${tx0 - 2}" y="${y + 4}" width="${tw + 4}" height="12" rx="3" style="fill:#4A3020"/>`;
                }
                return s + '</g>';
            };
            if (!live) {
                let s = '';
                NO2_BATH.forEach(([T, t], i) => { s += tubeAt(20 + i * 205, 10, T, T, false); wrap(t, 20).forEach((ln, k) => { s += tx(95 + i * 205, 228 + k * 18, ln, { size: 14, anchor: 'middle' }); }); s += tx(95 + i * 205, 210, `(${i + 1})`, { size: 14, anchor: 'middle' }); });
                return svgWrap(id, W, 280, s, label || 'Effect of temperature on equilibrium for 2NO₂ ⇌ N₂O₄');
            }
            const f = no2Facts(p.T), H = 560;
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` + `<g data-figpart="${id}:tube">${tubeAt(30, 40, p.T, 'now', true)}</g>`;
            s += tx(120, 30, `${p.T} K`, { size: 22, anchor: 'middle', weight: 700, color: p.T < 285 ? C.minusC : p.T > 330 ? C.plus : BK.ink });
            // molecules: 24 N atoms shared between NO₂ (brown) and N₂O₄ (pale pairs) in the computed mole ratio
            if (p.molecules !== false) {
                const nNO2 = Math.round(24 * f.p_NO2_bar / (f.p_NO2_bar + 2 * f.p_N2O4_bar)) , nDim = (24 - nNO2) / 2, r = rnd(17);
                let m = `<rect x="250" y="40" width="350" height="200" rx="10" style="fill:#FFFFFF;stroke:#B9BEC8"/>` + tx(260, 62, 'inside the tube', { size: 15, color: C.pencil });
                const spots = []; for (let i = 0; i < 18; i++) spots.push([270 + (i % 6) * 54 + r() * 14, 80 + Math.floor(i / 6) * 52 + r() * 14]);
                let k = 0;
                for (let i = 0; i < Math.floor(nDim) && k < spots.length; i++, k++) { const [x, y] = spots[k]; m += circle(x, y, 8, '#E9E2D6', '#8A7A60', 1.2) + circle(x + 15, y, 8, '#E9E2D6', '#8A7A60', 1.2) + line(x + 8, y, x + 7, y, '#8A7A60', 2); }
                for (let i = 0; i < nNO2 && k < spots.length; i++, k++) { const [x, y] = spots[k]; m += circle(x + 7, y, 9, '#8B4513', '#4A2508', 1.2); }
                m += circle(270, 228, 7, '#8B4513') + tx(282, 233, 'NO₂ (brown)', { size: 14 }) + circle(400, 228, 7, '#E9E2D6', '#8A7A60') + circle(413, 228, 7, '#E9E2D6', '#8A7A60') + tx(426, 233, 'N₂O₄ (colourless)', { size: 14 });
                s += `<g data-figpart="${id}:molecules">${m}</g>`;
            }
            s += `<g data-figpart="${id}:constant">${tx(250, 280, '2NO₂ ⇌ N₂O₄    ΔH = −57.2 kJ mol⁻¹', { size: 17, weight: 700 })}`
                + tx(250, 306, `Kp = ${num(f.Kp_per_bar, 3)} bar⁻¹ at ${p.T} K`, { size: 16, color: C.val, weight: 700 }) + '</g>';
            // Kp against temperature, with the point
            const gx = 260, gy = 330, gw = 330, gh = 120, X = T => gx + (T - 250) / 130 * gw, Y = T => gy + gh - (Math.log10(no2Facts(T).Kp_per_bar) + 2) / 6 * gh;
            let g = line(gx, gy + gh, gx + gw, gy + gh, BK.ink, 1.2) + line(gx, gy + gh, gx, gy, BK.ink, 1.2);
            const pts = []; for (let T = 250; T <= 380; T += 2) pts.push(`${num(X(T), 1)},${num(Y(T), 1)}`);
            g += `<polyline points="${pts.join(' ')}" style="fill:none;stroke:${C.plus}" stroke-width="2"/>` + circle(X(p.T), Y(p.T), 6, C.val) + tx(gx + 4, gy - 6, 'Kp (log scale) falls as T rises', { size: 13, color: C.pencil }) + tx(gx + gw, gy + gh + 16, 'T / K →', { size: 13, anchor: 'end' });
            s += g;
            wrap(p.T < 290 ? 'Cooling takes heat away, so the equilibrium shifts the way that gives heat out: 2NO₂ → N₂O₄. The brown colour fades.' : p.T > 310 ? 'Heating supplies heat, so the equilibrium shifts the way that takes heat in: N₂O₄ → 2NO₂. The brown colour deepens.' : 'At room temperature both gases are present in appreciable amounts.', 70).forEach((ln, i) => { s += tx(20, 480 + i * 20, ln, { size: 15 }); });
            s += chipRow(20, 520, NO2_BATH.map(([T]) => [`T:${T}`, `${T} K`, p.T === T]));
            return svgWrap(id, W, H, s, label || 'Temperature and the NO₂ / N₂O₄ equilibrium');
        }
    });

    /* ---------------------------------------------------------------- tool: hydration (Fig 6.10) */
    // a 4 × 4 NaCl slab; Play pulls ions off the corners one at a time, water molecules turn to face each ion (O towards
    // Na⁺, an H towards Cl⁻) and surround it. Water's dielectric constant ≈ 80 cuts the attraction between ions 80-fold.
    const HD_PLAY = 9, HD_FREE = [[0, 0], [3, 3], [0, 3], [3, 0], [1, 0], [2, 3]];
    function waterMol(x, y, ang, sc = 1) {      // O at (x, y), the two H at ±52° about the direction ang (radians, from O)
        const h = (d) => [x + Math.cos(ang + d) * 12 * sc, y + Math.sin(ang + d) * 12 * sc];
        const [a, b] = [h(0.91), h(-0.91)];
        return circle(a[0], a[1], 5 * sc, '#FFFFFF', '#6B7280', 1) + circle(b[0], b[1], 5 * sc, '#FFFFFF', '#6B7280', 1) + circle(x, y, 7.5 * sc, '#E35050', '#8E2A2A', 1);
    }
    F.register('hydration', {
        title: 'Dissolving NaCl in water: water molecules pull the ions off and surround them',
        use_when: 'NCERT §6.9, Fig 6.10: NaCl is held together by attraction between Na⁺ and Cl⁻; water (dielectric constant ≈ 80) '
            + 'weakens that attraction 80-fold, and its polar molecules turn their δ− oxygen to Na⁺ and their δ+ hydrogens to Cl⁻, '
            + 'hydrating the ions so they move freely. Play pulls ions out of the crystal one after another.',
        subjects: ['Chemistry'],
        params: { at: { type: 'number', min: 0, desc: `Play time, s (0–${HD_PLAY}); absent: the book's picture` }, selected: { type: 'string', enum: ['na', 'cl'], desc: 'ring a hydrated ion (a tap)' } },
        parts: 'crystal, na, cl, water',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? HD_PLAY : 0), label: 't' },
        tappable: () => true,
        act(p, a) { const [k, v] = a.split(':'); return k === 'ion' ? Object.assign({}, p, { selected: p.selected === v ? undefined : v }) : null; },
        compute(p) { const n = p.at != null ? Math.min(HD_FREE.length, Math.floor(p.at / 1.3)) : 4; return { ions_hydrated: n, dielectric_constant: 80, force_reduced_by: 80 }; },
        readout(p) {
            const f = this.compute(p), rows = [['ions pulled into solution', String(f.ions_hydrated)], ['water weakens the ion attraction', 'about 80 times (dielectric constant ≈ 80)']];
            if (p.selected) rows.push([p.selected === 'na' ? 'Na⁺' : 'Cl⁻', p.selected === 'na' ? 'water turns its δ− oxygen towards the positive ion' : 'water turns a δ+ hydrogen towards the negative ion', 'note']);
            return rows;
        },
        render(p, id, label) {
            const W = 600, H = p.at != null ? 520 : 440, cx = 250, cy = 230, d = 34, t = p.at != null ? p.at : 6;
            let s = p.at != null ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            // the destinations of freed ions, spread round the crystal
            const dest = [[90, 90], [470, 380], [90, 380], [480, 100], [250, 70], [300, 420]];
            const ionAt = (i, j) => { const k = HD_FREE.findIndex(q => q[0] === i && q[1] === j); return k; };
            let crys = '', free = '';
            for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
                const na = (i + j) % 2 === 0, k = ionAt(i, j), x0 = cx + (i - 1.5) * d, y0 = cy + (j - 1.5) * d;
                const u = k < 0 ? 0 : clamp((t - k * 1.3) / 1.1, 0, 1), e = ease(u), x = lerp(x0, dest[k] ? dest[k][0] : x0, e), y = lerp(y0, dest[k] ? dest[k][1] : y0, e);
                const ion = (na ? circle(x, y, 12, '#B9BEC8', '#6B7280', 1.2) : circle(x, y, 17, 'rgba(120,200,240,.75)', '#3E8DC4', 1.2)) + tx(x, y + 5, na ? 'Na⁺' : 'Cl⁻', { size: 12, anchor: 'middle', weight: 700 });
                if (k < 0 || u === 0) { crys += ion; continue; }
                // hydration shell: waters fade in and turn to face the ion
                let sh = '';
                const nW = na ? 5 : 6, R = na ? 34 : 40;
                for (let w = 0; w < nW; w++) {
                    const a = w / nW * 2 * Math.PI + k, wx = x + Math.cos(a) * R, wy = y + Math.sin(a) * R;
                    const face = na ? a + Math.PI * 0 : a + Math.PI;          // Na⁺: H point away (O faces ion); Cl⁻: H towards the ion
                    sh += waterMol(wx, wy, na ? a : a + Math.PI + 0.91, 0.9);
                }
                const sel = p.selected === (na ? 'na' : 'cl') && k === (na ? 0 : 3);
                free += `<g data-figpart="${id}:${na ? 'na' : 'cl'}" data-act="ion:${na ? 'na' : 'cl'}" tabindex="0" role="button" aria-label="${na ? 'Na+' : 'Cl-'}" style="cursor:pointer"><g opacity="${num(e, 2)}">${sh}</g>${ion}${sel ? circle(x, y, R + 16, 'none', C.val, 3) : ''}</g>`;
            }
            s += `<g data-figpart="${id}:crystal">${crys}</g>${free}`;
            // a few loose water molecules in the bulk
            const r = rnd(29); let wl = '';
            for (let i = 0; i < 9; i++) wl += waterMol(30 + r() * 540, 30 + r() * 400, r() * 6.28, 0.85);
            s = s.replace(`<g data-figpart="${id}:crystal">`, `<g data-figpart="${id}:water" opacity=".7">${wl}</g><g data-figpart="${id}:crystal">`);
            if (p.at != null) {
                const n = this.compute(p).ions_hydrated;
                s += tx(20, 470, n < 1 ? 'Water molecules crowd round the crystal\'s corner ions.' : `${n} ion${n > 1 ? 's' : ''} pulled out: each wrapped in water molecules.`, { size: 16, weight: 700 });
                s += tx(20, 496, 'O (red, δ−) faces Na⁺; an H (white, δ+) faces Cl⁻. Tap an ion.', { size: 15, color: C.pencil });
            }
            return svgWrap(id, W, H, s, label || 'Dissolution of sodium chloride in water');
        }
    });

    /* ---------------------------------------------------------------- tool: proton_transfer (p 23, 24) */
    // ball-and-stick species for the Brönsted examples: atoms [element, x, y] and bonds [i, j]; the proton that moves is
    // the last H of the acid
    const PT_SP = {
        HCl: { a: [['Cl', 0, 0], ['H', 26, 0]], b: [[0, 1]], q: 0 },
        H2O: { a: [['O', 0, 0], ['H', -16, 14], ['H', 16, 14]], b: [[0, 1], [0, 2]], q: 0 },
        H3O: { a: [['O', 0, 0], ['H', -18, 12], ['H', 18, 12], ['H', 0, -22]], b: [[0, 1], [0, 2], [0, 3]], q: 1 },
        Cl: { a: [['Cl', 0, 0]], b: [], q: -1 },
        NH3: { a: [['N', 0, 0], ['H', -20, 12], ['H', 20, 12], ['H', 0, 18]], b: [[0, 1], [0, 2], [0, 3]], q: 0 },
        NH4: { a: [['N', 0, 0], ['H', -20, 12], ['H', 20, 12], ['H', 0, 18], ['H', 0, -22]], b: [[0, 1], [0, 2], [0, 3], [0, 4]], q: 1 },
        OH: { a: [['O', 0, 0], ['H', 18, 10]], b: [[0, 1]], q: -1 }
    };
    const PT_RX = {
        hcl: { left: ['HCl', 'H2O'], right: ['H3O', 'Cl'], names: ['HCl(aq)', 'H₂O(l)', 'H₃O⁺(aq)', 'Cl⁻(aq)'], roles: ['acid', 'base', 'conjugate acid', 'conjugate base'], donor: 0 },
        nh3: { left: ['NH3', 'H2O'], right: ['NH4', 'OH'], names: ['NH₃(aq)', 'H₂O(l)', 'NH₄⁺(aq)', 'OH⁻(aq)'], roles: ['base', 'acid', 'conjugate acid', 'conjugate base'], donor: 1 }
    };
    const PT_PLAY = 6;
    function ptBalls(sp, cx, cy, id, skipLast, k = 1.6) {
        const S0 = PT_SP[sp], S = { a: S0.a.map(([e, x, y]) => [e, x * k, y * k]), b: S0.b, q: S0.q }, col = { H: '#FFFFFF', O: '#E35050', N: '#4A6FD8', Cl: '#5DBB63' }, rad = { H: 8 * k, O: 13 * k, N: 13 * k, Cl: 15 * k };
        let s = '';
        S.b.forEach(([i, j]) => { if (skipLast && j === S.a.length - 1) return; s += line(cx + S.a[i][1], cy + S.a[i][2], cx + S.a[j][1], cy + S.a[j][2], '#5D6475', 4); });
        S.a.forEach(([e, x, y], k) => { if (skipLast && k === S.a.length - 1) return; s += circle(cx + x, cy + y, rad[e], col[e], '#3A4256', 1.2) + (e !== 'H' ? tx(cx + x, cy + y + 6, e, { size: 16, anchor: 'middle', weight: 700, color: e === 'Cl' || e === 'N' ? '#FFFFFF' : '#FFFFFF' }) : ''); });
        if (S.q) s += tx(cx + 22 * k, cy - 18 * k, S.q > 0 ? '+' : '−', { size: 20, weight: 700, color: S.q > 0 ? C.plus : C.minusC });
        return s;
    }
    F.register('proton_transfer', {
        title: 'Brönsted–Lowry acids and bases: a proton passes from the acid to the base',
        use_when: 'NCERT §6.10.2 (p 23, 24): HCl + H₂O ⇌ H₃O⁺ + Cl⁻ (HCl the acid, water the base) and NH₃ + H₂O ⇌ NH₄⁺ + OH⁻ (water '
            + 'the acid, ammonia the base), with conjugate pairs; and the hydrated proton H₉O₄⁺ (p 23). Play moves the proton and '
            + 'names each species as it changes.',
        subjects: ['Chemistry'],
        params: {
            reaction: { type: 'string', enum: ['hcl', 'nh3', 'h9o4'], desc: 'HCl in water (default), NH₃ in water, or the hydrated proton H₉O₄⁺' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${PT_PLAY}); absent: the book's equation with its brackets` }
        },
        parts: 'acid, base, proton, conjugate_acid, conjugate_base, adds, loses',
        example: { reaction: 'hcl' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null && p.reaction !== 'h9o4' ? PT_PLAY : 0), label: 't' },
        compute(p) { const R = PT_RX[p.reaction || 'hcl']; return R ? { species: R.names, roles: R.roles, proton_from: R.names[R.donor], proton_to: R.names[1 - R.donor] } : { cluster: 'H₉O₄⁺ = H₃O⁺ with three H₂O hydrogen bonded' }; },
        readout(p) {
            const R = PT_RX[p.reaction || 'hcl']; if (!R || p.at == null) return [];
            return [['proton donor (acid)', R.names[R.donor]], ['proton acceptor (base)', R.names[1 - R.donor]], ['conjugate pairs', `${R.names[0]} / ${R.names[p.reaction === 'nh3' ? 2 : 3]}, ${R.names[1]} / ${R.names[p.reaction === 'nh3' ? 3 : 2]}`]];
        },
        render(p, id, label) {
            const key = p.reaction || 'hcl';
            if (key === 'h9o4') {
                const W = 520, H = 330, c = [260, 150];
                const k = 1.4;
                let s = `<rect width="${W}" height="${H}" style="fill:#E3F2E1"/>` + ptBalls('H3O', c[0], c[1], id, false, k);
                const hs = [[c[0] - 18 * k, c[1] + 12 * k], [c[0] + 18 * k, c[1] + 12 * k], [c[0], c[1] - 22 * k]];
                hs.forEach(([x, y]) => {
                    const ox = x + (x - c[0]) * 1.9, oy = y + (y - c[1]) * 1.9;
                    s += line(x, y, ox, oy, '#2A3A8C', 2, '3 4') + waterMol(ox, oy, Math.atan2(oy - y, ox - x), 1.3); });
                s += tx(W - 20, H - 20, 'H₉O₄⁺', { size: 22, anchor: 'end', weight: 700 }) + tx(20, H - 46, 'H₃O⁺ (centre) holds three water molecules', { size: 15 }) + tx(20, H - 24, 'by hydrogen bonds (dotted).', { size: 15 });
                return svgWrap(id, W, H, s, label || 'The hydrated proton H₉O₄⁺');
            }
            const R = PT_RX[key], live = p.at != null, W = 640, H = live ? 400 : 260, u = live ? ease(clamp((p.at - 1) / 2.5, 0, 1)) : 1, done = !live || p.at >= 3.6;
            const xs = [80, 230, 420, 560], ey = live ? 220 : 120;
            let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            // the equation line
            s += tx(155, ey + 6, '+', { size: 22, anchor: 'middle' }) + tx(490, ey + 6, '+', { size: 22, anchor: 'middle' }) + tx(325, ey + 6, '⇌', { size: 26, anchor: 'middle' });
            R.names.forEach((n, i) => { s += `<g data-figpart="${id}:${['acid', 'base', 'conjugate_acid', 'conjugate_base'][key === 'nh3' ? [1, 0, 2, 3][i] : i]}">${tx(xs[i], ey + 6, n, { size: 19, anchor: 'middle' })}${(i < 2 || done) ? tx(xs[i], ey + 40, R.roles[i], { size: 16, anchor: 'middle', color: i < 2 ? BK.ink : C.val }) : ''}</g>`; });
            if (done) {        // the book's brackets: the base adds a proton, the acid loses one
                const add = key === 'hcl' ? [1, 2] : [0, 2], lose = key === 'hcl' ? [0, 3] : [1, 3];
                s += `<g data-figpart="${id}:adds"><path d="M${xs[add[0]]},${ey - 22} V${ey - 50} H${xs[add[1]]} V${ey - 26}" style="fill:none;stroke:${C.plus}" stroke-width="2"/>${arrowTo(xs[add[1]], ey - 40, xs[add[1]], ey - 24, C.plus, 2, 9)}${tx((xs[add[0]] + xs[add[1]]) / 2, ey - 56, 'adds proton', { size: 16, anchor: 'middle' })}</g>`;
                s += `<g data-figpart="${id}:loses"><path d="M${xs[lose[0]]},${ey + 52} V${ey + 78} H${xs[lose[1]]} V${ey + 56}" style="fill:none;stroke:${C.plus}" stroke-width="2"/>${arrowTo(xs[lose[1]], ey + 66, xs[lose[1]], ey + 54, C.plus, 2, 9)}${tx((xs[lose[0]] + xs[lose[1]]) / 2, ey + 96, 'loses proton', { size: 16, anchor: 'middle' })}</g>`;
            }
            if (live) {        // the molecules: the donor's proton jumps to the acceptor
                const dn = R.left[R.donor], ac = R.left[1 - R.donor], dx = R.donor === 0 ? 80 : 230, ax = R.donor === 0 ? 230 : 80, my = 100;
                if (u < 1) {
                    s += `<g data-figpart="${id}:${key === 'hcl' ? 'acid' : 'base'}">${ptBalls(R.left[0], R.donor === 0 ? dx : ax, my, id, R.donor === 0)}</g><g>${ptBalls(R.left[1], R.donor === 1 ? dx : ax, my, id, R.donor === 1)}</g>`;
                    const S = PT_SP[dn], hp = S.a[S.a.length - 1], from = [dx + hp[1] * 1.6, my + hp[2] * 1.6], to = [ax, my - 36], pos = [lerp(from[0], to[0], u), lerp(from[1], to[1], u) - Math.sin(u * Math.PI) * 30];
                    s += `<g data-figpart="${id}:proton">${circle(pos[0], pos[1], 8, '#FFF3A0', C.plus, 2)}${tx(pos[0], pos[1] - 12, 'H⁺', { size: 15, anchor: 'middle', weight: 700, color: C.plus })}</g>`;
                } else {
                    s += ptBalls(R.right[0], 420, my, id) + ptBalls(R.right[1], 565, my, id);
                }
                s += tx(W / 2, H - 24, u < 1 ? `${R.names[R.donor]} gives a proton (H⁺) to ${R.names[1 - R.donor]}` : 'Each side has an acid and a base: the conjugate pairs differ by one H⁺.', { size: 16, anchor: 'middle', weight: 700, color: u < 1 ? C.plus : C.green });
            }
            return svgWrap(id, W, H, s, label || (key === 'hcl' ? 'HCl gives a proton to water' : 'Water gives a proton to ammonia'));
        }
    });

    /* ---------------------------------------------------------------- tool: ph_paper (Fig 6.11) */
    // colours sampled from the book's four-strip chart, pH 0–14 (left to right), one row per indicator strip
    const PH_CHART = [["#F6B82E", "#E4A82B", "#F7B62E", "#F6B72E", "#F6B62E", "#F6B82E", "#F5B72E", "#E6AE29", "#EDB22C", "#EEB22B", "#F7B82E", "#F49952", "#E8625B", "#C03379", "#BA378F"],
        ["#E37A3C", "#F38541", "#E1793B", "#F5823F", "#F2833F", "#E77C3A", "#F3833E", "#F1853E", "#EC7F3C", "#F58345", "#F25F53", "#EF455B", "#E42E5C", "#E32F5D", "#E52F5E"],
        ["#E9B828", "#E2B526", "#F6C42C", "#F6C22A", "#F6C12C", "#E1B62C", "#B29A38", "#9E9044", "#6C775B", "#3A5872", "#3B528F", "#3A5190", "#3B528F", "#3C5291", "#3D5390"],
        ["#9D2481", "#C72791", "#DA357A", "#ED616B", "#E59845", "#F7CA2B", "#EBCB29", "#F9D826", "#FAD721", "#F9D726", "#F9D625", "#F8D622", "#F9D725", "#F8D727", "#F9D726"]];
    const PH_ITEMS = [['gastric juice', 1.2], ['lemon juice', 2.2], ['vinegar', 3.0], ['black coffee', 5.0], ['milk', 6.8], ['blood', 7.4], ['sea water', 7.8], ['milk of magnesia', 10], ['lime water', 10.5], ['0.1 M NaOH', 13]];
    const phColour = (row, pH) => { const v = clamp(pH, 0, 14), i = Math.floor(v), f = v - i, a = PH_CHART[row][i], b = PH_CHART[row][Math.min(14, i + 1)];
        const c = k => Math.round(parseInt(a.slice(1 + 2 * k, 3 + 2 * k), 16) * (1 - f) + parseInt(b.slice(1 + 2 * k, 3 + 2 * k), 16) * f);
        return `rgb(${c(0)},${c(1)},${c(2)})`; };
    F.register('ph_paper', {
        title: 'Four-strip pH paper: four colours together pin down the pH',
        use_when: 'NCERT §6.11, Fig 6.11 and the pH table: pH paper has four indicator strips that show different colours at the same '
            + 'pH; matching all four against the chart gives the pH to about 0.5. Slide the pH or tap a substance from the book\'s '
            + 'table; [H⁺] = 10^−pH and pH + pOH = 14 at 298 K.',
        subjects: ['Chemistry'],
        params: { pH: { type: 'number', min: 0, max: 14, desc: 'the test solution\'s pH (a slider; absent: the chart alone)' } },
        parts: 'chart, strip, column',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return p.pH != null ? [{ param: 'pH', label: 'pH', min: 0, max: 14, step: 0.1 }] : []; },
        tappable: p => p.pH != null,
        act(p, a) { const [k, v] = a.split(':'); return k === 'ph' ? Object.assign({}, p, { pH: +v }) : null; },
        compute(p) { const pH = p.pH != null ? p.pH : 7; return { pH, H_mol_per_L: +Math.pow(10, -pH).toPrecision(2), OH_mol_per_L: +Math.pow(10, pH - 14).toPrecision(2), pOH: +(14 - pH).toFixed(1), nature: pH < 7 ? 'acidic' : pH > 7 ? 'basic' : 'neutral' }; },
        readout(p) {
            if (p.pH == null) return [];
            const f = this.compute(p), sci = v => { const e = Math.floor(Math.log10(v) + 1e-9), m = v / Math.pow(10, e); return `${num(m, 1)} × 10${sup(String(e))}`; };
            return [['[H⁺]', `${sci(f.H_mol_per_L)} mol L⁻¹`], ['pOH', `${num(f.pOH, 1)} (pH + pOH = 14)`], ['the solution is', f.nature, 'note']];
        },
        render(p, id, label) {
            const live = p.pH != null, W = 620, cx0 = 60, cw = 36, ry0 = 40, rh = 30;
            let s = '';
            for (let k = 0; k <= 14; k++) s += tx(cx0 + k * cw + cw / 2, ry0 - 10, String(k), { size: 15, anchor: 'middle', weight: 700 });
            let ch = '';
            PH_CHART.forEach((row, r) => row.forEach((c, k) => { ch += `<rect x="${cx0 + k * cw + 2}" y="${ry0 + r * (rh + 4)}" width="${cw - 4}" height="${rh}" style="fill:${c}"/>`; }));
            s += `<g data-figpart="${id}:chart">${ch}</g>`;
            if (!live) return svgWrap(id, W, 190, s, label || 'pH paper with four strips');
            const H = 520, f = this.compute(p), xc = cx0 + p.pH * cw + cw / 2;
            s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` + s + `<g data-figpart="${id}:column"><rect x="${num(xc - cw / 2, 1)}" y="${ry0 - 4}" width="${cw}" height="${4 * (rh + 4) + 4}" rx="4" style="fill:none;stroke:${BK.ink}" stroke-width="3"/></g>`;
            // the test paper: four pads coloured for this pH
            let st = `<rect x="70" y="210" width="60" height="200" rx="4" style="fill:#FFFFFF;stroke:#8E99A8" stroke-width="1.4"/>`;
            [0, 1, 2, 3].forEach(r => { st += `<rect x="78" y="${222 + r * 44}" width="44" height="36" style="fill:${phColour(r, p.pH)};stroke:#8E99A8"/>`; });
            s += `<g data-figpart="${id}:strip">${st}${tx(100, 430, 'test paper', { size: 14, anchor: 'middle', color: C.pencil })}</g>`;
            s += tx(160, 230, `pH ${num(f.pH, 1)}: ${f.nature}`, { size: 22, weight: 700, color: f.nature === 'acidic' ? C.plus : f.nature === 'basic' ? C.minusC : C.green });
            s += tx(160, 262, `[H⁺] = ${this.readout(p)[0][1]}`, { size: 17 }) + tx(160, 288, 'Match all four pads to one column of the chart.', { size: 15, color: C.pencil });
            s += tx(160, 320, 'tap a substance (book\'s pH table):', { size: 14, color: C.pencil });
            for (let r = 0; r < 5; r++) s += chipRow(160, 332 + r * 36, PH_ITEMS.slice(r * 2, r * 2 + 2).map(([n, v]) => [`ph:${v}`, `${n} ${v}`, p.pH === v]));
            return svgWrap(id, W, H, s, label || 'pH paper with four strips');
        }
    });

    /* ---------------------------------------------------------------- tool: redox_transfer (Ch 7 p 3) */
    // 2Na + X → products: each Na gives its one 3s electron; the non-metal takes two. Play: the electrons fly across.
    const ET_RX = {
        cl2: { eq: ['2Na(s)', 'Cl₂(g)', '2Na⁺Cl⁻(s)'], acc: [['Cl', -1], ['Cl', -1]], name: 'sodium chloride' },
        o2: { eq: ['2Na(s)', '½O₂(g)', '(Na⁺)₂O²⁻(s)'], acc: [['O', -2]], name: 'sodium oxide' },
        s: { eq: ['2Na(s)', 'S(s)', '(Na⁺)₂S²⁻(s)'], acc: [['S', -2]], name: 'sodium sulphide' }
    };
    const ET_PLAY = 6;
    F.register('redox_transfer', {
        title: 'Redox as electron transfer: sodium loses electrons, the non-metal gains them',
        use_when: 'NCERT §7.2 (p 3): 2Na + Cl₂ → 2NaCl, 4Na + O₂ → 2Na₂O, 2Na + S → Na₂S. Each sodium atom loses one electron '
            + '(oxidation, Na → Na⁺ + e⁻); chlorine, oxygen or sulphur gains them (reduction). Play moves the two electrons '
            + 'across and the charges appear; the book\'s loss/gain brackets follow.',
        subjects: ['Chemistry'],
        params: {
            reaction: { type: 'string', enum: Object.keys(ET_RX), desc: 'with Cl₂ (default), O₂ or S' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${ET_PLAY}); absent: the book's three equations` }
        },
        parts: 'sodium, acceptor, electron, loss, gain',
        example: { reaction: 'cl2' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? ET_PLAY : 0), label: 't' },
        tappable: p => p.at != null,
        act(p, a) { const [k, v] = a.split(':'); return k === 'rx' && ET_RX[v] ? Object.assign({}, p, { reaction: v }) : null; },
        compute(p) { const R = ET_RX[p.reaction || 'cl2']; return { electrons_moved: 2, oxidised: 'Na (0 → +1, loses 1 e⁻ each)', reduced: R.acc.map(([e, q]) => `${e} (0 → ${q})`).join(', '), product: R.name }; },
        readout(p) { if (p.at == null) return []; const f = this.compute(p); return [['oxidation (loss of e⁻)', f.oxidised], ['reduction (gain of e⁻)', f.reduced], ['product', f.product]]; },
        render(p, id, label) {
            const eqLine = (R, y, k) => {
                const xs = [80, 230, 420];
                let s = tx(xs[0], y, R.eq[0], { size: 19, anchor: 'middle' }) + tx(155, y, '+', { size: 19, anchor: 'middle' }) + tx(xs[1], y, R.eq[1], { size: 19, anchor: 'middle' }) + arrowTo(285, y - 6, 345, y - 6, BK.ink, 1.6) + tx(xs[2], y, R.eq[2], { size: 19, anchor: 'middle' });
                s += `<g data-figpart="${id}:loss${k}"><path d="M${xs[0]},${y - 20} V${y - 40} H${xs[2] - 18} V${y - 24}" style="fill:none;stroke:#18A0D8" stroke-width="2"/>${arrowTo(xs[2] - 18, y - 32, xs[2] - 18, y - 22, '#18A0D8', 2, 8)}${tx((xs[0] + xs[2]) / 2, y - 46, 'loss of 2e⁻', { size: 16, anchor: 'middle' })}</g>`;
                s += `<g data-figpart="${id}:gain${k}"><path d="M${xs[1]},${y + 10} V${y + 30} H${xs[2] + 30} V${y + 14}" style="fill:none;stroke:#18A0D8" stroke-width="2"/>${arrowTo(xs[2] + 30, y + 22, xs[2] + 30, y + 12, '#18A0D8', 2, 8)}${tx((xs[1] + xs[2]) / 2, y + 50, 'gain of 2e⁻', { size: 16, anchor: 'middle' })}</g>`;
                return s;
            };
            if (p.at == null) { let s = ''; ['cl2', 'o2', 's'].forEach((k, i) => { s += eqLine(ET_RX[k], 70 + i * 120, i ? `-${i + 1}` : ''); }); return svgWrap(id, 540, 380, s, label || 'Electron transfer from sodium to chlorine, oxygen and sulphur'); }
            const key = p.reaction || 'cl2', R = ET_RX[key], W = 600, H = 520, t = p.at, u = ease(clamp((t - 1) / 2.6, 0, 1)), done = t >= 3.8;
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>`;
            // two Na atoms on the left, the acceptor(s) on the right
            const na = [[130, 120], [130, 280]], acc = R.acc.length === 2 ? [[440, 120], [440, 280]] : [[440, 200]];
            na.forEach(([x, y], i) => {
                s += `<g data-figpart="${id}:sodium">${circle(x, y, done ? 30 : 42, done ? '#E8E8EC' : '#D8DCE4', '#6B7280', 1.4)}${circle(x, y, done ? 30 : 30, 'none', '#9AA0AA', 1, ' stroke-dasharray="3 3"')}`
                    + tx(x, y + 7, done ? 'Na⁺' : 'Na', { size: 20, anchor: 'middle', weight: 700, color: done ? C.plus : BK.ink }) + '</g>';
            });
            acc.forEach(([x, y], i) => {
                const [e, q] = R.acc[i];
                s += `<g data-figpart="${id}:acceptor">${circle(x, y, done ? 46 : 36, done ? 'rgba(120,200,240,.55)' : 'rgba(150,220,150,.55)', '#3E8DC4', 1.4)}${tx(x, y + 8, done ? `${e}${q === -1 ? '⁻' : '²⁻'}` : e, { size: 22, anchor: 'middle', weight: 700, color: done ? C.minusC : BK.ink })}</g>`;
            });
            if (R.acc.length === 2 && !done) s += line(476, 120, 476, 280, '#5D6475', 3) + tx(490, 205, 'Cl–Cl', { size: 14, color: C.pencil });
            // the electrons: from each Na's outer shell to an acceptor
            na.forEach(([x, y], i) => {
                const [ax, ay] = acc[Math.min(i, acc.length - 1)], from = [x + 42, y - 4], to = [ax - 34, ay + (acc.length === 1 ? (i ? 14 : -14) : 0)];
                const pos = [lerp(from[0], to[0], u), lerp(from[1], to[1], u) - Math.sin(u * Math.PI) * 40];
                if (t >= 1 || u > 0) s += `<g data-figpart="${id}:electron">${circle(pos[0], pos[1], 9, '#2C8FD6', '#1A4F86', 1.4)}${tx(pos[0], pos[1] + 5, '−', { size: 16, anchor: 'middle', weight: 700, color: '#FFFFFF' })}</g>`;
                else s += circle(from[0], from[1], 9, '#2C8FD6', '#1A4F86', 1.4);
            });
            s += tx(130, 370, done ? 'each Na lost 1 e⁻: oxidised' : 'Na: one outer (3s) electron', { size: 16, anchor: 'middle', color: done ? C.plus : BK.ink, weight: done ? 700 : null });
            s += tx(440, 370, done ? `${R.acc[0][0]} gained ${R.acc.length === 2 ? '1 e⁻ each' : '2 e⁻'}: reduced` : 'needs electrons to fill its shell', { size: 16, anchor: 'middle', color: done ? C.minusC : BK.ink, weight: done ? 700 : null });
            s += tx(W / 2, 420, `${R.eq[0]} + ${R.eq[1]} → ${R.eq[2]}`, { size: 19, anchor: 'middle', weight: 700 });
            s += chipRow(20, H - 46, [['rx:cl2', 'with Cl₂', key === 'cl2'], ['rx:o2', 'with O₂', key === 'o2'], ['rx:s', 'with S', key === 's']]);
            return svgWrap(id, W, H, s, label || 'Electron transfer from sodium');
        }
    });

    /* ---------------------------------------------------------------- tool: metal_displacement (Figs 7.1, 7.2) */
    // E°: Zn²⁺/Zn −0.76, Cu²⁺/Cu +0.34, Ag⁺/Ag +0.80 V (NCERT Table 7.1). A metal displaces the ion of a metal with a
    // higher E°: E°cell = E°(ion's couple) − E°(metal's couple) > 0.
    const MD_E = { Zn: -0.76, Cu: 0.34, Ag: 0.80 };
    const MD_PAIR = {
        zn_cu: { metal: 'Zn', ion: 'Cu', sol: 'copper nitrate', rod: '#9AA3AE', dep: '#B5562B', start: 1, eq: 'Zn(s) + Cu²⁺(aq) → Zn²⁺(aq) + Cu(s)' },
        cu_ag: { metal: 'Cu', ion: 'Ag', sol: 'silver nitrate', rod: '#C8743E', dep: '#D9DCE2', start: 0, eq: 'Cu(s) + 2Ag⁺(aq) → Cu²⁺(aq) + 2Ag(s)' },
        cu_zn: { metal: 'Cu', ion: 'Zn', sol: 'zinc nitrate', rod: '#C8743E', dep: null, start: 0, eq: 'Cu(s) + Zn²⁺(aq): no reaction' }
    };
    const MD_PLAY = 8;
    function mdFacts(p) {
        const P = MD_PAIR[p.pair || 'zn_cu'], E = +(MD_E[P.ion] - MD_E[P.metal]).toFixed(2), go = E > 0, t = p.at != null ? p.at : MD_PLAY;
        const xi = go ? 1 - Math.exp(-t / 2.2) : 0;
        return { pair: p.pair || 'zn_cu', E_cell_V: E, reacts: go, extent: +xi.toFixed(3), blue: +(P.ion === 'Cu' ? 1 - xi : P.metal === 'Cu' ? xi : 0).toFixed(3), equation: P.eq,
                 stage: !go ? 'no change' : xi < 0.15 ? 'initial stage' : xi < 0.8 ? 'intermediate stage' : 'final stage' };
    }
    F.register('metal_displacement', {
        title: 'A metal in a solution of another metal\'s ions: Zn in Cu²⁺, Cu in Ag⁺, and Cu in Zn²⁺ (no reaction)',
        use_when: 'NCERT §7.2.1, Figs 7.1, 7.2: zinc in copper nitrate turns the blue paler as copper deposits on the zinc; copper '
            + 'in silver nitrate grows silver crystals as the solution turns blue; copper in zinc nitrate does nothing. The '
            + 'direction follows E° (Zn −0.76, Cu +0.34, Ag +0.80 V). Play runs the experiment with a close-up of the surface.',
        subjects: ['Chemistry'],
        params: {
            pair: { type: 'string', enum: Object.keys(MD_PAIR), desc: 'zn_cu (Fig 7.1, default), cu_ag (Fig 7.2), cu_zn (no reaction)' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${MD_PLAY}); absent: the book's initial, intermediate and final stages` }
        },
        parts: 'beaker, rod, deposit, solution, closeup',
        example: { pair: 'zn_cu' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? MD_PLAY : 0), label: 't' },
        tappable: p => p.at != null,
        act(p, a) { const [k, v] = a.split(':'); return k === 'pair' && MD_PAIR[v] ? Object.assign({}, p, { pair: v }) : null; },
        compute: mdFacts,
        readout(p) {
            if (p.at == null) return [];
            const f = mdFacts(p), P = MD_PAIR[f.pair];
            return [['E°cell = E°(' + P.ion + ') − E°(' + P.metal + ')', `${minus(num(MD_E[P.ion], 2))} − (${minus(num(MD_E[P.metal], 2))}) = ${minus(num(f.E_cell_V, 2))} V`, f.reacts ? 'good' : 'bad'],
                    ['so', f.reacts ? `${P.metal} gives electrons to ${P.ion} ions: ${P.metal} is oxidised, ${P.ion}${P.ion === 'Ag' ? '⁺' : '²⁺'} reduced` : `${P.metal} cannot reduce ${P.ion}²⁺: nothing happens`], ['stage', f.stage]];
        },
        render(p, id, label) {
            const beakerAt = (x, y, k, f, sc = 1) => {
                const P = MD_PAIR[k], w = 90 * sc, h = 120 * sc, blue = f.blue;
                let s = `<g data-figpart="${id}:beaker">${glassBeaker(x, y, w, h, 0.72, `rgba(${Math.round(lerp(235, 60, blue))},${Math.round(lerp(240, 150, blue))},${Math.round(lerp(245, 230, blue))},.85)`, { stroke: '#4E5A6A' })}</g>`;
                const rx = x + w * 0.38, ry = y - 26 * sc, rw = 14 * sc, rh = h + 10 * sc;
                s += `<g data-figpart="${id}:rod"><rect x="${num(rx, 1)}" y="${num(ry, 1)}" width="${num(rw, 1)}" height="${num(rh, 1)}" transform="rotate(-12 ${num(rx, 1)} ${num(ry, 1)})" style="fill:${P.rod};stroke:#4A4F5C" stroke-width="1"/></g>`;
                if (P.dep && f.extent > 0.02) {       // the deposit on the part of the rod under the liquid
                    let d = '';
                    const r = rnd(k.length * 7), n = Math.round(f.extent * 40);
                    for (let i = 0; i < n; i++) { const yy = ry + rh * (0.32 + r() * 0.66), xx = rx + (yy - ry) * Math.tan(12 * Math.PI / 180) * 1 + r() * rw + (P.ion === 'Ag' ? (r() - 0.5) * 18 * sc : 0); d += P.ion === 'Ag' ? line(xx, yy, xx + (r() - 0.5) * 16 * sc, yy - 8 * sc * r(), '#9EA4AE', 2.2) : circle(xx, yy, 2.4 * sc, P.dep); }
                    s += `<g data-figpart="${id}:deposit">${d}</g>`;
                }
                return s;
            };
            const key = p.pair || 'zn_cu', P = MD_PAIR[key];
            if (p.at == null) {
                const W = 620, H = 290;
                let s = '';
                [[0.4, 'Initial stage'], [3, 'Intermediate stage'], [12, 'Final stage']].forEach(([t, n], i) => { s += beakerAt(40 + i * 210, 76, key, mdFacts({ pair: key, at: t })) + tx(85 + i * 210, 260, n, { size: 15, anchor: 'middle' }); if (i < 2) s += arrowTo(150 + i * 210, 136, 230 + i * 210, 136, BK.ink, 1.4); });
                s += tx(10, 24, key === 'cu_ag' ? 'Copper rod dipped in silver nitrate solution' : key === 'zn_cu' ? 'Zn rod placed in copper nitrate solution' : 'Cu rod in zinc nitrate solution', { size: 15 });
                return svgWrap(id, W, H, s, label || (key === 'cu_ag' ? 'Redox reaction between copper and aqueous silver nitrate' : 'Redox reaction between zinc and aqueous copper nitrate'));
            }
            const f = mdFacts(p), W = 620, H = 560;
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` + beakerAt(50, 140, key, f, 1.7);
            s += tx(20, 30, P.eq, { size: 18, weight: 700 }) + tx(20, 56, f.reacts ? `E°cell = ${num(f.E_cell_V, 2)} V > 0: it goes. ${f.stage[0].toUpperCase() + f.stage.slice(1)}.` : `E°cell = −${num(-f.E_cell_V, 2)} V < 0: no reaction.`, { size: 16, color: f.reacts ? C.green : C.plus });
            // close-up of the metal surface: metal atoms leave as ions, ions arrive and become atoms
            const zx = 470, zy = 260, zr = 110, ph = ((p.at || 0) * 0.8) % 1;
            let z = `<circle cx="${zx}" cy="${zy}" r="${zr}" style="fill:${key === 'cu_zn' ? '#F2F4F7' : `rgba(${Math.round(lerp(235, 60, f.blue))},${Math.round(lerp(240, 150, f.blue))},${Math.round(lerp(245, 230, f.blue))},.5)`};stroke:#4E5A6A" stroke-width="2"/>`;
            z += `<rect x="${zx - zr}" y="${zy - zr}" width="70" height="${2 * zr}" style="fill:${P.rod}" clip-path="url(#${id}-zc)"/>`;
            for (let j = 0; j < 5; j++) z += circle(zx - zr + 58, zy - 72 + j * 36, 16, P.rod, '#4A4F5C', 1) + tx(zx - zr + 58, zy - 67 + j * 36, P.metal, { size: 13, anchor: 'middle', weight: 700 });
            if (f.reacts) {
                const a = ease(ph);
                z += circle(lerp(zx - 36, zx + 34, a), zy - 40, 16, P.rod, '#4A4F5C', 1) + tx(lerp(zx - 36, zx + 34, a), zy - 35, `${P.metal}²⁺`, { size: 13, anchor: 'middle', weight: 700 });
                z += circle(lerp(zx + 64, zx - 20, a), zy + 40, 16, P.dep, '#4A4F5C', 1) + tx(lerp(zx + 64, zx - 20, a), zy + 45, a > 0.9 ? P.ion : `${P.ion}${P.ion === 'Ag' ? '⁺' : '²⁺'}`, { size: 13, anchor: 'middle', weight: 700 });
                const ea = clamp(ph * 1.6 - 0.2, 0, 1);
                z += circle(lerp(zx - 40, zx - 30, ea), lerp(zy - 30, zy + 26, ea), 5, '#2C8FD6') + circle(lerp(zx - 34, zx - 24, ea), lerp(zy - 26, zy + 30, ea), 5, '#2C8FD6');
                z += tx(zx, zy + zr + 24, `${P.metal} gives 2e⁻ to ${P.ion === 'Ag' ? '2 Ag⁺' : 'Cu²⁺'}`, { size: 15, anchor: 'middle', weight: 700, color: '#2C8FD6' });
            } else z += circle(zx + 40, zy + 10, 16, '#B9BEC8', '#4A4F5C', 1) + tx(zx + 40, zy + 15, 'Zn²⁺', { size: 13, anchor: 'middle', weight: 700 }) + tx(zx, zy + zr + 24, 'Cu cannot give electrons to Zn²⁺', { size: 15, anchor: 'middle', color: C.plus });
            s += `<defs><clipPath id="${id}-zc"><circle cx="${zx}" cy="${zy}" r="${zr}"/></clipPath></defs><g data-figpart="${id}:closeup">${z}</g>` + tx(zx, zy - zr - 10, 'close-up of the rod', { size: 14, anchor: 'middle', color: C.pencil });
            s += tx(20, 470, key === 'zn_cu' ? 'The blue (Cu²⁺) fades; reddish copper coats the zinc.' : key === 'cu_ag' ? 'Silver crystals grow; the solution turns blue as Cu²⁺ forms.' : 'The copper rod stays clean and the solution stays colourless.', { size: 16 });
            s += chipRow(20, H - 46, [['pair:zn_cu', 'Zn in Cu²⁺', key === 'zn_cu'], ['pair:cu_ag', 'Cu in Ag⁺', key === 'cu_ag'], ['pair:cu_zn', 'Cu in Zn²⁺', key === 'cu_zn']]);
            return svgWrap(id, W, H, s, label || 'A metal in a solution of ions');
        }
    });

    /* ---------------------------------------------------------------- tool: daniell_cell (Fig 7.3) */
    // E = E° − (0.059/2) log([Zn²⁺]/[Cu²⁺]), E° = 0.34 − (−0.76) = 1.10 V; while it runs Zn²⁺ rises and Cu²⁺ falls
    const DC_PLAY = 10;
    function dcFacts(p) {
        const closed = !!p.closed || (p.at != null && p.at > 1), t = p.at != null ? Math.max(0, p.at - 1) : 0, x = closed ? 0.5 * (1 - Math.exp(-t / 6)) : 0;
        const zn = 1 + x, cu = 1 - x, E = 1.10 - 0.0592 / 2 * Math.log10(zn / cu);
        if (p.Eext != null) {       // Class 12 Fig 2.2: an external voltage opposes the cell
            const d = 1.10 - p.Eext, mode = Math.abs(d) < 0.005 ? 'balanced' : d > 0 ? 'galvanic' : 'electrolytic';
            return { closed: true, E_cell_V: 1.1, Eext_V: p.Eext, mode, Zn2_M: 1, Cu2_M: 1,
                     electron_flow: mode === 'balanced' ? 'none: no current, no reaction' : mode === 'galvanic' ? 'Zn → wire → Cu (the cell wins)' : 'Cu → wire → Zn (the outside voltage wins)',
                     current: mode === 'galvanic' ? 'Cu → Zn outside' : mode === 'electrolytic' ? 'Zn → Cu outside' : 'none',
                     reaction: mode === 'balanced' ? 'none' : mode === 'galvanic' ? 'Zn dissolves at the anode, copper deposits at the cathode' : 'zinc is deposited on the zinc rod and copper dissolves: an electrolytic cell' };
        }
        return { closed, E_cell_V: +E.toFixed(3), Zn2_M: +zn.toFixed(3), Cu2_M: +cu.toFixed(3), electron_flow: closed ? 'Zn → wire → Cu' : 'none (switch open)', current: closed ? 'Cu → wire → Zn (opposite to the electrons)' : 'none' };
    }
    /* the Daniell cell explained (Class 12 Figs 2.1, 2.2): why zinc gives electrons, what each beaker gains or loses,
       why the salt-bridge ions move, what happens without the bridge, and the tug of war with an opposing voltage */
    const DCX_PLAY = 12;
    function dcxState(p) {
        const t = p.at != null ? p.at : 6, bridge = p.bridge !== false, drive = p.Eext != null ? 1.1 - p.Eext : 1.1;
        const dir = Math.abs(drive) < 0.005 ? 0 : Math.sign(drive), speed = Math.min(1, Math.abs(drive) / 1.1 + 0.15) * (dir ? 1 : 0);
        const run = Math.max(0, t - 1);                       // the circuit closes at 1 s
        // with the bridge the current keeps going; without it charge builds up and the current dies away
        const I = run <= 0 ? 0 : bridge ? speed : speed * Math.exp(-run / 1.2);
        const x = run <= 0 ? 0 : bridge ? speed * run : speed * 1.2 * (1 - Math.exp(-run / 1.2));     // electrons moved (arbitrary units)
        return { t, bridge, drive, dir, I, x: dir * x, charge: bridge ? 0 : dir * Math.min(1, x / 1.2), phase: run <= 0 ? 0 : run < 2 ? 1 : run < 4 ? 2 : run < 6 ? 3 : 4 };
    }
    function dcExplain(p, id, label) {
        const S = dcxState(p), W = 640, H = 640, t = S.t, rev = S.dir < 0, flow = S.I > 0.02;
        let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>`;
        const bL = [30, 230], bR = [370, 230], bw = 240, bh = 190, k = Math.round(Math.min(5, Math.abs(S.x) * 0.9));
        // solutions: zinc side colourless; copper side blue with Cu²⁺ (fades as Cu²⁺ is used, darkens if it is made)
        const cuLeft = clamp(6 - (rev ? -k : k), 1, 11);
        s += glassBeaker(bL[0], bL[1], bw, bh, 0.8, 'rgba(225,232,240,.85)', { stroke: '#4E5A6A' }) + glassBeaker(bR[0], bR[1], bw, bh, 0.8, `rgba(80,150,230,${num(0.18 + 0.055 * cuLeft, 2)})`, { stroke: '#4E5A6A' });
        s += tx(bL[0] + bw / 2, bL[1] + bh + 18, 'ZnSO₄ solution', { size: 13, anchor: 'middle', color: C.pencil }) + tx(bR[0] + bw / 2, bR[1] + bh + 18, 'CuSO₄ solution', { size: 13, anchor: 'middle', color: C.pencil });
        // rods: zinc thins as it dissolves, copper thickens as it plates (and the other way when reversed)
        const zx = 110, cx = 530, zw = clamp(26 - S.x * 1.2, 14, 36), cw = clamp(26 + S.x * 1.2, 14, 36);
        s += `<g data-figpart="${id}:anode"><rect x="${num(zx - zw / 2, 1)}" y="150" width="${num(zw, 1)}" height="250" style="fill:#B8BEC8;stroke:#4A4F5C"/>${tx(zx, 140, rev ? 'Zn (now cathode)' : 'Zn anode (−)', { size: 15, anchor: 'middle', weight: 700 })}</g>`;
        s += `<g data-figpart="${id}:cathode"><rect x="${num(cx - cw / 2, 1)}" y="150" width="${num(cw, 1)}" height="250" style="fill:#C8743E;stroke:#4A4F5C"/>${tx(cx, 140, rev ? 'Cu (now anode)' : 'Cu cathode (+)', { size: 15, anchor: 'middle', weight: 700 })}</g>`;
        // ions in each beaker (a sample): Zn²⁺ grey, Cu²⁺ blue, SO₄²⁻ yellow, and bridge ions that have arrived
        const ion = (x, y, t2, c) => circle(x, y, 10, c, '#374151', 0.8) + tx(x, y + 3, t2, { size: 7.5, anchor: 'middle', weight: 700 });
        const R1 = rnd(31); let il = '', ir = '';
        const nZn = clamp(4 + (rev ? -k : k), 1, 9), nCl = S.bridge ? Math.min(nZn - 4 > 0 ? nZn - 4 : 0, 5) : 0, nK = S.bridge ? Math.max(0, 6 - cuLeft) : 0;
        const COLS = { [bL[0]]: [50, 78, 142, 167, 192, 216], [bR[0]]: [424, 449, 474, 499, 556, 584] };   // clear of the rods and the bridge legs
        const spot = (bx, i) => [COLS[bx][i % 6], 296 + Math.floor(i / 6) * 30 + R1() * 4];
        let i = 0;
        for (let n = 0; n < nZn; n++, i++) { const [x, y] = spot(bL[0], i); il += ion(x, y, 'Zn²⁺', '#D1D5DB'); }
        for (let n = 0; n < 4; n++, i++) { const [x, y] = spot(bL[0], i); il += ion(x, y, 'SO₄²⁻', '#FDE047'); }
        for (let n = 0; n < (rev ? Math.max(0, 4 - nZn) : nCl); n++, i++) { const [x, y] = spot(bL[0], i); il += ion(x, y, rev ? 'K⁺' : 'Cl⁻', rev ? '#C4B5FD' : '#86EFAC'); }
        i = 0;
        for (let n = 0; n < cuLeft; n++, i++) { const [x, y] = spot(bR[0], i); ir += ion(x, y, 'Cu²⁺', '#60A5FA'); }
        for (let n = 0; n < 6; n++, i++) { const [x, y] = spot(bR[0], i); ir += ion(x, y, 'SO₄²⁻', '#FDE047'); }
        for (let n = 0; n < (rev ? Math.max(0, cuLeft - 6) : nK); n++, i++) { const [x, y] = spot(bR[0], i); ir += ion(x, y, rev ? 'Cl⁻' : 'K⁺', rev ? '#86EFAC' : '#C4B5FD'); }
        s += `<g data-figpart="${id}:ions">${il}${ir}</g>`;
        // the electrode events, repeating while current flows
        if (flow) {
            const ph = (t * 0.9 * Math.max(0.4, S.I)) % 1, e = ease(ph);
            const zAtom = rev ? [lerp(zx + 50, zx + zw / 2 + 8, e), 330] : [lerp(zx + zw / 2 + 8, zx + 50, e), 330];
            s += ion(zAtom[0], zAtom[1], e > 0.5 !== rev ? 'Zn²⁺' : 'Zn', e > 0.5 !== rev ? '#D1D5DB' : '#9CA3AF');
            const cAtom = rev ? [lerp(cx - cw / 2 - 8, cx - 50, e), 330] : [lerp(cx - 50, cx - cw / 2 - 8, e), 330];
            s += ion(cAtom[0], cAtom[1], e > 0.5 !== rev ? 'Cu' : 'Cu²⁺', e > 0.5 !== rev ? '#C8743E' : '#60A5FA');
            [0, 1].forEach(j => { const u = (ph + j * 0.5) % 1; s += circle(rev ? cx : zx, lerp(320, 160, u), 4, '#2563EB'); });
        }
        // the wire, the electrons and (with Eext) the opposing source
        s += line(zx, 150, zx, 70, '#2B3550', 2.4) + line(zx, 70, cx, 70, '#2B3550', 2.4) + line(cx, 70, cx, 150, '#2B3550', 2.4);
        if (p.Eext != null) {
            s += `<g data-figpart="${id}:meter"><rect x="280" y="52" width="80" height="36" rx="4" style="fill:#FDE68A;stroke:#92400E"/>${tx(320, 75, `E_ext ${num(p.Eext, 2)} V`, { size: 13, anchor: 'middle', weight: 700 })}</g>`;
            // tug of war: the cell pushes electrons Zn → Cu with 1.1 V, the source pushes back with E_ext
            const L = v => 20 + 120 * Math.min(1, v / 2);
            s += arrowTo(200, 30, 200 + L(1.1), 30, '#2563EB', 4, 12) + tx(200, 22, 'cell pushes e⁻ →  1.10 V', { size: 13, color: '#2563EB', weight: 700 });
            s += arrowTo(460, 106, 460 - L(p.Eext), 106, '#DC2626', 4, 12) + tx(462, 124, `← source pushes back ${num(p.Eext, 2)} V`, { size: 13, anchor: 'end', color: '#DC2626', weight: 700 });
        } else s += `<rect x="290" y="56" width="60" height="28" rx="4" style="fill:#FFFFFF;stroke:#374151"/>${tx(320, 75, flow ? '1.10 V' : S.t < 1 ? 'open' : '0 V', { size: 13, anchor: 'middle', weight: 700 })}`;
        if (flow) {
            const path = u => { const d = u * 556; return d < 80 ? [zx, 150 - d] : d < 500 ? [zx + (d - 80), 70] : [cx, 70 + (d - 500)]; };
            let e = ''; for (let j = 0; j < 7; j++) { const u = ((t * 0.16 * Math.max(0.4, S.I)) + j / 7) % 1, q = path(rev ? 1 - u : u); e += circle(q[0], q[1], 5, '#2563EB', '#1A4F86', 1); }
            s += `<g data-figpart="${id}:electrons">${e}</g>`;
        }
        // the salt bridge and its ions: anions drift towards the beaker gaining positive charge
        s += `<g data-figpart="${id}:salt_bridge"><path d="M240,360 V200 Q240,160 320,160 Q400,160 400,200 V360" style="fill:none;stroke:#7D8390" stroke-width="24"/><path d="M240,360 V200 Q240,160 320,160 Q400,160 400,200 V360" style="fill:none;stroke:#EDEFF3" stroke-width="18"/>${tx(320, 196, S.bridge ? 'salt bridge (KCl)' : 'no salt bridge', { size: 13, anchor: 'middle' })}</g>`;
        if (!S.bridge) s = s.replace(/<g data-figpart="[^"]*:salt_bridge">[\s\S]*?<\/g>/, `<g data-figpart="${id}:salt_bridge">${tx(320, 196, 'salt bridge removed', { size: 13, anchor: 'middle', color: C.plus, weight: 700 })}</g>`);
        if (S.bridge && flow) {
            const bp = u => { const d = u * 360; return d < 160 ? [240, 360 - d] : d < 200 ? [240 + (d - 160) * 2, 160 + Math.sin((d - 160) / 40 * Math.PI) * -6] : [400, 200 + (d - 200)]; };
            for (let j = 0; j < 3; j++) { const u = ((t * 0.12) + j / 3) % 1, a = bp(rev ? u : 1 - u), c = bp(rev ? 1 - u : u); s += ion(a[0], a[1], 'Cl⁻', '#86EFAC') + ion(c[0], c[1], 'K⁺', '#C4B5FD'); }
        }
        // charge badges: what each beaker would gain without the bridge
        if (!S.bridge && Math.abs(S.charge) > 0.05) {
            const n = Math.round(Math.abs(S.charge) * 5), pl = '+'.repeat(n), mi = '−'.repeat(n);
            s += tx(bL[0] + bw / 2, bL[1] + 24, rev ? mi : pl, { size: 26, anchor: 'middle', weight: 700, color: rev ? C.minusC : C.plus }) + tx(bR[0] + bw / 2, bR[1] + 24, rev ? pl : mi, { size: 26, anchor: 'middle', weight: 700, color: rev ? C.plus : C.minusC });
        }
        // the half-reactions and the explanation for this moment
        s += tx(bL[0] + bw / 2, 464, rev ? 'Zn²⁺ + 2e⁻ → Zn (zinc deposits)' : 'Zn → Zn²⁺ + 2e⁻ (oxidation)', { size: 14, anchor: 'middle', weight: 700, color: rev ? C.minusC : C.plus });
        s += tx(bR[0] + bw / 2, 464, rev ? 'Cu → Cu²⁺ + 2e⁻ (copper dissolves)' : 'Cu²⁺ + 2e⁻ → Cu (reduction)', { size: 14, anchor: 'middle', weight: 700, color: rev ? C.plus : C.minusC });
        let say;
        if (p.Eext != null) say = S.dir === 0 ? 'The source pushes back exactly as hard as the cell (1.1 V): no electrons move, no reaction happens, no current flows.' : rev ? `The source (${num(p.Eext, 2)} V) is stronger than the cell (1.1 V): it drives electrons from Cu to Zn. Zinc deposits and copper dissolves; the cell is now an electrolytic cell, using electrical energy.` : `The cell (1.1 V) is stronger than the source (${num(p.Eext, 2)} V): electrons still flow Zn → Cu, slower as E_ext approaches 1.1 V. Zinc dissolves and copper deposits.`;
        else if (!S.bridge) say = S.t < 1 ? 'The salt bridge has been removed. Press Play.' : flow ? 'Zn²⁺ piles up on the left (+) and Cu²⁺ is used up on the right, leaving SO₄²⁻ (−). The charges pull the electrons back…' : 'The charge build-up has stopped the flow: without a salt bridge the cell cannot work.';
        else say = ['Zinc gives up electrons more easily than copper (E° Zn²⁺/Zn −0.76 V, Cu²⁺/Cu +0.34 V). Press Play to close the circuit.', 'At the zinc rod Zn atoms leave as Zn²⁺ ions; their electrons stay in the rod and flow into the wire.', 'The electrons travel through the wire to the copper rod (conventional current goes the other way).', 'At the copper rod Cu²⁺ ions take the electrons and deposit as copper: the blue fades.', 'The zinc side gains Zn²⁺ and the copper side loses Cu²⁺. Salt-bridge ions move in to keep each beaker neutral: Cl⁻ to the zinc side, K⁺ to the copper side. So the current can keep flowing.'][S.phase];
        wrap(say, 70).forEach((ln, j) => { s += tx(20, 500 + j * 22, ln, { size: 16, weight: j === 0 ? 700 : null }); });
        s += chipRow(20, H - 46, [['bridge', S.bridge ? 'salt bridge in (tap to remove)' : 'salt bridge out (tap to put back)', S.bridge]]);
        return svgWrap(id, W, H, s, label || 'How the Daniell cell works');
    }
    F.register('daniell_cell', {
        title: 'The Daniell cell: Zn is oxidised, Cu²⁺ is reduced, electrons flow through the wire',
        use_when: 'NCERT §7.4, Fig 7.3: a zinc rod in ZnSO₄ and a copper rod in CuSO₄, joined by a wire with a switch and by a salt '
            + 'bridge. Closing the switch lets electrons from Zn → Zn²⁺ + 2e⁻ (anode, −) travel to the copper, where '
            + 'Cu²⁺ + 2e⁻ → Cu (cathode, +); current flows the other way; ions in the salt bridge complete the circuit. E° = 1.10 V; '
            + 'E falls a little as Zn²⁺ builds up and Cu²⁺ is used (Nernst). Tap the switch or press Play.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            closed: { type: 'boolean', desc: 'switch closed (a tap toggles)' },
            explain: { type: 'boolean', desc: 'the explained version: ions in both beakers, why the salt-bridge ions move, charge build-up without the bridge (Class 12 Fig 2.1; with Eext, Fig 2.2)' },
            bridge: { type: 'boolean', desc: 'explain: false removes the salt bridge (a tap toggles)' },
            Eext: { type: 'number', min: 0, max: 2, desc: 'an external voltage opposing the cell, V (Class 12 Fig 2.2; a slider): below 1.1 V the cell drives the current, at 1.1 V nothing flows, above it the reaction runs backwards' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${DC_PLAY}): the switch closes at 1 s and the cell runs` }
        },
        parts: 'anode, cathode, salt_bridge, switch, electrons, current, meter',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return p.Eext != null ? [{ param: 'Eext', label: 'external voltage', min: 0, max: 2, step: 0.05, unit: 'V' }] : []; },
        animate: { param: 'at', end: p => (p.at != null ? (p.explain ? DCX_PLAY : DC_PLAY) : 0), label: 't' },
        tappable: p => !!p.explain || p.Eext == null,
        act(p, a) { if (a === 'bridge') return Object.assign({}, p, { bridge: p.bridge === false }); return a === 'switch' ? Object.assign({}, p, { closed: !p.closed }) : null; },
        compute: dcFacts,
        readout(p) {
            const f = dcFacts(p);
            if (p.explain && p.at != null) { const S = dcxState(p); return [['electrons', S.I > 0.02 ? (S.dir > 0 ? 'Zn → wire → Cu' : 'Cu → wire → Zn') : 'not moving'], ['salt bridge', S.bridge ? (S.I > 0.02 ? 'anions to the side that gains + charge, cations to the side that loses it' : 'in place') : 'removed: charge builds up and the current stops', S.bridge ? null : 'bad']].concat(p.Eext != null ? [['net push', `1.10 − ${num(p.Eext, 2)} = ${minus(num(1.1 - p.Eext, 2))} V`]] : []); }
            if (f.mode) return [['E_ext against E°cell', `${num(f.Eext_V, 2)} V against 1.10 V`], ['electrons', f.electron_flow, f.mode === 'balanced' ? 'good' : null], ['at the electrodes', f.reaction]];
            return [['switch', f.closed ? 'closed: the cell is working' : 'open: no current'], ['electrons', f.electron_flow], ['E (Nernst)', `${num(f.E_cell_V, 3)} V with [Zn²⁺] ${num(f.Zn2_M, 2)} M, [Cu²⁺] ${num(f.Cu2_M, 2)} M`]];
        },
        render(p, id, label) {
            if (p.explain) return dcExplain(p, id, label);
            const f = dcFacts(p), W = 620, H = p.at != null || p.closed != null || p.Eext != null ? 520 : 440, t = p.at || 0;
            let s = p.at != null ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            const bL = [40, 200], bR = [360, 200], bw = 210, bh = 170;
            s += glassBeaker(bL[0], bL[1], bw, bh, 0.78, 'rgba(225,232,240,.8)', { stroke: '#4E5A6A' }) + glassBeaker(bR[0], bR[1], bw, bh, 0.78, `rgba(80,160,230,${num(0.25 + 0.6 * f.Cu2_M, 2)})`, { stroke: '#4E5A6A' });
            const thin = (f.Zn2_M - 1) * 10, thick = (1 - f.Cu2_M) * 10;
            s += `<g data-figpart="${id}:anode"><rect x="${num(110 + thin / 2, 1)}" y="130" width="${num(26 - thin, 1)}" height="210" style="fill:#B8BEC8;stroke:#4A4F5C"/>${tx(100, 160, 'Anode −', { size: 17, weight: 700, anchor: 'end' })}</g>`;
            s += `<g data-figpart="${id}:cathode"><rect x="${num(486 - thick / 2, 1)}" y="130" width="${num(26 + thick, 1)}" height="210" style="fill:#C8743E;stroke:#4A4F5C"/>${tx(522, 160, 'Cathode +', { size: 17, weight: 700 })}</g>`;
            s += `<g data-figpart="${id}:salt_bridge"><path d="M220,330 V190 Q220,150 300,150 Q380,150 380,190 V330" style="fill:none;stroke:#7D8390" stroke-width="22"/><path d="M220,330 V190 Q220,150 300,150 Q380,150 380,190 V330" style="fill:none;stroke:#EDEFF3" stroke-width="16"/>${tx(300, 182, 'Salt bridge', { size: 15, anchor: 'middle' })}</g>`;
            // the wire with the switch
            const sw = f.closed, rev = f.mode === 'electrolytic', still = f.mode === 'balanced';
            s += line(123, 130, 123, 60, '#2B3550', 2.4) + line(123, 60, 330, 60, '#2B3550', 2.4) + line(380, 60, 499, 60, '#2B3550', 2.4) + line(499, 60, 499, 130, '#2B3550', 2.4);
            s += `<g data-figpart="${id}:switch" data-act="switch" tabindex="0" role="button" aria-label="switch" style="cursor:pointer"><rect x="310" y="34" width="90" height="50" style="fill:transparent"/>${circle(330, 60, 4, '#2B3550')}${circle(380, 60, 4, '#2B3550')}${sw ? line(330, 60, 380, 60, '#2B3550', 3) : line(330, 60, 374, 36, '#2B3550', 3)}${tx(355, 28, sw ? 'Switch (closed)' : 'Switch: tap', { size: 14, anchor: 'middle' })}</g>`;
            if (f.mode) s += `<g data-figpart="${id}:meter"><rect x="318" y="44" width="74" height="32" rx="4" style="fill:#FDE68A;stroke:#92400E"/>${tx(355, 66, `E_ext ${num(f.Eext_V, 2)} V`, { size: 13, anchor: 'middle', weight: 700 })}</g>`;
            if (sw && !still) {
                // electrons along the wire: anode → up → across → down to the cathode; ions in the bridge
                const path = u => { const L1 = 70, L2 = 376, L3 = 70, T = L1 + L2 + L3, d = u * T; return d < L1 ? [123, 130 - d] : d < L1 + L2 ? [123 + (d - L1), 60] : [499, 60 + (d - L1 - L2)]; };
                let e = '';
                const tt = f.mode ? (t || 0) + 1.7 : t;
                for (let i = 0; i < 8; i++) { const u = ((tt * 0.18) + i / 8) % 1, q = path(rev ? 1 - u : u); e += circle(q[0], q[1], 5, '#2C8FD6', '#1A4F86', 1); }
                s += `<g data-figpart="${id}:electrons">${e}${rev ? arrowTo(270, 46, 200, 46, '#2C8FD6', 2.4, 10) : arrowTo(200, 46, 270, 46, '#2C8FD6', 2.4, 10)}${tx(235, 40, 'electron flow', { size: 14, anchor: 'middle', color: '#2C8FD6', weight: 700 })}</g>`;
                s += `<g data-figpart="${id}:current">${rev ? arrowTo(410, 86, 470, 86, C.plus, 2.4, 10) : arrowTo(470, 86, 410, 86, C.plus, 2.4, 10)}${tx(440, 104, 'current', { size: 14, anchor: 'middle', color: C.plus, weight: 700 })}</g>`;
                const ions = ((t * 0.15) % 1);
                s += circle(lerp(300, 236, ions), 160 + Math.sin(ions * 6) * 2, 5, '#5DBB63') + tx(lerp(300, 236, ions), 158, 'Cl⁻', { size: 11, anchor: 'middle' }).replace('y="158"', 'y="146"') + circle(lerp(300, 364, ions), 160, 5, '#B57EDC') + tx(lerp(300, 364, ions), 146, 'K⁺', { size: 11, anchor: 'middle' });
                // atoms leaving and arriving at the rods
                const k = (t * 0.6) % 1;
                s += circle(140 + k * 40, 300 + k * 10, 6, '#B8BEC8', '#4A4F5C') + tx(140 + k * 40, 292 + k * 10, 'Zn²⁺', { size: 11, anchor: 'middle' });
                s += circle(540 - k * 28, 300, 6, '#C8743E', '#4A4F5C') + tx(540 - k * 28, 292, 'Cu²⁺', { size: 11, anchor: 'middle' });
            }
            if (still) s += tx(311, 110, 'no current: I = 0', { size: 16, anchor: 'middle', weight: 700, color: C.green });
            if (rev) s += tx(123, 400, 'Reduction (now cathode)', { size: 16, anchor: 'middle' }) + tx(123, 424, 'Zn²⁺ + 2e⁻ → Zn', { size: 17, anchor: 'middle' }) + tx(499, 400, 'Oxidation (now anode)', { size: 16, anchor: 'middle' }) + tx(499, 424, 'Cu → Cu²⁺ + 2e⁻', { size: 17, anchor: 'middle' });
            else s += tx(123, 400, 'Oxidation', { size: 17, anchor: 'middle' }) + tx(123, 424, 'Zn → Zn²⁺ + 2e⁻', { size: 17, anchor: 'middle' }) + tx(499, 400, 'Reduction', { size: 17, anchor: 'middle' }) + tx(499, 424, 'Cu²⁺ + 2e⁻ → Cu', { size: 17, anchor: 'middle' });
            if (f.mode) s += tx(20, 470, still ? 'E_ext = 1.1 V balances the cell: no electrons flow, no reaction.' : rev ? 'E_ext > 1.1 V: electrons are pushed back; Zn deposits, Cu dissolves.' : 'E_ext < 1.1 V: the cell still drives electrons Zn → Cu.', { size: 16, weight: 700, color: still ? C.green : rev ? C.plus : C.val }) + tx(20, 498, 'Slide the external voltage across 1.1 V.', { size: 15, color: C.pencil });
            else if (H > 440) s += `<g data-figpart="${id}:meter">${tx(20, 470, sw ? `E = ${num(f.E_cell_V, 3)} V   ([Zn²⁺] ${num(f.Zn2_M, 2)} M, [Cu²⁺] ${num(f.Cu2_M, 2)} M)` : 'Switch open: no current. Tap it, or press Play.', { size: 17, weight: 700, color: sw ? C.val : C.pencil })}</g>`
                + tx(20, 498, 'Electrons go Zn → Cu outside; ions move in the salt bridge.', { size: 15, color: C.pencil });
            return svgWrap(id, W, H, s, label || 'The set-up for Daniell cell');
        }
    });

    /* ---------------------------------------------------------------- tool: oxidation_states (Ch 7 p 11) */
    // structures with explicit bonds: O is more electronegative than C, Br and S, so each bond order to O adds +1 to
    // the atom's oxidation number; bonds between like atoms add nothing; O⁻ carries its charge. The average is the
    // formula value (4/3, 16/3, 5/2), but each atom has a whole number.
    const OX_SP = {
        C3O2: { name: 'carbon suboxide', formula: 'C₃O₂', charge: 0, atoms: [['O', 40, 100], ['C', 130, 100], ['C', 220, 100], ['C', 310, 100], ['O', 400, 100]], bonds: [[0, 1, 2], [1, 2, 2], [2, 3, 2], [3, 4, 2]] },
        Br3O8: { name: 'tribromooctaoxide', formula: 'Br₃O₈', charge: 0, atoms: [['Br', 110, 120], ['Br', 230, 120], ['Br', 350, 120], ['O', 110, 40], ['O', 110, 200], ['O', 30, 120], ['O', 230, 40], ['O', 230, 200], ['O', 350, 40], ['O', 350, 200], ['O', 430, 120]],
                 bonds: [[0, 1, 1], [1, 2, 1], [0, 3, 2], [0, 4, 2], [0, 5, 2], [1, 6, 2], [1, 7, 2], [2, 8, 2], [2, 9, 2], [2, 10, 2]] },
        S4O6: { name: 'tetrathionate ion', formula: 'S₄O₆²⁻', charge: -2, atoms: [['S', 90, 120], ['S', 190, 120], ['S', 290, 120], ['S', 390, 120], ['O', 90, 40], ['O', 90, 200], ['O', 10, 120, -1], ['O', 390, 40], ['O', 390, 200], ['O', 470, 120, -1]],
                bonds: [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 4, 2], [0, 5, 2], [0, 6, 1], [3, 7, 2], [3, 8, 2], [3, 9, 1]] }
    };
    function oxNumbers(key) {
        const S = OX_SP[key], on = S.atoms.map(a => (a[0] === 'O' ? -2 : 0));
        S.bonds.forEach(([i, j, o]) => { const ei = S.atoms[i][0], ej = S.atoms[j][0]; if (ei === ej) return; if (ej === 'O') on[i] += o; if (ei === 'O') on[j] += o; });
        const el = S.atoms.find(a => a[0] !== 'O')[0], idx = S.atoms.map((a, i) => (a[0] === el ? i : -1)).filter(i => i >= 0);
        const sum = on.reduce((a, b) => a + b, 0), avg = idx.reduce((a, i) => a + on[i], 0) / idx.length;
        return { species: S.formula, element: el, numbers: idx.map(i => on[i]), average: +avg.toFixed(3), total: sum, charge: S.charge, all: on };
    }
    const fracText = v => ({ 1.333: '+4/3', 5.333: '+16/3', 2.5: '+5/2' }[+v.toFixed(3)] || (v > 0 ? `+${v}` : String(v)));
    F.register('oxidation_states', {
        title: 'Fractional oxidation numbers are averages: each atom in C₃O₂, Br₃O₈ and S₄O₆²⁻ has a whole number',
        use_when: 'NCERT §7.3 box (p 11): from the formula carbon is +4/3 in C₃O₂, bromine +16/3 in Br₃O₈ and sulphur +5/2 in S₄O₆²⁻, '
            + 'but the structures show inequivalent atoms: C +2, 0, +2; Br +6, +4, +6; S +5, 0, 0, +5. Each oxidation number is '
            + 'counted from the atom\'s bonds to the more electronegative oxygen; tap an atom to see its count.',
        subjects: ['Chemistry'],
        params: {
            species: { type: 'string', enum: Object.keys(OX_SP), desc: 'C3O2 (default), Br3O8, S4O6' },
            selected: { type: 'number', min: 0, max: 10, desc: 'an atom to explain (a tap)' },
            all: { type: 'boolean', desc: 'draw all three (the book\'s box)' },
            chips: { type: 'boolean', desc: 'tap chips to switch species' }
        },
        parts: 'atom-<i>, average',
        example: { species: 'C3O2' },
        validate(p) { return checkParams(this.params, p); },
        tappable: p => !p.all,
        act(p, a) { const [k, v] = a.split(':'); if (k === 'atom') return Object.assign({}, p, { selected: p.selected === +v ? undefined : +v }); if (k === 'sp') return Object.assign({}, p, { species: v, selected: undefined }); return null; },
        compute(p) { return oxNumbers(p.species || 'C3O2'); },
        readout(p) {
            const key = p.species || 'C3O2', f = oxNumbers(key), S = OX_SP[key], rows = [['from the formula', `${f.element} averages ${fracText(f.average)}`], ['from the structure', f.numbers.map(v => (v > 0 ? `+${v}` : String(v))).join(', ')]];
            if (p.selected != null && S.atoms[p.selected] && S.atoms[p.selected][0] !== 'O') {
                const i = p.selected, toO = S.bonds.filter(b => (b[0] === i || b[1] === i) && S.atoms[b[0] === i ? b[1] : b[0]][0] === 'O').reduce((a, b) => a + b[2], 0);
                rows.push([`this ${f.element}`, `${toO} bond${toO === 1 ? '' : 's'} to O (each +1); bonds to ${f.element} count 0 → ${f.all[i] > 0 ? '+' : ''}${f.all[i]}`, 'note']);
            }
            return rows;
        },
        render(p, id, label) {
            const draw = (key, ox, oy, sc, live) => {
                const S = OX_SP[key], f = oxNumbers(key), P = ([, x, y]) => [ox + x * sc, oy + y * sc];
                let s = '';
                S.bonds.forEach(([i, j, o]) => { const a = P(S.atoms[i]), b = P(S.atoms[j]), dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), nx = -dy / L * 3.5, ny = dx / L * 3.5, hl = live && p.selected != null && (i === p.selected || j === p.selected);
                    const sh = q => [a[0] + dx * (q ? 0.22 : 0.22), a[1] + dy * 0.22, b[0] - dx * 0.22, b[1] - dy * 0.22];
                    const [x1, y1, x2, y2] = sh();
                    s += o === 2 ? line(x1 + nx, y1 + ny, x2 + nx, y2 + ny, hl ? C.val : BK.ink, hl ? 3 : 1.8) + line(x1 - nx, y1 - ny, x2 - nx, y2 - ny, hl ? C.val : BK.ink, hl ? 3 : 1.8) : line(x1, y1, x2, y2, hl ? C.val : BK.ink, hl ? 3 : 1.8); });
                S.atoms.forEach((a, i) => {
                    const [x, y] = P(a), isO = a[0] === 'O', sel = live && p.selected === i;
                    s += `<g data-figpart="${id}:atom-${i}"${live && !isO ? ` data-act="atom:${i}" tabindex="0" role="button" aria-label="${a[0]} ${i}" style="cursor:pointer"` : ''}>${sel ? circle(x, y - 5, 20 * sc + 4, 'rgba(255,190,40,.3)', C.val, 2) : ''}${tx(x, y + 2, a[0] + (a[3] ? '⁻' : ''), { size: 20 * sc, anchor: 'middle', weight: isO ? null : 700 })}`
                        + (!isO ? `<rect x="${num(x + 9 * sc, 1)}" y="${num(y - 40 * sc, 1)}" width="${num(30 * sc, 1)}" height="${num(22 * sc, 1)}" rx="${num(6 * sc, 1)}" style="fill:#FFFFFF;stroke:${f.all[i] ? C.plus : C.green}" stroke-width="1.2"/>` + tx(x + 24 * sc, y - 23 * sc, f.all[i] > 0 ? `+${f.all[i]}` : String(f.all[i]), { size: 16 * sc, anchor: 'middle', weight: 700, color: f.all[i] ? C.plus : C.green }) : '') + '</g>';
                });
                s += `<g data-figpart="${id}:average">${tx(ox + 220 * sc, oy + (key === 'C3O2' ? 150 : 240) * sc, `${S.formula}: average ${f.element} = ${fracText(f.average)}`, { size: 16 * sc, anchor: 'middle', color: C.pencil })}</g>`;
                return s;
            };
            if (p.all) {
                let s = `<rect width="520" height="840" style="fill:#E3F2E1"/>` + draw('C3O2', 30, 10, 1, false) + draw('Br3O8', 20, 220, 1, false) + draw('S4O6', 10, 540, 1, false);
                return svgWrap(id, 520, 840, s, label || 'Structures showing inequivalent oxidation states');
            }
            const key = p.species || 'C3O2', H = key === 'C3O2' ? 260 : 360, W = 520;
            let s = `<rect width="${W}" height="${H + (p.chips ? 50 : 0)}" style="fill:#E3F2E1"/>` + draw(key, 30, 50, 1, true);
            s += tx(10, 24, `${OX_SP[key].name}: tap a ${oxNumbers(key).element}`, { size: 16, weight: 700 });
            if (p.chips) s += chipRow(10, H + 6, [['sp:C3O2', 'C₃O₂', key === 'C3O2'], ['sp:Br3O8', 'Br₃O₈', key === 'Br3O8'], ['sp:S4O6', 'S₄O₆²⁻', key === 'S4O6']]);
            return svgWrap(id, W, H + (p.chips ? 50 : 0), s, label || `Oxidation numbers in ${OX_SP[key].formula}`);
        }
    });

    /* ==========================================================================
       Class 10 Science (NCERT), Chemistry Chapters 1–3: the laboratory figures
         lab_experiment   one experiment per scene, played in time: the apparatus, what you see, the equation and
                          the kind of reaction (Ch 1 Figs 1.1–1.10, Ch 2 Figs 2.1–2.4, 2.8–2.10, Ch 3 Figs 3.1–3.4,
                          3.7, 3.8, 3.11–3.13)
         ph_scale         pH against [H⁺] and [OH⁻] (Fig 2.6) and the universal-indicator colours with the book's
                          substances (Fig 2.7)
         metallurgy       the activity series and how each metal is extracted (Fig 3.9), and the extraction flow
                          chart (Fig 3.10)
         hazard_sign      the corrosive warning sign (Fig 2.5)
       Figs 3.5 and 3.6 (forming NaCl and MgCl₂) use electron_transfer.
       ========================================================================== */
    const LK = { wood: '#C98A3A', woodDk: '#8A5A1E', metal: '#8E99A8', metalDk: '#4E5A6A', glass: '#5F86A3', acid: 'rgba(250,236,160,.75)',
                 water: 'rgba(120,185,235,.55)', blue: 'rgba(40,120,220,.75)', ink: '#1E2747' };
    const lu = (t, a, b) => clamp((t - a) / (b - a), 0, 1);
    const mixC = (c1, c2, u) => { const h = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); const a = h(c1), b = h(c2); return `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], u))).join(',')})`; };
    const kit = {
        bench: (x, y, w) => `<path d="M${x},${y} L${x + w},${y} L${x + w - 30},${y + 22} L${x - 30},${y + 22} Z" style="fill:${LK.wood};stroke:${LK.woodDk}" stroke-width="1.4"/><path d="M${x - 30},${y + 22} H${x + w - 30} V${y + 30} H${x - 30} Z" style="fill:${LK.woodDk}"/>`,
        burner(x, yb, f = 1, t = 0) {
            let s = `<ellipse cx="${x}" cy="${yb}" rx="34" ry="7" style="fill:#9AA3AE;stroke:${LK.metalDk}"/><rect x="${x - 9}" y="${yb - 108}" width="18" height="104" style="fill:#B8C0CA;stroke:${LK.metalDk}"/>`
                + `<rect x="${x - 12}" y="${yb - 40}" width="24" height="12" style="fill:#7D8794"/><rect x="${x + 9}" y="${yb - 16}" width="22" height="7" style="fill:#7D8794"/>`;
            if (f > 0) { const h = 46 * f, w = 9 + Math.sin(t * 9) * 1.2;
                s += `<path d="M${x - w},${yb - 108} Q${x - w - 2},${yb - 108 - h * 0.5} ${x},${yb - 108 - h} Q${x + w + 2},${yb - 108 - h * 0.5} ${x + w},${yb - 108} Z" style="fill:#F59E0B"/><path d="M${x - 5},${yb - 108} Q${x - 4},${yb - 108 - h * 0.35} ${x},${yb - 108 - h * 0.6} Q${x + 4},${yb - 108 - h * 0.35} ${x + 5},${yb - 108} Z" style="fill:#FDE68A"/>`; }
            return s;
        },
        stand: (x, yb, h = 260) => `<rect x="${x - 50}" y="${yb - 10}" width="100" height="10" rx="2" style="fill:#6B7280"/><rect x="${x - 4}" y="${yb - h}" width="8" height="${h - 10}" style="fill:#9CA3AF;stroke:#6B7280"/>`,
        clamp: (x, y, x2) => `<rect x="${Math.min(x, x2)}" y="${y - 4}" width="${Math.abs(x2 - x)}" height="8" style="fill:#6B7280"/><rect x="${x - 7}" y="${y - 9}" width="14" height="18" style="fill:#4B5563"/>`,
        // a test tube: top at (x, y), length L, width w, tilted ang° (positive leans the bottom to the right); contents
        // from the bottom: o.solid [colour, height px], o.liquid [colour, height px]
        tube(x, y, L, w, ang = 0, o = {}) {
            const r = w / 2;
            let s = `<g transform="translate(${num(x, 1)} ${num(y, 1)}) rotate(${num(-ang, 1)})">`;
            const body = (h, c) => `<path d="M${-r + 1.5},${L - h} V${L - r} A${r - 1.5},${r - 1.5} 0 0 0 ${r - 1.5},${L - r} V${L - h} Z" style="fill:${c}"/>`;
            if (o.liquid) s += body(o.liquid[1], o.liquid[0]);
            if (o.solid) s += body(o.solid[1], o.solid[0]);
            if (o.gas) s += `<rect x="${-r + 2}" y="2" width="${w - 4}" height="${num(o.gas[1], 1)}" style="fill:${o.gas[0]}"/>`;
            s += `<path d="M${-r},0 V${L - r} A${r},${r} 0 0 0 ${r},${L - r} V0" style="fill:rgba(255,255,255,.18);stroke:${LK.glass}" stroke-width="1.8"/>`;
            if (o.cork) s += `<path d="M${-r - 2},-14 H${r + 2} L${r - 1},6 H${-r + 1} Z" style="fill:#C4813F;stroke:#7A4A1A"/>`;
            if (o.inner) s += o.inner;
            return s + '</g>';
        },
        flask(x, yb, w, h, o = {}) {     // conical flask, base centre (x, yb)
            const nw = w * 0.28, nh = h * 0.3, top = yb - h, ny = top + nh;
            const lv = o.level || 0, ly = yb - lv * (h - nh) * 0.9, k = (yb - ly) / (yb - ny), lw = w / 2 - (w / 2 - nw / 2) * k;
            let s = '';
            if (lv > 0) s += `<path d="M${num(x - lw, 1)},${num(ly, 1)} L${x - w / 2 + 4},${yb - 4} Q${x - w / 2 + 4},${yb} ${x - w / 2 + 12},${yb} H${x + w / 2 - 12} Q${x + w / 2 - 4},${yb} ${x + w / 2 - 4},${yb - 4} L${num(x + lw, 1)},${num(ly, 1)} Z" style="fill:${o.fill || LK.acid}"/>`;
            s += `<path d="M${x - nw / 2},${top} V${ny} L${x - w / 2},${yb - 6} Q${x - w / 2},${yb} ${x - w / 2 + 10},${yb} H${x + w / 2 - 10} Q${x + w / 2},${yb} ${x + w / 2},${yb - 6} L${x + nw / 2},${ny} V${top}" style="fill:rgba(255,255,255,.15);stroke:${LK.glass}" stroke-width="2"/>`;
            if (o.cork) s += `<path d="M${x - nw / 2 - 3},${top - 16} H${x + nw / 2 + 3} L${x + nw / 2 - 1},${top + 14} H${x - nw / 2 + 1} Z" style="fill:#C4813F;stroke:#7A4A1A"/>`;
            return s;
        },
        bubbles(x, y0, y1, w, t, n, seed, r = 3, col = 'rgba(255,255,255,.9)') {      // rising from y0 up to y1 inside width w
            const R = rnd(seed); let s = '';
            for (let i = 0; i < n; i++) { const bx = x + (R() - 0.5) * w, sp = 0.4 + R() * 0.6, ph = R(), u = ((t * sp * 0.6) + ph) % 1; s += circle(bx + Math.sin(u * 9 + i) * 2, lerp(y0, y1, u), r * (0.7 + R() * 0.6), col, '#5F86A3', 0.8); }
            return s;
        },
        wisps(x, y, t, n, col, h = 60, seed = 3) {     // smoke or fumes rising and spreading
            const R = rnd(seed); let s = '';
            for (let i = 0; i < n; i++) { const ph = R(), u = ((t * 0.35) + ph) % 1, dx = (R() - 0.5) * 40 * u; s += circle(x + dx + Math.sin(u * 6 + i) * 6, y - u * h, 5 + u * 10, col, null, 0, ` opacity="${num(0.65 * (1 - u), 2)}"`); }
            return s;
        },
        tongs: (x1, y1, x2, y2) => `${line(x1, y1, x2, y2 - 3, '#4B5563', 3)}${line(x1, y1 + 4, x2, y2 + 3, '#4B5563', 3)}`,
        hand: (x, y, flip = 1) => `<g transform="translate(${x} ${y}) scale(${flip} 1)"><path d="M0,0 q-18,-4 -30,6 q-6,8 4,12 q-6,8 4,12 q-4,8 8,10 q16,2 26,-8 q8,-14 -12,-32 Z" style="fill:#F6D2B8;stroke:#9A6B4F" stroke-width="1.2"/></g>`,
        dish: (x, y, w, fill) => `<path d="M${x - w / 2},${y} Q${x},${y + w * 0.42} ${x + w / 2},${y} Z" style="fill:${fill || '#FFFFFF'};stroke:#55606E" stroke-width="1.6"/>`,
        tripod: (x, yb, h = 120, w = 120) => `${line(x - w / 2, yb, x - w / 2 + 14, yb - h, '#374151', 4)}${line(x + w / 2, yb, x + w / 2 - 14, yb - h, '#374151', 4)}<rect x="${x - w / 2 + 6}" y="${yb - h - 6}" width="${w - 12}" height="6" style="fill:#9CA3AF;stroke:#6B7280"/>`,
        battery: (x, y, lbl = '') => `<rect x="${x - 24}" y="${y - 10}" width="48" height="20" rx="3" style="fill:#F28B6E;stroke:#7A2E1A"/>${tx(x, y + 5, lbl || '+  −', { size: 12, anchor: 'middle', weight: 700, color: '#3A1208' })}`,
        bulb: (x, y, on) => `${on ? circle(x, y, 26, 'rgba(253,224,71,.45)') : ''}${circle(x, y, 12, on ? '#FDE047' : '#F3F4F6', '#6B7280', 1.4)}<rect x="${x - 6}" y="${y + 10}" width="12" height="9" style="fill:#9CA3AF"/>${on ? line(x - 3, y + 2, x + 3, y - 4, '#B45309', 1.4) : line(x - 3, y + 2, x + 3, y - 4, '#6B7280', 1.2)}`,
        wire: pts => `<polyline points="${pts.map(q => q.map(v => num(v, 1)).join(',')).join(' ')}" style="fill:none;stroke:#1F2937" stroke-width="2.2"/>`,
        lbl: (x, y, x2, y2, text, anchor) => `${line(x, y, x2, y2, '#1F2937', 1)}${tx(x2 + (anchor === 'end' ? -4 : 4), y2 + 5, text, { size: 15, anchor: anchor || 'start' })}`,
        heat: (x, y, t) => `<path d="M${x},${y} q6,-8 0,-16 q-6,-8 0,-16" style="fill:none;stroke:#DC2626;stroke-width:2" opacity="${num(0.5 + 0.5 * Math.sin(t * 6), 2)}"/>`
    };

    /* the scenes: title, equation(s), the kind of reaction, length of play T (s), the moment the book's still is
       taken (book), the steps shown while it plays [[t, text]], and draw(t, p, id) → svg on a 600 × 400 bench */
    const LAB_SC = {};
    // ---------------- Ch 1
    LAB_SC.mg_burn = { fig: '1.1', title: 'Burning a magnesium ribbon in air', eq: ['2Mg(s) + O₂(g) → 2MgO(s)'], kind: 'combination (an oxide forms)', T: 8, book: 4,
        steps: [[0, 'A cleaned magnesium ribbon is held in tongs in the flame.'], [1.4, 'It catches fire and burns with a dazzling white light.'], [3, 'White powder, magnesium oxide, falls into the watch-glass.'], [6, 'Magnesium has combined with oxygen from the air.']],
        draw(t) {
            const burn = lu(t, 1.4, 6.5), L = 70 * (1 - burn), tip = [228 + L * 0.2, 190 - L * 0.1];
            let s = kit.bench(80, 370, 460) + kit.burner(200, 365, 1, t) + kit.dish(330, 352, 110, '#F9FAFB');
            s += kit.tongs(100, 120, 205, 190) + kit.hand(95, 112, 1) + line(208, 190, tip[0], tip[1], '#9CA3AF', 4);
            if (t >= 1.4 && burn < 1) s += circle(tip[0], tip[1], 26 + Math.sin(t * 20) * 4, 'rgba(255,255,255,.95)', '#FDE68A', 2) + [0, 1, 2, 3, 4, 5, 6, 7].map(i => line(tip[0], tip[1], tip[0] + Math.cos(i * 0.785 + t) * 46, tip[1] + Math.sin(i * 0.785 + t) * 46, '#FDE68A', 2)).join('');
            if (t >= 1.6) s += kit.wisps(tip[0] + 20, tip[1] + 10, t, 6, '#E5E7EB', -120, 5);
            const ash = lu(t, 2.5, 7);
            if (ash > 0) s += `<ellipse cx="330" cy="358" rx="${num(10 + 30 * ash, 1)}" ry="${num(3 + 5 * ash, 1)}" style="fill:#FFFFFF;stroke:#D1D5DB"/>`;
            s += kit.lbl(150, 160, 120, 92, 'Tongs', 'end') + kit.lbl(240, 192, 300, 150, 'Magnesium ribbon') + kit.lbl(380, 352, 430, 320, 'Watch-glass') + kit.lbl(340, 360, 430, 344, 'Magnesium oxide') + kit.lbl(185, 300, 120, 300, 'Burner', 'end');
            return s;
        } };
    LAB_SC.zn_acid = { fig: '1.2', title: 'Hydrogen from zinc and dilute sulphuric acid', eq: ['Zn(s) + H₂SO₄(aq) → ZnSO₄(aq) + H₂(g)'], kind: 'displacement (zinc displaces hydrogen)', T: 8, book: 5,
        steps: [[0, 'Zinc granules sit in a conical flask with dilute sulphuric acid.'], [1, 'Bubbles of gas form on the zinc: hydrogen.'], [3, 'The gas leaves through the glass tube; the flask feels warm.'], [5.5, 'The zinc slowly dissolves as zinc sulphate.']],
        draw(t) {
            const go = lu(t, 0.5, 1.5), zn = 1 - 0.35 * lu(t, 1, 8);
            let s = kit.bench(80, 370, 460) + kit.flask(240, 362, 190, 260, { level: 0.22, cork: true });
            s += `<rect x="236" y="70" width="8" height="70" style="fill:rgba(255,255,255,.6);stroke:${LK.glass}"/>`;
            const R = rnd(4); for (let i = 0; i < 12; i++) s += `<ellipse cx="${num(170 + R() * 140, 1)}" cy="${num(352 - R() * 8, 1)}" rx="${num(7 * zn, 1)}" ry="${num(5 * zn, 1)}" style="fill:#9CA3AF;stroke:#4B5563"/>`;
            if (go > 0) {          // bubbles in the acid, and H₂ molecules (pairs) streaming out of the glass tube
                s += kit.bubbles(240, 352, 318, 140, t, 18, 9);
                const R = rnd(13); for (let i = 0; i < 8; i++) { const u = ((t * 0.45) + R()) % 1, x = 240 + (R() - 0.5) * 14 * (1 + u * 2), y = lerp(66, 8, u), op = num(go * (1 - u * 0.6), 2); s += `<g opacity="${op}">${circle(x - 3.2, y, 4, '#DBEAFE', '#2563EB', 1)}${circle(x + 3.2, y, 4, '#DBEAFE', '#2563EB', 1)}</g>`; }
                s += arrowTo(270, 60, 270, 18, '#2563EB', 1.6, 8);
            }
            if (t > 3) s += kit.heat(335, 330, t) + kit.heat(350, 320, t + 1);
            s += kit.lbl(252, 30, 330, 30, 'H₂ gas coming out') + kit.lbl(244, 110, 330, 110, 'Glass tube') + kit.lbl(270, 158, 330, 150, 'Cork') + kit.lbl(320, 280, 360, 250, 'Conical flask') + kit.lbl(320, 336, 380, 300, 'Dilute sulphuric acid') + kit.lbl(300, 352, 380, 340, 'Zinc granules');
            return s;
        } };
    LAB_SC.cao_water = { fig: '1.3', title: 'Calcium oxide with water: slaked lime', eq: ['CaO(s) + H₂O(l) → Ca(OH)₂(aq) + heat'], kind: 'combination, exothermic (gives out heat)', T: 7, book: 4.5,
        steps: [[0, 'A beaker of water.'], [0.8, 'Lumps of calcium oxide (quicklime) are added.'], [2, 'It reacts vigorously, hissing: the beaker becomes hot.'], [4.5, 'Calcium hydroxide (slaked lime) forms, used for whitewashing.']],
        draw(t) {
            const add = lu(t, 0.8, 1.6), hot = lu(t, 1.8, 5), T = 30 + 45 * hot;
            let s = kit.bench(80, 370, 460) + glassBeaker(200, 170, 180, 190, 0.6, mixC('#9CCCF0', '#E8EEF3', lu(t, 1.8, 6)), { stroke: LK.glass });
            const R = rnd(6); for (let i = 0; i < 9; i++) { const x = 230 + R() * 120, y = lerp(120, 350 - R() * 10, add); s += circle(x, y, 7, '#F5F5F4', '#78716C', 1); }
            if (t > 1.8) s += kit.bubbles(290, 350, 260, 150, t, 16, 3) + kit.wisps(260, 250, t, 5, '#FFFFFF', 70, 2) + kit.heat(400, 300, t) + kit.heat(415, 270, t + 1);
            s += `<rect x="350" y="120" width="8" height="220" rx="4" style="fill:#FFFFFF;stroke:#6B7280"/><rect x="351.5" y="${num(330 - T * 2.4, 1)}" width="5" height="${num(T * 2.4, 1)}" style="fill:#DC2626"/>${tx(366, 136, `${Math.round(T)} °C`, { size: 16, weight: 700, color: C.plus })}`;
            s += kit.hand(195, 300, -1) + kit.lbl(210, 180, 140, 160, 'Beaker', 'end') + kit.lbl(240, 300, 140, 250, 'Water', 'end') + kit.lbl(250, 350, 140, 340, 'Calcium oxide', 'end');
            return s;
        } };
    LAB_SC.feso4_heat = { fig: '1.4', title: 'Heating ferrous sulphate crystals', eq: ['FeSO₄·7H₂O → FeSO₄ + 7H₂O (water lost first)', '2FeSO₄(s) → Fe₂O₃(s) + SO₂(g) + SO₃(g)'], kind: 'decomposition by heat (thermal)', T: 8, book: 5,
        steps: [[0, 'Green ferrous sulphate crystals are heated in a boiling tube.'], [1.5, 'They lose their water of crystallisation: droplets form on the cool part of the tube.'], [3.5, 'The solid turns reddish-brown (ferric oxide).'], [4.5, 'A smell of burning sulphur: SO₂ and SO₃ gases escape. (Waft the gas gently towards the nose.)']],
        draw(t) {
            const c = t < 1.5 ? '#7FB069' : t < 3.5 ? mixC('#7FB069', '#E5E7EB', lu(t, 1.5, 3)) : mixC('#E5E7EB', '#9A3412', lu(t, 3.5, 5.5));
            let s = kit.bench(80, 370, 460) + kit.burner(300, 365, 1, t);
            s += kit.tube(245, 140, 130, 22, 27, { solid: [c, 26], inner: t > 1.6 && t < 6 ? [10, 26, 44].map((v, i) => circle(-5 + i * 5, v + 20, 2.4, '#93C5FD')).join('') : '' });
            s += kit.tongs(200, 160, 268, 182) + kit.hand(196, 150, 1);
            if (t > 4.5) s += kit.wisps(250, 140, t, 6, '#D6D3D1', 80, 8);
            s += kit.lbl(320, 210, 380, 200, 'Boiling tube') + kit.lbl(330, 254, 380, 240, 'Ferrous sulphate crystals') + kit.lbl(290, 320, 230, 320, 'Burner', 'end');
            return s;
        } };
    LAB_SC.pbno3_heat = { fig: '1.5', title: 'Heating lead nitrate', eq: ['2Pb(NO₃)₂(s) → 2PbO(s) + 4NO₂(g) + O₂(g)'], kind: 'decomposition by heat (thermal)', T: 8, book: 5,
        steps: [[0, 'White lead nitrate powder is heated in a boiling tube.'], [1.6, 'It crackles, and brown fumes appear: nitrogen dioxide (NO₂).'], [4, 'Oxygen is given off too; a yellowish lead oxide stays in the tube.']],
        draw(t) {
            let s = kit.bench(80, 370, 460) + kit.burner(300, 365, 1, t);
            s += kit.tube(350, 140, 130, 22, -30, { solid: [mixC('#F9FAFB', '#EAB308', lu(t, 2, 6)), 22], gas: t > 1.6 ? ['rgba(160,82,45,.45)', 100 * lu(t, 1.6, 4)] : null });
            s += kit.tongs(420, 150, 360, 168) + kit.hand(425, 142, -1);
            if (t > 1.8) s += kit.wisps(350, 130, t, 9, '#A0522D', 100, 4);
            s += kit.lbl(372, 168, 440, 196, 'Boiling tube') + kit.lbl(312, 250, 440, 230, 'Lead nitrate') + kit.lbl(292, 320, 230, 320, 'Burner', 'end');
            return s;
        } };
    LAB_SC.electrolysis = { fig: '1.6', title: 'Electrolysis of water', eq: ['2H₂O(l) → 2H₂(g) + O₂(g)'], kind: 'decomposition by electricity (electrolytic)', T: 10, book: 7,
        steps: [[0, 'Water (with a few drops of acid) in a mug; two test tubes full of water stand over the graphite electrodes.'], [1, 'The current is switched on: bubbles rise from both electrodes.'], [3, 'Gas collects at the top of each tube, pushing the water down.'], [6, 'The tube over the cathode (−) holds twice as much gas as the other: hydrogen : oxygen = 2 : 1.']],
        draw(t) {
            const run = lu(t, 1, 10), vH = 130 * run * 0.9, vO = vH / 2;
            // inverted tubes drawn upright: closed end up
            const inv = (x, gasH, lab) => `<path d="M${x - 15},260 V${100 + 15} A15,15 0 0 1 ${x + 15},${100 + 15} V260" style="fill:${LK.water};stroke:${LK.glass}" stroke-width="1.8"/><path d="M${x - 13.5},${100 + 15} A13.5,13.5 0 0 1 ${x + 13.5},${100 + 15} V${num(102 + gasH, 1)} H${x - 13.5} Z" style="fill:#FFFFFF"/>${tx(x, 86, lab, { size: 15, anchor: 'middle', weight: 700 })}`;
            let s = glassBeaker(150, 120, 300, 180, 0.72, LK.water, { stroke: LK.glass }) + `<rect x="226" y="250" width="10" height="70" style="fill:#374151"/><rect x="364" y="250" width="10" height="70" style="fill:#374151"/>` + inv(231, vO, 'Oxygen') + inv(369, vH, 'Hydrogen');
            if (t > 1) s += kit.bubbles(231, 300, 110 + vO, 16, t, 6, 3, 2.4) + kit.bubbles(369, 300, 110 + vH, 16, t, 10, 7, 2.4);
            s += kit.wire([[231, 320], [231, 360], [280, 380]]) + kit.wire([[369, 320], [369, 360], [330, 380]]) + kit.battery(305, 380, '6 V');
            s += tx(170, 390, 'Anode (+)', { size: 15 }) + tx(400, 390, 'Cathode (−)', { size: 15 });
            if (t > 2) s += tx(470, 150, `H₂ : O₂`, { size: 18, weight: 700, color: C.val }) + tx(470, 176, '2 : 1', { size: 18, weight: 700, color: C.val }) + tx(470, 200, 'by volume', { size: 14, color: C.pencil });
            return s;
        } };
    LAB_SC.agcl_sun = { fig: '1.7', title: 'Silver chloride in sunlight', eq: ['2AgCl(s) → 2Ag(s) + Cl₂(g)   (sunlight)'], kind: 'decomposition by light (photolytic)', T: 7, book: 4,
        steps: [[0, 'White silver chloride in a china dish is kept in sunlight.'], [1.5, 'It slowly turns grey: silver metal is forming.'], [4.5, 'Light energy breaks silver chloride into silver and chlorine. Black-and-white photography uses this.']],
        draw(t) {
            let s = kit.bench(110, 370, 400);
            s += `<rect x="190" y="60" width="200" height="150" style="fill:#E0F2FE;stroke:#92400E" stroke-width="5"/><line x1="290" y1="60" x2="290" y2="210" style="stroke:#92400E" stroke-width="4"/><line x1="190" y1="135" x2="390" y2="135" style="stroke:#92400E" stroke-width="4"/>`;
            s += `<path d="M380,70 L250,330 L380,330 Z" style="fill:rgba(253,224,71,${num(0.25 + 0.15 * Math.sin(t * 3), 2)})"/>` + tx(300, 120, 'Sunlight', { size: 18, weight: 700, color: '#B45309' });
            s += kit.dish(300, 340, 150, mixC('#F9FAFB', '#6B7280', lu(t, 1.2, 6)));
            s += kit.lbl(370, 340, 430, 330, 'China dish') + kit.lbl(320, 346, 430, 356, 'Silver chloride');
            return s;
        } };
    LAB_SC.fe_cuso4 = { fig: '1.8', title: 'Iron nails in copper sulphate solution', eq: ['Fe(s) + CuSO₄(aq) → FeSO₄(aq) + Cu(s)'], kind: 'displacement (iron displaces copper)', T: 9, book: 6,
        steps: [[0, 'Clean iron nails hang by a thread in blue copper sulphate solution.'], [1.5, 'A brown coating of copper forms on the nails.'], [4, 'The blue colour fades towards pale green (iron sulphate).'], [6.5, 'Iron is more reactive than copper, so it displaces copper from its salt.']],
        draw(t, p) {
            const u = lu(t, 1, 8), sol = mixC('#2B7BD8', '#B8DDB0', u), nail = mixC('#9CA3AF', '#A0522D', u);
            let s = kit.bench(80, 370, 460) + kit.stand(220, 362, 320) + kit.clamp(220, 110, 320);
            s += kit.tube(320, 80, 230, 44, 0, { liquid: [sol, 160] });
            s += line(305, 80, 312, 160, '#374151', 1) + line(335, 80, 328, 160, '#374151', 1) + `<path d="M310,160 L314,250 L318,160 Z" style="fill:${nail};stroke:#374151"/><path d="M322,160 L326,250 L330,160 Z" style="fill:${nail};stroke:#374151"/>`;
            if (p.compare || t >= 8.5) {
                s += `<g transform="translate(400 160)"><rect x="0" y="0" width="190" height="150" rx="8" style="fill:#FFFBEB;stroke:#C98A3A"/>${tx(95, 20, 'before | after', { size: 14, anchor: 'middle', color: C.pencil })}`
                    + `<path d="M24,40 L28,120 L32,40 Z" style="fill:#9CA3AF;stroke:#374151"/><path d="M54,40 L58,120 L62,40 Z" style="fill:#A0522D;stroke:#374151"/>`
                    + kit.tube(120, 34, 100, 24, 0, { liquid: ['#2B7BD8', 60] }) + kit.tube(160, 34, 100, 24, 0, { liquid: ['#B8DDB0', 60] }) + tx(120, 146, 'A', { size: 13, anchor: 'middle' }) + tx(160, 146, 'B', { size: 13, anchor: 'middle' }) + '</g>';
            }
            s += kit.lbl(342, 100, 400, 90, 'Test tube') + kit.lbl(312, 130, 400, 120, 'Thread') + kit.lbl(340, 210, 400, 140, 'Copper sulphate solution');
            return s;
        } };
    LAB_SC.bacl2 = { fig: '1.9', title: 'Sodium sulphate and barium chloride', eq: ['Na₂SO₄(aq) + BaCl₂(aq) → BaSO₄(s) + 2NaCl(aq)'], kind: 'double displacement: ions swap partners; a precipitate forms', T: 7, book: 4,
        steps: [[0, 'Sodium sulphate solution is poured into barium chloride solution.'], [1.4, 'A white solid appears at once: a precipitate of barium sulphate.'], [3.5, 'Ba²⁺ meets SO₄²⁻ and they form insoluble BaSO₄; Na⁺ and Cl⁻ stay dissolved.']],
        draw(t) {
            const pour = lu(t, 0.4, 3), ppt = lu(t, 1.2, 5);
            let s = kit.tube(180, 110, 200, 46, 0, { liquid: ['rgba(200,225,245,.7)', 70 + 40 * pour] }) + kit.hand(150, 210, 1);
            s += kit.tube(194, 106, 150, 40, -(100 + 22 * pour), { liquid: ['rgba(220,240,255,.8)', 60 * (1 - pour) + 10] });
            if (pour > 0 && pour < 1) s += line(186, 112, 186, 270, 'rgba(160,200,235,.8)', 4);
            const R = rnd(9); let d = ''; for (let i = 0; i < Math.round(ppt * 40); i++) d += circle(166 + R() * 28, lerp(240, 300, R()) + ppt * 8, 2.6, '#FFFFFF', '#9CA3AF', 0.6);
            s += d;
            // the ions close up
            s += `<g transform="translate(330 70)"><rect width="250" height="220" rx="12" style="fill:#FFFFFF;stroke:#B9BEC8"/>${tx(125, 22, 'ions in solution', { size: 14, anchor: 'middle', color: C.pencil })}`;
            const io = (x, y, t2, c) => circle(x, y, 16, c, '#374151', 1) + tx(x, y + 5, t2, { size: 11, anchor: 'middle', weight: 700 });
            const m = ease(ppt);
            s += io(lerp(40, 112, m), lerp(60, 180, m), 'Ba²⁺', '#C4B5FD') + io(lerp(200, 140, m), lerp(60, 180, m), 'SO₄²⁻', '#FCD34D') + io(60, 130, 'Na⁺', '#E5E7EB') + io(200, 130, 'Cl⁻', '#A7F3D0') + io(110, 100, 'Na⁺', '#E5E7EB') + io(170, 110, 'Cl⁻', '#A7F3D0');
            if (m > 0.95) s += tx(126, 210, 'BaSO₄: insoluble, settles', { size: 13, anchor: 'middle', color: C.plus, weight: 700 });
            s += '</g>' + kit.lbl(210, 290, 260, 360, 'barium chloride') + kit.lbl(110, 66, 60, 24, 'sodium sulphate');
            return s;
        } };
    LAB_SC.cu_heat = { fig: '1.10', title: 'Heating copper powder in air, then passing hydrogen', eq: ['2Cu + O₂ → 2CuO   (heat)', 'CuO + H₂ → Cu + H₂O   (heat)'], kind: 'oxidation (gain of oxygen), then reduction (loss of oxygen)', T: 10, book: 4,
        steps: [[0, 'Brown copper powder is heated in a china dish.'], [1.5, 'The surface turns black: copper oxide. Copper has gained oxygen (oxidised).'], [5.5, 'Now hydrogen gas is passed over the hot black solid.'], [7, 'It turns brown again: CuO lost oxygen (reduced) and H₂ gained it (oxidised to water). Both together: a redox reaction.']],
        draw(t) {
            const black = lu(t, 1.4, 4) * (1 - lu(t, 6.2, 9)), col = mixC('#B45309', '#1F2937', black);
            let s = kit.bench(80, 370, 460) + kit.burner(300, 365, 1, t) + kit.tripod(300, 365, 140, 150);
            s += `<rect x="232" y="214" width="136" height="8" style="fill:#CBD5E1;stroke:#64748B" stroke-dasharray="2 2"/>` + kit.dish(300, 200, 130, '#F3F4F6') + `<ellipse cx="300" cy="206" rx="40" ry="7" style="fill:${col}"/>`;
            if (t > 5.5) s += `<path d="M120,150 H250" style="stroke:#9CA3AF" stroke-width="8"/>${arrowTo(130, 136, 200, 136, '#2563EB', 2.4, 10)}${tx(130, 126, 'H₂ in', { size: 15, weight: 700, color: '#2563EB' })}` + (t > 6.5 ? kit.wisps(330, 190, t, 4, '#BFDBFE', 60, 4) : '');
            s += kit.lbl(260, 202, 140, 190, 'China dish', 'end') + kit.lbl(370, 218, 440, 216, 'Wire gauze') + kit.lbl(360, 300, 440, 280, 'Tripod stand') + kit.lbl(300, 330, 440, 330, 'Burner');
            return s;
        } };
    // ---------------- Ch 2
    LAB_SC.h2_test = { fig: '2.1', title: 'Zinc with dilute sulphuric acid: testing the gas', eq: ['Zn(s) + H₂SO₄(aq) → ZnSO₄(aq) + H₂(g)', 'Acid + metal → salt + hydrogen'], kind: 'acid + metal: hydrogen is given off', T: 9, book: 6.5,
        steps: [[0, 'Zinc granules react with dilute sulphuric acid in a test tube.'], [1, 'The gas passes through the delivery tube into soap solution and makes bubbles.'], [3, 'The soap bubbles are filled with the gas and float up.'], [5.8, 'A burning candle near a bubble: the gas burns with a pop sound. The gas is hydrogen.']],
        draw(t) {
            let s = kit.stand(110, 370, 300) + kit.clamp(110, 130, 160) + kit.tube(160, 110, 150, 34, 0, { cork: true, liquid: [LK.acid, 60], inner: t > 0.6 ? kit.bubbles(0, 140, 95, 22, t, 8, 2, 2) : '' });
            const R = rnd(3); for (let i = 0; i < 6; i++) s += circle(152 + R() * 16, 252 - R() * 6, 4, '#9CA3AF', '#4B5563', 0.8);
            s += `<polyline points="160,96 160,70 260,70 290,330" style="fill:none;stroke:#94A3B8" stroke-width="6"/>` + glassBeaker(220, 280, 150, 80, 0.6, 'rgba(200,225,250,.7)', { stroke: LK.glass });
            if (t > 1) s += kit.bubbles(290, 330, 300, 30, t, 6, 5, 4);
            const up = (k, d) => { const u = ((t - 2.5 - d) * 0.25) % 1; return t > 2.5 + d ? circle(320 + k * 40 + Math.sin(u * 7) * 8, 280 - u * 220, 12, 'rgba(219,234,254,.55)', '#93C5FD', 1.2) : ''; };
            if (t < 5.8 || t > 6.6) s += up(0, 0) + up(1, 0.8) + up(0.5, 1.6);
            s += `<rect x="440" y="160" width="10" height="60" transform="rotate(-35 445 190)" style="fill:#F3E8FF;stroke:#7E22CE"/>` + `<path d="M418,152 q-6,-14 0,-24 q6,10 0,24 Z" style="fill:#F59E0B"/>`;
            if (t >= 5.8 && t < 6.8) s += circle(400, 150, 30 * lu(t, 5.8, 6.2) + 6, 'rgba(253,186,116,.85)', '#F97316', 2) + tx(400, 110, 'POP!', { size: 22, anchor: 'middle', weight: 700, color: C.plus });
            s += kit.lbl(178, 220, 220, 200, 'Dilute sulphuric acid') + kit.lbl(166, 250, 220, 250, 'Zinc granules') + kit.lbl(360, 340, 420, 360, 'Soap solution') + kit.lbl(440, 175, 480, 210, 'Candle');
            return s;
        } };
    LAB_SC.co2_test = { fig: '2.2', title: 'Sodium carbonate with acid: carbon dioxide turns lime water milky', eq: ['Na₂CO₃(s) + 2HCl(aq) → 2NaCl(aq) + H₂O(l) + CO₂(g)', 'Ca(OH)₂(aq) + CO₂(g) → CaCO₃(s) + H₂O(l)', 'CaCO₃(s) + H₂O(l) + CO₂(g) → Ca(HCO₃)₂(aq)   (excess CO₂)'], kind: 'acid + metal carbonate → salt + water + carbon dioxide', T: 10, book: 5,
        steps: [[0, 'Dilute HCl is added through the thistle funnel to sodium carbonate.'], [1, 'It fizzes: carbon dioxide gas.'], [2.5, 'The gas bubbles through lime water, which turns milky (calcium carbonate forms).'], [7, 'With much more CO₂ the milkiness clears: soluble calcium hydrogencarbonate forms.']],
        draw(t) {
            const milk = lu(t, 2.5, 5) * (1 - lu(t, 7, 9.5));
            let s = kit.stand(150, 370, 300) + kit.clamp(150, 170, 210) + kit.tube(210, 150, 150, 36, 0, { cork: true, liquid: [LK.acid, 60 * lu(t, 0, 1) + 4], inner: t > 1 ? kit.bubbles(0, 140, 90, 24, t, 10, 4, 2.2) : '' });
            s += `<rect x="198" y="60" width="6" height="210" style="fill:rgba(255,255,255,.5);stroke:${LK.glass}"/><path d="M188,62 Q201,40 214,62 Z" style="fill:rgba(255,255,255,.6);stroke:${LK.glass}"/>`;
            const R = rnd(8); for (let i = 0; i < 8; i++) s += circle(200 + R() * 20, 290 - R() * 8, 3, '#F9FAFB', '#9CA3AF', 0.8);
            s += `<polyline points="220,136 220,100 360,100 360,300" style="fill:none;stroke:#94A3B8" stroke-width="5"/>` + kit.tube(360, 160, 170, 40, 0, { liquid: [`rgba(${Math.round(lerp(220, 245, milk))},${Math.round(lerp(235, 245, milk))},${Math.round(lerp(250, 245, milk))},${num(0.5 + 0.45 * milk, 2)})`, 110] });
            if (t > 2.5) s += kit.bubbles(360, 318, 222, 14, t, 6, 6, 2.4);
            s += kit.lbl(200, 60, 140, 60, 'Thistle funnel', 'end') + kit.lbl(212, 290, 150, 300, 'Sodium carbonate', 'end') + kit.lbl(228, 250, 260, 260, 'Dilute HCl') + kit.lbl(380, 280, 420, 280, 'Lime water');
            s += tx(420, 200, milk > 0.5 ? 'milky' : t > 7 ? 'clears again' : '', { size: 16, weight: 700, color: C.val });
            return s;
        } };
    LAB_SC.conduct = { fig: '2.3', title: 'Does a solution conduct electricity?', eq: ['HCl(aq) → H⁺(aq) + Cl⁻(aq)'], kind: 'acids in water give ions (H⁺), which carry the current', T: 7, book: 5,
        variants: { key: 'liquid', list: [['hcl', 'dilute HCl'], ['h2so4', 'dilute H₂SO₄'], ['glucose', 'glucose'], ['alcohol', 'alcohol']] },
        steps: [[0, 'Two nails in a rubber cork stand in the solution, wired to a 6 V battery, a bulb and a switch.'], [1.2, 'The switch is closed.'], [2, 'With an acid the bulb glows: H⁺ and the anion move and carry the current. Glucose and alcohol give no ions, so the bulb stays dark.']],
        draw(t, p) {
            const liq = p.liquid || 'hcl', acid = liq === 'hcl' || liq === 'h2so4', on = t >= 1.2;
            let s = glassBeaker(170, 180, 220, 170, 0.65, acid ? LK.acid : 'rgba(225,235,245,.75)', { stroke: LK.glass });
            s += `<path d="M230,330 H330 L320,350 H240 Z" style="fill:#B45309"/><rect x="246" y="250" width="5" height="82" style="fill:#4B5563"/><rect x="309" y="250" width="5" height="82" style="fill:#4B5563"/>`;
            s += kit.wire([[248, 250], [248, 80], [330, 80]]) + kit.wire([[312, 250], [312, 130], [420, 130], [420, 80], [390, 80]]) + kit.battery(280, 80, '6 V') + kit.bulb(360, 80, acid && on) + tx(440, 136, on ? 'switch closed' : 'switch open', { size: 14, color: C.pencil });
            if (acid && on) { const R = rnd(5); for (let i = 0; i < 10; i++) { const y = 260 + R() * 60, ph = R(), dir = i % 2 ? 1 : -1, x = 280 + dir * (((t * 0.3 + ph) % 1) * 28 - 14); s += circle(x, y, 7, i % 2 ? '#FCA5A5' : '#93C5FD', '#374151', 0.8) + tx(x, y + 4, i % 2 ? 'H⁺' : (liq === 'hcl' ? 'Cl⁻' : 'SO₄²⁻').slice(0, 3), { size: 8, anchor: 'middle', weight: 700 }); } }
            s += kit.lbl(370, 260, 430, 250, liq === 'hcl' ? 'Dilute HCl solution' : liq === 'h2so4' ? 'Dilute H₂SO₄' : liq === 'glucose' ? 'Glucose solution' : 'Alcohol') + kit.lbl(250, 300, 150, 300, 'Nail', 'end') + kit.lbl(260, 340, 150, 345, 'Rubber cork', 'end');
            return s;
        } };
    LAB_SC.hcl_dry = { fig: '2.4', title: 'Dry HCl gas and litmus paper', eq: ['NaCl(s) + H₂SO₄(conc.) → NaHSO₄ + HCl(g)', 'HCl + H₂O → H₃O⁺ + Cl⁻'], kind: 'an acid shows acidic behaviour only in water (H⁺ ions)', T: 7, book: 5,
        variants: { key: 'litmus', list: [['dry', 'dry blue litmus'], ['moist', 'moist blue litmus']] },
        steps: [[0, 'Concentrated sulphuric acid is added to sodium chloride.'], [1.2, 'Hydrogen chloride gas forms; the guard tube of calcium chloride dries it.'], [3, 'The gas reaches the litmus paper.'], [4, 'Dry litmus: no change, because dry HCl gives no H⁺ ions. Moist litmus turns red: in water HCl gives H⁺ (H₃O⁺).']],
        draw(t, p) {
            const moist = p.litmus === 'moist', hit = lu(t, 3, 4.5), col = moist ? mixC('#3B82F6', '#DC2626', hit) : '#3B82F6';
            let s = kit.tube(170, 120, 190, 44, 0, { cork: true, solid: ['#F9FAFB', 30] }) + `<path d="M160,40 L168,108" style="stroke:#6B7280;stroke-width:4"/>` + kit.hand(140, 40, 1);
            if (t > 0.5 && t < 1.5) s += circle(166, lerp(110, 260, lu(t, 0.5, 1.5)), 3, '#93C5FD');
            s += `<polyline points="180,106 180,80 300,80" style="fill:none;stroke:#94A3B8" stroke-width="5"/><ellipse cx="340" cy="80" rx="42" ry="16" style="fill:#E5E7EB;stroke:#6B7280"/>`;
            const R = rnd(2); for (let i = 0; i < 10; i++) s += circle(310 + R() * 60, 74 + R() * 12, 3, '#F9FAFB', '#9CA3AF', 0.6);
            s += `<polyline points="382,80 420,80" style="fill:none;stroke:#94A3B8" stroke-width="5"/>`;
            if (t > 1.2) s += kit.wisps(430, 80, t, 5, '#D1D5DB', 40, 3);
            s += `<rect x="440" y="40" width="24" height="70" style="fill:${col};stroke:#1E3A8A"/>` + tx(452, 130, moist ? 'moist' : 'dry', { size: 14, anchor: 'middle', weight: 700 }) + kit.hand(490, 50, -1);
            s += kit.lbl(170, 290, 240, 300, 'Sodium chloride') + kit.lbl(340, 96, 340, 150, 'Guard tube (CaCl₂)') + kit.lbl(162, 70, 220, 160, 'conc. H₂SO₄ (dropper)');
            return s;
        } };
    LAB_SC.chlor_alkali = { fig: '2.8', title: 'The chlor-alkali process: electrolysis of brine', eq: ['2NaCl(aq) + 2H₂O(l) → 2NaOH(aq) + Cl₂(g) + H₂(g)'], kind: 'electrolysis: chlorine at the anode, hydrogen at the cathode, NaOH near the cathode', T: 9, book: 5,
        steps: [[0, 'Brine (NaCl solution) flows into a cell with a membrane between the electrodes.'], [1, 'The current is switched on.'], [2, 'Chlorine gas rises at the anode (+); hydrogen gas at the cathode (−).'], [4, 'Na⁺ passes through the membrane to the cathode side, where it stays with OH⁻: sodium hydroxide solution flows out.']],
        draw(t) {
            const on = t >= 1;
            let s = `<rect x="110" y="140" width="380" height="180" style="fill:${LK.water};stroke:${LK.glass}" stroke-width="2.4"/>` + line(300, 120, 300, 320, '#475569', 2, '6 5');
            s += `<rect x="200" y="160" width="26" height="110" style="fill:#1F2937"/><rect x="374" y="160" width="26" height="110" style="fill:#1F2937"/>` + kit.wire([[213, 160], [213, 90], [280, 90]]) + kit.wire([[387, 160], [387, 90], [320, 90]]) + kit.battery(300, 90, '+    −');
            s += tx(213, 292, 'Anode (+)', { size: 14, anchor: 'middle' }) + tx(387, 292, 'Cathode (−)', { size: 14, anchor: 'middle' });
            if (on) {      // the particles: Cl⁻ gives up its electron at the anode and Cl₂ rises; at the cathode water gives H₂ and OH⁻
                const tt = t - 1;
                s += streamSvg([[150, 260], [196, 230], [196, 140], [180, 60]], tt, { n: 4, period: 4, species: 'Cl-', change: [[0.3, 'Cl2']], seed: 2, jitter: 10, k: 1.3 });
                s += streamSvg([[460, 290], [404, 250], [404, 140], [420, 60]], tt, { n: 4, period: 4, species: 'H2O', change: [[0.32, 'H2']], seed: 3, jitter: 10, k: 1.3 });
                s += streamSvg([[404, 230], [470, 262]], tt, { n: 3, period: 3, species: 'OH-', seed: 5, jitter: 20, k: 1.3 });
                s += tx(150, 50, 'Cl₂ gas', { size: 16, weight: 700, color: '#4D7C0F' }) + tx(430, 50, 'H₂ gas', { size: 16, weight: 700, color: '#1D4ED8' });
                s += tx(150, 128, '2Cl⁻ → Cl₂ + 2e⁻', { size: 12, weight: 700, color: C.plus, anchor: 'middle' }) + tx(470, 128, '2H₂O + 2e⁻ → H₂ + 2OH⁻', { size: 12, weight: 700, color: C.minusC, anchor: 'middle' });
            }
            if (t > 3) s += streamSvg([[250, 220], [350, 220]], t, { n: 3, period: 3, species: 'Na+', seed: 4, jitter: 50, k: 1.3 });
            s += arrowTo(40, 300, 108, 300, '#374151', 2, 10) + tx(40, 292, 'Brine in', { size: 14 }) + arrowTo(492, 300, 570, 300, '#374151', 2, 10) + tx(500, 292, t > 4 ? 'NaOH out' : 'out', { size: 14, weight: t > 4 ? 700 : null });
            s += tx(300, 340, 'Membrane', { size: 14, anchor: 'middle', color: C.pencil });
            s += tx(110, 380, 'Cl₂: water treatment, PVC, bleaching powder.  H₂: fuels, margarine, ammonia.', { size: 13, color: C.pencil }) + tx(110, 398, 'NaOH: soaps and detergents, paper making, de-greasing metals, artificial fibres.', { size: 13, color: C.pencil });
            return s;
        } };
    LAB_SC.cuso4_water = { fig: '2.9', title: 'Water of crystallisation in copper sulphate', eq: ['CuSO₄·5H₂O (blue) ⇌ CuSO₄ (white) + 5H₂O'], kind: 'heating removes water of crystallisation; adding water brings back the colour', T: 9, book: 3.5,
        steps: [[0, 'Blue copper sulphate crystals are heated in a boiling tube.'], [1.2, 'Water droplets appear on the cooler part of the tube.'], [2.5, 'The crystals turn white: they have lost their water of crystallisation.'], [6, 'A few drops of water are added to the cooled white solid: it turns blue again.']],
        draw(t) {
            const white = lu(t, 1.5, 4) * (1 - lu(t, 6.2, 7.5)), col = mixC('#2563EB', '#F3F4F6', white), heat = t < 5.5;
            let s = kit.bench(80, 370, 460) + kit.burner(300, 365, heat ? 1 : 0, t);
            s += kit.tube(245, 140, 130, 22, 27, { solid: [col, 24], inner: t > 1.2 && t < 5.5 ? [12, 26, 40].map((v, i) => circle(-4 + i * 4, v + 18, 2.4, '#93C5FD')).join('') : '' }) + kit.tongs(200, 160, 268, 182) + kit.hand(196, 150, 1);
            if (t > 6 && t < 7) s += circle(400, lerp(120, 240, lu(t, 6, 6.8)), 4, '#60A5FA') + tx(410, 116, 'a few drops of water', { size: 14 });
            s += kit.lbl(320, 210, 380, 200, 'Boiling tube') + kit.lbl(330, 254, 380, 240, 'Copper sulphate crystals') + kit.lbl(290, 320, 230, 320, 'Burner', 'end');
            return s;
        } };
    LAB_SC.extinguisher = { fig: '2.10', title: 'A soda-acid fire extinguisher', eq: ['2NaHCO₃(aq) + H₂SO₄(aq) → Na₂SO₄(aq) + 2H₂O(l) + 2CO₂(g)'], kind: 'acid + hydrogencarbonate → salt + water + carbon dioxide', T: 9, book: 0,
        steps: [[0, 'A small tube of dilute sulphuric acid hangs by a thread inside a bottle of sodium hydrogencarbonate solution.'], [1.5, 'The bottle is tilted: the acid mixes with the solution.'], [3, 'Carbon dioxide forms quickly and its pressure pushes the liquid out of the nozzle.'], [5.5, 'The spray, with CO₂, cuts off air from the fire, which goes out.']],
        draw(t) {
            const tilt = 70 * lu(t, 1.5, 3), fire = 1 - lu(t, 5, 7.5);
            let s = `<g transform="rotate(${num(tilt, 1)} 230 330)">${glassBeaker(170, 120, 120, 210, 0.55, 'rgba(220,235,250,.8)', { stroke: LK.glass })}<rect x="216" y="104" width="28" height="18" style="fill:#9CA3AF"/>`
                + line(222, 120, 236, 200, '#374151', 1) + kit.tube(236, 200, 60, 14, 0, { liquid: [LK.acid, tilt > 30 ? 6 : 40] }) + (t > 2.5 ? kit.bubbles(230, 320, 200, 90, t, 14, 5, 3) : '')
                + `<path d="M230,104 Q236,60 300,50" style="fill:none;stroke:#94A3B8" stroke-width="5"/></g>`;
            if (t > 3) { const R = rnd(3); for (let i = 0; i < 12; i++) { const u = ((t * 0.8) + R()) % 1; s += circle(lerp(380, 520, u), 300 + Math.sin(u * 3) * 20 - u * 40 + (R() - 0.5) * 20, 3, '#BFDBFE', '#60A5FA', 0.6); } }
            if (fire > 0.02) s += `<path d="M520,${360 - 60 * fire} q-25,40 -10,60 h40 q15,-20 -10,-60 q0,30 -10,30 q-5,-15 -10,-30 Z" style="fill:#F97316"/><path d="M520,${360 - 30 * fire} q-10,20 -4,30 h12 q6,-10 -8,-30 Z" style="fill:#FDE047"/>`;
            s += line(470, 362, 580, 362, '#78350F', 6) + tx(170, 380, t < 1.5 ? 'Ignition tube with dilute H₂SO₄ inside the bottle of NaHCO₃' : '', { size: 14, color: C.pencil });
            return s;
        } };
    // ---------------- Ch 3
    LAB_SC.heat_conduct = { fig: '3.1', title: 'Metals are good conductors of heat', eq: [], kind: 'physical property: heat flows along the metal', T: 9, book: 4,
        variants: { key: 'metal', list: [['al', 'aluminium wire'], ['cu', 'copper wire']] },
        steps: [[0, 'A metal wire is clamped at one end; a pin is stuck to the free end with wax.'], [0.6, 'The wire is heated near the clamp.'], [2, 'Heat travels along the wire to the free end (red shows hot).'], [5, 'The wax melts and the pin drops: the metal has conducted heat.']],
        draw(t, p) {
            const k = p.metal === 'cu' ? 1.6 : 1, x0 = 160, x1 = 470, fall = p.metal === 'cu' ? 3.6 : 5.2;
            let s = kit.stand(150, 370, 280) + kit.clamp(150, 170, 170) + kit.burner(250, 360, t > 0.6 ? 1 : 0, t);
            let g = ''; for (let i = 0; i < 31; i++) { const x = x0 + i * (x1 - x0) / 30, d = Math.abs(x - 250) / 300, T = clamp((t - 0.6) * k * 0.45 - d * 1.6, 0, 1); g += `<rect x="${num(x, 1)}" y="166" width="${num((x1 - x0) / 30 + 0.6, 1)}" height="7" style="fill:${mixC('#B8C0CA', '#DC2626', T)}"/>`; }
            s += g;
            const pinY = t < fall ? 174 : 174 + 186 * ease(lu(t, fall, fall + 0.6));
            s += `<g transform="translate(455 ${num(pinY, 1)})"><rect x="-2" y="0" width="4" height="26" style="fill:#374151"/>${circle(0, 0, 4, '#374151')}</g>` + (t < fall ? `<ellipse cx="455" cy="174" rx="7" ry="4" style="fill:#FEF3C7;stroke:#D97706"/>` : '');
            s += kit.lbl(330, 166, 330, 120, p.metal === 'cu' ? 'Copper wire' : 'Aluminium wire') + kit.lbl(462, 176, 500, 240, 'Wax and pin') + kit.lbl(150, 170, 80, 140, 'Clamp', 'end') + tx(470, 220, t >= fall ? 'the pin fell' : '', { size: 16, weight: 700, color: C.plus });
            return s;
        } };
    LAB_SC.circuit = { fig: '3.2', title: 'Metals are good conductors of electricity', eq: [], kind: 'physical property: metals (and graphite) conduct; most non-metals do not', T: 5, book: 3,
        variants: { key: 'sample', list: [['iron', 'iron'], ['copper', 'copper'], ['aluminium', 'aluminium'], ['sulphur', 'sulphur'], ['graphite', 'graphite'], ['wood', 'wood']] },
        steps: [[0, 'The sample is placed between clips A and B.'], [1, 'The switch is closed.'], [1.6, 'If the bulb glows the sample conducts electricity.']],
        draw(t, p) {
            const smp = p.sample || 'iron', cond = ['iron', 'copper', 'aluminium', 'graphite'].includes(smp), on = t >= 1;
            let s = `<rect x="140" y="60" width="160" height="80" rx="8" style="fill:#F28B6E;stroke:#7A2E1A"/>${tx(220, 106, 'Battery', { size: 18, anchor: 'middle', weight: 700 })}`;
            s += kit.wire([[300, 100], [440, 100], [440, 150]]) + kit.bulb(440, 168, cond && on) + kit.wire([[440, 186], [440, 300], [400, 300]]) + kit.wire([[140, 100], [100, 100], [100, 300], [250, 300]]);
            s += `${circle(400, 300, 6, '#1F2937')}${on ? line(380, 300, 400, 300, '#1F2937', 2.4) : line(380, 300, 396, 286, '#1F2937', 2.4)}${tx(392, 330, 'Switch', { size: 14, anchor: 'middle' })}`;
            const sc = { iron: '#6B7280', copper: '#B45309', aluminium: '#CBD5E1', sulphur: '#FDE047', graphite: '#1F2937', wood: '#A16207' }[smp];
            s += `<rect x="250" y="294" width="130" height="12" rx="3" style="fill:${sc};stroke:#374151"/>${tx(250, 288, 'A', { size: 15, weight: 700 })}${tx(372, 288, 'B', { size: 15, weight: 700 })}${tx(315, 330, smp, { size: 16, anchor: 'middle', weight: 700 })}`;
            if (cond && on) { const pts = [[300, 100], [440, 100], [440, 300], [100, 300], [100, 100], [140, 100]]; for (let i = 0; i < 8; i++) { const u = (t * 0.2 + i / 8) % 1, seg = u * 5, k = Math.floor(seg), f = seg - k, a = pts[k], b = pts[k + 1]; s += circle(lerp(a[0], b[0], f), lerp(a[1], b[1], f), 4, '#2563EB'); } }
            s += tx(470, 170, on ? (cond ? 'glows' : 'no glow') : '', { size: 16, weight: 700, color: cond ? C.green : C.plus });
            return s;
        } };
    LAB_SC.steam = { fig: '3.3', title: 'Action of steam on a metal', eq: ['3Fe(s) + 4H₂O(g) → Fe₃O₄(s) + 4H₂(g)'], kind: 'metal + water (steam) → metal oxide + hydrogen', T: 9, book: 5,
        steps: [[0, 'Glass wool soaked in water and a metal sample (iron) are in a horizontal tube.'], [0.8, 'The tube is heated: the water turns to steam, which passes over the hot metal.'], [2.5, 'Hydrogen gas forms and bubbles into the inverted tube, pushing the water down.'], [6, 'The iron becomes black iron oxide (Fe₃O₄). Iron does not react with cold water, only with steam.']],
        draw(t) {
            const gas = 120 * lu(t, 2.5, 9);
            let s = kit.bench(30, 370, 560) + kit.stand(250, 362, 260) + kit.clamp(250, 150, 300);
            s += `<g transform="translate(160 150) rotate(90)">${kit.tube(0, 0, 140, 30, 0, {})}</g>`;
            s += `<ellipse cx="44" cy="150" rx="12" ry="11" style="fill:#E5E7EB;stroke:#6B7280"/>` + `<path d="M110,150 q6,-8 12,0 q6,8 12,0" style="fill:none;stroke:${mixC('#6B7280', '#111827', lu(t, 3, 8))};stroke-width:5"/>`;
            s += kit.burner(110, 365, t > 0.8 ? 1 : 0, t) + (t > 1 ? kit.wisps(80, 140, t, 4, '#E0F2FE', 0, 2) : '');
            s += `<rect x="160" y="142" width="22" height="16" style="fill:#C4813F"/><polyline points="182,150 300,150 430,330" style="fill:none;stroke:#94A3B8" stroke-width="5"/>`;
            s += glassBeaker(380, 300, 150, 60, 0.6, LK.water, { stroke: LK.glass }) + `<path d="M435,330 V120 A15,15 0 0 1 465,120 V330" style="fill:${LK.water};stroke:${LK.glass}" stroke-width="1.8"/><path d="M436.5,120 A13.5,13.5 0 0 1 463.5,120 V${num(110 + gas, 1)} H436.5 Z" style="fill:#FFFFFF"/>` + kit.stand(500, 362, 300) + kit.clamp(500, 160, 465);
            if (t > 2.5) s += kit.bubbles(450, 330, 112 + gas, 16, t, 6, 3, 2.6);
            s += kit.lbl(44, 140, 30, 90, 'Glass wool soaked in water') + kit.lbl(120, 156, 120, 200, 'Metal sample') + kit.lbl(440, 160, 370, 110, 'Hydrogen gas', 'end');
            return s;
        } };
    LAB_SC.displace = { fig: '3.4', title: 'Reaction of metals with salt solutions', eq: ['Fe(s) + CuSO₄(aq) → FeSO₄(aq) + Cu(s)', 'Cu(s) + FeSO₄(aq) → no reaction'], kind: 'displacement: a more reactive metal displaces a less reactive one from its salt', T: 8, book: 5,
        steps: [[0, 'Tube A: an iron nail in copper sulphate. Tube B: copper wire in iron sulphate.'], [1.5, 'In A the nail turns brown and the blue fades: iron displaces copper.'], [4, 'In B nothing happens: copper is less reactive than iron.']],
        draw(t) {
            const u = lu(t, 1, 7);
            let s = `<rect x="150" y="110" width="300" height="220" rx="6" style="fill:#FDE8C8;stroke:${LK.woodDk}" stroke-width="3"/>`;
            s += kit.tube(240, 70, 230, 46, 0, { cork: true, liquid: [mixC('#2B7BD8', '#B8DDB0', u), 120] }) + kit.tube(360, 70, 230, 46, 0, { cork: true, liquid: ['#F3F7D9', 120] });
            s += line(240, 70, 240, 170, '#374151', 1) + `<path d="M236,170 L240,260 L244,170 Z" style="fill:${mixC('#9CA3AF', '#A0522D', u)};stroke:#374151"/>` + line(360, 70, 360, 170, '#374151', 1) + `<path d="M358,170 q6,20 0,40 q-6,20 0,40" style="fill:none;stroke:#C2410C;stroke-width:3"/>`;
            s += tx(240, 320, 'A', { size: 18, anchor: 'middle', weight: 700 }) + tx(360, 320, 'B', { size: 18, anchor: 'middle', weight: 700 });
            s += kit.lbl(226, 240, 120, 250, 'Copper sulphate', 'end') + kit.lbl(238, 200, 120, 200, 'Iron nail', 'end') + kit.lbl(382, 240, 480, 250, 'Iron sulphate') + kit.lbl(362, 200, 480, 200, 'Copper wire');
            return s;
        } };
    const SALT_MP = [['NaCl', 1074, 1686], ['LiCl', 887, 1600], ['CaCl₂', 1045, 1900], ['CaO', 2850, 3120], ['MgCl₂', 981, 1685]];     // Table 3.4, K
    LAB_SC.salt_heat = { fig: '3.7', title: 'Heating a salt: ionic compounds melt only at high temperatures', eq: [], kind: 'strong attraction between ions → high melting points (Table 3.4)', T: 8, book: 4,
        variants: { key: 'salt', list: SALT_MP.map(([n]) => [n.replace('₂', '2'), n]) },
        steps: [[0, 'A little of the salt on a metal spatula is held in the flame.'], [1, 'The temperature of the sample rises.'], [3, 'It needs a very high temperature to melt: its ions attract each other strongly.']],
        draw(t, p) {
            const S = SALT_MP.find(([n]) => n.replace('₂', '2') === (p.salt || 'NaCl')) || SALT_MP[0], Tmax = 1500, T = 300 + (Tmax - 300) * (1 - Math.exp(-lu(t, 0.5, 8) * 2.4)), melted = T >= S[1];
            let s = kit.burner(200, 360, 1, t) + `<rect x="196" y="196" width="170" height="6" rx="3" style="fill:#9CA3AF;stroke:#4B5563"/>` + kit.hand(380, 206, -1);
            s += melted ? `<ellipse cx="200" cy="194" rx="16" ry="5" style="fill:#FDE68A;stroke:#B45309"/>` : [0, 1, 2, 3].map(i => `<rect x="${190 + (i % 2) * 10}" y="${182 + Math.floor(i / 2) * 7}" width="9" height="7" style="fill:#F9FAFB;stroke:#9CA3AF"/>`).join('');
            // a thermometer-style bar against the salt's melting point
            const gx = 440, gy = 60, gh = 280, Y = v => gy + gh - v / 3200 * gh;
            s += `<rect x="${gx}" y="${gy}" width="22" height="${gh}" rx="11" style="fill:#FFFFFF;stroke:#6B7280"/><rect x="${gx + 5}" y="${num(Y(T), 1)}" width="12" height="${num(gy + gh - Y(T), 1)}" style="fill:#DC2626"/>`;
            s += line(gx - 6, Y(S[1]), gx + 30, Y(S[1]), C.val, 2) + tx(gx + 34, Y(S[1]) + 5, `${S[0]} melts ${S[1]} K`, { size: 14, color: C.val, weight: 700 }) + tx(gx - 10, Y(T) + 5, `${Math.round(T)} K`, { size: 14, color: C.plus, anchor: 'end', weight: 700 });
            s += tx(gx + 34, Y(1500) - 10, 'flame ≈ 1500 K', { size: 12, color: C.pencil }) + tx(200, 120, melted ? 'molten' : t > 1 ? 'still solid' : '', { size: 16, anchor: 'middle', weight: 700, color: melted ? C.green : C.plus });
            return s;
        } };
    LAB_SC.salt_conduct = { fig: '3.8', title: 'Testing the conductivity of a salt solution', eq: ['NaCl(s) → Na⁺(aq) + Cl⁻(aq)   (dissolved)'], kind: 'ionic compounds conduct when molten or dissolved: the ions can move', T: 6, book: 4,
        variants: { key: 'state', list: [['solution', 'salt solution'], ['solid', 'solid salt'], ['water', 'distilled water']] },
        steps: [[0, 'Two graphite rods dip into the sample, wired to a battery, bulb and switch.'], [1, 'The switch is closed.'], [1.6, 'Salt solution: the bulb glows, ions move to the rods. Solid salt: no glow, the ions are fixed in the crystal. Distilled water: almost no ions.']],
        draw(t, p) {
            const st = p.state || 'solution', on = t >= 1, glow = on && st === 'solution';
            let s = glassBeaker(180, 180, 220, 170, st === 'solid' ? 0 : 0.6, 'rgba(180,215,245,.6)', { stroke: LK.glass });
            if (st === 'solid') { for (let i = 0; i < 28; i++) s += `<rect x="${190 + (i % 14) * 14}" y="${320 + Math.floor(i / 14) * 14}" width="12" height="12" style="fill:#F9FAFB;stroke:#CBD5E1"/>`; }
            s += `<rect x="236" y="150" width="10" height="180" style="fill:#4B5563"/><rect x="334" y="150" width="10" height="180" style="fill:#4B5563"/>`;
            s += kit.wire([[241, 150], [241, 80], [270, 80]]) + kit.battery(295, 80) + kit.wire([[320, 80], [350, 80]]) + kit.bulb(370, 80, glow) + kit.wire([[390, 80], [420, 80], [420, 130], [339, 130], [339, 150]]);
            s += tx(450, 134, on ? 'switch closed' : 'switch open', { size: 14, color: C.pencil });
            if (glow) { const R = rnd(6); for (let i = 0; i < 10; i++) { const y = 250 + R() * 80, ph = R(), na = i % 2 === 0, x = na ? lerp(300, 250, (t * 0.3 + ph) % 1) : lerp(280, 330, (t * 0.3 + ph) % 1); s += circle(x, y, 8, na ? '#E5E7EB' : '#A7F3D0', '#374151', 0.8) + tx(x, y + 3, na ? 'Na⁺' : 'Cl⁻', { size: 8, anchor: 'middle', weight: 700 }); } }
            s += kit.lbl(390, 240, 460, 230, st === 'solution' ? 'Salt solution' : st === 'solid' ? 'Solid salt' : 'Distilled water') + kit.lbl(246, 190, 150, 190, 'Graphite rod', 'end');
            return s;
        } };
    LAB_SC.thermit = { fig: '3.11', title: 'Thermit welding of railway tracks', eq: ['Fe₂O₃(s) + 2Al(s) → 2Fe(l) + Al₂O₃(s) + heat'], kind: 'displacement: aluminium (more reactive) takes the oxygen from iron oxide; so much heat that iron melts', T: 9, book: 5,
        steps: [[0, 'A mixture of iron(III) oxide and aluminium powder sits in a crucible above the gap between two rails.'], [1.2, 'It is ignited. The reaction gives out a huge amount of heat.'], [3, 'Molten iron runs down into the gap between the rails.'], [6, 'It cools and joins the rails: thermit welding.']],
        draw(t) {
            const glow = lu(t, 1.2, 2.5) * (1 - lu(t, 7, 9)), fill = lu(t, 3, 6), cool = lu(t, 6, 9);
            let s = `<rect x="40" y="300" width="230" height="30" style="fill:#6B7280;stroke:#374151"/><rect x="330" y="300" width="230" height="30" style="fill:#6B7280;stroke:#374151"/>` + line(20, 340, 580, 340, '#78350F', 10);
            s += `<rect x="270" y="${num(330 - 30 * fill, 1)}" width="60" height="${num(30 * fill, 1)}" style="fill:${mixC('#F97316', '#6B7280', cool)}"/>`;
            s += `<path d="M250,120 L350,120 L330,220 L270,220 Z" style="fill:#78716C;stroke:#292524" stroke-width="2"/><path d="M262,140 L338,140 L328,${num(210 - 50 * fill, 1)} L272,${num(210 - 50 * fill, 1)} Z" style="fill:${mixC('#7C2D12', '#FDBA74', glow)}"/>`;
            if (glow > 0.1) s += circle(300, 160, 70 * glow, 'rgba(253,186,116,.35)') + kit.wisps(300, 120, t, 8, '#FCD34D', 90, 5);
            if (fill > 0 && fill < 1) s += `<path d="M296,220 Q300,260 300,300" style="fill:none;stroke:#F97316;stroke-width:${num(8, 1)}"/>`;
            s += kit.lbl(340, 160, 420, 130, 'Fe₂O₃ + Al in a crucible') + kit.lbl(300, 320, 420, 380, 'gap between the rails');
            return s;
        } };
    LAB_SC.refining = { fig: '3.12', title: 'Electrolytic refining of copper', eq: ['At the anode: Cu(s) → Cu²⁺(aq) + 2e⁻', 'At the cathode: Cu²⁺(aq) + 2e⁻ → Cu(s)'], kind: 'electrolysis: pure copper moves from the impure anode to the cathode; impurities fall as anode mud', T: 10, book: 5,
        steps: [[0, 'Anode: a thick block of impure copper. Cathode: a thin strip of pure copper. Electrolyte: acidified copper sulphate.'], [1, 'Current flows: copper at the anode dissolves as Cu²⁺ ions.'], [2.5, 'Cu²⁺ ions move to the cathode and are deposited as pure copper.'], [5, 'The anode gets thinner, the cathode thicker; insoluble impurities collect below the anode as anode mud.']],
        draw(t) {
            const u = lu(t, 1, 10), aw = 34 - 16 * u, cw = 8 + 16 * u;
            let s = `<path d="M120,140 V340 Q120,360 140,360 H460 Q480,360 480,340 V140" style="fill:rgba(80,160,230,.45);stroke:#374151" stroke-width="5"/>`;
            s += `<rect x="${num(190 - cw / 2, 1)}" y="110" width="${num(cw, 1)}" height="200" style="fill:#D97706;stroke:#92400E"/><rect x="${num(400 - aw / 2, 1)}" y="110" width="${num(aw, 1)}" height="200" style="fill:#B45309;stroke:#78350F"/>`;
            s += kit.wire([[190, 110], [190, 60], [270, 60]]) + kit.wire([[400, 110], [400, 60], [330, 60]]) + kit.battery(300, 60, '−    +');
            s += tx(190, 100, 'Cathode (pure)', { size: 14, anchor: 'end' }) + tx(410, 100, 'Anode (impure)', { size: 14 });
            if (t > 1) { const R = rnd(3); for (let i = 0; i < 7; i++) { const ph = R(), y = 160 + i * 20, x = lerp(385, 205, (t * 0.18 + ph) % 1); s += circle(x, y, 9, '#93C5FD', '#1E3A8A', 0.8) + tx(x, y + 3, 'Cu²⁺', { size: 7, anchor: 'middle', weight: 700 }); } }
            s += `<path d="M350,355 Q400,${num(352 - 16 * u, 1)} 450,355 Z" style="fill:#7C2D12"/>` + kit.lbl(400, 350, 520, 330, 'Anode mud') + kit.lbl(150, 300, 160, 380, 'Acidified copper sulphate');
            return s;
        } };
    LAB_SC.rusting = { fig: '3.13', title: 'Conditions under which iron rusts', eq: ['iron + oxygen + water → hydrated iron(III) oxide (rust)'], kind: 'corrosion: iron needs both air and water to rust', T: 8, book: 8,
        steps: [[0, 'Tube A: nails in water, open to air. Tube B: nails in boiled water under oil (no air). Tube C: nails in dry air (calcium chloride).'], [2, 'A few days pass…'], [4, 'Only the nails in A rust: they have both air and water. B lacks air, C lacks water.']],
        draw(t) {
            const d = lu(t, 1.5, 7.5), days = Math.round(d * 7);
            let s = '';
            const tb = (x, lab, o) => {
                let g = kit.tube(x, 70, 260, 50, 0, { cork: true, liquid: o.liquid, inner: o.inner || '' }) + tx(x, 52, lab, { size: 20, anchor: 'middle', weight: 700 });
                g += `<path d="M${x - 8},150 L${x - 4},300 L${x},150 Z" style="fill:${o.rust ? mixC('#9CA3AF', '#9A3412', d) : '#9CA3AF'};stroke:#374151"/><path d="M${x + 4},150 L${x + 8},300 L${x + 12},150 Z" style="fill:${o.rust ? mixC('#9CA3AF', '#9A3412', d) : '#9CA3AF'};stroke:#374151"/>`;
                return g;
            };
            s += tb(150, 'A', { liquid: [LK.water, 100], rust: true }) + tb(300, 'B', { liquid: [LK.water, 130], inner: `<rect x="-23" y="${260 - 150}" width="46" height="18" style="fill:rgba(253,224,71,.8)"/>` }) + tb(450, 'C', { solid: ['#E5E7EB', 40] });
            const R = rnd(4); for (let i = 0; i < 16; i++) s += circle(436 + R() * 28, 312 - R() * 26, 5, '#E5E7EB', '#9CA3AF', 0.8);
            s += tx(196, 160, 'Air', { size: 15 }) + tx(346, 160, 'Air', { size: 15 }) + tx(496, 160, 'Dry air', { size: 15 }) + tx(346, 205, 'oil', { size: 14 });
            s += tx(300, 372, `day ${days}`, { size: 18, anchor: 'middle', weight: 700, color: C.val });
            return s;
        } };

    const LAB_KEYS = Object.keys(LAB_SC);
    function labFacts(p) {
        const S = LAB_SC[p.scene || 'mg_burn'], t = p.at != null ? p.at : (S.book != null ? S.book : S.T), step = S.steps.filter(([a]) => t >= a).pop();
        return { scene: p.scene || 'mg_burn', figure: S.fig, title: S.title, equation: S.eq, kind: S.kind, step: step ? step[1] : '' };
    }
    F.register('lab_experiment', {
        title: 'A school chemistry experiment, played in time: apparatus, what you see, the equation and the type of reaction',
        use_when: 'NCERT Class 10 Science Ch 1–3 activities: burning magnesium (Fig 1.1), zinc + acid (1.2, 2.1), quicklime + water (1.3), '
            + 'heating FeSO₄, lead nitrate, copper, copper sulphate (1.4, 1.5, 1.10, 2.9), electrolysis of water (1.6), AgCl in sunlight (1.7), '
            + 'iron in CuSO₄ (1.8, 3.4), BaCl₂ + Na₂SO₄ (1.9), CO₂ and lime water (2.2), conduction by acids and salts (2.3, 3.8), dry HCl '
            + 'and litmus (2.4), chlor-alkali (2.8), soda-acid extinguisher (2.10), heat and electrical conduction by metals (3.1, 3.2), '
            + 'steam on iron (3.3), heating a salt (3.7), thermit welding (3.11), refining copper (3.12), rusting (3.13). Play shows the '
            + 'experiment step by step; some scenes have chips (the liquid, the metal, the sample).',
        subjects: ['Chemistry'],
        params: {
            scene: { type: 'string', enum: LAB_KEYS, required: true, desc: 'which experiment' },
            at: { type: 'number', min: 0, desc: 'Play time, s; absent: the book\'s picture' },
            liquid: { type: 'string', enum: ['hcl', 'h2so4', 'glucose', 'alcohol'], desc: 'conduct: the solution tested' },
            litmus: { type: 'string', enum: ['dry', 'moist'], desc: 'hcl_dry: the litmus paper' },
            metal: { type: 'string', enum: ['al', 'cu'], desc: 'heat_conduct: the wire' },
            sample: { type: 'string', enum: ['iron', 'copper', 'aluminium', 'sulphur', 'graphite', 'wood'], desc: 'circuit: the sample between the clips' },
            salt: { type: 'string', enum: SALT_MP.map(([n]) => n.replace('₂', '2')), desc: 'salt_heat: the salt (Table 3.4)' },
            state: { type: 'string', enum: ['solution', 'solid', 'water'], desc: 'salt_conduct: what is tested' },
            compare: { type: 'boolean', desc: 'fe_cuso4: add the before / after comparison (Fig 1.8(b))' },
            chips: { type: 'boolean', desc: 'show the chips for the scene\'s choices' }
        },
        parts: 'apparatus, steps, equation',
        example: { scene: 'mg_burn' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? LAB_SC[p.scene || 'mg_burn'].T : 0), label: 't' },
        tappable: p => !!(p.chips && LAB_SC[p.scene || 'mg_burn'].variants),
        act(p, a) { const [k, v] = a.split(':'); const V2 = LAB_SC[p.scene || 'mg_burn'].variants; return V2 && k === V2.key ? Object.assign({}, p, { [k]: v }) : null; },
        compute: labFacts,
        readout(p) {
            if (p.at == null) return [];
            const f = labFacts(p), S = LAB_SC[f.scene], done = p.at >= S.T * 0.6;
            return [['now', f.step], ['type of reaction', f.kind]].concat(done && f.equation.length ? [['equation', f.equation.join(';  ')]] : []);
        },
        render(p, id, label) {
            const key = p.scene || 'mg_burn', S = LAB_SC[key], live = p.at != null, t = live ? p.at : (S.book != null ? S.book : S.T);
            const W = 600, top = p.chips && S.variants ? 44 : 0;
            let body = S.draw(t, p, id);
            if (!live) return svgWrap(id, W, 400, body, label || S.title);
            const f = labFacts(p), lines = wrap(f.step, 62), done = t >= S.T * 0.6, eqs = done ? S.eq.slice(0, 3) : [], kinds = wrap(S.kind, 78);
            const H = Math.max(400 + top + 150, 400 + top + 24 + lines.length * 22 + eqs.length * 22 + kinds.length * 18 + 20);
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` + `<g transform="translate(0 ${top})">${body}</g>`;
            if (top) s += chipRow(10, 8, S.variants.list.map(([k, n]) => [`${S.variants.key}:${k}`, n, (p[S.variants.key] || S.variants.list[0][0]) === k]));
            let y = 400 + top + 24;
            lines.forEach(ln => { s += tx(16, y, ln, { size: 17, weight: 700 }); y += 22; });
            eqs.forEach(e => { s += tx(16, y + 6, e, { size: 16, color: C.val, weight: 700 }); y += 22; });
            kinds.forEach((k, i) => { s += tx(16, y + 10 + i * 18, k, { size: 14, color: C.pencil }); });
            return svgWrap(id, W, H, s, label || S.title);
        }
    });

    /* ---------------------------------------------------------------- tool: ph_scale (Figs 2.6, 2.7) */
    const PH_UNI = ['#E11D48', '#F43F5E', '#F97316', '#FB923C', '#FBBF24', '#FACC15', '#A3E635', '#4ADE80', '#22C55E', '#14B8A6', '#0EA5E9', '#3B82F6', '#4F46E5', '#4338CA', '#312E81'];
    const PH_BOOK = [['Gastric juice', 1.2], ['Lemon juice', 2.2], ['Pure water', 7], ['Blood', 7.4], ['Milk of magnesia', 10], ['NaOH solution', 14]];
    F.register('ph_scale', {
        title: 'The pH scale: [H⁺] and [OH⁻], and the universal-indicator colours of everyday substances',
        use_when: 'NCERT Class 10 Ch 2, Figs 2.6 and 2.7: pH 0–14; lower pH means more H⁺ (acidic), 7 is neutral, higher pH more OH⁻ '
            + '(basic); each step of 1 is a tenfold change in [H⁺]. Universal indicator colours with gastric juice (≈1.2), lemon juice '
            + '(≈2.2), pure water and blood (7, 7.4), milk of magnesia (10), NaOH (≈14). Slide the pH or tap a substance.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['ions', 'indicator'], desc: 'Fig 2.6 (ions, default) or Fig 2.7 (indicator)' },
            pH: { type: 'number', min: 0, max: 14, desc: 'a pH to mark (a slider)' }
        },
        parts: 'scale, marker, h_ion, oh_ion, examples',
        example: { view: 'ions' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return p.pH != null ? [{ param: 'pH', label: 'pH', min: 0, max: 14, step: 0.1 }] : []; },
        tappable: p => p.pH != null,
        act(p, a) { const [k, v] = a.split(':'); return k === 'ph' ? Object.assign({}, p, { pH: +v }) : null; },
        compute(p) { const pH = p.pH != null ? p.pH : 7; return { pH, H_mol_per_L: +Math.pow(10, -pH).toPrecision(2), OH_mol_per_L: +Math.pow(10, pH - 14).toPrecision(2), nature: pH < 7 ? 'acidic' : pH > 7 ? 'basic' : 'neutral', vs_water: +Math.pow(10, 7 - pH).toPrecision(3) }; },
        readout(p) {
            if (p.pH == null) return [];
            const f = this.compute(p), sci = v => { const e = Math.floor(Math.log10(v) + 1e-9), m = v / Math.pow(10, e); return `${num(m, 1)} × 10${sup(String(e))}`; };
            return [['[H⁺]', `${sci(f.H_mol_per_L)} mol L⁻¹`], ['[OH⁻]', `${sci(f.OH_mol_per_L)} mol L⁻¹`], ['compared with pure water', f.pH < 7 ? `${num(f.vs_water, 3)} times more H⁺` : f.pH > 7 ? `${num(1 / f.vs_water, 3)} times less H⁺` : 'the same'], ['so', f.nature, 'note']];
        },
        render(p, id, label) {
            const view = p.view || 'ions', live = p.pH != null, W = 620, x0 = 30, w = 560, X = v => x0 + v / 14 * w;
            let s = '';
            if (view === 'ions') {
                const y = 60;
                s += `<defs><linearGradient id="${id}-hg" x1="0" x2="1"><stop offset="0" stop-color="#1D6FB8"/><stop offset="1" stop-color="#E0F2FE"/></linearGradient></defs>`;
                s += `<g data-figpart="${id}:scale"><path d="M${x0},${y} H${x0 + w} V${y + 50} H${x0} Z" style="fill:#F8FAFC;stroke:#334155"/><path d="M${x0},${y} H${x0 + w} V${y + 6} Z" style="fill:#334155"/><path d="M${x0},${y + 4} L${x0 + w},${y + 44} L${x0},${y + 50} Z" style="fill:url(#${id}-hg)"/></g>`;
                s += line(X(7), y - 20, X(7), y + 70, BK.ink, 1.2) + tx(X(7), y - 26, 'Neutral 7', { size: 15, anchor: 'middle' }) + tx(x0, y - 8, '0', { size: 14 }) + tx(x0 + w, y - 8, '14', { size: 14, anchor: 'end' });
                s += tx(X(3.5), y - 8, '← acidic nature increasing', { size: 14, anchor: 'middle' }) + tx(X(10.5), y - 8, 'basic nature increasing →', { size: 14, anchor: 'middle' });
                s += tx(X(1), y + 36, 'H⁺', { size: 16, weight: 700, color: '#FFFFFF' }) + tx(X(12.5), y + 36, 'OH⁻', { size: 15, weight: 700 }) + tx(X(3.5), y + 76, '← increase in H⁺ concentration', { size: 14, anchor: 'middle' }) + tx(X(10.5), y + 76, 'decrease in H⁺ concentration →', { size: 14, anchor: 'middle' });
                if (!live) return svgWrap(id, W, 160, s, label || 'Variation of pH with the change in concentration of H⁺ and OH⁻');
                const f = this.compute(p), nH = Math.round(clamp(10 * Math.pow(10, (7 - p.pH) / 7), 1, 100)), nOH = Math.round(clamp(10 * Math.pow(10, (p.pH - 7) / 7), 1, 100));
                s += `<g data-figpart="${id}:marker">${line(X(p.pH), y - 4, X(p.pH), y + 56, C.plus, 3)}${tx(X(p.pH), y + 100, `pH ${num(p.pH, 1)}: ${f.nature}`, { size: 18, anchor: 'middle', weight: 700, color: C.plus })}</g>`;
                // two boxes of ions on a log-like scale (counts grow tenfold over 7 units)
                const R = rnd(11); let a = '', b = '';
                for (let i = 0; i < nH; i++) a += circle(40 + R() * 250, 190 + R() * 150, 5, '#F87171', '#7F1D1D', 0.6);
                for (let i = 0; i < nOH; i++) b += circle(330 + R() * 250, 190 + R() * 150, 5, '#60A5FA', '#1E3A8A', 0.6);
                s += `<rect x="30" y="180" width="270" height="170" rx="8" style="fill:#FFFFFF;stroke:#CBD5E1"/><rect x="320" y="180" width="270" height="170" rx="8" style="fill:#FFFFFF;stroke:#CBD5E1"/><g data-figpart="${id}:h_ion">${a}</g><g data-figpart="${id}:oh_ion">${b}</g>`;
                s += tx(40, 372, 'H⁺ (red)', { size: 15, color: '#B91C1C', weight: 700 }) + tx(330, 372, 'OH⁻ (blue)', { size: 15, color: '#1D4ED8', weight: 700 }) + tx(30, 400, 'Drawn on a squeezed scale: each pH step really is ten times more or less H⁺.', { size: 13, color: C.pencil });
                return svgWrap(id, W, 420, s, label || 'pH and the H⁺ and OH⁻ ions');
            }
            // Fig 2.7: universal indicator strip with the book's substances
            const y = 40, cw = w / 15;
            for (let k = 0; k <= 14; k++) s += `<rect x="${num(x0 + k * cw, 1)}" y="${y}" width="${num(cw + 0.5, 1)}" height="36" style="fill:${PH_UNI[k]}"/>` + tx(x0 + k * cw + cw / 2, y - 8, String(k), { size: 14, anchor: 'middle' });
            const Xs = v => x0 + v * cw + cw / 2;
            PH_BOOK.forEach(([n, v], i) => { const yy = y + 60 + (i % 2) * 34; s += `<g data-figpart="${id}:examples"${live ? ` data-act="ph:${v}" tabindex="0" role="button" aria-label="${n}" style="cursor:pointer"` : ''}>${arrowTo(Xs(v), yy - 6, Xs(v), y + 40, BK.ink, 1.2, 7)}${tx(Xs(v), yy + 10, n, { size: 13, anchor: 'middle' })}${tx(Xs(v), yy + 26, `(${v})`, { size: 13, anchor: 'middle' })}</g>`; });
            if (!live) return svgWrap(id, W, 190, s, label || 'pH of some common substances shown on a pH paper');
            const f = this.compute(p);
            s += `<g data-figpart="${id}:marker">${line(Xs(p.pH), y - 4, Xs(p.pH), y + 40, '#111827', 3)}</g>`;
            s += `<rect x="30" y="200" width="70" height="90" rx="6" style="fill:${PH_UNI[Math.round(clamp(p.pH, 0, 14))]};stroke:#334155"/>` + tx(115, 230, `pH ${num(p.pH, 1)}: ${f.nature}`, { size: 20, weight: 700, color: f.nature === 'acidic' ? C.plus : f.nature === 'basic' ? C.minusC : C.green }) + tx(115, 258, 'universal indicator colour (a rough guide)', { size: 14, color: C.pencil }) + tx(115, 284, 'Tap a substance above.', { size: 14, color: C.pencil });
            return svgWrap(id, W, 310, s, label || 'pH of some common substances');
        }
    });

    /* ---------------------------------------------------------------- tool: metallurgy (Figs 3.9, 3.10) */
    const MET_SERIES = [['K', 'electrolysis'], ['Na', 'electrolysis'], ['Ca', 'electrolysis'], ['Mg', 'electrolysis'], ['Al', 'electrolysis'], ['Zn', 'carbon'], ['Fe', 'carbon'], ['Pb', 'carbon'], ['Cu', 'carbon'], ['Ag', 'native'], ['Au', 'native']];
    const MET_HOW = { electrolysis: 'very reactive: extracted by electrolysis of the molten chloride or oxide (carbon cannot take the oxygen away)', carbon: 'middle of the series: the sulphide or carbonate is turned into the oxide (roasting or calcination), then reduced with carbon', native: 'least reactive: found free in nature (native state); copper and silver also occur as sulphides and oxides' };
    const MET_PATH = { high: ['ore', 'conc', 'high', 'electro', 'pure'], medium_carbonate: ['ore', 'conc', 'medium', 'carbonate', 'calcination', 'oxide', 'reduction', 'purify'], medium_sulphide: ['ore', 'conc', 'medium', 'sulphide', 'roasting', 'oxide', 'reduction', 'purify'], low: ['ore', 'conc', 'low', 'lsulphide', 'lroasting', 'lmetal', 'refining'] };
    F.register('metallurgy', {
        title: 'Extracting metals: the activity series decides the method',
        use_when: 'NCERT Class 10 Ch 3, Figs 3.9 and 3.10: K, Na, Ca, Mg, Al by electrolysis; Zn, Fe, Pb, Cu by reducing the oxide with carbon '
            + '(after roasting a sulphide or calcining a carbonate); Ag, Au found native. The flow chart from ore to pure metal; tap a '
            + 'metal or a reactivity group to light its path.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['series', 'flow'], desc: 'Fig 3.9 (default) or Fig 3.10' },
            metal: { type: 'string', enum: MET_SERIES.map(m => m[0]), desc: 'series: a metal to explain (a tap)' },
            path: { type: 'string', enum: Object.keys(MET_PATH), desc: 'flow: the route to light (a tap)' }
        },
        parts: 'metal-<sym>, group-electrolysis, group-carbon, group-native, step-<name>',
        example: { view: 'series' },
        validate(p) { return checkParams(this.params, p); },
        tappable: () => true,
        act(p, a) { const [k, v] = a.split(':'); if (k === 'metal') return Object.assign({}, p, { metal: p.metal === v ? undefined : v }); if (k === 'path') return Object.assign({}, p, { path: p.path === v ? undefined : v }); return null; },
        compute(p) { if ((p.view || 'series') === 'series') { const m = MET_SERIES.find(x => x[0] === (p.metal || 'Fe')); return { metal: m[0], position: MET_SERIES.indexOf(m) + 1, method: m[1], why: MET_HOW[m[1]] }; } return { path: p.path || null, steps: p.path ? MET_PATH[p.path] : [] }; },
        readout(p) {
            if ((p.view || 'series') === 'series') { if (!p.metal) return [['tap a metal', 'see how it is extracted']]; const f = this.compute(p); return [[`${f.metal}: number ${f.position} in the series`, f.method === 'electrolysis' ? 'electrolysis' : f.method === 'carbon' ? 'reduction using carbon' : 'found in native state'], ['why', f.why, 'note']]; }
            return p.path ? [['route', { high: 'metals of high reactivity', medium_carbonate: 'medium reactivity, carbonate ore', medium_sulphide: 'medium reactivity, sulphide ore', low: 'metals of low reactivity' }[p.path]]] : [['tap a branch', 'light its route from ore to metal']];
        },
        render(p, id, label) {
            if ((p.view || 'series') === 'series') {
                const W = 520, H = 470, sel = p.metal, grp = sel ? MET_SERIES.find(m => m[0] === sel)[1] : null;
                let s = '';
                MET_SERIES.forEach(([m, g], i) => { const y = 40 + i * 36 + (g === 'carbon' ? 18 : g === 'native' ? 36 : 0), on = sel === m;
                    s += `<g data-figpart="${id}:metal-${m}" data-act="metal:${m}" tabindex="0" role="button" aria-label="${m}" style="cursor:pointer">${on ? `<rect x="40" y="${y - 22}" width="60" height="30" rx="8" style="fill:rgba(255,190,40,.35);stroke:${C.val}"/>` : ''}${tx(70, y, m, { size: 22, anchor: 'middle', weight: 700, color: '#BE185D' })}</g>`; });
                [['electrolysis', 0, 4, 'Electrolysis'], ['carbon', 5, 8, 'Reduction using carbon'], ['native', 9, 10, 'Found in native state']].forEach(([g, a, b, t2], k) => {
                    const ya = 40 + a * 36 + k * 18 - 22, yb = 40 + b * 36 + k * 18 + 6, on = grp === g;
                    s += `<g data-figpart="${id}:group-${g}">${line(120, ya, 120, yb, on ? C.val : '#0EA5E9', on ? 5 : 3)}${tx(140, (ya + yb) / 2 + 6, t2, { size: 20, color: on ? C.val : '#BE185D', weight: on ? 700 : null })}</g>`; });
                s += arrowTo(470, 60, 470, 420, BK.ink, 1.6) + `<text transform="translate(494 240) rotate(90)" font-size="15" text-anchor="middle" style="fill:${BK.ink}">reactivity decreases</text>`;
                return svgWrap(id, W, H, s, label || 'Activity series and related metallurgy');
            }
            // Fig 3.10 flow chart
            const N = { ore: [300, 30, 'Ore'], conc: [300, 80, 'Concentration of ore'], high: [100, 150, 'Metals of high reactivity'], medium: [300, 150, 'Metals of medium reactivity'], low: [500, 150, 'Metals of low reactivity'],
                electro: [100, 230, 'Electrolysis of molten ore'], pure: [100, 300, 'Pure metal'], carbonate: [230, 230, 'Carbonate ore'], sulphide: [370, 230, 'Sulphide ore'], calcination: [230, 300, 'Calcination'], roasting: [370, 300, 'Roasting'],
                oxide: [300, 370, 'Oxide of metal'], reduction: [300, 430, 'Reduction to metal'], purify: [300, 490, 'Purification of metal'], lsulphide: [500, 230, 'Sulphide ores'], lroasting: [500, 300, 'Roasting'], lmetal: [500, 370, 'Metal'], refining: [500, 430, 'Refining'] };
            const E = [['ore', 'conc'], ['conc', 'high'], ['conc', 'medium'], ['conc', 'low'], ['high', 'electro'], ['electro', 'pure'], ['medium', 'carbonate'], ['medium', 'sulphide'], ['carbonate', 'calcination'], ['sulphide', 'roasting'], ['calcination', 'oxide'], ['roasting', 'oxide'], ['oxide', 'reduction'], ['reduction', 'purify'], ['low', 'lsulphide'], ['lsulphide', 'lroasting'], ['lroasting', 'lmetal'], ['lmetal', 'refining']];
            const lit = p.path ? MET_PATH[p.path] : [], on = k => lit.includes(k), W = 620, H = 530;
            let s = '';
            E.forEach(([a, b]) => { const A = N[a], B = N[b], hot = on(a) && on(b); s += arrowTo(A[0], A[1] + 10, B[0], B[1] - 18, hot ? C.val : '#DB2777', hot ? 3 : 1.4, 8); });
            Object.entries(N).forEach(([k, [x, y, t2]]) => {
                const act = { high: 'path:high', carbonate: 'path:medium_carbonate', sulphide: 'path:medium_sulphide', low: 'path:low' }[k];
                s += `<g data-figpart="${id}:step-${k}"${act ? ` data-act="${act}" tabindex="0" role="button" aria-label="${t2}" style="cursor:pointer"` : ''}>${on(k) ? `<rect x="${x - 82}" y="${y - 16}" width="164" height="24" rx="6" style="fill:rgba(255,190,40,.3)"/>` : ''}${tx(x, y + 2, t2, { size: 14, anchor: 'middle', weight: on(k) || k === 'ore' ? 700 : null, color: k === 'ore' ? '#DB2777' : BK.ink })}</g>`; });
            return svgWrap(id, W, H, s, label || 'Steps involved in the extraction of metals from ores');
        }
    });

    /* ---------------------------------------------------------------- tool: hazard_sign (Fig 2.5) */
    F.register('hazard_sign', {
        title: 'Warning sign for corrosive substances (concentrated acids and bases)',
        use_when: 'NCERT Class 10 Ch 2, Fig 2.5: the corrosive sign on containers of concentrated acids and alkalis: drops from a tube eat '
            + 'into a surface and into a hand. Mixing a concentrated acid with water gives out so much heat that the acid must always be '
            + 'added slowly to water, never water to acid. Tap the parts.',
        subjects: ['Chemistry'],
        params: { selected: { type: 'string', enum: ['surface', 'hand'], desc: 'a part to explain (a tap)' } },
        parts: 'sign, surface, hand',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        tappable: () => true,
        act(p, a) { const [k, v] = a.split(':'); return k === 'part' ? Object.assign({}, p, { selected: p.selected === v ? undefined : v }) : null; },
        compute(p) { return { meaning: 'corrosive', rule: 'add acid to water slowly, with stirring; never water to acid' }; },
        readout(p) { const r = [['means', 'corrosive: it destroys materials and burns skin'], ['dilute safely', 'add the acid to water slowly, stirring; never water to acid (the heat can splash it out)']]; if (p.selected) r.push([p.selected === 'hand' ? 'the hand' : 'the bar', p.selected === 'hand' ? 'drops falling on skin cause burns' : 'drops eat into the material they fall on', 'note']); return r; },
        render(p, id, label) {
            // the ISO 7010 W023 "Warning; Corrosive substance" sign (public domain, Wikimedia Commons), with tap spots
            const W = 360, k = W / 600, ih = 525 * k, H = ih + 44, sel = p.selected;
            const spot = (key, x, y, w, h, name) => `<g data-figpart="${id}:${key}" data-act="part:${key}" tabindex="0" role="button" aria-label="${name}" style="cursor:pointer"><rect x="${num(x * k, 1)}" y="${num(y * k, 1)}" width="${num(w * k, 1)}" height="${num(h * k, 1)}" rx="8" style="fill:transparent${sel === key ? `;stroke:${C.val};stroke-width:3` : ''}"/></g>`;
            let s = `<g data-figpart="${id}:sign"><image href="data/signs/iso7010_w023.svg" x="0" y="0" width="${W}" height="${num(ih, 1)}"/></g>`;
            s += spot('surface', 112, 395, 168, 72, 'surface') + spot('hand', 228, 336, 248, 128, 'hand');
            s += tx(W / 2, ih + 20, 'ISO 7010 W023: Warning, corrosive substance', { size: 12, anchor: 'middle', color: C.pencil }) + tx(W / 2, ih + 36, 'Public domain, via Wikimedia Commons', { size: 11, anchor: 'middle', color: C.pencil });
            return svgWrap(id, W, H, s, label || 'Warning sign displayed on containers containing concentrated acids and bases');
        }
    });

    /* ==========================================================================
       Class 12 Chemistry (NCERT Part I and II)
         henry_law      gas over a liquid under a piston: dissolved gas ∝ pressure (Fig 1.1); HCl in cyclohexane (Fig 1.2)
         raoult         vapour pressure of solutions: ideal binary (1.3), solute at the surface (1.4), solvent line (1.5),
                        deviations (1.6), boiling-point elevation (1.7) and freezing-point depression (1.8)
         osmosis        thistle funnel (1.9), pistons with a semipermeable membrane (1.10), reverse osmosis (1.11)
         electro_device SHE (2.3), conductivity cells (2.4), bridge (2.5), dry, mercury, lead, Ni–Cd and fuel cells
                        (2.8–2.12), corrosion of iron (2.13); Figs 2.1, 2.2 use daniell_cell
         molar_conductivity  Λm against √c: KCl (strong) and acetic acid (weak) (2.6), Kohlrausch's line (2.7)
         kinetics       rates from curves (3.1, 3.2), zero and first order plots (3.3–3.5), HI intermediate (3.6), energy
                        profile and catalyst (3.7, 3.11), energy distributions (3.8, 3.9), Arrhenius plot (3.10),
                        orientation (3.12)
         haloalkane     boiling points (6.1), SN2 (6.2), steric hindrance (6.3)
         chirality      chiral and achiral objects (6.4), propan-2-ol and butan-2-ol mirror images (6.5, 6.6), model (6.7)
         carbonyl       bond parameters of methanol, phenol, methoxymethane (7.1), the carbonyl π bond (8.1),
                        nucleophilic addition (8.2)
       ========================================================================== */
    const GX = (x0, y0, w, h, o) => {     // a plain graph frame: axes, labels; returns {s, X, Y}
        const X = v => x0 + (v - o.x0) / (o.x1 - o.x0) * w, Y = v => y0 + h - (v - o.y0) / (o.y1 - o.y0) * h;
        let s = `<rect x="${x0}" y="${y0}" width="${w}" height="${h}" style="fill:${o.paper || '#FFFBEA'}"/>` + line(x0, y0 + h, x0 + w + 6, y0 + h, BK.ink, 1.6) + line(x0, y0 + h, x0, y0 - 6, BK.ink, 1.6);
        if (o.xl) s += tx(x0 + w / 2, y0 + h + 40, o.xl, { size: 16, anchor: 'middle' });
        if (o.yl) s += `<text transform="translate(${x0 - 46} ${y0 + h / 2}) rotate(-90)" font-size="16" text-anchor="middle" style="fill:${BK.ink}">${esc(o.yl)}</text>`;
        (o.xt || []).forEach(v => { s += line(X(v), y0 + h, X(v), y0 + h + 5, BK.ink, 1) + tx(X(v), y0 + h + 20, String(v), { size: 13, anchor: 'middle' }); });
        (o.yt || []).forEach(v => { s += line(x0 - 5, Y(v), x0, Y(v), BK.ink, 1) + tx(x0 - 8, Y(v) + 4, String(v), { size: 13, anchor: 'end' }); });
        return { s, X, Y };
    };
    const poly = (pts, col, w = 2.4, dash) => `<polyline points="${pts.map(q => q.map(v => num(v, 1)).join(',')).join(' ')}" style="fill:none;stroke:${col}" stroke-width="${w}"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`;

    /* ---------------------------------------------------------------- tool: henry_law (Figs 1.1, 1.2) */
    // Fig 1.2: HCl in cyclohexane at 293 K, p = K_H x with K_H read from the book's line (≈ 41.6 kTorr: 0.024 → 1000 torr)
    const HCL_KH = 41600, HCL_PTS = [0.0025, 0.0050, 0.0075, 0.0100, 0.0125, 0.0150, 0.0175, 0.0210];
    F.register('henry_law', {
        title: "Henry's law: the solubility of a gas is proportional to its pressure",
        use_when: "NCERT Class 12 §1.3, Figs 1.1 and 1.2: push the piston and the gas above the liquid is squeezed, more molecules hit the "
            + "surface, and more dissolve until a new equilibrium: x (mole fraction dissolved) = p / K_H. Fig 1.2 plots HCl in cyclohexane "
            + "at 293 K, a straight line whose slope is K_H. Table 1.2 constants (N₂ 76.48 kbar at 293 K) for comparison.",
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['pistons', 'graph'], desc: 'Fig 1.1 (default) or Fig 1.2' },
            weights: { type: 'number', min: 1, max: 4, desc: 'pistons: weights on the piston (1 = W₁ as in (a); a slider)' },
            x: { type: 'number', min: 0, max: 0.024, desc: 'graph: a mole fraction of HCl to mark (a slider)' }
        },
        parts: 'piston, gas, dissolved, line, point',
        example: { view: 'pistons' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return (p.view || 'pistons') === 'pistons' ? (p.weights != null ? [{ param: 'weights', label: 'weights on the piston', min: 1, max: 4, step: 1 }] : []) : (p.x != null ? [{ param: 'x', label: 'mole fraction of HCl', min: 0, max: 0.024, step: 0.0005, digits: 4 }] : []); },
        compute(p) {
            if ((p.view || 'pistons') === 'graph') { const x = p.x != null ? p.x : 0.01; return { x_HCl: x, p_torr: Math.round(HCL_KH * x), K_H_torr: HCL_KH }; }
            const w = p.weights || 1; return { weights: w, pressure_ratio: w, dissolved_ratio: w };
        },
        readout(p) {
            if ((p.view || 'pistons') === 'graph') { if (p.x == null) return []; const f = this.compute(p); return [['p = K_H x', `${fmtInt(HCL_KH)} torr × ${num(f.x_HCl, 4)} = ${fmtInt(f.p_torr)} torr`], ['slope of the line', 'K_H: the larger K_H, the less soluble the gas', 'note']]; }
            if (p.weights == null) return [];
            const w = p.weights; return [['pressure on the gas', `${w} × that in (a)`], ['gas dissolved', `${w} × as much (x = p / K_H)`, 'good']];
        },
        render(p, id, label) {
            if ((p.view || 'pistons') === 'graph') {
                const W = 520, H = 380, G = GX(90, 30, 380, 270, { x0: 0, x1: 0.025, y0: 0, y1: 1050, xl: 'Mole fraction of HCl in its solution in cyclohexane', yl: 'Partial pressure of HCl / torr', xt: [0, 0.010, 0.020], yt: [500, 1000] });
                let s = G.s + `<g data-figpart="${id}:line">${poly([[G.X(0), G.Y(0)], [G.X(0.0245), G.Y(HCL_KH * 0.0245)]], '#2E8B57')}</g>`;
                HCL_PTS.forEach(x => { s += circle(G.X(x), G.Y(HCL_KH * x), 5, '#3B82F6', '#1E3A8A', 1); });
                if (p.x != null) { const y = HCL_KH * p.x; s += `<g data-figpart="${id}:point">${line(G.X(p.x), G.Y(0), G.X(p.x), G.Y(y), C.val, 1.2, '4 4')}${line(G.X(0), G.Y(y), G.X(p.x), G.Y(y), C.val, 1.2, '4 4')}${circle(G.X(p.x), G.Y(y), 7, C.val)}${tx(G.X(p.x) + 10, G.Y(y) - 10, `${fmtInt(y)} torr`, { size: 15, color: C.val, weight: 700 })}</g>`; }
                s += tx(110, 60, `slope = K_H ≈ ${fmtInt(HCL_KH)} torr`, { size: 15, color: '#2E8B57', weight: 700 });
                return svgWrap(id, W, H, s, label || 'Solubility of HCl gas in cyclohexane at 293 K');
            }
            const box = (ox, w, live) => {
                const top = 60 + (live ? 0 : 0), lvl = 200, gasTop = 70 + (4 - w) * 0, sq = 1 / w, py = lvl - 110 * Math.max(0.35, sq);
                let s = `<path d="M${ox},50 V300 Q${ox},320 ${ox + 20},320 H${ox + 160} Q${ox + 180},320 ${ox + 180},300 V50" style="fill:none;stroke:#4E5A6A" stroke-width="2.4"/>`;
                s += `<rect x="${ox + 2}" y="${lvl}" width="176" height="118" style="fill:rgba(120,185,235,.5)"/><rect x="${ox + 2}" y="${num(py, 1)}" width="176" height="${num(lvl - py, 1)}" style="fill:rgba(255,255,255,.4)"/>`;
                s += `<g data-figpart="${id}:piston"><rect x="${ox + 2}" y="${num(py - 12, 1)}" width="176" height="12" style="fill:#9CA3AF;stroke:#4B5563"/>${Array.from({ length: w }, (_, i) => `<rect x="${ox + 90 - w * 22 + i * 44}" y="${num(py - 40, 1)}" width="40" height="28" style="fill:#FFFFFF;stroke:#374151"/>${tx(ox + 110 - w * 22 + i * 44, py - 20, `W${'₁₂₃₄'[i]}`, { size: 13, anchor: 'middle' })}`).join('')}</g>`;
                const R = rnd(5 + w); let g = '', d = '';
                const nGas = 18, nDis = 8 * w;
                for (let i = 0; i < nGas; i++) g += circle(ox + 12 + R() * 156, py + 4 + R() * Math.max(6, lvl - py - 10), 2.6, '#374151');
                for (let i = 0; i < nDis; i++) d += circle(ox + 12 + R() * 156, lvl + 8 + R() * 104, 2.6, '#374151');
                return s + `<g data-figpart="${id}:gas">${g}</g><g data-figpart="${id}:dissolved">${d}</g>`;
            };
            if (p.weights == null) {
                const W = 460, H = 360;
                let s = box(20, 1) + box(250, 3) + tx(110, 345, '(a)', { size: 15, anchor: 'middle' }) + tx(340, 345, '(b)', { size: 15, anchor: 'middle' });
                return svgWrap(id, W, H, s, label || 'Effect of pressure on the solubility of a gas');
            }
            const W = 460, H = 420;
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` + box(30, p.weights);
            s += tx(240, 120, `pressure × ${p.weights}`, { size: 18, weight: 700, color: C.plus }) + tx(240, 150, `dissolved gas × ${p.weights}`, { size: 18, weight: 700, color: C.minusC });
            s += tx(20, 370, 'More weight squeezes the gas: more molecules hit the', { size: 15 }) + tx(20, 392, 'surface and more dissolve, x = p / K_H.', { size: 15 });
            return svgWrap(id, W, H, s, label || 'Pressure and the solubility of a gas');
        }
    });

    /* ---------------------------------------------------------------- tool: raoult (Figs 1.3–1.8) */
    // ideal binary: p1 = x1 p1°, p2 = x2 p2°; deviations drawn with a Margules term (positive A > 0, negative A < 0);
    // colligative: ΔTb = Kb m, ΔTf = Kf m (Table 1.3, water 0.52 and 1.86 K kg mol⁻¹)
    const RA = { p1: 200, p2: 415 };       // Example 1.5: chloroform 200, dichloromethane 415 mmHg (298 K)
    const raP = (x2, A) => { const x1 = 1 - x2; return [x1 * RA.p1 * Math.exp(A * x2 * x2), x2 * RA.p2 * Math.exp(A * x1 * x1)]; };
    const RA_SOLV = { water: [373.15, 0.52, 273.15, 1.86], benzene: [353.3, 2.53, 278.6, 5.12], cyclohexane: [353.74, 2.79, 279.55, 20.0] };
    F.register('raoult', {
        title: "Vapour pressure of solutions: Raoult's law, deviations, and the boiling and freezing points",
        use_when: "NCERT Class 12 §1.4–1.6, Figs 1.3–1.8: in an ideal solution each partial pressure is pᵢ = xᵢ pᵢ° and the total is "
            + "their sum (straight lines); a non-volatile solute takes up part of the surface, so fewer solvent molecules escape; "
            + "positive and negative deviations; the solution's lower vapour curve raises the boiling point (ΔTb = Kb m) and lowers the "
            + "freezing point (ΔTf = Kf m). Slide the mole fraction or the molality.",
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['ideal', 'surface', 'solvent', 'positive', 'negative', 'boiling', 'freezing'], desc: 'Fig 1.3 ideal (default), 1.4 surface, 1.5 solvent, 1.6 positive / negative, 1.7 boiling, 1.8 freezing' },
            x2: { type: 'number', min: 0, max: 1, desc: 'mole fraction of component 2 (ideal, positive, negative; a slider)' },
            x1: { type: 'number', min: 0, max: 1, desc: 'solvent view: mole fraction of the solvent (a slider); marks p = x₁p° on the line' },
            at: { type: 'number', min: 0, desc: 'surface: Play time, s (0–6): molecules escape from each surface' },
            molality: { type: 'number', min: 0, max: 3, desc: 'boiling, freezing: molality of the solute, mol kg⁻¹ (a slider)' },
            solvent: { type: 'string', enum: Object.keys(RA_SOLV), desc: 'boiling, freezing: the solvent (Table 1.3; default water)' }
        },
        parts: 'p1, p2, total, solution, solvent, solute, escaped, delta, marker (solvent view, x1 slider)',
        example: { view: 'ideal' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.view === 'surface' && p.at != null ? 6 : 0), label: 't' },
        controls(p) { const v = p.view || 'ideal'; return v === 'solvent' && p.x1 != null ? [{ param: 'x1', label: 'x₁ (solvent)', min: 0, max: 1, step: 0.01 }] : ['ideal', 'positive', 'negative'].includes(v) && p.x2 != null ? [{ param: 'x2', label: 'x₂', min: 0, max: 1, step: 0.01 }] : ['boiling', 'freezing'].includes(v) && p.molality != null ? [{ param: 'molality', label: 'molality', min: 0, max: 3, step: 0.1, unit: 'mol/kg' }] : []; },
        tappable: p => (['boiling', 'freezing'].includes(p.view) && p.molality != null) || (['positive', 'negative'].includes(p.view) && p.x2 != null),
        act(p, a) { const [k, v] = a.split(':'); return k === 'solv' && RA_SOLV[v] ? Object.assign({}, p, { solvent: v }) : k === 'dev' && (v === 'positive' || v === 'negative') ? Object.assign({}, p, { view: v }) : null; },
        compute(p) {
            const v = p.view || 'ideal';
            if (v === 'surface') return { solvent_surface_fraction_pure: 1, solvent_surface_fraction_solution: 0.5 };
            if (v === 'solvent') return p.x1 != null ? { x1: p.x1, p_over_p0: +p.x1.toFixed(2) } : {};
            if (['ideal', 'positive', 'negative'].includes(v)) { const x2 = p.x2 != null ? p.x2 : 0.5, A = v === 'positive' ? 0.9 : v === 'negative' ? -0.9 : 0, [a, b] = raP(x2, A), [ia, ib] = raP(x2, 0);
                return { x1: +(1 - x2).toFixed(2), x2, p1: +a.toFixed(1), p2: +b.toFixed(1), total: +(a + b).toFixed(1), ideal_total: +(ia + ib).toFixed(1), unit: 'mmHg' }; }
            if (v === 'boiling' || v === 'freezing') { const S = RA_SOLV[p.solvent || 'water'], m = p.molality != null ? p.molality : 1, d = (v === 'boiling' ? S[1] : S[3]) * m;
                return v === 'boiling' ? { solvent: p.solvent || 'water', Kb: S[1], molality: m, dTb: +d.toFixed(3), Tb: +(S[0] + d).toFixed(2) } : { solvent: p.solvent || 'water', Kf: S[3], molality: m, dTf: +d.toFixed(3), Tf: +(S[2] - d).toFixed(2) }; }
            return {};
        },
        readout(p) {
            const v = p.view || 'ideal', f = this.compute(p);
            if (v === 'solvent') return p.x1 == null ? [] : [['p₁ = x₁ p₁°', `${num(f.x1, 2)} × p₁° = ${num(f.p_over_p0, 2)} p₁°`]];
            if (['ideal', 'positive', 'negative'].includes(v)) { if (p.x2 == null) return []; return [['p₁ + p₂', `${num(f.p1, 1)} + ${num(f.p2, 1)} = ${num(f.total, 1)} mmHg`], ['Raoult (ideal) would give', `${num(f.ideal_total, 1)} mmHg`], ['so', v === 'ideal' ? 'ideal: A–B attractions like A–A and B–B' : v === 'positive' ? 'positive deviation: A–B attractions weaker, molecules escape more easily' : 'negative deviation: A–B attractions stronger, molecules held back', 'note']]; }
            if (v === 'boiling' && p.molality != null) return [['ΔTb = Kb m', `${f.Kb} × ${num(f.molality, 1)} = ${num(f.dTb, 2)} K`], ['boils at', `${num(f.Tb, 2)} K`]];
            if (v === 'freezing' && p.molality != null) return [['ΔTf = Kf m', `${f.Kf} × ${num(f.molality, 1)} = ${num(f.dTf, 2)} K`], ['freezes at', `${num(f.Tf, 2)} K`]];
            return [];
        },
        render(p, id, label) {
            const v = p.view || 'ideal', live = p.x2 != null || p.molality != null || p.x1 != null;
            if (v === 'surface') {
                const W = 460, H = 300, jar = (ox, solute) => {
                    let s = `<path d="M${ox},240 V110 Q${ox},40 ${ox + 90},40 Q${ox + 180},40 ${ox + 180},110 V240" style="fill:#F8FAFC;stroke:#374151" stroke-width="2"/><rect x="${ox}" y="150" width="180" height="90" style="fill:rgba(180,215,245,.6);stroke:#374151"/>` + line(ox - 10, 240, ox + 190, 240, '#374151', 3);
                    let sv = '', so = '';
                    for (let i = 0; i < 12; i++) { const c = circle(ox + 14 + i * 14, 150, 5.5, solute && i % 2 ? '#86EFAC' : '#4F46E5', '#1E1B4B', 0.8); if (solute && i % 2) so += c; else sv += c; }
                    s += `<g data-figpart="${id}:solvent">${sv}</g>` + (so ? `<g data-figpart="${id}:solute">${so}</g>` : '');
                    const R = rnd(ox), n = p.at != null ? Math.round((solute ? 4 : 8) * clamp(p.at / 5, 0, 1)) : solute ? 4 : 8; let es = ''; for (let i = 0; i < n; i++) es += circle(ox + 30 + R() * 120, 70 + R() * 60, 6, '#4F46E5', '#1E1B4B', 0.8); s += `<g data-figpart="${id}:escaped">${es}</g>`;
                    if (p.at != null) s += tx(ox + 90, 30, `${n} escaped`, { size: 15, anchor: 'middle', weight: 700, color: solute ? C.plus : C.green });
                    return s + tx(ox + 90, 200, solute ? '1 mol of solvent' : 'Pure Solvent', { size: 14, anchor: 'middle' }) + (solute ? tx(ox + 90, 218, '1 mol of solute', { size: 14, anchor: 'middle' }) : '');
                };
                let s = (p.at != null ? `<rect width="${W}" height="${H + 50}" style="fill:${EQ.pale}"/>` : '') + jar(20, false) + jar(260, true) + (p.at != null ? tx(20, 322, 'Half the solution\'s surface is solute, which does not evaporate:', { size: 14 }) + tx(20, 342, 'fewer solvent molecules escape, so the vapour pressure is lower.', { size: 14 }) : '') + circle(150, 276, 5, '#4F46E5') + tx(160, 281, 'Solvent', { size: 14 }) + circle(240, 276, 5, '#86EFAC') + tx(250, 281, 'Solute', { size: 14 });
                return svgWrap(id, W, p.at != null ? H + 50 : H, s, label || 'A non-volatile solute lowers the vapour pressure of the solvent');
            }
            if (['ideal', 'solvent', 'positive', 'negative'].includes(v)) {
                const A = v === 'positive' ? 0.9 : v === 'negative' ? -0.9 : 0, W = 540, H = live ? (A && p.x2 != null ? 500 : 470) : 400, solv = v === 'solvent';
                const G = GX(90, 30, 400, 280, { x0: 0, x1: 1, y0: 0, y1: solv ? 1 : 560, yl: 'Vapour pressure', xl: solv ? 'Mole fraction of solvent →' : 'Mole fraction x₂ →' });
                let s = G.s;
                if (solv) { s += `<g data-figpart="${id}:solvent">${poly([[G.X(0), G.Y(0)], [G.X(1), G.Y(1)]], '#2E8B57')}</g>` + tx(G.X(0.55), G.Y(0.9), 'Vapour pressure of pure solvent', { size: 15 }) + arrowTo(G.X(0.82), G.Y(0.9) + 6, G.X(0.98), G.Y(0.98), BK.ink, 1.2, 8) + tx(G.X(0), G.Y(0) + 20, '0', { size: 13 }) + tx(G.X(1), G.Y(0) + 20, '1', { size: 13 });
                    if (p.x1 != null) { const X = G.X(p.x1), Y = G.Y(p.x1); s += `<g data-figpart="${id}:marker">` + line(X, G.Y(0), X, Y, C.val, 1.4, '4 4') + line(G.X(0), Y, X, Y, C.val, 1.4, '4 4') + circle(X, Y, 5, '#2563EB') + `</g>` + tx(G.X(0) - 8, Y + 4, 'p₁', { size: 14, anchor: 'end' }); }
                    return svgWrap(id, W, H, s, label || 'Vapour pressure against the mole fraction of solvent'); }
                const pts = k => { const out = []; for (let x = 0; x <= 1.0001; x += 0.02) { const pp = raP(x, A); out.push([G.X(x), G.Y(k === 2 ? pp[0] + pp[1] : pp[k])]); } return out; };
                const ideal = k => { const out = []; for (let x = 0; x <= 1.0001; x += 0.5) { const pp = raP(x, 0); out.push([G.X(x), G.Y(k === 2 ? pp[0] + pp[1] : pp[k])]); } return out; };
                if (A) s += poly(ideal(0), '#2E8B57', 1.4, '6 5') + poly(ideal(1), '#2E8B57', 1.4, '6 5') + poly(ideal(2), '#2E8B57', 1.4, '6 5');
                s += `<g data-figpart="${id}:p1">${poly(pts(0), A ? '#4338CA' : '#2E8B57', 2.2, A ? null : '6 5')}</g><g data-figpart="${id}:p2">${poly(pts(1), A ? '#4338CA' : '#2E8B57', 2.2, A ? null : '6 5')}</g><g data-figpart="${id}:total">${poly(pts(2), A ? '#4338CA' : '#2E8B57', 2.6)}</g>`;
                s += tx(G.X(0) - 8, G.Y(RA.p1) + 4, 'p₁°', { size: 14, anchor: 'end' }) + tx(G.X(1) + 8, G.Y(RA.p2) + 4, 'p₂°', { size: 14 }) + tx(G.X(0.5), G.Y(raP(0.5, A)[0] + raP(0.5, A)[1]) - 10, A ? 'vapour pressure of solution' : 'p_total = p₁ + p₂', { size: 14, anchor: 'middle' });
                s += tx(G.X(0.2), G.Y(raP(0.2, A)[0]) + 18, 'p₁', { size: 14 }) + tx(G.X(0.8), G.Y(raP(0.8, A)[1]) + 18, 'p₂', { size: 14 });
                s += tx(G.X(0), G.Y(0) + 20, 'x₁ = 1, x₂ = 0', { size: 12 }) + tx(G.X(1), G.Y(0) + 20, 'x₁ = 0, x₂ = 1', { size: 12, anchor: 'end' });
                if (live) { const f = this.compute(p), X = G.X(p.x2); s += line(X, G.Y(0), X, G.Y(f.total), C.val, 1.4, '4 4') + circle(X, G.Y(f.p1), 5, '#2563EB') + circle(X, G.Y(f.p2), 5, '#DC2626') + circle(X, G.Y(f.total), 6, C.val) + tx(20, 420, `x₂ = ${num(p.x2, 2)}:  p₁ = ${num(f.p1, 0)}, p₂ = ${num(f.p2, 0)}, total = ${num(f.total, 0)} mmHg`, { size: 16, weight: 700, color: C.val }) + tx(20, 446, 'chloroform (1) and dichloromethane (2) at 298 K, Example 1.5' + (A ? ' (deviation: illustrative)' : ''), { size: 13, color: C.pencil }) + (A ? chipRow(20, 462, [['dev:positive', 'positive deviation', v === 'positive'], ['dev:negative', 'negative deviation', v === 'negative']]) : ''); }
                return svgWrap(id, W, H, s, label || (v === 'ideal' ? 'Vapour pressure and mole fraction of an ideal solution' : v === 'positive' ? 'Positive deviation from Raoult\'s law' : 'Negative deviation from Raoult\'s law'));
            }
            // boiling / freezing: vapour-pressure curves against temperature
            const S = RA_SOLV[p.solvent || 'water'], boil = v === 'boiling', f = this.compute(p), d = boil ? f.dTb : f.dTf, W = 540, H = live ? 470 : 400;
            const G = GX(90, 30, 400, 280, { x0: 0, x1: 10, y0: 0, y1: 10, yl: 'Vapour pressure', xl: 'Temperature / K →' }), sh = clamp(d / (boil ? 3 : 6), 0, 1) * 2.4 + 0.6;
            let s = G.s;
            if (boil) {
                const curve = dx => { const o = []; for (let x = 1; x <= 9.5; x += 0.25) { const yv = Math.exp((x - dx - 5) * 0.32) * 5; if (yv <= 9.8) o.push([G.X(x), G.Y(yv)]); } return o; };
                s += `<g data-figpart="${id}:solvent">${poly(curve(0), '#EA580C')}</g><g data-figpart="${id}:solution">${poly(curve(sh), '#4338CA')}</g>` + line(G.X(0), G.Y(5), G.X(9.5), G.Y(5), '#0F766E', 1.2, '6 4') + tx(G.X(0) - 8, G.Y(5) + 4, '1 atm', { size: 13, anchor: 'end' });
                s += line(G.X(5), G.Y(5), G.X(5), G.Y(0), '#0F766E', 1, '5 4') + line(G.X(5 + sh), G.Y(5), G.X(5 + sh), G.Y(0), '#0F766E', 1, '5 4') + tx(G.X(5), G.Y(0) + 18, 'T_b°', { size: 13, anchor: 'middle' }) + tx(G.X(5 + sh), G.Y(0) + 18, 'T_b', { size: 13, anchor: 'middle' });
                s += `<g data-figpart="${id}:delta">${dblArrow(G.X(5), G.Y(0.6), G.X(5 + sh), G.Y(0.6), C.val, 1.4)}${tx(G.X(5 + sh / 2), G.Y(0.6) - 8, 'ΔT_b', { size: 14, anchor: 'middle', color: C.val, weight: 700 })}</g>` + tx(G.X(3.6), G.Y(4.2), 'Solvent', { size: 14, color: '#EA580C' }) + tx(G.X(5.5), G.Y(2.6), 'Solution', { size: 14, color: '#4338CA' });
            } else {
                const solid = x => 2.2 * Math.exp((x - 4) * 0.6), liq = x => 2.2 * Math.exp((x - 4) * 0.22), k = 1 - clamp(d / 6, 0, 1) * 0.5 - 0.12;
                let lo = 1, hi = 4; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (solid(m) > k * liq(m)) hi = m; else lo = m; }
                const xfp = (lo + hi) / 2, sol = [], ls = [], lsol = [];
                for (let x = 1; x <= 4.001; x += 0.25) sol.push([G.X(x), G.Y(solid(x))]);
                for (let x = 4; x <= 9.5; x += 0.25) ls.push([G.X(x), G.Y(liq(x))]);
                for (let x = xfp; x <= 9.5; x += 0.25) lsol.push([G.X(x), G.Y(k * liq(x))]);
                s += `<g data-figpart="${id}:solvent">${poly(sol, '#111827')}${poly(ls, '#EA580C')}</g><g data-figpart="${id}:solution">${poly(lsol, '#4338CA')}</g>`;
                s += line(G.X(4), G.Y(solid(4)), G.X(4), G.Y(0), '#0F766E', 1, '5 4') + line(G.X(xfp), G.Y(solid(xfp)), G.X(xfp), G.Y(0), '#0F766E', 1, '5 4') + tx(G.X(4), G.Y(0) + 18, 'T_f°', { size: 13, anchor: 'middle' }) + tx(G.X(xfp), G.Y(0) + 18, 'T_f', { size: 13, anchor: 'middle' });
                s += `<g data-figpart="${id}:delta">${dblArrow(G.X(xfp), G.Y(0.5), G.X(4), G.Y(0.5), C.val, 1.4)}${tx(G.X((xfp + 4) / 2), G.Y(0.5) - 8, 'ΔT_f', { size: 14, anchor: 'middle', color: C.val, weight: 700 })}</g>` + tx(G.X(1.6), G.Y(solid(2.4)) - 14, 'frozen solvent', { size: 14 }) + tx(G.X(6.6), G.Y(liq(6.6)) - 10, 'liquid solvent', { size: 14, color: '#EA580C' }) + tx(G.X(6.8), G.Y(k * liq(6.8)) + 20, 'solution', { size: 14, color: '#4338CA' });
            }
            if (live) { s += tx(20, 412, boil ? `ΔT_b = K_b m = ${S[1]} × ${num(f.molality, 1)} = ${num(f.dTb, 2)} K` : `ΔT_f = K_f m = ${S[3]} × ${num(f.molality, 1)} = ${num(f.dTf, 2)} K`, { size: 17, weight: 700, color: C.val }) + chipRow(20, 428, Object.keys(RA_SOLV).map(k => [`solv:${k}`, k, (p.solvent || 'water') === k])); }
            return svgWrap(id, W, H, s, label || (boil ? 'Elevation of the boiling point of a solvent in solution' : 'Depression of the freezing point of a solvent in solution'));
        }
    });

    /* ---------------------------------------------------------------- tool: osmosis (Figs 1.9–1.11) */
    const OS_PLAY = 8;
    F.register('osmosis', {
        title: 'Osmosis and osmotic pressure: solvent passes through a semipermeable membrane',
        use_when: 'NCERT Class 12 §1.6.4, Figs 1.9–1.11: solvent flows through the membrane into the solution; in a thistle funnel '
            + 'the level rises until the column\'s pressure hρg equals the osmotic pressure Π = CRT; a pressure equal to Π on the '
            + 'solution side stops the flow; a larger pressure drives solvent out of the solution (reverse osmosis, desalination). '
            + 'Play shows the flow; slide the applied pressure.',
        subjects: ['Chemistry', 'Biology'],
        params: {
            view: { type: 'string', enum: ['thistle', 'pistons', 'reverse'], desc: 'Fig 1.9 (default), Fig 1.10, Fig 1.11' },
            at: { type: 'number', min: 0, desc: `Play time, s (thistle 0–${OS_PLAY}; pistons, reverse 0–10: the levels move)` },
            applied: { type: 'number', min: 0, max: 2, desc: 'pistons, reverse: extra pressure on the solution as a multiple of Π (a slider)' }
        },
        parts: 'membrane, solution, solvent, flow, column',
        example: { view: 'thistle' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return (p.view === 'pistons' || p.view === 'reverse') && p.applied != null ? [{ param: 'applied', label: 'pressure on the solution', min: 0, max: 2, step: 0.05, unit: '× Π' }] : []; },
        animate: { param: 'at', end: p => (p.at != null ? (p.view === 'pistons' || p.view === 'reverse' ? 10 : OS_PLAY) : 0), label: 't' },
        compute(p) {
            const v = p.view || 'thistle';
            if (v === 'thistle') { const u = p.at != null ? 1 - Math.exp(-p.at / 2.2) : 1; return { rise_fraction: +u.toFixed(3), state: u > 0.97 ? 'equilibrium: hρg = Π' : 'solvent flowing in' }; }
            const a = p.applied != null ? p.applied : 1, flow = Math.abs(a - 1) < 0.02 ? 'none' : a < 1 ? 'solvent → solution (osmosis)' : 'solution → solvent (reverse osmosis)';
            return { applied_over_PI: a, flow };
        },
        readout(p) {
            const f = this.compute(p);
            if ((p.view || 'thistle') === 'thistle') return p.at == null ? [] : [['now', f.state], ['osmotic pressure', 'Π = hρg = CRT: measured by the height of the column', 'note']];
            if (p.applied == null) return [];
            return [['applied pressure', `${num(f.applied_over_PI, 2)} × Π`], ['solvent flows', f.flow, f.flow === 'none' ? 'good' : null]];
        },
        render(p, id, label) {
            const v = p.view || 'thistle', live = p.at != null || p.applied != null;
            const dots = (x, y, w, h, n, seed, col = '#1D4ED8') => { const R = rnd(seed); let s = ''; for (let i = 0; i < n; i++) { const a = x + R() * w, b = y + R() * h; s += line(a, b, a + 6, b, col, 1.6); } return s; };
            if (v === 'thistle') {
                const f = this.compute(p), W = 460, H = live ? 440 : 380, h = 110 * f.rise_fraction, lv = 210;
                let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
                s += `<path d="M60,140 V330 Q60,350 80,350 H340 Q360,350 360,330 V140" style="fill:none;stroke:#374151" stroke-width="2.4"/><rect x="62" y="${lv}" width="296" height="138" style="fill:rgba(140,200,240,.55)"/>`;
                s += `<g data-figpart="${id}:solution"><path d="M195,${num(lv - h, 1)} V270 L170,300 Q200,310 230,300 L205,270 V${num(lv - h, 1)} Z" style="fill:#0EA5E9"/><path d="M193,40 V270 L166,302 M207,40 V270 L234,302" style="fill:none;stroke:#374151" stroke-width="1.8"/></g>`;
                s += `<g data-figpart="${id}:membrane">${line(166, 302, 234, 302, '#111827', 3, '3 2')}</g>`;
                if (live && f.rise_fraction < 0.97) for (let i = 0; i < 4; i++) { const u = ((p.at * 0.5) + i / 4) % 1; s += `<g data-figpart="${id}:flow">${arrowTo(200 + (i - 1.5) * 14, 330 - u * 20, 200 + (i - 1.5) * 14, 316 - u * 20, '#1D4ED8', 1.6, 6)}</g>`; }
                s += `<g data-figpart="${id}:column">${line(210, lv, 250, lv, '#374151', 1, '4 3')}${line(210, lv - h, 250, lv - h, '#374151', 1, '4 3')}${h > 8 ? dblArrow(244, lv - h, 244, lv, BK.ink, 1.2) + tx(252, lv - h / 2 + 5, 'h', { size: 16 }) : ''}${tx(270, lv - h + 8, 'Π = hρg', { size: 16 })}</g>`;
                s += kit.lbl(320, 230, 370, 200, 'Solvent') + kit.lbl(210, 285, 370, 280, 'Solution') + kit.lbl(200, 304, 60, 372, 'Semipermeable membrane');
                if (live) s += tx(20, 400, f.state === 'solvent flowing in' ? 'Solvent passes the membrane into the solution: the level rises.' : 'The column now pushes back as hard as osmosis pulls: Π = hρg.', { size: 15, weight: 700 }) + tx(20, 424, 'Only the solvent can pass the membrane; the solute cannot.', { size: 14, color: C.pencil });
                return svgWrap(id, W, H, s, label || 'Level of solution rises in the thistle funnel due to osmosis of solvent');
            }
            // flow: below Π solvent moves into the solution, above Π out of it; the amount moved grows while it plays
            const a = p.applied != null ? p.applied : (v === 'reverse' ? 1.5 : 1), W = 560, H = live ? (v === 'reverse' ? 470 : 420) : 330, tt = p.at != null ? p.at : (live ? 0 : 0);
            const drive = 1 - a, moved = (p.at != null ? (1 - Math.exp(-tt / 2.5)) : 0) * clamp(drive, -1, 1);      // + into the solution, − out of it
            const flowing = p.at != null && Math.abs(drive) > 0.02 && tt < 9.5;
            let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            if (v === 'pistons') {
                const dh = 46 * moved, yS = 120 - dh, yV = 120 + dh;      // solution level up, solvent level down by the same volume
                s += `<path d="M40,60 V280 Q40,300 60,300 H210 Q230,300 230,280 V220 H320 V280 Q320,300 340,300 H490 Q510,300 510,280 V60" style="fill:none;stroke:#374151" stroke-width="2.4"/>`;
                s += `<g data-figpart="${id}:solution"><rect x="42" y="${num(yS, 1)}" width="186" height="${num(298 - yS, 1)}" style="fill:rgba(140,200,240,.5)"/>${dots(50, yS + 10, 170, 278 - yS, 60, 3)}</g><rect x="228" y="222" width="94" height="58" style="fill:rgba(140,200,240,.5)"/>`;
                s += `<g data-figpart="${id}:solvent"><rect x="322" y="${num(yV, 1)}" width="186" height="${num(298 - yV, 1)}" style="fill:rgba(160,215,245,.4)"/></g>`;
                s += `<rect x="42" y="${num(yS - 10, 1)}" width="186" height="10" style="fill:#9CA3AF"/><rect x="322" y="${num(yV - 10, 1)}" width="186" height="10" style="fill:#9CA3AF"/>` + arrowTo(135, 24, 135, yS - 14, BK.ink, 1.6, 9) + arrowTo(415, 24, 415, yV - 14, BK.ink, 1.6, 9);
                s += tx(150, 22, a > 0.02 ? `p_atm + ${num(a, 2)}Π` : 'p_atm', { size: 15 }) + tx(430, 22, 'p_atm', { size: 15 });
                if (Math.abs(dh) > 2) s += line(30, 120, 520, 120, C.pencil, 1, '4 4') + tx(522, 124, 'start', { size: 12, color: C.pencil });
                s += `<g data-figpart="${id}:membrane">${line(275, 222, 275, 280, '#111827', 3, '3 2')}</g>` + tx(275, 320, 'SPM', { size: 14, anchor: 'middle' }) + tx(135, 320, 'Solution', { size: 15, anchor: 'middle' }) + tx(415, 320, 'Solvent', { size: 15, anchor: 'middle' });
                if (flowing || (!live && Math.abs(drive) > 0.02)) for (let k = 0; k < 3; k++) { const u = ((tt * 0.6) + k / 3) % 1, x = drive > 0 ? lerp(312, 238, u) : lerp(238, 312, u); s += `<g data-figpart="${id}:flow">${circle(x, 250, 4, '#1D4ED8')}</g>`; }
                if (Math.abs(drive) > 0.02) s += arrowTo(drive > 0 ? 300 : 250, 268, drive > 0 ? 250 : 300, 268, drive > 0 ? '#1D4ED8' : C.plus, 2.4, 10);
            } else {
                // reverse osmosis: a piston fits the salt-water chamber; pushing it forces water through the membrane to the fresh side and out
                const push = clamp(-moved, -0.4, 1), py = 100 + 70 * push, fresh = 60 * Math.max(0, push), salty = 220 - py;
                s += `<path d="M60,90 V230 H500 V40" style="fill:none;stroke:#374151" stroke-width="2.4"/>` + line(281, 40, 281, 230, '#374151', 2.4);
                s += `<rect x="62" y="110" width="218" height="118" style="fill:rgba(170,215,245,.45)"/>` + tx(170, 175, 'Fresh water', { size: 16, anchor: 'middle' });
                s += `<g data-figpart="${id}:solution"><rect x="282" y="${num(py + 10, 1)}" width="216" height="${num(218 - py, 1)}" style="fill:rgba(120,180,230,.6)"/>${dots(290, py + 18, 200, Math.max(10, 200 - py), 40, 5)}${tx(390, py + 60 > 200 ? 205 : py + 60, 'Salt water', { size: 16, anchor: 'middle' })}</g>`;
                s += `<g data-figpart="${id}:piston"><rect x="283" y="${num(py, 1)}" width="214" height="12" style="fill:#6B7280;stroke:#374151"/><rect x="383" y="${num(py - 60, 1)}" width="14" height="60" style="fill:#6B7280"/></g>` + arrowTo(420, Math.max(6, py - 70), 420, Math.max(30, py - 40), BK.ink, 2.4, 11) + tx(410, Math.max(22, py - 50), a > 1 ? `pressure ${num(a, 2)}Π > Π` : `pressure ${num(a, 2)}Π`, { size: 14, anchor: 'end' });
                s += `<g data-figpart="${id}:membrane">${line(281, 110, 281, 228, '#111827', 3, '3 2')}</g>` + tx(281, 254, 'SPM', { size: 14, anchor: 'middle' });
                // the outlet: a spout from the fresh side, drops falling into a jar while water is pushed through
                s += `<path d="M60,130 H34 V150" style="fill:none;stroke:#374151" stroke-width="5"/>` + glassBeaker(10, 250, 50, 56, Math.min(0.9, fresh / 70), 'rgba(120,185,235,.6)', { stroke: '#4E5A6A' }) + tx(36, 326, 'water outlet', { size: 13, anchor: 'middle' });
                if (flowing && drive < 0) { for (let k = 0; k < 3; k++) { const u = ((tt * 1.1) + k / 3) % 1; s += `<path d="M34,${num(156 + u * 96, 1)} q-4,6 0,9 q4,-3 0,-9 Z" style="fill:#3B82F6"/>`; } for (let k = 0; k < 3; k++) { const u = ((tt * 0.6) + k / 3) % 1; s += `<g data-figpart="${id}:flow">${circle(lerp(320, 240, u), 190, 4, '#1D4ED8')}</g>`; } }
                if (Math.abs(drive) > 0.02) s += arrowTo(drive < 0 ? 320 : 240, 210, drive < 0 ? 240 : 320, 210, '#1D4ED8', 2.4, 10);
            }
            if (live) {
                const f = this.compute(p);
                s += tx(20, H - 66, `applied pressure = ${num(a, 2)} × Π`, { size: 17, weight: 700, color: C.val });
                const say = f.flow === 'none' ? 'Equal to Π: no net flow, the levels stay where they are.' : a < 1 ? (v === 'pistons' ? 'Less than Π: solvent flows into the solution, so its level rises and the solvent side falls.' : 'Less than Π: osmosis wins, water moves into the salt water and lifts the piston.') : (v === 'pistons' ? 'More than Π: solvent is pushed out of the solution: its level falls, the solvent side rises.' : 'More than Π: the piston forces water out of the salt water, through the membrane and out of the outlet (reverse osmosis). The salt water gets more concentrated.');
                wrap(say + (p.at == null ? ' Press Play.' : ''), 66).forEach((ln, k) => { s += tx(20, H - 42 + k * 20, ln, { size: 15 }); });
            }
            return svgWrap(id, W, H, s, label || (v === 'pistons' ? 'Excess pressure equal to the osmotic pressure prevents osmosis' : 'Reverse osmosis'));
        }
    });

    /* ---------------------------------------------------------------- tool: lab_setup (reusable apparatus) */
    /* Any experiment from a list of apparatus, for any subject: bench, burner, stand, clamp, test tube, flask, beaker,
       dish, tripod, battery, bulb, wire, electrode, bubbles, fumes, arrow, label, text, rect. Any number or colour may
       change in time as {from, to, t0, t1}; show: [t0, t1] limits when an item appears; steps [[t, text]] are the
       captions while it plays; eq and kind are shown at the end. Canvas 600 × 400 (or w × h). */
    function lsVal(v, t, T) {
        if (v && typeof v === 'object' && !Array.isArray(v) && 'from' in v && 'to' in v) {
            const u = ease(lu(t, v.t0 || 0, v.t1 != null ? v.t1 : T));
            return typeof v.from === 'number' ? lerp(v.from, v.to, u) : /^#[0-9a-f]{6}$/i.test(v.from) && /^#[0-9a-f]{6}$/i.test(v.to) ? mixC(v.from, v.to, u) : (u < 0.5 ? v.from : v.to);
        }
        return Array.isArray(v) ? v.map(q => lsVal(q, t, T)) : v;
    }
    const LS_DRAW = {
        bench: q => kit.bench(q.x, q.y, q.w || 400),
        burner: (q, t) => kit.burner(q.x, q.y, q.flame != null ? q.flame : 1, t),
        stand: q => kit.stand(q.x, q.y, q.h || 260),
        clamp: q => kit.clamp(q.x, q.y, q.x2),
        tube: q => kit.tube(q.x, q.y, q.len || 150, q.w || 34, q.angle || 0, { liquid: q.liquid, solid: q.solid, gas: q.gas, cork: q.cork }),
        flask: q => kit.flask(q.x, q.y, q.w || 180, q.h || 240, { level: q.level || 0, fill: q.fill, cork: q.cork }),
        beaker: q => glassBeaker(q.x, q.y, q.w || 180, q.h || 160, q.level || 0, q.fill || LK.water, { stroke: q.stroke || LK.glass }),
        dish: q => kit.dish(q.x, q.y, q.w || 120, q.fill),
        tripod: q => kit.tripod(q.x, q.y, q.h || 120, q.w || 120),
        battery: q => kit.battery(q.x, q.y, q.text || ''),
        bulb: q => kit.bulb(q.x, q.y, !!q.on),
        wire: q => kit.wire(q.points || []),
        electrode: q => `<rect x="${num(q.x - (q.w || 10) / 2, 1)}" y="${q.y}" width="${q.w || 10}" height="${q.h || 120}" style="fill:${q.fill || '#374151'};stroke:#111827"/>`,
        bubbles: (q, t) => kit.bubbles(q.x, q.y0, q.y1, q.w || 30, t, q.n || 8, q.seed || 3, q.r || 3, q.fill),
        fumes: (q, t) => kit.wisps(q.x, q.y, t, q.n || 6, q.fill || '#D1D5DB', q.h || 60, q.seed || 3),
        arrow: q => arrowTo(q.x1, q.y1, q.x2, q.y2, q.color || BK.ink, q.width || 2, q.head || 10),
        label: q => kit.lbl(q.x, q.y, q.x2, q.y2, q.text || '', q.anchor),
        text: q => tx(q.x, q.y, q.text || '', { size: q.size || 16, anchor: q.anchor, color: q.color, weight: q.weight }),
        rect: q => `<rect x="${q.x}" y="${q.y}" width="${q.w}" height="${q.h}" rx="${q.r || 0}" style="fill:${q.fill || 'none'};stroke:${q.stroke || 'none'}" stroke-width="${q.sw || 1.4}"/>`,
        circle: q => circle(q.x, q.y, q.r || 6, q.fill || '#FFFFFF', q.stroke || BK.ink, q.sw || 1.2),
        line: q => line(q.x1, q.y1, q.x2, q.y2, q.color || BK.ink, q.width || 1.6, q.dash),
        // circuit symbols: a zig-zag resistor between two points, and a round meter (G, A, V, P …)
        resistor(q) { const L = Math.hypot(q.x2 - q.x1, q.y2 - q.y1), a = Math.atan2(q.y2 - q.y1, q.x2 - q.x1), n = 6, seg = L * 0.6 / n, pts = [[0, 0], [L * 0.2, 0]];
            for (let i = 0; i < n; i++) pts.push([L * 0.2 + seg * (i + 0.5), (i % 2 ? -1 : 1) * 7]); pts.push([L * 0.8, 0], [L, 0]);
            const P = pts.map(([u, v]) => [q.x1 + u * Math.cos(a) - v * Math.sin(a), q.y1 + u * Math.sin(a) + v * Math.cos(a)]);
            return kit.wire(P) + (q.text ? tx((q.x1 + q.x2) / 2 + (q.dx || 0), (q.y1 + q.y2) / 2 + (q.dy || -14), q.text, { size: 16, anchor: 'middle', weight: 700 }) : ''); },
        meter: q => circle(q.x, q.y, q.r || 16, q.fill || '#E9D5FF', BK.ink, 1.4) + tx(q.x, q.y + 6, q.text || 'G', { size: 16, anchor: 'middle', weight: 700 }),
        // particles: one molecule or ion (H2, O2, Cl2, H2O, OH-, NH3, e, ions such as Na+, SO4, solids such as PbSO4), or a
        // repeating stream of them along a path, changing species part-way ({path, n, period, species, change: [[u, sp]]})
        molecule: q => molGlyph(q.species || 'H2O', q.x, q.y, q.k || 1, !!q.label),
        stream: (q, t) => streamSvg(q.path || [], t, q)
    };
    F.register('lab_setup', {
        title: 'A laboratory set-up from a list of apparatus (any subject), optionally played in time',
        use_when: 'Any apparatus figure that the specialised tools do not already draw: list the pieces (bench, burner, stand, clamp, '
            + 'tube, flask, beaker, dish, tripod, battery, bulb, wire, electrode, bubbles, fumes, arrow, label, text, rect, circle, line, resistor, meter, molecule, stream) '
            + 'with positions on a 600 × 400 canvas. Values may change with time ({from, to, t0, t1}) and items may appear for a while '
            + '(show: [t0, t1]); steps give the captions while it plays. Example: an electrode dipping into a beaker with bubbles rising.',
        subjects: ['Chemistry', 'Physics', 'Biology'],
        params: {
            items: { type: 'array', required: true, desc: '[{type, …position and look…, show?: [t0, t1]}] drawn in order' },
            w: { type: 'number', min: 200, max: 900, desc: 'canvas width (default 600)' },
            h: { type: 'number', min: 150, max: 700, desc: 'canvas height (default 400)' },
            T: { type: 'number', min: 1, max: 30, desc: 'length of the play, s (default 8)' },
            steps: { type: 'array', desc: 'captions while it plays: [[t, text], …]' },
            eq: { type: 'array', desc: 'equations shown at the end of the play' },
            kind: { type: 'string', desc: 'one line under the captions (the kind of process)' },
            book: { type: 'number', min: 0, desc: 'the moment drawn as the still figure (default T)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'the id of each item (item.id)',
        example: { items: [{ type: 'bench', x: 80, y: 370, w: 460 }, { type: 'beaker', x: 200, y: 180, w: 200, h: 180, level: 0.6 }, { type: 'bubbles', x: 300, y0: 350, y1: 260, w: 120, n: 12 }] },
        validate(p) {
            const errs = checkParams(this.params, p);
            (p.items || []).forEach((q, i) => { if (!q || !LS_DRAW[q.type]) errs.push(`items[${i}].type "${q && q.type}" is unknown`); });
            return errs;
        },
        animate: { param: 'at', end: p => (p.at != null ? p.T || 8 : 0), label: 't' },
        compute(p) { const T = p.T || 8, t = p.at != null ? p.at : (p.book != null ? p.book : T), step = (p.steps || []).filter(([a]) => t >= a).pop(); return { step: step ? step[1] : '', items: (p.items || []).length }; },
        readout(p) { if (p.at == null) return []; const f = this.compute(p); return f.step ? [['now', f.step]].concat(p.kind ? [['process', p.kind]] : []) : []; },
        render(p, id, label) {
            const T = p.T || 8, live = p.at != null, t = live ? p.at : (p.book != null ? p.book : T), W = p.w || 600, H0 = p.h || 400;
            let body = '';
            (p.items || []).forEach(q0 => {
                if (q0.show && (t < q0.show[0] || t > q0.show[1])) return;
                const q = {}; Object.keys(q0).forEach(k => { q[k] = k === 'show' || k === 'type' ? q0[k] : lsVal(q0[k], t, T); });
                const g = LS_DRAW[q.type](q, t);
                body += q.id ? `<g data-figpart="${id}:${esc(q.id)}">${g}</g>` : g;
            });
            if (!live || !(p.steps || []).length) return svgWrap(id, W, H0, body, label || 'Laboratory set-up');
            const f = this.compute(p), lines = wrap(f.step, 62), done = t >= T * 0.6, eqs = done ? (p.eq || []).slice(0, 3) : [], kinds = p.kind ? wrap(p.kind, 78) : [];
            const H = Math.max(H0 + 120, H0 + 24 + lines.length * 22 + eqs.length * 22 + kinds.length * 18 + 20);
            let s = `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` + body, y = H0 + 24;
            lines.forEach(ln => { s += tx(16, y, ln, { size: 17, weight: 700 }); y += 22; });
            eqs.forEach(e => { s += tx(16, y + 6, e, { size: 16, color: C.val, weight: 700 }); y += 22; });
            kinds.forEach((k, i) => { s += tx(16, y + 10 + i * 18, k, { size: 14, color: C.pencil }); });
            return svgWrap(id, W, H, s, label || 'Laboratory set-up');
        }
    });

    /* ---------------------------------------------------------------- shared: molecules and particle streams */
    // small drawings of the species that move in reactions (any figure can use them; lab_setup has 'molecule' and 'stream')
    const MOL_ION = { 'Zn2+': ['#D1D5DB', 'Zn²⁺'], 'Cu2+': ['#60A5FA', 'Cu²⁺'], 'Fe2+': ['#86EFAC', 'Fe²⁺'], 'Na+': ['#E5E7EB', 'Na⁺'], 'K+': ['#C4B5FD', 'K⁺'], 'Cl-': ['#86EFAC', 'Cl⁻'],
        'NH4+': ['#FDE68A', 'NH₄⁺'], 'SO4': ['#FDE047', 'SO₄²⁻'], 'H+': ['#FCA5A5', 'H⁺'], 'Zn': ['#9CA3AF', 'Zn'], 'Fe': ['#9CA3AF', 'Fe'], 'Cd': ['#A3A3A3', 'Cd'], 'Pb': ['#6B7280', 'Pb'] };
    const MOL_SOLID = { PbSO4: ['#FFFFFF', 'PbSO₄'], ZnO: ['#F5F5F4', 'ZnO'], CdO: ['#D6D3D1', 'CdO'], Hg: ['#CBD5E1', 'Hg'], Fe2O3: ['#9A3412', 'rust'], MnOOH: ['#57534E', 'MnO(OH)'], 'NiOH2': ['#86EFAC', 'Ni(OH)₂'] };
    function molGlyph(sp, x, y, k = 1, label = false) {
        const b = (dx, dy, r, c, st = '#374151') => circle(x + dx * k, y + dy * k, r * k, c, st, 0.8);
        switch (sp) {
            case 'H2': return b(-4, 0, 5, '#E0F2FE', '#1D4ED8') + b(4, 0, 5, '#E0F2FE', '#1D4ED8');
            case 'O2': return b(-5, 0, 6, '#F87171', '#991B1B') + b(5, 0, 6, '#F87171', '#991B1B');
            case 'Cl2': return b(-5, 0, 6, '#86EFAC', '#166534') + b(5, 0, 6, '#86EFAC', '#166534');
            case 'H2O': return b(0, 0, 6, '#F87171', '#991B1B') + b(-6, 5, 3.6, '#FFFFFF') + b(6, 5, 3.6, '#FFFFFF');
            case 'OH-': return b(0, 0, 6, '#F87171', '#991B1B') + b(7, 3, 3.6, '#FFFFFF') + tx(x - 9 * k, y - 5 * k, '−', { size: 11 * k, weight: 700, color: C.minusC });
            case 'NH3': return b(0, 0, 6, '#93C5FD', '#1E3A8A') + b(-6, 5, 3.4, '#FFFFFF') + b(6, 5, 3.4, '#FFFFFF') + b(0, 8, 3.4, '#FFFFFF');
            case 'e': return circle(x, y, 4.5 * k, '#2563EB', '#1E3A8A', 1);
        }
        if (MOL_SOLID[sp]) { const [c, t] = MOL_SOLID[sp]; return `<rect x="${num(x - 7 * k, 1)}" y="${num(y - 6 * k, 1)}" width="${num(14 * k, 1)}" height="${num(12 * k, 1)}" rx="2" style="fill:${c};stroke:#374151" stroke-width="0.8"/>` + (label ? tx(x, y + 18 * k, t, { size: 9 * k, anchor: 'middle' }) : ''); }
        const [c, t] = MOL_ION[sp] || ['#E5E7EB', sp];
        return circle(x, y, 9 * k, c, '#374151', 0.8) + tx(x, y + 3 * k, t, { size: 7 * k, anchor: 'middle', weight: 700 });
    }
    // n particles moving along a path, repeating every period seconds; the species may change part-way (a reaction)
    function streamSvg(path, t, o = {}) {
        const n = o.n || 4, per = o.period || 4, R = rnd(o.seed || 7), segs = [];
        let L = 0; for (let i = 1; i < path.length; i++) { const d = Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]); segs.push(d); L += d; }
        let s = '';
        for (let i = 0; i < n; i++) {
            const jit = (R() - 0.5) * (o.jitter || 0), u = ((t / per) + i / n + (o.phase || 0)) % 1;
            let d = u * L, j = 0; while (j < segs.length - 1 && d > segs[j]) { d -= segs[j]; j++; }
            const a = path[j], b = path[j + 1], f = segs[j] ? d / segs[j] : 0, dx = b[0] - a[0], dy = b[1] - a[1], m = Math.hypot(dx, dy) || 1;
            const x = lerp(a[0], b[0], f) - dy / m * jit, y = lerp(a[1], b[1], f) + dx / m * jit;
            let sp = o.species || 'e'; (o.change || []).forEach(([at, s2]) => { if (u >= at) sp = s2; });
            if (sp) s += molGlyph(sp, x, y, o.k || 1);
        }
        return s;
    }
    // a growing pile of solid on a surface (count grows with the play time)
    // a solid product as a named layer that grows where it forms: on a plate face (side 'r' / 'l', grows sideways) or on a floor (side 'u', grows up)
    function depositSvg({ x, y, w, h, side, f, sp, label, lx, ly, anchor = 'start' }) {
        f = clamp(f, 0, 1); if (f <= 0.02) return '';
        const c = (MOL_SOLID[sp] || ['#D6D3D1'])[0], liquid = sp === 'Hg';
        const r = side === 'u' ? [x, y - h * f, w, h * f] : side === 'l' ? [x - w * f, y, w * f, h] : [x, y, w * f, h];
        let g = `<rect x="${num(r[0], 1)}" y="${num(r[1], 1)}" width="${num(r[2], 1)}" height="${num(r[3], 1)}" rx="${liquid ? 6 : 1.5}" style="fill:${c};stroke:#374151" stroke-width="${liquid ? 0.9 : 0.6}" ${liquid ? '' : 'stroke-dasharray="2 2"'}/>`;
        if (!liquid) {                                       // packed grains of the solid, so it reads as a crust of particles and not a painted strip
            const d = 5;
            for (let gy = r[1] + d / 2; gy < r[1] + r[3] - 1; gy += d * 0.87) for (let gx = r[0] + d / 2 + (Math.round((gy - r[1]) / (d * 0.87)) % 2) * d / 2; gx < r[0] + r[2] - 1; gx += d)
                g += `<circle cx="${num(gx, 1)}" cy="${num(gy, 1)}" r="2.1" style="fill:${c};stroke:#4B5563" stroke-width="0.6"/>`;
        }
        if (label && f > 0.25) {
            const ax = side === 'u' ? r[0] + r[2] / 2 : side === 'l' ? r[0] : r[0] + r[2], ay = side === 'u' ? r[1] : ly;
            g += `<line x1="${num(ax, 1)}" y1="${num(ay, 1)}" x2="${num(lx, 1)}" y2="${num(ly - 4, 1)}" style="stroke:#374151" stroke-width="0.8"/>` + tx(lx + (anchor === 'end' ? -3 : 3), ly, label, { size: 12, weight: 700, anchor, color: '#374151' });
        }
        return g;
    }

    /* ---------------------------------------------------------------- tool: electro_cell (Figs 2.8–2.13) */
    // each cell drawn as a cross-section with the particles that react: what enters, what crosses the electrolyte, what
    // forms at each electrode and what leaves (NCERT §2.6–2.8); electrons go round the outside through a bulb
    const EC = {
        dry: { name: 'Dry cell (Leclanché)', V: '≈ 1.5 V', an: 'Zn(s) → Zn²⁺ + 2e⁻', ca: 'MnO₂ + NH₄⁺ + e⁻ → MnO(OH) + NH₃', note: 'primary cell: once used up it cannot be recharged', aN: 'Zinc cup (anode −)', cN: 'Carbon rod (cathode +)', el: 'paste of NH₄Cl, ZnCl₂, MnO₂ + carbon' },
        mercury: { name: 'Mercury cell', V: '≈ 1.35 V, constant over its life', an: 'Zn(Hg) + 2OH⁻ → ZnO(s) + H₂O + 2e⁻', ca: 'HgO + H₂O + 2e⁻ → Hg(l) + 2OH⁻', all: 'Zn(Hg) + HgO(s) → ZnO(s) + Hg(l)', note: 'OH⁻ and H₂O are made at one electrode and used at the other, so no concentration changes and the voltage stays steady', aN: 'Zn–Hg amalgam (anode −)', cN: 'HgO + carbon (cathode +)', el: 'paste of KOH and ZnO' },
        lead: { name: 'Lead storage battery', V: '≈ 2 V per cell (12 V for six)', an: 'Pb + SO₄²⁻ → PbSO₄ + 2e⁻', ca: 'PbO₂ + SO₄²⁻ + 4H⁺ + 2e⁻ → PbSO₄ + 2H₂O', all: 'Pb + PbO₂ + 2H₂SO₄ → 2PbSO₄ + 2H₂O', note: 'secondary cell: charging drives the reaction backwards; the acid is used up as it discharges', aN: 'Pb plate (anode −)', cN: 'PbO₂ plate (cathode +)', el: '38% sulphuric acid: H⁺ and SO₄²⁻' },
        nicd: { name: 'Nickel–cadmium cell', V: '≈ 1.2 V', an: 'Cd + 2OH⁻ → CdO + H₂O + 2e⁻', ca: '2Ni(OH)₃ + 2e⁻ → 2Ni(OH)₂ + 2OH⁻', all: 'Cd + 2Ni(OH)₃ → CdO + 2Ni(OH)₂ + H₂O', note: 'rechargeable, longer life than the lead battery', aN: 'Cd plate (anode −)', cN: 'Ni(OH)₃ plate (cathode +)', el: 'moist KOH: OH⁻ ions' },
        fuel: { name: 'H₂–O₂ fuel cell', V: '≈ 1.23 V; about 70 % efficient', an: '2H₂ + 4OH⁻ → 4H₂O + 4e⁻', ca: 'O₂ + 2H₂O + 4e⁻ → 4OH⁻', all: '2H₂ + O₂ → 2H₂O', note: 'the fuels are fed in all the time; the only product is water (used in the Apollo programme)', aN: 'porous carbon anode (−)', cN: 'porous carbon cathode (+)', el: 'concentrated KOH: OH⁻ ions' },
        corrosion: { name: 'Rusting of iron', V: 'a tiny electrochemical cell on the metal', an: 'Fe → Fe²⁺ + 2e⁻', ca: 'O₂ + 4H⁺ + 4e⁻ → 2H₂O', all: '2Fe²⁺ + 2H₂O + ½O₂ → Fe₂O₃ + 4H⁺ (rust)', note: 'the anode is under the water drop; at the edge, where air reaches, oxygen is reduced', aN: 'anode', cN: 'cathode' }
    };
    const EC_PLAY = 10;
    F.register('electro_cell', {
        title: 'Batteries, the fuel cell and corrosion: the particles that react at each electrode',
        use_when: 'NCERT Class 12 §2.6–2.8, Figs 2.8–2.13: dry cell, mercury cell, lead storage battery (discharge and charging), Ni–Cd '
            + 'cell, H₂–O₂ fuel cell, and rusting under a water drop. Play shows the particles: H₂ and O₂ molecules entering, OH⁻, '
            + 'SO₄²⁻ and H⁺ ions crossing the electrolyte, water, NH₃ or Hg forming, solids (PbSO₄, ZnO, rust) building up, and '
            + 'electrons leaving the anode, lighting a bulb and arriving at the cathode, each where its half-reaction happens.',
        subjects: ['Chemistry'],
        params: {
            kind: { type: 'string', enum: Object.keys(EC), required: true, desc: 'which cell' },
            charging: { type: 'boolean', desc: 'lead, nicd: recharge (the reactions run backwards; a tap toggles)' },
            at: { type: 'number', min: 0, desc: `Play time, s (0–${EC_PLAY})` }
        },
        parts: 'anode, cathode, electrolyte, electrons, circuit, particles',
        example: { kind: 'dry' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? EC_PLAY : 0), label: 't' },
        tappable: p => (p.kind === 'lead' || p.kind === 'nicd') && p.at != null,
        act(p, a) { return a === 'charge' ? Object.assign({}, p, { charging: !p.charging }) : null; },
        compute(p) { const E = EC[p.kind]; return { name: E.name, voltage: E.V, anode: E.an, cathode: E.ca, overall: E.all || null, charging: !!p.charging }; },
        readout(p) {
            if (p.at == null) return [];
            const E = EC[p.kind], ch = !!p.charging && (p.kind === 'lead' || p.kind === 'nicd'), rv = q => q.split(' → ').reverse().join(' → ');
            return [[ch ? 'negative plate (now cathode)' : 'anode (oxidation)', ch ? rv(E.an) : E.an], [ch ? 'positive plate (now anode)' : 'cathode (reduction)', ch ? rv(E.ca) : E.ca], ['voltage', E.V], ['note', E.note, 'note']];
        },
        render(p, id, label) {
            const S2 = (path, tt0, o) => streamSvg(path, tt0, Object.assign({ k: 1.6 }, o));
            const k = p.kind, E = EC[k], live = p.at != null, t = live ? p.at : 5, W = 640, H = live ? 680 : 510, ch = !!p.charging && (k === 'lead' || k === 'nicd');
            const run = live ? t > 0.8 : true, tt = live ? Math.max(0, t - 0.8) : 2.5, grow = n => (live ? Math.round(clamp(tt / 8, 0, 1) * n) : Math.round(n * 0.5));
            let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            const top = 150, bot = 400;            // electrolyte band
            if (k === 'corrosion') {
                s += `<rect x="30" y="300" width="580" height="90" style="fill:#9CA3AF;stroke:#4B5563"/>` + tx(50, 378, 'iron', { size: 16, color: '#FFFFFF', weight: 700 });
                s += `<path d="M120,300 Q320,140 520,300 Z" style="fill:rgba(120,190,230,.55);stroke:#2563EB" stroke-width="1.6"/>` + tx(320, 200, 'water drop (with dissolved CO₂: H⁺)', { size: 13, anchor: 'middle' });
                s += `<g data-figpart="${id}:anode">${tx(320, 336, 'anode: Fe → Fe²⁺ + 2e⁻', { size: 14, anchor: 'middle', weight: 700, color: '#FFFFFF' })}</g><g data-figpart="${id}:cathode">${tx(560, 336, 'cathode', { size: 13, anchor: 'end', color: '#FFFFFF', weight: 700 })}</g>`;
                s += `<ellipse cx="320" cy="300" rx="${num(30 - grow(14), 1)}" ry="6" style="fill:#6B7280"/>`;     // the pit where iron dissolves
                if (run) s += `<g data-figpart="${id}:particles">${S2([[320, 300], [380, 258], [478, 290]], tt, { n: 4, period: 4, species: 'Fe', change: [[0.15, 'Fe2+'], [0.85, 'Fe2O3']], seed: 3, jitter: 10 })}`
                    + S2([[600, 140], [520, 230], [495, 286]], tt, { n: 3, period: 3.5, species: 'O2', change: [[0.85, 'H2O']], seed: 5 })
                    + S2([[420, 240], [490, 286]], tt, { n: 3, period: 3, species: 'H+', seed: 9, jitter: 14 }) + '</g>'
                    + `<g data-figpart="${id}:electrons">${S2([[330, 318], [500, 318]], tt, { n: 5, period: 2.5, species: 'e' })}</g>`;
                s += depositSvg({ x: 450, y: 300, w: 62, h: 12, side: 'u', f: live ? tt / 8 : 0.6, sp: 'Fe2O3', label: 'rust forms here', lx: 528, ly: 284 }) + tx(560, 130, 'O₂ from the air', { size: 14, anchor: 'end' });
                const lines = [['anode (under the drop): Fe → Fe²⁺ + 2e⁻', C.plus], ['electrons travel through the iron to the edge of the drop', '#2563EB'], ['cathode (edge, air): O₂ + 4H⁺ + 4e⁻ → 2H₂O', C.minusC], ['Fe²⁺ meets O₂ near the edge: 2Fe²⁺ + 2H₂O + ½O₂ → Fe₂O₃ + 4H⁺', '#9A3412']];
                lines.forEach(([a, c], i) => { if (!live || tt > i * 1.6) s += tx(20, 440 + i * 24, a, { size: 15, weight: 700, color: c }); });
                if (live) s += tx(20, 548, E.note, { size: 13, color: C.pencil });
                return svgWrap(id, W, live ? 580 : 540, s, label || E.name);
            }
            // a common layout: anode on the left, cathode on the right, electrolyte between, circuit with a bulb on top
            const aX = 170, cX = 470, ew = 22;
            const cellBox = k === 'fuel' ? [70, top, 570, bot] : [aX - ew / 2 - 10, top, cX + ew / 2 + 10, bot];     // the case fits round the plates: no empty strips at the sides
            s += `<rect x="${cellBox[0]}" y="${cellBox[1]}" width="${cellBox[2] - cellBox[0]}" height="${cellBox[3] - cellBox[1]}" rx="8" style="fill:#F8FAFC;stroke:#374151" stroke-width="2"/>`;
            const elFill = { dry: '#E7E5E4', mercury: '#E5E7EB', lead: 'rgba(250,236,160,.6)', nicd: 'rgba(220,240,255,.8)', fuel: 'rgba(233,213,183,.7)' }[k];
            s += `<g data-figpart="${id}:electrolyte"><rect x="${aX + ew / 2}" y="${top + 2}" width="${cX - aX - ew}" height="${bot - top - 4}" style="fill:${elFill}"/>${tx((aX + cX) / 2, bot - 10, E.el, { size: 12, anchor: 'middle', color: C.pencil })}</g>`;
            const plate = { dry: ['#9CA3AF', '#1F2937'], mercury: ['#B91C1C', '#1D4ED8'], lead: ['#6B7280', '#7C2D12'], nicd: ['#A3A3A3', '#65A30D'], fuel: ['#475569', '#475569'] }[k];
            if (k !== 'fuel') s += `<rect x="${cellBox[0] - 4}" y="${top - 8}" width="${cellBox[2] - cellBox[0] + 8}" height="10" rx="3" style="fill:#94A3B8;stroke:#374151"/>`;
            s += `<g data-figpart="${id}:anode"><rect x="${aX - ew / 2}" y="${top - 30}" width="${ew}" height="${bot - top + 30}" style="fill:${plate[0]};stroke:#111827"/>${k === 'fuel' ? tx(aX - 14, top - 10, E.aN, { size: 13, weight: 700, anchor: 'end' }) : tx(aX + 16, top - 22, ch ? `${E.aN.split(' (')[0]} (now cathode)` : E.aN, { size: 13, weight: 700 })}</g>`;
            s += `<g data-figpart="${id}:cathode"><rect x="${cX - ew / 2}" y="${top - 30}" width="${ew}" height="${bot - top + 30}" style="fill:${plate[1]};stroke:#111827"/>${tx(cX - 16, top - 46, ch ? `${E.cN.split(' (')[0]} (now anode)` : E.cN, { size: 13, anchor: 'end', weight: 700 })}</g>`;
            // the outside circuit: up from each electrode to a bulb (or a charger) in the middle
            s += `<g data-figpart="${id}:circuit">${kit.wire([[aX, top - 30], [aX, 70], [290, 70]])}${kit.wire([[350, 70], [cX, 70], [cX, top - 30]])}${ch ? kit.battery(320, 70, 'charger') : kit.bulb(320, 62, run && live)}</g>`;
            if (run) s += `<g data-figpart="${id}:electrons">${S2(ch ? [[cX, top - 30], [cX, 70], [aX, 70], [aX, top - 30]] : [[aX, top - 30], [aX, 70], [cX, 70], [cX, top - 30]], tt, { n: 8, period: 3, species: 'e' })}</g>`;
            const ys = [210, 260, 310, 350], Y = i => ys[i % ys.length], gf = live ? tt / 8 : 0.5;
            let P = '';
            const fwd = (path) => ch ? path.slice().reverse() : path;
            if (run) {
                if (k === 'dry') {
                    // zinc atoms leave the cup as Zn²⁺; NH₄⁺ drifts to the carbon rod and becomes NH₃ (MnO₂ → MnO(OH))
                    P += S2([[aX + 12, 230], [aX + 90, 240]], tt, { n: 3, period: 3, species: 'Zn', change: [[0.2, 'Zn2+']], seed: 2, jitter: 40 });
                    P += S2([[300, 300], [cX - 14, 290], [cX - 40, 180]], tt, { n: 4, period: 4, species: 'NH4+', change: [[0.55, 'NH3']], seed: 4, jitter: 30 });
                    s += depositSvg({ x: cX - ew / 2, y: 180, w: 12, h: bot - 182, side: 'l', f: gf, sp: 'MnOOH', label: 'MnO(OH) layer', lx: cX - 30, ly: bot - 26, anchor: 'end' });
                } else if (k === 'mercury' || k === 'nicd') {
                    // OH⁻ made at the cathode crosses to the anode; water made at the anode crosses back
                    P += S2([[cX - 14, Y(0)], [aX + 14, Y(0) + 10]], tt, { n: 4, period: 4, species: 'OH-', seed: 3, jitter: 18 });
                    P += S2([[aX + 14, Y(2)], [cX - 14, Y(2) + 10]], tt, { n: 3, period: 4.5, species: 'H2O', seed: 6, jitter: 18 });
                    s += depositSvg({ x: aX + ew / 2, y: top + 30, w: 12, h: bot - top - 32, side: 'r', f: gf, sp: k === 'mercury' ? 'ZnO' : 'CdO', label: k === 'mercury' ? 'ZnO layer' : 'CdO layer', lx: aX + 30, ly: bot - 26 });
                    s += k === 'mercury' ? depositSvg({ x: cX - ew / 2 - 64, y: bot - 2, w: 64, h: 14, side: 'u', f: gf, sp: 'Hg', label: 'liquid Hg collects', lx: cX - 30, ly: bot - 38, anchor: 'end' })
                        : depositSvg({ x: cX - ew / 2, y: top + 30, w: 12, h: bot - top - 32, side: 'l', f: gf, sp: 'NiOH2', label: 'Ni(OH)₂ layer', lx: cX - 30, ly: bot - 26, anchor: 'end' });
                } else if (k === 'lead') {
                    // SO₄²⁻ goes to both plates and becomes PbSO₄; H⁺ goes to the PbO₂ plate and becomes water (charging: reversed)
                    P += S2(fwd([[320, Y(0)], [aX + 16, Y(0)]]), tt, { n: 3, period: 3.5, species: ch ? 'SO4' : 'SO4', seed: 2, jitter: 16 });
                    P += S2(fwd([[320, Y(1)], [cX - 16, Y(1)]]), tt, { n: 3, period: 3.5, species: 'SO4', seed: 3, jitter: 16 });
                    P += S2(fwd([[300, Y(2)], [cX - 16, Y(2)], [380, Y(3)]]), tt, { n: 4, period: 4, species: ch ? 'H2O' : 'H+', change: [[0.55, ch ? 'H+' : 'H2O']], seed: 5, jitter: 12 });
                    const fl = ch ? 1 - gf : gf, lb = ch ? 'PbSO₄ dissolving' : 'PbSO₄ layer';
                    s += depositSvg({ x: aX + ew / 2, y: top + 20, w: 12, h: bot - top - 22, side: 'r', f: fl, sp: 'PbSO4', label: lb, lx: aX + 30, ly: bot - 26 })
                        + depositSvg({ x: cX - ew / 2, y: top + 20, w: 12, h: bot - top - 22, side: 'l', f: fl, sp: 'PbSO4', label: lb, lx: cX - 30, ly: bot - 26, anchor: 'end' });
                } else if (k === 'fuel') {
                    // H₂ enters the left chamber and meets OH⁻ at the anode, making water; O₂ enters the right chamber and,
                    // with water and electrons, makes OH⁻ that crosses back to the anode
                    s += `<rect x="72" y="${top + 2}" width="${aX - ew / 2 - 72}" height="${bot - top - 4}" style="fill:rgba(219,234,254,.7)"/><rect x="${cX + ew / 2}" y="${top + 2}" width="${568 - cX - ew / 2}" height="${bot - top - 4}" style="fill:rgba(254,226,226,.7)"/>`;
                    // the gases stay in their own closed chambers: fed through an inlet pipe, they drift to their electrode
                    s += `<rect x="20" y="240" width="52" height="20" style="fill:rgba(219,234,254,.9);stroke:#374151"/><rect x="568" y="240" width="52" height="20" style="fill:rgba(254,226,226,.9);stroke:#374151"/>`;
                    s += `<rect x="${aX + 30}" y="98" width="20" height="54" style="fill:rgba(233,213,183,.9);stroke:#374151"/>`;
                    P += S2([[84, 250], [aX - 18, 250]], tt, { n: 5, period: 3.2, species: 'H2', seed: 2, jitter: 150 });
                    P += S2([[556, 250], [cX + 18, 250]], tt, { n: 4, period: 3.6, species: 'O2', seed: 3, jitter: 150 });
                    P += S2([[cX - 16, 280], [aX + 16, 280]], tt, { n: 4, period: 4, species: 'OH-', seed: 4, jitter: 40 });
                    P += S2([[aX + 18, 230], [aX + 40, 180], [aX + 40, 110]], tt, { n: 3, period: 3, species: 'H2O', seed: 5, jitter: 6 });
                    s += tx(22, 232, 'H₂ in', { size: 15, weight: 700, color: '#1D4ED8' }) + tx(618, 232, 'O₂ in', { size: 15, anchor: 'end', weight: 700, color: '#B91C1C' }) + tx(aX + 60, 100, 'H₂O out', { size: 14, weight: 700, color: '#0E7490' });
                }
            }
            s += `<g data-figpart="${id}:particles">${P}</g>`;
            const rvq = q => q.split(' → ').reverse().join(' → ');
            if (!live || tt > 0.6) s += tx(cellBox[0] + 4, bot + 18, `at the ${ch ? 'negative plate' : 'anode'}: ${ch ? rvq(E.an) : E.an}`, { size: 12, weight: 700, color: ch ? C.minusC : C.plus });
            if (!live || tt > 2.2) s += tx(cellBox[2] - 4, bot + 34, `at the ${ch ? 'positive plate' : 'cathode'}: ${ch ? rvq(E.ca) : E.ca}`, { size: 12, weight: 700, anchor: 'end', color: ch ? C.plus : C.minusC });
            s += tx(20, 24, `${E.name}: ${E.V}`, { size: 17, weight: 700 });
            // the half-reactions appear one after the other while it plays
            const rv = q => q.split(' → ').reverse().join(' → ');
            const ln = [[ch ? 'at the negative plate: ' : 'anode (−), oxidation: ', ch ? rv(E.an) : E.an, C.plus], [ch ? 'at the positive plate: ' : 'cathode (+), reduction: ', ch ? rv(E.ca) : E.ca, C.minusC]];
            ln.forEach(([a, b, c], i) => { if (!live || tt > 0.6 + i * 1.6) s += tx(20, 478 + i * 24, a + b, { size: 15, weight: 700, color: c }); });
            if (E.all && (!live || tt > 3.8)) s += tx(20, 528, `overall: ${ch ? rv(E.all) : E.all}`, { size: 15, weight: 700, color: C.val });
            if (live) {
                const key = { dry: 'Zinc atoms leave the cup as Zn²⁺, giving electrons to the wire; at the carbon rod NH₄⁺ and MnO₂ take electrons, giving NH₃ and MnO(OH).', mercury: 'At the anode zinc takes OH⁻ and becomes ZnO, releasing water and electrons; at the cathode HgO takes the water and electrons back, giving mercury and OH⁻ again.', lead: ch ? 'Charging: the charger pushes electrons back; PbSO₄ on both plates turns back into Pb and PbO₂, and SO₄²⁻ and H⁺ return to the acid.' : 'SO₄²⁻ from the acid goes to both plates and turns them into white PbSO₄; H⁺ goes to the PbO₂ plate and becomes water, so the acid is used up.', nicd: ch ? 'Charging reverses both plates: CdO back to Cd, Ni(OH)₂ back to Ni(OH)₃.' : 'OH⁻ made at the nickel plate crosses to the cadmium plate, which becomes CdO and gives up electrons; water crosses back.', fuel: 'H₂ meets OH⁻ at the anode and becomes water, giving up electrons; at the cathode O₂ takes the electrons and water and becomes OH⁻, which crosses back to the anode.' }[k];
                wrap(key, 72).forEach((l, i) => { s += tx(20, 558 + i * 20, l, { size: 14 }); });
                s += tx(20, 622, E.note, { size: 12, color: C.pencil });
                if (k === 'lead' || k === 'nicd') s += chipRow(20, H - 40, [['charge', ch ? 'charging: tap to discharge' : 'discharging: tap to charge', ch]]);
            }
            return svgWrap(id, W, H, s, label || E.name);
        }
    });

    /* ---------------------------------------------------------------- tool: collision_view (Figs 3.6, 3.12) */
    F.register('collision_view', {
        title: 'Molecules meeting: the activated complex (H₂ + I₂ → 2HI) and the right orientation (CH₃Br + OH⁻)',
        use_when: 'NCERT Class 12 §3.4–3.5, Figs 3.6 and 3.12: old bonds break and new ones form through an unstable intermediate '
            + '(activated complex); a collision gives products only with enough energy and the proper orientation. Play brings the '
            + 'molecules together; tap the orientation.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['hi', 'orientation'], desc: 'Fig 3.6 (default) or Fig 3.12' },
            proper: { type: 'boolean', desc: 'orientation: OH⁻ approaches from the side away from Br (default true; a tap toggles)' },
            at: { type: 'number', min: 0, desc: 'Play time, s (0–6)' }
        },
        parts: 'molecules, complex, products',
        example: { view: 'hi' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => (p.at != null ? 6 : 0), label: 't' },
        tappable: p => p.view === 'orientation',
        act(p, a) { return a === 'orient' ? Object.assign({}, p, { proper: p.proper === false }) : null; },
        compute(p) { const v = p.view || 'hi'; return v === 'hi' ? { reaction: 'H₂ + I₂ → 2HI', via: 'H₂I₂ activated complex' } : { proper: p.proper !== false, products: p.proper !== false ? 'CH₃OH + Br⁻' : 'none: the molecules bounce apart' }; },
        readout(p) { if (p.at == null) return []; const f = this.compute(p); return (p.view || 'hi') === 'hi' ? [['bonds', 'H–H and I–I weaken while H–I bonds start to form'], ['the intermediate', 'the activated complex sits at the top of the energy barrier', 'note']] : [['orientation', f.proper ? 'proper: OH⁻ hits carbon on the side away from Br' : 'improper: OH⁻ hits the Br end'], ['result', f.products, f.proper ? 'good' : 'bad']]; },
        render(p, id, label) {
            const v = p.view || 'hi', live = p.at != null, t = live ? p.at : 6, W = 600, H = live ? 380 : 260;
            let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            const at = (x, y, el, r, c) => circle(x, y, r, c, '#374151', 1.2) + tx(x, y + 5, el, { size: 13, anchor: 'middle', weight: 700, color: el === 'I' || el === 'Br' ? '#FFFFFF' : BK.ink });
            if (v === 'hi') {
                const u = ease(lu(t, 0.5, 2.5)), w = ease(lu(t, 3, 5)), gap = lerp(90, 34, u), split = w;
                const Hx = 220, Ix = Hx + gap, y1 = 110, y2 = 190, dy = lerp(0, 40, split);
                s += line(Hx, y1 - dy, Hx, y2 + dy, '#374151', split > 0.5 ? 0 : 4 * (1 - u * 0.6)) + line(Ix, y1 - dy, Ix, y2 + dy, '#374151', split > 0.5 ? 0 : 4 * (1 - u * 0.6));
                if (u > 0.3) s += line(Hx, y1 - dy, Ix, y1 - dy, '#374151', 2 + 2 * split, split < 0.5 ? '4 4' : null) + line(Hx, y2 + dy, Ix, y2 + dy, '#374151', 2 + 2 * split, split < 0.5 ? '4 4' : null);
                s += `<g data-figpart="${id}:molecules">${at(Hx, y1 - dy, 'H', 14, '#FFFFFF')}${at(Hx, y2 + dy, 'H', 14, '#FFFFFF')}${at(Ix, y1 - dy, 'I', 22, '#7C3AED')}${at(Ix, y2 + dy, 'I', 22, '#7C3AED')}</g>`;
                s += tx(300, 40, u < 0.9 ? 'H₂ and I₂ approach' : split < 0.3 ? 'intermediate (activated complex): bonds half broken, half formed' : '2HI formed', { size: 16, anchor: 'middle', weight: 700, color: split < 0.3 && u >= 0.9 ? C.plus : BK.ink });
                if (!live) s = tx(60, 150, 'H–H + I–I  →  [H···I / H···I]  →  2 H–I', { size: 20 });
            } else {
                const pr = p.proper !== false, u = ease(lu(t, 0.5, 3)), r = pr ? ease(lu(t, 3, 5)) : 0, bounce = !pr && t > 3 ? ease(lu(t, 3, 5)) : 0;
                const cx = 330, cy = 170;
                s += `<g data-figpart="${id}:molecules">${line(cx, cy, cx + 60 + 80 * r, cy, '#374151', 3, r > 0.4 ? '4 4' : null)}${at(cx + 60 + 80 * r, cy, 'Br', 20, '#B45309')}`;
                [[-30, -40], [-30, 40], [-48, 0]].forEach(([dx, dy]) => { const fx = pr ? lerp(dx, -dx, r) : dx; s += line(cx, cy, cx + fx, cy + dy, '#374151', 2) + at(cx + fx, cy + dy, 'H', 11, '#FFFFFF'); });
                s += at(cx, cy, 'C', 15, '#374151').replace('fill:#374151;stroke', 'fill:#4B5563;stroke');
                const ox = pr ? lerp(120, cx - 60, u) - 0 : lerp(560, cx + 120, u) + bounce * 120, oy = cy;
                s += at(ox, oy, 'OH⁻', 18, '#F87171') + '</g>';
                if (pr && r > 0.4) s += line(ox + 18, oy, cx - 15, cy, '#374151', 3);
                s += tx(300, 40, pr ? (r > 0.9 ? 'CH₃OH + Br⁻: proper orientation gives products' : 'OH⁻ approaches carbon from the side away from Br') : (bounce > 0.2 ? 'Improper orientation: they bounce apart, no products' : 'OH⁻ approaches the Br end'), { size: 16, anchor: 'middle', weight: 700, color: pr ? C.green : C.plus });
                if (live) s += chipRow(20, H - 46, [['orient', pr ? 'proper orientation (tap: improper)' : 'improper orientation (tap: proper)', pr]]);
            }
            return svgWrap(id, W, H, s, label || (v === 'hi' ? 'Formation of HI through the intermediate' : 'Molecules with proper and improper orientation'));
        }
    });

    /* ---------------------------------------------------------------- tool: haloalkane (Figs 6.2, 6.3) */
    const SN2_SUB = [['Methyl', 30, 0], ['Ethyl 1°', 1, 1], ['Isopropyl 2°', 0.02, 2], ['tert-butyl 3°', 0, 3]];
    F.register('haloalkane', {
        title: 'SN2: hydroxide attacks from the back as the halide leaves (with inversion); bulky groups block it',
        use_when: 'NCERT Class 12 §6.7, Figs 6.2 and 6.3: in an SN2 reaction the nucleophile approaches the carbon from the side opposite '
            + 'the halogen; in one step the C–Nu bond forms as the C–X bond breaks, and the other three groups flip like an umbrella '
            + '(inversion). Methyl > 1° > 2° > 3° because the groups crowd the back side (relative rates 30 : 1 : 0.02 : 0).',
        subjects: ['Chemistry'],
        params: { view: { type: 'string', enum: ['sn2', 'steric'], desc: 'Fig 6.2 (default) or Fig 6.3' }, substrate: { type: 'number', min: 0, max: 3, desc: 'steric: 0 methyl … 3 tert-butyl (a tap)' }, at: { type: 'number', min: 0, desc: 'sn2: Play time, s (0–6)' } },
        parts: 'nucleophile, carbon, leaving, groups',
        example: { view: 'sn2' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => ((p.view || 'sn2') === 'sn2' && p.at != null ? 6 : 0), label: 't' },
        tappable: p => p.view === 'steric',
        act(p, a) { const [k, v] = a.split(':'); return k === 'sub' ? Object.assign({}, p, { substrate: +v }) : null; },
        compute(p) { if ((p.view || 'sn2') === 'steric') { const S = SN2_SUB[p.substrate || 0]; return { substrate: S[0], relative_rate: S[1], methyl_groups: S[2] }; } return { mechanism: 'one step, back-side attack, inversion' }; },
        readout(p) { if ((p.view || 'sn2') === 'steric') { const f = this.compute(p); return [[f.substrate, `relative SN2 rate ${f.relative_rate}`], ['why', f.methyl_groups ? `${f.methyl_groups} methyl group${f.methyl_groups > 1 ? 's' : ''} crowd the back of the carbon` : 'nothing in the way of the nucleophile', 'note']]; } return p.at == null ? [] : [['one step', 'the C–OH bond forms while the C–X bond breaks'], ['inversion', 'the three H flip over like an umbrella in the wind', 'note']]; },
        render(p, id, label) {
            const v = p.view || 'sn2', W = 600;
            if (v === 'sn2') {
                const live = p.at != null, t = live ? p.at : 3, u = ease(lu(t, 0.5, 2.6)), w = ease(lu(t, 2.6, 4.8)), H = live ? 320 : 220, cx = 300, cy = 120;
                let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
                const ox = lerp(80, cx - 70, u) + (w > 0 ? 0 : 0), xx = cx + 70 + 160 * w, flip = lerp(-1, 1, w);
                s += line(ox, cy, cx, cy, '#6B7280', 3, u < 0.95 ? '4 4' : null) + line(cx, cy, xx, cy, '#6B7280', 3, w > 0.1 ? '4 4' : null);
                [[0, -1], [0.87, 0.5], [-0.87, 0.5]].forEach(([a, b]) => { const hx = cx + 40 * flip * 0.6, hy = cy + 50 * a, hz = b; s += line(cx, cy, hx, cy + 46 * a + 14 * b, '#6B7280', 2.4) + circle(hx, cy + 46 * a + 14 * b, 10, '#F59E0B', '#374151', 1); });
                s += `<g data-figpart="${id}:carbon">${circle(cx, cy, 15, '#DC2626', '#374151', 1.2)}</g><g data-figpart="${id}:nucleophile">${circle(ox, cy, 16, '#B91C1C', '#374151', 1.2)}${tx(ox, cy + 38, 'OH⁻', { size: 15, anchor: 'middle' })}</g><g data-figpart="${id}:leaving">${circle(xx, cy, 20, '#22C55E', '#14532D', 1.2)}${tx(xx, cy + 42, 'X⁻', { size: 15, anchor: 'middle' })}</g>`;
                s += tx(300, 26, u < 1 ? 'OH⁻ approaches from the side opposite X' : w < 0.5 ? 'transition state: HO···C···X, the three H in a plane' : 'C–OH formed, X⁻ leaves: inverted', { size: 16, anchor: 'middle', weight: 700 });
                if (live) s += tx(20, 270, 'Red ball: the incoming OH⁻; green ball: the outgoing halide. Watch the three H flip.', { size: 14, color: C.pencil });
                return svgWrap(id, W, H, s, label || 'SN2: the incoming hydroxide and the outgoing halide');
            }
            const sel = p.substrate || 0, H = 300;
            let s = '';
            SN2_SUB.forEach(([n, r, m], i) => {
                const x0 = 20 + i * 145, cx = x0 + 80, cy = 130, on = sel === i;
                s += `<g data-figpart="${id}:groups" data-act="sub:${i}" tabindex="0" role="button" aria-label="${n}" style="cursor:pointer"><rect x="${x0}" y="40" width="138" height="200" rx="8" style="fill:${on ? 'rgba(255,190,40,.18)' : '#FFFFFF'};stroke:${on ? C.val : '#CBD5E1'}" stroke-width="${on ? 2.4 : 1}"/>`;
                s += arrowTo(x0 + 6, cy, x0 + 40, cy, BK.ink, 1.4, 8) + tx(x0 + 8, cy - 8, 'Nu:', { size: 13 }) + circle(cx, cy, 10, '#374151') + line(cx, cy, cx + 44, cy, '#374151', 2) + tx(cx + 50, cy + 5, 'X', { size: 15, weight: 700, color: '#0F766E' });
                for (let j = 0; j < 3; j++) { const a = [-2.1, 2.1, Math.PI][j], isMe = j < m, gx = cx + Math.cos(a) * 26, gy = cy + Math.sin(a) * 26; s += line(cx, cy, gx, gy, '#374151', 1.6) + (isMe ? `<ellipse cx="${num(gx + Math.cos(a) * 8, 1)}" cy="${num(gy + Math.sin(a) * 8, 1)}" rx="18" ry="14" style="fill:none;stroke:#0EA5E9" stroke-width="1.6"/>` + tx(gx + Math.cos(a) * 8, gy + Math.sin(a) * 8 + 4, 'CH₃', { size: 10, anchor: 'middle' }) : circle(gx, gy, 6, '#FFFFFF', '#374151', 1) + tx(gx, gy + 3, 'H', { size: 8, anchor: 'middle' })); }
                s += tx(cx - 10, 210, n, { size: 14, anchor: 'middle' }) + tx(cx - 10, 230, `(${r})`, { size: 14, anchor: 'middle', weight: 700, color: C.val }) + '</g>';
            });
            s += tx(20, 280, 'Relative SN2 rates in brackets: each methyl group crowds the back side where Nu must attack.', { size: 14, color: C.pencil });
            return svgWrap(id, W, H, s, label || 'Steric effects in the SN2 reaction');
        }
    });

    /* ---------------------------------------------------------------- tool: chirality (Figs 6.4–6.7) */
    // a tetrahedral carbon with four groups; the mirror image is reflected in x; turning it about the vertical axis shows
    // whether it can be laid on the original (superposable: achiral) or not (chiral)
    const CH_MOL = { propan2ol: { name: 'propan-2-ol', g: ['OH', 'H', 'CH₃', 'CH₃'], c: ['#EF4444', '#F3F4F6', '#22C55E', '#22C55E'] }, butan2ol: { name: 'butan-2-ol', g: ['CH₃', 'C₂H₅', 'OH', 'H'], c: ['#22C55E', '#3B82F6', '#EF4444', '#F3F4F6'] }, model: { name: 'a carbon with four different groups', g: ['a', 'b', 'c', 'd'], c: ['#C026D3', '#84CC16', '#1D4ED8', '#DC2626'] } };
    F.register('chirality', {
        title: 'Chirality: is the mirror image superposable on the molecule?',
        use_when: 'NCERT Class 12 §6.7, Figs 6.4–6.7: hands and feet are chiral (their mirror images cannot be laid on them), a cup or '
            + 'a glass is not. Propan-2-ol, with two identical CH₃ groups on the central carbon, gives a mirror image that turns '
            + 'into the original; butan-2-ol, with four different groups, does not: it is chiral and has two enantiomers. Turn the '
            + 'mirror image with the slider or press Play to rotate it 180°.',
        subjects: ['Chemistry'],
        params: {
            view: { type: 'string', enum: ['objects', 'propan2ol', 'butan2ol', 'model'], desc: 'Fig 6.4 objects (default), 6.5, 6.6, 6.7' },
            turn: { type: 'number', min: 0, max: 360, desc: 'turn of the mirror image about the vertical axis, degrees (a slider)' },
            at: { type: 'number', min: 0, desc: 'Play time, s (0–5): the mirror image turns 180°' }
        },
        parts: 'original, mirror, rotated, verdict',
        example: { view: 'objects' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) { return p.view && p.view !== 'objects' && p.turn != null ? [{ param: 'turn', label: 'turn the mirror image', min: 0, max: 360, step: 5, unit: '°' }] : []; },
        animate: { param: 'at', end: p => (p.at != null ? 5 : 0), label: 't' },
        compute(p) { const v = p.view || 'objects'; if (v === 'objects') return { chiral: ['hands', 'feet'], achiral: ['glass', 'ball'] }; const M = CH_MOL[v], chiral = new Set(M.g).size === 4; return { molecule: M.name, groups: M.g, chiral, superposable: !chiral }; },
        readout(p) { const v = p.view || 'objects'; if (v === 'objects') return []; const f = this.compute(p); return [['four groups on carbon', f.groups.join(', ')], ['mirror image', f.superposable ? 'turns into the original: superposable, achiral' : 'can never be laid on the original: chiral (two enantiomers)', f.chiral ? 'note' : 'good']]; },
        render(p, id, label) {
            const v = p.view || 'objects', W = 620;
            if (v === 'objects') {
                let s = `<rect x="10" y="10" width="600" height="300" rx="10" style="fill:#FFFFFF;stroke:#F59E0B" stroke-width="5"/>` + tx(310, 46, 'CHIRALITY', { size: 24, anchor: 'middle', weight: 700 }) + tx(310, 72, 'An object that cannot be superimposed on its mirror image is called chiral', { size: 14, anchor: 'middle' });
                const u = p.at != null ? ease(lu(p.at, 0.5, 3.5)) : 0;
                const hand = (x, y, fl, op = 1) => `<g transform="translate(${x} ${y}) scale(${fl} 1)" opacity="${op}"><path d="M-22,40 L-22,0 Q-22,-8 -16,-8 L-14,-40 Q-12,-46 -8,-40 L-6,-8 L-4,-48 Q-1,-54 2,-48 L4,-8 L6,-44 Q9,-50 12,-44 L12,-6 L16,-34 Q19,-40 22,-34 L22,8 Q22,40 0,44 Q-14,46 -22,40 Z M-22,10 L-40,-6 Q-46,-6 -42,2 L-22,30" style="fill:#111827"/></g>`;
                s += `<g data-figpart="${id}:original">${hand(110, 140, 1)}${hand(lerp(200, 110, u), 140, -1, u > 0 ? 0.55 : 1)}</g>` + line(155, 90, 155, 270, '#6B7280', 1.2, '4 4') + tx(155, 86, 'mirror', { size: 12, anchor: 'middle', color: C.pencil });
                s += `<path d="M380,100 Q376,150 400,170 L400,220 L385,230 H415 L400,220 L400,170 Q424,150 420,100 Z" style="fill:none;stroke:#111827" stroke-width="2.4"/><path transform="translate(${num(-100 * u, 1)} 0)" d="M480,100 Q476,150 500,170 L500,220 L485,230 H515 L500,220 L500,170 Q524,150 520,100 Z" style="fill:none;stroke:#111827" stroke-width="2.4"/>` + line(450, 90, 450, 270, '#6B7280', 1.2, '4 4');
                s += tx(155, 290, 'Chiral: non-superposable mirror images', { size: 14, anchor: 'middle', weight: 700 }) + tx(450, 290, 'Achiral: superposable mirror images', { size: 14, anchor: 'middle', weight: 700 });
                if (u > 0.95) s += tx(110, 250, 'thumbs on opposite sides: no match', { size: 13, anchor: 'middle', color: C.plus, weight: 700 }) + tx(400, 250, 'lies exactly on it: match', { size: 13, anchor: 'middle', color: C.green, weight: 700 });
                return svgWrap(id, W, 320, s, label || 'Some common examples of chiral and achiral objects');
            }
            const M = CH_MOL[v], live = p.at != null || p.turn != null, turn = p.at != null ? 180 * ease(lu(p.at, 0.5, 4.5)) : p.turn != null ? p.turn : 180, H = live ? 380 : 300;
            const dirs = [[0, 0, 1], [0.94, 0, -0.33], [-0.47, 0.82, -0.33], [-0.47, -0.82, -0.33]];   // tetrahedral, first up
            const mol = (cx, cy, mirror, ang) => {
                const V3 = labView(ang, 15, 70, cx, cy), items = [];
                dirs.forEach((d0, i) => { const d = mirror ? [-d0[0], d0[1], d0[2]] : d0, q = V3.scr(d); items.push({ z: q[2], s: line(cx, cy, q[0], q[1], '#6B7280', 4) + circle(q[0], q[1], M.g[i] === 'H' ? 12 : 20, M.c[i], '#374151', 1.2) + tx(q[0], q[1] + 5, M.g[i], { size: 12, anchor: 'middle', weight: 700, color: M.c[i] === '#1D4ED8' || M.c[i] === '#C026D3' ? '#FFFFFF' : BK.ink }) }); });
                items.push({ z: 0, s: circle(cx, cy, 14, '#D1D5DB', '#374151', 1.2) + tx(cx, cy + 5, 'C', { size: 12, anchor: 'middle', weight: 700 }) });
                return items.sort((a, b) => b.z - a.z).map(o => o.s).join('');
            };
            let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            s += `<g data-figpart="${id}:original">${mol(110, 150, false, 30)}</g>` + tx(110, 260, `${M.name}`, { size: 14, anchor: 'middle' }) + tx(110, 280, '(A) original', { size: 13, anchor: 'middle', color: C.pencil });
            s += line(215, 50, 215, 260, '#6B7280', 1.2, '5 4') + tx(215, 44, 'mirror', { size: 13, anchor: 'middle', color: C.pencil });
            s += `<g data-figpart="${id}:mirror">${mol(320, 150, true, -30)}</g>` + tx(320, 280, '(B) mirror image', { size: 13, anchor: 'middle', color: C.pencil });
            s += `<g data-figpart="${id}:rotated">${mol(510, 150, true, -30 + turn)}</g>` + tx(510, 280, `(C) B turned ${Math.round(turn)}°`, { size: 13, anchor: 'middle', color: C.pencil });
            const chiral = new Set(M.g).size === 4, match = !chiral && Math.abs(((turn % 360) + 360) % 360 - 180) < 8;
            if (live) s += `<g data-figpart="${id}:verdict">${tx(20, 330, chiral ? 'However B is turned it never matches A: chiral, A and B are enantiomers.' : match ? 'Turned 180°, B lies exactly on A: superposable, so achiral.' : 'Keep turning B: at 180° it matches A.', { size: 16, weight: 700, color: chiral ? C.plus : match ? C.green : BK.ink })}${tx(20, 354, chiral ? 'The central carbon carries four different groups (a stereocentre).' : 'Two of the groups on carbon are the same (two CH₃).', { size: 14, color: C.pencil })}</g>`;
            return svgWrap(id, W, H, s, label || `${M.name} and its mirror image`);
        }
    });

    /* ---------------------------------------------------------------- tool: carbonyl (Figs 7.1, 8.1, 8.2) */
    F.register('carbonyl', {
        title: 'Bond parameters of methanol, phenol and methoxymethane; the carbonyl π bond; nucleophilic addition',
        use_when: 'NCERT Class 12 Figs 7.1, 8.1, 8.2: C–O 142 pm and C–O–H 108.9° in methanol, C–O 136 pm in phenol (partial double-bond '
            + 'character), C–O–C 111.7° in methoxymethane; the carbonyl carbon is sp², σ bonds in a plane at 120°, the π bond from '
            + 'side-by-side p orbitals above and below it, polarised C^δ+=O^δ−; a nucleophile attacks that carbon, the π electrons go '
            + 'to oxygen (tetrahedral alkoxide), and H⁺ completes the addition. Play runs the steps.',
        subjects: ['Chemistry'],
        params: { view: { type: 'string', enum: ['bond_params', 'orbitals', 'addition'], desc: 'Fig 7.1, 8.1 (default), 8.2' }, selected: { type: 'string', enum: ['methanol', 'phenol', 'ether'], desc: 'bond_params: one to explain (a tap)' }, at: { type: 'number', min: 0, desc: 'Play time, s (0–6)' } },
        parts: 'sigma, pi, nucleophile, alkoxide, product, methanol, phenol, ether',
        example: { view: 'orbitals' },
        validate(p) { return checkParams(this.params, p); },
        animate: { param: 'at', end: p => ((p.view || 'orbitals') !== 'bond_params' && p.at != null ? 6 : 0), label: 't' },
        tappable: p => p.view === 'bond_params',
        act(p, a) { const [k, v] = a.split(':'); return k === 'mol' ? Object.assign({}, p, { selected: p.selected === v ? undefined : v }) : null; },
        compute(p) { const v = p.view || 'orbitals'; return v === 'bond_params' ? { methanol: { CO_pm: 142, angle: 108.9 }, phenol: { CO_pm: 136, angle: 109 }, ether: { CO_pm: 141, angle: 111.7 } } : v === 'orbitals' ? { carbon: 'sp²', angle: 120, bonds: '1 σ + 1 π' } : { steps: ['Nu⁻ attacks the δ+ carbon', 'tetrahedral alkoxide', 'H⁺ adds to O'] }; },
        readout(p) {
            const v = p.view || 'orbitals';
            if (v === 'bond_params') { const W2 = { methanol: 'C–O 142 pm; C–O–H 108.9°, a little less than 109.5° (lone pairs on O push)', phenol: 'C–O 136 pm, shorter than in methanol: the O lone pair is partly shared with the ring (partial double bond) and C is sp²', ether: 'C–O–C 111.7°, larger than tetrahedral: the two bulky CH₃ groups push apart' }; return p.selected ? [[p.selected, W2[p.selected], 'note']] : [['tap a molecule', 'see why its numbers differ']]; }
            if (p.at == null) return [];
            return v === 'orbitals' ? [['carbonyl carbon', 'sp²: three σ bonds in a plane at 120°'], ['π bond', 'its unhybridised p overlaps oxygen\'s p above and below the plane'], ['polar', 'O pulls the electrons: C^δ+ = O^δ−', 'note']] : [['step 1 (slow)', 'Nu attacks the δ+ carbon, perpendicular to the plane; the π electrons move onto O'], ['step 2 (fast)', 'the alkoxide O⁻ takes H⁺: the addition product']];
        },
        render(p, id, label) {
            const v = p.view || 'orbitals', live = p.at != null, t = live ? p.at : 6, W = 600;
            if (v === 'bond_params') {
                const sel = p.selected, H = 260;
                let s = '';
                const box = (k, x, inner, name) => `<g data-figpart="${id}:${k}" data-act="mol:${k}" tabindex="0" role="button" aria-label="${name}" style="cursor:pointer"><rect x="${x}" y="20" width="190" height="200" rx="8" style="fill:${sel === k ? 'rgba(255,190,40,.18)' : '#FFFFFF'};stroke:${sel === k ? C.val : '#CBD5E1'}" stroke-width="${sel === k ? 2.4 : 1}"/>${inner}${tx(x + 95, 205, name, { size: 15, anchor: 'middle', weight: 700 })}</g>`;
                s += box('methanol', 6, `${tx(60, 120, 'H₃C', { size: 18 })}${line(96, 112, 130, 92, BK.ink, 2)}${tx(134, 92, 'Ö', { size: 20, color: '#BE185D', weight: 700 })}${line(150, 90, 170, 110, BK.ink, 2)}${tx(172, 120, 'H', { size: 18 })}${tx(100, 70, '142 pm', { size: 14, color: C.val, weight: 700 })}${tx(118, 150, '108.9°', { size: 14, color: C.val, weight: 700 })}`, 'Methanol');
                s += box('phenol', 204, `<path d="M240,110 l14,-24 h28 l14,24 l-14,24 h-28 Z" style="fill:none;stroke:${BK.ink}" stroke-width="2"/>${circle(268, 110, 12, 'none', BK.ink, 1.2)}${line(296, 110, 320, 96, BK.ink, 2)}${tx(322, 96, 'Ö', { size: 20, color: '#BE185D', weight: 700 })}${line(338, 92, 356, 80, BK.ink, 2)}${tx(356, 78, 'H', { size: 18 })}${tx(300, 140, '136 pm', { size: 14, color: C.val, weight: 700 })}${tx(330, 62, '109°', { size: 14, color: C.val, weight: 700 })}`, 'Phenol');
                s += box('ether', 402, `${tx(420, 120, 'H₃C', { size: 18 })}${line(456, 112, 488, 92, BK.ink, 2)}${tx(492, 92, 'Ö', { size: 20, color: '#BE185D', weight: 700 })}${line(508, 92, 540, 112, BK.ink, 2)}${tx(542, 120, 'CH₃', { size: 18 })}${tx(470, 70, '141 pm', { size: 14, color: C.val, weight: 700 })}${tx(498, 150, '111.7°', { size: 14, color: C.val, weight: 700 })}`, 'Methoxymethane');
                return svgWrap(id, W, H, s, label || 'Structures of methanol, phenol and methoxymethane');
            }
            if (v === 'orbitals') {
                const u = ease(lu(t, 0.5, 2.5)), w = ease(lu(t, 2.8, 4.8)), H = live ? 380 : 300, cx = 230, ox = 380, cy = 160;
                let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
                s += `<path d="M90,${cy + 40} L170,${cy - 40} H520 L440,${cy + 40} Z" style="fill:#FEF9C3;stroke:#A16207"/>`;
                s += `<g data-figpart="${id}:sigma">${line(cx, cy, ox, cy, BK.ink, 3)}${line(cx, cy, cx - 60, cy - 30, BK.ink, 3)}${line(cx, cy, cx - 60, cy + 30, BK.ink, 3)}${tx(cx - 72, cy - 34, 'R', { size: 16 })}${tx(cx - 72, cy + 42, 'R′', { size: 16 })}${tx((cx + ox) / 2, cy - 8, 'σ', { size: 16, anchor: 'middle', color: C.plus, weight: 700 })}</g>`;
                s += tx(cx - 4, cy + 26, 'C', { size: 18, weight: 700 }) + tx(ox + 4, cy + 26, 'O', { size: 18, weight: 700, color: '#BE185D' }) + tx(cx - 50, cy + 6, '120°', { size: 13, color: C.val });
                const lob = (x, up) => `<path d="${lobePath(x, cy, up ? -Math.PI / 2 : Math.PI / 2, 70, 18)}" style="fill:${up ? 'rgba(124,58,237,.6)' : 'rgba(124,58,237,.35)'};stroke:#4C1D95"/>`;
                s += `<g data-figpart="${id}:pi">${lob(cx, true)}${lob(cx, false)}${lob(ox, true)}${lob(ox, false)}`;
                if (w > 0) s += `<path d="M${cx},${cy - 50} Q${(cx + ox) / 2},${cy - 50 - 30 * w} ${ox},${cy - 50}" style="fill:none;stroke:#4C1D95" stroke-width="${num(14 * w, 1)}" opacity=".45"/><path d="M${cx},${cy + 50} Q${(cx + ox) / 2},${cy + 50 + 30 * w} ${ox},${cy + 50}" style="fill:none;stroke:#4C1D95" stroke-width="${num(14 * w, 1)}" opacity=".3"/>` + tx((cx + ox) / 2, cy - 74 - 20 * w, 'π bond', { size: 15, anchor: 'middle', weight: 700, color: '#4C1D95' });
                s += '</g>';
                if (t > 5) s += tx(cx - 20, cy - 74, 'δ+', { size: 16, color: C.plus, weight: 700 }) + tx(ox + 18, cy - 74, 'δ−', { size: 16, color: C.minusC, weight: 700 });
                if (live) s += tx(20, 320, w < 0.2 ? 'C is sp²: its three σ bonds lie in one plane, 120° apart.' : t < 5 ? 'The p orbitals left on C and O overlap side by side: a π bond above and below the plane.' : 'O is more electronegative: the C=O bond is polar, C^δ+ = O^δ−.', { size: 15, weight: 700 }) + tx(20, 344, 'This is why nucleophiles attack the carbonyl carbon (Fig 8.2).', { size: 13, color: C.pencil });
                return svgWrap(id, W, H, s, label || 'Orbital diagram for the formation of the carbonyl group');
            }
            const H = live ? 380 : 320, u = ease(lu(t, 0.5, 2.5)), w = ease(lu(t, 3.2, 5));
            let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            const plane = (x, y) => `<path d="M${x},${y + 30} L${x + 30},${y - 30} H${x + 160} L${x + 130},${y + 30} Z" style="fill:#FFFFFF;stroke:${BK.ink}"/>`;
            s += plane(40, 110) + tx(90, 115, 'a', { size: 14 }) + tx(80, 135, 'b', { size: 14 }) + tx(120, 120, 'C=O', { size: 18, weight: 700 }) + tx(120, 92, 'δ+', { size: 13, color: C.plus }) + tx(150, 92, 'δ−', { size: 13, color: C.minusC }) + tx(110, 170, 'Planar (sp²)', { size: 14, anchor: 'middle' });
            const nuY = lerp(20, 80, u);
            s += `<g data-figpart="${id}:nucleophile">${tx(150, nuY, 'Nu⁻', { size: 17, weight: 700, color: '#7C3AED' })}${u < 0.95 ? `<path d="M150,${nuY + 6} Q120,${nuY + 30} 128,${nuY + 46}" style="fill:none;stroke:#7C3AED" stroke-width="1.8"/>` : ''}</g>`;
            if (u > 0.9) s += `<g data-figpart="${id}:alkoxide">${plane(250, 230)}${tx(290, 235, 'a', { size: 14 })}${tx(282, 255, 'b', { size: 14 })}${tx(320, 238, 'C–O⁻', { size: 18, weight: 700 })}${tx(320, 196, 'Nu', { size: 15, weight: 700, color: '#7C3AED' })}${line(326, 200, 326, 222, BK.ink, 1.6)}${tx(320, 290, 'Tetrahedral intermediate (sp³)', { size: 14, anchor: 'middle' })}</g>` + arrowTo(200, 150, 250, 210, BK.ink, 1.6, 9) + tx(170, 190, 'slow, step 1', { size: 13 });
            if (w > 0.05) s += `<g data-figpart="${id}:product" opacity="${num(w, 2)}">${plane(420, 110)}${tx(470, 115, 'a', { size: 14 })}${tx(462, 135, 'b', { size: 14 })}${tx(500, 118, 'C–OH', { size: 18, weight: 700 })}${tx(500, 78, 'Nu', { size: 15, weight: 700, color: '#7C3AED' })}${line(506, 82, 506, 100, BK.ink, 1.6)}${tx(500, 170, 'Addition product', { size: 14, anchor: 'middle' })}</g>` + arrowTo(400, 220, 450, 160, BK.ink, 1.6, 9) + tx(420, 220, 'H⁺, fast', { size: 13 });
            if (live) s += tx(20, 340, u < 0.9 ? 'Step 1: the nucleophile attacks the δ+ carbon from above the plane.' : w < 0.5 ? 'The π electrons move onto oxygen: a tetrahedral alkoxide (C now sp³).' : 'Step 2: O⁻ picks up H⁺: the addition product.', { size: 15, weight: 700 });
            return svgWrap(id, W, H, s, label || 'Nucleophilic attack on carbonyl carbon');
        }
    });

    /* ---------------------------------------------------------------- tool: conductivity (Figs 2.4, 2.5) */
    // KCl at 298 K (Table 2.3): Λm 141.0, 129.0, 111.3 S cm² mol⁻¹ at 0.01, 0.1, 1 M; Λm° 150.0. Λm is interpolated in √c,
    // κ = c Λm / 1000 (S cm⁻¹), R = G*/κ with G* = l/A. The bridge: R₃ = R₄ = 100 Ω, so balance is R₁ = R₂.
    const BR_SWEEP = [2.5, 7];             // bridge Play: when the knob turns
    const KCL_PTS = [[0, 150.0], [0.1, 141.0], [Math.sqrt(0.1), 129.0], [1, 111.3]];
    function kclLm(c) { const x = Math.sqrt(c); for (let i = 1; i < KCL_PTS.length; i++) if (x <= KCL_PTS[i][0]) { const [x0, y0] = KCL_PTS[i - 1], [x1, y1] = KCL_PTS[i]; return y0 + (y1 - y0) * (x - x0) / (x1 - x0); } return 111.3; }
    function condFacts(p) {
        const c = p.c != null ? p.c : 0.1, l = p.l != null ? p.l : 1, A = p.A != null ? p.A : 1, Lm = kclLm(c), kappa = c * Lm / 1000, G = l / A, R = G / kappa;
        const out = { c_M: c, molar_conductivity: +Lm.toFixed(1), kappa_S_per_cm: +kappa.toPrecision(3), cell_constant_per_cm: +G.toFixed(3), R_ohm: +R.toPrecision(4) };
        if ((p.view || 'cell') === 'bridge') { const R3 = 100, R4 = 100, need = R * R3 / R4, R0 = p.R1 != null ? p.R1 : 50;
            // Play turns the knob: R₁ moves (on a log scale) from the slider's value to the balance point
            const R1 = p.at == null ? R0 : +Math.exp(Math.log(R0) + (Math.log(need) - Math.log(R0)) * ease(lu(p.at, BR_SWEEP[0], BR_SWEEP[1]))).toPrecision(4); Object.assign(out, { R1, R3, R4, balance_R1: +need.toPrecision(4), off: +((R1 * R4 / R3 - R) / R).toFixed(3), balanced: Math.abs(R1 * R4 / R3 - R) / R < 0.03 }); }
        return out;
    }
    F.register('conductivity', {
        title: 'Measuring the conductivity of a solution: the conductivity cell and the AC bridge',
        use_when: 'NCERT Class 12 §2.4, Figs 2.4 and 2.5: ions carry the current in a solution; alternating current is used so that '
            + 'electrode reactions do not change the solution; the solution between electrodes of area A a distance l apart has '
            + 'R = l/(κA), so κ = G*/R with the cell constant G* = l/A (found with KCl of known κ, Table 2.3). The cell is one arm of '
            + 'a Wheatstone bridge: adjust R₁ until the detector is silent, then R₂ = R₁R₄/R₃. Slide the concentration, l, A or R₁.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            view: { type: 'string', enum: ['cell', 'bridge'], desc: 'Fig 2.4 (default) or Fig 2.5' },
            design: { type: 'string', enum: ['tube', 'dip'], desc: 'cell: the two designs in the book (a tap)' },
            c: { type: 'number', min: 0.001, max: 1, desc: 'KCl concentration, mol L⁻¹ (a slider)' },
            l: { type: 'number', min: 0.5, max: 2, desc: 'cell: distance between the electrodes, cm (a slider)' },
            A: { type: 'number', min: 0.5, max: 2, desc: 'cell: electrode area, cm² (a slider)' },
            R1: { type: 'number', min: 1, max: 1000, desc: 'bridge: the adjustable resistance, Ω (a slider)' },
            at: { type: 'number', min: 0, desc: 'Play time, s (0–8): the alternating current' }
        },
        parts: 'electrodes, solution, ions, meter, detector, R1, R2, R3, R4',
        example: { view: 'cell' },
        validate(p) { return checkParams(this.params, p); },
        controls(p) {
            const c = [];
            if (p.c != null) c.push({ param: 'c', label: 'KCl concentration', min: 0.001, max: 1, step: 0.001, unit: 'M', digits: 3 });
            if ((p.view || 'cell') === 'cell') { if (p.l != null) c.push({ param: 'l', label: 'distance l', min: 0.5, max: 2, step: 0.1, unit: 'cm' }); if (p.A != null) c.push({ param: 'A', label: 'area A', min: 0.5, max: 2, step: 0.1, unit: 'cm²' }); }
            else if (p.R1 != null) c.push({ param: 'R1', label: 'R₁ (adjust to balance)', min: 1, max: 1000, step: 1, unit: 'Ω' });
            return c;
        },
        animate: { param: 'at', end: p => (p.at == null ? 0 : (p.view || 'cell') === 'bridge' ? 10 : 8), label: 't' },
        tappable: p => (p.view || 'cell') === 'cell',
        act(p, a) { const [k, v] = a.split(':'); return k === 'design' ? Object.assign({}, p, { design: v }) : null; },
        compute: condFacts,
        readout(p) {
            const f = condFacts(p);
            if ((p.view || 'cell') === 'cell') return [['κ of KCl (Table 2.3)', `${num(f.kappa_S_per_cm, 4)} S cm⁻¹ (Λm ${num(f.molar_conductivity, 1)})`], ['cell constant G* = l/A', `${num(f.cell_constant_per_cm, 2)} cm⁻¹`], ['resistance R = G*/κ', `${num(f.R_ohm, 1)} Ω`]];
            return [['R₁ R₄ / R₃', `${num(f.R1, 0)} × 100 / 100 = ${num(f.R1, 0)} Ω`], ['the cell (R₂)', `${num(f.R_ohm, 1)} Ω`], ['detector', f.balanced ? 'silent: balanced, so R₂ = R₁R₄/R₃' : f.off > 0 ? 'sounding: R₁ too large' : 'sounding: R₁ too small', f.balanced ? 'good' : 'bad']].concat(f.balanced ? [['so κ = G*/R₂', `${num(f.kappa_S_per_cm, 4)} S cm⁻¹`]] : []);
        },
        render(p, id, label) {
            const f = condFacts(p), live = p.at != null || p.c != null, t = p.at || 0, W = 600;
            const nI = Math.round(clamp(6 + 4 * Math.log10(f.c_M / 0.01), 2, 14)), pol = Math.sin(t * Math.PI) >= 0 ? 1 : -1, sw = Math.sin(t * Math.PI);
            if ((p.view || 'cell') === 'cell') {
                const dip = p.design === 'dip', H = live ? 470 : 360, gap = 70 + 110 * (f.cell_constant_per_cm * 0 + (p.l != null ? p.l : 1)) / 2, eh = 50 * Math.sqrt(p.A != null ? p.A : 1);
                let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
                const cx = 240, cy = 200, xL = cx - gap / 2, xR = cx + gap / 2;
                if (dip) s += `<rect x="${cx - 110}" y="110" width="220" height="200" rx="14" style="fill:rgba(253,230,138,.6);stroke:#374151" stroke-width="2"/>`;
                else s += `<rect x="${cx - 160}" y="140" width="320" height="120" rx="60" style="fill:rgba(150,210,245,.6);stroke:#374151" stroke-width="2"/><rect x="${cx - 175}" y="80" width="22" height="130" style="fill:none;stroke:#374151"/><rect x="${cx + 153}" y="80" width="22" height="130" style="fill:none;stroke:#374151"/>`;
                s += `<g data-figpart="${id}:electrodes"><rect x="${num(xL - 5, 1)}" y="${num(cy - eh / 2, 1)}" width="10" height="${num(eh, 1)}" style="fill:#9CA3AF;stroke:#111827"/><rect x="${num(xR - 5, 1)}" y="${num(cy - eh / 2, 1)}" width="10" height="${num(eh, 1)}" style="fill:#9CA3AF;stroke:#111827"/></g>`;
                if (live && p.at != null) s += tx(xL, cy - eh / 2 - 10, pol > 0 ? '+' : '−', { size: 20, anchor: 'middle', weight: 700, color: pol > 0 ? C.plus : C.minusC }) + tx(xR, cy - eh / 2 - 10, pol > 0 ? '−' : '+', { size: 20, anchor: 'middle', weight: 700, color: pol > 0 ? C.minusC : C.plus });
                // ions between the plates drift towards the opposite charge and turn back as the AC flips
                const R2 = rnd(13); let io = '';
                for (let k = 0; k < nI; k++) { const x0 = xL + 14 + R2() * (gap - 28), y0 = cy - 40 + R2() * 80, cat = k % 2 === 0, dx = (p.at != null ? sw * 14 : 0) * (cat ? 1 : -1);
                    io += circle(x0 + dx, y0, 7, cat ? '#C4B5FD' : '#86EFAC', '#374151', 0.8) + tx(x0 + dx, y0 + 3, cat ? 'K⁺' : 'Cl⁻', { size: 7, anchor: 'middle', weight: 700 }); }
                s += `<g data-figpart="${id}:ions">${io}</g>`;
                s += dblArrow(xL, cy + eh / 2 + 18, xR, cy + eh / 2 + 18, BK.ink, 1.2) + tx(cx, cy + eh / 2 + 36, `l = ${num(p.l != null ? p.l : 1, 1)} cm`, { size: 14, anchor: 'middle' }) + tx(xR + 14, cy + eh / 2 - 4, `A = ${num(p.A != null ? p.A : 1, 1)} cm²`, { size: 13 });
                s += kit.wire([[xL, cy - eh / 2], [xL, 50], [cx - 40, 50]]) + kit.wire([[xR, cy - eh / 2], [xR, 50], [cx + 40, 50]]);
                s += `<g data-figpart="${id}:meter">${circle(cx, 50, 26, '#FFFFFF', '#374151', 1.6)}${tx(cx, 46, '~', { size: 18, anchor: 'middle' })}${tx(cx, 62, 'AC', { size: 11, anchor: 'middle' })}</g>` + tx(cx + 34, 30, `R = ${num(f.R_ohm, 1)} Ω`, { size: 16, weight: 700, color: C.val });
                s += tx(cx, dip ? 330 : 290, dip ? 'dip-type cell: two Pt plates on a glass support' : 'cell with two platinised Pt electrodes', { size: 14, anchor: 'middle', color: C.pencil });
                if (live) {
                    s += tx(20, 372, `κ = ${num(f.kappa_S_per_cm, 4)} S cm⁻¹ (KCl ${num(f.c_M, 3)} M),  G* = l/A = ${num(f.cell_constant_per_cm, 2)} cm⁻¹`, { size: 15, weight: 700 });
                    s += tx(20, 396, 'R = G*/κ: farther plates or smaller area → larger R; more ions → smaller R.', { size: 14 });
                    s += tx(20, 418, 'AC: the plates swap sign many times a second, so ions only shuttle and nothing is electrolysed.', { size: 13, color: C.pencil });
                    s += chipRow(20, H - 40, [['design:tube', 'tube cell', !dip], ['design:dip', 'dip cell', dip]]);
                }
                return svgWrap(id, W, H, s, label || 'Two different types of conductivity cells');
            }
            // the bridge, told as a story: AC splits into two paths, each middle point sits at some potential, current
            // crosses the detector while they differ (a tone), turning R₁ brings them level, silence gives R₂ and then κ
            const H = live ? 620 : 470, T = [300, 70], Lp = [130, 230], Rp = [470, 230], B = [300, 390], R1 = f.R1, R2 = f.R_ohm, play = p.at != null;
            const VL = 100 / (R2 + 100), VR = 100 / (R1 + 100), dV = VL - VR, amp = clamp(Math.abs(dV) * 2.5, 0, 1), quiet = f.balanced;
            const IL = 1 / (R2 + 100), IR = 1 / (R1 + 100), Im = Math.max(IL, IR), ac = play ? Math.sin(t * Math.PI * 1.5) : 0;
            const along = (pts, u) => { const L = []; let tot = 0; for (let k = 1; k < pts.length; k++) { const d = Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]); L.push(d); tot += d; }
                let r = ((u % 1) + 1) % 1 * tot; for (let k = 0; k < L.length; k++) { if (r <= L[k]) { const q = r / L[k]; return [pts[k][0] + (pts[k + 1][0] - pts[k][0]) * q, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * q]; } r -= L[k]; } return pts[pts.length - 1]; };
            // charges in a wire surge back and forth with the AC; the swing is bigger where more current flows
            const surge = (pts, n, a, col) => { let g = ''; for (let k = 0; k < n; k++) { const [x, y] = along(pts, (k + 0.5) / n + a * ac * 0.45 / n); g += circle(x, y, 4, col, '#92400E', 0.6); } return g; };
            let s = live ? `<rect width="${W}" height="${H}" style="fill:${EQ.pale}"/>` : '';
            s += LS_DRAW.resistor({ x1: T[0], y1: T[1], x2: Rp[0], y2: Rp[1], text: `R₁ ${live ? num(R1, 0) + ' Ω' : ''}`, dx: 66, dy: 12 }) + LS_DRAW.resistor({ x1: Rp[0], y1: Rp[1], x2: B[0], y2: B[1], text: 'R₃ 100 Ω', dx: 44, dy: 10 }) + LS_DRAW.resistor({ x1: Lp[0], y1: Lp[1], x2: B[0], y2: B[1], text: 'R₄ 100 Ω', dx: -44, dy: 10 });
            s += `<g data-figpart="${id}:R1">${arrowTo(352, 196, 414, 120, C.val, 2, 9)}${tx(418, 112, 'turn me', { size: 12, color: C.val, weight: 700 })}</g>`;
            // the conductivity cell itself is the fourth arm, R₂: two Pt plates in the solution, ions shuttling with the AC
            const cx0 = 182, cy0 = 128;
            let cell = kit.wire([T, [228, 112], [228, 124]]) + kit.wire([[204, 124], [204, 112], [168, 112], Lp]);
            cell += `<rect x="${cx0}" y="${cy0}" width="68" height="50" rx="6" style="fill:rgba(150,210,245,.6);stroke:#374151" stroke-width="1.4"/><rect x="200" y="122" width="8" height="46" style="fill:#9CA3AF;stroke:#111827"/><rect x="224" y="122" width="8" height="46" style="fill:#9CA3AF;stroke:#111827"/>`;
            const RI = rnd(21); for (let k = 0; k < 4; k++) { const cat = k % 2 === 0, x = 212 + RI() * 8 + (play ? ac * 5 * (cat ? 1 : -1) : 0), y = 136 + k * 9; cell += circle(x, y, 3.6, cat ? '#C4B5FD' : '#86EFAC', '#374151', 0.6); }
            s += `<g data-figpart="${id}:R2">${cell}${tx(cx0 + 34, 196, 'cell = R₂', { size: 13, anchor: 'middle', weight: 700, color: '#6D28D9' })}${tx(cx0 + 34, 210, live ? `(${num(f.c_M, 3)} M KCl)` : '', { size: 11, anchor: 'middle', color: C.pencil })}</g>`;
            // the detector across the middle: headphones that sound while the two middle points differ
            s += line(Lp[0], Lp[1], 278, 230, '#1F2937', 2) + line(322, 230, Rp[0], Rp[1], '#1F2937', 2);
            s += `<g data-figpart="${id}:detector">${circle(300, 230, 22, quiet ? '#DCFCE7' : '#FFFFFF', BK.ink, 1.4)}<path d="M290,236 v-6 a10,10 0 0 1 20,0 v6" style="fill:none;stroke:${BK.ink}" stroke-width="2"/><rect x="287" y="233" width="6" height="9" rx="2" style="fill:${BK.ink}"/><rect x="307" y="233" width="6" height="9" rx="2" style="fill:${BK.ink}"/>`;
            if (live && amp > 0.03) for (let k = 1; k <= 3; k++) { const o = num(Math.min(1, amp * 1.6) * (1 - k * 0.22) * (play ? 0.6 + 0.4 * Math.abs(ac) : 1), 2);
                s += `<path d="M${322 + k * 7},${220 - k * 4} q${5 + k * 2},${10 + k * 4} 0,${20 + k * 8}" style="fill:none;stroke:${C.plus}" stroke-width="2" opacity="${o}"/><path d="M${278 - k * 7},${220 - k * 4} q${-5 - k * 2},${10 + k * 4} 0,${20 + k * 8}" style="fill:none;stroke:${C.plus}" stroke-width="2" opacity="${o}"/>`; }
            s += tx(300, 272, !live ? 'detector' : quiet ? 'silent' : amp > 0.5 ? 'loud tone' : 'faint tone', { size: 13, anchor: 'middle', weight: 700, color: !live ? BK.ink : quiet ? C.green : C.plus }) + '</g>';
            s += kit.wire([B, [300, 420], [282, 420]]) + kit.wire([T, [300, 40], [575, 40], [575, 420], [318, 420]]) + `${circle(300, 420, 16, '#FFFFFF', '#374151', 1.4)}${tx(300, 425, '~', { size: 16, anchor: 'middle' })}` + tx(300, 452, 'AC source (550–5000 Hz)', { size: 13, anchor: 'middle' });
            if (live) {
                // the potential of each middle point, as a gauge: equal gauges mean nothing crosses the detector
                const gauge = (x, v, name, jx) => `<g data-figpart="${id}:potential">${kit.wire([[jx, 230], [x + (x < 300 ? 18 : -18), 230]]).replace(/stroke-width="[^"]*"/, 'stroke-width="0.8" stroke-dasharray="3 3"')}<rect x="${x - 9}" y="170" width="18" height="120" rx="3" style="fill:#FFFFFF;stroke:#374151"/><rect x="${x - 9}" y="${num(290 - 120 * v, 1)}" width="18" height="${num(120 * v, 1)}" rx="3" style="fill:${quiet ? '#86EFAC' : '#FCD34D'}"/>${tx(x, 162, name, { size: 12, anchor: 'middle', weight: 700 })}${tx(x, 306, `${num(v, 2)} V₀`, { size: 12, anchor: 'middle', color: C.val, weight: 700 })}</g>`;
                s += gauge(40, VL, 'left', Lp[0]) + gauge(540, VR, 'right', Rp[0]);
                s += tx(300, 296, quiet ? 'left = right: nothing crosses' : `left ${dV > 0 ? '>' : '<'} right: current crosses`, { size: 12, anchor: 'middle', color: C.pencil });
                if (play) {
                    // why the charges go to and fro: the source keeps swapping its direction (and the ions in the cell only shuttle)
                    const dir = ac >= 0 ? 1 : -1;
                    s += `<g data-figpart="${id}:ac">${arrowTo(dir > 0 ? 160 : 220, 402, dir > 0 ? 220 : 160, 402, C.val, 2, 8)}${tx(190, 392, dir > 0 ? 'this way…' : '…now back', { size: 12, anchor: 'middle', weight: 700, color: C.val })}${tx(190, 418, 'the AC flips direction', { size: 11, anchor: 'middle', color: C.pencil })}${tx(140, 432, 'hundreds of times a second', { size: 11, anchor: 'middle', color: C.pencil })}</g>`;
                    const nL = Math.max(2, Math.round(7 * IL / Im)), nR = Math.max(2, Math.round(7 * IR / Im));
                    s += `<g data-figpart="${id}:current">${surge([T, [228, 112], [168, 112], Lp, B], 8, IL / Im, '#FBBF24')}${surge([T, Rp, B], 8, IR / Im, '#FBBF24')}${surge([B, [300, 420]], 1, 1, '#FBBF24')}`;
                    if (!quiet) s += surge([[154, 230], [276, 230]], 3, amp * Math.sign(dV), '#F97316') + surge([[324, 230], [446, 230]], 3, amp * Math.sign(dV), '#F97316');
                    s += '</g>';
                }
                // the R₁ scale: where the knob is and where the silence is
                const sx = r => 60 + 480 * Math.log10(clamp(r, 1, 1000)) / 3;
                s += `<g data-figpart="${id}:scale">${line(60, 584, 540, 584, '#374151', 1.6)}`;
                [1, 10, 100, 1000].forEach(r => { s += line(sx(r), 579, sx(r), 589, '#374151', 1.2) + tx(sx(r), 604, `${r}`, { size: 11, anchor: 'middle', color: C.pencil }); });
                s += `<rect x="${num(sx(R2 * 0.97), 1)}" y="576" width="${num(sx(R2 * 1.03) - sx(R2 * 0.97), 1)}" height="16" style="fill:#86EFAC"/>${tx(sx(R2), 572, `silent at ${num(R2, 0)} Ω`, { size: 12, anchor: 'middle', color: C.green, weight: 700 })}`;
                s += `<path d="M${num(sx(R1), 1)},594 l-6,10 h12 Z" style="fill:${C.val}"/>${tx(60, 568, 'R₁ scale (Ω)', { size: 11, color: C.pencil })}</g>`;
                const steps = [
                    ['1. AC: charges only go to and fro, so no ion reaches a plate and gets discharged.', 'DC would electrolyse the solution and change R₂. The current splits: cell + R₄, and R₁ + R₃.'],
                    ['2. Each path drops the voltage; the gauges show the two middle points.', `They differ (${num(VL, 2)} vs ${num(VR, 2)} V₀), so current crosses the detector: you hear a tone.`],
                    ['3. Turn R₁. The right gauge moves towards the left one and the tone gets fainter.', `R₁ is now ${num(R1, 0)} Ω.`],
                    [`4. Silent: both middle points are level, so R₂ = R₁R₄/R₃ = ${num(R1, 0)} × 100/100 = ${num(R1, 0)} Ω.`, `Then κ = G*/R₂ = ${num(f.cell_constant_per_cm, 2)} cm⁻¹ / ${num(R1, 0)} Ω = ${num(f.kappa_S_per_cm, 4)} S cm⁻¹.`]];
                const st = play ? (t < 2 ? 0 : t < BR_SWEEP[0] + 0.5 ? 1 : quiet ? 3 : 2) : quiet ? 3 : -1;
                if (st >= 0) steps[st].forEach((ln, k) => { s += tx(20, 492 + k * 22, ln, { size: k ? 13 : 14, weight: k ? 400 : 700, color: k ? BK.ink : st === 3 ? C.green : BK.ink }); });
                else s += tx(20, 492, `The detector sounds: R₁R₄/R₃ ≠ R₂. Slide R₁ ${f.off > 0 ? 'down' : 'up'} until it is silent, or press Play.`, { size: 14, weight: 700, color: C.plus });
            }
            return svgWrap(id, W, H, s, label || 'Arrangement for measurement of resistance of a solution of an electrolyte');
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
        thermo: { system: sysFacts, pv: pvFacts, calorimeter: calFacts, bornHaber: bhFacts, RXN, mix: mixState },
        bonding: { radii: radiiFacts, resonance: resFacts, vsepr: vseprFacts, h2: h2Facts, h2E, overlap: overlapSign, hybrid: hybFacts, mo: moFill, moPair: moPairFacts, COV_R, BOND_LEN },
        periodic: { facts: ptFacts, members: ptMembers, outer: outerConfig, category: ptCategory, mendeleev: MENDELEEV, eka: EKA, trend: trendFacts, why: trendWhy }
    };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
