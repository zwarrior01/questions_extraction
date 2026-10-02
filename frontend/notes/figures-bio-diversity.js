/* ==========================================================================
   Biology base drawings, unit "Diversity in the Living World" (NCERT Class 11,
   chapters 1–4). Load after figures.js and figures-bio.js.

   Each base is a drawing for the `anatomy` tool: named parts, a label anchor
   per part and the textbook's default labels. The drawings follow the
   organism's structure (drawn from biology, not traced); labels use the terms
   the chapter's text uses, so they work for "label the diagram" questions.

     Chapter 1, The Living World (tools, not bases):
       taxonomic_hierarchy (Fig 1.1 ladder; organisms at each rank; shared-character wedges; plays upward),
       taxa_nesting (taxa inside taxa: Panthera in Felidae in Carnivora …; plays outward),
       binomial_name (genus, specific epithet, author; printed and handwritten forms; common mistakes)

     Chapter 2, Biological Classification:
       bacteria_shapes, nostoc, dividing_bacterium,
       dinoflagellate, euglena, slime_mould, paramoecium,
       mucor, aspergillus, agaricus, tmv, bacteriophage
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.bio) throw new Error('figures-bio-diversity.js needs figures.js and figures-bio.js loaded first');
    const { num, esc } = F.kit;
    const { C, tube, spline, normals, offset, lengths, bez, unit, ang, nearest, rad, pt, poly } = F.bio.kit;
    const X = Object.assign({}, C, {
        plasmod: 'var(--bio-plasmod, #D5E6F3)', nucleus2: 'var(--bio-nucleus-2, #DCC6E8)', sporang: 'var(--bio-sporangium, #8C7A68)',
        conidia: 'var(--bio-conidia, #B9C35C)', stipe: 'var(--bio-stipe, #F4EDDB)', wall: 'var(--bio-wall, #CFD96B)'
    });
    const add = F.bio.addBase;

    /* ---- helpers ------------------------------------------------------------ */
    // deterministic "random" numbers, so a drawing never changes between renders
    const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const rot = (p, c, d) => { const a = rad(d), x = p[0] - c[0], y = p[1] - c[1]; return [c[0] + x * Math.cos(a) - y * Math.sin(a), c[1] + x * Math.sin(a) + y * Math.cos(a)]; };
    // closed smooth outline through control points (drawn clockwise on screen, so normals point outwards)
    function closedSpline(ctrl, per = 12) {
        const n = ctrl.length, out = [];
        for (let i = 0; i < n; i++) {
            const p0 = ctrl[(i - 1 + n) % n], p1 = ctrl[i], p2 = ctrl[(i + 1) % n], p3 = ctrl[(i + 2) % n];
            for (let k = 0; k < per; k++) {
                const t = k / per, t2 = t * t, t3 = t2 * t;
                out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
            }
        }
        return out;
    }
    const closedNormals = pts => pts.map((p, i) => {
        const a = pts[(i - 1 + pts.length) % pts.length], b = pts[(i + 1) % pts.length], t = unit([b[0] - a[0], b[1] - a[1]]);
        return [t[1], -t[0]];
    });
    const cubicPts = (p0, p1, p2, p3, n = 40) => Array.from({ length: n + 1 }, (_, k) => bez(p0, p1, p2, p3, k / n));
    // a wavy line along a polyline (flagella)
    function wavy(pts, amp, wl) {
        const ns = normals(pts), L = lengths(pts);
        return pts.map((p, i) => [p[0] + ns[i][0] * amp * Math.sin(2 * Math.PI * L[i] / wl), p[1] + ns[i][1] * amp * Math.sin(2 * Math.PI * L[i] / wl)]);
    }
    const line = (pts, color, w = 1.4, extra = '') => `<path d="${poly(pts)}" style="fill:none;stroke:${color}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
    const shape = (d, fill, w = 1.6, extra = '') => `<path d="${d}" style="fill:${fill};stroke:${X.line}" stroke-width="${w}" stroke-linejoin="round"${extra}/>`;
    const closed = pts => poly(pts) + ' Z';
    const g = (id, part, body, extra = '') => `<g data-figpart="${id}:${part}"${extra}>${body}</g>`;
    const ell = (c, rx, ry, fill, a = 0, w = 1.2, stroke = X.line) => `<ellipse cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" rx="${num(rx, 1)}" ry="${num(ry, 1)}"${a ? ` transform="rotate(${num(a, 1)} ${num(c[0], 1)} ${num(c[1], 1)})"` : ''} style="fill:${fill};stroke:${stroke}" stroke-width="${w}"/>`;
    const dot = (c, r, fill) => `<circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="${r}" style="fill:${fill}"/>`;
    // points inside a closed outline (rejection sampling in its box), for nuclei, granules, spores
    function scatter(outline, n, seed, margin = 0) {
        const r = rng(seed), xs = outline.map(p => p[0]), ys = outline.map(p => p[1]);
        const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
        const inside = q => { let c = false; for (let i = 0, j = outline.length - 1; i < outline.length; j = i++) { const a = outline[i], b = outline[j]; if ((a[1] > q[1]) !== (b[1] > q[1]) && q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
        const far = q => outline.every(p => Math.hypot(p[0] - q[0], p[1] - q[1]) >= margin);
        const out = [];
        for (let k = 0; k < n * 40 && out.length < n; k++) { const q = [x0 + r() * (x1 - x0), y0 + r() * (y1 - y0)]; if (inside(q) && far(q)) out.push(q); }
        return out;
    }

    /* ==========================================================================
       Chapter 2 · 2.1 Kingdom Monera
       ========================================================================== */
    add('bacteria_shapes', {
        title: 'Bacteria of different shapes: cocci, bacilli, spirilla, vibrio',
        W: 720, H: 300, cols: { left: 0, right: 720, top: 8, bottom: 292, bottomY: 284, topY: 28 },
        parts: { cocci: ['Cocci', 'bottom'], bacilli: ['Bacilli', 'bottom'], spirilla: ['Spirilla', 'bottom'], vibrio: ['Vibrio', 'bottom'], spore: ['Spore', 'top'], flagellum: ['Flagellum', 'top'] },
        default_labels: ['cocci', 'bacilli', 'spore', 'spirilla', 'flagellum', 'vibrio'],
        label_x: { spore: 300, flagellum: 520 },
        draw(id) {
            const A = {};
            // cocci: spheres, singly, in pairs and short chains
            const cc = [[-40, -30], [-22, -38], [-4, -31], [15, -40], [-31, -10], [-12, -13], [7, -8], [26, -17], [-39, 12], [-19, 9], [1, 14], [22, 7], [-27, 33], [-7, 35], [15, 30]];
            const s = cc.map(([dx, dy]) => `<circle cx="${95 + dx}" cy="${170 + dy}" r="8.6" style="fill:${X.bact};stroke:${X.line}" stroke-width="1.3"/>`).join('');
            let out = g(id, 'cocci', s);
            A.cocci = [[95, 212]];
            // bacilli: rods; one carries an endospore
            const rod = (x, y, L, T, a, extra = '') => `<g transform="translate(${x} ${y}) rotate(${a})"><rect x="${-L / 2}" y="${-T / 2}" width="${L}" height="${T}" rx="${T / 2}" style="fill:${X.bact};stroke:${X.line}" stroke-width="1.4"/>${extra}</g>`;
            out += g(id, 'bacilli', rod(226, 200, 84, 17, -12) + rod(258, 162, 80, 17, -22) + rod(300, 124, 78, 19, 32,
                `<g data-figpart="${id}:spore"><ellipse cx="20" cy="0" rx="11" ry="6.6" style="fill:${X.membrane};stroke:${X.line}" stroke-width="1.6"/><ellipse cx="20" cy="0" rx="5" ry="2.6" style="fill:${X.line}" opacity="0.35"/></g>`));
            A.bacilli = [[236, 208]];
            A.spore = [rot([320, 124], [300, 124], 32)];
            // spirilla: spiral rods with a tuft of flagella at each end
            const helix = (p0, p1, amp, waves) => {
                const pts = Array.from({ length: 61 }, (_, k) => [p0[0] + (p1[0] - p0[0]) * k / 60, p0[1] + (p1[1] - p0[1]) * k / 60]);
                const n = unit([p0[1] - p1[1], p1[0] - p0[0]]);
                return pts.map((p, k) => [p[0] + n[0] * amp * Math.sin(k / 60 * waves * 2 * Math.PI), p[1] + n[1] * amp * Math.sin(k / 60 * waves * 2 * Math.PI)]);
            };
            const tuft = (p, dir, n = 5) => Array.from({ length: n }, (_, k) => {
                const a = dir + (k - (n - 1) / 2) * 14, e = [p[0] + 30 * Math.cos(rad(a)), p[1] + 30 * Math.sin(rad(a))], m = [p[0] + 16 * Math.cos(rad(a + 8)), p[1] + 16 * Math.sin(rad(a + 8))];
                return `<path d="M${pt(p)} Q${pt(m)} ${pt(e)}" style="fill:none;stroke:${X.line}" stroke-width="0.9"/>`;
            }).join('');
            const s1 = helix([392, 216], [528, 108], 11, 2.5), s2 = helix([404, 118], [520, 206], 9, 2);
            out += g(id, 'spirilla', tube(poly(s1), X.bact, 8) + tube(poly(s2), X.bact, 7));
            out += g(id, 'flagellum', tuft(s1[60], -52) + tuft(s1[0], 128) + tuft(s2[0], -140, 4) + tuft(s2[60], 40, 4));
            A.spirilla = [[458, 190]];
            A.flagellum = [[s1[60][0] + 18 * Math.cos(rad(-52)), s1[60][1] + 18 * Math.sin(rad(-52))]];
            // vibrio: comma-shaped rods
            const comma = (cx, cy, a) => {
                const arc = Array.from({ length: 21 }, (_, k) => { const t = rad(-40 + k * 7.5); return rot([cx + 17 * Math.cos(t), cy + 17 * Math.sin(t)], [cx, cy], a); });
                return tube(poly(arc), X.bact, 10) + `<circle cx="${num(arc[0][0], 1)}" cy="${num(arc[0][1], 1)}" r="7.4" style="fill:${X.bact};stroke:${X.line}" stroke-width="1.4"/><circle cx="${num(arc[0][0], 1)}" cy="${num(arc[0][1], 1)}" r="5.6" style="fill:${X.bact}"/>`;
            };
            out += g(id, 'vibrio', comma(612, 152, 0) + comma(664, 142, 80) + comma(652, 198, 200) + comma(604, 202, -60));
            A.vibrio = [[636, 222]];
            return { svg: out, anchors: A };
        }
    });

    add('nostoc', {
        title: 'Nostoc: a filament of cells with heterocysts, in a mucilaginous sheath',
        W: 520, H: 430, cols: { left: 132, right: 408, top: 20, bottom: 420 },
        parts: { heterocyst: ['Heterocyst', 'right'], sheath: ['Mucilaginous\nsheath', 'right'], cell: ['Vegetative cell', 'left'] },
        default_labels: ['heterocyst', 'sheath'],
        draw(id) {
            const path = spline([[300, 50], [352, 62], [374, 96], [344, 128], [280, 140], [238, 174], [250, 226], [304, 256], [322, 302], [296, 346], [240, 370], [182, 360], [156, 322], [168, 282]], 16);
            const ns = normals(path), L = lengths(path), total = L[L.length - 1];
            let out = `<path d="${poly(path)}" style="fill:none;stroke:${X.sheath}" stroke-width="44" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>`;
            out += line(offset(path, ns, 22), X.line, 1.1, ' stroke-dasharray="1.5 4" opacity="0.6"') + line(offset(path, ns, -22), X.line, 1.1, ' stroke-dasharray="1.5 4" opacity="0.6"');
            out = g(id, 'sheath', out);
            const A = { sheath: [offset(path, ns, 22)[Math.round(path.length * 0.44)]] };
            let cells = '', hets = [], vegs = [];
            const r = rng(7);
            for (let k = 0, Ls = 10; Ls < total - 8; k++, Ls += 21.5) {
                let i = 0; while (i < L.length - 1 && L[i] < Ls) i++;
                const c = path[i], a = ang([ns[i][1], -ns[i][0]]);
                if (k % 8 === 5) {
                    const p1 = [c[0] + 10 * Math.cos(rad(a)), c[1] + 10 * Math.sin(rad(a))], p2 = [c[0] - 10 * Math.cos(rad(a)), c[1] - 10 * Math.sin(rad(a))];
                    cells += `<g data-figpart="${id}:heterocyst">${ell(c, 12.6, 11.2, X.sheath, a, 2.6)}${ell(c, 7, 6, X.phage, a, 0.8)}${dot(p1, 2.4, X.line)}${dot(p2, 2.4, X.line)}</g>`;
                    hets.push(c);
                } else {
                    let grains = '';
                    for (let j = 0; j < 4; j++) grains += dot([c[0] + (r() - 0.5) * 12, c[1] + (r() - 0.5) * 10], 1.1, X.line);
                    cells += `<g data-figpart="${id}:cell">${ell(c, 11.4, 10.2, X.cyto, a, 1.3)}${grains}</g>`;
                    vegs.push(c);
                }
            }
            out += cells;
            A.heterocyst = [hets[0]];
            if (hets[1]) A.heterocyst.push(hets[1]);
            A.cell = [nearest(vegs, [160, 330])];
            return { svg: out, anchors: A };
        }
    });

    add('dividing_bacterium', {
        title: 'A dividing bacterium (binary fission): cell wall, cell membrane, DNA',
        W: 520, H: 300, cols: { left: 0, right: 520, top: 8, bottom: 292, topY: 26 },
        parts: { cell_wall: ['Cell wall', 'top'], cell_membrane: ['Cell\nmembrane', 'top'], dna: ['DNA', 'top'] },
        default_labels: ['cell_wall', 'cell_membrane', 'dna'],
        label_x: { cell_wall: 70, cell_membrane: 178, dna: 330 },
        draw(id) {
            const c = [260, 175], R = -12;
            const body = 'M70,175 C70,135 90,135 110,135 L225,135 C245,135 250,155 260,155 C270,155 275,135 295,135 L410,135 C430,135 450,135 450,175 C450,215 430,215 410,215 L295,215 C275,215 270,195 260,195 C250,195 245,215 225,215 L110,215 C90,215 70,215 70,175 Z';
            const inner = `transform="translate(${c[0]} ${c[1]}) scale(0.965 0.82) translate(${-c[0]} ${-c[1]})"`;
            const knot = (cx, ph) => Array.from({ length: 181 }, (_, k) => {
                const t = k / 180 * 2 * Math.PI;
                return [cx + 44 * Math.sin(2 * t + ph) + 14 * Math.sin(5 * t), 175 + 14 * Math.sin(3 * t + ph) + 6 * Math.sin(7 * t + 1)];
            });
            const d1 = knot(165, 0.3), d2 = knot(355, 1.1);
            let out = `<defs><pattern id="${id}-dots" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.05" style="fill:${X.line}" opacity="0.5"/><circle cx="5" cy="5" r="0.8" style="fill:${X.line}" opacity="0.35"/></pattern></defs>`;
            out += `<g transform="rotate(${R} ${c[0]} ${c[1]})">`
                + g(id, 'cell_wall', `<path d="${body}" style="fill:${X.basement};stroke:${X.line}" stroke-width="12"/><path d="${body}" style="fill:${X.basement};stroke:${X.wall}" stroke-width="8.5"/>`)
                + `<path d="${body}" ${inner} style="fill:url(#${id}-dots);stroke:none"/>`
                + g(id, 'cell_membrane', `<path d="${body}" ${inner} style="fill:none;stroke:${X.line}" stroke-width="1.6" vector-effect="non-scaling-stroke"/>`)
                + g(id, 'dna', line(d1, X.nucleus, 1.8) + line(d2, X.nucleus, 1.8))
                + '</g>';
            const A = {
                cell_wall: [rot([120, 131], c, R)],
                cell_membrane: [rot([185, 175 - 40 * 0.82 + 1], c, R)],
                dna: [rot(nearest(d2, [345, 160]), c, R)]
            };
            return { svg: out, anchors: A };
        }
    });

    /* ==========================================================================
       Chapter 2 · 2.2 Kingdom Protista
       ========================================================================== */
    add('dinoflagellate', {
        title: 'A dinoflagellate (e.g. Gonyaulax): cellulose plates, two flagella',
        W: 520, H: 420, cols: { left: 160, right: 362, top: 18, bottom: 410 },
        parts: { plates: ['Cellulose\nplates', 'right'], furrow: ['Transverse\nfurrow', 'left'], transverse_flagellum: ['Transverse\nflagellum', 'right'], longitudinal_flagellum: ['Longitudinal\nflagellum', 'left'] },
        default_labels: ['plates', 'furrow', 'transverse_flagellum', 'longitudinal_flagellum'],
        draw(id) {
            const epi = 'M184,168 C186,118 228,70 262,52 C296,70 338,118 340,168 Z';
            const hypo = 'M184,194 C186,252 222,310 250,344 L256,388 L264,346 C300,308 338,252 340,194 Z';
            const girdle = 'M180,166 C218,178 306,178 344,166 L344,194 C306,206 218,206 180,194 Z';
            // plate sutures: lines from the furrow to the poles, crossed by one ring on each half
            let seams = '';
            [206, 232, 262, 292, 318].forEach((x, k) => {
                seams += `<path d="M${x},${170 + Math.abs(x - 262) * -0.05} Q${262 + (x - 262) * 0.55},110 262,56" style="fill:none;stroke:${X.line}" stroke-width="1.1"/>`;
                seams += `<path d="M${x},${196 + Math.abs(x - 262) * 0.02} Q${262 + (x - 262) * 0.6},290 256,340" style="fill:none;stroke:${X.line}" stroke-width="1.1"/>`;
            });
            seams += `<path d="M214,118 Q262,132 310,118" style="fill:none;stroke:${X.line}" stroke-width="1.1"/><path d="M206,258 Q260,276 318,258" style="fill:none;stroke:${X.line}" stroke-width="1.1"/>`;
            let out = g(id, 'plates', shape(epi, X.theca, 1.8, ` filter="url(#${id}-wob)"`) + shape(hypo, X.theca, 1.8, ` filter="url(#${id}-wob)"`) + seams);
            out += g(id, 'furrow', shape(girdle, X.bone, 1.6) + `<path d="M252,198 L258,300" style="stroke:${X.line}" stroke-width="3" opacity="0.45"/>`);
            // transverse flagellum lies in the furrow; the longitudinal one trails behind
            const band = Array.from({ length: 60 }, (_, k) => { const x = 184 + k * 156 / 59; return [x, 180 + 10 * (1 - Math.pow((x - 262) / 80, 2))]; });
            out += g(id, 'transverse_flagellum', line(wavy(band, 4, 13), X.line, 1.7));
            const trail = cubicPts([254, 200], [240, 280], [190, 330], [150, 404], 50);
            out += g(id, 'longitudinal_flagellum', line(wavy(trail, 5, 26), X.line, 1.8));
            return { svg: out, anchors: { plates: [[310, 116]], furrow: [[190, 184]], transverse_flagellum: [band[48]], longitudinal_flagellum: [trail[34]] } };
        }
    });

    add('euglena', {
        title: 'Euglena: pellicle, two flagella (a long and a short one), chloroplasts',
        W: 520, H: 330, cols: { left: 0, right: 520, top: 8, bottom: 322, topY: 30, bottomY: 316 },
        parts: {
            long_flagellum: ['Long flagellum', 'top'], short_flagellum: ['Short flagellum', 'bottom'], pellicle: ['Pellicle', 'top'],
            chloroplast: ['Chloroplasts', 'bottom'], nucleus: ['Nucleus', 'top'], eyespot: ['Eyespot', 'top'], contractile_vacuole: ['Contractile\nvacuole', 'bottom']
        },
        default_labels: ['long_flagellum', 'short_flagellum', 'pellicle', 'chloroplast', 'nucleus'],
        label_x: { long_flagellum: 80, eyespot: 196, nucleus: 318, pellicle: 440, short_flagellum: 96, contractile_vacuole: 214, chloroplast: 350 },
        draw(id) {
            const bodyPts = closedSpline([[162, 170], [186, 140], [240, 126], [300, 124], [360, 132], [420, 150], [470, 174], [420, 194], [360, 206], [300, 210], [240, 208], [188, 198]], 10);
            const body = closed(bodyPts);
            let stri = '';
            for (let x = 150; x < 480; x += 11) stri += `<line x1="${x}" y1="118" x2="${x + 26}" y2="214" style="stroke:${X.line}" stroke-width="0.6" opacity="0.4"/>`;
            let out = `<clipPath id="${id}-body"><path d="${body}"/></clipPath>`;
            out += g(id, 'pellicle', shape(body, X.cyto, 2, ` filter="url(#${id}-wob)"`) + `<g clip-path="url(#${id}-body)">${stri}</g>`);
            const chl = [[238, 150, 20], [262, 190, -15], [346, 150, 12], [372, 186, -10], [400, 164, 8], [228, 178, -30], [330, 196, 5], [336, 136, -6]];
            out += g(id, 'chloroplast', chl.map(([x, y, a]) => ell([x, y], 14, 5.2, X.chloro, a, 1)).join(''));
            out += g(id, 'nucleus', ell([298, 168], 24, 17, X.nucleus2, 0, 1.5) + dot([302, 166], 5, X.nucleus));
            out += g(id, 'contractile_vacuole', ell([206, 178], 7.5, 7.5, X.fluid, 0, 1.2));
            out += g(id, 'eyespot', ell([196, 152], 6, 4.2, X.spot, -20, 0.8));
            // reservoir at the front; the long flagellum leaves through it, the short one stays near it
            out += ell([180, 166], 10, 6, X.fluid, 0, 1);
            const longF = cubicPts([168, 164], [120, 150], [62, 168], [52, 120], 30).concat(cubicPts([52, 120], [44, 84], [84, 58], [126, 72], 24).slice(1));
            out += g(id, 'long_flagellum', line(wavy(longF, 3, 22), X.line, 1.8));
            const shortF = [[174, 170], [160, 178], [150, 190], [146, 202]];
            out += g(id, 'short_flagellum', line(spline(shortF, 6), X.line, 1.6));
            return {
                svg: out, anchors: {
                    long_flagellum: [longF[20]], short_flagellum: [[148, 198]], pellicle: [nearest(bodyPts, [430, 150])], chloroplast: [[262, 190], [372, 186]],
                    nucleus: [[298, 152]], eyespot: [[196, 150]], contractile_vacuole: [[206, 184]]
                }
            };
        }
    });

    add('slime_mould', {
        title: 'Slime mould: a plasmodium with many nuclei; fruiting bodies bear spores',
        W: 520, H: 400, cols: { left: 96, right: 420, top: 18, bottom: 392 },
        parts: { plasmodium: ['Plasmodium', 'right'], nuclei: ['Nuclei', 'left'], fruiting_body: ['Fruiting\nbody', 'right'], spores: ['Spores', 'right'] },
        extras: ['fruiting_bodies'],
        default_labels: ['plasmodium', 'nuclei', 'fruiting_body', 'spores'],
        draw(id, o = {}) {
            const withFruit = o.extras && o.extras.has('fruiting_bodies');
            const cx = withFruit ? 228 : 258, cy = 196;
            const blob = [];
            for (let k = 0; k < 90; k++) {
                const t = k / 90 * 2 * Math.PI, r = 118 * (1 + 0.12 * Math.sin(3 * t + 1) + 0.08 * Math.sin(5 * t + 2) + 0.05 * Math.sin(9 * t + 0.5));
                blob.push([cx + r * 1.08 * Math.cos(t), cy + r * 0.9 * Math.sin(t)]);
            }
            const d = closed(blob);
            let tex = '';
            scatter(blob, 90, 3, 10).forEach(q => { tex += dot(q, 1, X.line).replace('/>', ' opacity="0.25"/>'); });
            let out = g(id, 'plasmodium', `<path d="${d}" style="fill:${X.plasmod};stroke:${X.slime}" stroke-width="7" stroke-linejoin="round" filter="url(#${id}-wob)"/>${tex}`);
            const nuc = scatter(blob, 26, 5, 18);
            out += g(id, 'nuclei', nuc.map(q => dot(q, 3.2, X.line)).join(''));
            const A = { plasmodium: [nearest(blob, [cx + 140, cy - 30])], nuclei: [nearest(nuc, [cx - 60, cy]), nearest(nuc, [cx - 40, cy + 50])] };
            if (withFruit) {
                // fruiting bodies (sporangia) formed under unfavourable conditions; spores at the tips
                let fb = '', sp = '';
                [[398, 372, 404, 300], [428, 376, 440, 318], [458, 372, 470, 292]].forEach(([x0, y0, x1, y1]) => {
                    fb += tube(`M${x0},${y0} Q${x0 + 2},${(y0 + y1) / 2} ${x1},${y1 + 12}`, X.slime, 3);
                    fb += `<circle cx="${x1}" cy="${y1}" r="13" style="fill:${X.sporang};stroke:${X.line}" stroke-width="1.4"/>`;
                    for (let k = 0; k < 7; k++) sp += dot([x1 + 7 * Math.cos(k), y1 + 7 * Math.sin(k * 1.7)], 1.8, X.bone);
                });
                out += `<line x1="380" y1="378" x2="490" y2="378" style="stroke:${X.leader}" stroke-width="1.2" stroke-dasharray="3 4"/>`;
                out += g(id, 'fruiting_body', fb) + g(id, 'spores', sp);
                A.fruiting_body = [[431, 348]];
                A.spores = [[470, 292]];
            }
            return { svg: out, anchors: A };
        }
    });

    add('paramoecium', {
        title: 'Paramoecium: a ciliated protozoan with a gullet',
        W: 520, H: 340, cols: { left: 0, right: 520, top: 8, bottom: 332, topY: 30, bottomY: 328 },
        parts: {
            cilia: ['Cilia', 'top'], macronucleus: ['Macronucleus', 'top'], micronucleus: ['Micronucleus', 'top'], contractile_vacuole: ['Contractile vacuole', 'top'],
            gullet: ['Gullet', 'bottom'], food_vacuole: ['Food vacuole', 'bottom'], oral_groove: ['Oral groove', 'bottom']
        },
        default_labels: ['cilia', 'macronucleus', 'micronucleus', 'contractile_vacuole', 'gullet', 'food_vacuole'],
        label_x: { cilia: 60, macronucleus: 196, micronucleus: 316, contractile_vacuole: 440, food_vacuole: 150, gullet: 300, oral_groove: 420 },
        draw(id) {
            const outline = closedSpline([[74, 176], [96, 132], [160, 108], [250, 100], [340, 104], [420, 120], [458, 156], [450, 196], [404, 214], [350, 214], [308, 226], [258, 236], [196, 232], [120, 216]], 12);
            const ns = closedNormals(outline), L = lengths(outline.concat([outline[0]]));
            let cil = '', last = -99;
            outline.forEach((p, i) => { if (L[i] - last >= 6.5) { last = L[i]; cil += `<line x1="${num(p[0] + ns[i][0] * 1.5, 1)}" y1="${num(p[1] + ns[i][1] * 1.5, 1)}" x2="${num(p[0] + ns[i][0] * 9, 1)}" y2="${num(p[1] + ns[i][1] * 9, 1)}" style="stroke:${X.line}" stroke-width="0.9"/>`; } });
            let out = g(id, 'cilia', cil);
            out += shape(closed(outline), X.tissue2, 1.8, ` filter="url(#${id}-wob)"`);
            out += g(id, 'oral_groove', `<path d="M348,214 C326,212 312,220 300,226" style="fill:none;stroke:${X.line}" stroke-width="2.4" opacity="0.6"/>`);
            out += g(id, 'gullet', tube('M306,222 C296,206 282,196 264,192', X.tissue, 7));
            out += g(id, 'food_vacuole', [[198, 186, 8], [226, 144, 7], [350, 184, 7], [372, 140, 6], [330, 122, 6], [258, 194, 6]].map(([x, y, r]) => ell([x, y], r, r, X.fluid, 0, 1.1) + dot([x - 1, y + 1], 1.6, X.line) + dot([x + 2, y - 2], 1.3, X.line)).join(''));
            out += g(id, 'macronucleus', `<path d="M226,160 C226,136 262,128 290,134 C318,140 322,172 300,182 C288,188 276,176 262,180 C246,186 226,182 226,160 Z" style="fill:${X.nucleus2};stroke:${X.line}" stroke-width="1.5"/>`);
            out += g(id, 'micronucleus', ell([316, 150], 6.5, 6.5, X.nucleus, 0, 1));
            const cv = c => `<circle cx="${c[0]}" cy="${c[1]}" r="7" style="fill:${X.fluid};stroke:${X.line}" stroke-width="1.2"/>` + Array.from({ length: 7 }, (_, k) => {
                const a = rad(k * 360 / 7 + 10), p1 = [c[0] + 8 * Math.cos(a), c[1] + 8 * Math.sin(a)], p2 = [c[0] + 21 * Math.cos(a), c[1] + 21 * Math.sin(a)];
                return `<path d="M${pt(p1)} L${pt(p2)}" style="stroke:var(--fig-v, #2B59C3)" stroke-width="2.4" stroke-linecap="round" opacity="0.75"/>`;
            }).join('');
            out += g(id, 'contractile_vacuole', cv([148, 162]) + cv([404, 160]));
            const top = nearest(outline, [90, 130]);
            return {
                svg: out, anchors: {
                    cilia: [[top[0] - 6, top[1] - 7]], macronucleus: [[262, 136]], micronucleus: [[316, 144]], contractile_vacuole: [[404, 146]],
                    gullet: [[284, 204]], food_vacuole: [[198, 192]], oral_groove: [[326, 216]]
                }
            };
        }
    });

    /* ==========================================================================
       Chapter 2 · 2.3 Kingdom Fungi
       ========================================================================== */
    add('mucor', {
        title: 'Mucor: aseptate, coenocytic mycelium; sporangiophores bearing sporangia',
        W: 520, H: 440, cols: { left: 124, right: 402, top: 18, bottom: 432 },
        parts: { sporangium: ['Sporangium', 'right'], spores: ['Spores', 'right'], columella: ['Columella', 'right'], sporangiophore: ['Sporangiophore', 'left'], mycelium: ['Mycelium\n(aseptate,\ncoenocytic)', 'left'] },
        default_labels: ['sporangium', 'spores', 'sporangiophore', 'mycelium'],
        draw(id) {
            const main = spline([[140, 396], [210, 388], [280, 394], [350, 386], [420, 392], [480, 384]], 10);
            let out = g(id, 'mycelium', tube(poly(main), X.hypha, 7) + tube('M210,389 Q220,410 250,420', X.hypha, 5) + tube('M380,388 Q392,408 424,416', X.hypha, 5)
                + main.filter((_, k) => k % 3 === 1).map(p => dot(p, 1.6, X.nucleus)).join(''));
            const phores = [[[182, 390], [178, 300], [170, 150]], [[262, 392], [266, 260], [262, 112]], [[344, 388], [350, 300], [342, 172]]];
            out += g(id, 'sporangiophore', phores.map(([a, b, c]) => tube(`M${pt(a)} Q${pt(b)} ${pt(c)}`, X.hypha, 6)).join(''));
            const heads = [[170, 124, 28], [262, 84, 32], [342, 146, 26]];
            let spores = '';
            const r = rng(9);
            heads.forEach(([x, y, R]) => { for (let k = 0; k < 26; k++) { const a = r() * 2 * Math.PI, d = Math.sqrt(r()) * (R - 5); spores += dot([x + d * Math.cos(a), y + d * Math.sin(a)], 1.9, X.bone); } });
            out += g(id, 'sporangium', heads.map(([x, y, R]) => `<circle cx="${x}" cy="${y}" r="${R}" style="fill:${X.sporang};stroke:${X.line}" stroke-width="1.6" filter="url(#${id}-wob)"/>`).join(''));
            out += g(id, 'spores', spores);
            // the middle sporangium is drawn cut open: its dome-shaped columella inside
            out += g(id, 'columella', `<path d="M248,112 C246,92 254,82 262,82 C270,82 278,92 276,112 Z" style="fill:${X.hypha};stroke:${X.line}" stroke-width="1.2"/>`);
            return { svg: out, anchors: { sporangium: [[292, 76]], spores: [[248, 70]], columella: [[274, 100]], sporangiophore: [[178, 260], [268, 250]], mycelium: [[150, 396]] } };
        }
    });

    add('aspergillus', {
        title: 'Aspergillus: conidiophore bearing chains of conidia, on a septate mycelium',
        W: 520, H: 440, cols: { left: 150, right: 386, top: 18, bottom: 432 },
        parts: { conidia: ['Conidia\n(in chains)', 'right'], vesicle: ['Vesicle', 'right'], conidiophore: ['Conidiophore', 'left'], mycelium: ['Septate\nmycelium', 'left'] },
        default_labels: ['conidia', 'conidiophore', 'mycelium'],
        draw(id) {
            const hy = spline([[160, 398], [230, 392], [300, 398], [370, 390], [470, 396]], 10);
            let sept = '';
            [196, 250, 330, 410].forEach(x => { const p = nearest(hy, [x, 394]); sept += `<line x1="${num(p[0], 1)}" y1="${num(p[1] - 5, 1)}" x2="${num(p[0], 1)}" y2="${num(p[1] + 5, 1)}" style="stroke:${X.line}" stroke-width="1.6"/>`; });
            let out = g(id, 'mycelium', tube(poly(hy), X.hypha, 8) + sept);
            out += g(id, 'conidiophore', tube('M276,392 C274,330 268,260 268,196', X.hypha, 9));
            const V = [268, 170], R = 26;
            let chains = '', phial = '', ends = [];
            for (let a = -176; a <= -4; a += 13) {
                const u = [Math.cos(rad(a)), Math.sin(rad(a))];
                phial += `<line x1="${num(V[0] + u[0] * R, 1)}" y1="${num(V[1] + u[1] * R, 1)}" x2="${num(V[0] + u[0] * (R + 11), 1)}" y2="${num(V[1] + u[1] * (R + 11), 1)}" style="stroke:${X.line}" stroke-width="4.4" stroke-linecap="round"/>`;
                for (let k = 0; k < 5; k++) {
                    const d = R + 17 + k * 10.5, q = [V[0] + u[0] * d, V[1] + u[1] * d];
                    chains += `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="5" style="fill:${X.conidia};stroke:${X.line}" stroke-width="0.9"/>`;
                    if (k === 4) ends.push(q);
                }
            }
            out += phial + g(id, 'conidia', chains) + g(id, 'vesicle', `<circle cx="${V[0]}" cy="${V[1]}" r="${R}" style="fill:${X.hypha};stroke:${X.line}" stroke-width="1.6"/>`);
            return { svg: out, anchors: { conidia: [nearest(ends, [340, 120])], vesicle: [[V[0] + 22, V[1] + 12]], conidiophore: [[271, 300]], mycelium: [[210, 393]] } };
        }
    });

    add('agaricus', {
        title: 'Agaricus (mushroom): a basidiocarp with pileus, gills, annulus and stipe',
        W: 520, H: 460, cols: { left: 124, right: 396, top: 18, bottom: 452 },
        parts: { pileus: ['Pileus (cap)', 'right'], gills: ['Gills', 'right'], annulus: ['Annulus', 'right'], stipe: ['Stipe (stalk)', 'left'], mycelium: ['Mycelium', 'left'] },
        default_labels: ['pileus', 'gills', 'annulus', 'stipe', 'mycelium'],
        draw(id) {
            let out = '';
            let threads = '';
            const r = rng(4);
            for (let k = 0; k < 9; k++) { const x0 = 240 + k * 5, x1 = x0 + (r() - 0.5) * 110; threads += `<path d="M${x0},404 Q${(x0 + x1) / 2},${420 + r() * 10} ${num(x1, 1)},${num(440 + r() * 10, 1)}" style="fill:none;stroke:${X.line}" stroke-width="0.9"/>`; }
            out += `<line x1="160" y1="404" x2="360" y2="404" style="stroke:${X.leader}" stroke-width="1.2" stroke-dasharray="3 4"/>`;
            out += g(id, 'mycelium', threads);
            out += g(id, 'stipe', shape('M246,212 C242,290 238,350 232,396 C246,410 276,410 290,396 C284,350 280,290 276,212 Z', X.stipe, 1.8, ` filter="url(#${id}-wob)"`));
            out += g(id, 'annulus', shape('M236,246 C224,262 228,272 240,270 C250,276 272,276 282,270 C294,272 298,262 286,246 C272,256 250,256 236,246 Z', X.stipe, 1.5));
            let gl = '';
            for (let k = 1; k < 24; k++) { const t = k / 24, x = 138 + t * 246, yBot = (1 - t) * (1 - t) * 198 + 2 * (1 - t) * t * 266 + t * t * 198; gl += `<line x1="${num(x, 1)}" y1="${num(200 + 5 * Math.sin(Math.PI * t), 1)}" x2="${num(261 + (x - 261) * 0.35, 1)}" y2="${num(yBot - 3, 1)}" style="stroke:${X.line}" stroke-width="0.8" opacity="0.65"/>`; }
            out += g(id, 'gills', `<path d="M138,198 Q261,266 384,198 Q261,212 138,198 Z" style="fill:${X.gill};stroke:${X.line}" stroke-width="1.3"/>` + gl);
            let streaks = '';
            for (let k = 0; k < 9; k++) { const x = 170 + k * 23; streaks += `<path d="M${x},${196 - Math.abs(x - 261) * 0.1} Q${261 + (x - 261) * 0.6},120 261,84" style="fill:none;stroke:${X.line}" stroke-width="0.7" opacity="0.35"/>`; }
            out += g(id, 'pileus', shape('M134,198 C140,112 200,72 261,70 C322,72 382,112 388,198 C360,206 162,206 134,198 Z', X.cap, 1.8, ` filter="url(#${id}-wob)"`) + streaks);
            return { svg: out, anchors: { pileus: [[330, 118]], gills: [[350, 218]], annulus: [[290, 258]], stipe: [[244, 330]], mycelium: [[214, 430]] } };
        }
    });

    /* ==========================================================================
       Chapter 2 · 2.6 Viruses
       ========================================================================== */
    add('tmv', {
        title: 'Tobacco Mosaic Virus: RNA inside a helical capsid of capsomeres',
        W: 520, H: 330, cols: { left: 0, right: 520, top: 8, bottom: 322, topY: 28, bottomY: 318 },
        parts: { rna: ['RNA', 'bottom'], capsid: ['Capsid', 'bottom'], capsomere: ['Capsomere', 'top'] },
        default_labels: ['rna', 'capsid'],
        label_x: { rna: 120, capsid: 330, capsomere: 380 },
        draw(id) {
            // a rod seen slightly from the side: cross-sections are narrow ellipses (half-width E, half-height R)
            const cy = 164, R = 86, E = 20, x0 = 200, x1 = 470, P = 24;          // P: axial rise of the helix per turn
            const at = (u, th, r = R) => [u - E * (r / R) * Math.cos(th), cy - r * Math.sin(th)];
            let out = `<path d="M${x0},${cy - R} L${x1},${cy - R} A${E},${R} 0 0,1 ${x1},${cy + R} L${x0},${cy + R} A${E},${R} 0 0,1 ${x0},${cy - R} Z" style="fill:${X.capsid};stroke:${X.line}" stroke-width="1.4"/>`
                + `<path d="M${x0},${cy - R} L${x1},${cy - R} A${E},${R} 0 0,1 ${x1},${cy + R} L${x0},${cy + R} Z" style="fill:#000" opacity="0.18"/>`;
            // capsomeres: bumps along the helix on the half facing us; foreshortened towards the top and bottom edges
            const caps = [];
            for (let u0 = x0 - P; u0 <= x1; u0 += P) for (let d = -84; d <= 84; d += 12) {
                const th = rad(d), u = u0 + d / 360 * P;
                if (u < x0 + 4 || u > x1 - 2) continue;
                caps.push({ p: at(u, th), c: Math.cos(th), a: ang([P / 360 * 12 + 0.01, -R * rad(12) * Math.cos(th)]) });
            }
            caps.sort((a, b) => a.c - b.c);
            const bump = q => `<ellipse cx="${num(q.p[0], 1)}" cy="${num(q.p[1], 1)}" rx="${num(Math.max(3.2, 8.6 * q.c), 1)}" ry="${num(P * 0.42, 1)}" transform="rotate(${num(q.a + 90, 1)} ${num(q.p[0], 1)} ${num(q.p[1], 1)})" style="fill:${X.capsid};stroke:${X.line}" stroke-width="0.7"/>`
                + (q.c < 0.6 ? `<ellipse cx="${num(q.p[0], 1)}" cy="${num(q.p[1], 1)}" rx="${num(Math.max(3.2, 8.6 * q.c), 1)}" ry="${num(P * 0.42, 1)}" transform="rotate(${num(q.a + 90, 1)} ${num(q.p[0], 1)} ${num(q.p[1], 1)})" style="fill:#000" opacity="${num(0.3 * (0.6 - q.c), 2)}"/>` : '');
            // bumps stay inside the rod's outline
            const rodPath = `M${x0},${cy - R} L${x1},${cy - R} A${E},${R} 0 0,1 ${x1},${cy + R} L${x0},${cy + R} A${E},${R} 0 0,1 ${x0},${cy - R} Z`;
            out = g(id, 'capsid', out + `<clipPath id="${id}-rod"><path d="${rodPath}"/></clipPath><g clip-path="url(#${id}-rod)">${caps.map(bump).join('')}</g>`);
            // RNA: the coil the capsid is wound on, left bare beyond the end of the rod (a looser pitch so it reads as a coil)
            const beads = [], PR = 38;
            for (let u = x0 + 8; u >= x0 - 96; u -= PR / 24) { const th = 2 * Math.PI * (u - x0) / PR; beads.push({ p: at(u, th, 60), c: Math.cos(th) }); }
            const back = beads.filter(b => b.c < 0), frontB = beads.filter(b => b.c >= 0);
            const bead = (b, o) => `<circle cx="${num(b.p[0], 1)}" cy="${num(b.p[1], 1)}" r="6.6" style="fill:${X.rbc};stroke:${X.line}" stroke-width="0.9"${o ? ` opacity="${o}"` : ''}/>`;
            out = g(id, 'rna', back.map(b => bead(b, 0.55)).join('')) + out + g(id, 'rna', frontB.map(b => bead(b)).join(''));
            const front = caps.filter(q => q.c > 0.85).map(q => q.p);
            out += g(id, 'capsomere', '');
            return { svg: out, anchors: { rna: [nearest(frontB.map(b => b.p), [150, 230])], capsid: [nearest(front, [340, 250])], capsomere: [nearest(front, [390, 100])] } };
        }
    });

    add('bacteriophage', {
        title: 'Bacteriophage: head, collar, sheath, base plate and tail fibres',
        W: 520, H: 470, cols: { left: 196, right: 336, top: 18, bottom: 400, bottomY: 456 },
        parts: { head: ['Head', 'right'], collar: ['Collar', 'right'], sheath: ['Sheath', 'left'], base_plate: ['Base plate', 'right'], tail_fibres: ['Tail fibres', 'bottom'] },
        default_labels: ['head', 'collar', 'sheath', 'tail_fibres'],
        label_x: { tail_fibres: 420 },
        label_y: { sheath: 238 },
        draw(id) {
            const P = { T: [258, 30], UL: [212, 60], UR: [304, 60], LL: [212, 170], LR: [304, 170], B: [258, 200], P1: [258, 72], P2: [234, 112], P3: [282, 112], P4: [258, 152] };
            const tri = [['T', 'UL', 'P1', 0.1], ['T', 'P1', 'UR', 0], ['UL', 'P1', 'P2', 0.2], ['P1', 'P2', 'P3', 0.05], ['P1', 'UR', 'P3', 0.12], ['UL', 'P2', 'LL', 0.3], ['UR', 'P3', 'LR', 0.18], ['P2', 'P3', 'P4', 0.1], ['P2', 'P4', 'LL', 0.24], ['P3', 'P4', 'LR', 0.08], ['LL', 'P4', 'B', 0.3], ['LR', 'P4', 'B', 0.2]];
            let head = tri.map(([a, b, c, k]) => {
                const d = `M${pt(P[a])} L${pt(P[b])} L${pt(P[c])} Z`;
                return `<path d="${d}" style="fill:${X.capsid};stroke:${X.line}" stroke-width="1.1" stroke-linejoin="round"/>` + (k ? `<path d="${d}" style="fill:#000;stroke:none" opacity="${k}"/>` : '');
            }).join('');
            let out = g(id, 'head', head);
            out += g(id, 'collar', ell([258, 210], 17, 5.5, X.phage, 0, 1.3));
            let rings = '';
            for (let y = 220; y <= 314; y += 6) rings += `<line x1="246" y1="${y}" x2="270" y2="${y}" style="stroke:${X.line}" stroke-width="1"/>`;
            out += g(id, 'sheath', `<rect x="246" y="216" width="24" height="102" rx="3" style="fill:${X.capsid};stroke:${X.line}" stroke-width="1.4"/>` + rings);
            const legs = [[[224, 326], [150, 272], [94, 412]], [[236, 330], [198, 296], [162, 444]], [[292, 326], [366, 272], [422, 412]], [[280, 330], [318, 296], [354, 444]]];
            out += g(id, 'tail_fibres', legs.map(([a, b, c]) => tube(`M${pt(a)} L${pt(b)} L${pt(c)}`, X.phage, 4)).join(''));
            out += g(id, 'base_plate', `<path d="M226,318 L290,318 L298,332 L218,332 Z" style="fill:${X.phage};stroke:${X.line}" stroke-width="1.4"/>` + [232, 248, 268, 284].map(x => `<line x1="${x}" y1="332" x2="${x}" y2="342" style="stroke:${X.line}" stroke-width="2"/>`).join(''));
            return { svg: out, anchors: { head: [[296, 96]], collar: [[272, 210]], sheath: [[248, 262]], base_plate: [[294, 326]], tail_fibres: [[394, 342]] } };
        }
    });

    /* ==========================================================================
       Chapter 1 · The Living World: tools for classification and naming
       ========================================================================== */
    const { checkParams } = F.kit;
    const { tx, figure, arrow: barrow, COL } = F.bio.kit;
    // "Phylum or Division" → "phylum"; "*Panthera*" → "panthera"
    const slug = s => String(s).replace(/\*/g, '').toLowerCase().replace(/\s+or\s+.*$/, '').replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '') || 'x';
    const plainLen = s => String(s).replace(/\*/g, '').replace(/_(\w)/g, '$1').length;
    const textW = (s, size) => Math.max(...String(s).split('\n').map(plainLen)) * size * 0.5;   // Kalam, roughly
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const glow = on => on ? ` style="filter:drop-shadow(0 0 3px ${X.hl})"` : '';
    const BOOK_RANKS = ['Species', 'Genus', 'Family', 'Order', 'Class', 'Phylum or Division', 'Kingdom'];
    const STEP = 1.1;   // seconds per rank (or per nesting level) when a figure plays

    F.register('taxonomic_hierarchy', {
        title: 'Taxonomic hierarchy, species up to kingdom (Fig 1.1)',
        use_when: 'The ranks of classification in ascending order (species, genus, family, order, class, phylum/division, kingdom); optionally an organism placed at every rank, and wedges showing that shared characters fall and the organisms included grow going up. Plays rank by rank, from species upwards.',
        subjects: ['Biology'],
        params: {
            ranks: { type: 'array', desc: 'rank names from the lowest up; default the book\'s seven: Species, Genus, Family, Order, Class, Phylum or Division, Kingdom' },
            examples: { type: 'array', desc: 'up to 2 organisms: {name: column heading, taxa: [its taxon at each rank, lowest first, one per rank]}; *italic* for genus and species names' },
            trend: { type: 'boolean', desc: 'wedges beside the ladder: characters the members share (most at species) and organisms included (most at kingdom)' },
            blank: { type: 'array', desc: 'rank ids (species, genus, family, order, class, phylum, kingdom) drawn as empty boxes, for fill-in questions' },
            highlight: { type: 'array', desc: 'rank ids to emphasise' }
        },
        parts: 'each rank id (species, genus, family, order, class, phylum, kingdom); <example>-<rank> cells (e.g. lion-family); shared, included',
        example: { examples: [{ name: 'Lion', taxa: ['*Panthera leo*', '*Panthera*', 'Felidae', 'Carnivora', 'Mammalia', 'Chordata', 'Animalia'] }], trend: true },
        animate: { param: 'at', end: p => ((p.ranks || BOOK_RANKS).length - 1) * STEP + 0.8, label: 'climb' },
        validate(p) {
            const errs = checkParams(this.params, p);
            const ranks = p.ranks || BOOK_RANKS, ids = ranks.map(slug);
            if (ranks.length < 2 || ranks.length > 10) errs.push('ranks must have 2–10 names');
            if (new Set(ids).size !== ids.length) errs.push('rank names must be different');
            if ((p.examples || []).length > 2) errs.push('at most 2 examples');
            (p.examples || []).forEach((e, i) => {
                if (!e || !e.name || !Array.isArray(e.taxa)) errs.push(`examples[${i}] needs name and taxa`);
                else if (e.taxa.length !== ranks.length) errs.push(`examples[${i}].taxa needs ${ranks.length} entries, one per rank, lowest first`);
            });
            [...(p.blank || []), ...(p.highlight || [])].forEach(r => { if (!ids.includes(r)) errs.push(`unknown rank id "${r}" (use ${ids.join(', ')})`); });
            return errs;
        },
        render(p, id, label) {
            const ranks = p.ranks || BOOK_RANKS, n = ranks.length, ids = ranks.map(slug), exs = p.examples || [];
            const hl = new Set(p.highlight || []), blank = new Set(p.blank || []);
            const rowH = 62, top = 16 + (exs.length || p.trend ? 46 : 0);
            const trendW = p.trend ? 150 : 0, ladW = 230;
            const exW = exs.length ? Math.max(170, ...exs.flatMap(e => [e.name, ...e.taxa]).map(t => textW(t, 17) + 30)) : 0;
            const x0 = 16 + trendW, W = Math.max(360, x0 + ladW + exs.length * (exW + 18) + 16), H = top + n * rowH + 12;
            const yOf = i => top + (n - 1 - i) * rowH + rowH / 2;            // rank i (0 = lowest), centre line
            const playing = p.at != null, lv = playing ? p.at / STEP : n;     // how far the climb has got, in ranks
            const shown = i => !playing || i <= lv + 1e-9;
            const cur = playing ? clamp(Math.floor(lv + 1e-9), 0, n - 1) : -1;
            const cx = x0 + ladW / 2;
            let s = `<rect x="${x0}" y="${top}" width="${ladW}" height="${n * rowH}" rx="4" style="fill:${X.basement}"/>`;   // the book's pale panel
            // wedges: shared characters narrow upwards, organisms included widen upwards (they grow as the figure climbs)
            if (p.trend) {
                const yb = top + n * rowH - 6, yt = top + 6, ycut = playing ? Math.max(yt, yOf(Math.min(lv, n - 1)) - rowH / 2) : yt;
                const wedge = (wx, widen, part, fill, head) => {
                    const hw = y => { const f = (yb - y) / (yb - yt); return 3 + 26 * (widen ? f : 1 - f); };
                    const ys = Array.from({ length: 21 }, (_, k) => yb - (yb - ycut) * k / 20);
                    const pts = ys.map(y => [wx - hw(y), y]).concat(ys.slice().reverse().map(y => [wx + hw(y), y]));
                    return g(id, part, `<path d="${poly(pts)} Z" style="fill:${fill};stroke:${X.line}" stroke-width="1.1" opacity="0.85"/>`
                        + tx(wx, top - 28, head, { size: 14, anchor: 'middle', color: X.label }), glow(hl.has(part)));
                };
                s += wedge(16 + 40, false, 'shared', 'var(--bio-cyto, #CFE6B8)', 'Characters\nshared');
                s += wedge(16 + 112, true, 'included', 'var(--sticky-amber, #FCEBCB)', 'Organisms\nincluded');
            }
            // dotted guides from each rank to its example cells
            if (exs.length) for (let i = 0; i < n; i++) if (shown(i)) s += `<line x1="${x0 + ladW}" y1="${num(yOf(i), 1)}" x2="${W - 16}" y2="${num(yOf(i), 1)}" style="stroke:${X.leader}" stroke-width="1" stroke-dasharray="3 5" opacity="0.6"/>`;
            // arrows between ranks: each grows upward in turn while the figure plays
            for (let i = 1; i < n; i++) {
                const f = playing ? clamp(lv - (i - 1), 0, 1) : 1;
                if (f <= 0.05) continue;
                const y1 = yOf(i - 1) - 14, y2 = yOf(i) + 17;
                s += barrow(id, [cx, y1], [cx, y1 + (y2 - y1) * f], 'ink', 2);
            }
            ranks.forEach((r, i) => {
                if (!shown(i)) return;
                const on = hl.has(ids[i]) || i === cur, y = yOf(i);
                const body = blank.has(ids[i])
                    ? `<rect x="${cx - 72}" y="${y - 16}" width="144" height="32" rx="4" style="fill:${X.paper};stroke:${X.label}" stroke-width="1.3" stroke-dasharray="5 4"/>`
                    : tx(cx, y, r, { size: 20, anchor: 'middle', middle: true, color: on ? X.hl : X.label, weight: on ? 700 : null });
                s += g(id, ids[i], `<rect class="hit" x="${x0 + 6}" y="${y - 22}" width="${ladW - 12}" height="44" rx="6" style="fill:transparent"/>` + body);
            });
            exs.forEach((e, k) => {
                const ex = x0 + ladW + 18 + k * (exW + 18), es = slug(e.name);
                s += tx(ex + exW / 2, top - 16, e.name, { size: 18, anchor: 'middle', weight: 700 });
                e.taxa.forEach((t, i) => {
                    if (!shown(i)) return;
                    const y = yOf(i), on = hl.has(ids[i]) || i === cur;
                    s += g(id, `${es}-${ids[i]}`, `<rect x="${ex}" y="${num(y - 19, 1)}" width="${num(exW, 1)}" height="38" rx="9" style="fill:${k ? X.fluid : X.cyto};stroke:${on ? X.hl : X.line}" stroke-width="${on ? 2.2 : 1.1}"/>`
                        + (blank.has(ids[i]) ? '' : tx(ex + exW / 2, y, t, { size: 17, anchor: 'middle', middle: true })));
                });
            });
            return figure(id, W, H, s, label);
        }
    });

    /* Taxa inside taxa: each group is a box around its members, labelled with its rank and name. Members flow in
       rows and wrap, so a deep tree still fits. Playing it closes the boxes around their members one level at a time
       (genus first, kingdom last): the hierarchy built from the bottom up. */
    const TINTS = ['var(--sticky-gray, #EEF0F3)', 'var(--bio-fluid, #DCEFFA)', 'var(--bio-cyto, #CFE6B8)', 'var(--sticky-amber, #FCEBCB)',
        'var(--bio-tissue-2, #FAD9E0)', 'var(--bio-basement, #FBF6DE)', 'var(--bio-sheath, #CFE9F7)'];
    const NPAD = 10, NGAP = 10, NHEAD = 28;
    function nestMeasure(n, maxW) {
        if (!(n.children || []).length) {
            n.w = Math.max(textW(n.name, 15), n.sub ? textW(n.sub, 13) : 0) + 24;
            n.h = n.sub ? 48 : 32;
            n.level = 0;
            return n;
        }
        n.children.forEach(c => nestMeasure(c, maxW - 2 * NPAD));
        const rows = [];
        let row = [], rw = 0;
        n.children.forEach(c => {
            if (row.length && rw + NGAP + c.w > maxW - 2 * NPAD) { rows.push(row); row = []; rw = 0; }
            rw += (row.length ? NGAP : 0) + c.w;
            row.push(c);
        });
        rows.push(row);
        n.rows = rows;
        n.inner = Math.max(...rows.map(r => r.reduce((a, c) => a + c.w, 0) + NGAP * (r.length - 1)));
        n.w = Math.max(n.inner, (n.rank ? textW(n.rank, 13) + 8 : 0) + textW(n.name, 16) + 6) + 2 * NPAD;
        n.h = NHEAD + rows.reduce((a, r) => a + Math.max(...r.map(c => c.h)), 0) + NGAP * (rows.length - 1) + NPAD;
        n.level = 1 + Math.max(...n.children.map(c => c.level));
        return n;
    }
    function nestDraw(n, x, y, depth, ctx) {
        const part = slug(n.name), on = ctx.hl.has(part);
        if (!(n.children || []).length) {
            const body = `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(n.w, 1)}" height="${n.h}" rx="16" style="fill:${X.paper};stroke:${on ? X.hl : X.line}" stroke-width="${on ? 2.4 : 1.2}"/>`
                + tx(x + n.w / 2, y + 21, n.name, { size: 15, anchor: 'middle', color: on ? X.hl : X.label, weight: on ? 700 : null })
                + (n.sub ? tx(x + n.w / 2, y + 39, n.sub, { size: 13, anchor: 'middle', color: X.leader }) : '');
            return g(id_(ctx), part, body, glow(on));
        }
        // boxes at the same depth are the same rank, so they close together: deepest (genus) first, outermost last
        const op = clamp(ctx.lv - (ctx.maxD - depth + 1) + 1, 0, 1);
        let s = '';
        if (op > 0) {
            const nameX = x + NPAD + (n.rank ? textW(n.rank, 13) + 8 : 0);
            s += g(id_(ctx), part, `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(n.w, 1)}" height="${num(n.h, 1)}" rx="11" style="fill:${TINTS[depth % TINTS.length]};stroke:${on ? X.hl : X.line}" stroke-width="${on ? 2.6 : 1.3}"/>`
                + (n.rank ? tx(x + NPAD, y + 20, n.rank, { size: 13, color: X.leader }) : '')
                + tx(nameX, y + 20, n.name, { size: 16, weight: 700, color: on ? X.hl : X.label }),
                ` opacity="${num(op, 2)}"${on ? ` style="filter:drop-shadow(0 0 3px ${X.hl})"` : ''}`);
        }
        let yy = y + NHEAD;
        n.rows.forEach(r => {
            const rw = r.reduce((a, c) => a + c.w, 0) + NGAP * (r.length - 1);
            let xx = x + NPAD + (n.w - 2 * NPAD - rw) / 2;
            r.forEach(c => { s += nestDraw(c, xx, yy, depth + 1, ctx); xx += c.w + NGAP; });
            yy += Math.max(...r.map(c => c.h)) + NGAP;
        });
        return s;
    }
    const id_ = ctx => ctx.id;
    const nestNodes = (n, out = []) => { out.push(n); (n.children || []).forEach(c => nestNodes(c, out)); return out; };
    // depth of the deepest group (a taxon with members) below the root; the root is depth 0
    const groupDepth = (n, d = 0) => Math.max(d, ...(n.children || []).filter(c => (c.children || []).length).map(c => groupDepth(c, d + 1)));

    F.register('taxa_nesting', {
        title: 'Taxa nested inside taxa (species in a genus, genera in a family …)',
        use_when: 'How taxonomic categories contain one another, with real organisms: lion, tiger, leopard in Panthera; Panthera and Felis in Felidae; Felidae and Canidae in Carnivora; Carnivora and Primata in Mammalia … or a plant family such as Solanaceae. Plays from the innermost group outwards.',
        subjects: ['Biology'],
        params: {
            tree: { type: 'object', required: true, desc: 'the outermost taxon: {name, rank, children: [taxa or organisms]}; an organism (or any taxon drawn as a single tag) has no children and may have sub, e.g. {name: "Lion", sub: "*Panthera leo*"}; *italic* for genus and species names' },
            width: { type: 'number', desc: 'widest the figure may grow before members wrap to a new row (default 700)' },
            highlight: { type: 'array', desc: 'ids (the names in lower case, e.g. "felidae", "lion") to emphasise' }
        },
        parts: 'every taxon or organism, by its name in lower case with _ for spaces (felidae, panthera, lion)',
        example: { tree: { rank: 'Family', name: 'Felidae', children: [{ rank: 'Genus', name: '*Panthera*', children: [{ name: 'Lion', sub: '*P. leo*' }, { name: 'Tiger', sub: '*P. tigris*' }] }, { rank: 'Genus', name: '*Felis*', children: [{ name: 'Cat' }] }] } },
        animate: { param: 'at', end: p => { try { return (groupDepth(p.tree) + 1) * STEP + 0.6; } catch (e) { return 0; } }, label: 'build' },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (!p.tree || !p.tree.name) return errs.concat('tree needs a name');
            const all = nestNodes(p.tree);
            if (all.length > 60) errs.push('at most 60 taxa and organisms');
            all.forEach(n => { if (!n || !n.name) errs.push('every taxon needs a name'); });
            const ids = all.map(n => slug(n.name));
            const dup = ids.filter((x, i) => ids.indexOf(x) !== i);
            if (dup.length) errs.push(`names must be different (they are the part ids): ${[...new Set(dup)].join(', ')}`);
            (p.highlight || []).forEach(h => { if (!ids.includes(h)) errs.push(`unknown highlight "${h}"`); });
            if (p.width != null && !(p.width >= 300 && p.width <= 1000)) errs.push('width must be 300–1000');
            return errs;
        },
        render(p, id, label) {
            const root = nestMeasure(JSON.parse(JSON.stringify(p.tree)), p.width || 700);
            const ctx = { id, hl: new Set(p.highlight || []), lv: p.at != null ? p.at / STEP : Infinity, maxD: groupDepth(p.tree) };
            return figure(id, root.w + 20, root.h + 20, nestDraw(root, 10, 10, 0, ctx), label);
        }
    });

    /* A scientific name taken apart: genus + specific epithet (+ author), the printed and handwritten forms, how
       local names converge on one scientific name, and wrong ways of writing it. */
    F.register('binomial_name', {
        title: 'Binomial name and its parts (Mangifera indica Linn.)',
        use_when: 'Binomial nomenclature: which word is the genus and which the specific epithet, capital vs small first letter, italics in print, each word underlined separately in handwriting, the author abbreviation at the end; why one scientific name replaces many local names; spotting a wrongly written name.',
        subjects: ['Biology'],
        params: {
            genus: { type: 'string', required: true, desc: 'e.g. "Mangifera"' },
            epithet: { type: 'string', required: true, desc: 'the specific epithet, e.g. "indica"' },
            author: { type: 'string', desc: 'abbreviated author after the epithet, e.g. "Linn."' },
            author_note: { type: 'string', desc: 'what the author part tells, e.g. "first described by Linnaeus"' },
            common: { type: 'string', desc: 'the common English name, e.g. "Mango"' },
            local_names: { type: 'array', desc: '[{name, lang}]: local names that all mean this one organism' },
            rules: { type: 'boolean', desc: 'label each part with its rule (default true); false for "name the parts" questions' },
            handwritten: { type: 'boolean', desc: 'also show the handwritten form, each word underlined separately' },
            wrong: { type: 'array', desc: '[{text, why}]: incorrectly written forms, crossed out with the reason; *italic* as printed' },
            highlight: { type: 'array', desc: 'genus, epithet, author, local, handwritten' }
        },
        parts: 'genus, epithet, author, local, common, handwritten, wrong-<n> (from 1)',
        example: { genus: 'Mangifera', epithet: 'indica', author: 'Linn.', author_note: 'first described by Linnaeus', common: 'Mango', handwritten: true, wrong: [{ text: '*Mangifera Indica*', why: 'the specific epithet starts with a small letter' }] },
        validate(p) {
            const errs = checkParams(this.params, p);
            if (p.genus && !/^[A-Z][a-z]+$/.test(p.genus)) errs.push('genus must be one word starting with a capital letter (put mistakes in "wrong")');
            if (p.epithet && !/^[a-z][a-z-]*$/.test(p.epithet)) errs.push('epithet must be one word in small letters (put mistakes in "wrong")');
            (p.local_names || []).forEach((l, i) => { if (!l || !l.name) errs.push(`local_names[${i}] needs name`); });
            if ((p.local_names || []).length > 5) errs.push('at most 5 local names');
            (p.wrong || []).forEach((w, i) => { if (!w || !w.text) errs.push(`wrong[${i}] needs text`); });
            if ((p.wrong || []).length > 3) errs.push('at most 3 wrong forms');
            (p.highlight || []).forEach(h => { if (!['genus', 'epithet', 'author', 'local', 'common', 'handwritten'].includes(h) && !/^wrong-\d+$/.test(h)) errs.push(`unknown highlight "${h}"`); });
            return errs;
        },
        render(p, id, label) {
            const W = 720, hl = new Set(p.highlight || []), rules = p.rules !== false, col = part => hl.has(part) ? X.hl : X.label;
            let s = '', y = 14;
            const SERIF = `font-family="Georgia, 'Times New Roman', serif"`;   // print looks typeset, handwriting looks written
            // many local names (the common English one too) → one scientific name
            const locs = (p.local_names || []).length ? [...(p.common ? [{ name: p.common, lang: 'English' }] : []), ...p.local_names] : [];
            if (locs.length) {
                const bw = locs.map(l => Math.max(textW(l.name, 17), l.lang ? textW(l.lang, 12) : 0) + 26), gap = 16;
                let bx = (W - bw.reduce((a, b) => a + b, 0) - gap * (locs.length - 1)) / 2, body = '';
                const meet = [W / 2, y + 124];
                locs.forEach((l, i) => {
                    const c = [bx + bw[i] / 2, y + 22];
                    body += `<rect x="${num(bx, 1)}" y="${y}" width="${num(bw[i], 1)}" height="44" rx="14" style="fill:${X.cyto};stroke:${X.line}" stroke-width="1.1"/>`
                        + tx(c[0], y + 20, l.name, { size: 17, anchor: 'middle' }) + (l.lang ? tx(c[0], y + 37, l.lang, { size: 12, anchor: 'middle', color: X.leader }) : '')
                        + `<line x1="${num(c[0], 1)}" y1="${y + 46}" x2="${num(meet[0] + (c[0] - meet[0]) * 0.12, 1)}" y2="${meet[1] - 6}" style="stroke:${X.leader}" stroke-width="1.2" stroke-dasharray="4 4"/>`;
                    bx += bw[i] + gap;
                });
                body += tx(W - 16, y + 84, 'many local names,\none scientific name', { size: 13, anchor: 'end', color: X.leader });
                s += g(id, 'local', body, glow(hl.has('local')));
                y += 116;
            } else if (p.common) { s += g(id, 'common', tx(W / 2, y + 10, p.common, { size: 16, anchor: 'middle', color: col('common') })); y += 18; }
            // the printed name, word by word
            const NS = 42, AS = 30, gapW = 20;
            const words = [{ part: 'genus', text: p.genus, size: NS, italic: true }, { part: 'epithet', text: p.epithet, size: NS, italic: true }]
                .concat(p.author ? [{ part: 'author', text: p.author, size: AS, italic: false }] : []);
            words.forEach(w => { w.w = plainLen(w.text) * w.size * (w.italic ? 0.56 : 0.5); w.hw = plainLen(w.text) * w.size * 0.5; });   // serif italic is wider than Kalam
            const total = words.reduce((a, w) => a + w.w, 0) + gapW * (words.length - 1);
            let wx = Math.max(140, (W - total) / 2);
            const base = y + 46;
            words.forEach(w => {
                w.x = wx; w.cx = wx + w.w / 2;
                s += g(id, w.part, tx(wx, base, w.italic ? `*${w.text}*` : w.text, { size: w.size, color: col(w.part), weight: hl.has(w.part) ? 700 : null }), ` ${SERIF}`);
                wx += w.w + gapW;
            });
            s += tx(16, base - 12, 'Printed', { size: 15, color: X.leader }) + tx(16, base + 6, '(italics)', { size: 13, color: X.leader });
            y = base + 10;
            if (rules) {
                const notes = { genus: 'Genus (generic name)\nCapital first letter', epithet: 'Specific epithet\nsmall first letter', author: `Author, abbreviated\n${p.author_note || 'who first described it'}` };
                const lw = words.map(w => textW(notes[w.part], 14) + 10);
                // label centres under their words, pushed apart where they would overlap
                const cs = words.map(w => w.cx);
                for (let k = 1; k < cs.length; k++) cs[k] = Math.max(cs[k], cs[k - 1] + (lw[k - 1] + lw[k]) / 2);
                const over = cs[cs.length - 1] + lw[lw.length - 1] / 2 - (W - 8);
                if (over > 0) for (let k = 0; k < cs.length; k++) cs[k] -= over;
                words.forEach((w, k) => {
                    const by = y + 4, bx0 = w.x + 2, bx1 = w.x + w.w - 2, m = (bx0 + bx1) / 2;
                    const brace = `M${num(bx0, 1)},${by} Q${num(bx0, 1)},${by + 9} ${num(bx0 + 10, 1)},${by + 9} L${num(m - 6, 1)},${by + 9} Q${num(m, 1)},${by + 9} ${num(m, 1)},${by + 16} Q${num(m, 1)},${by + 9} ${num(m + 6, 1)},${by + 9} L${num(bx1 - 10, 1)},${by + 9} Q${num(bx1, 1)},${by + 9} ${num(bx1, 1)},${by}`;
                    s += g(id, w.part, `<path d="${brace}" style="fill:none;stroke:${col(w.part)}" stroke-width="1.5"/>`
                        + `<line x1="${num(m, 1)}" y1="${by + 16}" x2="${num(cs[k], 1)}" y2="${by + 28}" style="stroke:${X.leader}" stroke-width="1"/>`
                        + tx(cs[k], by + 44, notes[w.part], { size: 14, anchor: 'middle', color: col(w.part) }));
                });
                y += 84;
            }
            // handwritten: the same words, upright, each underlined on its own
            if (p.handwritten) {
                const hb = y + 44;
                let hx = Math.max(140, (W - total) / 2), body = '';
                words.forEach(w => {
                    body += tx(hx, hb, w.text, { size: w.size }) + (w.part !== 'author' ? `<line x1="${num(hx, 1)}" y1="${hb + 8}" x2="${num(hx + w.hw, 1)}" y2="${hb + 8}" style="stroke:${X.label}" stroke-width="2" stroke-linecap="round"/>` : '');
                    hx += w.hw + gapW + 8;
                });
                body += tx(16, hb - 12, 'Handwritten', { size: 15, color: X.leader }) + tx(16, hb + 6, '(underline each\nword separately)', { size: 13, color: X.leader });
                s += g(id, 'handwritten', `<g font-family="${F.bio.kit.HAND_FONT}">${body}</g>`, glow(hl.has('handwritten')));
                y = hb + 30;
            }
            // wrong forms, crossed out, with the reason
            (p.wrong || []).forEach((w, i) => {
                const wy = y + 34, tw = textW(w.text, 30) * 0.94;
                const body = `<path d="M18,${wy - 22} L40,${wy} M40,${wy - 22} L18,${wy}" style="stroke:${COL.a}" stroke-width="3" stroke-linecap="round"/>`
                    + `<g ${SERIF}>${tx(56, wy, w.text, { size: 30 })}</g>`
                    + `<line x1="52" y1="${wy - 10}" x2="${num(60 + tw, 1)}" y2="${wy - 10}" style="stroke:${COL.a}" stroke-width="2" opacity="0.8"/>`
                    + (w.why ? tx(56, wy + 22, w.why, { size: 14, color: X.leader }) : '');
                s += g(id, `wrong-${i + 1}`, body, glow(hl.has(`wrong-${i + 1}`)));
                y = wy + (w.why ? 30 : 12);
            });
            return figure(id, W, y + 14, s, label);
        }
    });

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
