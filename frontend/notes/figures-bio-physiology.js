/* ==========================================================================
   Biology figures, unit "Human Physiology" (NCERT Class 11, chapters 14–19).
   Load after figures.js and figures-bio.js. Chapter 14's tools live in
   figures-bio.js; this file holds the later chapters.

     Chapter 15, Body Fluids and Circulation:
       anatomy bases  formed_elements (Fig 15.1), heart_section (Fig 15.2)
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.bio) throw new Error('figures-bio-physiology.js needs figures.js and figures-bio.js loaded first');
    const { num } = F.kit;
    const { C, tube, rad, pt, poly } = F.bio.kit;
    const X = Object.assign({}, C, {
        eosin: 'var(--bio-eosin, #E8794C)', baso: 'var(--bio-baso, #4B4596)', neutro: 'var(--bio-neutro, #E7B9CF)', wbc: 'var(--bio-wbc, #E6EDF8)',
        nucDark: 'var(--bio-nuc-dark, #5B3A8C)', nodal: 'var(--bio-nodal, #F2C230)', mixed: 'var(--bio-mixed, #9B5FA8)',
        lymph: 'var(--bio-lymph, #F4F1C9)', valve: 'var(--bio-valve, #F7EFE0)'
    });
    const add = F.bio.addBase;

    /* ---- helpers ------------------------------------------------------------ */
    const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const g = (id, part, body, extra = '') => `<g data-figpart="${id}:${part}"${extra}>${body}</g>`;
    const ell = (c, rx, ry, fill, a = 0, w = 1.2, stroke = X.line) => `<ellipse cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" rx="${num(rx, 1)}" ry="${num(ry, 1)}"${a ? ` transform="rotate(${num(a, 1)} ${num(c[0], 1)} ${num(c[1], 1)})"` : ''} style="fill:${fill};stroke:${stroke}" stroke-width="${w}"/>`;
    const dot = (c, r, fill) => `<circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="${num(r, 1)}" style="fill:${fill}"/>`;
    const shape = (d, fill, w = 1.6, extra = '') => `<path d="${d}" style="fill:${fill};stroke:${X.line}" stroke-width="${w}" stroke-linejoin="round"${extra}/>`;
    const stroke = (d, color, w = 1.4, extra = '') => `<path d="${d}" style="fill:none;stroke:${color}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
    // points inside a circle of radius r around c, kept out of the given ellipses (a nucleus)
    function inCircle(c, r, n, seed, avoid = []) {
        const R = rng(seed), out = [];
        for (let k = 0; k < n * 30 && out.length < n; k++) {
            const a = R() * 2 * Math.PI, d = Math.sqrt(R()) * r, q = [c[0] + d * Math.cos(a), c[1] + d * Math.sin(a)];
            if (avoid.every(([e, rx, ry]) => ((q[0] - e[0]) / rx) ** 2 + ((q[1] - e[1]) / ry) ** 2 > 1)) out.push(q);
        }
        return out;
    }

    /* ==========================================================================
       Chapter 15 · Fig 15.1 Formed elements of blood
       The cells sit in a band of plasma, as in the book. Each white cell is drawn
       with what identifies it: eosinophil (two-lobed nucleus, coarse orange-red
       granules), basophil (dark blue granules hiding the nucleus), neutrophil
       (nucleus of 3–5 lobes, fine pale granules), monocyte (large, kidney-shaped
       nucleus), lymphocytes (a round nucleus filling the cell); the RBC is a
       disc with a pale centre (biconcave, no nucleus); platelets are fragments.
       ========================================================================== */
    add('formed_elements', {
        title: 'Formed elements of blood: RBC, platelets and the five kinds of white blood cells',
        W: 780, H: 270, cols: { left: 0, right: 780, top: 8, bottom: 262, topY: 34, bottomY: 256 },
        parts: {
            rbc: ['RBC', 'top'], platelets: ['Platelets', 'bottom'], eosinophil: ['Eosinophil', 'top'], basophil: ['Basophil', 'bottom'],
            neutrophil: ['Neutrophil', 'top'], monocyte: ['Monocyte', 'bottom'], t_lymphocyte: ['T lymphocyte', 'top'], b_lymphocyte: ['B lymphocyte', 'bottom']
        },
        default_labels: ['rbc', 'platelets', 'eosinophil', 'basophil', 'neutrophil', 'monocyte', 't_lymphocyte', 'b_lymphocyte'],
        draw(id) {
            const A = {}, Y = 146;
            const rg = (n, stops, cx = 0.38, cy = 0.34) => `<radialGradient id="${id}-${n}" cx="${cx}" cy="${cy}" r="0.75">${stops.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join('')}</radialGradient>`;
            let s = `<defs>${rg('rbc', [[0, '#F7A7A4'], [0.32, '#F07A74'], [0.62, '#D8343B'], [1, '#8E1018']], 0.5, 0.5)}`
                + rg('cyto', [[0, '#FFFFFF'], [0.7, '#E2E8F6'], [1, '#B7C3DE']]) + rg('cytoP', [[0, '#FFF4F8'], [0.7, '#F1D2E0'], [1, '#CFA0B8']])
                + rg('nuc', [[0, '#A77BD0'], [0.6, '#6E3FA5'], [1, '#40206E']]) + rg('nucD', [[0, '#8459C4'], [0.6, '#4B2690'], [1, '#26114F']])
                + rg('plt', [[0, '#D8C2F0'], [1, '#8A63B8']])
                + `<linearGradient id="${id}-plasma" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF7DA"/><stop offset="1" stop-color="#F6E3A6"/></linearGradient></defs>`;
            const cell = (c, r, fill, w = 1.4) => `<circle cx="${c[0]}" cy="${c[1]}" r="${r}" style="fill:url(#${id}-${fill});stroke:#7E6A8C" stroke-width="${w}"/>`;
            s += `<path d="M70,72 L710,72 C766,72 766,220 710,220 L70,220 C14,220 14,72 70,72 Z" style="fill:url(#${id}-plasma);stroke:#B89A4E" stroke-width="1.8"/>`;
            // RBC: a biconcave disc without a nucleus (pale centre, darker rim)
            s += g(id, 'rbc', `<circle cx="72" cy="${Y}" r="22" style="fill:url(#${id}-rbc);stroke:#8E1018" stroke-width="1.2"/>`);
            A.rbc = [[72, Y - 21]];
            // platelets: small irregular fragments of megakaryocytes, with granules
            let pl = '';
            [[146, 134, 0], [164, 148, 40], [140, 156, 80], [160, 126, 120], [176, 162, 20], [130, 142, 60]].forEach(([x, y, a]) => {
                pl += `<path d="M${x - 7},${y} C${x - 6},${y - 5} ${x + 2},${y - 6} ${x + 6},${y - 2} C${x + 8},${y + 3} ${x + 1},${y + 6} ${x - 4},${y + 4} Z" transform="rotate(${a} ${x} ${y})" style="fill:url(#${id}-plt);stroke:#6B4A92" stroke-width="0.9"/>`
                    + dot([x - 1.5, y], 1.2, '#4B2A78') + dot([x + 2, y + 0.6], 1, '#4B2A78');
            });
            s += g(id, 'platelets', pl);
            A.platelets = [[150, 166]];
            // eosinophil: two-lobed nucleus, coarse orange-red granules
            const E = [246, Y];
            let eo = cell(E, 31, 'cytoP');
            inCircle(E, 27, 80, 11, [[[236, 140], 11, 10], [[258, 150], 11, 10]]).forEach(q => { eo += `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="2.7" style="fill:#E4572E;stroke:#B23A1A" stroke-width="0.5"/>`; });
            eo += `<path d="M242,145 Q247,148 250,148" style="fill:none;stroke:#5A2E8E" stroke-width="3"/>`
                + `<ellipse cx="235" cy="140" rx="10.5" ry="9" transform="rotate(-20 235 140)" style="fill:url(#${id}-nuc);stroke:#40206E" stroke-width="1"/>`
                + `<ellipse cx="258" cy="151" rx="10.5" ry="9" transform="rotate(20 258 151)" style="fill:url(#${id}-nuc);stroke:#40206E" stroke-width="1"/>`;
            s += g(id, 'eosinophil', eo);
            A.eosinophil = [[246, Y - 30]];
            // basophil: dense dark-blue granules over a pale, S-shaped nucleus
            const B = [334, Y];
            let ba = cell(B, 27, 'cyto') + `<path d="M322,136 C340,128 346,146 334,150 C322,154 326,168 346,160" style="fill:none;stroke:#C7B2E0" stroke-width="8" stroke-linecap="round"/>`;
            inCircle(B, 23, 50, 21).forEach(q => { ba += `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="3" style="fill:#2F2A7A;stroke:#1C1850" stroke-width="0.5"/>`; });
            s += g(id, 'basophil', ba);
            A.basophil = [[334, Y + 26]];
            // neutrophil: nucleus of 3–5 lobes joined by thin strands, fine pale granules
            const N = [432, Y];
            let ne = cell(N, 31, 'cytoP');
            inCircle(N, 27, 70, 31).forEach(q => { ne += dot(q, 1.1, '#D59AB4'); });
            const lobes = [[414, 140], [426, 156], [440, 140], [452, 154]];
            ne += `<path d="M${lobes.map(pt).join(' L')}" style="fill:none;stroke:#5A2E8E" stroke-width="2.4"/>`;
            lobes.forEach((q, k) => { ne += `<ellipse cx="${q[0]}" cy="${q[1]}" rx="8.4" ry="7.2" transform="rotate(${k * 30} ${q[0]} ${q[1]})" style="fill:url(#${id}-nuc);stroke:#40206E" stroke-width="1"/>`; });
            s += g(id, 'neutrophil', ne);
            A.neutrophil = [[432, Y - 30]];
            // monocyte: the largest; kidney-shaped nucleus, grey-blue cytoplasm
            s += g(id, 'monocyte', cell([530, Y], 36, 'cyto')
                + `<path d="M508,132 C516,116 552,118 556,138 C560,156 548,170 532,166 C526,152 518,150 510,160 C502,154 502,142 508,132 Z" style="fill:url(#${id}-nuc);stroke:#40206E" stroke-width="1.1"/>`);
            A.monocyte = [[530, Y + 34]];
            // lymphocytes: a large round, dark nucleus that nearly fills the cell
            s += g(id, 't_lymphocyte', cell([622, Y], 24, 'cyto') + `<circle cx="623" cy="${Y + 1}" r="18.5" style="fill:url(#${id}-nucD);stroke:#26114F" stroke-width="1"/>`);
            A.t_lymphocyte = [[622, Y - 23]];
            s += g(id, 'b_lymphocyte', cell([708, Y], 26, 'cyto') + `<ellipse cx="705" cy="${Y + 1}" rx="19.5" ry="18.5" style="fill:url(#${id}-nucD);stroke:#26114F" stroke-width="1"/>`);
            A.b_lymphocyte = [[708, Y + 24]];
            return { svg: s, anchors: A };
        },
        label_x: { rbc: 72, platelets: 150, eosinophil: 246, basophil: 334, neutrophil: 432, monocyte: 530, t_lymphocyte: 622, b_lymphocyte: 706 }
    });

    /* ==========================================================================
       Chapter 15 · Fig 15.2 Section of a human heart (front view: the heart's
       right side is on the viewer's left). Walls in section around four
       chambers; the ventricle walls are much thicker than the atria, the left
       ventricle's thickest. Valves: tricuspid (right), bicuspid (left), each held
       by chordae tendineae; semilunar valves at the pulmonary artery and aorta.
       Nodal tissue (yellow): SA node in the right atrium's upper right corner, AV
       node in its lower left corner by the AV septum, the AV bundle (bundle of
       His) through the septum, splitting into right and left bundles down the
       interventricular septum, ending in Purkinje fibres in the ventricle walls.
       ========================================================================== */
    // A shaded illustration, drawn on a 620 × 820 grid (proportions of the book's figure) and scaled into the figure.
    const HK = {
        muscle: '#C23A2B', muscleDk: '#7E1A12', muscleLt: '#E8664D', cavity: '#A8402F', cavityDk: '#6E2219', trab: '#7A2418',
        valve: '#F4E4DA', valveDk: '#C9A99B', chord: '#F6EEE8', oxy: '#E2262E', oxyLt: '#FF8E8E', oxyDk: '#9B1218',
        deoxy: '#2E6CC9', deoxyLt: '#A6CCF7', deoxyDk: '#18468E', nodal: '#F5DF2B', nodalDk: '#A88A0A'
    };
    // a blood vessel: dark rim, body colour, and a soft highlight stripe offset towards the light (upper left)
    const vessel = (d, w, base, lt, dk, off = [-0.22, 0]) =>
        `<path d="${d}" style="fill:none;stroke:${dk}" stroke-width="${w + 5}" stroke-linecap="round" stroke-linejoin="round"/>`
        + `<path d="${d}" style="fill:none;stroke:${base}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`
        + `<path d="${d}" transform="translate(${num(off[0] * w, 1)},${num(off[1] * w, 1)})" style="fill:none;stroke:${lt}" stroke-width="${num(w * 0.22, 1)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>`;
    const HEART = {
        out: 'M62,318 C40,345 30,410 46,465 C60,502 66,545 74,592 C86,652 122,692 192,714 C282,740 380,760 450,778 C470,783 488,776 502,758 C532,722 549,668 550,598 C552,528 548,470 530,424 C516,388 496,362 476,334 C460,310 436,295 410,292 C392,291 380,300 372,312 L262,318 C230,312 190,312 160,318 C130,310 92,306 62,318 Z',
        ra: 'M70,345 C58,372 56,420 68,455 C80,482 128,492 174,484 C200,472 206,430 197,395 C188,360 160,335 120,332 C95,331 79,336 70,345 Z',
        la: 'M392,345 C383,372 386,414 400,440 C415,456 452,454 465,431 C475,400 471,360 452,342 C432,328 404,330 392,345 Z',
        vest: 'M222,350 C232,330 300,322 352,335 C372,346 378,382 368,410 C340,432 260,432 232,406 C219,390 215,368 222,350 Z',
        rv: 'M92,500 C120,486 176,488 216,500 C262,520 302,562 332,622 C352,662 370,700 380,712 C330,714 250,702 180,682 C130,666 100,622 92,572 C88,542 88,516 92,500 Z',
        lv: 'M398,470 C420,455 470,455 505,470 C520,520 522,600 510,660 C500,700 470,726 445,731 C430,700 415,640 405,580 C398,540 395,502 398,470 Z'
    };
    const HS = 0.76, HX = 176, HY = 6;   // grid → figure
    add('heart_section', {
        title: 'Section of the human heart: chambers, valves, great vessels and nodal tissue',
        W: 760, H: 640, cols: { left: 166, right: 612, top: 14, bottom: 630, bottomY: 636 },
        parts: {
            vena_cava: ['Vena cava', 'left'], sa_node: ['Sino-atrial node', 'left'], right_atrium: ['Right atrium', 'left'],
            av_node: ['Atrio-ventricular\nnode', 'left'], chordae_tendineae: ['*Chordae tendineae*', 'left'], right_ventricle: ['Right ventricle', 'left'],
            aorta: ['Aorta', 'right'], pulmonary_artery: ['Pulmonary artery', 'right'], pulmonary_veins: ['Pulmonary veins', 'right'],
            left_atrium: ['Left atrium', 'right'], bundle_of_his: ['Bundle of His', 'right'], left_ventricle: ['Left ventricle', 'right'],
            interventricular_septum: ['Interventricular\nseptum', 'right'], apex: ['Apex', 'right'],
            tricuspid_valve: ['Tricuspid valve', 'left'], bicuspid_valve: ['Bicuspid (mitral)\nvalve', 'right'], semilunar_valves: ['Semilunar valves', 'right'],
            purkinje_fibres: ['Purkinje fibres', 'right'], interatrial_septum: ['Inter-atrial septum', 'right'], av_septum: ['Atrio-ventricular\nseptum', 'left']
        },
        extras: ['purkinje_fibres'],
        default_labels: ['vena_cava', 'sa_node', 'right_atrium', 'av_node', 'chordae_tendineae', 'right_ventricle', 'aorta', 'pulmonary_artery',
            'pulmonary_veins', 'left_atrium', 'bundle_of_his', 'left_ventricle', 'interventricular_septum', 'apex'],
        draw(id, o = {}) {
            const ex = (o && o.extras) || new Set(), K = HK;
            const gr = `<defs>
                <radialGradient id="${id}-hm" cx="0.3" cy="0.28" r="0.85"><stop offset="0" stop-color="${K.muscleLt}"/><stop offset="0.55" stop-color="${K.muscle}"/><stop offset="1" stop-color="${K.muscleDk}"/></radialGradient>
                <radialGradient id="${id}-hc" cx="0.5" cy="0.35" r="0.8"><stop offset="0" stop-color="#C9654F"/><stop offset="0.7" stop-color="${K.cavity}"/><stop offset="1" stop-color="${K.cavityDk}"/></radialGradient>
                <linearGradient id="${id}-pm" x1="0" x2="1"><stop offset="0" stop-color="${K.muscleDk}"/><stop offset="0.5" stop-color="${K.muscleLt}"/><stop offset="1" stop-color="${K.muscleDk}"/></linearGradient>
            </defs>`;
            let s = gr;
            // behind the heart: inferior vena cava, the right pulmonary veins, superior vena cava with its tributaries
            s += g(id, 'vena_cava', vessel('M138,610 L138,808', 70, K.deoxy, K.deoxyLt, K.deoxyDk)
                + vessel('M76,206 C50,204 26,198 6,194', 24, K.deoxy, K.deoxyLt, K.deoxyDk, [0, -0.22]) + vessel('M76,234 C48,238 24,244 4,250', 20, K.deoxy, K.deoxyLt, K.deoxyDk, [0, -0.22])
                + vessel('M110,150 L110,334', 76, K.deoxy, K.deoxyLt, K.deoxyDk)
                + `<ellipse cx="110" cy="150" rx="38" ry="12" style="fill:${K.deoxyDk};stroke:${K.deoxyDk}" stroke-width="2"/>`);
            s += g(id, 'pulmonary_veins', vessel('M70,300 C46,296 26,292 8,290', 20, K.oxy, K.oxyLt, K.oxyDk, [0, -0.22]) + vessel('M70,322 C48,326 30,330 14,334', 18, K.oxy, K.oxyLt, K.oxyDk, [0, -0.22])
                + vessel('M462,300 C478,294 492,290 506,288', 20, K.oxy, K.oxyLt, K.oxyDk, [0, -0.22]) + vessel('M470,322 C484,325 496,328 508,332', 18, K.oxy, K.oxyLt, K.oxyDk, [0, -0.22]));
            // the heart in section: muscular wall, then the cavities cut into it
            s += `<path d="${HEART.out}" style="fill:url(#${id}-hm);stroke:${K.muscleDk}" stroke-width="3" stroke-linejoin="round"/>`;
            // the wall's cut edge: a lighter rim inside the outline
            s += `<path d="${HEART.out}" transform="translate(4,3) scale(0.985)" style="fill:none;stroke:${K.muscleLt}" stroke-width="2" opacity="0.5"/>`;
            // septa and apex as their own regions of wall (same shading, so they show only when lit or linked)
            const wallPart = (part, d) => g(id, part, `<path d="${d}" style="fill:url(#${id}-hm);stroke:none"/>`);
            s += wallPart('interventricular_septum', 'M262,470 L398,470 C396,540 404,600 418,660 C428,700 436,720 445,731 L392,716 C370,700 352,662 332,622 C302,562 262,520 216,500 Z')
                + wallPart('interatrial_septum', 'M198,362 L224,356 L228,470 L204,478 Z')
                + wallPart('av_septum', 'M86,486 C110,480 126,482 130,486 L122,500 C110,496 98,496 90,500 Z M206,484 L222,482 L398,470 L402,446 L466,436 L470,472 L404,474 L216,500 Z')
                + wallPart('apex', 'M430,744 C452,744 476,740 496,728 C494,752 476,776 452,778 C440,770 434,758 430,744 Z');
            const cav = (d, part) => g(id, part, `<path d="${d}" style="fill:url(#${id}-hc);stroke:${K.muscleDk}" stroke-width="2.4" stroke-linejoin="round"/>`);
            s += cav(HEART.ra, 'right_atrium') + cav(HEART.la, 'left_atrium') + cav(HEART.vest, 'aortic_vestibule') + cav(HEART.rv, 'right_ventricle') + cav(HEART.lv, 'left_ventricle');
            // openings from atria into ventricles (through the AV septum)
            s += `<path d="M132,478 C142,502 188,506 200,482 L206,512 C180,522 140,520 120,506 Z" style="fill:url(#${id}-hc)"/>`
                + `<path d="M404,436 C414,458 452,460 464,436 L470,474 C450,482 418,482 400,472 Z" style="fill:url(#${id}-hc)"/>`;
            // trabeculae carneae: muscular ridges on the ventricle walls
            let tr = '';
            [[110, 540, 150, 600], [126, 620, 190, 650], [210, 662, 280, 680], [300, 600, 330, 660], [418, 520, 430, 600], [490, 520, 500, 610], [470, 650, 452, 700], [240, 560, 270, 600]].forEach(([a, b, c, d]) => {
                tr += `<path d="M${a},${b} Q${(a + c) / 2 + 12},${(b + d) / 2} ${c},${d}" style="fill:none;stroke:${K.trab}" stroke-width="5" stroke-linecap="round" opacity="0.55"/>`;
            });
            s += tr;
            // papillary muscles, chordae tendineae and the valve leaflets
            const pap = (x, y, h) => `<path d="M${x - 16},${y + h} C${x - 14},${y + 10} ${x - 8},${y} ${x},${y} C${x + 8},${y} ${x + 14},${y + 10} ${x + 16},${y + h} Z" style="fill:url(#${id}-pm);stroke:${K.muscleDk}" stroke-width="1.6"/>`;
            let ch = pap(238, 600, 44) + pap(178, 618, 34) + pap(446, 560, 50);
            [[140, 524], [158, 532], [176, 534], [194, 528], [206, 520]].forEach(([x, y], k) => {
                const tip = k < 3 ? [178, 620] : [238, 602];
                for (let j = -1; j <= 1; j++) ch += `<line x1="${x}" y1="${y}" x2="${tip[0] + j * 6}" y2="${tip[1]}" style="stroke:${K.chord}" stroke-width="1.6" opacity="0.9"/>`;
            });
            [[418, 488], [432, 494], [448, 494], [460, 486]].forEach(([x, y]) => {
                for (let j = -1; j <= 1; j++) ch += `<line x1="${x}" y1="${y}" x2="${446 + j * 6}" y2="562" style="stroke:${K.chord}" stroke-width="1.6" opacity="0.9"/>`;
            });
            s += g(id, 'chordae_tendineae', ch);
            const leaflet = (a, b, tip) => `<path d="M${a[0]},${a[1]} C${a[0] + 4},${tip[1] - 14} ${tip[0] - 8},${tip[1]} ${tip[0]},${tip[1]} C${tip[0] + 8},${tip[1]} ${b[0] - 4},${tip[1] - 14} ${b[0]},${b[1]}" style="fill:${K.valve};stroke:${K.valveDk}" stroke-width="1.4" opacity="0.95"/>`;
            s += g(id, 'tricuspid_valve', leaflet([128, 498], [154, 504], [140, 528]) + leaflet([154, 504], [182, 506], [168, 536]) + leaflet([182, 506], [208, 498], [196, 526]));
            s += g(id, 'bicuspid_valve', leaflet([406, 466], [434, 472], [422, 494]) + leaflet([434, 472], [466, 466], [452, 496]));
            // aortic semilunar valve: three pocket-shaped cusps in the vestibule
            s += g(id, 'semilunar_valves', [[246, 384], [292, 392], [338, 384]].map(([x, y]) =>
                `<path d="M${x - 22},${y - 14} C${x - 20},${y + 14} ${x + 20},${y + 14} ${x + 22},${y - 14} C${x + 10},${y - 2} ${x - 10},${y - 2} ${x - 22},${y - 14} Z" style="fill:${K.valve};stroke:${K.valveDk}" stroke-width="1.4" opacity="0.92"/>`).join(''));
            // nodal tissue: SA node, AV node, bundle of His and its two branches (down each side of the septum, round the apex, up the outer walls)
            const nod = d => `<path d="${d}" style="fill:none;stroke:${K.nodalDk}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" style="fill:none;stroke:${K.nodal}" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round"/>`;
            s += g(id, 'bundle_of_his', nod('M186,412 C204,414 222,420 240,432')
                + nod('M240,432 C268,488 300,560 334,630 C356,676 376,706 392,716 C340,712 250,700 176,676 C128,660 100,612 92,560 C88,534 88,512 92,500')
                + nod('M240,432 C286,500 340,580 384,650 C404,686 420,716 434,738 C462,722 494,690 508,640 C520,580 518,520 506,462'));
            if (ex.has('purkinje_fibres')) {
                let pk = '';
                [[110, 600, -1], [150, 668, -1], [250, 700, 0], [506, 520, 1], [512, 600, 1], [490, 690, 1]].forEach(([x, y, sg]) => {
                    const a = sg ? [x - sg * 24, y - 10] : [x - 10, y - 22], b = sg ? [x - sg * 22, y + 14] : [x + 12, y - 22];
                    pk += `<path d="M${x},${y} L${a[0]},${a[1]} M${x},${y} L${b[0]},${b[1]}" style="fill:none;stroke:${K.nodal}" stroke-width="3" stroke-linecap="round"/>`;
                });
                s += g(id, 'purkinje_fibres', pk);
            }
            s += g(id, 'av_node', `<ellipse cx="184" cy="412" rx="13" ry="19" transform="rotate(20 184 412)" style="fill:${K.nodal};stroke:${K.nodalDk}" stroke-width="2.4"/>`);
            s += g(id, 'sa_node', `<ellipse cx="102" cy="344" rx="19" ry="9" transform="rotate(-12 102 344)" style="fill:${K.nodal};stroke:${K.nodalDk}" stroke-width="2.4"/>`);
            // in front: aorta (arch and its three branches), then the pulmonary trunk crossing in front of it
            s += g(id, 'aorta', vessel('M226,72 C218,44 222,20 232,2', 34, K.oxy, K.oxyLt, K.oxyDk) + vessel('M276,58 C280,34 288,16 298,2', 28, K.oxy, K.oxyLt, K.oxyDk)
                + vessel('M316,70 C326,44 338,24 354,10', 30, K.oxy, K.oxyLt, K.oxyDk)
                + vessel('M204,336 C200,250 188,160 218,106 C244,62 300,62 324,96 C342,122 346,162 340,206', 100, K.oxy, K.oxyLt, K.oxyDk));
            s += g(id, 'pulmonary_artery', vessel('M292,330 C290,272 298,240 338,230 C380,220 420,216 452,212', 64, K.deoxy, K.deoxyLt, K.deoxyDk, [-0.18, -0.16])
                + vessel('M444,210 C458,198 470,192 484,188', 28, K.deoxy, K.deoxyLt, K.deoxyDk, [0, -0.22]) + vessel('M444,222 C460,230 472,236 486,240', 26, K.deoxy, K.deoxyLt, K.deoxyDk, [0, -0.22]));
            const T = q => [HX + HS * q[0], HY + HS * q[1]];
            const A = {
                vena_cava: [[96, 252], [128, 740]], sa_node: [[96, 344]], right_atrium: [[118, 400]], av_node: [[180, 414]], chordae_tendineae: [[190, 566]],
                right_ventricle: [[140, 604]], aorta: [[236, 150]], pulmonary_artery: [[396, 220]], pulmonary_veins: [[496, 290], [498, 330]],
                left_atrium: [[428, 384]], bundle_of_his: [[318, 556]], left_ventricle: [[470, 600]], interventricular_septum: [[398, 660]],
                apex: [[472, 776]], tricuspid_valve: [[168, 530]], bicuspid_valve: [[440, 488]], semilunar_valves: [[292, 396]],
                interatrial_septum: [[382, 330]], av_septum: [[110, 492]]
            };
            if (ex.has('purkinje_fibres')) A.purkinje_fibres = [[512, 600]];
            Object.keys(A).forEach(k => { A[k] = A[k].map(T); });
            return { svg: `<g transform="translate(${HX},${HY}) scale(${HS})">${s}</g>`, anchors: A };
        }
    });

    /* ==========================================================================
       Shared by the tools below
       ========================================================================== */
    const { checkParams, esc } = F.kit;
    const { tx, figure, leaders, arrow, COL, bez } = F.bio.kit;
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const slug = s => String(s).replace(/[*$\\{}]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '') || 'x';
    const textW = (s, size) => Math.max(...String(s).split('\n').map(l => l.replace(/[*_]/g, '').length)) * size * 0.5;
    const glow = on => on ? ` style="filter:drop-shadow(0 0 3px ${X.hl})"` : '';
    // a path made of cubic segments [[p0, c1, c2, p3], …] → dense points, with the cumulative length at each
    function sampleCubics(segs, per = 30) {
        const pts = [];
        segs.forEach((s, k) => { for (let i = k ? 1 : 0; i <= per; i++) pts.push(bez(s[0], s[1], s[2], s[3], i / per)); });
        const L = [0];
        for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
        return { pts, L, total: L[L.length - 1] };
    }
    function along(s, f) {   // point and direction at fraction f of the length
        const d = clamp(f, 0, 1) * s.total;
        let i = 1;
        while (i < s.L.length - 1 && s.L[i] < d) i++;
        const a = s.pts[i - 1], b = s.pts[i], u = (d - s.L[i - 1]) / ((s.L[i] - s.L[i - 1]) || 1);
        return { p: [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u], dir: [b[0] - a[0], b[1] - a[1]] };
    }
    const cubicD = segs => 'M' + pt(segs[0][0]) + segs.map(s => ` C${pt(s[1])} ${pt(s[2])} ${pt(s[3])}`).join('');
    // a small filled arrowhead at p pointing along dir
    function head(p, dir, color, size = 9) {
        const L = Math.hypot(dir[0], dir[1]) || 1, u = [dir[0] / L, dir[1] / L], n = [-u[1], u[0]];
        const a = [p[0] + u[0] * size * 0.6, p[1] + u[1] * size * 0.6], b = [p[0] - u[0] * size * 0.5 + n[0] * size * 0.55, p[1] - u[1] * size * 0.5 + n[1] * size * 0.55],
            c = [p[0] - u[0] * size * 0.5 - n[0] * size * 0.55, p[1] - u[1] * size * 0.5 - n[1] * size * 0.55];
        return `<path d="M${pt(a)} L${pt(b)} L${pt(c)} Z" style="fill:${color};stroke:${X.line}" stroke-width="0.8"/>`;
    }

    /* ==========================================================================
       Chapter 15 · Fig 15.3 A standard ECG
       One cardiac cycle is a sum of smooth bumps: P (atria depolarise), Q-R-S
       (ventricles depolarise), T (ventricles repolarise). The trace repeats every
       60/rate seconds, so counting QRS complexes in a time window gives the heart
       rate. Ventricular systole starts shortly after Q and ends with the T wave.
       ========================================================================== */
    // [wave, time in the cycle (s), height (R = 1), spread (s)]
    const ECG = [['p', 0.12, 0.15, 0.03], ['q', 0.262, -0.12, 0.009], ['r', 0.285, 1.0, 0.011], ['s', 0.308, -0.24, 0.011], ['t', 0.5, 0.3, 0.05]];
    const ecgV = (t, Tc) => {
        let v = 0;
        for (let k = -1; k <= 1; k++) {   // neighbouring cycles too, so a wave near a cycle boundary is not cut
            const u = t - Math.floor(t / Tc) * Tc + k * Tc;
            ECG.forEach(([, c, A, w]) => { v += A * Math.exp(-0.5 * ((u - c) / w) ** 2); });
        }
        return v;
    };
    F.register('ecg', {
        title: 'Electrocardiogram (ECG): P wave, QRS complex, T wave (Fig 15.3)',
        use_when: 'A standard ECG and what each wave means (P: atrial depolarisation; QRS: ventricular depolarisation; T: ventricular repolarisation), where ventricular systole starts and ends, counting QRS complexes to get the heart rate; with a rate slider, cardiac output = stroke volume × heart rate.',
        subjects: ['Biology'],
        params: {
            span: { type: 'number', desc: 'seconds of trace shown (default 1.05: one cycle and the next P wave, as in the book)' },
            rate: { type: 'number', desc: 'heart rate, beats per minute (default 72); giving it adds a slider and a readout' },
            stroke_volume: { type: 'number', desc: 'mL pumped by each ventricle per beat, for the cardiac-output readout (default 70)' },
            labels: { type: 'string', enum: ['letters', 'meanings', 'none'], desc: '"letters" P Q R S T (default), "meanings" adds what each wave shows, "none"' },
            systole: { type: 'boolean', desc: 'bracket ventricular systole: from just after Q to the end of T' },
            count: { type: 'object', desc: '{from, to} seconds: a shaded window; the QRS complexes inside are counted and turned into beats per minute' },
            grid: { type: 'boolean', desc: 'ECG graph paper (small squares 0.04 s)' },
            highlight: { type: 'array', desc: 'p_wave, qrs, t_wave, systole' }
        },
        parts: 'trace, p_wave, qrs, t_wave, systole, window',
        example: { labels: 'meanings', systole: true },
        controls: [{ param: 'rate', label: 'heart rate', min: 40, max: 180, step: 1, unit: 'beats/min' }],
        readout(p) {
            const r = p.rate || 72, sv = p.stroke_volume || 70;
            return [['one cardiac cycle', `${(60 / r).toFixed(2)} s`], ['cardiac output = stroke volume × rate', `${sv} mL × ${r} = ${(sv * r / 1000).toFixed(2)} L/min`]];
        },
        animate: { param: 'at', end: p => p.span || 1.05, label: 't' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (p.rate != null && !(p.rate >= 30 && p.rate <= 220)) errs.push('rate must be 30–220 beats/min');
            if (p.span != null && !(p.span >= 0.6 && p.span <= 10)) errs.push('span must be 0.6–10 s');
            if (p.count && !(p.count.to > p.count.from)) errs.push('count needs from < to (seconds)');
            return errs;
        },
        render(p, id, label) {
            const Tc = 60 / (p.rate || 72), span = p.span || 1.05, t0 = -0.05, mode = p.labels || 'letters', hl = new Set(p.highlight || []);
            const W = 720, x0 = 36, x1 = W - 24, sx = (x1 - x0) / span, base = 196, amp = 128;
            const meanings = mode === 'meanings', H = base + 60 + (meanings ? 76 : 0) + (p.systole ? 36 : 0) + (p.count ? 30 : 0);
            const X_ = t => x0 + (t - t0) * sx, Y_ = v => base - v * amp;
            const end = p.at != null ? t0 + clamp(p.at, 0, span) : t0 + span;
            let s = `<rect x="10" y="20" width="${W - 20}" height="${base + 40}" rx="4" style="fill:${X.basement}"/>`;
            if (p.grid) {
                let gl = '';
                for (let t = 0; t <= span + 1e-9; t += 0.04) gl += `<line x1="${num(x0 + t * sx, 1)}" y1="24" x2="${num(x0 + t * sx, 1)}" y2="${base + 56}" style="stroke:${X.rbc2}" stroke-width="${Math.round(t / 0.04) % 5 ? 0.4 : 1}" opacity="0.6"/>`;
                for (let y = base + 56; y >= 24; y -= 0.04 * sx) gl += `<line x1="${x0}" y1="${num(y, 1)}" x2="${x1}" y2="${num(y, 1)}" style="stroke:${X.rbc2}" stroke-width="0.4" opacity="0.6"/>`;
                s += gl;
            }
            if (p.count) {
                const a = X_(p.count.from), b = X_(p.count.to);
                let n = 0;
                for (let k = Math.ceil((p.count.from - 0.285) / Tc); 0.285 + k * Tc <= p.count.to; k++) if (0.285 + k * Tc >= p.count.from) n++;
                const dur = p.count.to - p.count.from;
                s += g(id, 'window', `<rect x="${num(a, 1)}" y="24" width="${num(b - a, 1)}" height="${base + 32}" style="fill:${X.nodal}" opacity="0.18"/>`
                    + tx((a + b) / 2, H - 10, `${n} QRS in ${+dur.toFixed(2)} s  →  ${n} × 60 ÷ ${+dur.toFixed(2)} = ${Math.round(n * 60 / dur)} beats/min`, { size: 16, anchor: 'middle', weight: 700 }));
            }
            // the trace (drawn up to `end` while playing, with a bright dot at the pen)
            const pts = [];
            for (let t = t0; t <= end + 1e-9; t += 0.002) pts.push([X_(t), Y_(ecgV(t, Tc))]);
            s += g(id, 'trace', `<path d="${poly(pts)}" style="fill:none;stroke:${X.oxy}" stroke-width="2.4" stroke-linejoin="round"/>`
                + (p.at != null && pts.length ? `<circle cx="${num(pts[pts.length - 1][0], 1)}" cy="${num(pts[pts.length - 1][1], 1)}" r="5" style="fill:${X.oxy}"/>` : ''));
            // letters on the first full cycle
            const c0 = 0, at = (w, k = 0) => { const e = ECG.find(x => x[0] === w); return c0 + e[1] + k * Tc; };
            const shown = t => t <= end;
            if (mode !== 'none') {
                const L = (w, dy, anchor = 'middle', dx = 0) => shown(at(w)) ? tx(X_(at(w)) + dx, Y_(ecgV(at(w), Tc)) + dy, w.toUpperCase(), { size: 20, anchor, weight: 700 }) : '';
                s += g(id, 'p_wave', L('p', -12), glow(hl.has('p_wave')));
                s += g(id, 'qrs', L('q', 26, 'end', -4) + L('r', -12) + L('s', 26, 'start', 4), glow(hl.has('qrs')));
                s += g(id, 't_wave', L('t', -12), glow(hl.has('t_wave')));
            }
            // what each wave shows, bracketed under the baseline
            let yb = base + 52;
            const bracket = (a, b, y, text, part) => {
                const xa = X_(a), xb = X_(b), m = (xa + xb) / 2, on = hl.has(part);
                return g(id, part, `<path d="M${num(xa, 1)},${y} L${num(xa, 1)},${y + 8} L${num(xb, 1)},${y + 8} L${num(xb, 1)},${y}" style="fill:none;stroke:${on ? X.hl : X.label}" stroke-width="1.5"/>`
                    + tx(m, y + 28, text, { size: 14, anchor: 'middle', color: on ? X.hl : X.label, weight: on ? 700 : null }));
            };
            if (meanings && shown(at('t') + 0.1)) {
                s += bracket(at('p') - 0.06, at('p') + 0.06, yb, 'P: atria\ndepolarise\n(and contract)', 'p_wave');
                s += bracket(at('q') - 0.02, at('s') + 0.03, yb, 'QRS:\nventricles\ndepolarise', 'qrs');
                s += bracket(at('t') - 0.1, at('t') + 0.11, yb, 'T: ventricles\nrepolarise\n(back to normal)', 't_wave');
                yb += 76;
            }
            if (p.systole && shown(at('t') + 0.12)) {
                const a = X_(at('q') + 0.02), b = X_(at('t') + 0.12), y = yb + 6, on = hl.has('systole');
                s += g(id, 'systole', arrow(id, [a + 40, y], [a, y], on ? 'amber' : 'ink', 1.6) + arrow(id, [b - 40, y], [b, y], on ? 'amber' : 'ink', 1.6)
                    + `<line x1="${num(a, 1)}" y1="${y - 8}" x2="${num(a, 1)}" y2="${y + 8}" style="stroke:${X.label}" stroke-width="1.4"/><line x1="${num(b, 1)}" y1="${y - 8}" x2="${num(b, 1)}" y2="${y + 8}" style="stroke:${X.label}" stroke-width="1.4"/>`
                    + tx((a + b) / 2, y + 5, 'ventricular systole', { size: 15, anchor: 'middle', weight: 700, color: on ? X.hl : X.label }));
            }
            return figure(id, W, H, s, label);
        }
    });

    /* ==========================================================================
       Chapter 15 · Fig 15.4 Schematic plan of blood circulation
       Two circuits through one heart. Pulmonary: right ventricle → pulmonary
       artery → lungs → pulmonary veins → left atrium. Systemic: left ventricle →
       aorta → body parts → vena cava → right atrium. Blood vessels drawn as tubes
       with direction arrows; insets show an artery and a vein in section (the
       vein's smooth muscle, the tunica media, is thinner) and a capillary.
       ========================================================================== */
    const CIRC = {
        pulmonary_artery: { blood: 'deoxy', circuit: 'pulmonary', segs: [[[340, 322], [298, 330], [284, 290], [286, 238]], [[286, 238], [288, 180], [290, 118], [298, 92]]] },
        pulmonary_vein: { blood: 'oxy', circuit: 'pulmonary', segs: [[[426, 92], [446, 108], [452, 156], [446, 204]], [[446, 204], [440, 240], [420, 262], [394, 270]]] },
        aorta: { blood: 'oxy', circuit: 'systemic', segs: [[[392, 322], [446, 332], [478, 360], [478, 412]], [[478, 412], [478, 462], [462, 502], [430, 516]]] },
        vena_cava: { blood: 'deoxy', circuit: 'systemic', segs: [[[294, 516], [258, 504], [240, 462], [240, 410]], [[240, 410], [240, 340], [266, 290], [330, 280]]] }
    };
    function vesselInset(id, part, c, kind, X_) {   // a short tube in perspective, its cut end showing lumen and smooth muscle
        const artery = kind === 'artery', R = 30, mus = artery ? 12 : 5, dx = artery ? -46 : 46, dy = -30;
        const back = [c[0] + dx, c[1] + dy];
        let s = `<path d="M${pt([back[0], back[1] - R])} L${pt([c[0], c[1] - R])} L${pt([c[0], c[1] + R])} L${pt([back[0], back[1] + R])} Z" style="fill:${X.tissue2};stroke:${X.line}" stroke-width="1.2" stroke-linejoin="round"/>`
            + ell(back, R * 0.45, R, X.tissue2, 0, 1.2);
        let hatch = '';
        for (let k = 0; k < 36; k++) {
            const a = k * 10 * Math.PI / 180, r1 = R - mus - 1, r2 = R - 1;
            hatch += `<line x1="${num(c[0] + r1 * 0.5 * Math.cos(a), 1)}" y1="${num(c[1] + r1 * Math.sin(a), 1)}" x2="${num(c[0] + r2 * 0.5 * Math.cos(a), 1)}" y2="${num(c[1] + r2 * Math.sin(a), 1)}" style="stroke:${X.line}" stroke-width="0.8"/>`;
        }
        s += g(id, 'smooth_muscle', ell(c, R * 0.5, R, X.nodal, 0, 1.3) + hatch);
        s += g(id, 'lumen', ell(c, (R - mus) * 0.5, R - mus, artery ? X.oxy : X.deoxy, 0, 1.2));
        return g(id, part, s);
    }
    F.register('circulation_plan', {
        title: 'Schematic plan of blood circulation: pulmonary and systemic circuits (Fig 15.4)',
        use_when: 'Double circulation in humans: the pulmonary circuit (right ventricle → pulmonary artery → lungs → pulmonary veins → left atrium) and the systemic circuit (left ventricle → aorta → body → vena cava → right atrium); artery vs vein (thinner tunica media in veins) and capillaries. Plays blood flowing round both circuits.',
        subjects: ['Biology'],
        params: {
            insets: { type: 'boolean', desc: 'draw the artery, vein and capillary insets (default true, as in the book)' },
            circuit: { type: 'string', enum: ['both', 'pulmonary', 'systemic'], desc: 'fade the other circuit to show one of them (default both)' },
            labels: { type: 'array', desc: 'part ids to label (default the book\'s set)' },
            label_mode: { type: 'string', enum: F.bio.LABEL_MODES },
            highlight: { type: 'array', desc: 'part ids to emphasise' },
            flow: { type: 'boolean', desc: 'blood flows round the circuits when played (default true)' }
        },
        parts: 'lungs, body_parts, heart, pulmonary_artery, pulmonary_vein, aorta, vena_cava, vein, artery, capillary, smooth_muscle, lumen',
        example: { circuit: 'pulmonary' },
        animate: { param: 'at', end: p => (p.flow === false ? 0 : 8), label: 't' },
        validate(p) {
            const errs = checkParams(this.params, p);
            const parts = ['lungs', 'body_parts', 'heart', 'pulmonary_artery', 'pulmonary_vein', 'aorta', 'vena_cava', 'vein', 'artery', 'capillary', 'smooth_muscle', 'lumen'];
            [...(p.labels || []), ...(p.highlight || [])].forEach(x => { if (!parts.includes(x)) errs.push(`"${x}" is not a part (${parts.join(', ')})`); });
            return errs;
        },
        render(p, id, label) {
            const W = 820, H = 640, OX = 44, insets = p.insets !== false, only = p.circuit && p.circuit !== 'both' ? p.circuit : null;
            const dim = c => only && c !== only ? ' opacity="0.22"' : '';
            const blood = b => b === 'oxy' ? X.oxy : X.deoxy;
            let s = `<defs><linearGradient id="${id}-lung" x1="0" x2="1"><stop offset="0" stop-color="${X.deoxy}"/><stop offset="1" stop-color="${X.oxy}"/></linearGradient>`
                + `<linearGradient id="${id}-body" x1="0" x2="1"><stop offset="0" stop-color="${X.deoxy}"/><stop offset="1" stop-color="${X.oxy}"/></linearGradient>`
                + `<radialGradient id="${id}-hsh" cx="0.32" cy="0.25" r="0.9"><stop offset="0" stop-color="#fff" stop-opacity="0.35"/><stop offset="0.6" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.25"/></radialGradient></defs>`;
            const bed = (c, part, grad, circuit) => {
                let mesh = '';
                for (let k = -3; k <= 3; k++) mesh += `<path d="M${c[0] - 64},${c[1] + k * 5} C${c[0] - 20},${c[1] + k * 5 - 8} ${c[0] + 20},${c[1] + k * 5 + 8} ${c[0] + 64},${c[1] + k * 5}" style="fill:none;stroke:${X.line}" stroke-width="0.6" opacity="0.7"/>`;
                return g(id, part, `<ellipse cx="${c[0]}" cy="${c[1]}" rx="70" ry="22" style="fill:url(#${id}-${grad});stroke:${X.line}" stroke-width="1.4"/>${mesh}`, dim(circuit));
            };
            s += bed([362, 92], 'lungs', 'lung', 'pulmonary') + bed([362, 516], 'body_parts', 'body', 'systemic');
            // the four vessels, with arrows showing the direction of flow
            const S = {};
            Object.entries(CIRC).forEach(([k, v]) => {
                S[k] = sampleCubics(v.segs);
                const heads = [0.3, 0.7].map(f => { const a = along(S[k], f); return head(a.p, a.dir, X.paper, 11); }).join('');
                s += g(id, k, (v.blood === 'oxy' ? vessel(cubicD(v.segs), 14, HK.oxy, HK.oxyLt, HK.oxyDk) : vessel(cubicD(v.segs), 14, HK.deoxy, HK.deoxyLt, HK.deoxyDk)) + heads, dim(v.circuit));
            });
            // heart: right side (viewer's left) deoxygenated, left side oxygenated; atria above, ventricles below
            const heart = 'M318,266 C312,240 340,236 362,252 C384,236 412,240 406,266 C402,300 380,330 362,346 C344,330 322,300 318,266 Z';
            s += g(id, 'heart', `<clipPath id="${id}-h"><path d="${heart}"/></clipPath><g clip-path="url(#${id}-h)"><rect x="300" y="230" width="62" height="130" style="fill:${HK.deoxy}"/><rect x="362" y="230" width="62" height="130" style="fill:${HK.oxy}"/><path d="${heart}" style="fill:url(#${id}-hsh)"/></g>`
                + `<path d="${heart}" style="fill:none;stroke:${HK.muscleDk}" stroke-width="2.2"/><line x1="362" y1="252" x2="362" y2="346" style="stroke:${X.line}" stroke-width="1.4"/><line x1="320" y1="286" x2="404" y2="286" style="stroke:${X.line}" stroke-width="1.2"/>`
                + tx(342, 278, 'RA', { size: 13, anchor: 'middle', color: X.paper, weight: 700 }) + tx(382, 278, 'LA', { size: 13, anchor: 'middle', color: X.paper, weight: 700 })
                + tx(346, 306, 'RV', { size: 13, anchor: 'middle', color: X.paper, weight: 700 }) + tx(378, 306, 'LV', { size: 13, anchor: 'middle', color: X.paper, weight: 700 }));
            // blood flowing: dots spaced along each vessel, moving with time
            if (p.at != null && p.flow !== false) {
                let dots = '';
                Object.entries(CIRC).forEach(([k, v]) => {
                    const n = Math.round(S[k].total / 34);
                    for (let i = 0; i < n; i++) {
                        const f = ((i / n) + p.at * 90 / S[k].total) % 1, a = along(S[k], f);
                        dots += `<circle cx="${num(a.p[0], 1)}" cy="${num(a.p[1], 1)}" r="3.4" style="fill:${X.paper};stroke:${X.line}" stroke-width="0.8"${dim(v.circuit)}/>`;
                    }
                });
                s += dots;
            }
            const A = {
                lungs: [[396, 80]], body_parts: [[330, 530]], heart: [[396, 300]],
                pulmonary_artery: [along(S.pulmonary_artery, 0.78).p], pulmonary_vein: [along(S.pulmonary_vein, 0.3).p],
                aorta: [along(S.aorta, 0.45).p], vena_cava: [along(S.vena_cava, 0.5).p]
            };
            if (insets) {
                s += vesselInset(id, 'vein', [138, 470], 'vein') + vesselInset(id, 'artery', [604, 470], 'artery');
                // capillary: a thin tube one cell thick
                let cells = '';
                for (let k = 0; k < 5; k++) cells += ell([316 + k * 22, 600], 9, 6, X.tissue, 0, 0.9) + dot([316 + k * 22, 600], 2.2, X.nucleus);
                s += g(id, 'capillary', `<rect x="300" y="588" width="112" height="24" rx="12" style="fill:${X.tissue2};stroke:${X.line}" stroke-width="1.2"/>${cells}`);
                s += arrow(id, [362, 540], [362, 582], 'ink', 1.4) + arrow(id, [232, 468], [176, 458], 'ink', 1.4) + arrow(id, [488, 468], [566, 458], 'ink', 1.4);
                Object.assign(A, { vein: [[148, 504]], artery: [[612, 504]], capillary: [[412, 600]], smooth_muscle: [[134, 446], [598, 446]], lumen: [[140, 478], [606, 480]] });
            }
            s = `<g transform="translate(${OX},0)">${s}</g>`;
            Object.values(A).forEach(list => list.forEach(q => { q[0] += OX; }));
            const want = p.labels || ['lungs', 'pulmonary_artery', 'pulmonary_vein', 'heart', 'aorta', 'vena_cava', 'body_parts'].concat(insets ? ['vein', 'artery', 'capillary', 'smooth_muscle', 'lumen'] : []);
            const names = { lungs: 'Lungs', body_parts: 'Body parts', heart: 'Heart', pulmonary_artery: 'Pulmonary artery', pulmonary_vein: 'Pulmonary vein',
                aorta: 'Dorsal aorta', vena_cava: 'Vena cava\n(great veins)', vein: 'Vein', artery: 'Artery', capillary: 'Capillary', smooth_muscle: 'Smooth muscle', lumen: 'Lumen' };
            const side = { lungs: 'right', pulmonary_artery: 'left', pulmonary_vein: 'right', heart: 'right', aorta: 'right', vena_cava: 'left', body_parts: 'right',
                vein: 'left', artery: 'right', capillary: 'right', smooth_muscle: 'left', lumen: 'left' };
            const items = [];
            want.forEach(k => {
                if (!A[k]) return;
                if (k === 'smooth_muscle' || k === 'lumen') {   // one label on each side, each pointing at its own inset
                    items.push({ part: k, text: names[k], side: 'left', at: [A[k][0]] }, { part: k, text: names[k], side: 'right', at: [A[k][1]] });
                } else items.push({ part: k, text: names[k], side: side[k], at: A[k] });
            });
            const L = leaders(items, { id, mode: p.label_mode, highlight: p.highlight, left: 128, right: 708, top: 20, bottom: H - 10, size: 15 });
            return figure(id, W, H, s + L.svg, label, L.key);
        }
    });

    /* ==========================================================================
       Chapter 15 · figures beyond the book (the text's facts, drawn)
       ========================================================================== */
    const box = (x, y, w, h, fill, stroke = X.line, rx = 10, sw = 1.4) => `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(w, 1)}" height="${num(h, 1)}" rx="${rx}" style="fill:${fill};stroke:${stroke}" stroke-width="${sw}"/>`;
    const PART_CHECK = (list, p) => [...(p.highlight || [])].filter(x => !list.includes(x)).map(x => `unknown highlight "${x}" (use ${list.join(', ')})`);

    /* ---- blood_composition: a spun blood sample. Plasma above (about 55 %), a thin buffy coat (white cells and
       platelets), red cells below (formed elements about 45 %), with what each part contains. */
    F.register('blood_composition', {
        title: 'Composition of blood: plasma and formed elements (spun sample)',
        use_when: 'What blood is made of: plasma (about 55%: water, proteins fibrinogen/globulins/albumins, minerals, nutrients, clotting factors; serum = plasma without clotting factors) and formed elements (about 45%: RBC, WBC, platelets with their counts).',
        subjects: ['Biology'],
        params: {
            plasma_pct: { type: 'number', desc: 'plasma share of the sample, % (default 55)' },
            details: { type: 'boolean', desc: 'the boxes listing what plasma and the formed elements contain (default true)' },
            highlight: { type: 'array', desc: 'plasma, buffy_coat, rbc_layer, plasma_box, formed_box, serum' }
        },
        parts: 'plasma, buffy_coat, rbc_layer, plasma_box, formed_box, serum',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p).concat(PART_CHECK(['plasma', 'buffy_coat', 'rbc_layer', 'plasma_box', 'formed_box', 'serum'], p));
            if (p.plasma_pct != null && !(p.plasma_pct >= 30 && p.plasma_pct <= 80)) errs.push('plasma_pct must be 30–80');
            return errs;
        },
        render(p, id, label) {
            const pct = p.plasma_pct || 55, det = p.details !== false, hl = new Set(p.highlight || []);
            const W = det ? 760 : 320, H = 452, x0 = 92, x1 = 172, top = 70, bot = 396, yP = top + (bot - top) * pct / 100;
            const tubeD = `M${x0},40 L${x0},${bot - 26} C${x0},${bot + 14} ${x1},${bot + 14} ${x1},${bot - 26} L${x1},40`;
            let s = `<defs><linearGradient id="${id}-pl" x1="0" x2="1"><stop offset="0" stop-color="#F3DC8C"/><stop offset="0.45" stop-color="#FFF4C8"/><stop offset="1" stop-color="#E9CD72"/></linearGradient>`
                + `<linearGradient id="${id}-rc" x1="0" x2="1"><stop offset="0" stop-color="#8E1018"/><stop offset="0.45" stop-color="#D5303A"/><stop offset="1" stop-color="#7E0E15"/></linearGradient>`
                + `<clipPath id="${id}-tube"><path d="${tubeD} Z"/></clipPath></defs>`;
            s += `<g clip-path="url(#${id}-tube)">`
                + g(id, 'plasma', `<rect x="${x0}" y="${top}" width="${x1 - x0}" height="${num(yP - top, 1)}" style="fill:url(#${id}-pl)"/>`, glow(hl.has('plasma')))
                + g(id, 'buffy_coat', `<rect x="${x0}" y="${num(yP, 1)}" width="${x1 - x0}" height="5" style="fill:#F4F1EC"/>`, glow(hl.has('buffy_coat')))
                + g(id, 'rbc_layer', `<rect x="${x0}" y="${num(yP + 5, 1)}" width="${x1 - x0}" height="${num(bot + 20 - yP, 1)}" style="fill:url(#${id}-rc)"/>`, glow(hl.has('rbc_layer'))) + '</g>';
            s += `<path d="${tubeD}" style="fill:none;stroke:#7E8A99" stroke-width="3"/><path d="M${x0 + 10},48 L${x0 + 10},${bot - 30}" style="stroke:#fff" stroke-width="5" opacity="0.5" stroke-linecap="round"/>`
                + `<ellipse cx="${(x0 + x1) / 2}" cy="40" rx="${(x1 - x0) / 2 + 4}" ry="6" style="fill:none;stroke:#7E8A99" stroke-width="3"/>`;
            // brackets with the shares
            const br = (ya, yb, text, part) => `<path d="M188,${num(ya, 1)} L198,${num(ya, 1)} L198,${num(yb, 1)} L188,${num(yb, 1)}" style="fill:none;stroke:${hl.has(part) ? X.hl : X.label}" stroke-width="1.6"/>`
                + tx(206, (ya + yb) / 2, text, { size: 16, middle: true, weight: 700, color: hl.has(part) ? X.hl : X.label });
            s += br(top, yP - 2, `Plasma\n${pct}%`, 'plasma') + br(yP + 6, bot, `Formed\nelements\n${100 - pct}%`, 'rbc_layer');
            s += tx(206, yP + 4, '← WBC, platelets', { size: 11, color: X.leader });
            if (det) {
                const lines = (x, y, arr, size = 15) => arr.map((t, k) => tx(x + (/^\s/.test(t) ? 22 : 0), y + k * 24, t.trim(), { size })).join('');
                s += g(id, 'plasma_box', box(300, 30, 440, 236, '#FFF8DE', '#C9A84E') + tx(316, 60, 'Plasma: a straw-coloured, viscous fluid', { size: 17, weight: 700 })
                    + lines(316, 88, ['• Water: 90–92%', '• Proteins: 6–8%', '     fibrinogen → clotting of blood', '     globulins → defence mechanisms', '     albumins → osmotic balance',
                        '• Minerals: Na⁺, Ca⁺⁺, Mg⁺⁺, HCO$_3^-$, Cl⁻', '• Glucose, amino acids, lipids (in transit)', '• Clotting factors, in an inactive form']), glow(hl.has('plasma_box')));
                s += g(id, 'serum', box(300, 274, 440, 34, '#F2F6E8', '#8FAF5E', 8) + tx(316, 297, 'Serum = plasma without the clotting factors', { size: 15, weight: 700 }), glow(hl.has('serum')));
                s += g(id, 'formed_box', box(300, 318, 440, 118, '#FDECEC', '#C9585F') + tx(316, 344, 'Formed elements (counts per mm³ of blood)', { size: 17, weight: 700 })
                    + lines(316, 370, ['• RBC: 5 to 5.5 million (the most abundant)', '• WBC: 6000–8000', '• Platelets: 1.5 to 3.5 lakh']), glow(hl.has('formed_box')));
            }
            return figure(id, W, H, s, label);
        }
    });

    /* ---- range_bars: percentages or counts given as a range, one bar per item (e.g. the five kinds of WBC). */
    F.register('range_bars', {
        title: 'Bars for values given as ranges (e.g. percentages of each kind of WBC)',
        use_when: 'Comparing a few quantities the book gives as ranges: the share of each kind of white blood cell (neutrophils 60–65% … basophils 0.5–1%), normal values. Each bar runs to the upper value with the range written beside it.',
        subjects: ['Biology'],
        params: {
            items: { type: 'array', required: true, desc: '[{label, min, max, note (optional short line), color (optional CSS colour)}], top to bottom' },
            max_value: { type: 'number', desc: 'scale end (default: the largest max, rounded up)' },
            unit: { type: 'string', desc: 'e.g. "%"' },
            title: { type: 'string' },
            highlight: { type: 'array', desc: 'labels (lower case, _ for spaces)' }
        },
        parts: 'each item by its label in lower case',
        example: { title: 'Kinds of WBC (% of all WBCs)', unit: '%', items: [{ label: 'Neutrophils', min: 60, max: 65 }, { label: 'Basophils', min: 0.5, max: 1 }] },
        validate(p) {
            const errs = checkParams(this.params, p);
            (p.items || []).forEach((it, i) => { if (!it || !it.label || !(it.max >= (it.min || 0))) errs.push(`items[${i}] needs label and min ≤ max`); });
            if (!(p.items || []).length || p.items.length > 12) errs.push('items must have 1–12 entries');
            return errs;
        },
        render(p, id, label) {
            const items = p.items, hl = new Set(p.highlight || []), unit = p.unit || '';
            const top = p.title ? 46 : 14, rowH = items.some(i => i.note) ? 54 : 40, W = 760, H = top + items.length * rowH + 30;
            const mx = p.max_value || Math.ceil(Math.max(...items.map(i => i.max)) / 10) * 10, bx = 320, bw = 340, sx = v => bx + bw * v / mx;
            const step = [1, 2, 5, 10, 20, 25, 50, 100, 1000].find(v => mx / v <= 8);
            let s = p.title ? tx(W / 2, 30, p.title, { size: 18, anchor: 'middle', weight: 700 }) : '';
            for (let v = 0; v <= mx + 1e-9; v += step) s += `<line x1="${num(sx(v), 1)}" y1="${top - 4}" x2="${num(sx(v), 1)}" y2="${top + items.length * rowH}" style="stroke:${X.leader}" stroke-width="0.6" opacity="0.4"/>`
                + tx(sx(v), top + items.length * rowH + 18, `${+v.toFixed(1)}${unit}`, { size: 12, anchor: 'middle', color: X.leader });
            const pal = ['#C9585F', '#6E7FD0', '#5EA77A', '#E0954A', '#8E6FC0', '#4FA3B8'];
            items.forEach((it, k) => {
                const y = top + k * rowH, part = slug(it.label), on = hl.has(part), c = it.color || pal[k % pal.length];
                s += g(id, part, tx(bx - 12, y + 22, it.label, { size: 16, anchor: 'end', weight: 700, color: on ? X.hl : X.label })
                    + (it.note ? tx(bx - 12, y + 40, it.note, { size: 12, anchor: 'end', color: X.leader }) : '')
                    + `<rect x="${bx}" y="${y + 8}" width="${num(Math.max(2, sx(it.min || 0) - bx), 1)}" height="20" rx="3" style="fill:${c}"/>`
                    + `<rect x="${bx}" y="${y + 8}" width="${num(Math.max(3, sx(it.max) - bx), 1)}" height="20" rx="3" style="fill:${c};stroke:${on ? X.hl : 'none'}" stroke-width="2" opacity="0.45"/>`
                    + tx(sx(it.max) + 8, y + 24, `${it.min != null && it.min !== it.max ? `${it.min}–` : ''}${it.max}${unit}`, { size: 15, weight: 700 }));
            });
            return figure(id, W, H, s, label);
        }
    });

    /* ---- transfusion_grid: who can give blood to whom. A donor's RBC antigens must all be present on the
       recipient's own RBCs (the recipient's plasma has antibodies against the antigens it lacks). Worked out in code. */
    const ABO = { A: ['A'], B: ['B'], AB: ['A', 'B'], O: [] };
    const antibodies = g0 => ['A', 'B'].filter(a => !ABO[g0].includes(a));
    function canGive(d, r) {
        const [dg, drh] = d.split(/(?=[+-]$)/), [rg, rrh] = r.split(/(?=[+-]$)/);
        return ABO[dg].every(a => ABO[rg].includes(a)) && !(drh === '+' && rrh === '-');
    }
    F.register('transfusion_grid', {
        title: 'Blood transfusion compatibility grid (ABO, optionally Rh)',
        use_when: 'Which blood group can donate to which: worked out from the antigens on donor RBCs and the antibodies in recipient plasma; O universal donor, AB universal recipient; with rh: true, Rh−ve recipients must not get Rh+ve blood.',
        subjects: ['Biology'],
        params: {
            rh: { type: 'boolean', desc: 'add the Rh factor (8 groups: A+, A−, …)' },
            highlight: { type: 'array', desc: 'donor-<g>, recipient-<g> or cell-<donor>-<recipient>; g like a, ab, o, a_pos, o_neg' }
        },
        parts: 'donor-<g>, recipient-<g>, cell-<donor>-<recipient> (g: a, b, ab, o; with rh a_pos, a_neg …)',
        example: { highlight: ['donor-o'] },
        compute(p) {
            const gs = p.rh ? ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'] : ['A', 'B', 'AB', 'O'];
            return Object.fromEntries(gs.map(d => [d, gs.filter(r => canGive(d, r))]));
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const gs = p.rh ? ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'] : ['A', 'B', 'AB', 'O'];
            const key = gname => gname.toLowerCase().replace('+', '_pos').replace('-', '_neg'), hl = new Set(p.highlight || []);
            const show = gname => gname.replace('-', '−');
            const c = p.rh ? 56 : 82, x0 = 220, y0 = 128, W = x0 + gs.length * c + 30, H = y0 + gs.length * c + 76;
            let s = tx(x0 + gs.length * c / 2, 34, 'Recipient (receives blood) →', { size: 17, anchor: 'middle', weight: 700 })
                + tx(40, y0 + gs.length * c / 2, 'Donor\n(gives\nblood)\n↓', { size: 17, middle: true, weight: 700 });
            gs.forEach((r, j) => {
                const on = hl.has(`recipient-${key(r)}`), x = x0 + j * c;
                s += g(id, `recipient-${key(r)}`, box(x + 3, 52, c - 6, 70, on ? X.nodal : X.basement, X.line, 8)
                    + tx(x + c / 2, 80, show(r), { size: 19, anchor: 'middle', weight: 700 })
                    + tx(x + c / 2, 102, antibodies(r.replace(/[+-]$/, '')).length ? `anti-${antibodies(r.replace(/[+-]$/, '')).join(', ')}` : 'no anti-A/B', { size: 11, anchor: 'middle', color: X.leader })
                    + (p.rh && r.endsWith('-') ? tx(x + c / 2, 116, 'no Rh', { size: 11, anchor: 'middle', color: X.leader }) : ''));
            });
            gs.forEach((d, i) => {
                const on = hl.has(`donor-${key(d)}`), y = y0 + i * c, ag = ABO[d.replace(/[+-]$/, '')];
                s += g(id, `donor-${key(d)}`, box(112, y + 3, 102, c - 6, on ? X.nodal : X.basement, X.line, 8)
                    + tx(163, y + c / 2 - 4, show(d), { size: 19, anchor: 'middle', weight: 700 })
                    + tx(163, y + c / 2 + 14, `RBC: ${ag.length ? ag.join(', ') : 'no A/B'}${p.rh && d.endsWith('+') ? ', Rh' : ''}`, { size: 11, anchor: 'middle', color: X.leader }));
                gs.forEach((r, j) => {
                    const ok = canGive(d, r), x = x0 + j * c, part = `cell-${key(d)}-${key(r)}`, lit = hl.has(part) || on || hl.has(`recipient-${key(r)}`);
                    s += g(id, part, box(x + 3, y + 3, c - 6, c - 6, ok ? '#DDF1DF' : '#F8DADA', lit ? X.hl : (ok ? '#5E9E6A' : '#C9585F'), 8, lit ? 2.6 : 1.2)
                        + tx(x + c / 2, y + c / 2, ok ? '✓' : '✗', { size: p.rh ? 22 : 30, anchor: 'middle', middle: true, weight: 700, color: ok ? '#2E7D44' : '#B3262E' }));
                });
            });
            const oRow = gs.findIndex(x => x.startsWith('O')), abCol = gs.findIndex(x => x.startsWith('AB'));
            s += tx(112, H - 40, `${show(gs[gs.length - 1])} row: ✓ everywhere → universal donor
${show(gs[abCol])} column: ✓ everywhere → universal recipient`, { size: 14, color: X.leader });
            void oRow;
            return figure(id, W, H, s, label);
        }
    });

    /* ---- rh_incompatibility: erythroblastosis foetalis in four steps. Rh−ve mother, Rh+ve foetus. */
    const RH_STAGES = {
        first: { title: '1  First pregnancy', text: 'The placenta keeps the two bloods\napart: foetal Rh antigens do not\nreach the mother.' },
        delivery: { title: '2  Delivery of the first child', text: 'A little Rh+ve foetal blood can\nenter the mother: she starts making\nantibodies against the Rh antigen.' },
        next: { title: '3  A later pregnancy (Rh+ve foetus)', text: 'Her anti-Rh antibodies leak into the\nfoetus and destroy its RBCs:\nerythroblastosis foetalis.' },
        prevention: { title: 'Prevention', text: 'Anti-Rh antibodies are given to the mother\nimmediately after the delivery of the\nfirst child: later pregnancies are protected.' }
    };
    // one stage: mother's blood (left) | placenta (middle) | foetus's blood (right); what crosses depends on the stage
    const rhRbc = (c, rh, burst, bound) => {
        if (burst) return `<path d="M${c[0] - 8},${c[1] + 2} l3,-6 l3,5 l3,-7 l3,7 l3,-5 M${c[0] - 7},${c[1] + 6} q7,3 14,0" style="fill:none;stroke:#C0303A" stroke-width="1.8" stroke-linecap="round"/>`;
        let s = `<circle cx="${c[0]}" cy="${c[1]}" r="8.5" style="fill:url(#rh-rbc);stroke:#8E1018" stroke-width="0.9"/>`;
        if (rh) s += [0, 60, 120, 180, 240, 300].map(a => `<circle cx="${num(c[0] + 9.6 * Math.cos(a * Math.PI / 180), 1)}" cy="${num(c[1] + 9.6 * Math.sin(a * Math.PI / 180), 1)}" r="2.1" style="fill:#F2C230;stroke:#A88A0A" stroke-width="0.5"/>`).join('');
        if (bound) s += rhAb([c[0] + 12, c[1] - 12], 40);
        return s;
    };
    const rhAb = (c, rot = 0) => `<g transform="rotate(${rot} ${c[0]} ${c[1]})"><path d="M${c[0]},${c[1] + 8} L${c[0]},${c[1]} M${c[0]},${c[1]} L${c[0] - 5.5},${c[1] - 6.5} M${c[0]},${c[1]} L${c[0] + 5.5},${c[1] - 6.5}" style="fill:none;stroke:#2E5FB8" stroke-width="2.6" stroke-linecap="round"/></g>`;
    function rhPanel(id, stage, ox, oy) {
        const P = (x, y) => [ox + x, oy + y];
        let s = box(ox + 4, oy + 4, 352, 312, X.paper, X.leader, 12, 1.2) + tx(ox + 18, oy + 30, RH_STAGES[stage].title, { size: 16, weight: 700 });
        // headers: whose blood
        s += tx(ox + 92, oy + 58, 'Mother (Rh−ve)', { size: 13, anchor: 'middle', weight: 700, color: '#8E1018' })
            + tx(ox + 268, oy + 58, stage === 'prevention' ? 'Newborn (Rh+ve)' : 'Foetus (Rh+ve)', { size: 13, anchor: 'middle', weight: 700, color: '#8E1018' });
        // two blood vessels (shaded tubes) and the placenta between them
        const tubeV = (x) => `<rect x="${ox + x - 52}" y="${oy + 70}" width="104" height="170" rx="40" style="fill:url(#rh-plasma);stroke:#B0505E" stroke-width="2"/>`;
        s += g(id, `${stage}-mother_blood`, tubeV(92)) + g(id, `${stage}-foetal_blood`, tubeV(268));
        const torn = stage === 'delivery';
        let pl = `<rect x="${ox + 160}" y="${oy + 66}" width="40" height="178" rx="8" style="fill:url(#rh-plac);stroke:#6E1F2B" stroke-width="1.6"/>`;
        for (let y = 80; y < 236; y += 16) pl += `<path d="M${ox + 166},${oy + y} q14,6 28,0" style="fill:none;stroke:#E08A96" stroke-width="1.4" opacity="0.8"/>`;
        if (torn) pl += `<path d="M${ox + 158},${oy + 142} l14,6 -8,8 16,6 -6,10 22,-4" style="fill:none;stroke:${X.paper}" stroke-width="7" stroke-linejoin="round"/>`;
        s += g(id, `${stage}-placenta`, pl) + tx(ox + 180, oy + 262, 'placenta', { size: 12, anchor: 'middle', color: X.leader });
        // cells
        let mom = '', foe = '', abs = '';
        [[70, 96], [112, 126], [72, 176], [114, 214]].forEach(([x, y]) => { mom += rhRbc(P(x, y), false); });
        const fCells = [[246, 98], [288, 128], [248, 168], [290, 204], [252, 226]];
        fCells.forEach(([x, y], k) => { foe += rhRbc(P(x, y), true, stage === 'next' && k % 2 === 0); });
        if (stage === 'delivery') {
            mom += rhRbc(P(118, 160), true);
            s += arrow(id, P(228, 158), P(132, 158), 'a', 2);
            abs += rhAb(P(64, 138)) + rhAb(P(92, 196), 20) + rhAb(P(122, 98), -20);
        }
        if (stage === 'next') {
            abs += rhAb(P(64, 138)) + rhAb(P(92, 196), 20) + rhAb(P(122, 98), -20) + rhAb(P(270, 150), 10) + rhAb(P(240, 196), -15) + rhAb(P(300, 166), 25);
            s += arrow(id, P(126, 176), P(234, 176), 'v', 2);
        }
        if (stage === 'prevention') {
            mom += rhRbc(P(116, 160), true, false, true);
            abs += rhAb(P(66, 136)) + rhAb(P(96, 196), 25);
            const c = P(40, 252);
            s += `<g transform="rotate(-30 ${c[0]} ${c[1]})"><rect x="${c[0] - 4}" y="${c[1] - 7}" width="50" height="14" rx="3" style="fill:#E7EEF8;stroke:#56657A" stroke-width="1.3"/><rect x="${c[0] + 46}" y="${c[1] - 2.5}" width="8" height="5" style="fill:#56657A"/><line x1="${c[0] + 54}" y1="${c[1]}" x2="${c[0] + 70}" y2="${c[1]}" style="stroke:#56657A" stroke-width="1.5"/><rect x="${c[0] - 14}" y="${c[1] - 2}" width="10" height="4" style="fill:#56657A"/></g>`;
        }
        s += g(id, `${stage}-mother_cells`, mom) + g(id, `${stage}-foetal_cells`, foe) + g(id, `${stage}-antibodies`, abs);
        s += tx(ox + 18, oy + 282, RH_STAGES[stage].text, { size: 12.5 });
        return s;
    }
    F.register('rh_incompatibility', {
        title: 'Rh incompatibility in pregnancy (erythroblastosis foetalis) and its prevention',
        use_when: 'An Rh−ve mother with an Rh+ve foetus: why the first pregnancy is safe, how the mother is sensitised at delivery, how her anti-Rh antibodies destroy the RBCs of a later Rh+ve foetus (erythroblastosis foetalis: anaemia, jaundice), and prevention by anti-Rh antibodies after the first delivery.',
        subjects: ['Biology'],
        params: {
            stages: { type: 'array', desc: 'which panels, in order: first, delivery, next, prevention (default all four)' },
            legend: { type: 'boolean', desc: 'key to the symbols (default true)' }
        },
        parts: '<stage>-placenta, <stage>-mother_blood, <stage>-foetal_blood, <stage>-mother_cells, <stage>-foetal_cells, <stage>-antibodies',
        example: { stages: ['first', 'delivery', 'next'] },
        validate(p) {
            const errs = checkParams(this.params, p);
            (p.stages || []).forEach(x => { if (!RH_STAGES[x]) errs.push(`unknown stage "${x}" (first, delivery, next, prevention)`); });
            return errs;
        },
        render(p, id, label) {
            const st = p.stages || ['first', 'delivery', 'next', 'prevention'], cols = st.length > 2 ? 2 : st.length;
            const rows = Math.ceil(st.length / cols), W = cols * 364 + 8, legend = p.legend !== false, H = rows * 324 + 8 + (legend ? 44 : 0);
            let s = `<defs><radialGradient id="rh-rbc" cx="0.5" cy="0.5" r="0.6"><stop offset="0" stop-color="#F7A7A4"/><stop offset="0.4" stop-color="#E8545A"/><stop offset="1" stop-color="#9B1520"/></radialGradient>`
                + `<linearGradient id="rh-plasma" x1="0" x2="1"><stop offset="0" stop-color="#F9D9DC"/><stop offset="0.5" stop-color="#FFF2F2"/><stop offset="1" stop-color="#F3C6CB"/></linearGradient>`
                + `<linearGradient id="rh-plac" x1="0" x2="1"><stop offset="0" stop-color="#7E2533"/><stop offset="0.5" stop-color="#B04A58"/><stop offset="1" stop-color="#7E2533"/></linearGradient></defs>`;
            s += st.map((x, k) => rhPanel(id, x, 4 + (k % cols) * 364, 4 + Math.floor(k / cols) * 324)).join('');
            if (legend) {
                const y = rows * 324 + 30;
                s += rhRbc([20, y - 5], false) + tx(34, y, 'RBC, no Rh antigen', { size: 13 }) + rhRbc([196, y - 5], true) + tx(212, y, 'RBC with Rh antigen', { size: 13 })
                    + rhAb([384, y - 6]) + tx(396, y, 'anti-Rh antibody', { size: 13 }) + rhRbc([548, y - 5], false, true) + tx(564, y, 'RBC destroyed', { size: 13 });
            }
            return figure(id, W, H, s, label);
        }
    });

    /* ---- cascade: a chain of activations, each step's product acting as the enzyme of the next (clotting). */
    F.register('cascade', {
        title: 'Activation cascade: substrate → product, each product driving the next step (e.g. blood clotting)',
        use_when: 'A sequence where an inactive substance is converted to an active one by an enzyme that the previous step made: coagulation (injury → thrombokinase; prothrombin → thrombin; fibrinogen → fibrin → clot). Plays step by step.',
        subjects: ['Biology'],
        params: {
            steps: { type: 'array', required: true, desc: '[{id, from, to, by (text on the arrow), from_note, to_note}]; when "by" names the previous step\'s "to", a dashed line shows it acting' },
            clot: { type: 'boolean', desc: 'draw a fibrin mesh trapping blood cells after the last step' },
            title: { type: 'string' },
            highlight: { type: 'array', desc: 'step ids' }
        },
        parts: 'each step id; clot',
        example: { steps: [{ id: 'thrombin', from: 'Prothrombin', to: 'Thrombin', by: 'thrombokinase' }, { id: 'fibrin', from: 'Fibrinogen', to: 'Fibrin', by: 'thrombin' }] },
        animate: { param: 'at', end: p => (p.steps || []).length * 1.2 + (p.clot ? 1 : 0.4), label: 't' },
        validate(p) {
            const errs = checkParams(this.params, p);
            (p.steps || []).forEach((st, i) => { if (!st || !st.id || !st.from || !st.to) errs.push(`steps[${i}] needs id, from and to`); });
            if (!(p.steps || []).length || p.steps.length > 6) errs.push('steps must have 1–6 entries');
            return errs;
        },
        render(p, id, label) {
            const st = p.steps, hl = new Set(p.highlight || []), top = p.title ? 50 : 14, rowH = 112, W = 760;
            const lv = p.at != null ? p.at / 1.2 : Infinity, H = top + st.length * rowH + (p.clot ? 150 : 10);
            const bxW = 220, bxH = 60, xl = 30, xr = W - 30 - bxW;
            let s = p.title ? tx(W / 2, 32, p.title, { size: 18, anchor: 'middle', weight: 700 }) : '';
            const node = (x, y, text, note, active) => box(x, y, bxW, bxH, active ? '#FCE3D9' : '#EEF0F3', active ? '#B8473A' : '#8A93A3', 10, 1.6)
                + tx(x + bxW / 2, y + (note ? 26 : 36), text, { size: 17, anchor: 'middle', weight: 700 }) + (note ? tx(x + bxW / 2, y + 46, note, { size: 12, anchor: 'middle', color: X.leader }) : '');
            st.forEach((step, k) => {
                if (lv < k) return;
                const y = top + k * rowH, on = hl.has(step.id), f = clamp(lv - k, 0, 1);
                let b = node(xl, y, step.from, step.from_note, false);
                const a1 = xl + bxW + 8, a2 = xr - 8, ax = a1 + (a2 - a1) * f;
                b += arrow(id, [a1, y + bxH / 2], [ax, y + bxH / 2], on ? 'amber' : 'ink', 2.6);
                if (step.by) b += tx((a1 + a2) / 2, y + bxH / 2 - 12, step.by, { size: 14, anchor: 'middle', color: '#B8473A', weight: 700 });
                if (f >= 1) b += node(xr, y, step.to, step.to_note, true);
                const prev = st[k - 1];
                if (prev && step.by && String(step.by).toLowerCase().includes(String(prev.to).toLowerCase().split('\n')[0])) {
                    b += `<path d="M${xr + bxW / 2},${y - rowH + bxH} C${xr + bxW / 2},${y - 18} ${(a1 + a2) / 2 + 60},${y - 26} ${(a1 + a2) / 2 + 20},${y + bxH / 2 - 30}" style="fill:none;stroke:#B8473A" stroke-width="1.6" stroke-dasharray="5 4" marker-end="url(#${id}-ink)"/>`;
                }
                s += g(id, step.id, b, on ? ` style="filter:drop-shadow(0 0 3px ${X.hl})"` : '');
            });
            if (p.clot && lv >= st.length) {
                const y = top + st.length * rowH, cx = W / 2;
                let m = box(cx - 170, y, 340, 130, '#FFF4F1', '#B8473A', 12)
                    + arrow(id, [xr + bxW / 2, y - rowH + bxH + 4], [cx + 176, y + 30], 'ink', 2.2);
                for (let k = 0; k < 14; k++) {
                    const a = (k * 37) % 180, r = rng(k + 3);
                    m += `<line x1="${num(cx - 160 + r() * 320, 1)}" y1="${num(y + 10 + r() * 110, 1)}" x2="${num(cx - 160 + r() * 320, 1)}" y2="${num(y + 10 + r() * 110, 1)}" style="stroke:#E6B04A" stroke-width="2" opacity="0.9"/>`;
                    void a;
                }
                [[cx - 90, y + 50], [cx - 30, y + 80], [cx + 40, y + 46], [cx + 100, y + 86], [cx - 120, y + 96], [cx + 10, y + 108]].forEach(q => { m += `<circle cx="${q[0]}" cy="${q[1]}" r="10" style="fill:#D5303A;stroke:#8E1018" stroke-width="1"/><circle cx="${q[0]}" cy="${q[1]}" r="4" style="fill:#F07A74"/>`; });
                m += `<circle cx="${cx + 70}" cy="${y + 62}" r="5" style="fill:#B9A3DC"/><circle cx="${cx - 60}" cy="${y + 40}" r="4" style="fill:#B9A3DC"/>`;
                m += tx(cx, y + 150, 'Clot: a mesh of fibrin threads trapping dead and damaged formed elements', { size: 14, anchor: 'middle', weight: 700 });
                s += g(id, 'clot', m);
            }
            return figure(id, W, H + (p.clot ? 20 : 0), s, label);
        }
    });

    /* ---- tissue_fluid: how tissue fluid forms at a capillary and is drained as lymph. */
    F.register('tissue_fluid', {
        title: 'Tissue (interstitial) fluid and lymph: formed at blood capillaries, drained by lymph vessels',
        use_when: 'Where lymph comes from: water and small water-soluble substances leave blood capillaries into the spaces between cells (proteins and most formed elements stay in the vessel); exchange between this fluid and the cells; lymph vessels collect it and return it to major veins; lymph carries lymphocytes, nutrients, hormones, and fats from the lacteals.',
        subjects: ['Biology'],
        params: { labels: { type: 'boolean', desc: 'label the parts (default true)' }, label_mode: { type: 'string', enum: F.bio.LABEL_MODES }, highlight: { type: 'array' } },
        parts: 'blood_capillary, tissue_fluid, cells, lymph_vessel, proteins, lymphocytes, exchange',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 960, H = 460, OX = 170;
            let s = `<defs><linearGradient id="${id}-cap" x1="0" x2="1"><stop offset="0" stop-color="#E2262E"/><stop offset="1" stop-color="#6E6FC8"/></linearGradient>`
                + `<linearGradient id="${id}-ly" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBF5CC"/><stop offset="1" stop-color="#EBDD8E"/></linearGradient></defs>`;
            s += g(id, 'tissue_fluid', box(OX, 40, 500, 380, '#E4F2FB', '#9CC3DE', 18));
            // tissue cells
            let cells = '';
            [[OX + 60, 90], [OX + 170, 80], [OX + 290, 92], [OX + 410, 84], [OX + 70, 330], [OX + 190, 340], [OX + 310, 326], [OX + 430, 344]].forEach(([x, y], k) => {
                cells += `<path d="M${x - 44},${y} C${x - 40},${y - 30} ${x + 30},${y - 34} ${x + 42},${y - 6} C${x + 48},${y + 24} ${x - 20},${y + 34} ${x - 44},${y} Z" style="fill:#F6E3D6;stroke:#B98E74" stroke-width="1.3"/>`
                    + `<circle cx="${x + (k % 2 ? 6 : -4)}" cy="${y}" r="9" style="fill:#B48AC9;stroke:#7A4F96" stroke-width="1"/>`;
            });
            s += g(id, 'cells', cells);
            // blood capillary: arteriole end (left, oxygenated) to venule end (right)
            let cap = `<rect x="${OX - 30}" y="190" width="640" height="58" rx="29" style="fill:url(#${id}-cap);stroke:#7A1A22" stroke-width="2"/>`
                + `<rect x="${OX - 24}" y="198" width="628" height="42" rx="21" style="fill:#FBE1E1" opacity="0.55"/>`;
            [70, 150, 250, 330, 430].forEach(x => { cap += `<ellipse cx="${OX + x}" cy="219" rx="11" ry="8" style="fill:#D5303A;stroke:#8E1018" stroke-width="0.9"/>`; });
            s += g(id, 'blood_capillary', cap);
            let pr = '';
            [110, 200, 290, 380, 470].forEach(x => { pr += `<circle cx="${OX + x}" cy="${x % 20 ? 210 : 230}" r="4.5" style="fill:#4E7A3A"/>`; });
            s += g(id, 'proteins', pr);
            // water and small solutes leave; arrows out of the capillary into the tissue spaces
            let ex = '';
            [[OX + 40, 186, OX + 34, 150], [OX + 130, 186, OX + 124, 146], [OX + 40, 252, OX + 36, 290], [OX + 140, 252, OX + 136, 296]].forEach(([a, b, c, d]) => { ex += arrow(id, [a, b], [c, d], 'v', 2); });
            [[OX + 240, 140, OX + 246, 112], [OX + 236, 298, OX + 240, 318]].forEach(([a, b, c, d]) => { ex += arrow(id, [a, b], [c, d], 'green', 1.8) + arrow(id, [c + 14, d], [a + 14, b], 'amber', 1.8); });
            s += g(id, 'exchange', ex);
            // lymph vessel: blind-ended, collecting tissue fluid, carrying lymphocytes away to the veins
            let ly = `<path d="M${OX + 340},150 C${OX + 380},140 ${OX + 450},150 ${OX + 500},128 L${OX + 560},116" style="fill:none;stroke:#9A8A3A" stroke-width="34" stroke-linecap="round"/>`
                + `<path d="M${OX + 340},150 C${OX + 380},140 ${OX + 450},150 ${OX + 500},128 L${OX + 560},116" style="fill:none;stroke:url(#${id}-ly)" stroke-width="29" stroke-linecap="round"/>`;
            [[OX + 370, 152, OX + 372, 160], [OX + 450, 160, OX + 448, 148]].forEach(([a, b]) => { ly += arrow(id, [a - 6, b + 26], [a, b + 6], 'v', 1.8); });
            s += g(id, 'lymph_vessel', ly);
            s += g(id, 'lymphocytes', `<circle cx="${OX + 470}" cy="138" r="8" style="fill:#5B3A8C"/><circle cx="${OX + 530}" cy="122" r="8" style="fill:#5B3A8C"/>`);
            s += arrow(id, [OX + 582, 112], [OX + 640, 102], 'ink', 2) + tx(OX + 576, 88, 'to major veins', { size: 13, weight: 700 });
            if (p.labels === false) return figure(id, W, H, s, label);
            const items = [
                { part: 'cells', text: 'Tissue cells', side: 'left', at: [[OX + 30, 330]] },
                { part: 'tissue_fluid', text: 'Tissue (interstitial)\nfluid', side: 'left', at: [[OX + 14, 150]] },
                { part: 'blood_capillary', text: 'Blood capillary', side: 'left', at: [[OX + 30, 219]] },
                { part: 'exchange', text: 'Water and small\nsoluble substances\nmove out', side: 'left', at: [[OX + 36, 286]] },
                { part: 'proteins', text: 'Proteins and most\nformed elements\nstay in', side: 'right', at: [[OX + 470, 210]] },
                { part: 'lymph_vessel', text: 'Lymph vessel\n(lymph)', side: 'right', at: [[OX + 510, 128]] },
                { part: 'lymphocytes', text: 'Lymphocytes', side: 'right', at: [[OX + 530, 122]] },
                { part: 'exchange', text: 'Exchange with cells:\nnutrients, gases', side: 'right', at: [[OX + 254, 318]] }
            ];
            const L = leaders(items, { id, mode: p.label_mode, highlight: p.highlight, left: OX - 14, right: OX + 668, top: 20, bottom: H - 10, size: 14 });
            return figure(id, W, H, s + L.svg, label, L.key);
        }
    });

    /* ---- circulation_types: open vs closed circulatory systems, side by side. */
    F.register('circulation_types', {
        title: 'Open and closed circulatory systems',
        use_when: 'Open circulation (arthropods, molluscs: blood pumped through large vessels into open spaces, sinuses, bathing the organs) vs closed circulation (annelids, chordates: blood always inside a closed network of vessels, so flow can be regulated precisely).',
        subjects: ['Biology'],
        params: { highlight: { type: 'array', desc: 'any part id' } },
        parts: 'open, closed, heart_open, vessels_open, sinus, organs, return, heart_closed, arteries, capillaries, veins, organ_closed, vessels_closed',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 800, H = 390, hl = new Set(p.highlight || []);
            const note = (x, y, t, anchor = 'middle') => tx(x, y, t, { size: 13, anchor, color: X.label, weight: 700 });
            let s = '';
            // open: the heart pumps blood through large vessels that open into spaces (sinuses) around the organs;
            // the blood bathes the organs directly and drains back to the heart
            let o = box(10, 10, 380, 370, X.paper, X.leader, 14, 1.2) + tx(200, 38, 'Open circulatory system', { size: 18, anchor: 'middle', weight: 700 });
            o += g(id, 'sinus', `<path d="M40,156 C40,108 360,108 360,156 L360,286 C360,326 40,326 40,286 Z" style="fill:#DCEAF7;stroke:#7FA7CC" stroke-width="2"/>`
                + note(200, 314, 'sinuses: open spaces (body cavity) full of blood'));
            o += g(id, 'organs', [[112, 214], [200, 252], [288, 212]].map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="40" ry="22" style="fill:#F2D3B8;stroke:#B98E74" stroke-width="1.4"/>`).join('')
                + note(200, 286, 'organs bathed directly in blood'));
            o += g(id, 'heart_open', vessel('M70,82 L330,82', 18, '#C23A2B', '#E8664D', '#7E1A12', [0, -0.22]) + note(200, 64, 'heart'));
            o += g(id, 'vessels_open', vessel('M110,90 L110,140', 10, HK.oxy, HK.oxyLt, HK.oxyDk) + vessel('M290,90 L290,140', 10, HK.oxy, HK.oxyLt, HK.oxyDk)
                + arrow(id, [110, 142], [104, 178], 'a', 1.8) + arrow(id, [290, 142], [298, 178], 'a', 1.8) + note(118, 124, 'large vessels', 'start'));
            o += g(id, 'return', arrow(id, [200, 176], [200, 100], 'v', 2) + note(208, 160, 'blood returns\nto the heart', 'start'));
            o += tx(200, 362, 'e.g. arthropods, molluscs', { size: 15, anchor: 'middle', weight: 700 });
            s += g(id, 'open', o, glow(hl.has('open')));
            // closed: heart → artery → capillaries in the organ → vein → heart; the blood never leaves the vessels
            let c = box(410, 10, 380, 370, X.paper, X.leader, 14, 1.2) + tx(600, 38, 'Closed circulatory system', { size: 18, anchor: 'middle', weight: 700 });
            c += g(id, 'heart_closed', `<path d="M580,90 C570,66 600,62 600,80 C600,62 630,66 620,90 C614,104 600,114 600,118 C600,114 586,104 580,90 Z" style="fill:#C23A2B;stroke:#7E1A12" stroke-width="2"/>` + note(600, 62, 'heart'));
            c += g(id, 'arteries', vessel('M622,96 C700,110 720,180 712,238', 12, HK.oxy, HK.oxyLt, HK.oxyDk) + head([709, 176], [0.15, 1], '#fff', 12) + note(728, 160, 'artery', 'start'));
            c += g(id, 'veins', vessel('M488,238 C480,180 500,110 578,96', 12, HK.deoxy, HK.deoxyLt, HK.deoxyDk) + head([491, 176], [0.1, -1], '#fff', 12) + note(472, 160, 'vein', 'end'));
            c += g(id, 'organ_closed', `<ellipse cx="600" cy="262" rx="100" ry="40" style="fill:#F2D3B8;stroke:#B98E74" stroke-width="1.4"/>`);
            let caps = '';
            for (let k = 0; k < 5; k++) caps += `<path d="M708,${244 + k * 6} C660,${226 + k * 9} 540,${300 - k * 9} 492,${244 + k * 6}" style="fill:none;stroke:${k < 2 ? HK.oxy : k > 2 ? HK.deoxy : X.mixed}" stroke-width="2.2"/>`;
            c += g(id, 'capillaries', caps + note(600, 324, 'capillaries inside the organ'));
            c += g(id, 'vessels_closed', note(600, 152, 'a closed network:\nblood always inside vessels'));
            c += tx(600, 362, 'e.g. annelids, chordates', { size: 15, anchor: 'middle', weight: 700 });
            s += g(id, 'closed', c, glow(hl.has('closed')));
            return figure(id, W, H, s, label);
        }
    });

    /* ---- heart_evolution: hearts of vertebrates and their circulation (Exercise 8). */
    const HEARTS = {
        fish: { title: 'Fishes', sub: '2 chambers: 1 atrium, 1 ventricle', kind: 'Single circulation', organ: 'gills' },
        amphibian: { title: 'Amphibians, reptiles\n(except crocodiles)', sub: '3 chambers: 2 atria, 1 ventricle', kind: 'Incomplete double circulation', organ: 'lungs / skin' },
        mammal: { title: 'Crocodiles, birds, mammals', sub: '4 chambers: 2 atria, 2 ventricles', kind: 'Double circulation', organ: 'lungs' }
    };
    function heartPanel(id, kind, ox) {
        const H0 = HEARTS[kind], cx = ox + 130, O = HK.oxy, D = HK.deoxy, M = X.mixed;
        const L1 = cx - 84, L2 = cx - 110, R1 = cx + 84, R2 = cx + 110, TOP = 96, BOT = 372;
        let s = box(ox + 4, 8, 252, 452, X.paper, X.leader, 12, 1.2) + tx(cx, 34, H0.title, { size: 15, anchor: 'middle', weight: 700 });
        const bed = (y, text, left, right) => `<defs><linearGradient id="${id}-${kind}-${y}" x1="0" x2="1"><stop offset="0" stop-color="${left}"/><stop offset="1" stop-color="${right}"/></linearGradient></defs>`
            + `<ellipse cx="${cx}" cy="${y}" rx="60" ry="17" style="fill:url(#${id}-${kind}-${y});stroke:${X.line}" stroke-width="1.3"/>` + tx(cx, y + 5, text, { size: 13, anchor: 'middle', color: '#fff', weight: 700 });
        const ch = (x, y, w, h, fill, text) => box(x, y, w, h, fill, HK.muscleDk, 6, 2) + tx(x + w / 2, y + h / 2 + 5, text, { size: 12, anchor: 'middle', color: '#fff', weight: 700 });
        const tone = { [D]: [HK.deoxyLt, HK.deoxyDk], [O]: [HK.oxyLt, HK.oxyDk], [M]: ['#D2A6DD', '#5E2E70'] };
        // a vessel along straight runs with rounded corners, and a white arrowhead on its longest run
        const run = (pts, color) => {
            const d = 'M' + pts.map(pt).join(' L');
            let best = 0, bi = 0;
            for (let i = 1; i < pts.length; i++) { const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); if (L > best) { best = L; bi = i; } }
            const a = pts[bi - 1], b = pts[bi];
            return vessel(d, 9, color, tone[color][0], tone[color][1]) + head([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], [b[0] - a[0], b[1] - a[1]], '#fff', 11);
        };
        if (kind === 'fish') {
            s += bed(TOP, 'gills', O, D) + bed(BOT, 'body', O, D);   // blood enters the gills on the right, leaves on the left
            s += ch(cx - 40, 204, 80, 40, D, 'ventricle') + ch(cx - 40, 250, 80, 38, D, 'atrium');
            s += run([[cx + 40, 224], [R1, 224], [R1, TOP], [cx + 60, TOP]], D)
                + run([[cx - 60, TOP], [L1, TOP], [L1, BOT], [cx - 60, BOT]], O)
                + run([[cx + 60, BOT], [R1, BOT], [R1, 269], [cx + 40, 269]], D);
        } else {
            const organ = kind === 'fish' ? 'gills' : kind === 'amphibian' ? 'lungs / skin' : 'lungs';
            s += bed(TOP, organ, D, O) + bed(BOT, 'body', D, O);   // enters the lungs on the left and the body on the right
            s += ch(cx - 56, 204, 54, 36, D, 'RA') + ch(cx + 2, 204, 54, 36, O, 'LA');
            if (kind === 'amphibian') {
                s += ch(cx - 56, 244, 112, 44, M, 'ventricle');
                s += run([[cx - 56, 270], [L1, 270], [L1, TOP], [cx - 60, TOP]], M)
                    + run([[cx + 60, TOP], [R1, TOP], [R1, 222], [cx + 56, 222]], O)
                    + run([[cx + 56, 270], [R2, 270], [R2, BOT], [cx + 60, BOT]], M)
                    + run([[cx - 60, BOT], [L2, BOT], [L2, 222], [cx - 56, 222]], D);
                s += g(id, 'mixing', tx(cx, 316, 'oxygenated and\ndeoxygenated blood mix', { size: 12, anchor: 'middle', weight: 700, color: M }));
            } else {
                s += ch(cx - 56, 244, 54, 44, D, 'RV') + ch(cx + 2, 244, 54, 44, O, 'LV');
                s += run([[cx - 56, 270], [L1, 270], [L1, TOP], [cx - 60, TOP]], D)
                    + run([[cx + 60, TOP], [R1, TOP], [R1, 222], [cx + 56, 222]], O)
                    + run([[cx + 56, 270], [R2, 270], [R2, BOT], [cx + 60, BOT]], O)
                    + run([[cx - 60, BOT], [L2, BOT], [L2, 222], [cx - 56, 222]], D);
                s += tx(cx, 316, 'no mixing: two\nseparate circuits', { size: 12, anchor: 'middle', weight: 700, color: X.leader });
            }
        }
        s += tx(cx, 420, H0.sub, { size: 13, anchor: 'middle' }) + tx(cx, 444, H0.kind, { size: 15, anchor: 'middle', weight: 700, color: '#B8473A' });
        return g(id, kind, s);
    }
    F.register('heart_evolution', {
        title: 'Hearts of vertebrates: 2, 3 and 4 chambers; single, incomplete double and double circulation',
        use_when: 'How the heart changes among vertebrates (Exercise 8): fishes 2-chambered (single circulation: heart → gills → body → heart), amphibians and reptiles except crocodiles 3-chambered (two atria, one ventricle: blood mixes, incomplete double circulation), crocodiles, birds and mammals 4-chambered (double circulation, no mixing).',
        subjects: ['Biology'],
        params: { show: { type: 'array', desc: 'panels in order: fish, amphibian, mammal (default all three)' }, highlight: { type: 'array', desc: 'fish, amphibian, mammal, mixing' } },
        parts: 'fish, amphibian, mammal, mixing',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            (p.show || []).forEach(x => { if (!HEARTS[x]) errs.push(`unknown panel "${x}" (fish, amphibian, mammal)`); });
            return errs;
        },
        render(p, id, label) {
            const show = p.show || ['fish', 'amphibian', 'mammal'], hl = new Set(p.highlight || []);
            const s = show.map((k, i) => { const body = heartPanel(id, k, i * 262); return hl.has(k) ? `<g style="filter:drop-shadow(0 0 4px ${X.hl})">${body}</g>` : body; }).join('');
            return figure(id, show.length * 262 + 4, 468, s, label);
        }
    });

    /* ---- cardiac_cycle: one 0.8 s cycle, played. Atrial systole (0–0.1 s), ventricular systole (0.1–0.4 s:
       AV valves shut — lub; semilunar valves open), ventricular diastole into joint diastole (0.4–0.8 s:
       semilunar valves shut — dub; AV valves open, ventricles fill). An ECG strip runs underneath in step. */
    const CC = { T: 0.8, as: [0, 0.1], vs: [0.1, 0.4] };
    function ccPhase(t) {
        const u = ((t % CC.T) + CC.T) % CC.T;
        if (u < CC.as[1]) return 'atrial_systole';
        if (u < CC.vs[1]) return 'ventricular_systole';
        if (u < 0.5) return 'ventricular_diastole';
        return 'joint_diastole';
    }
    const CC_TEXT = {
        atrial_systole: ['Atrial systole', 'SA node fires; both atria contract and push about 30% more blood into the ventricles. AV valves open, semilunar valves shut.'],
        ventricular_systole: ['Ventricular systole', 'Impulse via AV node and bundle of His; ventricles contract. Tricuspid and bicuspid valves shut (lub); semilunar valves open; blood leaves by the pulmonary artery and aorta. Atria relax and fill.'],
        ventricular_diastole: ['Ventricular diastole', 'Ventricles relax; pressure falls, so the semilunar valves shut (dub); then the AV valves are pushed open.'],
        joint_diastole: ['Joint diastole', 'All four chambers relaxed. Blood from the vena cava and pulmonary veins flows through the atria into the ventricles.']
    };
    F.register('cardiac_cycle', {
        title: 'Cardiac cycle: atrial systole, ventricular systole (lub), diastole (dub), with valves and an ECG in step',
        use_when: 'The sequence of the cardiac cycle (0.8 s at 72 beats/min): which chambers contract, which valves are open or shut, when the heart sounds lub and dub occur, and how the ECG waves line up (P before atrial systole, QRS before ventricular systole, end of T = end of systole). Plays in time.',
        subjects: ['Biology'],
        params: {
            phase: { type: 'string', enum: ['atrial_systole', 'ventricular_systole', 'ventricular_diastole', 'joint_diastole'], desc: 'the still shown when not playing (default ventricular_systole)' },
            ecg: { type: 'boolean', desc: 'timeline and ECG strip under the heart (default true)' }
        },
        parts: 'ra, la, rv, lv, tricuspid, bicuspid, pulmonary_valve, aortic_valve, sa_node, timeline, ecg, sound',
        example: { phase: 'ventricular_systole' },
        animate: { param: 'at', end: () => 2 * CC.T, label: 't' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const phaseT = { atrial_systole: 0.05, ventricular_systole: 0.25, ventricular_diastole: 0.45, joint_diastole: 0.65 };
            const t = p.at != null ? p.at : phaseT[p.phase || 'ventricular_systole'], u = ((t % CC.T) + CC.T) % CC.T, ph = ccPhase(t);
            const atC = ph === 'atrial_systole' ? Math.sin(Math.PI * u / 0.1) : 0;
            const vC = ph === 'ventricular_systole' ? Math.sin(Math.PI * (u - 0.1) / 0.3) : 0;
            const avOpen = ph === 'atrial_systole' || ph === 'joint_diastole' || (ph === 'ventricular_diastole' && u > 0.46);
            const slOpen = ph === 'ventricular_systole' && u > 0.13;
            const W = 760, ecg = p.ecg !== false, H = ecg ? 640 : 470, DY = 40;
            let s = '';
            // great vessels (behind): vena cava into RA, pulmonary veins into LA, pulmonary artery from RV, aorta from LV
            s += vessel('M120,150 L232,150', 30, HK.deoxy, HK.deoxyLt, HK.deoxyDk, [0, -0.22]) + vessel('M640,150 L528,150', 26, HK.oxy, HK.oxyLt, HK.oxyDk, [0, -0.22]);
            // chambers: walls shrink inwards when contracting
            const chamber = (part, x, y, w, h, k, fill, wall) => {
                const dx = w * 0.09 * k, dy = h * 0.09 * k;
                return g(id, part, `<rect x="${num(x + dx, 1)}" y="${num(y + dy, 1)}" width="${num(w - 2 * dx, 1)}" height="${num(h - 2 * dy, 1)}" rx="22" style="fill:${fill};stroke:url(#${id}-wall)" stroke-width="${wall}"/>`);
            };
            s += `<defs><linearGradient id="${id}-wall" x1="0" x2="1"><stop offset="0" stop-color="${HK.muscleDk}"/><stop offset="0.5" stop-color="${HK.muscleLt}"/><stop offset="1" stop-color="${HK.muscleDk}"/></linearGradient></defs>`;
            s += chamber('ra', 200, 90, 140, 110, atC, '#BFD8F5', 10) + chamber('la', 420, 90, 140, 110, atC, '#F7C4C4', 10);
            s += chamber('rv', 200, 230, 140, 170, vC, '#BFD8F5', 16) + chamber('lv', 420, 230, 140, 170, vC, '#F7C4C4', 24);
            // valves: AV (between atrium and ventricle), semilunar (at the bases of the arteries)
            const av = (part, x0, x1) => {
                const y = 214, m = (x0 + x1) / 2;
                const flap = (a, dir) => avOpen ? `<line x1="${a}" y1="${y - 6}" x2="${a + dir * 6}" y2="${y + 24}" style="stroke:${HK.valveDk}" stroke-width="5" stroke-linecap="round"/>`
                    : `<line x1="${a}" y1="${y}" x2="${m}" y2="${y + 6}" style="stroke:${HK.valveDk}" stroke-width="5" stroke-linecap="round"/>`;
                return g(id, part, `<rect x="${x0}" y="${y - 10}" width="${x1 - x0}" height="20" style="fill:${part === 'tricuspid' ? '#BFD8F5' : '#F7C4C4'}"/>` + flap(x0, 1) + flap(x1, -1));
            };
            s += av('tricuspid', 236, 304) + av('bicuspid', 456, 524);
            const sl = (part, x) => g(id, part, slOpen
                ? `<line x1="${x - 11}" y1="236" x2="${x - 12}" y2="212" style="stroke:${HK.valveDk}" stroke-width="4" stroke-linecap="round"/><line x1="${x + 11}" y1="236" x2="${x + 12}" y2="212" style="stroke:${HK.valveDk}" stroke-width="4" stroke-linecap="round"/>`
                : `<path d="M${x - 12},222 Q${x - 6},238 ${x},228 Q${x + 6},238 ${x + 12},222" style="fill:none;stroke:${HK.valveDk}" stroke-width="4"/>`);
            s += vessel('M316,268 C340,262 352,250 352,222 L352,40', 26, HK.deoxy, HK.deoxyLt, HK.deoxyDk) + vessel('M444,268 C420,262 408,250 408,222 L408,40', 28, HK.oxy, HK.oxyLt, HK.oxyDk);
            s += sl('pulmonary_valve', 352) + sl('aortic_valve', 408);
            // nodal impulse
            const fire = u < 0.04, his = u >= 0.08 && u < 0.14;
            s += g(id, 'sa_node', `<circle cx="226" cy="112" r="${fire ? 11 : 7}" style="fill:${HK.nodal};stroke:${HK.nodalDk}" stroke-width="2"${fire ? ` filter="drop-shadow(0 0 6px ${HK.nodal})"` : ''}/>`);
            if (his) s += `<path d="M330,214 L380,240 L380,380" style="fill:none;stroke:${HK.nodal}" stroke-width="5" stroke-linecap="round"/>`;
            // flow arrows for the phase
            if (ph === 'atrial_systole' || ph === 'joint_diastole') s += arrow(id, [270, 160], [270, 262], 'v', 3) + arrow(id, [490, 160], [490, 262], 'a', 3);
            if (ph === 'joint_diastole' || ph === 'ventricular_systole') s += arrow(id, [150, 172], [196, 172], 'v', 2.6) + arrow(id, [610, 172], [564, 172], 'a', 2.6);
            if (slOpen) s += arrow(id, [352, 200], [352, 70], 'v', 3) + arrow(id, [408, 200], [408, 70], 'a', 3);
            // heart sounds
            const lub = u >= 0.1 && u < 0.2, dub = u >= 0.4 && u < 0.5;
            if (lub || dub) s += g(id, 'sound', box(600, 260, 120, 54, '#FFF3C4', '#C9A84E', 26, 2) + tx(660, 296, lub ? 'LUB' : 'DUB', { size: 24, anchor: 'middle', weight: 700, color: '#8A5A00' }));
            // labels and phase text
            s += tx(270, 80, 'RA', { size: 15, anchor: 'middle', weight: 700 }) + tx(490, 80, 'LA', { size: 15, anchor: 'middle', weight: 700 })
                + tx(270, 330, 'RV', { size: 18, anchor: 'middle', weight: 700 }) + tx(490, 330, 'LV', { size: 18, anchor: 'middle', weight: 700 })
                + tx(116, 132, 'vena cava', { size: 12, color: X.leader }) + tx(574, 132, 'pulmonary veins', { size: 12, color: X.leader })
                + tx(320, 30, 'pulmonary artery', { size: 12, anchor: 'end', color: X.leader }) + tx(426, 30, 'aorta', { size: 12, color: X.leader });
            const [name, what] = CC_TEXT[ph];
            s += tx(16, 30, name, { size: 20, weight: 700, color: '#B8473A' });
            s += tx(16, 440 - 6, what.replace(/(.{1,92})(\s|$)/g, '$1\n').trim(), { size: 13 });
            if (ecg) {
                const x0 = 60, x1 = 720, sx = (x1 - x0) / CC.T;
                s += `<g transform="translate(0,${DY})">`;
                s += g(id, 'timeline', [['atria', 0, 0.1, '#7FB0F0'], ['ventricles', 0.1, 0.4, '#E8664D']].map(([n, a, b, c], k) =>
                    `<rect x="${num(x0 + a * sx, 1)}" y="${468 + k * 18}" width="${num((b - a) * sx, 1)}" height="14" rx="3" style="fill:${c}"/>` + tx(x0 - 6, 480 + k * 18, n, { size: 11, anchor: 'end', color: X.leader })).join('')
                    + tx(x0 + 0.05 * sx, 462, 'atrial systole', { size: 11, anchor: 'middle', color: X.leader }) + tx(x0 + 0.25 * sx, 462, 'ventricular systole', { size: 11, anchor: 'middle', color: X.leader })
                    + tx(x0 + 0.6 * sx, 462, 'diastole', { size: 11, anchor: 'middle', color: X.leader }));
                // ECG, shifted so its QRS falls just before ventricular systole
                const pts = [];
                for (let k = 0; k <= 400; k++) { const tt = k / 400 * CC.T; pts.push([x0 + tt * sx, 560 - 42 * ecgV(tt + 0.185, CC.T)]); }
                s += g(id, 'ecg', `<path d="${poly(pts)}" style="fill:none;stroke:${HK.oxy}" stroke-width="2"/>` + tx(x0 - 6, 564, 'ECG', { size: 11, anchor: 'end', color: X.leader }));
                s += `<line x1="${num(x0 + u * sx, 1)}" y1="456" x2="${num(x0 + u * sx, 1)}" y2="590" style="stroke:${X.label}" stroke-width="2"/>`
                    + tx(x0 + CC.T * sx, 596, '0.8 s', { size: 11, anchor: 'end', color: X.leader }) + tx(x0, 596, '0', { size: 11, color: X.leader })
                    + [['P', 0.735, 548], ['QRS', 0.1, 512], ['T', 0.315, 538]].map(([w, tt, yy]) => tx(x0 + tt * sx, yy, w, { size: 12, anchor: 'middle', weight: 700, color: HK.oxyDk })).join('') + '</g>';
            }
            return figure(id, W, H, s, label);
        }
    });

    /* ---- vessel_walls: artery, vein and capillary cut across. Arteries and veins have three layers; the middle
       one (smooth muscle and elastic fibres) is thinner in veins. Capillaries are a single layer of endothelium. */
    function vesselSection(id, kind, c, A) {
        const art = kind === 'artery', cap = kind === 'capillary';
        const R = cap ? 34 : 92, ext = cap ? 0 : 14, med = art ? 30 : 11, int = 5, sq = art ? 1 : 0.82;
        const ring = (r, fill, stroke = '#8A6A5A', w = 1.2) => `<ellipse cx="${c[0]}" cy="${c[1]}" rx="${r}" ry="${num(r * sq, 1)}" style="fill:${fill};stroke:${stroke}" stroke-width="${w}"/>`;
        let s = '';
        if (!cap) {
            let wavy = '';
            for (let k = 0; k < 24; k++) { const a = k * 15 * Math.PI / 180, r = R - ext / 2; wavy += `<path d="M${num(c[0] + (r - 4) * Math.cos(a), 1)},${num(c[1] + (r - 4) * Math.sin(a) * sq, 1)} q3,2 ${num(8 * Math.cos(a + 1.2), 1)},${num(8 * Math.sin(a + 1.2), 1)}" style="fill:none;stroke:#C7A27A" stroke-width="1.2"/>`; }
            s += g(id, `${kind}-externa`, ring(R, '#F3E2C6') + wavy);
            let mus = '';
            const rm = R - ext - med / 2;
            for (let k = 0; k < (art ? 30 : 22); k++) { const a = k * (art ? 12 : 16.36) * Math.PI / 180; mus += `<ellipse cx="${num(c[0] + rm * Math.cos(a), 1)}" cy="${num(c[1] + rm * Math.sin(a) * sq, 1)}" rx="${num(med * 0.32, 1)}" ry="1.8" transform="rotate(${num(a * 180 / Math.PI + 90, 1)} ${num(c[0] + rm * Math.cos(a), 1)} ${num(c[1] + rm * Math.sin(a) * sq, 1)})" style="fill:#8A3A52"/>`; }
            s += g(id, `${kind}-media`, ring(R - ext, '#E9A3B4') + mus);
        }
        const ri = R - ext - med;
        s += g(id, `${kind}-intima`, ring(cap ? R : ri, '#FBE3D6', '#8A6A5A', 1.4) + (cap ? [0, 1, 2, 3].map(k => { const a = k * Math.PI / 2 + 0.4; return `<ellipse cx="${num(c[0] + (R - 3) * Math.cos(a), 1)}" cy="${num(c[1] + (R - 3) * Math.sin(a), 1)}" rx="6" ry="3" transform="rotate(${num(a * 180 / Math.PI + 90, 1)} ${num(c[0] + (R - 3) * Math.cos(a), 1)} ${num(c[1] + (R - 3) * Math.sin(a), 1)})" style="fill:#8B5A9C"/>`; }).join('') : ''));
        s += g(id, `${kind}-lumen`, ring(cap ? R - int - 2 : ri - int, art ? '#F4B7B7' : cap ? '#F4C9D0' : '#C5D9F2', 'none', 0)
            + (cap ? `<ellipse cx="${c[0]}" cy="${c[1]}" rx="15" ry="13" style="fill:#D5303A;stroke:#8E1018" stroke-width="1"/>` : ''));
        A[`${kind}-externa`] = [[c[0] + (R - 7) * Math.cos(-0.6), c[1] + (R - 7) * Math.sin(-0.6) * sq]];
        A[`${kind}-media`] = [[c[0] + (R - ext - med / 2) * Math.cos(0.35), c[1] + (R - ext - med / 2) * Math.sin(0.35) * sq]];
        A[`${kind}-intima`] = [[c[0] + (ri - 2) * Math.cos(1.1), c[1] + (ri - 2) * Math.sin(1.1) * sq]];
        A[`${kind}-lumen`] = [[c[0] - 10, c[1] - 6]];
        return s;
    }
    F.register('vessel_walls', {
        title: 'Walls of an artery, a vein and a capillary in cross-section',
        use_when: 'The three layers of arteries and veins: tunica intima (squamous endothelium), tunica media (smooth muscle and elastic fibres; thinner in veins), tunica externa (fibrous connective tissue with collagen fibres); capillaries are only endothelium.',
        subjects: ['Biology'],
        params: { label_mode: { type: 'string', enum: F.bio.LABEL_MODES }, highlight: { type: 'array', desc: 'e.g. artery-media, vein-media, capillary-intima' } },
        parts: 'artery-|vein-|capillary- + externa, media, intima, lumen',
        example: { highlight: ['artery-media', 'vein-media'] },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 800, H = 380, A = {};
            let s = vesselSection(id, 'artery', [270, 182], A) + vesselSection(id, 'vein', [500, 182], A) + vesselSection(id, 'capillary', [700, 182], A);
            s += tx(270, 62, 'Artery', { size: 17, anchor: 'middle', weight: 700 }) + tx(500, 62, 'Vein', { size: 17, anchor: 'middle', weight: 700 }) + tx(700, 62, 'Capillary', { size: 17, anchor: 'middle', weight: 700 });
            const names = { externa: 'Tunica externa\n(fibrous tissue, collagen)', media: 'Tunica media\n(smooth muscle,\nelastic fibres)', intima: 'Tunica intima\n(squamous endothelium)', lumen: 'Lumen' };
            const items = ['externa', 'media', 'intima', 'lumen'].map(k => ({ part: `artery-${k}`, text: names[k], side: 'left', at: A[`artery-${k}`].map(q => [540 - q[0], q[1]]) }));
            items.push({ part: 'vein-media', text: 'Thin tunica media', side: 'bottom', lx: 590, at: A['vein-media'] },
                { part: 'vein-lumen', text: 'Wide lumen', side: 'bottom', lx: 450, at: A['vein-lumen'] },
                { part: 'capillary-intima', text: 'Endothelium only\n(one cell thick)', side: 'bottom', lx: 700, at: A['capillary-intima'] });
            const L = leaders(items, { id, mode: p.label_mode, highlight: p.highlight, left: 150, right: 780, top: 16, bottom: H - 10, bottomY: 330, size: 13 });
            return figure(id, W, H, s + L.svg, label, L.key);
        }
    });

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
