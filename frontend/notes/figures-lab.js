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
    const { figure, key, tx, ln, arr, box, part, support, pulley, ropeOver, bar, load, force, dimension, angleMark, coil, checkParams } = D;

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
       pulley_wire: A wire or string over a fixed pulley with a load hanging from each end
       brief: experiments/figkit/briefs/pulley_wire.json
       ====================================================================== */
    D.register('pulley_wire', {
        title: "A wire or string over a fixed pulley with a load hanging from each end",
        use_when: "A wire (elastic, e.g. steel) or a light string passing over a fixed smooth pulley with a load on each side: the tension is the same on both sides; each vertical portion stretches by TL/(AY). Elasticity (Solids 8.5.1), Atwood-type set-ups; the part over the pulley is not counted.",
        params: {
            L1: {"type": "number", "required": true, "min": 0.01, "desc": "length of the left vertical portion, m"},
            L2: {"type": "number", "required": true, "min": 0.01, "desc": "length of the right vertical portion, m"},
            m1: {"type": "number", "required": true, "min": 0, "desc": "mass on the left end, kg"},
            m2: {"type": "number", "required": true, "min": 0, "desc": "mass on the right end, kg"},
            d_mm: {"type": "number", "min": 0.01, "desc": "wire diameter, mm (shown when given)"},
            material: {"type": "string", "desc": "wire material, e.g. steel (a name from the moduli table)"},
            elastic: {"type": "boolean", "desc": "true (default): a wire that stretches, original end marks shown; false: a light inextensible string"},
            tension: {"type": "boolean", "desc": "draw the tension arrows T on both sides (default true)"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "support, pulley, wire, portion-1, portion-2, mass-1, mass-2, tension-1, tension-2, original",
        example: {"L1": 0.8, "L2": 1.2, "m1": 6, "m2": 6, "d_mm": 1.5, "material": "steel"},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 500, cy = 130, cx = 250, lens = [p.L1, p.L2];
            // A common length scale preserves the ratio. A smaller pulley lets
            // a very short portion terminate clear of the wheel.
            const sc = 220 / Math.max(...lens), r = D.clamp(Math.min(...lens) * sc / 2, 10, 42);
            const stretched = p.elastic !== false && p.m1 > 0 && p.m2 > 0;
            const ends = lens.map(L => cy + L * sc + (stretched ? Math.max(14, 18 * L / Math.max(...lens)) : 0));
            const H = Math.max(...ends) + 132, subs = ['₁', '₂'];
            let body = part(id, 'support', support(165, 52, 335, 52, 'up'))
                + part(id, 'pulley', pulley(cx, cy, r, { mountY: 52 }));
            const rope = ropeOver(cx, cy, r, ends[0], ends[1], { width: D.clamp(p.d_mm || 1.5, 2.2, 4) });
            body += part(id, 'wire', rope.svg);
            lens.forEach((L, i) => {
                const side = i ? 1 : -1, x = cx + side * r, y = ends[i], orig = cy + L * sc;
                const xd = x + side * 80;
                body += part(id, `portion-${i + 1}`, dimension(id, xd, i ? orig : cy, xd, i ? cy : orig,
                    D.given(p, `L${subs[i]}`, L, 'm'), { off: 14, size: 19 })
                    + ln(x + side * 8, cy, xd, cy, 'pencil', 1, true)
                    + ln(x + side * 8, orig, xd, orig, 'pencil', 1, true));
                body += part(id, `mass-${i + 1}`, ln(x, y, x, y + 16, 'ink', 2.2)
                    + load(x, y + 16, '')
                    + tx(r < 30 ? x + side * 28 : x, y + 74, D.given(p, `m${subs[i]}`, i ? p.m2 : p.m1, 'kg'), { anchor: r < 30 ? (i ? 'start' : 'end') : 'middle', size: 20 }));
                if (stretched) body += part(id, 'original', ln(x, orig, x + side * 20, orig, 'pencil', 1.4, true)
                    + dimension(id, x + side * 50, orig, x + side * 50, y, '', { color: 'v' })
                    + tx(x + side * 50, y + 18, `ΔL${subs[i]}`, { anchor: i ? 'start' : 'end', color: 'v', size: 18 }));
                if (p.tension !== false && p.m1 > 0 && p.m2 > 0) body += part(id, `tension-${i + 1}`,
                    force(id, x + side * 28, y + 30, 0, -48, 'T', 'green', { size: 19 }));
            });
            const info = [p.material ? D.esc(p.material) : '', p.d_mm != null ? D.given(p, 'd', p.d_mm, 'mm') : ''].filter(Boolean).join(' · ');
            body += tx(W / 2, 26, info, { size: 19, anchor: 'middle' });
            if (p.elastic !== false) body += tx(W / 2, H - 30, 'dashed: ends before stretching', { anchor: 'middle', color: 'pencil', size: 17 })
                + tx(W / 2, H - 8, 'extensions magnified separately', { anchor: 'middle', color: 'pencil', size: 17 });
            return figure(id, W, H, body, label, key([['support', 'fixed support'], ['pulley', 'smooth pulley'], ['wire', 'continuous wire or string'],
                ['portion-1', 'left original length'], ['portion-2', 'right original length'], ['mass-1', 'left load'], ['mass-2', 'right load'],
                ['tension-1', 'left tension'], ['tension-2', 'right tension'], ['original', 'ends before extension']]));
        }
    });

    /* ======================================================================
       rods_between_plates: Rods held between rigid walls or plates, side by side or end to end (thermal stress, composite bars)
       brief: experiments/figkit/briefs/rods_between_plates.json
       ====================================================================== */
    D.register('rods_between_plates', {
        title: "Rods held between rigid walls or plates, side by side or end to end (thermal stress, composite bars)",
        use_when: "Composite rods between rigid supports: rods in parallel between two plates share the load (same strain); rods end to end between two walls carry the same force (strains add up). Heating with expansion prevented gives thermal stress YαΔT. Solids C2 (thermal stress), composite bars.",
        params: {
            arrangement: {"type": "string", "required": true, "enum": ["parallel", "series"], "desc": "side by side between two plates, or end to end between two walls"},
            rods: {"type": "array", "required": true, "desc": "1–3 rods: {name, material or Y (GPa), A_cm2 (area, cm²), L (m, length, series only), alpha (per K, optional)}"},
            dT: {"type": "number", "desc": "temperature rise, K (shown when given)"},
            forces: {"type": "boolean", "desc": "draw the walls' compressive forces (default true)"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "wall-left, wall-right, rod-<n>, force-<n>, heat",
        example: {"arrangement": "parallel", "rods": [{"name": "steel", "material": "steel", "A_cm2": 2}, {"name": "aluminium", "material": "aluminium", "A_cm2": 3}], "dT": 50},
        validate(p) {
            const e = checkParams(this.params, p), rs = Array.isArray(p.rods) ? p.rods : [];
            if (rs.length < 1 || rs.length > 3) e.push('rods needs 1–3 entries');
            rs.forEach((r, i) => {
                if (!r || typeof r !== 'object') { e.push(`rods[${i}] must be an object`); return; }
                if (!Number.isFinite(r.A_cm2) || r.A_cm2 <= 0) e.push(`rods[${i}] needs positive A_cm2, in cm²`);
                if (p.arrangement === 'series' && (!Number.isFinite(r.L) || r.L <= 0)) e.push(`rods[${i}] needs positive L, in m, for series`);
                if (r.Y != null && (!Number.isFinite(r.Y) || r.Y <= 0)) e.push(`rods[${i}].Y must be positive, in GPa`);
                if (r.alpha != null && (!Number.isFinite(r.alpha) || r.alpha < 0)) e.push(`rods[${i}].alpha must be nonnegative, in K⁻¹`);
                if (!r.material && !r.Y) e.push(`rods[${i}] needs material or Y (GPa)`);
                if (String(r.name || r.material || '').length > 18) e.push(`rods[${i}] needs a short name (at most 18 characters)`);
            });
            if (p.arrangement === 'parallel' && rs.some(r => r && r.L != null) && rs.some(r => !r || r.L !== rs[0].L)) e.push('parallel rods span the same plates: give equal L values or omit L');
            return e;
        },
        render(p, id, label) {
            const W = 480, rs = p.rods, n = rs.length, sub = ['₁', '₂', '₃'];
            const parallel = p.arrangement === 'parallel', rich = rs.some(r => r.Y != null && r.alpha != null);
            const pitch = parallel ? (rich ? 166 : 138) : (rich ? 140 : 112);
            const H = parallel ? 120 + n * pitch : Math.max(400, 110 + n * pitch);
            const maxA = Math.max(...rs.map(r => r.A_cm2));
            const thick = r => 30 * Math.sqrt(r.A_cm2 / maxA);
            const rodName = (r, i) => D.esc(r.name || r.material || `rod ${sub[i]}`);
            const extra = (r, i) => [r.Y != null ? D.given(p, `Y${sub[i]}`, r.Y, 'GPa') : '', r.alpha != null ? D.given(p, `α${sub[i]}`, r.alpha * 1e6, '× 10⁻⁶ K⁻¹') : ''].filter(Boolean);
            let body = part(id, 'heat', tx(W / 2, 32, p.dT != null ? D.given(p, 'ΔT', p.dT, 'K') : 'ΔT', { anchor: 'middle', color: 'a', size: 21 }));
            if (parallel) {
                body += part(id, 'wall-left', support(84, 65, 84, H - 50, 'left'))
                    + part(id, 'wall-right', support(396, 65, 396, H - 50, 'right'));
                rs.forEach((r, i) => {
                    const y = 115 + i * pitch, t = thick(r);
                    body += part(id, `rod-${i + 1}`, bar(84, y, 396, y, t, { fill: D.cvar(i === 1 ? 'amber' : 'v') })
                        + tx(240, y - 35, rodName(r, i), { size: 21, anchor: 'middle' })
                        + tx(240, y + 43, D.given(p, `A${sub[i]}`, r.A_cm2, 'cm²'), { size: 20, anchor: 'middle' })
                        + extra(r, i).map((text, j) => tx(240, y + 69 + j * 26, text, { size: 18, anchor: 'middle' })).join(''));
                    if (p.forces !== false && p.dT !== 0) body += part(id, `force-${i + 1}`,
                        force(id, 84, y, 54, 0, '', 'a') + force(id, 396, y, -54, 0, '', 'a')
                        + tx(114, y - 21, `F${sub[i]}`, { anchor: 'middle', color: 'a', size: 19 })
                        + tx(366, y - 21, `F${sub[i]}`, { anchor: 'middle', color: 'a', size: 19 }));
                });
            } else {
                const top = 85, bottom = H - 52, total = rs.reduce((a, r) => a + r.L, 0);
                body += part(id, 'wall-left', support(110, top, 220, top, 'up'))
                    + part(id, 'wall-right', support(110, bottom, 220, bottom, 'down'));
                let y = top;
                rs.forEach((r, i) => {
                    const end = y + (bottom - top) * r.L / total, mid = (y + end) / 2, ly = 110 + i * pitch;
                    body += part(id, `rod-${i + 1}`, bar(165, y, 165, end, thick(r), { fill: D.cvar(i === 1 ? 'amber' : 'v') })
                        + D.poly([[165 + thick(r) / 2 + 4, mid], [214, mid], [236, ly + 12]], 'pencil', 1.1)
                        + tx(250, ly, rodName(r, i), { size: 21 })
                        + tx(250, ly + 26, D.given(p, `A${sub[i]}`, r.A_cm2, 'cm²'), { size: 20 })
                        + tx(250, ly + 52, D.given(p, `L${sub[i]}`, r.L, 'm'), { size: 20 })
                        + extra(r, i).map((text, j) => tx(250, ly + 78 + j * 24, text, { size: 17 })).join('')
                        + dimension(id, 90, y, 90, end, `L${sub[i]}`, { off: 14, size: 19 }));
                    y = end;
                });
                if (p.forces !== false && p.dT !== 0) body += part(id, 'force-1', force(id, 165, top, 0, 46, '', 'a')
                    + tx(127, top + 34, 'F', { anchor: 'end', color: 'a', size: 20 }))
                    + part(id, `force-${n}`, force(id, 165, bottom, 0, -46, '', 'a')
                    + tx(127, bottom - 24, 'F', { anchor: 'end', color: 'a', size: 20 }));
            }
            body += tx(W / 2, H - 12, 'rigid supports · expansion prevented', { size: 17, color: 'pencil', anchor: 'middle' });
            return figure(id, W, H, body, label, key([['wall-left', parallel ? 'left fixed plate' : 'upper fixed wall'], ['wall-right', parallel ? 'right fixed plate' : 'lower fixed wall'],
                ...rs.map((r, i) => [`rod-${i + 1}`, r.name || r.material || 'rod']), ...rs.map((r, i) => [`force-${i + 1}`, 'compressive support reaction']), ['heat', 'temperature rise']]));
        }
    });

    /* ======================================================================
       torsion_shaft: A solid circular shaft fixed at one end and twisted at the other: twist angle and shear angle
       brief: experiments/figkit/briefs/torsion_shaft.json
       ====================================================================== */
    D.register('torsion_shaft', {
        title: "A solid circular shaft fixed at one end and twisted at the other: twist angle and shear angle",
        use_when: "Torsion of a shaft (shear modulus): a torque at the free end twists it through φ; a line drawn along the surface becomes a helix at shear angle θ = rφ/L; energy stored ½τφ. Solids 8.5.2 (shear modulus), JEE-level torsion.",
        params: {
            r_mm: {"type": "number", "required": true, "min": 0.01, "desc": "radius of the shaft, mm"},
            L: {"type": "number", "required": true, "min": 0.01, "desc": "length of the shaft, m"},
            phi: {"type": "number", "min": 0, "max": 1.5, "desc": "twist angle of the free end, rad (shown when given)"},
            G_Pa: {"type": "number", "min": 0, "desc": "shear modulus, Pa (shown when given)"},
            values: {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
        },
        parts: "support, shaft, torque, line-before, line-after, shear-angle, twist-angle, r, L",
        example: {"r_mm": 2, "L": 0.5, "phi": 0.1, "G_Pa": 80000000000.0},
        validate(p) {
            const e = checkParams(this.params, p);
            ['r_mm', 'L', 'phi', 'G_Pa'].forEach(k => {
                if (p[k] != null && !Number.isFinite(p[k])) e.push(`${k} must be a finite number`);
            });
            if (p.G_Pa != null && p.G_Pa <= 0) e.push('G_Pa must be positive for a solid elastic shaft');
            return e;
        },
        render(p, id, label) {
            const W = 500, H = 550, cx = 163, bottom = 408;
            // Axial and radial scales are separate, as in an engineering sketch.
            // Both dimensions still respond to their inputs; the enlargement is labelled.
            const h = D.clamp(220 * Math.sqrt(p.L / 0.5), 110, 280);
            const rx = D.clamp(36 * Math.sqrt(p.r_mm / 2), 18, 60), ry = rx * 0.36, top = bottom - h;
            const phi = p.phi == null ? 0.25 : p.phi, twist = phi === 0 ? 0 : phi + 0.4 * (1 - phi / 1.5);
            const pts = Array.from({ length: 41 }, (_, i) => {
                const u = i / 40, a = twist * u;
                return [cx + rx * Math.sin(a), bottom - h * u + ry * Math.cos(a)];
            });
            const curved = (points, color, width, arrow) => `<path d="M${points.map(q => q.map(v => D.num(v, 2)).join(',')).join(' L')}" style="fill:none;stroke:${D.cvar(color)}" stroke-width="${width}" stroke-linecap="round"${arrow ? ` marker-end="url(#${id}-${color})"` : ''}/>`;
            let body = part(id, 'shaft', D.cylinder(cx, top, h, rx, { ry }))
                + part(id, 'support', support(cx - rx - 22, bottom + ry, cx + rx + 22, bottom + ry, 'down')
                    + tx(cx, bottom + ry + 38, 'fixed end', { anchor: 'middle', size: 19 }));
            body += part(id, 'L', dimension(id, 60, top, 60, bottom, 'L', { size: 21 })
                + tx(20, 30, D.given(p, 'L', p.L, 'm'), { size: 20 }));
            body += part(id, 'line-before', ln(cx, bottom + ry, cx, top + ry, 'pencil', 1.5, true));
            body += part(id, 'line-after', D.poly(pts, 'v', 2.8));
            // The actual free face carries both radii and their projected arc.
            const wedge = Array.from({ length: 21 }, (_, i) => {
                const a = twist * i / 20;
                return [cx + rx * 0.65 * Math.sin(a), top + ry * 0.65 * Math.cos(a)];
            });
            body += part(id, 'twist-angle', ln(cx, top, cx, top + ry, 'pencil', 1.3, true)
                + ln(cx, top, pts[40][0], pts[40][1], 'v', 1.8) + D.poly(wedge, 'v', 1.6));
            if (phi !== 0) {
                const torque = Array.from({ length: 45 }, (_, i) => {
                    const a = -2.5 + 3.5 * i / 44;
                    return [cx + (rx + 18) * Math.sin(a), top + (ry + 15) * Math.cos(a)];
                });
                body += part(id, 'torque', curved(torque, 'a', 2.8, true)
                    + tx(cx + rx + 32, top - 18, 'τ', { color: 'a', size: 22 }));
            }
            // Circular end view: the same rotation as on the projected face.
            const ex = 378, ey = 154, R = 52, end = [ex + R * Math.sin(twist), ey + R * Math.cos(twist)];
            const faceArc = Array.from({ length: 25 }, (_, i) => {
                const a = twist * i / 24;
                return [ex + 32 * Math.sin(a), ey + 32 * Math.cos(a)];
            });
            body += part(id, 'twist-angle', D.ball(ex, ey, R, 'var(--paper)')
                + ln(ex, ey, ex, ey + R, 'pencil', 1.5, true)
                + ln(ex, ey, ...end, 'v', 2.4) + D.poly(faceArc, 'v', 1.8)
                + (phi === 0 ? '' : ln(ex + 34 * Math.sin(twist / 2), ey + 34 * Math.cos(twist / 2), ex + 68 * Math.sin(twist / 2), ey + 68 * Math.cos(twist / 2), 'pencil', 1.1)
                    + tx(ex + 82 * Math.sin(twist / 2), ey + 82 * Math.cos(twist / 2) + 6, 'φ', { size: 22, color: 'v', anchor: 'middle' }))
                + tx(ex, 34, p.phi != null ? D.giv(p, 'φ', p.phi, 'rad') : 'φ', { anchor: 'middle', size: 20 })
                + tx(ex, 262, 'free-end view', { anchor: 'middle', size: 18, color: 'pencil' }));
            body += part(id, 'r', ln(ex, ey, ex - R, ey, 'ink', 1.6)
                + tx(ex - R / 2, ey - 12, 'r', { anchor: 'middle', size: 20 })
                + tx(20, 58, D.given(p, 'r', p.r_mm, 'mm'), { size: 20 }));
            // Developed surface detail: the shear angle is between the old axial
            // generatrix and the tangent to the displaced material line.
            const bx = 334, by = 454, dh = 136;
            const strain = p.r_mm * 0.001 * phi / p.L;
            const dx = phi === 0 ? 0 : D.magnify(strain, 28, 66), theta = Math.atan2(dx, dh) * 180 / Math.PI;
            body += part(id, 'line-before', ln(bx, by, bx, by - dh, 'pencil', 1.5, true));
            body += part(id, 'line-after', ln(bx, by, bx + dx, by - dh, 'v', 2.8));
            body += part(id, 'shear-angle', angleMark(bx, by, 39, 90 - theta, 90, '', { color: 'v' })
                + tx(bx + 34, by - 25, 'θ', { color: 'v', size: 22 })
                + tx(378, 295, 'surface detail', { anchor: 'middle', size: 18, color: 'pencil' }));
            if (p.G_Pa != null) body += tx(W / 2, 492, D.giv(p, 'G', p.G_Pa / 1e9, 'GPa'), { anchor: 'middle', size: 20 });
            body += tx(W / 2, 523, 'dashed: before · blue: after', { anchor: 'middle', color: 'pencil', size: 17 })
                + tx(W / 2, 546, 'radius and angles magnified', { anchor: 'middle', color: 'pencil', size: 17 });
            return figure(id, W, H, body, label, key([['support', 'fixed end'], ['shaft', 'solid circular shaft'], ['torque', 'applied torque'],
                ['line-before', 'original surface line'], ['line-after', 'twisted surface line'], ['shear-angle', 'shear angle θ'], ['twist-angle', 'end rotation φ'], ['r', 'radius'], ['L', 'axial length']]));
        }
    });

    /* @@TOOLS@@  (figkit.py new <tool> adds a tool's skeleton above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
