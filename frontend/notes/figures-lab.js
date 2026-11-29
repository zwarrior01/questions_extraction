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
       respiratory_identification: Respiratory identification diagrams with phone-readable markers
       brief: experiments/figkit/briefs/respiratory_identification.json
       ====================================================================== */
    D.register('respiratory_identification', {
        title: "Respiratory identification diagrams with phone-readable markers",
        use_when: 'Biology, Breathing and Exchange of Gases 14.1.1 and 14.3 (Figs 14.1 and 14.3): numbered organ or lung–heart–tissue identification, without names or partial pressures. Reuses the established anatomy and circulation geometry with readable phone markers.',
        subjects: ['Biology'],
        params: {
            view: {"type": "string", "required": true, "enum": ["organs", "circuit"], "desc": "qualitative diagram view: organs or circulation circuit"}
        },
        parts: 'diagram, epiglottis, larynx, trachea, bronchus, bronchiole, alveoli, lung, pleural_membranes, pleural_fluid, heart, diaphragm, ribs, air, alveolus, pulmonary_artery, pulmonary_vein, systemic_arteries, systemic_veins, tissues, caption',
        example: {"view": "organs"},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const organs = p.view === 'organs', W = 420, H = organs ? 550 : 430;
            const baseId = id + '-base';
            const svg = organs
                ? F.render('anatomy', { base: 'human_respiratory_system', labels: ['alveoli'], label_mode: 'numbers' }, { id: baseId })
                : F.render('gas_exchange_circuit', { show_values: false, show_chambers: false, label_mode: 'numbers' }, { id: baseId });
            // Retain geometry and its numbered leaders. Remove the unneeded gas names,
            // not physical shapes or flow arrows; numerical marker identities are unchanged.
            let inner = svg.replace(/^<svg\b[^>]*>/, '').replace(/<\/svg>\s*$/, '');
            inner = inner.replace(/<text\b[^>]*>([\s\S]*?)<\/text>/g, (tag, content) => {
                const text = content.replace(/<[^>]*>/g, '').trim();
                return /^[1-6]$/.test(text) ? tag.replace(/font-size="[^"]*"/, 'font-size="27"') : '';
            });
            inner = inner.replace(/r="11\.5"/g, 'r="17"');
            inner = inner.split('data-figpart="' + baseId + ':').join('data-figpart="' + id + ':');
            if (!organs) {
                // Keep the systemic-artery marker clear of its horizontal vessel.
                const marker = '<g data-figpart="' + id + ':systemic_arteries"><circle';
                inner = inner.replace(marker, ln(560, 336, 560, 351, 'pencil', 1.1)
                    + '<g data-figpart="' + id + ':systemic_arteries" transform="translate(0 22)"><circle');
            }
            // Organ framing removes the old empty label column. Circuit scaling is
            // uniform, preserving all relative lengths and the direction of each arrow.
            let body = part(id, 'diagram', organs
                ? '<g transform="translate(-150 14)">' + inner + '</g>'
                : '<g transform="translate(0 12)">' + scaled(0, 0, W / 680, inner) + '</g>');
            body += part(id, 'caption', tx(W / 2, H - 20, organs ? 'Respiratory system' : 'Lung–heart–tissue circuit', { size: 20, anchor: 'middle' }));
            return figure(id, W, H, body, label, key([]));
        }
    });

    /* @@TOOLS@@  (figkit.py new <tool> adds a tool's skeleton above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
