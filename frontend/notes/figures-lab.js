/* ==========================================================================
   Figure lab (QXFigures pack): tools being made, NOT loaded by the app's pages. A tool is written here, checked
   with experiments/figkit (python figkit.py check <tool>), reviewed, then promoted to figures-phys-ext.js
   (figkit.py promote <tool>). Load after figures.js and figures-phys.js.

   Every tool draws with the shared kit (QXFigures.draw, from figures-phys.js) so it looks like the rest of the
   library: see experiments/figkit/FIGKIT.md.

     kit_demo: every piece of the kit, drawn once (the visual reference for authors)
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.draw) throw new Error('figures-lab.js needs figures.js and figures-phys.js loaded first');
    const D = F.draw;
    // the kit's pieces by name, the same in figures-lab.js and figures-phys-ext.js (a tool moves between them unchanged)
    const { figure, key, tx, R, given, giv, fmt, sig, gnum, VALUES, ln, arr, dim, arc, rightMark, poly, shade, quad, box, ball, cylinder, coil, scaled, part, ground, wall, ceiling, support, pulley, ropeOver, bar, load, force, dimension, angleMark, meter, frame, niceTicks, ease, magnify, clamp, G, MODULI, modulusOf, num, deg, cvar, esc, checkParams } = D;

    /* ======================================================================
       kit_demo: the kit's apparatus pieces, each in its own panel, labelled with the call that draws it
       ====================================================================== */
    D.register('kit_demo', {
        title: 'The figure kit: every apparatus piece once (for figure authors)',
        use_when: 'Reference sheet for people writing figure tools: what pulley, ropeOver, bar, support, load, force, dimension, angleMark, coil and the label placer draw. Not for questions.',
        params: {
            panel: { type: 'string', enum: ['all', 'pulley', 'bar', 'labels', 'colours'], desc: 'one panel or all (default)' }
        },
        parts: 'pulley, rope, loads, bar, supports, forces, dimension, angle, spring, placed',
        example: { panel: 'all' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            // panels 380 wide, stacked: on a phone every label stays readable (size × 336 / 380 ≥ 13 px)
            const W = 380, PH = 270, want = !p.panel || p.panel === 'all' ? ['pulley', 'bar', 'labels', 'colours'] : [p.panel];
            let body = '', y = 0;
            const cap = (yy, s) => tx(W / 2, yy, s, { size: 15, color: 'pencil', anchor: 'middle' });
            want.forEach((panel, n) => {
                if (n) body += ln(16, y, W - 16, y, 'pencil', 1, '3 4');
                if (panel === 'pulley') {          // a pulley on a ceiling, a rope over it, two loads
                    body += part(id, 'supports', support(110, y + 34, 270, y + 34, 'up'));
                    body += part(id, 'pulley', pulley(190, y + 84, 28, { mountY: y + 34 }));
                    const rope = ropeOver(190, y + 84, 28, y + 178, y + 206);
                    body += part(id, 'rope', rope.svg) + part(id, 'loads', load(rope.left[0], rope.left[1], 'm₁') + load(rope.right[0], rope.right[1], 'm₂'));
                    body += cap(y + PH - 14, 'support · pulley · ropeOver · load');
                } else if (panel === 'bar') {      // a bar hinged on a wall, at an angle, two forces and the angle
                    body += part(id, 'supports', support(60, y + 30, 60, y + 220, 'left'));
                    body += part(id, 'bar', bar(60, y + 190, 300, y + 90, 14));
                    body += ln(60, y + 190, 170, y + 190, 'pencil', 1.3, true) + part(id, 'angle', angleMark(60, y + 190, 60, 0, 22.6, 'θ'));
                    body += part(id, 'forces', force(id, 300, y + 90, 0, 80, 'W', 'a') + force(id, 180, y + 140, 50, -70, 'F', 'v'));
                    body += cap(y + PH - 14, 'support · bar · angleMark · force');
                } else if (panel === 'labels') {   // a spring and a block, a dimension; the block's label placed clear of lines
                    const place = D.labelPlacer(W, y + PH);
                    body += part(id, 'supports', support(50, y + 60, 50, y + 160, 'left'));
                    body += part(id, 'spring', coil(50, 210, y + 110, 8, 11) + box(210, y + 88, 54, 44));
                    place.segment(50, y + 110, 210, y + 110);
                    place.box([210, y + 88, 264, y + 132]);
                    body += part(id, 'dimension', dimension(id, 50, y + 190, 210, y + 190, 'x = 0.20 m', { off: 22 }));
                    const q = place.label([[264, y + 92]], 'm', 21, 10);
                    body += part(id, 'placed', tx(q.x, q.y, 'm', { anchor: q.anchor, size: 21 }));
                    body += cap(y + PH - 14, 'coil · box · dimension · labelPlacer');
                } else if (panel === 'colours') {  // the palette: what each colour means
                    [['ink', 'structure, supports'], ['a', 'forces, loads'], ['v', 'what is asked'], ['green', 'tension, results'], ['amber', 'a second object'], ['pencil', 'guides, notes']]
                        .forEach(([c, what], i) => {
                            const yy = y + 40 + i * 34;
                            body += ln(40, yy, 110, yy, c, 4) + tx(124, yy + 6, `${c}: ${what}`, { size: 18, color: c === 'pencil' ? 'pencil' : 'ink' });
                        });
                    body += cap(y + PH - 14, 'the palette (cvar / helper colour names)');
                }
                y += PH;
            });
            return figure(id, W, y, body, label, key([['pulley', 'pulley'], ['rope', 'rope over the pulley'], ['loads', 'loads'], ['bar', 'bar'], ['forces', 'forces'], ['angle', 'angle'], ['spring', 'spring'], ['dimension', 'dimension']]));
        }
    });

    /* ======================================================================
       body_cavity_section: Transverse animal body section with germ layers and an unnamed body space
       brief: experiments/figkit/briefs/body_cavity_section.json
       ====================================================================== */
    D.register('body_cavity_section', {
        title: "Transverse animal body section with germ layers and an unnamed body space",
        use_when: "Animal Kingdom NCERT 4.1.3–4.1.4, Figures 4.2–4.3: interpret body cavities from the arrangement of mesoderm around the gut and body wall.",
        params: {
            lining: {"type": "string", "required": true, "enum": ["both", "outer", "filled"], "desc": "mesoderm placement: both cavity boundaries, outer boundary only, or solid interval without a cavity"},
            gut_radius: {"type": "number", "min": 22, "max": 34, "desc": "schematic radius of gut lumen, SVG units"}
        },
        parts: "ectoderm, mesoderm, endoderm, gut, space",
        example: {"lining": "both", "gut_radius": 28},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 440, H = 360, cx = 172, cy = 172;
            const r = p.gut_radius === undefined ? 28 : p.gut_radius;
            // Nested rings are tissue layers, not concentric anatomical organs.
            // Neutral fills carry no force/result meaning. The unfilled annulus is X.
            const ring = (outer, inner, fill) => `<path d="M ${cx + outer} ${cy} a ${outer} ${outer} 0 1 0 ${-2 * outer} 0 a ${outer} ${outer} 0 1 0 ${2 * outer} 0 M ${cx + inner} ${cy} a ${inner} ${inner} 0 1 0 ${-2 * inner} 0 a ${inner} ${inner} 0 1 0 ${2 * inner} 0" fill="${fill}" fill-rule="evenodd" stroke="${cvar('ink')}" stroke-width="2.2"/>`;
            let body = part(id, 'ectoderm', ring(114, 103, 'var(--sticky-gray, #D9D2C3)'));
            let meso = ring(103, p.lining === 'filled' ? r + 10 : 89, 'var(--fig-box, #9CCBEA)');
            if (p.lining === 'both') meso += ring(r + 24, r + 10, 'var(--fig-box, #9CCBEA)');
            body += part(id, 'mesoderm', meso);
            body += part(id, 'endoderm', ring(r + 10, r, 'var(--sticky, #FFF4B8)'));
            body += part(id, 'gut', tx(cx, cy + 6, 'Gut', {size: 19, anchor: 'middle'}));
            // Each leader approaches from free space and ends on the named tissue.
            body += tx(34, 30, 'Ectoderm', {size: 20}) + poly([[86, 37], [105, 62], [118, 77]], 'pencil', 1.3);
            body += tx(300, 105, 'Mesoderm', {size: 20}) + poly([[294, 101], [273, 101], [242, 105]], 'pencil', 1.3);
            if (p.lining === 'both') body += poly([[294, 111], [270, 228], [cx + r + 12, cy + 16]], 'pencil', 1.3);
            body += tx(292, 274, 'Endoderm', {size: 20}) + poly([[286, 267], [258, 261], [cx + 0.7 * (r + 5), cy + 0.7 * (r + 5)]], 'pencil', 1.3);
            body += part(id, 'space', p.lining === 'filled' ? '' : tx(cx - (89 + r + (p.lining === 'both' ? 24 : 10)) / 2, cy + 7, 'X', {size: 22, anchor: 'middle', color: 'v'}));
            body += tx(220, 333, 'Transverse section · schematic', {size: 18, anchor: 'middle', color: 'pencil'});
            return figure(id, W, H, body, label, key([]));
        }
    });

    /* @@TOOLS@@  (figkit.py new <tool> adds a tool's skeleton above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
