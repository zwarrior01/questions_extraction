/* ==========================================================================
   Physics figure tools added after the book packs (QXFigures pack): tools made in figures-lab.js, checked with
   experiments/figkit and reviewed, then moved here by `figkit.py promote <tool>`. The app loads this file.
   Load after figures.js and figures-phys.js. Every tool draws with the shared kit (QXFigures.draw).

   Tools (each line: name, what it draws, where it came from):
     spin_in_flow: A fixed ball in a uniform incident flow (left or right) with a given spin (clockwise or anticlockwise); no pressure, speed or force cues
     mountain_pair: two mountains compared (planets or rocks), with σ, ρ, g under each and unknown heights drawn equal
     columns_compare: 2–4 columns under the same load: height, thickness, end shapes (rounded, distributed), buckling
     rod_end_load: a rod or block fixed at one end, pulled by an oblique force split into axial and shear parts
     oblique_section: a bar under axial tension cut by an inclined plane: normal n at θ, normal and tangential parts
     rotating_rod: a rod spinning about its centre or an end, seen from above: ω, an element at r with dr, stretch
     wire_load_tests: one wire tested separately under 2–3 loads, side by side, with the measured lengths
     string_drop: a mass falling on an elastic string or onto a spring: release, taut (first contact) and lowest positions with h and x
     torsion_shaft: a shaft fixed at one end and twisted: torque, surface line before and after, twist angle φ, shear angle θ
     rods_between_plates: rods between rigid walls, side by side or end to end, with the walls' compressive forces and ΔT
     pulley_wire: a wire or string over a fixed pulley with a load on each end (lengths, tensions, magnified stretch)
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.draw) throw new Error('figures-phys-ext.js needs figures.js and figures-phys.js loaded first');
    const D = F.draw;
    // the kit's pieces by name, the same in figures-lab.js and figures-phys-ext.js (a tool moves between them unchanged)
    const { figure, key, tx, R, given, giv, fmt, sig, gnum, VALUES, ln, arr, dim, arc, rightMark, poly, shade, quad, box, ball, cylinder, coil, scaled, part, ground, wall, ceiling, support, pulley, ropeOver, bar, load, force, dimension, angleMark, meter, frame, niceTicks, ease, magnify, clamp, G, MODULI, modulusOf, num, deg, cvar, esc, checkParams } = D;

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
            const sc = 220 / Math.max(...lens), r = 34;
            // portions in proportion to L1 and L2; a very short one keeps a visible length (the wheel never shrinks)
            const px = L => Math.max(L * sc, 2 * r + 8);
            const stretched = p.elastic !== false && p.m1 > 0 && p.m2 > 0;
            const ends = lens.map(L => cy + px(L) + (stretched ? Math.max(14, 18 * L / Math.max(...lens)) : 0));
            const H = Math.max(...ends) + 132, subs = ['₁', '₂'];
            let body = part(id, 'support', support(165, 52, 335, 52, 'up'))
                + part(id, 'pulley', pulley(cx, cy, r, { mountY: 52 }));
            const rope = ropeOver(cx, cy, r, ends[0], ends[1], { width: D.clamp(p.d_mm || 1.5, 2.2, 4) });
            body += part(id, 'wire', rope.svg);
            lens.forEach((L, i) => {
                const side = i ? 1 : -1, x = cx + side * r, y = ends[i], orig = cy + px(L);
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
            // materials told apart by neutral fills: blue and amber strokes mean "asked about" and "a second object"
            const FILLS = ['var(--fig-box, #9CCBEA)', 'var(--sticky-gray, #D9D2C3)', 'var(--sticky, #FFF4B8)'];
            const extra = (r, i) => [r.Y != null ? D.given(p, `Y${sub[i]}`, r.Y, 'GPa') : '', r.alpha != null ? D.given(p, `α${sub[i]}`, r.alpha * 1e6, '× 10⁻⁶ K⁻¹') : ''].filter(Boolean);
            let body = part(id, 'heat', tx(W / 2, 32, p.dT != null ? D.given(p, 'ΔT', p.dT, 'K') : 'ΔT', { anchor: 'middle', color: 'a', size: 21 }));
            if (parallel) {
                body += part(id, 'wall-left', support(84, 65, 84, H - 50, 'left'))
                    + part(id, 'wall-right', support(396, 65, 396, H - 50, 'right'));
                rs.forEach((r, i) => {
                    const y = 115 + i * pitch, t = thick(r);
                    body += part(id, `rod-${i + 1}`, bar(84, y, 396, y, t, { fill: FILLS[i] })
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
                    body += part(id, `rod-${i + 1}`, bar(165, y, 165, end, thick(r), { fill: FILLS[i] })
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
            const W = 500, H = 568, cx = 163, bottom = 408;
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
                + (p.values === false ? '' : tx(20, 30, D.given(p, 'L', p.L, 'm'), { size: 20 })));   // symbols only: already on the drawing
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
                + (p.phi != null && p.values !== false ? tx(ex, 34, D.giv(p, 'φ', p.phi, 'rad'), { anchor: 'middle', size: 20 }) : '')
                + tx(ex, ey - R - 14, 'free-end view', { anchor: 'middle', size: 18, color: 'pencil' }));
            body += part(id, 'r', ln(ex, ey, ex - R, ey, 'ink', 1.6)
                + tx(ex - R / 2, ey - 12, 'r', { anchor: 'middle', size: 20 })
                + (p.values === false ? '' : tx(20, 58, D.given(p, 'r', p.r_mm, 'mm'), { size: 20 })));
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
                const q = p[k], off = i * 250, sub = /^[A-Za-z0-9]$/.test(q.name) ? `_${q.name}` : (i ? '_b' : '_a');   // h_P, g_P: the question's symbols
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

    /* ======================================================================
       spin_in_flow: A spinning ball in a uniform incident flow
       brief: experiments/figkit/briefs/spin_in_flow.json
       ====================================================================== */
    D.register('spin_in_flow', {
        title: "A spinning ball in a uniform incident flow",
        use_when: "Mechanical Properties of Fluids: Bernoulli explanation of the Magnus effect. Show the given flow and spin, leaving pressure and transverse force for the student.",
        params: {
            flow: {"type": "string", "required": true, "enum": ["right", "left"], "desc": "incident air direction in the page"},
            spin: {"type": "string", "required": true, "enum": ["cw", "ccw"], "desc": "rotation viewed in the page: clockwise or anticlockwise"}
        },
        parts: "ball, flow, spin",
        example: {"flow": "right", "spin": "cw"},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 400, H = 260, right = p.flow === 'right';
            const cx = right ? 260 : 140, cy = 135, radius = 64;
            let body = part(id, 'ball', ball(cx, cy, radius, 'var(--sticky-gray, #D9D2C3)')
                + tx(cx, 231, 'ball', { size: 20, anchor: 'middle' }));
            const x0 = right ? 42 : 358, x1 = right ? 156 : 244;
            body += part(id, 'flow', [103, 135, 167].map(y => arr(id, x0, y, x1, y, 'ink', 2.7)).join('')
                + tx((x0 + x1) / 2, 66, 'incident air', { size: 19, anchor: 'middle' }));
            // In SVG coordinates positive angle is clockwise. Keep this arrow inside
            // the ball so it cannot be confused with flow deflection or a lift arrow.
            const cw = p.spin === 'cw', pts = [];
            for (let i = 0; i <= 36; i++) {
                const angle = (cw ? -140 + 280 * i / 36 : 140 - 280 * i / 36) * Math.PI / 180;
                pts.push([cx + 35 * Math.cos(angle), cy + 35 * Math.sin(angle)]);
            }
            const end = pts[pts.length - 1], before = pts[pts.length - 4];
            body += part(id, 'spin', poly(pts.slice(0, -3), 'ink', 2.7)
                + arr(id, before[0], before[1], end[0], end[1], 'ink', 2.7)
                + tx(cx, 43, cw ? 'clockwise spin' : 'anticlockwise spin', { size: 19, anchor: 'middle' }));
            return figure(id, W, H, body, label, key([['ball', 'ball'], ['flow', 'incident air'], ['spin', 'given rotation']]));
        }
    });

    /* @@TOOLS@@  (promoted tools are added above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
