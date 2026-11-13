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

    /* ======================================================================
       wire_load_tests: The same wire tested with two or three different loads, drawn side by side
       brief: experiments/figkit/briefs/wire_load_tests.json
       ====================================================================== */
    D.register('wire_load_tests', {
        title: "The same wire tested with two or three different loads, drawn side by side",
        use_when: "One wire measured separately under different loads (Solids 8.5.1): its total length under each load, to find the natural length or Young's modulus from two readings. Not two wires: the same wire, separate tests.",
        params: {
            tests: {"type": "array", "required": true, "desc": "2–3 tests: {F (N) or m (kg), length (m, the measured total length)}"},
            name: {"type": "string", "desc": "the wire's name or material, shown once"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "support, wire-<n>, load-<n>, length-<n>",
        example: {"tests": [{"F": 300, "length": 1.23}, {"F": 900, "length": 1.29}]},
        validate(p) {
            const e = checkParams(this.params, p), ts = Array.isArray(p.tests) ? p.tests : [];
            if (ts.length < 2 || ts.length > 3) e.push('tests needs 2–3 separate load measurements');
            ts.forEach((t, i) => {
                if (!t || !Number.isFinite(t.length) || t.length <= 0) e.push(`tests[${i}] needs positive measured length, m`);
                if (!t || (t.F == null) === (t.m == null)) e.push(`tests[${i}] needs exactly one of F (N) or m (kg)`);
                else if (!Number.isFinite(t.F == null ? t.m : t.F) || (t.F == null ? t.m : t.F) < 0) e.push(`tests[${i}] load must be finite and nonnegative`);
            });
            if (p.name && p.name.length > 25) e.push('use a material name of at most 25 characters');
            return e;
        },
        render(p, id, label) {
            const n = p.tests.length, PW = n === 2 ? 220 : 170, W = PW * n, H = 470, sub = ['₁', '₂', '₃'];
            const lengths = p.tests.map(t => t.length), lo = Math.min(...lengths), hi = Math.max(...lengths);
            let body = tx(W / 2, 28, p.name || 'same wire · separate tests', { anchor: 'middle', size: 20 });
            p.tests.forEach((t, i) => {
                const c = PW * (i + 0.5), x = c - 20, end = hi === lo ? 240 : 190 + 80 * (t.length - lo) / (hi - lo);
                if (i) body += ln(PW * i, 48, PW * i, 432, 'pencil', 1, true);
                body += tx(c, 68, `test ${sub[i]}`, { anchor: 'middle', size: 20 });
                body += part(id, 'support', support(x - 33, 100, x + 33, 100, 'up'))
                    + part(id, `wire-${i + 1}`, ln(x, 100, x, end, 'ink', 2.4));
                body += part(id, `length-${i + 1}`, dimension(id, c + 42, end, c + 42, 100, `L${sub[i]}`, { off: 10, size: 20 })
                    + ln(x + 6, end, c + 42, end, 'pencil', 1, true)
                    + (p.values === false ? '' : tx(c, 420, giv(p, `L${sub[i]}`, t.length, 'm'), { anchor: 'middle', size: 19 })));
                body += part(id, `load-${i + 1}`, t.F != null ? force(id, x, end, 0, 65, giv(p, `W${sub[i]}`, t.F, 'N'), 'a', { size: 19 })
                    : load(x, end, '') + tx(c, end + 67, giv(p, `m${sub[i]}`, t.m, 'kg'), { anchor: 'middle', size: 19 }));
            });
            body += tx(W / 2, 451, 'length differences magnified', { anchor: 'middle', size: 17, color: 'pencil' });
            return figure(id, W, H, body, label, key([['support', 'same fixed support in each test'], ...p.tests.flatMap((t, i) => [[`wire-${i + 1}`, 'same wire in a separate test'], [`load-${i + 1}`, 'test load'], [`length-${i + 1}`, 'measured total length']])]));
        }

    });

    /* ======================================================================
       rotating_rod: A rod spinning in a horizontal plane about an axis through its centre (or one end)
       brief: experiments/figkit/briefs/rotating_rod.json
       ====================================================================== */
    D.register('rotating_rod', {
        title: "A rod spinning in a horizontal plane about an axis through its centre (or one end)",
        use_when: "A rotating rod is stretched by the inward (centripetal) pull it needs: the tension is largest at the axis and zero at the free ends; a small element at distance r, thickness dr. JEE-level: extension of a rotating rod (Solids + circular motion).",
        params: {
            L: {"type": "number", "required": true, "min": 0.01, "desc": "length of the rod, m"},
            axis: {"type": "string", "enum": ["centre", "end"], "desc": "where the axis is (default centre)"},
            omega: {"type": "number", "min": 0, "desc": "angular speed, rad/s (shown when given)"},
            m: {"type": "number", "min": 0, "desc": "mass of the rod, kg (shown when given)"},
            element: {"type": "boolean", "desc": "draw the element at r with dr (default true)"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "rod, axis, omega, element, r, stretch",
        example: {"L": 1.2, "axis": "centre", "omega": 100, "m": 3},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 460, H = 400, len = clamp(p.L * 250, 170, 310), left = (W - len) / 2, right = left + len, y = 210;
            const ax = p.axis === 'end' ? left : W / 2, e = ax + 0.65 * (right - ax), dr = 22;
            let body = tx(W / 2, 30, 'view from above', { size: 19, anchor: 'middle', color: 'pencil' });
            body += part(id, 'rod', bar(left, y, right, y, 18))
                + part(id, 'axis', ball(ax, y, 7, 'var(--paper)') + ball(ax, y, 2.5, 'var(--ink)')
                    + tx(ax, y + 40, 'axis', { anchor: 'middle', size: 18 }));
            if (p.omega !== 0) {
                const pts = Array.from({ length: 41 }, (_, i) => { const a = deg(35 + 280 * i / 40); return [ax + 54 * Math.cos(a), y - 54 * Math.sin(a)]; });
                body += part(id, 'omega', `<path d="M${pts.map(q => q.map(v => num(v, 2)).join(',')).join(' L')}" style="fill:none;stroke:${cvar('ink')}" stroke-width="2.6" marker-end="url(#${id}-ink)"/>`);
                if (p.m !== 0) body += part(id, 'stretch', arr(id, right - 12, y, right + 30, y, 'v', 2.8)
                    + (p.axis === 'end' ? '' : arr(id, left + 12, y, left - 30, y, 'v', 2.8)));
            }
            body += part(id, 'omega', tx(clamp(ax, 140, 310), 111, giv(p, 'ω', p.omega, 'rad/s'), { anchor: 'middle', size: 20 }));
            if (p.element !== false) {
                body += part(id, 'element', box(e - dr / 2, y - 12, dr, 24, 'var(--sticky, #FFF4B8)')
                    + dimension(id, e - dr / 2, 166, e + dr / 2, 166, 'dr', { off: -18, size: 20 }));
                body += part(id, 'r', dimension(id, ax, 290, e, 290, 'r', { off: 21, size: 21 })
                    + ln(ax, 264, ax, 294, 'pencil', 1, true) + ln(e, y + 17, e, 294, 'pencil', 1, true));
            }
            body += part(id, 'rod', dimension(id, left, 348, right, 348, giv(p, 'L', p.L, 'm'), { off: 20, size: 20 }));
            if (p.m != null) body += tx(W - 22, 70, giv(p, 'm', p.m, 'kg'), { anchor: 'end', size: 19 });
            return figure(id, W, H, body, label, key([['rod', 'rotating rod'], ['axis', 'rotation axis normal to the page'], ['omega', 'angular speed'], ['element', 'small material element'], ['r', 'distance from the axis'], ['stretch', 'outward displacement of the free ends']]));
        }

    });

    /* ======================================================================
       oblique_section: A bar under axial tension cut by an inclined plane: normal and tangential stress on the plane
       brief: experiments/figkit/briefs/oblique_section.json
       ====================================================================== */
    D.register('oblique_section', {
        title: "A bar under axial tension cut by an inclined plane: normal and tangential stress on the plane",
        use_when: "Stress on an oblique section of a bar under axial load: the plane's normal makes θ with the bar axis; the force on the plane resolves into a normal part (F cos θ) and a tangential (shear) part (F sin θ); the plane's area is A/cos θ. JEE-level extension of Solids 8.2.",
        params: {
            F: {"type": "number", "required": true, "min": 0, "desc": "axial tensile force, N"},
            A_cm2: {"type": "number", "min": 0, "desc": "cross-sectional area of the bar, cm² (shown when given)"},
            theta: {"type": "number", "required": true, "min": 0, "max": 80, "desc": "angle between the plane's normal and the bar axis, degrees"},
            components: {"type": "boolean", "desc": "draw the normal and tangential components on the plane (default true)"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "bar, force-left, force-right, plane, normal, angle, normal-part, tangential-part",
        example: {"F": 20000, "A_cm2": 4, "theta": 30},
        validate(p) {
            const e = checkParams(this.params, p);
            if (p.A_cm2 != null && p.A_cm2 <= 0) e.push('A_cm2 must be positive for a bar cross-section');
            return e;
        },
        render(p, id, label) {
            const W = 480, H = 540, a = deg(p.theta), c = Math.cos(a), s = Math.sin(a), half = clamp(23 * Math.sqrt((p.A_cm2 || 4) / 4), 16, 27), cut = half * Math.tan(a);
            let body = part(id, 'bar', bar(70, 125, 410, 125, 2 * half));
            body += part(id, 'plane', ln(240 - cut, 125 - half, 240 + cut, 125 + half, 'v', 3, true));
            if (p.F > 0) body += part(id, 'force-left', force(id, 70, 125, -44, 0, '', 'a') + tx(43, 95, 'F', { anchor: 'middle', color: 'a', size: 21 }))
                + part(id, 'force-right', force(id, 410, 125, 44, 0, '', 'a') + tx(437, 95, 'F', { anchor: 'middle', color: 'a', size: 21 }));
            if (p.values !== false) body += tx(240, 32, giv(p, 'F', p.F / 1000, 'kN'), { anchor: 'middle', size: 21 });
            if (p.A_cm2 != null) body += tx(240, 194, giv(p, 'A', p.A_cm2, 'cm²'), { anchor: 'middle', size: 20 });
            body += tx(240, 228, 'force directions at the cut', { anchor: 'middle', color: 'pencil', size: 18 });
            const x = 200, y = 375;
            body += ln(x, y, 382, y, 'pencil', 1.2, true) + tx(390, y + 7, 'axis', { size: 18 });
            body += part(id, 'normal', force(id, x, y, 118 * c, -118 * s, '', 'pencil') + tx(x + 118 * c + 16, y - 118 * s - 8, 'n', { size: 20 }));
            body += part(id, 'angle', angleMark(x, y, 42, 0, p.theta, p.theta === 0 ? '' : 'θ', { color: 'ink', gap: 16, size: 21 })
                + (p.values === false ? '' : tx(240, 500, giv(p, 'θ', p.theta, '°'), { anchor: 'middle', size: 20 })));
            if (p.components !== false && p.F > 0) {
                body += part(id, 'normal-part', force(id, x, y, 84 * c * c, -84 * c * s, '', 'a') + tx(x + 84 * c * c - 25 * s, y - 84 * c * s - 25 * c, 'Fₙ', { color: 'a', size: 20, anchor: 'middle' }));
                if (p.theta > 0) body += part(id, 'tangential-part', force(id, x, y, 84 * s * s, 84 * s * c, 'Fₜ', 'green', { size: 20 }));
            }
            return figure(id, W, H, body, label, key([['bar', 'bar under axial tension'], ['force-left', 'left tensile load'], ['force-right', 'right tensile load'], ['plane', 'inclined section'], ['normal', 'section normal'], ['angle', 'angle to the bar axis'], ['normal-part', 'normal component'], ['tangential-part', 'tangential component']]));
        }

    });

    /* ======================================================================
       rod_end_load: A rod or block fixed at one end, pulled at the other by an oblique force split into axial and shear parts
       brief: experiments/figkit/briefs/rod_end_load.json
       ====================================================================== */
    D.register('rod_end_load', {
        title: "A rod or block fixed at one end, pulled at the other by an oblique force split into axial and shear parts",
        use_when: "Deformation under an oblique force: the part of the force along the rod stretches it (longitudinal strain), the part along the end face shears it (shear strain). Solids 8.2 (longitudinal and shearing stress), concept questions on which kind of strain each part causes.",
        params: {
            theta: {"type": "number", "required": true, "min": 0, "max": 90, "desc": "angle of the force to the rod's axis, degrees"},
            body: {"type": "string", "enum": ["rod", "block"], "desc": "a round rod or a rectangular block (default rod)"},
            F: {"type": "number", "min": 0, "desc": "the force, N (shown when given)"},
            components: {"type": "boolean", "desc": "draw the axial and tangential parts (default true)"},
            deform: {"type": "boolean", "desc": "draw the deformed shape over the dashed original (default false)"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "support, body, force, axial-part, shear-part, original, deformed",
        example: {"theta": 35, "body": "rod"},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 460, H = 460, x = 150, bottom = 370, y0 = 190, a = deg(p.theta), active = p.F !== 0;
            const deform = p.deform === true && active, dx = deform ? 28 * Math.sin(a) : 0, dy = deform ? 20 * Math.cos(a) : 0;
            const top = y0 - dy, tipX = x + dx, block = p.body === 'block';
            const shape = (shift, yy, dash) => block ? quad([[x - 35, bottom], [x + 35, bottom], [x + 35 + shift, yy], [x - 35 + shift, yy]], dash ? 'none' : 'var(--fig-box, #9CCBEA)', dash ? 'pencil' : 'ink', 2, dash)
                : cylinder(x, yy, bottom - yy, 35, { shift, ry: 13, dash });
            let body = part(id, 'support', support(92, bottom + (block ? 0 : 13), 220, bottom + (block ? 0 : 13), 'down'));
            if (deform) body += part(id, 'original', shape(0, y0, true));
            body += part(id, 'body', part(id, deform ? 'deformed' : 'body', shape(dx, top, false)));
            if (active) {
                const fx = 110 * Math.sin(a), fy = 110 * Math.cos(a);
                body += ln(tipX, top, tipX, top - 115, 'pencil', 1.1, true);
                if (p.components !== false) {
                    if (fy > 0.01) body += part(id, 'axial-part', force(id, tipX, top, 0, -fy, '', 'pencil', { dash: true })
                        + tx(tipX - 20, top - fy / 2, 'F∥', { anchor: 'end', color: 'pencil', size: 20 }));
                    if (fx > 0.01) body += part(id, 'shear-part', force(id, tipX, top - fy, fx, 0, '', 'pencil', { dash: true })
                        + tx(tipX + fx / 2, top - fy + (fy < 10 ? 30 : -18), 'F⊥', { anchor: 'middle', color: 'pencil', size: 20 }));
                }
                body += part(id, 'force', force(id, tipX, top, fx, -fy, giv(p, 'F', p.F, 'N'), 'a', { size: 21 })
                    + angleMark(tipX, top, 42, 90 - p.theta, 90, p.theta ? 'θ' : '', { size: 20 }));
            }
            if (deform) {
                if (dy > 0.01) body += part(id, 'deformed', dimension(id, 65, top, 65, y0, '', { color: 'v' }) + tx(48, top + 12, 'ΔL', { anchor: 'end', color: 'v', size: 18 }));
                if (dx > 0.01) body += part(id, 'deformed', dimension(id, x + 35, 75, x + 35 + dx, 75, 'Δx', { off: -45, color: 'v', size: 18 }));
                body += tx(W / 2, 433, 'deformation magnified', { anchor: 'middle', color: 'pencil', size: 17 });
            }
            if (p.values !== false) body += tx(W - 25, 405, giv(p, 'θ', p.theta, '°'), { anchor: 'end', size: 20 });
            if (!active) body += tx(W / 2, 70, giv(p, 'F', p.F, 'N'), { anchor: 'middle', size: 21 });
            return figure(id, W, H, body, label, key([['support', 'fixed end'], ['body', 'rod or block'], ['force', 'oblique end load'], ['axial-part', 'component along the axis'], ['shear-part', 'component along the free face'], ['original', 'original outline'], ['deformed', 'displaced outline and change symbols']]));
        }

    });

    /* ======================================================================
       columns_compare: Two to four columns under the same load: height, thickness and end shape compared (buckling)
       brief: experiments/figkit/briefs/columns_compare.json
       ====================================================================== */
    D.register('columns_compare', {
        title: "Two to four columns under the same load: height, thickness and end shape compared (buckling)",
        use_when: "Columns and pillars (Solids 8.6): a slender column (tall, thin) with rounded ends buckles sideways under a load a short thick column with distributed (flared) ends carries; compare columns by height, thickness and end type.",
        params: {
            columns: {"type": "array", "required": true, "desc": "2–4 columns: {name, h (relative height 0.3–1), w (relative thickness 0.05–0.3), ends: rounded | distributed | flat, buckled (bool)}"},
            W: {"type": "boolean", "desc": "draw the same load arrow W on every column (default true)"}
        },
        parts: "floor, column-<n>, load-<n>, name-<n>",
        example: {"columns": [{"name": "P", "h": 0.4, "w": 0.25, "ends": "distributed"}, {"name": "Q", "h": 0.4, "w": 0.25, "ends": "rounded"}, {"name": "R", "h": 1, "w": 0.08, "ends": "distributed"}, {"name": "S", "h": 1, "w": 0.08, "ends": "rounded"}]},
        validate(p) {
            const e = checkParams(this.params, p), cs = Array.isArray(p.columns) ? p.columns : [];
            if (cs.length < 2 || cs.length > 4) e.push('columns needs 2–4 entries');
            cs.forEach((c, i) => {
                if (!c || !Number.isFinite(c.h) || c.h < 0.3 || c.h > 1 || !Number.isFinite(c.w) || c.w < 0.05 || c.w > 0.3) e.push(`columns[${i}] needs h in 0.3–1 and w in 0.05–0.3`);
                if (!c || !['flat', 'rounded', 'distributed'].includes(c.ends)) e.push(`columns[${i}].ends must be flat, rounded or distributed`);
                if (!c || typeof c.name !== 'string' || !c.name.length || c.name.length > 8) e.push(`columns[${i}] needs a short name, 1–8 characters`);
                if (c && c.buckled != null && typeof c.buckled !== 'boolean') e.push(`columns[${i}].buckled must be boolean`);
            });
            return e;
        },
        render(p, id, label) {
            const W = 500, H = 430, floor = 350, n = p.columns.length;
            let body = part(id, 'floor', support(30, floor, W - 30, floor, 'down'));
            p.columns.forEach((c, i) => {
                const x = 35 + (W - 70) * (i + 0.5) / n, h = 220 * c.h, top = floor - h, half = 60 * c.w;
                const outline = bent => {
                    const side = sign => Array.from({ length: 81 }, (_, j) => {
                        const u = j / 80, yy = top + h * u;
                        let w = half;
                        if (c.ends === 'rounded') { const t = Math.min(1, h * Math.min(u, 1 - u) / half); w *= Math.sqrt(Math.max(0, 1 - (1 - t) ** 2)); }
                        if (c.ends === 'distributed') w += 8 * (Math.exp(-u * 20) + Math.exp(-(1 - u) * 20));
                        return [x + (bent ? 20 * Math.sin(Math.PI * u) : 0) + sign * w, yy];
                    });
                    return [...side(-1), ...side(1).reverse()];
                };
                if (c.buckled) body += part(id, `column-${i + 1}`, quad(outline(false), 'none', 'pencil', 1.2, true));
                body += part(id, `column-${i + 1}`, quad(outline(c.buckled), 'var(--fig-box, #9CCBEA)', 'ink', 2.2));
                if (p.W !== false) body += part(id, `load-${i + 1}`, force(id, x, top - 50, 0, 50, '', 'a') + tx(x + 17, top - 25, 'W', { color: 'a', size: 21 }));
                body += part(id, `name-${i + 1}`, tx(x, 394, c.name, { anchor: 'middle', size: 22 }));
            });
            return figure(id, W, H, body, label, key([['floor', 'common ground'], ...p.columns.flatMap((c, i) => [[`column-${i + 1}`, c.name], [`load-${i + 1}`, 'same compressive load'], [`name-${i + 1}`, 'column name']])]));
        }

    });

    /* ======================================================================
       mountain_pair: Two mountains side by side (two planets or two rocks): height, density, g and the limit at the base
       brief: experiments/figkit/briefs/mountain_pair.json
       ====================================================================== */
    D.register('mountain_pair', {
        title: "Two mountains side by side (two planets or two rocks): height, density, g and the limit at the base",
        use_when: "Comparing the highest possible mountains (Solids 8.6: h_max = σ/(ρg)) on two planets or of two rock types: each mountain with its g, rock density and the critical stress of its base.",
        params: {
            a: {"type": "object", "required": true, "desc": "first mountain: {name, sigma (critical stress, N/m²), rho (kg/m³), g (m/s²)}"},
            b: {"type": "object", "required": true, "desc": "second mountain, the same fields"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "mountain-a, mountain-b, base-a, base-b, h-a, h-b, data-a, data-b",
        example: {"a": {"name": "P", "sigma": 480000000.0, "rho": 3000, "g": 12}, "b": {"name": "Q", "sigma": 300000000.0, "rho": 2500, "g": 8}},
        validate(p) {
            const e = checkParams(this.params, p);
            ['a', 'b'].forEach(k => {
                const q = p[k];
                if (!q || typeof q !== 'object' || Array.isArray(q)) { e.push(`${k} must describe a mountain`); return; }
                ['sigma', 'rho', 'g'].forEach(field => { if (!Number.isFinite(q[field]) || q[field] <= 0) e.push(`${k}.${field} must be positive and finite, in the brief's SI units`); });
                if (typeof q.name !== 'string' || !q.name.length || q.name.length > 10) e.push(`${k}.name needs 1–10 characters`);
            });
            return e;
        },
        render(p, id, label) {
            const W = 500, H = 510;
            let body = ln(250, 65, 250, 456, 'pencil', 1, true);
            ['a', 'b'].forEach((k, i) => {
                const q = p[k], off = i * 250, sub = i ? '_b' : '_a';
                const pts = [[70, 300], [86, 255], [110, 192], [141, 100], [164, 172], [184, 235], [212, 300]].map(([x, y]) => [x + off, y]);
                body += part(id, `mountain-${k}`, tx(off + 141, 43, q.name, { size: 23, anchor: 'middle' })
                    + quad(pts, 'var(--sticky-gray, #D9D2C3)', 'ink', 2.4)
                    + poly([[off + 141, 100], [off + 149, 152], [off + 139, 181]], 'pencil', 1.2));
                body += part(id, `base-${k}`, quad([[off + 77, 281], [off + 203, 281], [off + 212, 300], [off + 70, 300]], 'var(--fig-box, #9CCBEA)', 'ink', 1.3)
                    + support(off + 65, 300, off + 228, 300, 'down')
                    + tx(off + 141, 337, 'base rock', { size: 17, color: 'pencil', anchor: 'middle' }));
                body += part(id, `h-${k}`, dimension(id, off + 56, 100, off + 56, 300, `h${sub}`, { off: 14, size: 21 })
                    + ln(off + 58, 100, off + 130, 100, 'pencil', 1, true));
                body += part(id, `data-${k}`, tx(off + 27, 374, giv(p, `σ${sub}`, q.sigma, 'Pa'), { size: 19 })
                    + tx(off + 27, 407, giv(p, `ρ${sub}`, q.rho, 'kg/m³'), { size: 19 })
                    + tx(off + 27, 440, giv(p, `g${sub}`, q.g, 'm/s²'), { size: 19 }));
            });
            body += tx(W / 2, 489, 'heights schematic', { size: 17, color: 'pencil', anchor: 'middle' });
            return figure(id, W, H, body, label, key(['a', 'b'].flatMap(k => [[`mountain-${k}`, p[k].name], [`base-${k}`, 'base rock'], [`h-${k}`, 'unknown limiting height'], [`data-${k}`, 'given material and gravity data']])));
        }

    });

    /* @@TOOLS@@  (figkit.py new <tool> adds a tool's skeleton above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
