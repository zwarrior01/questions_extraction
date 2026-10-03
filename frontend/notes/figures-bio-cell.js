/* ==========================================================================
   Biology figures, unit "Cell: Structure and Functions" (NCERT Class 11,
   chapters 8–10), and the shared CELL COMPONENT LIBRARY.
   Load after figures.js and figures-bio.js.

   Components are drawn once and reused everywhere (the cell, the organelle
   close-ups, cell division, photosynthesis, respiration, tissues …), so an
   organelle looks the same in every chapter. Each component is a function
       comp(id, o) -> {svg, at}
   o: {c: [x, y] centre, s: size in px (long axis), a: angle in degrees,
       detail: 'icon' | 'section', part: part-id prefix, seed}
   It returns its SVG (parts tagged data-figpart="<id>:<part>") and label
   anchors {part: [[x, y], …]} in figure coordinates. Shading gradients come
   from cellDefs(id), added once per figure. Components are exported as
   QXFigures.bio.cell for the later unit files.

     Chapter 8, Cell: The Unit of Life:
       anatomy bases  plant_cell, animal_cell (Fig 8.3), …
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.bio) throw new Error('figures-bio-cell.js needs figures.js and figures-bio.js loaded first');
    const { num } = F.kit;
    const add = F.bio.addBase;

    /* ---- palette (book-like, shaded) ----------------------------------------- */
    const P = {
        line: '#5B3A2E',
        mitoOut: ['#EE7A57', '#C2432A', '#8A2312'], mitoSpace: '#F7CDBA', mitoMat: ['#E6E07A', '#B9C04A', '#7F8C24'], mitoIn: '#A8331F',
        chlOut: ['#A6D45A', '#6BA634', '#3F7A18'], chlStroma: ['#EEF7CF', '#D7ECA6'], granum: ['#7CC243', '#3F8A1D', '#235C0C'], lamella: '#4A8A22',
        nucEnv: '#6E4E9A', nucPl: ['#F3EAFB', '#DCC8F0', '#B898DC'], nucleolus: ['#8A64C0', '#55308E', '#2E1460'], chromatin: '#8B6BB8',
        golgi: ['#F2C28E', '#DE9A5C', '#A9622C'], golgiLine: '#8A4B1E',
        er: ['#F0B4A2', '#D98872', '#9C4A3A'], erLine: '#7E3528', ribo: '#4A2C7A', riboLt: '#8D6BC4',
        lyso: ['#E06A50', '#B53A26', '#6E1A0E'], perox: ['#FBF4C4', '#EBDB86', '#B9A43E'],
        vacuole: ['#FFF3C4', '#FFDD7A', '#F2B43A'], tonoplast: '#C7922A',
        cytoPlant: '#E6F2D6', cytoAnimal: '#E3F1EA', wall: ['#C98F6E', '#A8694A', '#7A4630'], lamellaMid: '#4E2618', pm: '#B9CF4E',
        centriole: ['#F6D27A', '#E2A93A', '#A5701A'], micro: '#7A8F3A'
    };
    const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const R1 = v => num(v, 1);
    const path = (pts, close = true) => 'M' + pts.map(p => `${R1(p[0])},${R1(p[1])}`).join(' L') + (close ? ' Z' : '');
    const g = (id, part, body) => part ? `<g data-figpart="${id}:${part}">${body}</g>` : `<g>${body}</g>`;
    // local unit coordinates -> figure coordinates (rotate by a, scale by s, move to c)
    function frame(o) {
        const a = (o.a || 0) * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), s = o.s, c = o.c;
        return (x, y) => [c[0] + s * (x * ca - y * sa), c[1] + s * (x * sa + y * ca)];
    }
    const fill = (d, f, stroke = P.line, w = 1.2, extra = '') => `<path d="${d}" style="fill:${f};stroke:${stroke}" stroke-width="${w}" stroke-linejoin="round"${extra}/>`;
    const line = (d, c, w = 1.2, extra = '') => `<path d="${d}" style="fill:none;stroke:${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
    const circ = (c, r, f, stroke = 'none', w = 1) => `<circle cx="${R1(c[0])}" cy="${R1(c[1])}" r="${R1(r)}" style="fill:${f};stroke:${stroke}" stroke-width="${w}"/>`;

    // shading: gradients in object bounding box units, light from the upper left; one set per figure
    function cellDefs(id) {
        const lin = (n, s) => `<linearGradient id="${id}-${n}" x1="0.2" y1="0" x2="0.8" y2="1">${s.map((c, i) => `<stop offset="${num(i / (s.length - 1), 2)}" stop-color="${c}"/>`).join('')}</linearGradient>`;
        const rad = (n, s, cx = 0.38, cy = 0.32) => `<radialGradient id="${id}-${n}" cx="${cx}" cy="${cy}" r="0.8">${s.map((c, i) => `<stop offset="${num(i / (s.length - 1), 2)}" stop-color="${c}"/>`).join('')}</radialGradient>`;
        return `<defs>${lin('mito', P.mitoOut)}${rad('mitoMat', P.mitoMat)}${lin('chl', P.chlOut)}${rad('stroma', P.chlStroma)}${lin('granum', P.granum)}`
            + `${rad('nuc', P.nucPl, 0.4, 0.35)}${rad('nucleolus', P.nucleolus)}${lin('golgi', P.golgi)}${lin('er', P.er)}${rad('lyso', P.lyso)}`
            + `${rad('perox', P.perox)}${rad('vac', P.vacuole, 0.42, 0.38)}${lin('wall', P.wall)}${lin('centriole', P.centriole)}</defs>`;
    }

    /* ---- shapes in local units ------------------------------------------------ */
    // a capsule (length 1, width w) as points, centred on the origin, long axis along x
    function capsule(w, n = 18) {
        const r = w / 2, L = 0.5 - r, pts = [];
        for (let k = 0; k <= n; k++) { const t = -Math.PI / 2 + Math.PI * k / n; pts.push([L + r * Math.cos(t), r * Math.sin(t)]); }
        for (let k = 0; k <= n; k++) { const t = Math.PI / 2 + Math.PI * k / n; pts.push([-L + r * Math.cos(t), r * Math.sin(t)]); }
        return pts;
    }
    // a closed blob through control points (smooth), in local units
    function blob(ctrl, per = 10) {
        const out = [], n = ctrl.length;
        for (let i = 0; i < n; i++) {
            const p0 = ctrl[(i - 1 + n) % n], p1 = ctrl[i], p2 = ctrl[(i + 1) % n], p3 = ctrl[(i + 2) % n];
            for (let k = 0; k < per; k++) {
                const t = k / per, t2 = t * t, t3 = t2 * t;
                out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
            }
        }
        return out;
    }
    const ellipse = (rx, ry, n = 40) => Array.from({ length: n }, (_, k) => [rx * Math.cos(2 * Math.PI * k / n), ry * Math.sin(2 * Math.PI * k / n)]);
    // the inner membrane of a mitochondrion: a capsule whose long sides fold inwards (cristae), alternating top and bottom
    function cristaeOutline(w, folds, depth, fw) {
        const r = w / 2, L = 0.5 - r, pts = [], arc = (cx, cy, rr, t0, t1, n = 10) => { for (let k = 0; k <= n; k++) { const t = t0 + (t1 - t0) * k / n; pts.push([cx + rr * Math.cos(t), cy + rr * Math.sin(t)]); } };
        const xs = Array.from({ length: folds }, (_, i) => -L + (2 * L) * (i + 0.5) / folds);
        // top edge, left to right: folds go down
        pts.push([-L, -r]);
        xs.forEach((x, i) => { if (i % 2) return; pts.push([x - fw / 2, -r]); arc(x, -r + depth - fw / 2, fw / 2, Math.PI, 0); pts.push([x + fw / 2, -r]); });
        arc(L, 0, r, -Math.PI / 2, Math.PI / 2);
        // bottom edge, right to left: folds go up
        xs.slice().reverse().forEach((x, j) => { const i = folds - 1 - j; if (!(i % 2)) return; pts.push([x + fw / 2, r]); arc(x, r - depth + fw / 2, fw / 2, 0, -Math.PI); pts.push([x - fw / 2, r]); });
        arc(-L, 0, r, Math.PI / 2, 3 * Math.PI / 2);
        return pts;
    }

    /* ==========================================================================
       Components
       ========================================================================== */
    const CELL = {};

    // mitochondrion: outer membrane, intermembrane space, inner membrane folded into cristae, matrix
    CELL.mitochondrion = function (id, o) {
        const T = frame(o), W = o.detail === 'section' ? 0.42 : 0.46, pre = o.part || 'mitochondrion';
        const outer = capsule(W).map(p => T(...p));
        const inner = capsule(W - 0.07).map(p => T(...p));
        const folds = o.detail === 'section' ? 7 : 5;
        const cr = cristaeOutline(W - 0.07, folds, (W - 0.07) * 0.62, o.detail === 'section' ? 0.055 : 0.07).map(p => T(...p));
        const ow = o.detail === 'section' ? 2.4 : 1.1, iw = o.detail === 'section' ? 2.6 : 1.2;
        let s = fill(path(outer), `url(#${id}-mito)`, P.line, ow)            // outer membrane
            + fill(path(inner), P.mitoSpace, 'none', 0)                      // intermembrane space
            + fill(path(cr), `url(#${id}-mitoMat)`, P.mitoIn, iw);           // inner membrane + matrix
        const at = {};
        at[pre] = [T(0, -W / 2)];
        if (o.detail === 'section') {
            // anchors sit under their labels: between top folds for the membranes, inside a bottom fold for a crista
            const ri = (W - 0.07) / 2, Lc = 0.5 - ri, xf = j => -Lc + 2 * Lc * (j + 0.5) / folds;
            const sec = { outer_membrane: T(-0.34, -W / 2 + 0.004), inner_membrane: T(xf(1), -ri), intermembrane_space: T(xf(5), -(W / 2 + ri) / 2),
                matrix: T(xf(4), 0.06), crista: T(xf(1), ri - 0.06) };
            Object.entries(sec).forEach(([k, p]) => { at[`${pre}_${k}`] = [p]; });
        }
        return { svg: g(id, pre, s), at };
    };

    // chloroplast: lens-shaped, double membrane, stroma, grana (stacked thylakoids) joined by stroma lamellae
    CELL.chloroplast = function (id, o) {
        const T = frame(o), pre = o.part || 'chloroplast', sec = o.detail === 'section';
        const H = sec ? 0.5 : 0.44;
        const outer = ellipse(0.5, H / 2, 48).map(p => T(...p));
        const inner = ellipse(0.5 - 0.022, H / 2 - 0.022, 48).map(p => T(...p));
        let s = fill(path(outer), `url(#${id}-chl)`, sec ? P.line : '#2F6012', sec ? 2 : 1.1)
            + fill(path(inner), sec ? `url(#${id}-stroma)` : '#B5DB72', sec ? '#3F7A18' : 'none', sec ? 1.4 : 0);
        const grana = sec ? [[-0.33, 0.02, 5], [-0.17, -0.07, 6], [-0.17, 0.12, 4], [0, 0.0, 7], [0.17, -0.08, 5], [0.17, 0.11, 4], [0.33, 0.01, 5]]
            : [[-0.28, 0.0, 3], [-0.1, -0.04, 4], [0.1, 0.04, 4], [0.28, 0.0, 3]];
        const dw = sec ? 0.1 : 0.13, dh = sec ? 0.022 : 0.05;
        // stroma lamellae first (behind the grana)
        let lam = '';
        for (let i = 0; i < grana.length - 1; i++) {
            const a = grana[i], b = grana[i + 1];
            lam += line(path([T(a[0], a[1]), T((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.02), T(b[0], b[1])], false), P.lamella, sec ? 2.2 : 1.1);
        }
        s += g(id, sec ? `${pre}_stroma_lamella` : '', lam);
        let gr = '';
        grana.forEach(([x, y, n], k) => {
            let stack = '';
            for (let j = 0; j < n; j++) {
                const yy = y - (n - 1) * dh / 2 + j * dh;
                const disc = capsule(sec ? 0.42 : 0.5).map(([px, py]) => T(x + px * dw, yy + py * dh * (sec ? 1.6 : 1.3)));
                stack += fill(path(disc), sec ? `url(#${id}-granum)` : '#3E8A1C', '#1F4F0A', sec ? 0.8 : 0.6);
            }
            gr += sec && k === 3 ? g(id, `${pre}_granum`, stack) : stack;
        });
        s += gr;
        const at = {};
        at[pre] = [T(0, -H / 2)];
        if (sec) {
            const n = 7, y = 0, dy = dh;
            Object.assign(at, {
                [`${pre}_outer_membrane`]: [T(0.12, -H / 2)], [`${pre}_inner_membrane`]: [T(0.3, -H / 2 + 0.03)],
                [`${pre}_granum`]: [T(0.05, y - (n - 1) * dy / 2)], [`${pre}_thylakoid`]: [T(0.21, -0.08 - 2 * dh)],
                [`${pre}_stroma_lamella`]: [T(0.25, -0.04)], [`${pre}_stroma`]: [T(-0.25, 0.16)]
            });
        }
        return { svg: g(id, pre, s), at };
    };

    // nucleus: double envelope with pores, nucleoplasm with chromatin, nucleolus
    CELL.nucleus = function (id, o) {
        const T = frame(o), pre = o.part || 'nucleus', R = rng(o.seed || 7), r = 0.5, sec = o.detail === 'section';
        const outerEnv = ellipse(r, r * 0.96, 60).map(p => T(...p));
        const innerEnv = ellipse(r - 0.045, r * 0.96 - 0.045, 60).map(p => T(...p));
        let s = fill(path(outerEnv), '#CDB6E8', P.nucEnv, sec ? 2.2 : 1.3)
            + fill(path(innerEnv), `url(#${id}-nuc)`, P.nucEnv, sec ? 1.6 : 1);
        // chromatin: fine threads and granules in the nucleoplasm
        let ch = '';
        for (let k = 0; k < (sec ? 120 : 40); k++) {
            const a = R() * 2 * Math.PI, d = Math.sqrt(R()) * (r - 0.08), q = T(d * Math.cos(a), d * Math.sin(a));
            if (Math.hypot(d * Math.cos(a) - 0.12, d * Math.sin(a) + 0.08) < 0.17) continue;
            ch += circ(q, (sec ? 1.5 : 0.9) * (0.6 + R()), P.chromatin);
        }
        s += g(id, sec ? `${pre}_chromatin` : '', `<g opacity="0.7">${ch}</g>`);
        // nucleolus
        const nl = blob([[0.02, -0.18], [0.24, -0.16], [0.26, 0.02], [0.08, 0.08], [-0.02, -0.04]].map(([x, y]) => [x - 0.0, y]), 8).map(p => T(p[0], p[1]));
        s += g(id, `${pre}_nucleolus`, fill(path(nl), `url(#${id}-nucleolus)`, '#2E1460', sec ? 1.2 : 0.8));
        // pores: gaps in the envelope bridged by a pore complex
        let pores = '';
        const np = sec ? 10 : 6;
        for (let k = 0; k < np; k++) {
            const t = 2 * Math.PI * (k + 0.3) / np, a = T((r - 0.022) * Math.cos(t), (r - 0.022) * 0.96 * Math.sin(t));
            pores += circ(a, sec ? 4.2 : 2.2, '#F3EAFB', P.nucEnv, sec ? 1.6 : 0.9);
        }
        s += g(id, `${pre}_pore`, pores);
        const t0 = 2 * Math.PI * 0.3 / np;
        const at = {
            [pre]: [T(-0.3, -0.25)], [`${pre}_nucleolus`]: [T(0.12, -0.06)], [`${pre}_envelope`]: [T(r * Math.cos(-2.2), r * 0.96 * Math.sin(-2.2))],
            [`${pre}_pore`]: [T((r - 0.022) * Math.cos(t0), (r - 0.022) * 0.96 * Math.sin(t0))], [`${pre}_nucleoplasm`]: [T(-0.18, 0.2)],
            [`${pre}_chromatin`]: [T(-0.25, 0.05)]
        };
        return { svg: g(id, pre, s), at };
    };

    // Golgi apparatus: a stack of flattened, curved sacs (cisternae) with swollen rims. The sacs are arcs round a
    // centre below the stack: the convex cis face (towards the nucleus) on top, the concave trans face below,
    // where vesicles bud off.
    CELL.golgi = function (id, o) {
        const T = frame(o), pre = o.part || 'golgi', sec = o.detail === 'section', n = sec ? 6 : 5;
        const gap = sec ? 0.085 : 0.1, w = o.s * (sec ? 0.05 : 0.065), cy = 1.15, A = {};
        let s = '';
        const R = k => 0.95 + (n - 1 - k) * gap;          // k = 0 is the top (cis) sac, the largest arc
        for (let k = 0; k < n; k++) {
            const r = R(k), half = Math.asin(Math.min(0.95, (sec ? 0.42 - k * 0.02 : 0.44 - k * 0.025) / r)), pts = [];
            for (let j = 0; j <= 28; j++) { const t = -half + 2 * half * j / 28; pts.push([r * Math.sin(t), cy - r * Math.cos(t)]); }
            const d = path(pts.map(q => T(...q)), false);
            s += `<path d="${d}" style="fill:none;stroke:${P.golgiLine}" stroke-width="${R1(w + 2.4)}" stroke-linecap="round"/>`
                + `<path d="${d}" style="fill:none;stroke:url(#${id}-golgi)" stroke-width="${R1(w)}" stroke-linecap="round"/>`;
            // swollen rims
            [pts[0], pts[pts.length - 1]].forEach(q => { s += circ(T(...q), w * 0.78, `url(#${id}-golgi)`, P.golgiLine, 1.1); });
            if (k === 1) A[`${pre}_cisternae`] = [T(...pts[6])];
            if (k === 0) A[`${pre}_cis`] = [T(...pts[20])];
            if (k === n - 1) A[`${pre}_trans`] = [T(...pts[22])];
        }
        // vesicles budding from the trans face, just below the lowest sac
        const yb = cy - R(n - 1);
        const ves = sec ? [[-0.3, yb + 0.1], [-0.08, yb + 0.14], [0.16, yb + 0.12], [0.36, yb + 0.06], [-0.46, yb - 0.02]] : [[-0.22, yb + 0.12], [0.1, yb + 0.14]];
        let vs = '';
        ves.forEach(([x, y]) => { vs += circ(T(x, y), w * 0.75, `url(#${id}-golgi)`, P.golgiLine, 1.1); });
        s += sec ? g(id, `${pre}_vesicles`, vs) : vs;
        A[pre] = [T(0, cy - R(0))];
        A[`${pre}_vesicles`] = [T(...ves[Math.min(2, ves.length - 1)])];
        return { svg: g(id, pre, s), at: A };
    };

    /* Golgi apparatus as the book draws it (Fig 8.6): a stack of five curved, disc-shaped cisternae cut open
       through the middle. Each cut face shows the membrane (cream) round the dark lumen; behind it the half-disc
       of the sac recedes to the right, so the stack reads in depth. The first (cis) sac bulges into a lobe, the
       second is cut through a gap, the fourth sits a little deeper (its rim shows only at the tips), and the last
       (trans) sac has a pore in its surface and a vesicle budding from its edge. Traced from the book's
       proportions: local units are the book figure's pixels / 1276, centred on the stack. */
    const GS = {
        // centre line of each cut face (book px, top to bottom), half-width, depth of the half-disc, its profile
        sacs: [
            { pts: [[304, 402], [295, 450], [285, 500], [271, 550], [258, 600], [244, 650], [225, 710], [198, 790], [172, 850], [158, 900], [148, 950], [146, 990], [150, 1012]],
                hw: 45, D: 150, p: 0.7,
                lobe: [[236, 690], [196, 700], [168, 690], [140, 662], [96, 650], [50, 672], [26, 728], [38, 790], [88, 822], [142, 814], [176, 792], [228, 808]] },
            { pts: [[400, 318], [407, 350], [415, 400], [406, 450], [387, 500], [367, 550], [348, 600], [328, 650], [312, 700], [296, 750], [280, 800], [272, 845],
                [270, 900], [265, 950], [261, 1000], [260, 1050], [263, 1100], [265, 1116]], hw: 40, D: 150, p: 0.7, cut: [728, 850] },
            { pts: [[531, 252], [545, 330], [551, 400], [546, 450], [534, 500], [509, 550], [476, 600], [443, 650], [414, 700], [391, 750], [377, 800], [367, 850],
                [360, 900], [358, 1000], [362, 1050], [368, 1100], [372, 1138]], hw: 49, D: 160, p: 0.6 },
            { pts: [[590, 68], [612, 150], [640, 250], [650, 330], [640, 420], [612, 520], [580, 610], [540, 710], [505, 800], [482, 900], [470, 1000], [472, 1100], [488, 1194]],
                hw: 46, D: 175, p: 0.4, deep: true },
            { pts: [[812, 356], [800, 400], [788, 450], [771, 500], [751, 550], [726, 600], [698, 650], [674, 700], [651, 750], [631, 800], [615, 850], [603, 900],
                [598, 950], [599, 1000], [601, 1050], [608, 1090], [615, 1112]], hw: 47, D: 155, p: 0.75, pore: [0.6, 0.5],
                bud: { y: 730, beads: [[-14, 10, 48], [26, -16, 30], [62, -40, 38], [100, -72, 22], [148, -110, 70]] } }
        ],
        dir: [1, -0.1], rim: 10
    };
    // an open Catmull-Rom curve through control points
    function spline(ctrl, per = 12) {
        const c = [ctrl[0], ...ctrl, ctrl[ctrl.length - 1]], out = [];
        for (let i = 1; i < c.length - 2; i++) {
            const p0 = c[i - 1], p1 = c[i], p2 = c[i + 1], p3 = c[i + 2];
            for (let k = 0; k < per; k++) {
                const t = k / per, t2 = t * t, t3 = t2 * t;
                out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
            }
        }
        out.push(ctrl[ctrl.length - 1]);
        return out;
    }
    function golgiDefs(id, a, b) {
        const us = `gradientUnits="userSpaceOnUse" x1="${R1(a[0])}" y1="${R1(a[1])}" x2="${R1(b[0])}" y2="${R1(b[1])}"`;
        return `<defs><linearGradient id="${id}-gsurf" x1="1" y1="0" x2="0.15" y2="1"><stop offset="0" stop-color="#F0BC94"/><stop offset="0.45" stop-color="#D47F5C"/><stop offset="1" stop-color="#9C3424"/></linearGradient>`
            + `<linearGradient id="${id}-gsurf2" x1="1" y1="0.2" x2="0" y2="0.9"><stop offset="0" stop-color="#EBB38A"/><stop offset="0.35" stop-color="#C55A3C"/><stop offset="1" stop-color="#8E2C1E"/></linearGradient>`
            + `<linearGradient id="${id}-glum" ${us}><stop offset="0" stop-color="#76594A"/><stop offset="0.35" stop-color="#5C4337"/><stop offset="0.7" stop-color="#6A4E40"/><stop offset="1" stop-color="#7E5E4C"/></linearGradient>`
            + `<linearGradient id="${id}-gdeep" ${us}><stop offset="0" stop-color="#5E4438"/><stop offset="1" stop-color="#3E2A22"/></linearGradient>`
            + `<radialGradient id="${id}-gpore" cx="0.6" cy="0.35" r="0.8"><stop offset="0" stop-color="#F2F2F2"/><stop offset="0.6" stop-color="#9A9A9A"/><stop offset="1" stop-color="#4A4A4A"/></radialGradient>`
            + `<linearGradient id="${id}-gbud" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F2CDA0"/><stop offset="0.55" stop-color="#E3A27A"/><stop offset="1" stop-color="#C8684A"/></linearGradient>`
            + `<pattern id="${id}-ghatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)"><line x1="0" y1="0" x2="0" y2="5" stroke="#FFFFFF" stroke-width="1.1" opacity="0.16"/></pattern>`
            + `<pattern id="${id}-glhatch" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(60)"><line x1="0" y1="0" x2="0" y2="3.2" stroke="#2A1A12" stroke-width="0.7" opacity="0.22"/></pattern></defs>`;
    }
    CELL.golgiStack = function (id, o) {
        const T = frame(o), pre = o.part || 'golgi', u = o.s / 1276, A = {};
        const L = (x, y) => T((x - 540) / 1276, (y - 640) / 1276);          // book px -> figure
        const ink = '#24160F', cream = '#FFF7C4';
        let s = '';
        GS.sacs.forEach((sac, k) => {
            const cl = spline(sac.pts, 10), n = cl.length - 1;
            // right-hand normal (away from the viewer's left) at each point, in book px
            const nor = cl.map((q, i) => { const a = cl[Math.max(0, i - 1)], b = cl[Math.min(n, i + 1)], tx = b[0] - a[0], ty = b[1] - a[1], m = Math.hypot(tx, ty) || 1; return [ty / m, -tx / m]; });
            const R = cl.map((q, i) => [q[0] + nor[i][0] * sac.hw, q[1] + nor[i][1] * sac.hw]);
            const w = i => Math.pow(Math.max(0, Math.sin(Math.PI * i / n)), sac.p);
            const B = R.map((q, i) => [q[0] + GS.dir[0] * sac.D * w(i), q[1] + GS.dir[1] * sac.D * w(i)]);
            // the half-disc behind the cut face: shaded, hatched, with a shadow along the cut edge
            const surf = path(R.concat(B.slice().reverse()).map(q => L(...q)));
            const fillId = k === 4 ? 'gsurf2' : 'gsurf';
            let sv = '';
            let bud = null, budNecks = null;
            if (sac.bud) {
                // where the stalk leaves the sac's edge: the back-edge point nearest the traced height
                let bi = 0;
                B.forEach((q, i) => { if (Math.abs(q[1] - sac.bud.y) < Math.abs(B[bi][1] - sac.bud.y)) bi = i; });
                const b0 = B[bi];
                bud = sac.bud.beads.map(([x, y, r]) => [L(b0[0] + x, b0[1] + y), r * u]);
                const v = sac.bud.beads[sac.bud.beads.length - 1], a = L(b0[0], b0[1] + 20), b = L(b0[0] + v[0] + v[2], b0[1] + v[1] - v[2]);
                sv += `<defs><linearGradient id="${id}-gbudu" gradientUnits="userSpaceOnUse" x1="${R1(a[0])}" y1="${R1(a[1])}" x2="${R1(b[0])}" y2="${R1(b[1])}">`
                    + '<stop offset="0" stop-color="#C8684A"/><stop offset="0.45" stop-color="#E3A27A"/><stop offset="1" stop-color="#F4D2A6"/></linearGradient></defs>';
                // its outline goes under the sac's surface, its fill over it, so the two read as one membrane
                // necks between the beads, so the chain narrows and swells smoothly instead of in cusps
                const necks = (col, grow) => bud.slice(1).map(([c, r], i) => `<path d="M${R1(bud[i][0][0])},${R1(bud[i][0][1])} L${R1(c[0])},${R1(c[1])}" style="fill:none;stroke:${col}" stroke-width="${R1(2 * Math.min(r, bud[i][1]) * 0.9 + grow)}" stroke-linecap="round"/>`).join('');
                budNecks = necks;
                sv += necks(ink, 3) + bud.map(([c, r]) => circ(c, r + 1.5, ink)).join('');
                A[`${pre}_vesicles`] = [L(b0[0] + v[0] + 30, b0[1] + v[1] + 45)];
            }
            sv += fill(surf, `url(#${id}-${fillId})`, ink, 1.6) + fill(surf, `url(#${id}-ghatch)`, 'none', 0);
            const cid = `${id}-gc${k}`;
            sv += `<clipPath id="${cid}"><path d="${surf}"/></clipPath><g clip-path="url(#${cid})">`
                + line(path(R.map(q => L(...q)), false), '#3A140C', 30 * u * 1276 / 600, ' opacity="0.28"')
                + line(path(R.map(q => L(...q)), false), '#3A140C', 12 * u * 1276 / 600, ' opacity="0.3"') + '</g>';
            // the bud's fill stays outside the sac's surface (masked), but covers the sac's outline where the stalk leaves it
            if (bud) sv += `<mask id="${id}-gbm${k}" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000"><rect x="-2000" y="-2000" width="6000" height="6000" fill="#fff"/>`
                + `<path d="${surf}" fill="#000" stroke="#fff" stroke-width="4"/></mask><g mask="url(#${id}-gbm${k})">`;
            if (bud) sv += budNecks(`url(#${id}-gbudu)`, 0) + bud.map(([c, r]) => circ(c, r, `url(#${id}-gbudu)`)).join('') + budNecks(`url(#${id}-ghatch)`, 0) + bud.map(([c, r]) => circ(c, r, `url(#${id}-ghatch)`)).join('') + '</g>';
            if (sac.pore) {
                const i = Math.round(sac.pore[0] * n), c = [R[i][0] + (B[i][0] - R[i][0]) * sac.pore[1], R[i][1] + (B[i][1] - R[i][1]) * sac.pore[1]], q = L(...c);
                sv += `<ellipse cx="${R1(q[0])}" cy="${R1(q[1])}" rx="${R1(19 * u)}" ry="${R1(24 * u)}" transform="rotate(20 ${R1(q[0])} ${R1(q[1])})" style="fill:url(#${id}-gpore);stroke:${ink}" stroke-width="1.3"/>`
                    + `<path d="M${R1(q[0] - 18 * u)},${R1(q[1] + 20 * u)} q${R1(8 * u)},${R1(16 * u)} ${R1(28 * u)},${R1(8 * u)}" style="fill:none;stroke:#FFFFFF" stroke-width="${R1(Math.max(1.4, 5 * u))}" stroke-linecap="round"/>`;
                A[`${pre}_pore`] = [q];
            }
            s += g(id, k === 4 ? `${pre}_trans` : k === 0 ? `${pre}_cis` : '', sv);
            // the cut face: ink outline, cream membrane, dark lumen; the deep sac shows its rim only at the tips
            const pieces = [];
            if (sac.cut) {
                const a = cl.findIndex(q => q[1] >= sac.cut[0]), b = cl.findIndex(q => q[1] >= sac.cut[1]);
                pieces.push(cl.slice(0, a + 1), cl.slice(b));
            } else pieces.push(cl);
            const W = sac.hw * 2 * u, m = GS.rim * u;
            const dd = pieces.map(pc => path(pc.map(q => L(...q)), false));
            let cf = '';
            const lobe = sac.lobe ? blob(sac.lobe, 8).map(q => L(...q)) : null;
            // each pass paints the lobe (a closed outline, grown or shrunk to the pass's width) and then the sac's band
            const pass = (wd, col, rad) => (lobe ? (rad > 0 ? fill(path(lobe), col, col, 2 * rad) : fill(path(rad < 0 ? inset(lobe, rad) : lobe), col, 'none', 0)) : '')
                + dd.map(d => `<path d="${d}" style="fill:none;stroke:${col}" stroke-width="${R1(wd)}" stroke-linecap="round" stroke-linejoin="round"/>`).join('');
            cf += pass(W + 3, ink, 1.5) + pass(W, cream, 0);
            cf += pass(W - 2 * m, sac.deep ? `url(#${id}-gdeep)` : `url(#${id}-glum)`, -m);
            if (sac.deep) {
                // the middle of the deep sac: lumen right out to the outline, edged in ink
                const off = (i, sd) => [cl[i][0] + sd * nor[i][0] * (sac.hw + 8), cl[i][1] + sd * nor[i][1] * (sac.hw + 8)];
                const ix = t => Math.round(t * n), lt = [], rt = [];
                for (let i = ix(0.2); i <= ix(0.92); i++) lt.push(off(i, -1));
                for (let i = ix(0.86); i >= ix(0.05); i--) rt.push(off(i, 1));
                const did = `${id}-gd${k}`;
                cf += `<clipPath id="${did}"><path d="${path(lt.concat(rt).map(q => L(...q)))}"/></clipPath>`
                    + `<path d="${path(cl.map(q => L(...q)), false)}" clip-path="url(#${did})" style="fill:none;stroke:url(#${id}-gdeep)" stroke-width="${R1(W)}" stroke-linecap="butt"/>`;
            }
            cf += pass(W - 2 * m, `url(#${id}-glhatch)`, -m);
            s += g(id, `${pre}_cisterna${k + 1}`, cf);
            const top = L(cl[0][0] - nor[0][0] * sac.hw * 0.9 - 6, cl[0][1] + 40);
            if (k === 2 || k === 3) (A[`${pre}_cisternae`] = A[`${pre}_cisternae`] || []).push(k === 3 ? L(cl[2][0] - sac.hw - 4, cl[2][1]) : L(cl[1][0] - sac.hw + 4, cl[1][1] - 18));
            if (k === 0) A[`${pre}_cis`] = [L(cl[Math.round(0.85 * n)][0] - sac.hw, cl[Math.round(0.85 * n)][1])];
            if (k === 4) A[`${pre}_trans`] = [L(B[Math.round(0.8 * n)][0] - 4, B[Math.round(0.8 * n)][1])];
        });
        A[pre] = [L(560, 120)];
        return { svg: golgiDefs(id, L(300, 0), L(800, 1276)) + g(id, pre, s), at: A };
    };

    // endoplasmic reticulum: rough (flattened sacs studded with ribosomes) or smooth (branching tubules)
    CELL.er = function (id, o) {
        const T = frame(o), rough = o.kind !== 'smooth', pre = o.part || (rough ? 'rough_er' : 'smooth_er'), R = rng(o.seed || 3);
        const w = o.s * (rough ? 0.075 : 0.06);
        const lines = rough
            ? [0, 1, 2].map(k => Array.from({ length: 30 }, (_, j) => { const x = -0.5 + j / 29; return [x, -0.22 + k * 0.22 + 0.05 * Math.sin(x * 9 + k * 1.7)]; }))
            : [Array.from({ length: 26 }, (_, j) => { const x = -0.5 + j / 25; return [x, 0.12 * Math.sin(x * 7)]; }),
                Array.from({ length: 14 }, (_, j) => { const t = j / 13; return [-0.1 + 0.25 * t, 0.12 * Math.sin(-0.1 * 7) + 0.32 * t]; }),
                Array.from({ length: 12 }, (_, j) => { const t = j / 11; return [0.2 + 0.2 * t, 0.12 * Math.sin(0.2 * 7) - 0.3 * t]; })];
        let s = '';
        lines.forEach(L => {
            const d = path(L.map(p => T(...p)), false);
            s += `<path d="${d}" style="fill:none;stroke:${P.erLine}" stroke-width="${R1(w + 2)}" stroke-linecap="round" stroke-linejoin="round"/>`
                + `<path d="${d}" style="fill:none;stroke:url(#${id}-er)" stroke-width="${R1(w)}" stroke-linecap="round" stroke-linejoin="round"/>`;
            if (rough) {
                for (let j = 1; j < L.length - 1; j += 2) {
                    const a = L[j - 1], b = L[j + 1], tx = b[0] - a[0], ty = b[1] - a[1], m = Math.hypot(tx, ty) || 1;
                    [-1, 1].forEach(sd => { const off = sd * (w / o.s / 2 + 0.018); const q = T(L[j][0] - ty / m * off, L[j][1] + tx / m * off); if (R() < 0.85) s += circ(q, Math.max(1.1, o.s * 0.012), P.ribo); });
                }
            }
        });
        return { svg: g(id, pre, s), at: { [pre]: [T(rough ? -0.3 : -0.35, rough ? -0.22 : 0.0)] } };
    };

    // small round organelles
    CELL.lysosome = (id, o) => {
        const R = rng(o.seed || 5), pre = o.part || 'lysosome';
        let s = circ(o.c, o.s / 2, `url(#${id}-lyso)`, P.line, 1);
        for (let k = 0; k < 6; k++) { const a = R() * 6.28, d = R() * o.s * 0.3; s += circ([o.c[0] + d * Math.cos(a), o.c[1] + d * Math.sin(a)], o.s * 0.06, '#5A140A'); }
        return { svg: g(id, pre, s), at: { [pre]: [[o.c[0], o.c[1] - o.s / 2]] } };
    };
    CELL.peroxisome = (id, o) => {
        const pre = o.part || 'peroxisome';
        const s = circ(o.c, o.s / 2, `url(#${id}-perox)`, '#8A7A2A', 1) + `<rect x="${R1(o.c[0] - o.s * 0.16)}" y="${R1(o.c[1] - o.s * 0.12)}" width="${R1(o.s * 0.32)}" height="${R1(o.s * 0.24)}" style="fill:#C9B44A" opacity="0.75"/>`;
        return { svg: g(id, pre, s), at: { [pre]: [[o.c[0], o.c[1] + o.s / 2]] } };
    };
    // centrosome: two centrioles at right angles (each a short cylinder of triplets, seen side-on and end-on)
    CELL.centriole = (id, o) => {
        const T = frame(o), pre = o.part || 'centriole';
        const side = [[-0.5, -0.18], [0.0, -0.18], [0.0, 0.18], [-0.5, 0.18]].map(p => T(...p));
        let s = fill(path(side), `url(#${id}-centriole)`, '#7A5010', 1);
        for (let k = 1; k < 5; k++) s += line(path([T(-0.5 + k * 0.1, -0.18), T(-0.5 + k * 0.1, 0.18)], false), '#7A5010', 0.8);
        s += fill(path(ellipse(0.2, 0.2, 24).map(([x, y]) => T(x + 0.3, y))), `url(#${id}-centriole)`, '#7A5010', 1)
            + circ(T(0.3, 0), o.s * 0.07, '#FFF3D0', '#7A5010', 0.8);
        return { svg: g(id, pre, s), at: { [pre]: [T(0.3, -0.2)] } };
    };
    // free ribosomes scattered in a region, keeping clear of given circles
    CELL.ribosomes = (id, o) => {
        const R = rng(o.seed || 9), pre = o.part || 'ribosomes', out = [];
        for (let k = 0; out.length < o.n && k < o.n * 40; k++) {
            const q = [o.box[0] + R() * o.box[2], o.box[1] + R() * o.box[3]];
            if ((o.inside ? o.inside(q) : true) && (o.avoid || []).every(([c, r]) => Math.hypot(q[0] - c[0], q[1] - c[1]) > r)) out.push(q);
        }
        return { svg: g(id, pre, out.map(q => circ(q, o.r || 1.6, P.ribo)).join('')), at: { [pre]: out.slice(0, 3) } };
    };

    /* ---- geometry for whole cells --------------------------------------------- */
    // offset a convex polygon (drawn clockwise on screen) inwards by d
    function inset(poly, d) {
        const n = poly.length, lines = poly.map((p, i) => {
            const q = poly[(i + 1) % n], t = [q[0] - p[0], q[1] - p[1]], m = Math.hypot(...t), nx = -t[1] / m, ny = t[0] / m;
            return [[p[0] + nx * d, p[1] + ny * d], [q[0] + nx * d, q[1] + ny * d]];
        });
        return lines.map((L, i) => {
            const M = lines[(i - 1 + n) % n], [a, b] = M, [c, e] = L;
            const den = (a[0] - b[0]) * (c[1] - e[1]) - (a[1] - b[1]) * (c[0] - e[0]);
            const t = ((a[0] - c[0]) * (c[1] - e[1]) - (a[1] - c[1]) * (c[0] - e[0])) / den;
            return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])];
        });
    }
    function inPoly(q, poly) {
        let inside = false;
        for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
            const [xi, yi] = poly[i], [xj, yj] = poly[j];
            if ((yi > q[1]) !== (yj > q[1]) && q[0] < (xj - xi) * (q[1] - yi) / (yj - yi) + xi) inside = !inside;
        }
        return inside;
    }
    const mid = (a, b, t = 0.5) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    const merge = (A, B) => { Object.entries(B).forEach(([k, v]) => { A[k] = (A[k] || []).concat(v); }); return A; };

    /* ==========================================================================
       Chapter 8 · Fig 8.3 (a) Plant cell
       Polygonal cell with a thick cell wall (neighbouring walls shown), middle
       lamella, plasmodesmata through the wall, plasma membrane, a large central
       vacuole, nucleus, chloroplasts, mitochondria, Golgi, ER, ribosomes, a
       lysosome, peroxisomes and microtubules.
       ========================================================================== */
    add('plant_cell', {
        title: 'Plant cell (Fig 8.3 a)',
        W: 900, H: 640, cols: { left: 196, right: 704, top: 10, bottom: 628 },
        parts: {
            rough_er: ['Rough endoplasmic\nreticulum', 'right'], lysosome: ['Lysosome', 'left'], smooth_er: ['Smooth\nendoplasmic\nreticulum', 'left'],
            plasmodesmata: ['Plasmodesmata', 'left'], microtubule: ['Microtubule', 'left'], nucleus: ['Nucleus', 'right'],
            nucleus_nucleolus: ['Nucleolus', 'right'], golgi: ['Golgi\napparatus', 'right'], nucleus_envelope: ['Nuclear\nenvelope', 'right'],
            plasma_membrane: ['Plasma\nmembrane', 'right'], vacuole: ['Vacuole', 'right'], middle_lamella: ['Middle lamella', 'right'],
            cell_wall: ['Cell wall', 'right'], mitochondrion: ['Mitochondrion', 'right'], ribosomes: ['Ribosomes', 'right'],
            chloroplast: ['Chloroplast', 'left'], cytoplasm: ['Cytoplasm', 'left'], peroxisome: ['Peroxisome', 'left']
        },
        default_labels: ['lysosome', 'smooth_er', 'plasmodesmata', 'microtubule', 'peroxisome', 'cytoplasm', 'chloroplast',
            'rough_er', 'nucleus', 'nucleus_nucleolus', 'golgi', 'nucleus_envelope', 'plasma_membrane', 'vacuole', 'middle_lamella', 'cell_wall', 'mitochondrion', 'ribosomes'],
        draw(id) {
            const A = {};
            // the wall's outer outline (middle lamella) and its inner face; the plasma membrane just inside
            const outer = [[318, 92], [560, 84], [662, 212], [672, 430], [560, 560], [322, 566], [226, 410], [236, 214]];
            const wallIn = inset(outer, 18), pm = inset(outer, 22), cyto = inset(outer, 25);
            let s = cellDefs(id);
            // neighbouring cells' walls: short stubs out from each corner
            const stubs = outer.map((p, i) => {
                const c = [450, 326], v = [p[0] - c[0], p[1] - c[1]], m = Math.hypot(...v), u = [v[0] / m, v[1] / m];
                const e = [p[0] + u[0] * 32, p[1] + u[1] * 32], nx = -u[1] * 17, ny = u[0] * 17, b = [p[0] - u[0] * 10, p[1] - u[1] * 10];
                return fill(path([[b[0] + nx, b[1] + ny], [e[0] + nx * 0.8, e[1] + ny * 0.8], [e[0] - nx * 0.8, e[1] - ny * 0.8], [b[0] - nx, b[1] - ny]]), `url(#${id}-wall)`, '#7A4630', 1)
                    + line(path([p, e], false), P.lamellaMid, 2.2);
            }).join('');
            s += g(id, 'cell_wall', stubs + fill(path(outer), `url(#${id}-wall)`, 'none', 0));
            s += g(id, 'middle_lamella', line(path(outer), P.lamellaMid, 2.6));
            A.cell_wall = [mid(outer[2], outer[3], 0.75)]; A.middle_lamella = [mid(outer[2], outer[3], 0.42)];
            // plasmodesmata: fine cytoplasmic channels through the wall
            let pd = '';
            [[0, 0.3], [0, 0.65], [6, 0.45], [3, 0.55]].forEach(([i, t]) => {
                const a = mid(outer[i], outer[(i + 1) % 8], t), b = mid(wallIn[i], wallIn[(i + 1) % 8], t);
                pd += line(path([a, b], false), '#3D2010', 5) + line(path([a, b], false), '#D6EBB8', 2.6);
            });
            s += g(id, 'plasmodesmata', pd);
            A.plasmodesmata = [mid(mid(outer[6], outer[7], 0.45), mid(wallIn[6], wallIn[7], 0.45))];
            s += fill(path(wallIn), P.pm, 'none', 0);
            s += g(id, 'plasma_membrane', line(path(pm), '#8FA82E', 3));
            s += g(id, 'cytoplasm', fill(path(cyto), P.cytoPlant, 'none', 0));
            A.plasma_membrane = [mid(pm[2], pm[3], 0.3)];
            // central vacuole
            const vac = blob([[300, 300], [350, 238], [440, 228], [520, 262], [560, 340], [540, 440], [462, 480], [372, 470], [312, 410]], 10);
            s += g(id, 'vacuole', fill(path(vac), `url(#${id}-vac)`, P.tonoplast, 2.2));
            A.vacuole = [[500, 400]];
            A.cytoplasm = [[302, 476]];
            // nucleus (upper right, pressed against the membrane by the vacuole)
            const nu = CELL.nucleus(id, { c: [548, 182], s: 118, a: 0, detail: 'icon', seed: 4 });
            s += nu.svg; merge(A, nu.at);
            // organelles in the cytoplasm around the vacuole
            const chl = [[262, 360, 95], [300, 500, 20], [420, 522, 0], [610, 300, 85], [604, 412, 100]];
            chl.forEach(([x, y, a], k) => { const r = CELL.chloroplast(id, { c: [x, y], s: 62, a, detail: 'icon', part: k === 0 ? 'chloroplast' : '' }); s += r.svg; if (k === 0) merge(A, { chloroplast: r.at.chloroplast }); });
            const mit = [[330, 200, 35], [542, 486, -35], [470, 128, 0], [640, 360, 90]];
            mit.forEach(([x, y, a], k) => { const r = CELL.mitochondrion(id, { c: [x, y], s: 52, a, detail: 'icon', part: k === 1 ? 'mitochondrion' : '' }); s += r.svg; if (k === 1) merge(A, { mitochondrion: r.at.mitochondrion }); });
            const go = CELL.golgi(id, { c: [622, 238], s: 58, a: -60 }); s += go.svg; merge(A, { golgi: go.at.golgi });
            const rer = CELL.er(id, { c: [460, 182], s: 80, a: 10, kind: 'rough', seed: 2 }); s += rer.svg; merge(A, { rough_er: rer.at.rough_er });
            const ser = CELL.er(id, { c: [348, 148], s: 70, a: -5, kind: 'smooth' }); s += ser.svg; merge(A, { smooth_er: ser.at.smooth_er });
            const ly = CELL.lysosome(id, { c: [420, 120], s: 16 }); s += ly.svg; merge(A, ly.at);
            const px = CELL.peroxisome(id, { c: [276, 438], s: 15, part: 'peroxisome' }); s += px.svg; merge(A, px.at);
            s += CELL.peroxisome(id, { c: [512, 520], s: 12, part: '' }).svg;
            // microtubules: fine straight protein tubes in the cytoplasm
            s += g(id, 'microtubule', line('M258,292 L290,232', P.micro, 1.6) + line('M264,296 L296,236', P.micro, 1.2));
            A.microtubule = [[274, 262]];
            const rb = CELL.ribosomes(id, { n: 34, box: [250, 110, 420, 440], inside: q => inPoly(q, cyto) && !inPoly(q, vac), avoid: [[[548, 182], 64], [[622, 238], 30]], seed: 12 });
            s += rb.svg; A.ribosomes = [[452, 504], [470, 500]];
            return { svg: s, anchors: A };
        }
    });

    /* ==========================================================================
       Chapter 8 · Fig 8.3 (b) Animal cell
       No cell wall, no large vacuole, no chloroplasts; centrioles; microvilli on
       the free surface. Nucleus in the middle ringed by rough ER.
       ========================================================================== */
    add('animal_cell', {
        title: 'Animal cell (Fig 8.3 b)',
        W: 900, H: 620, cols: { left: 214, right: 690, top: 10, bottom: 610 },
        parts: {
            golgi: ['Golgi\napparatus', 'left'], microvilli: ['Microvilli', 'right'], plasma_membrane: ['Plasma\nmembrane', 'right'],
            centriole: ['Centriole', 'right'], peroxisome: ['Peroxisome', 'right'], lysosome: ['Lysosome', 'right'],
            ribosomes: ['Ribosomes', 'right'], mitochondrion: ['Mitochondrion', 'right'], rough_er: ['Rough\nendoplasmic\nreticulum', 'right'],
            cytoplasm: ['Cytoplasm', 'right'], smooth_er: ['Smooth\nendoplasmic\nreticulum', 'left'], nucleus_envelope: ['Nuclear\nenvelope', 'left'],
            nucleus_nucleolus: ['Nucleolus', 'left'], nucleus: ['Nucleus', 'left']
        },
        default_labels: ['golgi', 'smooth_er', 'nucleus_envelope', 'nucleus_nucleolus', 'nucleus', 'microvilli', 'plasma_membrane', 'centriole',
            'peroxisome', 'lysosome', 'ribosomes', 'mitochondrion', 'rough_er', 'cytoplasm'],
        draw(id) {
            const A = {};
            let s = cellDefs(id);
            // the cell: rounded outline, flat free surface at the top carrying microvilli
            const body = blob([[300, 130], [450, 112], [600, 130], [650, 260], [640, 420], [560, 540], [450, 568], [330, 536], [262, 420], [256, 250]], 12);
            let mv = '';
            for (let k = 0; k < 13; k++) {
                const x = 318 + k * 22, top = body.filter(p => p[1] < 200).reduce((b, p) => (!b || Math.abs(p[0] - x) < Math.abs(b[0] - x) ? p : b), null)[1];
                mv += fill(`M${x - 5},${top + 6} L${x - 5},${top - 30} Q${x},${top - 38} ${x + 5},${top - 30} L${x + 5},${top + 6} Z`, P.cytoAnimal, '#6F8F3A', 1.6);
            }
            s += g(id, 'microvilli', mv);
            A.microvilli = [[340, 100], [384, 96]];
            s += g(id, 'plasma_membrane', fill(path(body), P.cytoAnimal, '#6F8F3A', 3.2));
            s += g(id, 'cytoplasm', '');
            A.plasma_membrane = [body[Math.round(body.length * 0.22)]];
            A.cytoplasm = [[540, 470]];
            // nucleus ringed by rough ER
            const rerRing = [[-0, 0]];
            let rer = '';
            const ring = (r, a0, a1) => Array.from({ length: 30 }, (_, j) => { const t = a0 + (a1 - a0) * j / 29; return [452 + r * Math.cos(t), 352 + r * 0.92 * Math.sin(t)]; });
            [[96, 0.3, 2.5], [110, 3.2, 5.6], [112, 0.6, 1.9]].forEach(([r, a0, a1], k) => {
                const L = ring(r, a0, a1), d = path(L, false);
                rer += `<path d="${d}" style="fill:none;stroke:${P.erLine}" stroke-width="9" stroke-linecap="round"/><path d="${d}" style="fill:none;stroke:url(#${id}-er)" stroke-width="7" stroke-linecap="round"/>`;
                L.forEach((p, j) => { if (j % 2) return; const v = [p[0] - 452, p[1] - 352], m = Math.hypot(...v); rer += circ([p[0] + v[0] / m * 6, p[1] + v[1] / m * 6], 1.6, P.ribo); });
            });
            s += g(id, 'rough_er', rer);
            A.rough_er = [[452 + 112 * Math.cos(1.2), 352 + 112 * 0.92 * Math.sin(1.2)]];
            void rerRing;
            const nu = CELL.nucleus(id, { c: [452, 352], s: 150, detail: 'icon', seed: 11 });
            s += nu.svg; merge(A, nu.at);
            const go = CELL.golgi(id, { c: [372, 222], s: 70, a: 20 }); s += go.svg; merge(A, { golgi: go.at.golgi });
            const ser = CELL.er(id, { c: [312, 318], s: 80, a: 80, kind: 'smooth' }); s += ser.svg; merge(A, { smooth_er: ser.at.smooth_er });
            s += CELL.er(id, { c: [596, 520 - 140], s: 60, a: -70, kind: 'smooth', part: '' }).svg;
            const ce = CELL.centriole(id, { c: [470, 214], s: 34, a: -10 }); s += ce.svg; merge(A, ce.at);
            const mitos = [[580, 262, 60], [570, 450, -30], [372, 486, 20], [318, 420, 80], [520, 520, 10]];
            mitos.forEach(([x, y, a], k) => { const r = CELL.mitochondrion(id, { c: [x, y], s: 58, a, detail: 'icon', part: k === 1 ? 'mitochondrion' : '' }); s += r.svg; if (k === 1) merge(A, { mitochondrion: r.at.mitochondrion }); });
            const ly = CELL.lysosome(id, { c: [602, 352], s: 18 }); s += ly.svg; merge(A, ly.at);
            s += CELL.lysosome(id, { c: [330, 170], s: 14, part: '', seed: 3 }).svg;
            const px = CELL.peroxisome(id, { c: [548, 196], s: 14 }); s += px.svg; merge(A, px.at);
            s += CELL.peroxisome(id, { c: [430, 520], s: 12, part: '' }).svg;
            const rb = CELL.ribosomes(id, { n: 30, box: [280, 150, 360, 400], inside: q => inPoly(q, body), avoid: [[[452, 352], 125], [[372, 222], 40]], seed: 21 });
            s += rb.svg; A.ribosomes = rb.at.ribosomes.slice(0, 1).concat([[612, 410]]);
            s += circ([612, 410], 1.8, P.ribo);
            return { svg: s, anchors: A };
        }
    });


    /* ==========================================================================
       Chapter 8 · organelle close-ups (Figs 8.5–8.11): the same components at
       "section" detail, so the close-up and the organelle in the whole cell match.
       ========================================================================== */
    const one = (W, H, cols, title, parts, labels, draw, more = {}) => Object.assign({ title, W, H, cols, parts, default_labels: labels, draw }, more);

    // Fig 8.7 Mitochondrion (longitudinal section)
    add('mitochondrion', one(760, 340, { left: 120, right: 640, top: 10, bottom: 330, topY: 30, bottomY: 322 },
        'Structure of mitochondrion (longitudinal section, Fig 8.7)',
        { mitochondrion_outer_membrane: ['Outer membrane', 'top'], mitochondrion_inner_membrane: ['Inner membrane', 'top'],
            mitochondrion_intermembrane_space: ['Inter-membrane\nspace', 'top'], mitochondrion_matrix: ['Matrix', 'bottom'], mitochondrion_crista: ['Crista', 'bottom'] },
        ['mitochondrion_outer_membrane', 'mitochondrion_inner_membrane', 'mitochondrion_intermembrane_space', 'mitochondrion_matrix', 'mitochondrion_crista'],
        id => { const m = CELL.mitochondrion(id, { c: [380, 176], s: 560, detail: 'section' }); return { svg: cellDefs(id) + m.svg, anchors: m.at }; },
        { label_x: { mitochondrion_outer_membrane: 170, mitochondrion_inner_membrane: 330, mitochondrion_intermembrane_space: 520, mitochondrion_matrix: 470, mitochondrion_crista: 250 } }));

    // Fig 8.8 Chloroplast (sectional view)
    add('chloroplast', one(760, 380, { left: 150, right: 610, top: 10, bottom: 370 }, 'Sectional view of chloroplast (Fig 8.8)',
        { chloroplast_outer_membrane: ['Outer membrane', 'right'], chloroplast_inner_membrane: ['Inner membrane', 'right'], chloroplast_granum: ['Granum', 'right'],
            chloroplast_thylakoid: ['Thylakoid', 'right'], chloroplast_stroma_lamella: ['Stroma lamella', 'right'], chloroplast_stroma: ['Stroma', 'left'] },
        ['chloroplast_outer_membrane', 'chloroplast_inner_membrane', 'chloroplast_granum', 'chloroplast_thylakoid', 'chloroplast_stroma_lamella', 'chloroplast_stroma'],
        id => { const c = CELL.chloroplast(id, { c: [376, 190], s: 430, detail: 'section' }); return { svg: cellDefs(id) + c.svg, anchors: c.at }; }));

    // Fig 8.11 Structure of nucleus (drawn as a diagram; the book shows an electron micrograph)
    add('nucleus', one(720, 420, { left: 170, right: 560, top: 10, bottom: 410 }, 'Structure of nucleus (Fig 8.11)',
        { nucleus_nucleoplasm: ['Nucleoplasm', 'right'], nucleus_nucleolus: ['Nucleolus', 'right'], nucleus_pore: ['Nuclear pore', 'right'],
            nucleus_envelope: ['Nuclear membrane', 'right'], nucleus_chromatin: ['Chromatin', 'left'] },
        ['nucleus_nucleoplasm', 'nucleus_nucleolus', 'nucleus_pore', 'nucleus_envelope'],
        id => { const n = CELL.nucleus(id, { c: [350, 210], s: 360, detail: 'section', seed: 5 }); return { svg: cellDefs(id) + n.svg, anchors: n.at }; }));

    // Fig 8.6 Golgi apparatus, drawn as the book draws it: five curved cisternae cut open, receding in depth.
    // The book labels only the cisternae; cis/trans faces, the budding vesicle and the pore are there to label.
    add('golgi_apparatus', one(880, 600, { left: 180, right: 700, top: 10, bottom: 590 }, 'Golgi apparatus (Fig 8.6)',
        { golgi_cisternae: ['Cisternae', 'left'], golgi_cis: ['cis (forming) face', 'left'], golgi_trans: ['trans (maturing) face', 'right'],
            golgi_vesicles: ['Vesicle budding off', 'right'], golgi_pore: ['Pore (fenestra)', 'right'] },
        ['golgi_cisternae'],
        id => { const gg = CELL.golgiStack(id, { c: [410, 300], s: 560 }); return { svg: gg.svg, anchors: gg.at }; },
        { label_y: { golgi_cisternae: 60 } }));

    // Fig 8.5 Endoplasmic reticulum: nucleus cut away at the left (envelope with pores), rough ER as a folded
    // sheet studded with ribosomes, continuous with the outer nuclear membrane, smooth ER tubes below. Drawn by Muse
    // (muse-spark-1.3-contributor) from the book figure on a coordinate grid, in the book's pixel space (1226 x 1893),
    // reviewed against the book by Claude; chosen by the user over a reference-based redraw (2026-10-03).
    const drawER = (function () {
        const path = (pts, close = true) => 'M' + pts.map(p => `${R1(p[0])},${R1(p[1])}`).join(' L') + (close ? ' Z' : '');
        const fill = (d, f, stroke = '#24160F', w = 1.2, extra = '') => `<path d="${d}" style="fill:${f};stroke:${stroke}" stroke-width="${w}" stroke-linejoin="round"${extra}/>`;
        const line = (d, c, w = 1.2, extra = '') => `<path d="${d}" style="fill:none;stroke:${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
        const circ = (c, r, f, stroke = 'none', w = 1) => `<circle cx="${R1(c[0])}" cy="${R1(c[1])}" r="${R1(r)}" style="fill:${f};stroke:${stroke}" stroke-width="${w}"/>`;
        function drawER(id) {
        const ink = '#24160F', cream = '#FFF7C4';
        const C = [-32, 640], Rnuc = 472, Rcream = 490, Renv = 620;
        function pip(pt, poly) {
          let inside = false;
          for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
            const xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
            if (((yi > pt[1]) !== (yj > pt[1])) && (pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi)) inside = !inside;
          }
          return inside;
        }
        function tubeP(ctrl, rad) {
          const sp = spline(ctrl, 12), n = sp.length;
          const L = [], Rr = [];
          for (let i = 0; i < n; i++) {
            const a = sp[Math.max(0, i - 1)], b = sp[Math.min(n - 1, i + 1)];
            let tx = b[0] - a[0], ty = b[1] - a[1];
            const m = Math.hypot(tx, ty) || 1; tx /= m; ty /= m;
            L.push([sp[i][0] + ty * rad, sp[i][1] - tx * rad]);
            Rr.push([sp[i][0] - ty * rad, sp[i][1] + tx * rad]);
          }
          return { sp, poly: L.concat(Rr.reverse()) };
        }
        const defs = `<defs>`
        + `<linearGradient id="${id}-nenv" gradientUnits="userSpaceOnUse" x1="-20" y1="20" x2="450" y2="600"><stop offset="0" stop-color="#4A1410"/><stop offset="0.4" stop-color="#7A2118"/><stop offset="0.7" stop-color="#A83A28"/><stop offset="1" stop-color="#C8664A"/></linearGradient>`
        + `<linearGradient id="${id}-rdark" gradientUnits="userSpaceOnUse" x1="450" y1="250" x2="1050" y2="1400"><stop offset="0" stop-color="#C8664A"/><stop offset="0.55" stop-color="#A83A28"/><stop offset="1" stop-color="#7A2118"/></linearGradient>`
        + `<linearGradient id="${id}-rlight" gradientUnits="userSpaceOnUse" x1="450" y1="300" x2="950" y2="1300"><stop offset="0" stop-color="#F6D2B4"/><stop offset="0.6" stop-color="#EDAC86"/><stop offset="1" stop-color="#E8A07E"/></linearGradient>`
        + `<radialGradient id="${id}-ribo" cx="0.35" cy="0.3" r="0.9"><stop offset="0" stop-color="#F3FBD0"/><stop offset="0.45" stop-color="#CDE88A"/><stop offset="0.75" stop-color="#9AC14E"/><stop offset="1" stop-color="#6E9A2A"/></radialGradient>`
        + `<radialGradient id="${id}-pore" cx="0.4" cy="0.35" r="0.8"><stop offset="0" stop-color="#F2F2F2"/><stop offset="0.5" stop-color="#9A9A9A"/><stop offset="1" stop-color="#4A4A4A"/></radialGradient>`
        + `<radialGradient id="${id}-lum" cx="0.5" cy="0.5" r="0.7"><stop offset="0" stop-color="#6A4E40"/><stop offset="0.5" stop-color="#3E2A22"/><stop offset="1" stop-color="#1A0F0C"/></radialGradient>`
        + `<pattern id="${id}-hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)"><line x1="0" y1="0" x2="0" y2="5" stroke="#FFFFFF" stroke-width="1.1" opacity="0.16"/></pattern>`
        + `<pattern id="${id}-dhatch" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(60)"><line x1="0" y1="0" x2="0" y2="3.2" stroke="#2A1A12" stroke-width="0.7" opacity="0.22"/></pattern>`
        + `<clipPath id="${id}-nclip"><rect x="12" y="0" width="1600" height="1893"/></clipPath>`
        + `</defs>`;
        // ---------- nucleus ----------
        let nuc = '';
        nuc += `<g clip-path="url(#${id}-nclip)">` + circ(C, Renv, `url(#${id}-nenv)`, ink, 2) + `</g>`;
        nuc += `<g clip-path="url(#${id}-nclip)">` + fill(path(blob([[C[0]-Renv,C[1]],[C[0],C[1]-Renv],[C[0]+Renv,C[1]],[C[0],C[1]+Renv]],20),true), `url(#${id}-hatch)`, 'none', 0) + `</g>`;
        nuc += circ(C, Rcream, cream, ink, 2);
        nuc += circ(C, Rnuc, '#C9A47A', ink, 2);
        (function(){
          const rnd = rng(11);
          const pal = ['#8A5A3A','#A67C52','#E8C99A','#B88A5A','#7A4A30','#5E3A26','#D8B088','#9A6A44'];
          let s='';
          for(let k=0;k<5200;k++){
            const x = rnd()*480 - 10, y = 150 + rnd()*990;
            const dx=x+32, dy=y-640;
            if(dx*dx+dy*dy>Rnuc*Rnuc) continue;
            if(x<12) continue;
            const r=0.7+rnd()*1.6;
            const c=pal[Math.floor(rnd()*pal.length)];
            const o=(0.3+rnd()*0.45).toFixed(2);
            s+=`<circle cx="${R1(x)}" cy="${R1(y)}" r="${R1(r)}" fill="${c}" opacity="${o}"/>`;
          }
          nuc+=s;
        })();
        // ---------- pores ----------
        const poreList=[[120,85,32,19,-15],[300,175,28,18,-10],[418,315,19,27,20]];
        let poreS='';
        poreList.forEach(function(p){
          const x=p[0],y=p[1],rx=p[2],ry=p[3],rot=p[4];
          poreS+=`<ellipse cx="${R1(x)}" cy="${R1(y)}" rx="${R1(rx)}" ry="${R1(ry)}" transform="rotate(${rot} ${R1(x)} ${R1(y)})" fill="url(#${id}-pore)" stroke="${ink}" stroke-width="2"/>`;
          poreS+=`<ellipse cx="${R1(x-rx*0.35)}" cy="${R1(y-ry*0.28)}" rx="${R1(rx*0.36)}" ry="${R1(ry*0.30)}" transform="rotate(${rot} ${R1(x-rx*0.35)} ${R1(y-ry*0.28)})" fill="#FFFFFF" opacity="0.88"/>`;
        });
        // ---------- RER silhouette ----------
        const silCtrl=[[410,310],[470,220],[600,220],[750,270],[900,360],[1020,400],[1090,480],[1110,600],[1100,750],[1080,850],[1020,950],[950,1050],[900,1200],[850,1350],[750,1420],[620,1460],[550,1400],[450,1300],[400,1150],[400,900],[395,500],[400,350]];
        const silSmooth=blob(silCtrl,10);
        const silD=path(silSmooth,true);
        // ---------- RER legs ----------
        const legsA=[
        {x:450,t:260,b:380},{x:495,t:228,b:600},{x:545,t:235,b:620},{x:595,t:232,b:600},{x:645,t:250,b:595},{x:695,t:262,b:590},{x:745,t:285,b:595},{x:795,t:295,b:620},{x:845,t:310,b:635},{x:895,t:375,b:700},{x:945,t:375,b:750},{x:995,t:400,b:800},{x:1045,t:420,b:850},{x:1085,t:500,b:900}
        ];
        const legsB=[
        {x:900,t:470,b:850},{x:860,t:460,b:860},{x:810,t:480,b:860},{x:760,t:490,b:860},{x:710,t:510,b:860},{x:660,t:530,b:850},{x:610,t:550,b:840},{x:560,t:570,b:820}
        ];
        const lowerLegs=[
        {ne:[600,920],sw:[280,1090]},{ne:[650,950],sw:[350,1120]},{ne:[750,980],sw:[450,1170]},{ne:[800,1020],sw:[600,1280]},{ne:[900,1000],sw:[750,1320]},{ne:[950,980],sw:[860,1320]}
        ];
        let edgeCtrl=[[412,330],[430,280],[450,260]];
        edgeCtrl.push([legsA[0].x,legsA[0].t]);
        for(let i=0;i<legsA.length-1;i++){
          if(i%2===0){
            const x0=legsA[i].x,t0=legsA[i].t,x1=legsA[i+1].x,t1=legsA[i+1].t;
            edgeCtrl.push([(x0+x1)/2,Math.min(t0,t1)-14]);
            edgeCtrl.push([x1,t1]);
            edgeCtrl.push([x1,(t1+legsA[i+1].b)/2]);
            edgeCtrl.push([x1,legsA[i+1].b]);
          }else{
            const x0=legsA[i].x,b0=legsA[i].b,x1=legsA[i+1].x,b1=legsA[i+1].b;
            edgeCtrl.push([(x0+x1)/2,Math.max(b0,b1)+15]);
            edgeCtrl.push([x1,b1]);
            edgeCtrl.push([x1,(legsA[i+1].t+b1)/2]);
            edgeCtrl.push([x1,legsA[i+1].t]);
          }
        }
        edgeCtrl.push([1020,830],[960,845],[900,850]);
        edgeCtrl.push([900,700],[900,600],[900,470]);
        edgeCtrl.push([900,470]);
        for(let i=0;i<legsB.length-1;i++){
          if(i%2===0){
            const x0=legsB[i].x,t0=legsB[i].t,x1=legsB[i+1].x,t1=legsB[i+1].t;
            edgeCtrl.push([(x0+x1)/2,Math.min(t0,t1)-13]);
            edgeCtrl.push([x1,t1]);
            edgeCtrl.push([x1,(t1+legsB[i+1].b)/2]);
            edgeCtrl.push([x1,legsB[i+1].b]);
          }else{
            const x0=legsB[i].x,b0=legsB[i].b,x1=legsB[i+1].x,b1=legsB[i+1].b;
            edgeCtrl.push([(x0+x1)/2,Math.max(b0,b1)+14]);
            edgeCtrl.push([x1,b1]);
            edgeCtrl.push([x1,(legsB[i+1].t+b1)/2]);
            edgeCtrl.push([x1,legsB[i+1].t]);
          }
        }
        edgeCtrl.push([575,870],[590,895],[600,920]);
        edgeCtrl.push([500,980],[380,1030],[280,1090]);
        edgeCtrl.push([250,1105],[265,1120],[310,1140]);
        for(let i=0;i<lowerLegs.length-1;i++){
          const cur=lowerLegs[i], nxt=lowerLegs[i+1];
          if(i%2===0){
            const mx=(cur.sw[0]+nxt.sw[0])/2-10, my=(cur.sw[1]+nxt.sw[1])/2+14;
            edgeCtrl.push([mx,my]);
            edgeCtrl.push(nxt.sw);
            edgeCtrl.push([(nxt.sw[0]+nxt.ne[0])/2,(nxt.sw[1]+nxt.ne[1])/2]);
            edgeCtrl.push(nxt.ne);
          }else{
            const mx=(cur.ne[0]+nxt.ne[0])/2+10, my=(cur.ne[1]+nxt.ne[1])/2-14;
            edgeCtrl.push([mx,my]);
            edgeCtrl.push(nxt.ne);
            edgeCtrl.push([(nxt.ne[0]+nxt.sw[0])/2,(nxt.ne[1]+nxt.sw[1])/2]);
            edgeCtrl.push(nxt.sw);
          }
        }
        edgeCtrl.push([750,1370],[680,1405],[620,1430]);
        const edgeDense=spline(edgeCtrl,12);
        const edgeD=path(edgeDense,false);
        // light quads (even gaps)
        let lightS='';
        function quad(d){ return path(d,true); }
        for(let i=0;i<legsA.length-1;i+=2){
          const a=legsA[i], b=legsA[i+1];
          const q=[[a.x,a.t],[b.x,b.t],[b.x,b.b],[a.x,a.b]];
          lightS+=fill(quad(q),`url(#${id}-rlight)`,ink,1.5);
        }
        for(let i=0;i<legsB.length-1;i+=2){
          const a=legsB[i], b=legsB[i+1];
          const q=[[a.x,a.t],[b.x,b.t],[b.x,b.b],[a.x,a.b]];
          lightS+=fill(quad(q),`url(#${id}-rlight)`,ink,1.5);
        }
        for(let i=0;i<lowerLegs.length-1;i+=2){
          const a=lowerLegs[i], b=lowerLegs[i+1];
          const q=[a.ne,b.ne,b.sw,a.sw];
          lightS+=fill(quad(q),`url(#${id}-rlight)`,ink,1.5);
        }
        lightS+=fill(quad([lowerLegs[4].ne,lowerLegs[5].ne,lowerLegs[5].sw,lowerLegs[4].sw]),`url(#${id}-rlight)`,ink,1.5);
        // ---------- smooth ER ----------
        let smo='';
        const tubeDefs=[
        {ctrl:[[15,1120],[25,1250],[40,1350],[60,1398]],rad:36,end:[60,1400],rx:36,ry:21,rot:-18},
        {ctrl:[[110,1110],[120,1260],[130,1420],[140,1498]],rad:38,end:[140,1500],rx:42,ry:25,rot:-28},
        {ctrl:[[210,1110],[212,1280],[210,1440],[210,1558]],rad:36,end:[210,1560],rx:40,ry:24,rot:-30},
        {ctrl:[[310,1120],[315,1290],[322,1420],[330,1518]],rad:42,end:[330,1520],rx:48,ry:29,rot:-32},
        {ctrl:[[410,1140],[420,1300],[422,1450],[420,1598]],rad:46,end:[420,1600],rx:52,ry:31,rot:-34},
        {ctrl:[[490,1140],[500,1300],[502,1450],[500,1578]],rad:46,end:[500,1580],rx:52,ry:31,rot:-34}
        ];
        tubeDefs.forEach(function(t){
          const tp=tubeP(t.ctrl,t.rad);
          const d=path(tp.poly,true);
          smo+=fill(d,`url(#${id}-rlight)`,ink,2);
          smo+=fill(d,`url(#${id}-hatch)`,'none',0);
          smo+=line(path(tp.sp,false),'#7A2118',t.rad*0.7,' opacity="0.22"');
          smo+=line(path(tp.sp,false),'#F6D2B4',t.rad*0.5,' opacity="0.35"');
        });
        [[295,1275,24,60,12],[385,1310,28,75,14]].forEach(function(s){
          const x=s[0],y=s[1],rx=s[2],ry=s[3],rot=s[4];
          smo+=`<ellipse cx="${R1(x)}" cy="${R1(y)}" rx="${R1(rx+7)}" ry="${R1(ry+8)}" transform="rotate(${rot} ${R1(x)} ${R1(y)})" fill="${cream}" stroke="${ink}" stroke-width="2"/>`;
          smo+=`<ellipse cx="${R1(x)}" cy="${R1(y)}" rx="${R1(rx)}" ry="${R1(ry)}" transform="rotate(${rot} ${R1(x)} ${R1(y)})" fill="url(#${id}-lum)" stroke="${ink}" stroke-width="1.6"/>`;
          smo+=`<ellipse cx="${R1(x)}" cy="${R1(y)}" rx="${R1(rx)}" ry="${R1(ry)}" transform="rotate(${rot} ${R1(x)} ${R1(y)})" fill="url(#${id}-dhatch)" stroke="none"/>`;
        });
        tubeDefs.forEach(function(t){
          const e=t.end;
          smo+=`<ellipse cx="${R1(e[0])}" cy="${R1(e[1])}" rx="${R1(t.rx+6)}" ry="${R1(t.ry+7)}" transform="rotate(${t.rot} ${R1(e[0])} ${R1(e[1])})" fill="${cream}" stroke="${ink}" stroke-width="2"/>`;
          smo+=`<ellipse cx="${R1(e[0])}" cy="${R1(e[1])}" rx="${R1(t.rx)}" ry="${R1(t.ry)}" transform="rotate(${t.rot} ${R1(e[0])} ${R1(e[1])})" fill="url(#${id}-lum)" stroke="${ink}" stroke-width="1.8"/>`;
        });
        (function(){
          const ctrl=[[225,1530],[235,1600],[250,1650],[268,1688]];
          const tp=tubeP(ctrl,18);
          smo+=fill(path(tp.poly,true),`url(#${id}-rlight)`,ink,2);
          smo+=`<ellipse cx="270" cy="1690" rx="28" ry="19" transform="rotate(-22 270 1690)" fill="${cream}" stroke="${ink}" stroke-width="2"/>`;
          smo+=`<ellipse cx="270" cy="1690" rx="19" ry="12" transform="rotate(-22 270 1690)" fill="url(#${id}-lum)" stroke="${ink}" stroke-width="1.6"/>`;
        })();
        // ---------- rough ER assembly ----------
        let rer='';
        rer+=fill(silD,`url(#${id}-rdark)`,ink,2);
        rer+=fill(silD,`url(#${id}-hatch)`,'none',0);
        rer+=lightS;
        rer+=fill(silD,`url(#${id}-dhatch)`,'none',0,' opacity="0.35"');
        rer+=`<clipPath id="${id}-rerClip"><path d="${silD}"/></clipPath><g clip-path="url(#${id}-rerClip)">`
        + line(edgeD,'#3A140C',26,' opacity="0.25"')
        + line(edgeD,'#3A140C',12,' opacity="0.28"')
        + `</g>`;
        rer+=line(edgeD,ink,18);
        rer+=line(edgeD,cream,14);
        // ---------- ribosomes ----------
        let rib='';
        function addRibo(x,y,r){
          rib+=circ([x,y],r,`url(#${id}-ribo)`,ink,1.2);
          rib+=circ([x-r*0.32,y-r*0.34],r*0.28,'#FFFFFF','none',0);
        }
        (function(){
          let acc=0, prev=edgeDense[0];
          const pts=[];
          for(let i=1;i<edgeDense.length;i++){
            const d=Math.hypot(edgeDense[i][0]-prev[0],edgeDense[i][1]-prev[1]);
            acc+=d; prev=edgeDense[i];
            if(acc>=42){ acc=0; pts.push(i); }
          }
          pts.forEach(function(idx){
            const p=edgeDense[idx];
            const a=edgeDense[Math.max(0,idx-2)], b=edgeDense[Math.min(edgeDense.length-1,idx+2)];
            let tx=b[0]-a[0], ty=b[1]-a[1];
            const m=Math.hypot(tx,ty)||1; tx/=m; ty/=m;
            const nx=ty, ny=-tx;
            const o1=[p[0]+nx*17,p[1]+ny*17], o2=[p[0]-nx*17,p[1]-ny*17];
            const in1=pip(o1,silSmooth), in2=pip(o2,silSmooth);
            const inNuc1=Math.hypot(o1[0]+32,o1[1]-640)<Renv, inNuc2=Math.hypot(o2[0]+32,o2[1]-640)<Renv;
            if(!in1 && !inNuc1 && o1[0]>20 && o1[0]<1120 && o1[1]>200 && o1[1]<1460) addRibo(o1[0],o1[1],9.5);
            else if(!in2 && !inNuc2 && o2[0]>20 && o2[0]<1120 && o2[1]>200 && o2[1]<1460) addRibo(o2[0],o2[1],9.5);
          });
          const rnd=rng(7);
          for(let k=0;k<14;k++){
            const x=520+rnd()*380, y=380+rnd()*450;
            if(pip([x,y],silSmooth)) addRibo(x,y,8.5+rnd()*1.2);
          }
          addRibo(870,1240,9.5);
          addRibo(600,1145,9.5);
          addRibo(585,1175,9.5);
        })();
        const svg=defs
        + `<g data-figpart="${id}:nucleus">${nuc}</g>`
        + `<g data-figpart="${id}:nucleus_pore">${poreS}</g>`
        + `<g data-figpart="${id}:smooth_er">${smo}</g>`
        + `<g data-figpart="${id}:rough_er">${rer}</g>`
        + `<g data-figpart="${id}:ribosome">${rib}</g>`;
        const anchors={
        nucleus:[[150,220]],
        nucleus_pore:[[300,175]],
        rough_er:[[930,370]],
        ribosome:[[870,1240]],
        smooth_er:[[240,1680]]
        };
        return {svg,anchors};
        }
        return drawER;
    })();
    const ERK = 0.4, ERX = 20, ERY = 6;     // book px -> figure
    add('endoplasmic_reticulum', one(760, 800, { left: 150, right: 560, top: 10, bottom: 790, bottomY: 782 }, 'Endoplasmic reticulum (Fig 8.5)',
        { nucleus: ['Nucleus', 'right'], nucleus_pore: ['Nuclear pore', 'right'], rough_er: ['Rough endoplasmic\nreticulum', 'right'],
            ribosome: ['Ribosome', 'right'], smooth_er: ['Smooth endoplasmic reticulum', 'bottom'] },
        ['nucleus', 'nucleus_pore', 'rough_er', 'ribosome', 'smooth_er'],
        id => {
            const r = drawER(id), A = {};
            Object.entries(r.anchors || {}).forEach(([k, v]) => { A[k] = v.map(([x, y]) => [ERX + x * ERK, ERY + y * ERK]); });
            A.nucleus = [[ERX + 120 * ERK, ERY + 470 * ERK]];      // into the nucleoplasm, below the pores so the leaders never cross
            return { svg: `<g transform="translate(${ERX},${ERY}) scale(${ERK})">${r.svg}</g>`, anchors: A };
        }, { label_y: { nucleus_pore: 56, nucleus: 100 } }));

    /* ---- more components: chromosome, ribosome, membrane bilayer, axoneme ----- */
    const PX = {
        chromatid: ['#F7B7D3', '#EC86B4', '#B8457E'], chromLine: '#8A2E5E', centromere: ['#F08A3E', '#C8551A'], kineto: ['#9BE07A', '#3E9A2A'],
        head: ['#BFE3FA', '#6FB3E6', '#2E6FA8'], tail: '#E8C35A', protein: ['#F58A72', '#E0452F', '#9E1E10'], sugar: '#F2B33D', sugar2: '#8FC65A',
        chol: '#F4D03F', riboL: ['#B9A1E8', '#7A55C8', '#45228A'], riboS: ['#F2A9D2', '#D1689F', '#8E2C62'],
        axon: '#F7E6C4', mem: '#5FA84A', tubule: '#2E3B4E', sheath: '#E0342A'
    };
    function moreDefs(id) {
        const lin = (n, s, x2 = 1, y2 = 1) => `<linearGradient id="${id}-${n}" x1="0" y1="0" x2="${x2}" y2="${y2}">${s.map((c, i) => `<stop offset="${num(i / (s.length - 1), 2)}" stop-color="${c}"/>`).join('')}</linearGradient>`;
        const rad = (n, s) => `<radialGradient id="${id}-${n}" cx="0.36" cy="0.32" r="0.8">${s.map((c, i) => `<stop offset="${num(i / (s.length - 1), 2)}" stop-color="${c}"/>`).join('')}</radialGradient>`;
        return `<defs>${lin('chromatid', PX.chromatid, 1, 0)}${lin('chromBlue', ['#9DB8F2', '#5B7FD0', '#2C4A9A'], 1, 0)}${rad('centro', PX.centromere)}${rad('kineto', PX.kineto)}${rad('head', PX.head)}`
            + `${rad('protein', PX.protein)}${rad('riboL', PX.riboL)}${rad('riboS', PX.riboS)}</defs>`;
    }

    // a chromosome: two sister chromatids held at the centromere (primary constriction); kinetochores on its sides.
    // type: metacentric | submetacentric | acrocentric | telocentric; o.s = total length; o.satellite adds a satellite
    // on a secondary constriction at the top. Reused by cell division (Ch 10).
    CELL.chromosome = function (id, o) {
        const T = frame(o), pre = o.part || 'chromosome', type = o.type || 'metacentric';
        const cpos = { metacentric: 0.5, submetacentric: 0.36, acrocentric: 0.14, telocentric: 0.02 }[type];   // centromere from the top
        const top = -0.5, bot = 0.5, yc = top + cpos, w = o.w || 0.11, gapX = w * 0.58;
        const fillC = o.color === 'blue' ? `url(#${id}-chromBlue)` : `url(#${id}-chromatid)`, line = o.color === 'blue' ? '#26407E' : PX.chromLine;
        const arm = (x0, y0, y1, bend) => {   // one arm of one chromatid, a rounded rod bent slightly outwards
            const n = 16, L = [], R = [];
            for (let j = 0; j <= n; j++) {
                const t = j / n, y = y0 + (y1 - y0) * t, pinch = 1 - 0.55 * Math.exp(-Math.pow((y - yc) / 0.04, 2)), xo = x0 + bend * (0.025 * Math.sin(Math.PI * t) + 0.035 * t);
                L.push([xo - w / 2 * pinch, y]); R.push([xo + w / 2 * pinch, y]);
            }
            const cap = (a, b, up) => { const c = [(a[0] + b[0]) / 2, a[1]], r = Math.abs(b[0] - a[0]) / 2, out = []; for (let k = 1; k < 8; k++) { const t = Math.PI * k / 8; out.push([c[0] - r * Math.cos(t), c[1] + (up ? -1 : 1) * r * Math.sin(t)]); } return out; };
            const pts = L.concat(cap(L[n], R[n], y1 < y0).length ? cap(L[n], R[n], y1 < y0) : [], R.slice().reverse());
            return pts.map(q => T(...q));
        };
        let s = '';
        [-1, 1].forEach(sd => {
            const x0 = sd * gapX;
            if (cpos > 0.05) s += fill(path(arm(x0, yc, top + (o.satellite ? 0.07 : 0), sd)), fillC, line, 1.3);
            s += fill(path(arm(x0, yc, bot, sd)), fillC, line, 1.3);
            if (o.satellite) s += circ(T(x0 + sd * 0.035, top - 0.01), w * 0.45 * o.s, '#A33B2A', '#5E1A10', 1);
        });
        // faint bands
        let bands = '';
        [0.2, 0.3, 0.68, 0.8].forEach(f => { const y = top + f; if (Math.abs(y - yc) > 0.06) [-1, 1].forEach(sd => { bands += line ? `<path d="${path([T(sd * gapX - w * 0.4, y), T(sd * gapX + w * 0.4, y)], false)}" style="fill:none;stroke:${line}" stroke-width="0.8" opacity="0.35"/>` : ''; }); });
        s += bands;
        const centro = circ(T(0, yc), (o.kinetochore ? 0.05 : 0.055) * o.s, `url(#${id}-centro)`, '#8A3A10', 1);
        s += g(id, `${pre}_centromere`, centro);
        if (o.kinetochore) s += g(id, `${pre}_kinetochore`, [-1, 1].map(sd => circ(T(sd * (gapX + w * 0.45), yc), 0.04 * o.s, `url(#${id}-kineto)`, '#2E6E1A', 1)).join(''));
        const A = {
            [pre]: [T(gapX, bot - 0.1)], [`${pre}_centromere`]: [T(0, yc)], [`${pre}_kinetochore`]: [T(gapX + w * 0.45, yc)],
            [`${pre}_short_arm`]: [T(gapX + w * 0.3, (top + yc) / 2)], [`${pre}_long_arm`]: [T(gapX + w * 0.3, (yc + bot) / 2 + 0.05)],
            [`${pre}_chromatid`]: [T(-gapX, bot - 0.15)], [`${pre}_satellite`]: [T(-gapX, top)], [`${pre}_secondary_constriction`]: [T(gapX, top + 0.05)]
        };
        return { svg: g(id, pre, s), at: A };
    };

    // ribosome: large and small subunit (separate, or joined)
    CELL.ribosome = function (id, o) {
        const T = frame(o), pre = o.part || 'ribosome', apart = o.apart;
        const large = blob([[-0.42, 0.0], [-0.3, -0.32], [0.05, -0.42], [0.4, -0.28], [0.46, 0.02], [0.2, 0.12], [-0.1, 0.06]], 10).map(q => T(q[0], q[1] - (apart ? 0.18 : 0)));
        const small = blob([[-0.44, 0.12], [-0.2, 0.06], [0.1, 0.12], [0.42, 0.1], [0.4, 0.3], [0.05, 0.34], [-0.36, 0.32]], 10).map(q => T(q[0], q[1] + (apart ? 0.2 : 0)));
        const s = g(id, `${pre}_small`, fill(path(small), `url(#${id}-riboS)`, '#6E1E48', 1.3)) + g(id, `${pre}_large`, fill(path(large), `url(#${id}-riboL)`, '#33186A', 1.3));
        return { svg: g(id, pre, s), at: { [`${pre}_large`]: [T(0.05, -0.42 - (apart ? 0.18 : 0))], [`${pre}_small`]: [T(-0.4, 0.22 + (apart ? 0.2 : 0))], [pre]: [T(0, 0)] } };
    };

    /* ==========================================================================
       Chapter 8 · Fig 8.4 Fluid mosaic model of the plasma membrane
       A phospholipid bilayer (polar heads outside, hydrophobic tails inside) with
       cholesterol among the tails; integral proteins buried partly or wholly in it,
       peripheral proteins on its surface; sugar chains on the outer face.
       ========================================================================== */
    add('plasma_membrane', {
        title: 'Fluid mosaic model of plasma membrane (Fig 8.4)',
        W: 900, H: 430, cols: { left: 0, right: 900, top: 6, bottom: 424, topY: 26, bottomY: 418 },
        parts: { sugar: ['Sugar', 'top'], peripheral_protein: ['Peripheral protein', 'top'], bilayer: ['Phospholipid bilayer', 'top'],
            integral_protein: ['Integral protein', 'bottom'], cholesterol: ['Cholesterol', 'bottom'] },
        default_labels: ['sugar', 'peripheral_protein', 'bilayer', 'integral_protein', 'cholesterol'],
        label_x: { sugar: 150, peripheral_protein: 330, bilayer: 720, integral_protein: 470, cholesterol: 150 },
        draw(id) {
            let s = moreDefs(id);
            const Y = x => 236 + 12 * Math.sin(x / 130), A = {};
            const prot = [[300, 50, 80], [520, 58, 90], [700, 36, 66]];           // integral proteins: x, half-width, half-height
            const inProt = x => prot.some(([px, hw]) => Math.abs(x - px) < hw - 6);
            let lip = '', heads = '';
            for (let x = 52; x <= 852; x += 13) {
                if (inProt(x)) continue;
                const y = Y(x);
                [-1, 1].forEach(sd => {
                    const hy = y + sd * 44;
                    lip += `<path d="M${R1(x - 3)},${R1(hy - sd * 5)} q-2,${sd * -14} 1,${sd * -36} M${R1(x + 3)},${R1(hy - sd * 5)} q2,${sd * -14} -1,${sd * -36}" style="fill:none;stroke:${PX.tail}" stroke-width="1.7" stroke-linecap="round"/>`;
                    heads += circ([x, hy], 6.2, `url(#${id}-head)`, '#1E4F7E', 0.9);
                });
            }
            s += g(id, 'bilayer', lip + heads);
            A.bilayer = [[760, Y(760) - 44], [770, Y(770) - 20], [784, Y(784) + 44]];
            // cholesterol among the tails
            let ch = '';
            [96, 200, 412, 610, 812].forEach((x, k) => { const y = Y(x) + (k % 2 ? 18 : -18); ch += `<rect x="${x - 3}" y="${R1(y - 12)}" width="6" height="24" rx="3" style="fill:${PX.chol};stroke:#9A7A10" stroke-width="0.8"/>`; });
            s += g(id, 'cholesterol', ch);
            A.cholesterol = [[96, Y(96) - 18 + 12]];
            // integral proteins: span the bilayer (largest two) or sit half-buried (smallest)
            let ip = '';
            prot.forEach(([x, hw, hh], k) => {
                const y = Y(x) + (k === 2 ? -26 : 0);
                const b = blob([[x - hw, y - hh * 0.4], [x - hw * 0.6, y - hh], [x + hw * 0.2, y - hh * 0.92], [x + hw, y - hh * 0.3], [x + hw * 0.9, y + hh * 0.5], [x + hw * 0.3, y + hh], [x - hw * 0.5, y + hh * 0.86]], 8);
                ip += fill(path(b), `url(#${id}-protein)`, '#7A1408', 1.4);
            });
            s += g(id, 'integral_protein', ip);
            A.integral_protein = [[520, Y(520) + 90]];
            // peripheral protein on the inner face
            const pp = blob([[384, Y(384) - 54], [420, Y(420) - 50], [450, Y(450) - 58], [440, Y(440) - 82], [398, Y(398) - 86], [376, Y(376) - 70]], 8);
            s += g(id, 'peripheral_protein', fill(path(pp), `url(#${id}-protein)`, '#7A1408', 1.4));
            A.peripheral_protein = [[414, Y(414) - 84]];
            // sugar chains (glycoproteins and glycolipids) on the outer face
            let sg = '';
            const chain = (x0, y0, steps, col) => {
                let x = x0, y = y0, out = '';
                steps.forEach(([dx, dy]) => { const nx = x + dx, ny = y + dy; out += `<line x1="${x}" y1="${R1(y)}" x2="${nx}" y2="${R1(ny)}" style="stroke:#9A6A10" stroke-width="1"/>` + circ([nx, ny], 3.6, col, '#9A6A10', 0.7); x = nx; y = ny; });
                return out;
            };
            [[150, 'sugar'], [300, 'sugar2'], [520, 'sugar'], [640, 'sugar2'], [790, 'sugar']].forEach(([x, c], k) => {
                const base = k % 2 ? Y(x) - 86 : Y(x) - 52 - (inProt(x) ? 44 : 0);
                sg += chain(x, base, [[0, -9], [-6, -8], [-6, -7]], PX[c]) + chain(x, base - 9, [[7, -8], [6, -8]], PX[c]);
            });
            s += g(id, 'sugar', sg);
            A.sugar = [[150, Y(150) - 52 - 24]];
            return { svg: s, anchors: A };
        }
    });

    // Fig 8.9 Ribosome: the large and small subunits apart and joined
    add('ribosome', {
        title: 'Ribosome (Fig 8.9)', W: 620, H: 320, cols: { left: 120, right: 500, top: 10, bottom: 310 },
        parts: { ribosome_large: ['Large\nsubunit', 'left'], ribosome_small: ['Small\nsubunit', 'left'] },
        default_labels: ['ribosome_large', 'ribosome_small'],
        draw(id) {
            const a = CELL.ribosome(id, { c: [250, 160], s: 150, apart: true });
            const b = CELL.ribosome(id, { c: [430, 170], s: 170, part: 'ribosome_joined' });
            const arrow = `<path d="M250,150 L250,190" style="fill:none;stroke:#6B6F7A" stroke-width="2"/><path d="M243,182 L250,194 L257,182" style="fill:none;stroke:#6B6F7A" stroke-width="2"/>`;
            return { svg: moreDefs(id) + a.svg + arrow + b.svg, anchors: { ribosome_large: a.at.ribosome_large, ribosome_small: a.at.ribosome_small } };
        }
    });

    // Fig 8.10 (b) Cilium / flagellum in cross-section: the 9 + 2 axoneme
    add('axoneme', {
        title: 'Section of cilium / flagellum: the 9 + 2 array (Fig 8.10 b)',
        W: 760, H: 470, cols: { left: 200, right: 560, top: 10, bottom: 460 },
        parts: { plasma_membrane: ['Plasma\nmembrane', 'right'], doublet: ['Peripheral\nmicrotubules\n(doublets)', 'right'], interdoublet_bridge: ['Interdoublet\nbridge', 'right'],
            central_microtubule: ['Central\nmicrotubule', 'right'], radial_spoke: ['Radial\nspoke', 'left'], central_sheath: ['Central\nsheath', 'left'] },
        default_labels: ['plasma_membrane', 'doublet', 'interdoublet_bridge', 'central_microtubule', 'radial_spoke', 'central_sheath'],
        draw(id) {
            const C0 = [380, 236], R0 = 196, Rd = 150, A = {};
            let s = moreDefs(id) + g(id, 'plasma_membrane', circ(C0, R0, PX.axon, PX.mem, 9));
            A.plasma_membrane = [[C0[0] + R0 * Math.cos(-1.1), C0[1] + R0 * Math.sin(-1.1)]];
            const at = (r, t) => [C0[0] + r * Math.cos(t), C0[1] + r * Math.sin(t)];
            let spokes = '', links = '', dbl = '';
            for (let k = 0; k < 9; k++) {
                const t = -Math.PI / 2 + 2 * Math.PI * k / 9, tn = t + 2 * Math.PI / 9;
                const a = at(Rd, t - 0.07), b = at(Rd + 4, t + 0.1);
                spokes += `<path d="M${R1(at(Rd - 22, t - 0.07)[0])},${R1(at(Rd - 22, t - 0.07)[1])} L${R1(at(70, t)[0])},${R1(at(70, t)[1])}" style="fill:none;stroke:${PX.tubule}" stroke-width="3"/>`
                    + circ(at(66, t), 6, PX.tubule);
                links += `<path d="M${R1(at(Rd + 4, t + 0.2)[0])},${R1(at(Rd + 4, t + 0.2)[1])} L${R1(at(Rd - 2, tn - 0.17)[0])},${R1(at(Rd - 2, tn - 0.17)[1])}" style="fill:none;stroke:#3E9A2A" stroke-width="2.4"/>`;
                const bB = at(Rd + 3, t + 0.15);
                dbl += circ(bB, 17, '#FFFFFF', PX.tubule, 3) + circ(a, 20, '#FFFFFF', PX.tubule, 3.2) + circ(a, 6, '#D8DEE6') + circ(bB, 5, '#D8DEE6');
                // dynein arms on the A tubule, reaching towards the next doublet
                dbl += `<path d="M${R1(at(Rd - 12, t - 0.2)[0])},${R1(at(Rd - 12, t - 0.2)[1])} l${R1(-7 * Math.sin(t))},${R1(7 * Math.cos(t))}" style="fill:none;stroke:${PX.tubule}" stroke-width="2.4"/>`;
                if (k === 1) { A.doublet = [b]; A.radial_spoke = [at(110, t)]; }
                if (k === 2) A.interdoublet_bridge = [at(Rd + 2, t + 0.36)];
                void b;
            }
            s += g(id, 'radial_spoke', spokes) + g(id, 'interdoublet_bridge', links) + g(id, 'doublet', dbl);
            // central sheath and the central pair joined by a bridge
            s += g(id, 'central_sheath', `<path d="M${C0[0] - 40},${C0[1] - 58} A70,70 0 0,0 ${C0[0] - 40},${C0[1] + 58}" style="fill:none;stroke:${PX.sheath}" stroke-width="9" stroke-linecap="round"/>`
                + `<path d="M${C0[0] + 40},${C0[1] - 58} A70,70 0 0,1 ${C0[0] + 40},${C0[1] + 58}" style="fill:none;stroke:${PX.sheath}" stroke-width="9" stroke-linecap="round"/>`);
            A.central_sheath = [[C0[0] - 68, C0[1] - 6]];
            s += g(id, 'central_microtubule', `<line x1="${C0[0] - 30}" y1="${C0[1]}" x2="${C0[0] + 30}" y2="${C0[1]}" style="stroke:#3E9A2A" stroke-width="5"/>`
                + circ([C0[0] - 34, C0[1]], 18, '#FFFFFF', PX.tubule, 3.2) + circ([C0[0] + 34, C0[1]], 18, '#FFFFFF', PX.tubule, 3.2));
            A.central_microtubule = [[C0[0] + 46, C0[1] + 10]];
            return { svg: s, anchors: A };
        }
    });

    // Fig 8.12 Chromosome with kinetochore
    add('chromosome', {
        title: 'Chromosome with kinetochore (Fig 8.12)', W: 520, H: 460, cols: { left: 150, right: 360, top: 10, bottom: 450 },
        parts: { chromosome_kinetochore: ['Kinetochore', 'right'], chromosome_centromere: ['Centromere', 'left'], chromosome_chromatid: ['Chromatid', 'left'] },
        default_labels: ['chromosome_kinetochore'],
        draw(id) { const c = CELL.chromosome(id, { c: [250, 230], s: 380, type: 'submetacentric', kinetochore: true, color: 'blue', w: 0.11 }); return { svg: moreDefs(id) + c.svg, anchors: c.at }; }
    });

    // Fig 8.13 Types of chromosomes by the position of the centromere
    add('chromosome_types', {
        title: 'Types of chromosomes based on the position of centromere (Fig 8.13)',
        W: 860, H: 540, cols: { left: 30, right: 840, top: 6, bottom: 470, topY: 24, bottomY: 478 },
        parts: { satellite: ['Satellite', 'top'], secondary_constriction: ['Secondary\nconstriction', 'top'], centromere: ['Centromere', 'bottom'],
            short_arm: ['Short arm', 'top'], long_arm: ['Long arm', 'bottom'] },
        default_labels: ['satellite', 'secondary_constriction', 'short_arm', 'centromere', 'long_arm'],
        label_x: { satellite: 80, secondary_constriction: 270, short_arm: 560, centromere: 330, long_arm: 650 },
        draw(id) {
            let s = moreDefs(id);
            const A = {};
            const kinds = [['metacentric', 180, 330, true], ['submetacentric', 380, 300, false], ['acrocentric', 580, 270, false], ['telocentric', 760, 220, false]];
            const names = { metacentric: 'Metacentric', submetacentric: 'Sub-metacentric', acrocentric: 'Acrocentric', telocentric: 'Telocentric' };
            kinds.forEach(([type, x, L, sat], k) => {
                const c = CELL.chromosome(id, { c: [x, 250 + (330 - L) / 2], s: L, type, satellite: sat, part: type, w: 0.09 * 330 / L });
                s += c.svg + `<text x="${x}" y="${530}" font-size="15" text-anchor="middle" font-style="italic" style="fill:var(--pencil,#6B6F7A)">${names[type]}</text>`;
                if (k === 0) { A.satellite = c.at[`${type}_satellite`]; A.secondary_constriction = c.at[`${type}_secondary_constriction`]; }
                A.centromere = (A.centromere || []).concat(k < 2 ? c.at[`${type}_centromere`] : []);
                if (k === 2) { A.short_arm = c.at[`${type}_short_arm`]; A.long_arm = c.at[`${type}_long_arm`]; }
            });
            return { svg: s, anchors: A };
        }
    });

    /* ---- cell types (Fig 8.1), reused by the tissue figures later --------------- */
    const cap = (x, y, a, b) => `<text x="${x}" y="${y}" font-size="16" text-anchor="middle" style="fill:var(--ink,#22357A)">${a}<tspan x="${x}" dy="18" font-size="14" style="fill:var(--pencil,#6B6F7A)">${b}</tspan></text>`;
    function shapeDefs(id) {
        return `<defs><radialGradient id="${id}-rbc" cx="0.5" cy="0.5" r="0.6"><stop offset="0" stop-color="#F9C4CF"/><stop offset="0.35" stop-color="#F48FA6"/><stop offset="0.75" stop-color="#E0457A"/><stop offset="1" stop-color="#A81E52"/></radialGradient>`
            + `<radialGradient id="${id}-wbc" cx="0.4" cy="0.35" r="0.8"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E9D7EE"/></radialGradient>`
            + `<linearGradient id="${id}-epi" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#F6F6F8"/><stop offset="1" stop-color="#DADDE6"/></linearGradient>`
            + `<linearGradient id="${id}-nerve" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F57CA5"/><stop offset="1" stop-color="#C21E5A"/></linearGradient>`
            + `<linearGradient id="${id}-trach" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E86A86"/><stop offset="0.5" stop-color="#C83A5C"/><stop offset="1" stop-color="#8E1E3A"/></linearGradient></defs>`;
    }
    CELL.rbc = (id, o) => {   // biconcave disc seen face-on: pale centre, dark rim
        return g(id, o.part || 'rbc', `<circle cx="${R1(o.c[0])}" cy="${R1(o.c[1])}" r="${R1(o.s / 2)}" style="fill:url(#${id}-rbc);stroke:#8E1E46" stroke-width="1.2"/>`);
    };
    CELL.neuron = (id, o) => {   // cell body with branched dendrites and one long axon
        const T = frame(o), R = rng(o.seed || 4);
        let s = '';
        const branch = (x, y, a, len, w, depth) => {
            const x2 = x + len * Math.cos(a), y2 = y + len * Math.sin(a), mx = (x + x2) / 2 + (R() - 0.5) * len * 0.3, my = (y + y2) / 2 + (R() - 0.5) * len * 0.3;
            s += `<path d="M${R1(T(x, y)[0])},${R1(T(x, y)[1])} Q${R1(T(mx, my)[0])},${R1(T(mx, my)[1])} ${R1(T(x2, y2)[0])},${R1(T(x2, y2)[1])}" style="fill:none;stroke:url(#${id}-nerve)" stroke-width="${R1(w)}" stroke-linecap="round"/>`;
            if (depth > 0) { branch(x2, y2, a - 0.4 - R() * 0.3, len * 0.62, w * 0.6, depth - 1); branch(x2, y2, a + 0.35 + R() * 0.3, len * 0.55, w * 0.6, depth - 1); }
        };
        [-2.6, -1.7, -0.9, 2.2, 1.4].forEach(a => branch(0, 0, a, 0.16, o.s * 0.018, 2));
        branch(0, 0, 0.12, 0.42, o.s * 0.014, 2);           // axon
        s += `<circle cx="${R1(T(0, 0)[0])}" cy="${R1(T(0, 0)[1])}" r="${R1(o.s * 0.045)}" style="fill:url(#${id}-nerve);stroke:#8E1442" stroke-width="1"/>`
            + `<circle cx="${R1(T(0, 0)[0])}" cy="${R1(T(0, 0)[1])}" r="${R1(o.s * 0.016)}" style="fill:#7A0E36"/>`;
        return g(id, o.part || 'neuron', s);
    };

    /* ==========================================================================
       Chapter 8 · Fig 8.1 Different shapes of cells
       Shape follows function: round biconcave RBCs, amoeboid WBCs, long narrow
       columnar epithelial cells, branched long nerve cells, an elongated tracheid,
       round and oval mesophyll cells.
       ========================================================================== */
    add('cell_shapes', {
        title: 'Different shapes of cells (Fig 8.1)', W: 900, H: 600, cols: { left: 0, right: 900, top: 6, bottom: 594 },
        parts: { rbc: ['Red blood cells', 'bottom'], wbc: ['White blood cells', 'bottom'], columnar: ['Columnar epithelial cells', 'bottom'],
            neuron: ['Nerve cell', 'bottom'], tracheid: ['A tracheid', 'bottom'], mesophyll: ['Mesophyll cells', 'bottom'] },
        default_labels: [],
        draw(id) {
            let s = cellDefs(id) + shapeDefs(id);
            const A = {};
            // red blood cells: face-on discs and one in side view (biconcave)
            s += g(id, 'rbc', CELL.rbc(id, { c: [110, 90], s: 56, part: '' }) + CELL.rbc(id, { c: [178, 86], s: 56, part: '' }) + CELL.rbc(id, { c: [118, 160], s: 56, part: '' })
                + `<path d="M162,150 C176,138 214,138 224,150 C230,158 222,166 210,160 C200,156 186,156 176,162 C164,168 156,158 162,150 Z" style="fill:url(#${id}-rbc);stroke:#8E1E46" stroke-width="1.2"/>`);
            A.rbc = [[150, 120]];
            s += cap(150, 220, 'Red blood cells', '(round and biconcave)');
            // white blood cells: irregular (amoeboid) outlines with lobed nuclei
            let w = '';
            [[400, 82, 30, 0], [470, 70, 26, 1], [450, 140, 32, 2], [520, 130, 24, 3]].forEach(([x, y, r, k]) => {
                const R = rng(30 + k), pts = Array.from({ length: 9 }, (_, j) => { const t = 2 * Math.PI * j / 9, rr = r * (0.75 + R() * 0.45); return [x + rr * Math.cos(t), y + rr * Math.sin(t)]; });
                w += fill(path(blob(pts, 8)), `url(#${id}-wbc)`, '#7A5A8C', 1.2)
                    + `<path d="M${x - r * 0.4},${y} C${x - r * 0.4},${y - r * 0.5} ${x},${y - r * 0.3} ${x + r * 0.1},${y} C${x + r * 0.2},${y + r * 0.3} ${x + r * 0.45},${y + r * 0.2} ${x + r * 0.45},${y - r * 0.1}" style="fill:none;stroke:#C2307E" stroke-width="${R1(r * 0.28)}" stroke-linecap="round"/>`;
            });
            s += g(id, 'wbc', w);
            A.wbc = [[450, 110]];
            s += cap(460, 220, 'White blood cells', '(amoeboid)');
            // columnar epithelial cells: tall, narrow, side by side, nucleus near the base
            let ep = '';
            for (let k = 0; k < 6; k++) {
                const x = 664 + k * 30;
                ep += `<path d="M${x},40 C${x + 2},36 ${x + 26},36 ${x + 28},40 L${x + 29},178 C${x + 26},184 ${x + 2},184 ${x - 1},178 Z" style="fill:url(#${id}-epi);stroke:#4A4E5A" stroke-width="1.3"/>`
                    + `<ellipse cx="${x + 14}" cy="140" rx="5" ry="10" style="fill:#C4C7D2;stroke:#4A4E5A" stroke-width="1"/><circle cx="${x + 14}" cy="140" r="1.6" style="fill:#4A4E5A"/>`;
            }
            s += g(id, 'columnar', ep);
            A.columnar = [[750, 110]];
            s += cap(752, 220, 'Columnar epithelial cells', '(long and narrow)');
            // nerve cell: branched and long
            s += CELL.neuron(id, { c: [210, 400], s: 420, part: 'neuron' });
            A.neuron = [[210, 400]];
            s += cap(300, 560, 'Nerve cell', '(branched and long)');
            // a tracheid: elongated, tapering ends, pitted lignified wall
            let tr = `<path d="M560,268 C576,300 584,380 580,440 C578,480 568,512 556,540 C548,512 540,470 542,420 C544,360 550,300 560,268 Z" style="fill:url(#${id}-trach);stroke:#6E1028" stroke-width="1.6"/>`
                + `<path d="M560,290 C568,330 572,400 570,450 C568,490 562,512 556,526" style="fill:none;stroke:#F6C2CF" stroke-width="2" opacity="0.7"/>`;
            for (let k = 0; k < 13; k++) { const y = 300 + k * 17, x = 561 + 8 * Math.sin(k); tr += `<ellipse cx="${R1(x)}" cy="${y}" rx="3.4" ry="4.2" style="fill:#F6D2DA;stroke:#7A1A34" stroke-width="0.9"/>`; }
            s += g(id, 'tracheid', tr);
            A.tracheid = [[562, 400]];
            s += cap(560, 566, 'A tracheid', '(elongated)');
            // mesophyll cells: round and oval, packed, full of chloroplasts
            let ms = `<rect x="690" y="290" width="170" height="210" rx="4" style="fill:#C9E58E"/>`;
            const cells = [[715, 312, 22, 20], [758, 308, 22, 18], [802, 314, 24, 20], [842, 316, 18, 22], [712, 360, 20, 24], [756, 356, 24, 26], [802, 362, 22, 24], [842, 366, 18, 24],
                [714, 412, 22, 24], [758, 410, 22, 24], [802, 414, 24, 26], [842, 416, 18, 24], [716, 462, 22, 22], [760, 462, 24, 22], [806, 466, 22, 22], [844, 466, 16, 22]];
            cells.forEach(([x, y, rx, ry], k) => {
                ms += `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" style="fill:#E3F2B4;stroke:#1E2A10" stroke-width="2.4"/>`;
                const R = rng(70 + k);
                for (let j = 0; j < 7; j++) { const t = 2 * Math.PI * j / 7 + R(), q = [x + (rx - 5) * Math.cos(t), y + (ry - 5) * Math.sin(t)]; ms += `<ellipse cx="${R1(q[0])}" cy="${R1(q[1])}" rx="2.6" ry="1.8" transform="rotate(${R1(t * 57.3)} ${R1(q[0])} ${R1(q[1])})" style="fill:#2E6E14"/>`; }
            });
            s += g(id, 'mesophyll', ms);
            A.mesophyll = [[775, 400]];
            s += cap(775, 528, 'Mesophyll cells', '(round and oval)');
            return { svg: s, anchors: A };
        }
    });

    /* ==========================================================================
       Chapter 8 · Fig 8.2 A typical eukaryotic cell compared with other organisms
       (sizes: eukaryotic cell 10–20 µm, bacteria 1–2 µm, PPLO about 0.1 µm,
       viruses 0.02–0.2 µm). The eukaryotic cell is built from the cell components.
       ========================================================================== */
    add('cell_size_comparison', {
        title: 'A typical eukaryotic cell compared with bacteria, PPLO and viruses (Fig 8.2)', W: 820, H: 500, cols: { left: 0, right: 820, top: 6, bottom: 494 },
        parts: { eukaryotic_cell: ['A typical eukaryotic cell', 'bottom'], bacteria: ['Typical bacteria', 'right'], pplo: ['PPLO', 'right'], viruses: ['Viruses', 'right'] },
        default_labels: [],
        draw(id) {
            let s = cellDefs(id);
            const A = {};
            // eukaryotic cell (components at icon detail)
            const body = blob([[110, 90], [250, 70], [370, 110], [390, 250], [350, 380], [230, 410], [110, 370], [80, 230]], 10);
            let e = fill(path(body), P.cytoAnimal, '#6F8F3A', 2.6);
            const nu = CELL.nucleus(id, { c: [232, 230], s: 120, part: '', seed: 3 });
            e += CELL.er(id, { c: [232, 140], s: 120, a: 0, kind: 'rough', part: '', seed: 6 }).svg + nu.svg
                + CELL.er(id, { c: [140, 250], s: 90, a: 90, kind: 'rough', part: '', seed: 8 }).svg
                + CELL.er(id, { c: [324, 240], s: 90, a: 90, kind: 'rough', part: '', seed: 9 }).svg;
            [[150, 340, 20], [230, 352, -10], [312, 336, 30], [150, 140, -40]].forEach(([x, y, a]) => { e += CELL.mitochondrion(id, { c: [x, y], s: 50, a, part: '' }).svg; });
            e += CELL.golgi(id, { c: [320, 140], s: 50, a: 30, part: '' }).svg;
            s += g(id, 'eukaryotic_cell', e);
            A.eukaryotic_cell = [[232, 230]];
            s += cap(236, 450, 'A typical eukaryotic cell', '(10–20 µm)');
            // bacteria: rods with flagella
            let b = '';
            [[560, 70, -12], [640, 92, 20]].forEach(([x, y, a]) => {
                const T = frame({ c: [x, y], s: 70, a });
                b += fill(path(capsule(0.34).map(q => T(...q))), '#F2E2A8', '#5A4A1A', 1.4) + fill(path(capsule(0.24).map(([px, py]) => T(px * 0.9, py * 0.9))), '#F9F0CC', 'none', 0);
                [[0.5, 0], [-0.5, 0], [0.42, 0.12]].forEach(([px, py], k) => {
                    const p0 = T(px, py), p1 = T(px + (px > 0 ? 0.3 : -0.3), py + 0.12), p2 = T(px + (px > 0 ? 0.55 : -0.55), py - 0.1);
                    b += `<path d="M${R1(p0[0])},${R1(p0[1])} Q${R1(p1[0])},${R1(p1[1])} ${R1(p2[0])},${R1(p2[1])}" style="fill:none;stroke:#5A4A1A" stroke-width="1.2"/>`; void k;
                });
            });
            s += g(id, 'bacteria', b);
            A.bacteria = [[600, 80]];
            s += cap(610, 150, 'Typical bacteria', '(1–2 µm)');
            // PPLO: very small, no cell wall, varied shapes
            let pl = '';
            [[586, 232, 6], [604, 226, 5], [622, 236, 6], [594, 248, 5], [612, 252, 6], [632, 246, 4]].forEach(([x, y, r]) => { pl += circ([x, y], r, '#FBF6E4', '#5A4A1A', 1); });
            s += g(id, 'pplo', pl);
            A.pplo = [[610, 240]];
            s += cap(610, 286, 'PPLO', '(about 0.1 µm)');
            // viruses: tiny particles
            let v = '';
            const R = rng(17);
            for (let k = 0; k < 40; k++) v += circ([586 + R() * 48, 356 + R() * 34], 1.4, '#3A2A10');
            s += g(id, 'viruses', v);
            A.viruses = [[610, 372]];
            s += cap(610, 420, 'Viruses', '(0.02–0.2 µm)');
            return { svg: s, anchors: A };
        }
    });

    /* ==========================================================================
       Chapter 8 · beyond the book: the prokaryotic (bacterial) cell of 8.4, drawn
       from the text. Cell envelope of three layers (glycocalyx, cell wall, plasma
       membrane), mesosome (infolding of the membrane), nucleoid (naked circular
       genomic DNA), plasmids, 70S ribosomes, inclusion bodies; flagellum (filament,
       hook, basal body), pili and fimbriae.
       ========================================================================== */
    add('prokaryotic_cell', {
        title: 'A prokaryotic (bacterial) cell, labelled from the text of section 8.4',
        W: 940, H: 470, cols: { left: 170, right: 790, top: 10, bottom: 460 },
        parts: { glycocalyx: ['Glycocalyx', 'left'], cell_wall: ['Cell wall', 'left'], plasma_membrane: ['Plasma membrane', 'left'],
            mesosome: ['Mesosome', 'left'], nucleoid: ['Nucleoid\n(genomic DNA)', 'right'], plasmid: ['Plasmid', 'right'], ribosomes: ['Ribosomes (70S)', 'right'],
            inclusion: ['Inclusion bodies', 'left'], pili: ['Pili', 'right'], fimbriae: ['Fimbriae', 'right'], filament: ['Flagellum: filament', 'right'],
            hook: ['hook', 'right'], basal_body: ['basal body', 'right'], cytoplasm: ['Cytoplasm', 'right'] },
        default_labels: ['glycocalyx', 'cell_wall', 'plasma_membrane', 'mesosome', 'inclusion', 'nucleoid', 'plasmid', 'ribosomes', 'cytoplasm', 'pili', 'fimbriae', 'filament', 'hook', 'basal_body'],
        draw(id) {
            let s = cellDefs(id);
            const A = {}, T = frame({ c: [450, 236], s: 470 });
            const shape = w => capsule(w).map(q => T(...q));
            // fimbriae: many short bristles all over; pili: a few longer tubes
            let fb = '', pi = '';
            const rim = shape(0.4);
            rim.forEach((q, k) => { if (k % 2) return; const c = T(0, 0), v = [q[0] - c[0], q[1] - c[1]], m = Math.hypot(...v); fb += `<line x1="${R1(q[0])}" y1="${R1(q[1])}" x2="${R1(q[0] + v[0] / m * 12)}" y2="${R1(q[1] + v[1] / m * 12)}" style="stroke:#8A6A2A" stroke-width="1"/>`; });
            [[0.12, -1], [-0.18, -1], [0.05, 1]].forEach(([x, sd]) => { const a = T(x, sd * 0.19), b = T(x + 0.02, sd * 0.29); pi += `<line x1="${R1(a[0])}" y1="${R1(a[1])}" x2="${R1(b[0])}" y2="${R1(b[1])}" style="stroke:#8A6A2A" stroke-width="2.4" stroke-linecap="round"/>`; });
            s += g(id, 'fimbriae', fb) + g(id, 'pili', pi);
            A.fimbriae = [rim[6]]; A.pili = [T(0.13, -0.27)];
            // flagellum: basal body in the envelope, a short curved hook, then the long wavy filament
            const bb = T(0.5, 0.02);
            const fil = Array.from({ length: 40 }, (_, j) => { const t = j / 39; return T(0.56 + 0.34 * t, 0.06 + 0.05 * Math.sin(t * 12)); });
            s += g(id, 'filament', line(path(fil, false), '#4E3A10', 2.6));
            s += g(id, 'hook', line(`M${R1(bb[0] + 6)},${R1(bb[1])} q10,2 14,12`, '#4E3A10', 4));
            s += g(id, 'basal_body', `<rect x="${R1(bb[0] - 10)}" y="${R1(bb[1] - 8)}" width="16" height="16" rx="3" style="fill:#C9A04A;stroke:#4E3A10" stroke-width="1.2"/>`);
            A.filament = [fil[26]]; A.hook = [[bb[0] + 16, bb[1] + 8]]; A.basal_body = [bb];
            // envelope: glycocalyx (outer, pale), cell wall, plasma membrane; then cytoplasm
            s += g(id, 'glycocalyx', fill(path(shape(0.4)), '#EAF4FB', '#9FBFD8', 1.4, ' stroke-dasharray="5 4"'));
            s += g(id, 'cell_wall', fill(path(capsule(0.34).map(([x, y]) => T(x * 0.96, y))), `url(#${id}-wall)`, '#5A3020', 1.4));
            s += g(id, 'plasma_membrane', fill(path(capsule(0.3).map(([x, y]) => T(x * 0.93, y))), P.pm, '#6F8A1E', 1));
            const cy = capsule(0.27).map(([x, y]) => T(x * 0.915, y));
            s += g(id, 'cytoplasm', fill(path(cy), '#FBF3D5', 'none', 0));
            A.glycocalyx = [T(-0.4, -0.2)]; A.cell_wall = [T(-0.47, -0.04)]; A.plasma_membrane = [T(-0.36, 0.14)]; A.cytoplasm = [T(0.3, 0.09)];
            // mesosome: the plasma membrane folded inwards
            const ms = T(-0.22, 0.135);
            let me = '';
            for (let k = 0; k < 3; k++) me += `<path d="M${R1(ms[0] - 22 + k * 4)},${R1(ms[1])} q${8 - k * 2},${-30 + k * 6} ${30 - k * 8},${-34 + k * 8}" style="fill:none;stroke:#8FA82E" stroke-width="3" stroke-linecap="round"/>`;
            s += g(id, 'mesosome', me);
            A.mesosome = [[ms[0] - 6, ms[1] - 22]];
            // nucleoid: a tangled loop of naked DNA, no nuclear membrane
            const R = rng(41), loop = [];
            for (let k = 0; k < 26; k++) { const t = 2 * Math.PI * k / 26; loop.push([0.02 + (0.14 + 0.05 * R()) * Math.cos(t), (0.07 + 0.03 * R()) * Math.sin(t)]); }
            s += g(id, 'nucleoid', `<path d="${path(blob(loop.map(q => T(...q)), 6))}" style="fill:#F4E3B4;stroke:#7A3A8A" stroke-width="2.2" opacity="0.95"/>`
                + `<path d="${path(blob(loop.map(([x, y]) => T(x * 0.7, y * 0.6)), 6))}" style="fill:none;stroke:#7A3A8A" stroke-width="1.6"/>`);
            A.nucleoid = [T(0.12, -0.03)];
            // plasmids: small circles of DNA
            s += g(id, 'plasmid', circ(T(0.3, -0.06), 9, 'none', '#7A3A8A', 2) + circ(T(-0.2, -0.07), 7, 'none', '#7A3A8A', 2));
            A.plasmid = [T(0.3, -0.06 - 0.02)];
            // ribosomes and inclusion bodies
            const rb = CELL.ribosomes(id, { n: 40, box: [190, 190, 470, 100], inside: q => inPoly(q, cy), avoid: [[T(0.02, 0), 72], [T(-0.22, 0.1), 26]], seed: 44, r: 2 });
            s += rb.svg; A.ribosomes = [T(0.36, 0.06)];
            s += circ(T(0.36, 0.06), 2, P.ribo);
            s += g(id, 'inclusion', circ(T(-0.34, -0.05), 7, '#C7B49A', '#6E5A3A', 1) + circ(T(-0.38, 0.05), 5, '#C7B49A', '#6E5A3A', 1));
            A.inclusion = [T(-0.36, -0.05)];
            return { svg: s, anchors: A };
        }
    });

    /* Centriole (beyond the book's figures): a cartwheel of nine evenly spaced peripheral triplets of
       tubulin, a central proteinaceous hub joined to them by radial spokes (section 8.5.9). */
    add('centriole_cartwheel', {
        title: 'Centriole in cross-section: the cartwheel of nine triplets (section 8.5.9)',
        W: 680, H: 440, cols: { left: 150, right: 520, top: 10, bottom: 430 },
        parts: { triplet: ['Peripheral fibril\n(triplet)', 'right'], hub: ['Hub', 'left'], spoke: ['Radial spoke', 'left'], linker: ['Link between\ntriplets', 'right'] },
        default_labels: ['triplet', 'hub', 'spoke', 'linker'],
        draw(id) {
            const C0 = [340, 220], R0 = 150, A = {};
            let tri = '', sp = '', lk = '';
            const at = (r, t) => [C0[0] + r * Math.cos(t), C0[1] + r * Math.sin(t)];
            for (let k = 0; k < 9; k++) {
                const t = -Math.PI / 2 + 2 * Math.PI * k / 9, tt = t + Math.PI / 2 - 0.55;
                const ux = Math.cos(tt), uy = Math.sin(tt), c = at(R0, t);
                [-1, 0, 1].forEach(j => { tri += circ([c[0] + j * 24 * ux, c[1] + j * 24 * uy], 13, '#FFF6DE', '#7A5010', 2.6); });
                sp += `<line x1="${R1(at(32, t)[0])}" y1="${R1(at(32, t)[1])}" x2="${R1(c[0] - 24 * ux * 1)}" y2="${R1(c[1] - 24 * uy * 1)}" style="stroke:#7A5010" stroke-width="2.2"/>`;
                const n = at(R0, t + 2 * Math.PI / 9), nx = Math.cos(tt + 2 * Math.PI / 9), ny = Math.sin(tt + 2 * Math.PI / 9);
                lk += `<line x1="${R1(c[0] + 24 * ux)}" y1="${R1(c[1] + 24 * uy)}" x2="${R1(n[0] - 24 * nx)}" y2="${R1(n[1] - 24 * ny)}" style="stroke:#3E9A2A" stroke-width="2"/>`;
                if (k === 1) { A.triplet = [[c[0] + 24 * ux, c[1] + 24 * uy]]; A.spoke = [at(90, t)]; }
                if (k === 2) A.linker = [mid([c[0] + 24 * ux, c[1] + 24 * uy], [n[0] - 24 * nx, n[1] - 24 * ny])];
            }
            const s = g(id, 'spoke', sp) + g(id, 'linker', lk) + g(id, 'triplet', tri) + g(id, 'hub', circ(C0, 30, '#F2C46A', '#7A5010', 2.4));
            A.hub = [[C0[0] - 26, C0[1]]];
            return { svg: s, anchors: A };
        }
    });

    F.bio.cell = Object.assign({ defs: cellDefs, moreDefs, P, PX, frame, capsule, blob, ellipse, inset, inPoly }, CELL);
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
