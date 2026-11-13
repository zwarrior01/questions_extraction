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
       string_drop: A mass falls on an elastic string (or onto a spring): release, taut and lowest positions
       brief: experiments/figkit/briefs/string_drop.json
       ====================================================================== */
    D.register('string_drop', {
        title: "A mass falls on an elastic string (or onto a spring): release, taut and lowest positions",
        use_when: "Energy with an elastic string or spring: a mass released from rest a height h above the point where the string becomes taut (or above a spring) falls, the string stretches to a maximum extension x where the mass stops for an instant. mg(h + x) = ½kx². Solids C1 (elastic energy), Work-Energy.",
        params: {
            h: {"type": "number", "required": true, "min": 0, "desc": "fall before the string becomes taut, m"},
            L0: {"type": "number", "min": 0.01, "desc": "natural length of the string, m (shown when given)"},
            m: {"type": "number", "min": 0, "desc": "mass, kg"},
            k: {"type": "number", "min": 0, "desc": "force constant of the string, N/m (shown when given)"},
            kind: {"type": "string", "enum": ["string", "spring"], "desc": "an elastic string hanging from a support, or a spring standing on the floor that the mass falls on (default string)"},
            show: {"type": "string", "enum": ["all", "release", "taut", "lowest"], "desc": "which positions (default all)"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "support, string, mass-release, mass-taut, mass-lowest, h, x",
        example: {"h": 0.2, "m": 0.5, "k": 100},
        validate(p) {
            const e = checkParams(this.params, p);
            if (p.k != null && p.k <= 0) e.push('k must be positive for an elastic restoring force');
            if (p.m != null && p.m <= 0) e.push('give a positive falling mass m');
            if (p.kind !== 'spring' && p.L0 != null && p.h >= p.L0) e.push('L0 must exceed h so release is below the fixed support');
            return e;
        },
        render(p, id, label) {
            const W = 440, H = 480, spring = p.kind === 'spring', x = 200, taut = 260;
            const fall = p.h === 0 ? 0 : clamp(160 * p.h / (p.h + 0.2), 42, 150);
            const ys = { release: taut - fall, taut, lowest: taut + 88 }, show = p.show || 'all';
            let body = part(id, 'support', spring ? support(150, 396, 250, 396, 'down') : support(150, 62, 250, 62, 'up'));
            // A vertical spring drawn with the same coil kit as the book tools.
            const springAt = (y, dash) => `<g transform="translate(${x} 396) rotate(-90)"${dash ? ' opacity="0.38"' : ''}>${coil(0, 396 - y, 0, y === taut ? 7 : 4, 11)}</g>`;
            if (spring) {
                body += part(id, 'string', springAt(taut, true) + springAt(show === 'release' || show === 'taut' ? taut : ys.lowest, false));
            } else {
                const end = show === 'release' ? ys.release : show === 'taut' ? taut : ys.lowest;
                if (fall > 0 && (show === 'all' || show === 'release')) {
                    const pts = Array.from({ length: 51 }, (_, i) => [x + 12 * Math.sin(i * Math.PI / 5) * Math.sin(i * Math.PI / 50), 62 + (ys.release - 62) * i / 50]);
                    body += part(id, 'string', `<g opacity="0.45">${poly(pts, 'pencil', 1.6, true)}</g>`);
                }
                if (show !== 'release' || fall === 0) body += part(id, 'string', ln(x, 62, x, end, 'ink', 2.3));
                if (p.L0 != null) body += part(id, 'string', dimension(id, 85, 62, 85, taut, 'L₀', { size: 20 })
                    + (p.values === false ? '' : tx(22, 56, giv(p, 'L₀', p.L0, 'm'), { size: 19 })));
            }
            ['release', 'taut', 'lowest'].forEach(stage => {
                if (show !== 'all' && show !== stage) return;
                if (stage === 'release' && fall === 0 && show === 'all') return;
                const yy = ys[stage], old = stage !== 'lowest', by = spring ? yy - 28 : yy;
                body += part(id, `mass-${stage}`, box(x - 21, by, 42, 28, undefined, old)
                    + tx(270, by + 19, stage === 'taut' ? (fall === 0 ? 'release / taut' : spring ? 'first contact' : 'just taut') : stage, { size: 19, color: old ? 'pencil' : 'ink' }));
                if (stage === 'lowest') body += tx(270, by + 48, p.m != null ? giv(p, 'm', p.m, 'kg') : 'm', { size: 20 });
            });
            body += part(id, 'h', dimension(id, 130, ys.release, 130, taut, '', { color: 'ink' })
                + tx(106, (ys.release + taut) / 2 + 6, 'h', { size: 21, anchor: 'end' })
                + (p.values === false ? '' : tx(22, 30, giv(p, 'h', p.h, 'm'), { size: 19 })));
            body += part(id, 'x', dimension(id, 130, taut, 130, ys.lowest, 'x', { color: 'v', size: 22 }));
            [ys.release, taut, ys.lowest].forEach(y => { body += ln(132, y, 177, y, 'pencil', 1.1, true); });
            if (p.k != null) body += tx(245, 30, giv(p, 'k', p.k, 'N/m'), { size: 19 });
            body += tx(W / 2, 453, 'positions shown schematically', { anchor: 'middle', color: 'pencil', size: 17 });
            return figure(id, W, H, body, label, key([['support', 'fixed support'], ['string', spring ? 'spring' : 'elastic string'], ['mass-release', 'released from rest'], ['mass-taut', 'natural length reached'], ['mass-lowest', 'instantaneous lowest position'], ['h', 'initial fall'], ['x', 'unknown maximum deformation']]));
        }

    });

    /* @@TOOLS@@  (figkit.py new <tool> adds a tool's skeleton above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
