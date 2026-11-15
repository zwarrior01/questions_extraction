/* ==========================================================================
   Physics figure tools (QXFigures pack). Load after figures.js.

   Each tool draws a textbook situation from values, so the same drawing serves
   the notes (with sliders: controls + readout, see figures.js "Live figures")
   and questions (fixed values, no sliders, no worked-out numbers on the figure).
   A figure shows the given values and symbols only; anything a student would
   be asked to find stays in the readout, which questions never show.

     Class 11, Work, Energy and Power:
       dot_product (Fig 5.1), work_force (5.2), force_area (5.3),
       fx_graph (5.4), free_fall_energy (5.5), vertical_circle (5.6),
       spring_block (5.7 a–c, 5.9), spring_work_graph (5.7 d),
       spring_energy (5.8), collision_2d (5.10), potential_curve (5.11, 5.12),
       carry_vs_pull (5.13), ball_rows (5.14), pendulum (5.15),
       collision_1d, energy_bars, incline_energy, lift_power

     Class 11, Motion in a Straight Line:
       xt_tangent (Fig 2.1), motion_plot (2.2, 2.3, 2.7, 2.9–2.15),
       vt_area (2.4, 2.5), vertical_throw (2.6), ruler_drop (2.8)

     Class 11, Units and Measurement:
       angle_measure (Fig 1.1); beyond the book: vernier_caliper, screw_gauge, parallax_reading,
       wound_thread, target_shots

     Class 11, Motion in a Plane:
       vector_diagram (Figs 3.1–3.12, 3.19, 3.20), path_limit (3.12 b–3.15), projectile (3.16, 3.17),
       circular_motion (3.18); beyond the book: vector_add

     Class 11, Laws of Motion:
       galileo_planes (Fig 4.1), free_body (4.2, 4.8 b c, 4.10–4.12, 4.15; any free-body diagram — adds forces with
       vector_diagram's sum), impulse_catch (4.3), circular_motion string (4.4), train_drop (4.5), wall_bounce (4.6),
       vector_diagram (4.7), rope_pull (4.8 a), contact_forces (4.9), pulley_blocks (4.12 a), friction_reducers (4.13),
       banked_road (4.14); beyond the book: friction_ramp, incline_tilt, lift_scale, recoil

     Class 11, Systems of Particles and Rotational Motion:
       rigid_motion (Figs 6.1, 6.2, 6.6), rotating_objects (6.3, 6.5, 6.17 a), axis_rotation (6.4, 6.16, 6.17 b, 6.29),
       centre_of_mass (6.7–6.11), projectile explode (6.12), split_cm (6.13), binary_stars (6.14),
       cross_product (6.15, 6.18), line_angular_momentum (6.19), rod_forces (6.20, 6.21, 6.23, 6.26, 6.27, 6.33; any rod,
       lever, ladder or bar with forces — net force by free_body's sum, unknown forces solved), vector_diagram (6.22, 6.30),
       centre_of_gravity (6.24, 6.25), moment_of_inertia (6.28, Table 6.1), table (Table 6.2), flywheel (6.31), spin_change (6.32);
       shared: cmOf (one centre-of-mass function), MOI (Table 6.1), cross3/torqueZ; vt_area rotation (ω–t, Example 6.11)

     Class 11, Mechanical Properties of Solids:
       elastic_plastic (Section 8.1), stress_body (Figs 8.1 a–d; Examples 8.1, 8.5, Poisson's ratio, atoms inside),
       stress_strain (8.2, 8.3, 8.9, 8.10; u = ½σε; a tensile test with its wire), human_pyramid (8.4, Example 8.3),
       shear_slab (8.5, Example 8.4), beam_bending (8.6), beam_section (8.7), pillar (8.8), hanging_wires (8.11,
       Example 8.2, the crane rope of Eq. 8.15), mountain (Section 8.6); shared: MODULI (Tables 8.1–8.3), loadAt, chips

     Class 11, Gravitation:
       kepler_orbit (Figs 7.1 a, 7.2), ellipse_draw (7.1 b), position_vectors_3d (7.3),
       point_masses (7.4, 7.5, 7.9), cavendish (7.6), earth_g (7.7, 7.8), two_spheres (7.10),
       hemisphere_shell (7.11)

     Class 11 Chemistry, Structure of Atom (physics of the chapter; atoms and orbitals are in figures-chem.js):
       discharge_tube (Figs 2.1 a, b), thomson_em (2.2), millikan (2.3), rutherford (2.5), em_wave (2.6),
       em_spectrum (2.7), blackbody (2.8, 2.8 a), photoelectric (2.9); shared apparatus parts (APP)
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F) throw new Error('figures-phys.js needs figures.js loaded first');
    const { esc, num, deg, cvar, richText, checkParams, compileFn, defs, MK } = F.kit;
    const G = 9.8;
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

    /* ---- numbers for readouts: about 3 significant figures, a real minus sign ---- */
    const SUP = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
    function fmt(v, unit) {
        if (v == null || !isFinite(v)) return '—';
        const a = Math.abs(v);
        let s;
        if (a < 5e-4) s = '0';
        else if (a >= 1e5 || a < 1e-2) {
            const e = Math.floor(Math.log10(a));
            s = `${num(v / 10 ** e, 2)} × 10${String(e).split('').map(c => SUP[c]).join('')}`;
        } else s = a >= 100 ? num(v, 0) : a >= 10 ? num(v, 1) : num(v, 2);
        return s.replace(/^-/, '−') + (unit ? ` ${unit}` : '');
    }
    // a given value on the figure ("F = 50 N"), or just the symbol when values are hidden
    const given = (p, sym, v, unit) => (p.values === false ? sym : `${sym} = ${fmt(v, unit)}`);

    /* ---- drawing helpers ---- */
    function figure(id, W, H, body, label, key) {
        const dim = (n, c) => `<marker id="${id}-dim-${n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" style="fill:var(${c})"/></marker>`;
        return `<svg data-fig="${esc(id)}" class="fig-phys" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}" font-family="Caveat, Kalam, cursive">${defs(id)}`
            + `<defs><filter id="${id}-rough" filterUnits="userSpaceOnUse" x="-30" y="-30" width="${W + 60}" height="${H + 60}"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="1" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="1.8"/></filter>`
            + `${dim('ink', '--ink')}${dim('pencil', '--pencil')}${dim('amber', '--amber')}${dim('v', '--fig-v')}${dim('a', '--fig-a')}${dim('green', '--green')}</defs>`
            + (key && key.length ? `<metadata data-answer-key="${esc(JSON.stringify(key))}"></metadata>` : '') + body + '</svg>';
    }
    const R = id => ` filter="url(#${id}-rough)"`;
    const tx = (x, y, s, o = {}) => `<text x="${num(x, 1)}" y="${num(y, 1)}" font-size="${o.size || 20}"${o.anchor ? ` text-anchor="${o.anchor}"` : ''}${o.rotate != null ? ` transform="rotate(${num(o.rotate, 1)} ${num(x, 1)} ${num(y, 1)})"` : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${o.color ? cvar(o.color) : 'var(--ink)'}">${richText(String(s))}</text>`;
    const ln = (x1, y1, x2, y2, c = 'ink', w = 2, dash) => `<line x1="${num(x1, 1)}" y1="${num(y1, 1)}" x2="${num(x2, 1)}" y2="${num(y2, 1)}" style="stroke:${cvar(c)}" stroke-width="${w}"${dash ? ` stroke-dasharray="${dash === true ? '6 5' : dash}"` : ''} stroke-linecap="round"/>`;
    const arr = (id, x1, y1, x2, y2, c = 'ink', w = 2.6, dash) => Math.hypot(x2 - x1, y2 - y1) < 3 ? '' :
        `<line x1="${num(x1, 1)}" y1="${num(y1, 1)}" x2="${num(x2, 1)}" y2="${num(y2, 1)}" style="stroke:${cvar(c)}" stroke-width="${w}"${dash ? ' stroke-dasharray="7 5"' : ''} stroke-linecap="round"${Math.hypot(x2 - x1, y2 - y1) > 9 ? ` marker-end="url(#${id}-${MK[c] || 'ink'})"` : ''}/>`;
    // a dimension line with heads at both ends
    const dim = (id, x1, y1, x2, y2, c = 'ink', w = 1.5) => Math.hypot(x2 - x1, y2 - y1) < 6 ? '' :
        `<line x1="${num(x1, 1)}" y1="${num(y1, 1)}" x2="${num(x2, 1)}" y2="${num(y2, 1)}" style="stroke:${cvar(c)}" stroke-width="${w}" marker-start="url(#${id}-dim-${MK[c] || 'ink'})" marker-end="url(#${id}-dim-${MK[c] || 'ink'})"/>`;
    // arc for angles given anticlockwise from +x (y up), in degrees
    function arc(cx, cy, r, a0, a1, c = 'ink', w = 1.6) {
        if (Math.abs(a1 - a0) < 0.5) return '';
        const p = a => [cx + r * Math.cos(deg(a)), cy - r * Math.sin(deg(a))];
        const [x0, y0] = p(a0), [x1, y1] = p(a1);
        return `<path d="M${num(x0, 1)},${num(y0, 1)} A${r},${r} 0 ${Math.abs(a1 - a0) > 180 ? 1 : 0} ${a1 > a0 ? 0 : 1} ${num(x1, 1)},${num(y1, 1)}" style="fill:none;stroke:${cvar(c)}" stroke-width="${w}"/>`;
    }
    // small square marking a right angle at (x, y) between unit directions u and v (screen coordinates)
    const rightMark = (x, y, u, v, s = 9, c = 'pencil') => `<path d="M${num(x + u[0] * s, 1)},${num(y + u[1] * s, 1)} L${num(x + (u[0] + v[0]) * s, 1)},${num(y + (u[1] + v[1]) * s, 1)} L${num(x + v[0] * s, 1)},${num(y + v[1] * s, 1)}" style="fill:none;stroke:${cvar(c)}" stroke-width="1.3"/>`;
    function ground(x1, x2, y, c = 'ink') {
        let h = '';
        for (let x = x1 + 10; x <= x2; x += 14) h += `<line x1="${num(x, 1)}" y1="${num(y, 1)}" x2="${num(x - 9, 1)}" y2="${num(y + 9, 1)}"/>`;
        return `<line x1="${x1}" y1="${y}" x2="${x2}" y2="${y}" style="stroke:${cvar(c)}" stroke-width="2.2"/><g style="stroke:${cvar(c)}" stroke-width="1.2">${h}</g>`;
    }
    function wall(x, y1, y2, c = 'ink') {
        let h = '';
        for (let y = y1 + 4; y <= y2; y += 14) h += `<line x1="${x}" y1="${num(y, 1)}" x2="${x - 9}" y2="${num(y + 9, 1)}"/>`;
        return `<line x1="${x}" y1="${y1}" x2="${x}" y2="${y2}" style="stroke:${cvar(c)}" stroke-width="2.4"/><g style="stroke:${cvar(c)}" stroke-width="1.2">${h}</g>`;
    }
    function ceiling(x1, x2, y, c = 'ink') {
        let h = '';
        for (let x = x1 + 4; x <= x2; x += 14) h += `<line x1="${num(x, 1)}" y1="${y}" x2="${num(x + 9, 1)}" y2="${y - 9}"/>`;
        return `<line x1="${x1}" y1="${y}" x2="${x2}" y2="${y}" style="stroke:${cvar(c)}" stroke-width="2.4"/><g style="stroke:${cvar(c)}" stroke-width="1.2">${h}</g>`;
    }
    // a drawn coil spring from x1 to x2 at height y: loops crowd together when it is compressed
    function coil(x1, x2, y, n = 9, r = 10, c = 'ink') {
        const lead = 10, a = x1 + lead, b = x2 - lead, L = b - a, N = n * 28, pts = [[x1, y], [a, y]];
        for (let k = 0; k <= N; k++) {
            const t = k / N, th = 2 * Math.PI * n * t;
            pts.push([a + L * t + 0.8 * r * Math.cos(th) - 0.8 * r, y - r * Math.sin(th)]);
        }
        pts.push([b, y], [x2, y]);
        return `<path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')}" style="fill:none;stroke:${cvar(c)}" stroke-width="1.9" stroke-linejoin="round"/>`;
    }
    const ball = (x, y, r, fill = 'var(--fig-v)', c = 'ink') => `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${num(r, 1)}" style="fill:${fill};stroke:${cvar(c)}" stroke-width="1.6"/>`;
    const box = (x, y, w, h, fill = 'var(--fig-box, #9CCBEA)', dash) => `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(w, 1)}" height="${num(h, 1)}" rx="2" style="fill:${dash ? 'none' : fill};stroke:${dash ? 'var(--pencil)' : 'var(--ink)'}" stroke-width="${dash ? 1.6 : 2}"${dash ? ' stroke-dasharray="6 4"' : ''}/>`;
    const part = (id, name, body, extra = '') => `<g data-figpart="${id}:${name}"${extra}>${body}</g>`;
    const shade = (pts, fill, opacity = 1) => `<path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:${fill};stroke:none" opacity="${opacity}"/>`;
    const poly = (pts, c = 'ink', w = 2.4, dash) => `<path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')}" style="fill:none;stroke:${cvar(c)}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"${dash ? ' stroke-dasharray="6 5"' : ''}/>`;

    // a plot frame: maps values to the box [L, R] × [T, B]; axes cross at 0 when 0 is in range
    function frame(o) {
        const { L, R: Rr, T, B } = o;
        const X = x => L + (x - o.x0) / ((o.x1 - o.x0) || 1) * (Rr - L);
        const Y = y => B - (y - o.y0) / ((o.y1 - o.y0) || 1) * (B - T);
        const ax = o.y0 <= 0 && o.y1 >= 0 ? Y(0) : B, ay = o.x0 <= 0 && o.x1 >= 0 ? X(0) : L;
        let body = `<g style="stroke:var(--ink)" stroke-width="2"><line x1="${num(ay, 1)}" y1="${B + 6}" x2="${num(ay, 1)}" y2="${T - 14}" marker-end="url(#${o.id}-ink)"/>
            <line x1="${L - 6}" y1="${num(ax, 1)}" x2="${Rr + 18}" y2="${num(ax, 1)}" marker-end="url(#${o.id}-ink)"/></g>`;
        body += tx(Rr + 18, ax + 26, o.xLabel || 'x', { anchor: 'end', size: 21 }) + tx(ay - 10, T - 2, o.yLabel || 'y', { anchor: 'end', size: 21 });
        // numbers are grey; a symbol ({at, label}) is ink and a little larger; {above: true} puts a time label above the axis
        const look = t => (typeof t === 'object' && !/^[−\d.\s-]+$/.test(String(t.label)) ? { size: 20 } : { size: 18, color: 'pencil' });
        (o.xTicks || []).forEach(t => {
            const v = typeof t === 'object' ? t.at : t, s = typeof t === 'object' ? t.label : fmt(t), up = typeof t === 'object' && t.above;
            body += ln(X(v), ax, X(v), ax + 6, 'ink', 1.4) + tx(X(v), up ? ax - 10 : ax + 24, s, Object.assign({ anchor: 'middle' }, look(t)));
        });
        (o.yTicks || []).forEach(t => {
            const v = typeof t === 'object' ? t.at : t, s = typeof t === 'object' ? t.label : fmt(t);
            body += ln(ay - 6, Y(v), ay, Y(v), 'ink', 1.4) + tx(ay - 10, Y(v) + 6, s, Object.assign({ anchor: 'end' }, look(t)));
        });
        return { X, Y, ax, ay, body };
    }
    // evenly spaced round tick values covering [a, b]
    function niceTicks(a, b, n = 5) {
        const span = b - a || 1, raw = span / n, mag = 10 ** Math.floor(Math.log10(raw));
        const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => s >= raw) || raw;
        const out = [];
        for (let v = Math.ceil(a / step) * step; v <= b + 1e-9; v += step) out.push(+v.toFixed(10));
        return out;
    }
    const key = list => list.map(([p, t], i) => ({ n: i + 1, part: p, text: t }));

    const reg = (name, fam) => F.register(name, Object.assign({ subjects: ['Physics'], pack: 'phys' }, fam));
    const VALUES = { type: 'boolean', desc: 'false: show symbols only (F, d, θ) instead of the given numbers' };

    /* ======================================================================
       Fig 5.1  scalar product: A·B = AB cos θ, and the two projections
       ====================================================================== */
    reg('dot_product', {
        title: 'Scalar (dot) product of two vectors, with projections',
        use_when: 'A·B = AB cos θ; the projection of B on A (B cos θ) or of A on B (A cos θ); the sign of a dot product.',
        params: {
            A: { type: 'number', required: true, min: 0.1, desc: 'magnitude of A (drawn along +x)' },
            B: { type: 'number', required: true, min: 0.1, desc: 'magnitude of B' },
            theta: { type: 'number', required: true, min: 0, max: 180, desc: 'angle between A and B, degrees' },
            show: { type: 'string', enum: ['angle', 'proj_b', 'proj_a', 'both'], desc: 'angle only, projection of B on A, of A on B, or both' },
            names: { type: 'object', desc: 'vector names, default {"A":"A","B":"B"}' },
            values: VALUES
        },
        parts: 'vec-a, vec-b, angle, proj-b, proj-a',
        example: { A: 4, B: 3, theta: 50, show: 'proj_b' },
        controls: [
            { param: 'A', label: 'A', min: 1, max: 6, step: 0.5 },
            { param: 'B', label: 'B', min: 1, max: 6, step: 0.5 },
            { param: 'theta', label: 'θ', min: 0, max: 180, step: 5, unit: '°' }
        ],
        readout(p) {
            const c = Math.cos(deg(p.theta)), d = p.A * p.B * c;
            return [['A·B = AB cos θ', fmt(d)], ['B cos θ (B along A)', fmt(p.B * c)], ['A cos θ (A along B)', fmt(p.A * c)],
                ['sign of A·B', Math.abs(c) < 1e-9 ? 'zero: A ⟂ B' : c > 0 ? 'positive: θ < 90°' : 'negative: θ > 90°', Math.abs(c) < 1e-9 ? 'note' : c > 0 ? 'good' : 'bad']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const nA = (p.names && p.names.A) || 'A', nB = (p.names && p.names.B) || 'B', show = p.show || 'angle';
            const t = deg(p.theta), c = Math.cos(t), s = Math.sin(t);
            const tipB = [p.B * c, p.B * s], footB = [p.B * c, 0], kA = p.A * c, footA = [kA * c, kA * s];
            const pts = [[0, 0], [p.A, 0], tipB];
            if (show === 'proj_a' || show === 'both') pts.push(footA);
            const minX = Math.min(...pts.map(q => q[0])), maxX = Math.max(...pts.map(q => q[0]));
            const maxY = Math.max(0.2, ...pts.map(q => q[1]));
            const sc = Math.min(400 / ((maxX - minX) || 1), 190 / maxY, 80);
            const ox = 80 + (400 - (maxX - minX) * sc) / 2 - minX * sc, oy = 240;
            const X = x => ox + x * sc, Y = y => oy - y * sc;
            let body = '';
            // projection of B on A: drop a perpendicular from B's tip to A's line
            if (show === 'proj_b' || show === 'both') {
                const ext = footB[0] < 0 ? ln(X(0), Y(0), X(footB[0]) - 10, Y(0), 'pencil', 1.4, true) : '';
                body += part(id, 'proj-b', `${ext}${ln(X(tipB[0]), Y(tipB[1]), X(footB[0]), Y(0), 'amber', 1.6, true)}
                    ${Math.abs(c) > 0.05 && s > 0.05 ? rightMark(X(footB[0]), Y(0), [footB[0] < 0 ? 1 : -1, 0], [0, -1], 8, 'amber') : ''}
                    ${dim(id, X(0), oy + 24, X(footB[0]), oy + 24, 'amber')}
                    ${tx((X(0) + X(footB[0])) / 2, oy + 48, `${nB} cos θ`, { anchor: 'middle', color: 'amber', size: 20 })}`);
            }
            // projection of A on B: drop a perpendicular from A's tip to B's line
            if (show === 'proj_a' || show === 'both') {
                const u = [c, -s], nrm = [-s, -c];                     // along B and its outward normal (screen)
                const ext = kA < 0 ? ln(X(0), Y(0), X(footA[0]) + u[0] * -10, Y(footA[1]) + u[1] * -10, 'pencil', 1.4, true) : '';
                const off = 22, a0 = [X(0) + nrm[0] * off, Y(0) + nrm[1] * off], a1 = [X(footA[0]) + nrm[0] * off, Y(footA[1]) + nrm[1] * off];
                const mid = [(a0[0] + a1[0]) / 2 + nrm[0] * 14, (a0[1] + a1[1]) / 2 + nrm[1] * 14];
                let rot = -p.theta;
                if (rot < -90) rot += 180;
                body += part(id, 'proj-a', `${ext}${ln(X(p.A), Y(0), X(footA[0]), Y(footA[1]), 'v', 1.6, true)}
                    ${Math.abs(kA) > 0.05 && s > 0.05 ? rightMark(X(footA[0]), Y(footA[1]), kA > 0 ? [-u[0], -u[1]] : u, [(X(p.A) - X(footA[0])) / (Math.hypot(X(p.A) - X(footA[0]), Y(0) - Y(footA[1])) || 1), (Y(0) - Y(footA[1])) / (Math.hypot(X(p.A) - X(footA[0]), Y(0) - Y(footA[1])) || 1)], 8, 'v') : ''}
                    ${dim(id, a0[0], a0[1], a1[0], a1[1], 'v')}
                    ${tx(mid[0], mid[1] + 6, `${nA} cos θ`, { anchor: 'middle', color: 'v', size: 20, rotate: rot })}`);
            }
            body += part(id, 'vec-a', `<g${R(id)}>${arr(id, X(0), Y(0), X(p.A), Y(0), 'ink', 3)}</g>${tx(X(p.A) - 4, Y(0) + (show === 'proj_b' || show === 'both' ? -12 : 26), given(p, nA, p.A), { anchor: 'end', weight: 700 })}`);
            const mb = [X(tipB[0] * 0.55), Y(tipB[1] * 0.55)], side = c >= 0 ? -1 : 1;
            body += part(id, 'vec-b', `<g${R(id)}>${arr(id, X(0), Y(0), X(tipB[0]), Y(tipB[1]), 'a', 3)}</g>${tx(mb[0] + side * s * 20 - 4 * side, mb[1] - c * 0 - 12, given(p, nB, p.B), { anchor: side < 0 ? 'end' : 'start', color: 'a', weight: 700 })}`);
            if (p.theta > 0.5) {
                const r = 30, mid = deg(p.theta / 2);
                body += part(id, 'angle', `${arc(X(0), Y(0), r, 0, p.theta, 'ink')}${tx(X(0) + (r + 14) * Math.cos(mid), Y(0) - (r + 14) * Math.sin(mid) + 7, p.values === false ? 'θ' : `θ = ${num(p.theta, 0)}°`, { anchor: Math.cos(mid) > 0.3 ? 'start' : Math.cos(mid) < -0.3 ? 'end' : 'middle', size: 19 })}`);
            }
            return figure(id, 560, 300, body, label, key([['vec-a', `vector ${nA}`], ['vec-b', `vector ${nB}`], ['angle', 'angle θ between them'],
                ['proj-b', `projection of ${nB} on ${nA}`], ['proj-a', `projection of ${nA} on ${nB}`]]));
        }
    });

    /* ======================================================================
       Fig 5.2  a constant force F at angle θ moves a block through d
       ====================================================================== */
    reg('work_force', {
        title: 'Work done by a constant force at an angle to the displacement',
        use_when: 'W = F d cos θ; positive, zero and negative work; the component of a force along the displacement.',
        params: {
            F: { type: 'number', required: true, min: 0, desc: 'force, N' },
            theta: { type: 'number', required: true, min: 0, max: 180, desc: 'angle between F and the displacement, degrees' },
            d: { type: 'number', required: true, min: 0, desc: 'displacement, m (to the right)' },
            components: { type: 'boolean', desc: 'show F cos θ and F sin θ (default true)' },
            values: VALUES
        },
        parts: 'block, force, along, perp, displacement, angle',
        example: { F: 50, theta: 30, d: 4 },
        controls: [
            { param: 'F', label: 'F', min: 0, max: 100, step: 5, unit: 'N' },
            { param: 'theta', label: 'θ', min: 0, max: 180, step: 5, unit: '°' },
            { param: 'd', label: 'd', min: 0.5, max: 10, step: 0.5, unit: 'm' }
        ],
        readout(p) {
            const c = Math.cos(deg(p.theta)), W = p.F * p.d * c;
            const kind = Math.abs(c) < 1e-9 || p.F === 0 || p.d === 0 ? ['zero work', 'note'] : c > 0 ? ['positive work', 'good'] : ['negative work', 'bad'];
            return [['F cos θ (along d)', fmt(p.F * c, 'N')], ['F sin θ (across d)', fmt(p.F * Math.sin(deg(p.theta)), 'N')],
                ['W = F d cos θ', fmt(W, 'J')], ['so the force does', kind[0], kind[1]]];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const gy = 236, bw = 92, bh = 66, t = deg(p.theta), Lf = p.F > 0 ? clamp(70 + p.F * 1.25, 70, 200) : 0;
            // a force pulling backwards starts at the block's back corner, with room left for it
            const back = p.theta > 90, x0 = back ? 40 + Lf * -Math.cos(t) + 50 : 50, dpx = Math.min(clamp(150 + p.d * 26, 170, 420), 548 - bw - x0);
            const ox = back ? x0 : x0 + bw, oy = gy - bh;
            const tip = [ox + Lf * Math.cos(t), oy - Lf * Math.sin(t)];
            let body = ground(14, 548, gy);
            body += part(id, 'displacement', `${box(x0 + dpx, gy - bh, bw, bh, '', true)}${dim(id, x0, gy + 30, x0 + dpx, gy + 30, 'v', 2)}
                ${ln(x0, gy + 16, x0, gy + 40, 'pencil', 1.2)}${ln(x0 + dpx, gy + 16, x0 + dpx, gy + 40, 'pencil', 1.2)}
                ${tx(x0 + dpx / 2, gy + 58, given(p, 'd', p.d, 'm'), { anchor: 'middle', color: 'v', size: 22 })}`);
            body += part(id, 'block', `${box(x0, gy - bh, bw, bh)}${tx(x0 + bw / 2, gy - bh / 2 + 8, 'm', { anchor: 'middle', size: 24 })}`);
            if (Lf) {
                const tilted = p.theta % 180 !== 0 && Math.abs(p.theta - 90) > 0.5;
                if (p.components !== false && tilted) {
                    body += part(id, 'along', `${arr(id, ox, oy, tip[0], oy, 'amber', 2.4, true)}${tx((ox + tip[0]) / 2, oy + 24, 'F cos θ', { anchor: 'middle', color: 'amber', size: 20 })}`);
                    body += part(id, 'perp', `${arr(id, tip[0], oy, tip[0], tip[1], 'pencil', 2, true)}${tx(tip[0] + (p.theta < 90 ? 10 : -10), (oy + tip[1]) / 2 + 6, 'F sin θ', { anchor: p.theta < 90 ? 'start' : 'end', color: 'pencil', size: 19 })}`);
                }
                const lx = tip[0] + (Math.cos(t) >= 0 ? 10 : -10);
                body += part(id, 'force', `<g${R(id)}>${arr(id, ox, oy, tip[0], tip[1], 'a', 3.4)}</g>${tx(lx, tip[1] - 10, given(p, 'F', p.F, 'N'), { anchor: Math.cos(t) >= 0 ? 'start' : 'end', color: 'a', weight: 700, size: 23 })}`);
                if (p.theta > 0.5 && p.theta < 179.5) {
                    const mid = deg(p.theta / 2), r = p.theta < 40 ? 44 : 34;
                    body += part(id, 'angle', `${tilted ? '' : ln(ox, oy, ox + 80, oy, 'pencil', 1.2, '3 4')}${arc(ox, oy, r, 0, p.theta)}${tx(ox + (r + 16) * Math.cos(mid), oy - (r + 16) * Math.sin(mid) + 7, p.values === false ? 'θ' : `${num(p.theta, 0)}°`, { anchor: Math.cos(mid) > 0.3 ? 'start' : 'middle', size: 20 })}`);
                }
            } else body += tx(ox + 12, oy - 12, 'F = 0', { color: 'a', size: 21 });
            body += tx(548, 32, 'direction of motion →', { anchor: 'end', color: 'pencil', size: 19 });
            return figure(id, 560, 310, body, label, key([['block', 'the block (mass m)'], ['force', 'force F'], ['along', 'component F cos θ along the displacement'],
                ['perp', 'component F sin θ perpendicular to the displacement'], ['displacement', 'displacement d'], ['angle', 'angle θ between F and d']]));
        }
    });

    /* ======================================================================
       Fig 5.3  work by a variable force = area under F(x): strips → integral
       ====================================================================== */
    const area = (f, a, b, n = 400) => {                            // Simpson's rule
        if (b === a) return 0;
        const h = (b - a) / n;
        let s = f(a) + f(b);
        for (let k = 1; k < n; k++) s += f(a + k * h) * (k % 2 ? 4 : 2);
        return s * h / 3;
    };
    reg('force_area', {
        title: 'Work by a variable force: strips under F(x) and the area under the curve',
        use_when: 'W ≈ Σ F(x)Δx with rectangular strips, and W = ∫F dx as the strips get thinner; area under a force–displacement graph.',
        params: {
            fn: { type: 'string', required: true, desc: 'F(x) as a formula in x, e.g. "2 + 3*(1 - exp(-x/2))"' },
            x_max: { type: 'number', required: true, min: 0.1, desc: 'right end of the x axis' },
            y_max: { type: 'number', required: true, desc: 'top of the F axis' },
            y_min: { type: 'number', desc: 'bottom of the F axis (default 0)' },
            xi: { type: 'number', required: true, desc: 'initial position' },
            xf: { type: 'number', required: true, desc: 'final position' },
            strips: { type: 'number', min: 0, max: 60, desc: 'number of rectangles; 0 = the exact area' },
            highlight: { type: 'number', desc: 'strip number (1 = first) drawn hatched, with ΔW = F(x)Δx' },
            ticks: { type: 'boolean', desc: 'numbered axes (default false: the textbook look, only xᵢ and x_f)' },
            x_label: { type: 'string' }, y_label: { type: 'string' }, unit: { type: 'string', desc: 'unit of the work, e.g. "J"' }
        },
        parts: 'curve, strips, strip, area, xi, xf',
        example: { fn: '2.2 + 2.2*(1 - exp(-0.45*x)) - 0.05*x', x_max: 10, y_max: 5, xi: 1.5, xf: 8.5, strips: 10, highlight: 3 },
        controls(p) {
            return [{ param: 'strips', label: 'strips', min: 0, max: 40, step: 1 },
                { param: 'xi', label: 'start x', min: 0, max: p.x_max, step: p.x_max / 40 }, { param: 'xf', label: 'end x', min: 0, max: p.x_max, step: p.x_max / 40 }];
        },
        readout(p) {
            const f = compileFn(p.fn), a = Math.min(p.xi, p.xf), b = Math.max(p.xi, p.xf), n = Math.round(p.strips || 0), exact = area(f, a, b);
            const rows = [['exact area ∫F dx', fmt(exact, p.unit || '')]];
            if (!n) rows.push(['strips = 0', 'shows the exact area', 'note']);
            if (n > 0) {
                const dx = (b - a) / n;
                let sum = 0;
                for (let k = 0; k < n; k++) sum += f(a + k * dx) * dx;
                rows.unshift(['Δx', fmt(dx)], [`sum of ${n} strips Σ F Δx`, fmt(sum, p.unit || '')]);
                rows.push(['strips miss by', exact ? `${fmt(Math.abs(sum - exact) / Math.abs(exact) * 100)} %` : '—', 'note']);
            }
            return rows;
        },
        validate(p) {
            const errs = checkParams(this.params, p);
            try { const f = compileFn(p.fn); if (!isFinite(f(p.xi)) || !isFinite(f(p.xf))) errs.push('fn is not finite between xi and xf'); }
            catch (e) { errs.push(e.message); }
            if (!(p.xi >= 0 && p.xf <= p.x_max && p.xi <= p.x_max)) errs.push('xi and xf must lie between 0 and x_max');
            return errs;
        },
        render(p, id, label) {
            const f = compileFn(p.fn), y0 = p.y_min || 0, n = Math.round(p.strips || 0);
            const a = Math.min(p.xi, p.xf), b = Math.max(p.xi, p.xf);
            const fr = frame({ id, L: 70, R: 520, T: 30, B: 268, x0: 0, x1: p.x_max, y0, y1: p.y_max, xLabel: p.x_label || 'x', yLabel: p.y_label || 'F(x)',
                xTicks: p.ticks ? niceTicks(0, p.x_max) : [], yTicks: p.ticks ? niceTicks(y0, p.y_max).filter(v => v !== 0) : [] });
            const { X, Y, ax } = fr;
            let body = '';
            if (n > 0) {
                const dx = (b - a) / n;
                let rects = '';
                for (let k = 0; k < n; k++) {
                    const xa = a + k * dx, v = f(xa);
                    const hi = p.highlight === k + 1;
                    rects += `<rect x="${num(X(xa), 1)}" y="${num(Math.min(Y(v), ax), 1)}" width="${num(X(xa + dx) - X(xa), 1)}" height="${num(Math.abs(ax - Y(v)), 1)}" style="fill:${hi ? `url(#${id}-hatch)` : v >= 0 ? 'var(--fig-strip, rgba(120,128,140,.28))' : 'var(--fig-neg)'};stroke:var(--pencil)" stroke-width="1"/>`;
                }
                body += `<defs><pattern id="${id}-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" style="fill:var(--amber-soft, rgba(183,121,31,.15))"/><line x1="0" y1="0" x2="0" y2="7" style="stroke:var(--amber)" stroke-width="2"/></pattern></defs>`;
                body += part(id, 'strips', rects);
                if (p.highlight >= 1 && p.highlight <= n) {
                    const xa = a + (p.highlight - 1) * dx, v = f(xa);
                    body += part(id, 'strip', `${arr(id, X(xa + dx / 2) + 40, Y(v) - 46, X(xa + dx / 2) + 3, Y(v) - 6, 'amber', 1.6)}
                        ${tx(X(xa + dx / 2) + 44, Y(v) - 52, 'ΔW = F(x)Δx', { color: 'amber', size: 20 })}
                        ${dim(id, X(xa), ax + 40, X(xa + dx), ax + 40, 'amber', 1.3)}${tx(X(xa + dx / 2), ax + 60, 'Δx', { anchor: 'middle', color: 'amber', size: 18 })}`);
                }
            } else {
                const pts = [];
                for (let k = 0; k <= 80; k++) { const x = a + (b - a) * k / 80; pts.push([X(x), Y(f(x))]); }
                body += part(id, 'area', `${shade([[X(a), ax], ...pts, [X(b), ax]], 'var(--fig-strip, rgba(120,128,140,.28))')}
                    ${ln(X(a), ax, X(a), Y(f(a)), 'ink', 1.8)}${ln(X(b), ax, X(b), Y(f(b)), 'ink', 1.8)}
                    ${tx((X(a) + X(b)) / 2, (ax + Y(f((a + b) / 2))) / 2 + 8, 'Work', { anchor: 'middle', size: 23 })}`);
            }
            const cpts = [];
            for (let k = 0; k <= 160; k++) { const x = p.x_max * k / 160, v = f(x); if (isFinite(v) && v <= p.y_max && v >= y0) cpts.push([X(x), Y(v)]); }
            body += part(id, 'curve', `<g${R(id)}>${poly(cpts, 'v', 2.8)}</g>`);
            body += part(id, 'xi', `${ln(X(a), ax, X(a), ax + 8, 'ink', 1.6)}${tx(X(a), ax + 26, p.values === false || !p.ticks ? 'xᵢ' : `xᵢ = ${fmt(a)}`, { anchor: 'middle', size: 20 })}`);
            body += part(id, 'xf', `${ln(X(b), ax, X(b), ax + 8, 'ink', 1.6)}${tx(X(b), ax + 26, p.values === false || !p.ticks ? 'x_f' : `x_f = ${fmt(b)}`, { anchor: 'middle', size: 20 })}`);
            body += tx(X(0) - 10, ax + 24, 'O', { anchor: 'end', size: 19 });
            return figure(id, 560, 340, fr.body + body, label, key([['curve', 'the force curve F(x)'], ['strips', 'rectangular strips'], ['strip', 'one strip: ΔW = F(x)Δx'],
                ['area', 'area under the curve = work'], ['xi', 'initial position xᵢ'], ['xf', 'final position x_f']]));
        }
    });

    /* ======================================================================
       Fig 5.4  force–displacement graph made of straight pieces; areas = work
       ====================================================================== */
    const trapz = pts => pts.slice(1).reduce((s, q, i) => s + (q[0] - pts[i][0]) * (q[1] + pts[i][1]) / 2, 0);
    reg('fx_graph', {
        title: 'Force–displacement graph of straight pieces, with the work shown as areas',
        use_when: 'Work from the area under an F–x graph made of lines (rectangles, triangles, trapeziums); applied and frictional forces; positive and negative areas.',
        params: {
            forces: { type: 'array', required: true, desc: 'list of {id, label, points: [[x, F], ...] in order of x, color (v|a|amber|green|ink), shade (default true)}' },
            x_max: { type: 'number', required: true, min: 0.1 }, y_max: { type: 'number', required: true }, y_min: { type: 'number' },
            x_ticks: { type: 'array', desc: 'numbers or {at, label}' }, y_ticks: { type: 'array', desc: 'numbers or {at, label}' },
            vertices: { type: 'array', desc: 'letters at points: [{at: [x, F], text}]' },
            x_label: { type: 'string' }, y_label: { type: 'string' }, unit: { type: 'string', desc: 'unit of work (default J)' }
        },
        parts: 'f-<id> for each force',
        example: { forces: [{ id: 'F', label: 'F', points: [[0, 100], [10, 100], [20, 50]], color: 'v' }, { id: 'f', label: 'f', points: [[0, -50], [20, -50]], color: 'a' }],
            x_max: 22, y_max: 120, y_min: -70, x_ticks: [10, 20], y_ticks: [50, 100, -50], x_label: 'x (m)', y_label: 'Force (N)' },
        controls: [],
        readout(p) {
            const rows = p.forces.map(fz => [`work by ${fz.label || fz.id} (area)`, fmt(trapz(fz.points), p.unit || 'J')]);
            if (p.forces.length > 1) rows.push(['net work (sum of areas)', fmt(p.forces.reduce((s, fz) => s + trapz(fz.points), 0), p.unit || 'J'), 'note']);
            return rows;
        },
        validate(p) {
            const errs = checkParams(this.params, p);
            (p.forces || []).forEach((fz, i) => {
                if (!Array.isArray(fz.points) || fz.points.length < 2) errs.push(`forces[${i}] needs at least 2 points`);
                else fz.points.forEach((q, k) => { if (!Array.isArray(q) || q.length !== 2 || !q.every(isFinite)) errs.push(`forces[${i}].points[${k}] must be [x, F]`); else if (k && q[0] < fz.points[k - 1][0]) errs.push(`forces[${i}] points must go left to right`); });
            });
            return errs;
        },
        render(p, id, label) {
            const y0 = p.y_min != null ? p.y_min : Math.min(0, ...p.forces.flatMap(fz => fz.points.map(q => q[1]))) * 1.2;
            const fr = frame({ id, L: 92, R: 512, T: 30, B: 282, x0: 0, x1: p.x_max, y0, y1: p.y_max, xLabel: p.x_label || 'x', yLabel: p.y_label || 'F',
                xTicks: p.x_ticks || niceTicks(0, p.x_max, 4), yTicks: p.y_ticks || niceTicks(y0, p.y_max, 4).filter(v => v !== 0) });
            const { X, Y, ax } = fr;
            let body = '';
            p.forces.forEach(fz => {
                const c = fz.color || 'ink', pts = fz.points.map(q => [X(q[0]), Y(q[1])]);
                const sh = fz.shade === false ? '' : shade([[pts[0][0], ax], ...pts, [pts[pts.length - 1][0], ax]], cvar(c), 0.16);
                const drops = fz.points.slice(1, -1).map(q => ln(X(q[0]), Y(q[1]), X(q[0]), ax, 'pencil', 1.2, '4 4')).join('')
                    + ln(pts[pts.length - 1][0], pts[pts.length - 1][1], pts[pts.length - 1][0], ax, 'pencil', 1.2, '4 4');
                const m = fz.points.length > 2 ? 1 : 0, lx = (fz.points[m][0] + fz.points[m + 1][0]) / 2, ly = (fz.points[m][1] + fz.points[m + 1][1]) / 2;
                body += part(id, `f-${esc(fz.id)}`, `${sh}${drops}<g${R(id)}>${poly(pts, c, 2.8)}</g>${tx(X(lx), Y(ly) + (ly >= 0 ? -10 : 24), fz.label || fz.id, { anchor: 'middle', color: c, weight: 700, size: 22 })}`);
            });
            (p.vertices || []).forEach(v => { body += tx(X(v.at[0]) + 4, Y(v.at[1]) - 6, v.text, { size: 18 }); });
            return figure(id, 560, 340, fr.body + body, label, key(p.forces.map(fz => [`f-${fz.id}`, `${fz.label || fz.id} (its area is its work)`])));
        }
    });

    /* ======================================================================
       Fig 5.5  a ball dropped from height H: U turns into K, E stays the same
       ====================================================================== */
    reg('free_fall_energy', {
        title: 'Ball dropped from a height: potential energy turning into kinetic energy',
        use_when: 'Conservation of mechanical energy in free fall: E = mgH = mgh + ½mv² = ½mv_f²; speed at a height.',
        params: {
            H: { type: 'number', required: true, min: 0.1, desc: 'height of the drop, m' },
            h: { type: 'number', required: true, min: 0, desc: 'a height on the way down, m (≤ H)' },
            m: { type: 'number', min: 0, desc: 'mass, kg (for the energies)' },
            g: { type: 'number', min: 0.1, desc: 'default 9.8' },
            bars: { type: 'boolean', desc: 'energy bars beside the drop (default true)' },
            values: VALUES
        },
        parts: 'cliff, ball-top, ball-h, ball-ground, height-H, height-h, energy-U, energy-K',
        example: { H: 20, h: 8, m: 1 },
        controls(p) {
            return [{ param: 'H', label: 'H', min: 5, max: 100, step: 5, unit: 'm' }, { param: 'h', label: 'h', min: 0, max: p.H, step: p.H / 20, unit: 'm' },
                { param: 'm', label: 'm', min: 0.5, max: 10, step: 0.5, unit: 'kg' }];
        },
        readout(p) {
            const g = p.g || G, m = p.m || 1, h = Math.min(p.h, p.H);
            return [['E = mgH (at the top)', fmt(m * g * p.H, 'J')], ['U at h = mgh', fmt(m * g * h, 'J')], ['K at h = mg(H − h)', fmt(m * g * (p.H - h), 'J')],
                ['speed at h = √(2g(H − h))', fmt(Math.sqrt(2 * g * (p.H - h)), 'm/s')], ['speed at the ground = √(2gH)', fmt(Math.sqrt(2 * g * p.H), 'm/s')]];
        },
        validate(p) { const e = checkParams(this.params, p); if (p.h > p.H) e.push('h must be ≤ H'); return e; },
        render(p, id, label) {
            const gy = 300, top = 52, Hp = gy - top, h = Math.min(p.h, p.H), yh = gy - h / p.H * Hp, bx = 178, g = p.g || G;
            const vmax = Math.sqrt(2 * g * p.H), vh = Math.sqrt(2 * g * (p.H - h));
            let body = ground(14, 305, gy);
            body += part(id, 'cliff', `<rect x="24" y="${top + 9}" width="110" height="${gy - top - 9}" style="fill:var(--fig-cliff, rgba(150,150,160,.35));stroke:var(--ink)" stroke-width="1.8"/>`);
            body += part(id, 'ball-top', `${ball(bx, top, 9)}${tx(bx + 16, top + 6, 'v = 0', { size: 19 })}`);
            body += part(id, 'ball-h', `${ball(bx, yh, 9)}${arr(id, bx, yh + 12, bx, yh + 12 + 8 + 34 * vh / vmax, 'v', 2.2)}${tx(bx + 16, yh + 6, 'v = v_h', { size: 19 })}`);
            body += part(id, 'ball-ground', `${ball(bx, gy - 9, 9)}${tx(bx + 16, gy - 4, 'v = v_f', { size: 19 })}`);
            body += part(id, 'height-H', `${dim(id, 292, top, 292, gy)}${ln(252, top, 300, top, 'pencil', 1, '3 4')}${tx(286, (top + gy) / 2 + 6, given(p, 'H', p.H, 'm'), { anchor: 'end', size: 20 })}`);
            if (h > 0.02 * p.H) body += part(id, 'height-h', `${dim(id, 150, yh, 150, gy, 'amber')}${tx(144, (yh + gy) / 2 + 6, given(p, 'h', h, 'm'), { anchor: 'end', color: 'amber', size: 19 })}`);
            if (p.bars !== false) {
                const bw = 42, base = gy, full = 210, xs = [338, 408, 478], labels = ['top', 'at h', 'ground'], fr = [1, h / p.H, 0];
                let u = '', k = '';
                xs.forEach((x, i) => {
                    const uh = full * fr[i], kh = full - uh;
                    u += `<rect x="${x}" y="${num(base - uh, 1)}" width="${bw}" height="${num(uh, 1)}" style="fill:var(--amber);opacity:.75"/>`;
                    k += `<rect x="${x}" y="${num(base - full, 1)}" width="${bw}" height="${num(kh, 1)}" style="fill:var(--fig-v);opacity:.65"/>`;
                    body += `<rect x="${x}" y="${base - full}" width="${bw}" height="${full}" style="fill:none;stroke:var(--ink)" stroke-width="1.4"/>${tx(x + bw / 2, base + 22, labels[i], { anchor: 'middle', size: 17, color: 'pencil' })}`;
                });
                body += part(id, 'energy-U', u) + part(id, 'energy-K', k);
                body += tx(336, top - 22, 'U = mgh', { color: 'amber', size: 19 }) + tx(426, top - 22, 'K = ½mv²', { color: 'v', size: 19 });
                body += ln(330, base - full, 534, base - full, 'green', 1.6, '6 4') + tx(534, base - full - 8, 'E', { anchor: 'end', color: 'green', size: 19, weight: 700 });
            }
            return figure(id, 560, 330, body, label, key([['cliff', 'cliff'], ['ball-top', 'ball at the top (v = 0)'], ['ball-h', 'ball at height h'], ['ball-ground', 'ball at the ground'],
                ['height-H', 'height H'], ['height-h', 'height h'], ['energy-U', 'potential energy U'], ['energy-K', 'kinetic energy K']]));
        }
    });

    /* ======================================================================
       Fig 5.6  bob on a string in a vertical circle (Example 5.7)
       ====================================================================== */
    function circleMotion(p) {
        const g = p.g || G, L = p.L, v0 = p.v0;
        const v2 = phi => v0 * v0 - 2 * g * L * (1 - Math.cos(phi));          // speed² at angle φ from the bottom
        const T = phi => (p.m || 1) * (v2(phi) / L + g * Math.cos(phi));       // tension there
        let slack = null, stop = null;
        for (let k = 1; k <= 1800; k++) {
            const phi = Math.PI * k / 1800;
            if (v2(phi) < 0 && stop == null && slack == null) { stop = phi; break; }
            if (T(phi) < -1e-9) { slack = phi; break; }
        }
        // refine the turning point or the slack point by bisection
        const refine = (f, lo, hi) => { for (let i = 0; i < 40; i++) { const mid = (lo + hi) / 2; if (f(mid) < 0) hi = mid; else lo = mid; } return (lo + hi) / 2; };
        if (stop != null) stop = refine(v2, stop - Math.PI / 1800, stop);
        if (slack != null) slack = refine(T, slack - Math.PI / 1800, slack);
        return { g, v2, T, slack, stop, full: slack == null && stop == null };
    }
    reg('vertical_circle', {
        title: 'Bob on a string moving in a vertical circle',
        use_when: 'Motion in a vertical circle: speed and tension at the lowest point, the side and the top; the least speed for a complete circle (√(5gL)); where the string goes slack.',
        params: {
            L: { type: 'number', required: true, min: 0.05, desc: 'string length, m' },
            v0: { type: 'number', required: true, min: 0, desc: 'speed given at the lowest point A, m/s' },
            m: { type: 'number', min: 0, desc: 'mass of the bob, kg (for the tensions)' },
            g: { type: 'number', min: 0.1, desc: 'default 9.8' },
            forces: { type: 'boolean', desc: 'tension and weight arrows at A and C (default true)' },
            hints: { type: 'boolean', desc: 'false: no verdict, no slack point and a plain path (for questions: the figure must not show the answer)' },
            values: VALUES
        },
        parts: 'string, bob, v0, tension-a, weight-a, point-b, point-c, tension-c, weight-c, path, slack',
        example: { L: 1, v0: 7, m: 0.5 },
        controls(p) {
            const vmin = Math.sqrt(5 * (p.g || G) * p.L);
            return [{ param: 'v0', label: 'v₀ at A', min: 0, max: +(vmin * 1.4).toFixed(1), step: 0.1, unit: 'm/s' },
                { param: 'L', label: 'L', min: 0.5, max: 3, step: 0.1, unit: 'm' }];
        },
        readout(p) {
            const s = circleMotion(p), g = s.g, L = p.L, m = p.m || 1, sq = v => Math.sqrt(Math.max(0, v));
            const rows = [['least v₀ for a full circle √(5gL)', fmt(Math.sqrt(5 * g * L), 'm/s')], ['tension at A = mv₀²/L + mg', fmt(m * (p.v0 * p.v0 / L + g), 'N')]];
            if (s.v2(Math.PI / 2) >= 0) rows.push(['speed at B √(v₀² − 2gL)', fmt(sq(s.v2(Math.PI / 2)), 'm/s')]);
            if (s.full) {
                rows.push(['speed at C √(v₀² − 4gL)', fmt(sq(s.v2(Math.PI)), 'm/s')], ['tension at C = mv_C²/L − mg', fmt(s.T(Math.PI), 'N')]);
                if (s.v2(Math.PI) > 0) rows.push(['K_B / K_C', fmt(s.v2(Math.PI / 2) / s.v2(Math.PI))]);
                rows.push(['result', 'completes the circle', 'good']);
            } else if (s.slack != null) rows.push(['result', `string goes slack at ${fmt(s.slack * 180 / Math.PI)}° from the bottom`, 'bad']);
            else rows.push(['result', `swings up to ${fmt(s.stop * 180 / Math.PI)}° and back (never above B)`, 'note']);
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const cx = 210, cy = 178, r = 130, real = circleMotion(p), hints = p.hints !== false;
            // without hints the drawing is the textbook's: a full circle, tension at the top, no verdict
            const s = hints ? real : Object.assign({}, real, { full: true, slack: null, stop: null, T: () => 1 });
            const at = phi => [cx + r * Math.sin(phi), cy + r * Math.cos(phi)];
            const A = at(0), B = at(Math.PI / 2), C = at(Math.PI);
            let body = `<circle cx="${cx}" cy="${cy}" r="${r}" style="fill:none;stroke:var(--pencil)" stroke-width="1.4" stroke-dasharray="${s.full ? '0' : '5 5'}"/>`;
            // the part of the circle the bob really travels, drawn over the dashed guide
            const end = s.full ? 2 * Math.PI : (s.slack != null ? s.slack : s.stop);
            const pts = [];
            for (let k = 0; k <= 120; k++) pts.push(at(end * k / 120));
            body += part(id, 'path', poly(pts, !hints ? 'pencil' : s.full ? 'green' : 'amber', hints ? 2.6 : 1.6));
            if (s.slack != null) {
                // after the string slackens the bob is a projectile from that point
                const g = s.g, sp = Math.sqrt(Math.max(0, s.v2(s.slack))), S = at(s.slack), sc = r / p.L;
                const vx = sp * Math.cos(s.slack), vy = sp * Math.sin(s.slack);   // tangent direction (anticlockwise on screen)
                const pr = [];
                for (let t = 0; t < 4; t += 0.004) {
                    const x = S[0] + vx * t * sc, y = S[1] - (vy * t - 0.5 * g * t * t) * sc;
                    pr.push([x, y]);
                    if (t > 0.05 && Math.hypot(x - cx, y - cy) >= r) break;
                }
                body += part(id, 'slack', `${poly(pr, 'a', 2, true)}<path d="M${num(S[0] - 7, 1)},${num(S[1] - 7, 1)} L${num(S[0] + 7, 1)},${num(S[1] + 7, 1)} M${num(S[0] + 7, 1)},${num(S[1] - 7, 1)} L${num(S[0] - 7, 1)},${num(S[1] + 7, 1)}" style="stroke:var(--fig-a)" stroke-width="2.4"/>${tx(S[0] + (S[0] > cx ? 12 : -12), S[1] - 10, 'string slack', { anchor: S[0] > cx ? 'start' : 'end', color: 'a', size: 18 })}`);
            }
            if (s.stop != null) { const S = at(s.stop); body += part(id, 'slack', `${ball(S[0], S[1], 6, 'none', 'amber')}${tx(S[0] + 12, S[1] + 4, 'turns back', { color: 'amber', size: 18 })}`); }
            body += ln(cx, cy, B[0], B[1], 'pencil', 1.3, '6 5') + `<circle cx="${cx}" cy="${cy}" r="3" style="fill:var(--ink)"/>`;
            body += part(id, 'string', `${ln(cx, cy, A[0], A[1], 'ink', 1.8)}${tx(cx - 8, cy + r / 2 + 6, given(p, 'L', p.L, 'm'), { anchor: 'end', size: 19 })}`);
            body += part(id, 'point-b', `${ball(B[0], B[1], 4, 'var(--ink)')}${tx(B[0] + 10, B[1] + 6, 'B', { size: 21, weight: 700 })}`);
            body += part(id, 'point-c', `${ball(C[0], C[1], 4, 'var(--ink)')}${tx(C[0] - 12, C[1] - 6, 'C', { anchor: 'end', size: 21, weight: 700 })}`);
            body += part(id, 'bob', `${ball(A[0], A[1], 9)}${tx(A[0] - 14, A[1] + 6, 'A', { anchor: 'end', size: 21, weight: 700 })}`);
            if (p.v0 > 0) body += part(id, 'v0', `${arr(id, A[0] + 12, A[1], A[0] + 12 + clamp(p.v0 * 9, 22, 90), A[1], 'v', 2.6)}${tx(A[0] + 20, A[1] + 26, given(p, 'v₀', p.v0, 'm/s'), { color: 'v', size: 19 })}`);
            if (p.forces !== false) {
                body += part(id, 'tension-a', `${arr(id, A[0] + 4, A[1] - 12, A[0] + 4, A[1] - 58, 'a', 2.2)}${tx(A[0] + 10, A[1] - 46, 'T_A', { color: 'a', size: 18 })}`);
                body += part(id, 'weight-a', `${arr(id, A[0], A[1] + 10, A[0], A[1] + 46, 'ink', 2.2)}${tx(A[0] + 8, A[1] + 44, 'mg', { size: 18 })}`);
                if (s.full) {
                    body += part(id, 'weight-c', `${arr(id, C[0] + 4, C[1] + 6, C[0] + 4, C[1] + 44, 'ink', 2.2)}${tx(C[0] + 10, C[1] + 40, 'mg', { size: 18 })}`);
                    if (s.T(Math.PI) > 1e-6) body += part(id, 'tension-c', `${arr(id, C[0] - 6, C[1] + 6, C[0] - 6, C[1] + 34, 'a', 2.2)}${tx(C[0] - 12, C[1] + 30, 'T_C', { anchor: 'end', color: 'a', size: 18 })}`);
                }
            }
            // legend on the right
            const msg = !hints ? ['', ''] : s.full ? ['full circle:', 'string stays tight'] : s.slack != null ? ['string goes slack', 'before reaching C'] : ['too slow to pass B:', 'bob swings back'];
            const mc = s.full ? 'green' : s.slack != null ? 'a' : 'amber';
            body += tx(400, 40, msg[0], { color: mc, size: 20 }) + tx(400, 62, msg[1], { color: mc, size: 20 });
            return figure(id, 560, 360, body, label, key([['string', 'string of length L'], ['bob', 'bob at the lowest point A'], ['v0', 'velocity v₀ at A'], ['tension-a', 'tension T_A at A'],
                ['weight-a', 'weight mg'], ['point-b', 'point B (string horizontal)'], ['point-c', 'top point C'], ['tension-c', 'tension at C'], ['path', 'path of the bob'], ['slack', 'where the string goes slack']]));
        }
    });

    /* ======================================================================
       Fig 5.7 (a)–(c), 5.9  block (or car) on a spring: x and F_s = −kx
       ====================================================================== */
    reg('spring_block', {
        title: 'Block on a spring fixed to a wall: displacement x and the spring force F_s = −kx',
        use_when: "Hooke's law and the sign of the spring force (stretched, compressed, at equilibrium); spring potential energy ½kx²; a car hitting a spring with friction (Fig 5.9).",
        params: {
            x: { type: 'number', required: true, desc: 'displacement from equilibrium, m (+ stretched, − compressed)' },
            k: { type: 'number', required: true, min: 0, desc: 'spring constant, N/m' },
            x_max: { type: 'number', min: 0.01, desc: 'largest |x| the drawing has room for (default 1.5 × |x|, at least 0.5 m)' },
            body: { type: 'string', enum: ['block', 'car'], desc: 'block (default) or car on wheels' },
            forces: { type: 'array', items: { enum: ['spring', 'normal', 'weight', 'friction'] }, desc: 'forces to draw (default ["spring"])' },
            moving: { type: 'string', enum: ['left', 'right', 'none'], desc: 'direction of motion (velocity arrow; friction opposes it)' },
            m: { type: 'number', min: 0, desc: 'mass, kg (for weight and friction)' },
            mu: { type: 'number', min: 0, desc: 'coefficient of kinetic friction' },
            signs: { type: 'boolean', desc: 'write "x is positive, F_s is negative" (default true)' },
            values: VALUES
        },
        parts: 'wall, spring, block, equilibrium, displacement, spring-force, normal, weight, friction, velocity',
        example: { x: 0.3, k: 200 },
        controls(p) {
            const xm = p.x_max || Math.max(0.5, Math.abs(p.x) * 1.5);
            return [{ param: 'x', label: 'x', min: +(-xm).toFixed(2), max: +xm.toFixed(2), step: +(xm / 20).toFixed(3), unit: 'm' },
                p.k > 1000 ? { param: 'k', label: 'k', min: 1000, max: 10000, step: 250, unit: 'N/m' } : { param: 'k', label: 'k', min: 10, max: 1000, step: 10, unit: 'N/m' }];
        },
        readout(p) {
            const Fs = -p.k * p.x, rows = [['F_s = −kx', fmt(Fs, 'N')], ['direction of F_s', Math.abs(p.x) < 1e-9 ? 'none: at equilibrium' : Fs < 0 ? 'towards the wall (−x)' : 'away from the wall (+x)', 'note'],
                ['V = ½kx² (stored energy)', fmt(0.5 * p.k * p.x * p.x, 'J')]];
            if (p.mu && p.m) rows.push(['friction μmg', fmt(p.mu * p.m * (p.g || G), 'N')]);
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const gy = 190, wx = 46, xe = 300, xm = p.x_max || Math.max(0.5, Math.abs(p.x) * 1.5), sc = 170 / xm;
            const car = p.body === 'car', bw = car ? 96 : 76, bh = car ? 54 : 62, lift = car ? 22 : 0;
            const bx = xe + p.x * sc, by = gy - lift - bh, cy = by + bh / 2, forces = p.forces || ['spring'];
            let body = ground(wx, 548, gy) + part(id, 'wall', wall(wx, 70, gy));
            body += part(id, 'equilibrium', `${ln(xe, 58, xe, gy + 34, 'pencil', 1.3, '5 5')}${tx(xe, 50, 'x = 0', { anchor: 'middle', size: 19, color: 'pencil' })}`);
            body += part(id, 'spring', coil(wx, bx, cy, 10, 11));
            const blk = car
                ? `${box(bx, by, bw, bh)}${ball(bx + 22, gy - 11, 11, 'var(--pencil)')}${ball(bx + bw - 22, gy - 11, 11, 'var(--pencil)')}`
                : box(bx, by, bw, bh);
            body += part(id, 'block', `${blk}${tx(bx + bw / 2, cy + 8, 'm', { anchor: 'middle', size: 22 })}`);
            if (Math.abs(p.x) > 1e-9) {
                body += part(id, 'displacement', `${arr(id, xe, gy + 26, bx, gy + 26, 'v', 2.2)}${tx((xe + bx) / 2, gy + 52, p.values === false ? 'x' : `x = ${fmt(p.x, 'm')}`, { anchor: 'middle', color: 'v', size: 20 })}`);
            }
            const Fs = -p.k * p.x, top = by - 18;
            if (forces.includes('spring') && Math.abs(Fs) > 1e-9) {
                const len = clamp(36 + Math.abs(Fs) / (p.k * xm) * 90, 36, 130), dir = Fs > 0 ? 1 : -1, sx = bx + bw / 2;
                body += part(id, 'spring-force', `${arr(id, sx, top, sx + dir * len, top, 'a', 3)}${tx(sx + dir * len + dir * 6, top + 6, 'F_s', { anchor: dir > 0 ? 'start' : 'end', color: 'a', weight: 700, size: 21 })}`);
            }
            if (p.signs !== false && !forces.includes('normal')) {
                const msg = Math.abs(p.x) < 1e-9 ? ['x = 0', 'F_s = 0'] : p.x > 0 ? ['x is positive', 'F_s is negative'] : ['x is negative', 'F_s is positive'];
                body += tx(548, 40, msg[0], { anchor: 'end', size: 19, color: 'v' }) + tx(548, 62, msg[1], { anchor: 'end', size: 19, color: 'a' });
            }
            if (forces.includes('normal')) body += part(id, 'normal', `${arr(id, bx + bw / 2 - 18, by, bx + bw / 2 - 18, by - 52, 'ink', 2.4)}${tx(bx + bw / 2 - 24, by - 40, 'N', { anchor: 'end', weight: 700 })}`);
            if (forces.includes('weight')) body += part(id, 'weight', `${arr(id, bx + bw / 2, gy, bx + bw / 2, gy + 50, 'ink', 2.4)}${tx(bx + bw / 2 + 8, gy + 50, 'mg', {})}`);
            if (forces.includes('friction') && p.moving && p.moving !== 'none') {
                const d = p.moving === 'left' ? 1 : -1, fx = bx + (d > 0 ? bw : 0);
                body += part(id, 'friction', `${arr(id, fx, gy - 4, fx + d * 64, gy - 4, 'amber', 2.6)}${tx(fx + d * 70, gy, p.values === false || !p.mu ? 'μmg' : `μmg = ${fmt(p.mu * (p.m || 1) * (p.g || G), 'N')}`, { anchor: d > 0 ? 'start' : 'end', color: 'amber', size: 19 })}`);
            }
            if (p.moving && p.moving !== 'none') {
                const d = p.moving === 'left' ? -1 : 1, vx = bx + bw / 2;
                body += part(id, 'velocity', `${arr(id, vx - d * 20, by - 44, vx + d * 40, by - 44, 'v', 2.4)}${tx(vx + d * 46, by - 38, 'v', { anchor: d > 0 ? 'start' : 'end', color: 'v', size: 20 })}`);
            }
            return figure(id, 560, 270, body, label, key([['wall', 'rigid wall'], ['spring', 'spring'], ['block', car ? 'car' : 'block'], ['equilibrium', 'equilibrium position x = 0'],
                ['displacement', 'displacement x'], ['spring-force', 'spring force F_s'], ['normal', 'normal force N'], ['weight', 'weight mg'], ['friction', 'friction μmg'], ['velocity', 'velocity']]));
        }
    });

    /* ======================================================================
       Fig 5.7 (d)  F_s = −kx against x: the triangle's area is the spring's work
       ====================================================================== */
    reg('spring_work_graph', {
        title: 'Spring force against displacement: work done by the spring as a triangle area',
        use_when: 'F_s = −kx is a straight line through the origin; the work done by the spring from 0 to x_m is the triangle area −½kx_m²; the pulling force does +½kx_m².',
        params: {
            k: { type: 'number', required: true, min: 0.01, desc: 'N/m' },
            xm: { type: 'number', required: true, desc: 'final displacement x_m, m (negative for compression)' },
            x_lim: { type: 'number', min: 0.01, desc: 'half-width of the x axis (default 1.4 |x_m|)' },
            values: VALUES
        },
        parts: 'line, area, xm',
        example: { k: 200, xm: 0.4 },
        controls(p) {
            const L = p.x_lim || Math.max(0.2, Math.abs(p.xm) * 1.4);
            return [{ param: 'xm', label: 'x_m', min: +(-L / 1.1).toFixed(2), max: +(L / 1.1).toFixed(2), step: +(L / 30).toFixed(3), unit: 'm' },
                { param: 'k', label: 'k', min: 10, max: 1000, step: 10, unit: 'N/m' }];
        },
        readout(p) {
            const w = 0.5 * p.k * p.xm * p.xm;
            return [['spring force at x_m (−kx_m)', fmt(-p.k * p.xm, 'N')], ['work by the spring W_s = −½kx_m²', fmt(-w, 'J'), 'bad'], ['work by the pulling force = +½kx_m²', fmt(w, 'J'), 'good']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const L = p.x_lim || Math.max(0.2, Math.abs(p.xm) * 1.4), Fm = p.k * L;
            const fr = frame({ id, L: 60, R: 510, T: 34, B: 290, x0: -L, x1: L, y0: -Fm, y1: Fm, xLabel: 'x', yLabel: 'F_s' });
            const { X, Y, ax, ay } = fr;
            let body = part(id, 'area', `${shade([[X(0), Y(0)], [X(p.xm), Y(0)], [X(p.xm), Y(-p.k * p.xm)]], 'var(--fig-strip, rgba(120,128,140,.35))')}
                ${ln(X(p.xm), Y(0), X(p.xm), Y(-p.k * p.xm), 'pencil', 1.4)}
                ${tx(X(p.xm) + (p.xm > 0 ? 12 : -12), (Y(0) + Y(-p.k * p.xm)) / 2 + 8, 'Area = −½kx_m²', { anchor: p.xm > 0 ? 'start' : 'end', size: 20 })}`);
            body += part(id, 'line', `<g${R(id)}>${ln(X(-L), Y(p.k * L), X(L), Y(-p.k * L), 'v', 2.8)}</g>${tx(X(-L * 0.62), Y(p.k * L * 0.62) - 12, 'F_s = −kx', { color: 'v', size: 21, rotate: Math.atan2(Y(-p.k * L) - Y(p.k * L), X(L) - X(-L)) * 180 / Math.PI })}`);
            body += part(id, 'xm', `${tx(X(p.xm) + (p.xm > 0 ? 6 : -6), ax - 8, p.values === false ? 'x_m' : `x_m = ${fmt(p.xm, 'm')}`, { anchor: p.xm > 0 ? 'start' : 'end', size: 19 })}
                ${tx(X(p.xm) + (p.xm > 0 ? 6 : -6), Y(-p.k * p.xm) + (p.xm > 0 ? 22 : -10), 'A', { anchor: p.xm > 0 ? 'start' : 'end', size: 19, weight: 700 })}
                ${tx(X(p.xm) + (p.xm > 0 ? 6 : -6), ax + 24, 'B', { anchor: p.xm > 0 ? 'start' : 'end', size: 19, weight: 700 })}`);
            body += tx(ay - 8, ax + 22, 'O', { anchor: 'end', size: 19 });
            return figure(id, 560, 320, fr.body + body, label, key([['line', 'spring force line F_s = −kx'], ['area', 'shaded area = work done by the spring'], ['xm', 'final extension x_m']]));
        }
    });

    /* ======================================================================
       Fig 5.8  V = ½kx² and K = E − V between the turning points ±x_m
       ====================================================================== */
    reg('spring_energy', {
        title: 'Potential and kinetic energy of a block on a spring (parabolas), with E = K + V constant',
        use_when: 'Energy exchange in spring–mass oscillation: V = ½kx², K = ½k(x_m² − x²), E = ½kx_m²; speed is largest at x = 0; turning points at ±x_m.',
        params: {
            k: { type: 'number', required: true, min: 0.01 }, xm: { type: 'number', required: true, min: 0.001, desc: 'amplitude x_m, m' },
            x: { type: 'number', desc: 'mark a position x (between −x_m and x_m)' },
            m: { type: 'number', min: 0, desc: 'mass, kg (for the speed)' },
            values: VALUES
        },
        parts: 'potential, kinetic, total, marker, turning',
        example: { k: 200, xm: 0.3, x: 0.15, m: 2 },
        controls(p) {
            return [{ param: 'x', label: 'x', min: +(-p.xm).toFixed(3), max: +p.xm.toFixed(3), step: +(p.xm / 20).toFixed(4), unit: 'm' },
                { param: 'xm', label: 'x_m', min: 0.05, max: 1, step: 0.05, unit: 'm' }, { param: 'k', label: 'k', min: 10, max: 1000, step: 10, unit: 'N/m' }];
        },
        readout(p) {
            const E = 0.5 * p.k * p.xm * p.xm, x = clamp(p.x != null ? p.x : 0, -p.xm, p.xm), V = 0.5 * p.k * x * x, K = E - V;
            const rows = [['E = ½kx_m²', fmt(E, 'J')], ['V = ½kx²', fmt(V, 'J')], ['K = E − V', fmt(K, 'J')]];
            if (p.m) rows.push(['speed √(2K/m)', fmt(Math.sqrt(2 * K / p.m), 'm/s')], ['top speed x_m√(k/m)', fmt(p.xm * Math.sqrt(p.k / p.m), 'm/s'), 'note']);
            return rows;
        },
        validate(p) { const e = checkParams(this.params, p); if (p.x != null && Math.abs(p.x) > p.xm + 1e-9) e.push('|x| must be ≤ xm'); return e; },
        render(p, id, label) {
            const E = 0.5 * p.k * p.xm * p.xm, lim = p.xm * 1.18;
            const fr = frame({ id, L: 50, R: 510, T: 40, B: 280, x0: -lim, x1: lim, y0: 0, y1: E * 1.12, xLabel: 'x', yLabel: 'Energy' });
            const { X, Y, ax } = fr;
            const V = [], K = [];
            for (let k = 0; k <= 120; k++) {
                const x = -lim + 2 * lim * k / 120, v = 0.5 * p.k * x * x;
                if (v <= E * 1.12) V.push([X(x), Y(v)]);
                if (Math.abs(x) <= p.xm) K.push([X(x), Y(E - v)]);
            }
            K.unshift([X(-p.xm), Y(0)]); K.push([X(p.xm), Y(0)]);
            let body = part(id, 'total', `${ln(X(-lim), Y(E), X(lim), Y(E), 'green', 2.2)}${tx(X(p.xm * 0.3), Y(E) - 10, 'E = K + V', { color: 'green', size: 20, weight: 700 })}`);
            body += part(id, 'potential', `<g${R(id)}>${poly(V, 'amber', 2.8)}</g>${tx(X(p.xm * 0.92) + 8, Y(0.5 * p.k * (p.xm * 0.92) ** 2) + 30, 'V = ½kx²', { color: 'amber', size: 20 })}`);
            body += part(id, 'kinetic', `<g${R(id)}>${poly(K, 'v', 2.8)}</g>${tx(X(-p.xm * 0.5) - 8, Y(E - 0.5 * p.k * (p.xm * 0.5) ** 2) - 8, 'K', { anchor: 'end', color: 'v', size: 22, weight: 700 })}`);
            body += part(id, 'turning', `${ln(X(-p.xm), ax, X(-p.xm), ax + 6, 'ink', 1.4)}${ln(X(p.xm), ax, X(p.xm), ax + 6, 'ink', 1.4)}
                ${tx(X(-p.xm), ax + 24, '−x_m', { anchor: 'middle', size: 19 })}${tx(X(p.xm), ax + 24, 'x_m', { anchor: 'middle', size: 19 })}${tx(X(0), ax + 24, '0', { anchor: 'middle', size: 19 })}`);
            if (p.x != null) {
                const x = clamp(p.x, -p.xm, p.xm), v = 0.5 * p.k * x * x;
                body += part(id, 'marker', `${ln(X(x), ax, X(x), Y(E), 'pencil', 1.4, '4 4')}${ball(X(x), Y(v), 5, 'var(--amber)')}${ball(X(x), Y(E - v), 5, 'var(--fig-v)')}
                    ${tx(X(x), ax + 46, p.values === false ? 'x' : `x = ${fmt(x, 'm')}`, { anchor: 'middle', size: 18, color: 'pencil' })}`);
            }
            return figure(id, 560, 340, fr.body + body, label, key([['potential', 'potential energy V = ½kx²'], ['kinetic', 'kinetic energy K'], ['total', 'total energy E = K + V'],
                ['marker', 'the block at position x'], ['turning', 'turning points ±x_m']]));
        }
    });

    /* ======================================================================
       Fig 5.10  m₁ hits m₂ at rest and both fly off at angles (elastic: computed)
       ====================================================================== */
    function elastic2d(p) {
        const m1 = p.m1, m2 = p.m2, u = p.v1i;
        const tmax = m1 > m2 ? Math.asin(m2 / m1) * 180 / Math.PI : 90;
        const th1 = clamp(p.theta1, 0, Math.min(tmax, 90) - 1e-6), t = deg(th1);
        const disc = Math.max(0, m2 * m2 - m1 * m1 * Math.sin(t) ** 2);
        const v1f = u * (m1 * Math.cos(t) + Math.sqrt(disc)) / (m1 + m2);
        const px = m1 * u - m1 * v1f * Math.cos(t), py = m1 * v1f * Math.sin(t);       // m₂'s momentum after
        const v2f = Math.hypot(px, py) / m2, th2 = Math.atan2(py, px) * 180 / Math.PI;
        return { th1, th2, v1f, v2f, tmax, limited: th1 < p.theta1 - 1e-6 };
    }
    reg('collision_2d', {
        title: 'Collision in two dimensions: m₁ strikes m₂ at rest and both fly off at angles',
        use_when: 'Oblique collisions: momentum conserved along x and y; elastic case (kinetic energy also conserved); equal masses fly off at 90° to each other.',
        params: {
            m1: { type: 'number', required: true, min: 0.01 }, m2: { type: 'number', required: true, min: 0.01 },
            v1i: { type: 'number', required: true, min: 0, desc: 'speed of m₁ before, m/s' },
            theta1: { type: 'number', required: true, min: 0, max: 89, desc: 'angle of m₁ after, degrees above x' },
            mode: { type: 'string', enum: ['elastic', 'given'], desc: 'elastic: v₁f, v₂f and θ₂ follow from the values; given: use v1f, v2f, theta2' },
            v1f: { type: 'number', min: 0 }, v2f: { type: 'number', min: 0 }, theta2: { type: 'number', min: 0, max: 89 },
            values: VALUES
        },
        parts: 'm1-before, m2-before, m1-after, m2-after, angle-1, angle-2',
        example: { m1: 1, m2: 1, v1i: 4, theta1: 37 },
        controls(p) {
            return [{ param: 'theta1', label: 'θ₁', min: 0, max: 89, step: 1, unit: '°' }, { param: 'm1', label: 'm₁', min: 0.5, max: 5, step: 0.5, unit: 'kg' },
                { param: 'm2', label: 'm₂', min: 0.5, max: 5, step: 0.5, unit: 'kg' }, { param: 'v1i', label: 'v₁ᵢ', min: 1, max: 10, step: 0.5, unit: 'm/s' }];
        },
        readout(p) {
            const s = p.mode === 'given' ? { th1: p.theta1, th2: p.theta2, v1f: p.v1f, v2f: p.v2f } : elastic2d(p);
            const t1 = deg(s.th1), t2 = deg(s.th2);
            const rows = [['v₁f', fmt(s.v1f, 'm/s')], ['v₂f', fmt(s.v2f, 'm/s')], ['θ₂', fmt(s.th2, '°')], ['θ₁ + θ₂', fmt(s.th1 + s.th2, '°'), Math.abs(s.th1 + s.th2 - 90) < 0.5 ? 'note' : ''],
                ['p_x before → after', `${fmt(p.m1 * p.v1i)} → ${fmt(p.m1 * s.v1f * Math.cos(t1) + p.m2 * s.v2f * Math.cos(t2))} kg m/s`],
                ['p_y after (m₁ up, m₂ down)', `${fmt(p.m1 * s.v1f * Math.sin(t1))} − ${fmt(p.m2 * s.v2f * Math.sin(t2))} = ${fmt(p.m1 * s.v1f * Math.sin(t1) - p.m2 * s.v2f * Math.sin(t2))}`],
                ['K before → after', `${fmt(0.5 * p.m1 * p.v1i ** 2)} → ${fmt(0.5 * p.m1 * s.v1f ** 2 + 0.5 * p.m2 * s.v2f ** 2)} J`]];
            if (s.limited) rows.push(['note', `for m₁ > m₂, θ₁ can be at most ${fmt(s.tmax)}°`, 'bad']);
            return rows;
        },
        validate(p) {
            const e = checkParams(this.params, p);
            if (p.mode === 'given' && [p.v1f, p.v2f, p.theta2].some(v => typeof v !== 'number')) e.push('mode "given" needs v1f, v2f and theta2');
            return e;
        },
        render(p, id, label) {
            const s = p.mode === 'given' ? { th1: p.theta1, th2: p.theta2, v1f: p.v1f, v2f: p.v2f } : elastic2d(p);
            const ox = 290, oy = 170, vmax = Math.max(p.v1i, s.v1f, s.v2f, 0.1), L = v => 50 + 120 * v / vmax;
            const rb = m => 8 + 7 * Math.cbrt(m / Math.max(p.m1, p.m2));
            const r1 = rb(p.m1), r2 = rb(p.m2), t1 = deg(s.th1), t2 = deg(s.th2);
            let body = `${ln(30, oy, 540, oy, 'pencil', 1.4)}${arr(id, 520, oy, 545, oy, 'pencil', 1.4)}${tx(545, oy + 24, 'x', { anchor: 'end', size: 19, color: 'pencil' })}
                ${ln(ox, 300, ox, 30, 'pencil', 1.4)}${arr(id, ox, 50, ox, 26, 'pencil', 1.4)}${tx(ox + 8, 34, 'y', { size: 19, color: 'pencil' })}`;
            const p1 = [ox + L(s.v1f) * Math.cos(t1), oy - L(s.v1f) * Math.sin(t1)], p2 = [ox + L(s.v2f) * Math.cos(t2), oy + L(s.v2f) * Math.sin(t2)];
            body += part(id, 'm1-before', `${ball(70, oy, r1)}${arr(id, 70 + r1 + 4, oy, 70 + r1 + 4 + L(p.v1i) * 0.6, oy, 'v', 2.6)}
                ${tx(70, oy - r1 - 26, given(p, 'v_1i', p.v1i, 'm/s'), { color: 'v', size: 19 })}${tx(70, oy + r1 + 24, p.values === false ? 'm_1' : `m_1 = ${fmt(p.m1, 'kg')}`, { anchor: 'middle', size: 19 })}`);
            body += part(id, 'm2-before', `${ball(ox, oy, r2, 'var(--pencil)')}${tx(ox - 10, oy + r2 + 22, p.values === false ? 'm_2' : `m_2 = ${fmt(p.m2, 'kg')}`, { anchor: 'end', size: 19 })}`);
            body += part(id, 'm1-after', `${ln(ox, oy, p1[0], p1[1], 'v', 1.6, '7 5')}${ball(p1[0], p1[1], r1)}${arr(id, p1[0] + (r1 + 3) * Math.cos(t1), p1[1] - (r1 + 3) * Math.sin(t1), p1[0] + (r1 + 34) * Math.cos(t1), p1[1] - (r1 + 34) * Math.sin(t1), 'v', 2.4)}
                ${tx(p1[0] + (r1 + 40) * Math.cos(t1), p1[1] - (r1 + 40) * Math.sin(t1) - 4, 'v_1f', { color: 'v', size: 20 })}${tx(p1[0] - 6, p1[1] - r1 - 8, 'm_1', { anchor: 'end', size: 19 })}`);
            body += part(id, 'm2-after', `${ln(ox, oy, p2[0], p2[1], 'pencil', 1.6, '7 5')}${ball(p2[0], p2[1], r2, 'var(--pencil)')}${arr(id, p2[0] + (r2 + 3) * Math.cos(t2), p2[1] + (r2 + 3) * Math.sin(t2), p2[0] + (r2 + 34) * Math.cos(t2), p2[1] + (r2 + 34) * Math.sin(t2), 'pencil', 2.4)}
                ${tx(p2[0] + (r2 + 40) * Math.cos(t2), p2[1] + (r2 + 40) * Math.sin(t2) + 14, 'v_2f', { color: 'pencil', size: 20 })}${tx(p2[0] - 6, p2[1] + r2 + 20, 'm_2', { anchor: 'end', size: 19 })}`);
            if (s.th1 > 1) body += part(id, 'angle-1', `${arc(ox, oy, 42, 0, s.th1)}${tx(ox + 50 * Math.cos(t1 / 2) + 4, oy - 50 * Math.sin(t1 / 2) + 6, p.values === false ? 'θ_1' : `θ_1 = ${num(s.th1, 0)}°`, { size: 18 })}`);
            if (s.th2 > 1) body += part(id, 'angle-2', `${arc(ox, oy, 54, -s.th2, 0)}${tx(ox + 62 * Math.cos(t2 / 2) + 4, oy + 62 * Math.sin(t2 / 2) + 10, 'θ_2', { size: 18 })}`);
            body += tx(30, 30, 'before: m₂ at rest', { size: 18, color: 'pencil' });
            return figure(id, 560, 330, body, label, key([['m1-before', 'm₁ moving in with v₁ᵢ'], ['m2-before', 'm₂ at rest'], ['m1-after', 'm₁ after the collision'], ['m2-after', 'm₂ after the collision'],
                ['angle-1', 'angle θ₁'], ['angle-2', 'angle θ₂']]));
        }
    });

    /* ======================================================================
       Collision in one dimension: before and after (elastic or perfectly inelastic)
       ====================================================================== */
    function oneD(p) {
        const { m1, m2 } = p, u1 = p.u1, u2 = p.u2 || 0, P = m1 * u1 + m2 * u2;
        if (p.type === 'perfectly_inelastic') { const v = P / (m1 + m2); return { v1: v, v2: v, stuck: true }; }
        return { v1: ((m1 - m2) * u1 + 2 * m2 * u2) / (m1 + m2), v2: ((m2 - m1) * u2 + 2 * m1 * u1) / (m1 + m2), stuck: false };
    }
    reg('collision_1d', {
        title: 'Collision in one dimension: velocities before and after',
        use_when: 'Head-on collisions: momentum always conserved; elastic (kinetic energy also conserved, v₁ = (m₁ − m₂)u₁/(m₁ + m₂), v₂ = 2m₁u₁/(m₁ + m₂)) or perfectly inelastic (they stick, kinetic energy lost).',
        params: {
            m1: { type: 'number', required: true, min: 0.01 }, m2: { type: 'number', required: true, min: 0.01 },
            u1: { type: 'number', required: true, desc: 'velocity of m₁ before, m/s (+ to the right)' }, u2: { type: 'number', desc: 'velocity of m₂ before (default 0)' },
            type: { type: 'string', enum: ['elastic', 'perfectly_inelastic'], desc: 'default elastic' },
            values: VALUES
        },
        parts: 'before, after, m1, m2',
        example: { m1: 2, m2: 1, u1: 3, u2: 0, type: 'elastic' },
        controls: [{ param: 'm1', label: 'm₁', min: 0.5, max: 10, step: 0.5, unit: 'kg' }, { param: 'm2', label: 'm₂', min: 0.5, max: 10, step: 0.5, unit: 'kg' },
            { param: 'u1', label: 'u₁', min: -10, max: 10, step: 0.5, unit: 'm/s' }, { param: 'u2', label: 'u₂', min: -10, max: 10, step: 0.5, unit: 'm/s' }],
        readout(p) {
            const s = oneD(p), u2 = p.u2 || 0, Kb = 0.5 * p.m1 * p.u1 ** 2 + 0.5 * p.m2 * u2 ** 2, Ka = 0.5 * p.m1 * s.v1 ** 2 + 0.5 * p.m2 * s.v2 ** 2;
            return [[s.stuck ? 'common velocity v' : 'v₁ after', fmt(s.v1, 'm/s')], ...(s.stuck ? [] : [['v₂ after', fmt(s.v2, 'm/s')]]),
                ['momentum before → after', `${fmt(p.m1 * p.u1 + p.m2 * u2)} → ${fmt(p.m1 * s.v1 + p.m2 * s.v2)} kg m/s`, 'good'],
                ['kinetic energy before → after', `${fmt(Kb)} → ${fmt(Ka)} J`], ['kinetic energy lost', fmt(Kb - Ka, 'J'), Kb - Ka > 1e-9 ? 'bad' : 'good']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const s = oneD(p), u2 = p.u2 || 0, vmax = Math.max(Math.abs(p.u1), Math.abs(u2), Math.abs(s.v1), Math.abs(s.v2), 0.1);
            const rb = m => 12 + 9 * Math.cbrt(m / Math.max(p.m1, p.m2)), r1 = rb(p.m1), r2 = rb(p.m2);
            const vArrow = (x, y, v, c, lbl) => Math.abs(v) < 1e-9 ? tx(x, y - 30, lbl.includes('=') ? lbl : `${lbl} = 0`, { anchor: 'middle', color: c, size: 18 })
                : `${arr(id, x, y - 30, x + Math.sign(v) * (18 + 70 * Math.abs(v) / vmax), y - 30, c, 2.4)}${tx(x, y - 42, lbl, { anchor: 'middle', color: c, size: 18 })}`;
            const row = (y, cap, x1, x2, v1, v2, l1, l2, stuck) => `${tx(20, y - 56, cap, { size: 20, weight: 700 })}${ln(20, y + 24, 540, y + 24, 'pencil', 1.4)}
                ${ball(x1, y + 24 - r1, r1)}${tx(x1, y + 30 - r1, '1', { anchor: 'middle', size: 16, color: 'ink' })}
                ${ball(x2, y + 24 - r2, r2, 'var(--pencil)')}${tx(x2, y + 30 - r2, '2', { anchor: 'middle', size: 16 })}
                ${stuck ? vArrow((x1 + x2) / 2, y + 24 - Math.max(r1, r2), v1, 'v', l1) : vArrow(x1, y + 24 - r1, v1, 'v', l1) + vArrow(x2, y + 24 - r2, v2, 'pencil', l2)}`;
            const u1l = p.values === false ? 'u_1' : `u_1 = ${fmt(p.u1, 'm/s')}`, u2l = p.values === false ? 'u_2' : `u_2 = ${fmt(u2, 'm/s')}`;
            let body = part(id, 'before', row(100, 'Before', 170, 360, p.u1, u2, u1l, u2l, false));
            const gap = s.stuck ? r1 + r2 : r1 + r2 + 70;
            body += part(id, 'after', row(240, s.stuck ? 'After: they stick together' : 'After', 270 - gap / 2, 270 + gap / 2, s.v1, s.v2, s.stuck ? 'v' : 'v_1', 'v_2', s.stuck));
            body += tx(540, 30, p.values === false ? '' : `m₁ = ${fmt(p.m1, 'kg')}, m₂ = ${fmt(p.m2, 'kg')}`, { anchor: 'end', size: 18, color: 'pencil' });
            return figure(id, 560, 290, body, label, key([['before', 'before the collision'], ['after', 'after the collision']]));
        }
    });

    /* ======================================================================
       Fig 5.14  rows of balls with speeds (options for "which result is possible?")
       ====================================================================== */
    reg('ball_rows', {
        title: 'Rows of balls with their speeds (before, and possible results after)',
        use_when: 'Multiple-choice collision pictures: a starting arrangement and several "after" rows, each ball numbered, groups touching, speeds written under them.',
        params: {
            before: { type: 'object', required: true, desc: '{groups: [{balls: [{label, color}], speed: "V", moving: true}]} drawn on the left' },
            rows: { type: 'array', required: true, desc: '[{tag: "(i)", groups: [...]}] options drawn on the right, one per row' }
        },
        parts: 'before, row-1, row-2, …',
        example: { before: { groups: [{ balls: [{ label: '1', color: 'v' }], speed: 'V', moving: true }, { balls: [{ label: '2', color: 'ink' }, { label: '3', color: 'sky' }] }] },
            rows: [{ tag: '(i)', groups: [{ balls: [{ label: '1', color: 'v' }], speed: 'V = 0' }, { balls: [{ label: '2', color: 'ink' }, { label: '3', color: 'sky' }], speed: 'V/2', moving: true }] },
                { tag: '(ii)', groups: [{ balls: [{ label: '1', color: 'v' }, { label: '2', color: 'ink' }], speed: 'V = 0' }, { balls: [{ label: '3', color: 'sky' }], speed: 'V', moving: true }] },
                { tag: '(iii)', groups: [{ balls: [{ label: '1', color: 'v' }, { label: '2', color: 'ink' }, { label: '3', color: 'sky' }], speed: 'V/3', moving: true }] }] },
        validate(p) { const e = checkParams(this.params, p); if (!(p.rows || []).length) e.push('rows needs at least one row'); return e; },
        render(p, id, label) {
            const rH = 92, H = Math.max(160, p.rows.length * rH + 40), r = 12;
            const fill = c => c === 'ink' ? 'var(--ink)' : c === 'sky' ? 'var(--fig-sky, #8FC9F2)' : c === 'v' ? 'var(--fig-v)' : cvar(c);
            const group = (x, y, g) => {
                let s = '', bx = x;
                g.balls.forEach((b, i) => { s += ball(bx, y, r, fill(b.color || 'v')) + tx(bx, y - r - 6, b.label, { anchor: 'middle', size: 18 }); bx += 2 * r; });
                const cx = x + (g.balls.length - 1) * r;
                if (g.moving) s += `${ln(cx - 16, y + r + 12, cx + 14, y + r + 12, 'ink', 1.6, '4 3')}${arr(id, cx + 10, y + r + 12, cx + 26, y + r + 12, 'ink', 1.8)}`;
                if (g.speed) s += tx(cx, y + r + (g.moving ? 34 : 24), g.speed, { anchor: 'middle', size: 18 });
                return { s, w: g.balls.length * 2 * r };
            };
            const lay = (x, y, gs) => { let s = '', cx = x; gs.forEach(g => { const o = group(cx, y, g); s += o.s; cx += o.w + 46; }); return s; };
            let body = part(id, 'before', lay(36, H / 2 - 10, p.before.groups || []));
            p.rows.forEach((row, i) => {
                const y = 40 + i * rH + 10;
                body += tx(222, y + 8, '⟹', { size: 34 });
                body += part(id, `row-${i + 1}`, `${lay(300, y, row.groups || [])}${row.tag ? tx(548, y + 6, row.tag, { anchor: 'end', size: 20 }) : ''}`);
            });
            return figure(id, 560, H, body, label, key([['before', 'before the collision'], ...p.rows.map((row, i) => [`row-${i + 1}`, `option ${row.tag || i + 1}`])]));
        }
    });

    /* ======================================================================
       Fig 5.11, 5.12  potential energy curve V(x), energy level E, where the particle can be
       ====================================================================== */
    function pieceFns(p) {
        const ps = p.pieces || [{ from: p.x_min, to: p.x_max, fn: p.fn }];
        return ps.map(q => ({ from: q.from, to: q.to, f: compileFn(String(q.fn)) }));
    }
    const pieceAt = (ps, x) => ps.find(q => x >= q.from - 1e-12 && x <= q.to + 1e-12);
    function allowed(p) {
        const ps = pieceFns(p), N = 2400, xs = [], ok = [];
        for (let k = 0; k <= N; k++) { const x = p.x_min + (p.x_max - p.x_min) * k / N, q = pieceAt(ps, x); xs.push(x); ok.push(q ? q.f(x) <= p.E + 1e-9 : false); }
        const runs = [];
        let a = null;
        ok.forEach((v, i) => { if (v && a == null) a = xs[i]; if ((!v || i === N) && a != null) { runs.push([a, v ? xs[i] : xs[i - 1]]); a = null; } });
        const vmin = Math.min(...xs.map(x => { const q = pieceAt(ps, x); return q ? q.f(x) : Infinity; }));
        return { runs, vmin };
    }
    reg('potential_curve', {
        title: 'Potential energy curve V(x) with a total energy level E',
        use_when: 'Where a particle of total energy E can and cannot be (K = E − V ≥ 0), turning points, the least energy needed; step, well and parabolic (½kx²) potentials.',
        params: {
            fn: { type: 'string', desc: 'V(x) as one formula (use pieces for steps)' },
            pieces: { type: 'array', desc: '[{from, to, fn}] in order of x; fn may be a number for a flat step' },
            x_min: { type: 'number', required: true }, x_max: { type: 'number', required: true },
            y_min: { type: 'number', required: true }, y_max: { type: 'number', required: true },
            E: { type: 'number', required: true, desc: 'total energy' },
            forbidden: { type: 'boolean', desc: 'shade where V > E (default true)' },
            x_ticks: { type: 'array', desc: 'numbers or {at, label}' }, y_ticks: { type: 'array', desc: 'numbers or {at, label}' },
            x_label: { type: 'string' }, y_label: { type: 'string' }, unit: { type: 'string' }
        },
        parts: 'curve, energy, forbidden, turning',
        example: { fn: '0.25*x^2', x_min: -3, x_max: 3, y_min: 0, y_max: 2, E: 1, x_ticks: [-2, 2], y_label: 'V(x)', unit: 'J' },
        controls(p) { return [{ param: 'E', label: 'E', min: p.y_min, max: p.y_max, step: +((p.y_max - p.y_min) / 50).toFixed(3), unit: p.unit || '' }]; },
        readout(p) {
            const { runs, vmin } = allowed(p), u = p.unit ? ` ${p.unit}` : '';
            const iv = runs.map(([a, b]) => `${fmt(a)} ≤ x ≤ ${fmt(b)}`).join(';  ');
            return [['can be found in', runs.length ? iv : 'nowhere: E is below V everywhere', runs.length ? 'good' : 'bad'],
                ['least E needed (lowest V)', `${fmt(vmin)}${u}`], ['K = E − V', 'never negative where it can be', 'note']];
        },
        validate(p) {
            const e = checkParams(this.params, p);
            if (!p.fn && !(p.pieces || []).length) e.push('give fn or pieces');
            try { pieceFns(p); } catch (err) { e.push(err.message); }
            return e;
        },
        render(p, id, label) {
            const fr = frame({ id, L: 80, R: 516, T: 36, B: 270, x0: p.x_min, x1: p.x_max, y0: p.y_min, y1: p.y_max, xLabel: p.x_label || 'x', yLabel: p.y_label || 'V(x)',
                xTicks: p.x_ticks || [], yTicks: p.y_ticks || [] });
            const { X, Y, ax, ay } = fr, ps = pieceFns(p), clipY = v => clamp(v, p.y_min, p.y_max);
            let curve = '', prevEnd = null;
            ps.forEach(q => {
                const pts = [];
                for (let k = 0; k <= 100; k++) { const x = q.from + (q.to - q.from) * k / 100; pts.push([X(x), Y(clipY(q.f(x)))]); }
                if (prevEnd && Math.abs(prevEnd[1] - pts[0][1]) > 0.5) curve += ln(pts[0][0], prevEnd[1], pts[0][0], pts[0][1], 'v', 2.6);
                curve += poly(pts, 'v', 2.6);
                prevEnd = pts[pts.length - 1];
            });
            let body = '';
            if (p.forbidden !== false) {
                const { runs } = allowed(p);
                let bands = '', a = p.x_min;
                runs.forEach(([s, e]) => { if (s > a + 1e-9) bands += `<rect x="${num(X(a), 1)}" y="${fr.ax > 270 ? 36 : 36}" width="${num(X(s) - X(a), 1)}" height="${num(270 - 36, 1)}" style="fill:var(--fig-neg)" opacity=".55"/>`; a = e; });
                if (a < p.x_max - 1e-9) bands += `<rect x="${num(X(a), 1)}" y="36" width="${num(X(p.x_max) - X(a), 1)}" height="234" style="fill:var(--fig-neg)" opacity=".55"/>`;
                body += part(id, 'forbidden', bands);
                body += part(id, 'turning', runs.flatMap(([s, e]) => [s, e]).filter(x => x > p.x_min + 1e-6 && x < p.x_max - 1e-6)
                    .map(x => `${ln(X(x), Y(p.E), X(x), ax, 'pencil', 1.3, '4 4')}${ball(X(x), Y(p.E), 4.5, 'var(--amber)')}`).join(''));
            }
            body += part(id, 'curve', `<g${R(id)}>${curve}</g>`);
            body += part(id, 'energy', `${ln(X(p.x_min), Y(p.E), X(p.x_max), Y(p.E), 'amber', 2, '8 5')}
                <path d="M${num(ay - 6, 1)},${num(Y(p.E) - 6, 1)} l12,12 m0,-12 l-12,12" style="stroke:var(--ink)" stroke-width="2"/>${tx(ay - 12, Y(p.E) + 6, 'E', { anchor: 'end', size: 21, weight: 700 })}`);
            return figure(id, 560, 310, fr.body + body, label, key([['curve', 'potential energy V(x)'], ['energy', 'total energy E'], ['forbidden', 'region where V > E (particle cannot be there)'], ['turning', 'turning points (V = E)']]));
        }
    });

    /* ======================================================================
       Fig 5.13  carrying a load across vs pulling it up over a pulley
       ====================================================================== */
    function person(x, gy, facing = -1, pose = 'carry') {
        // a simple drawn figure: head, body, arms for the pose, walking legs; facing −1 = left
        const hip = [x, gy - 62], neck = [x, gy - 112], head = [x, gy - 126];
        const f = facing;
        let arms;
        if (pose === 'stand') arms = `M${neck[0]},${neck[1] + 8} L${x - 12},${gy - 70} M${neck[0]},${neck[1] + 8} L${x + 12},${gy - 70}`;
        else if (pose === 'carry') arms = `M${neck[0]},${neck[1] + 8} L${x + f * 18},${gy - 92} L${x + f * 34},${gy - 98} M${neck[0]},${neck[1] + 8} L${x + f * 10},${gy - 86} L${x + f * 30},${gy - 92}`;
        else arms = `M${neck[0]},${neck[1] + 8} L${x - f * 20},${gy - 106} L${x - f * 40},${gy - 112} M${neck[0]},${neck[1] + 8} L${x - f * 14},${gy - 98} L${x - f * 38},${gy - 106}`;
        const lean = pose === 'pull' ? f * -8 : 0;
        return `<g style="fill:none;stroke:var(--ink)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" transform="rotate(${lean} ${hip[0]} ${hip[1]})">
            <circle cx="${head[0]}" cy="${head[1]}" r="11" style="fill:var(--paper)"/>
            <path d="M${neck[0]},${neck[1]} L${hip[0]},${hip[1]}"/><path d="${arms}"/>
            <path d="M${hip[0]},${hip[1]} L${x + f * 18},${gy - 30} L${x + f * 26},${gy} M${hip[0]},${hip[1]} L${x - f * 10},${gy - 30} L${x - f * 22},${gy - 2}"/></g>`;
    }
    reg('carry_vs_pull', {
        title: 'Carrying a load horizontally vs pulling it up with a rope over a pulley',
        use_when: 'Work is zero when the force is perpendicular to the displacement (carrying a load across level ground); work = mgh when the load is raised.',
        params: {
            m: { type: 'number', required: true, min: 0, desc: 'mass of the load, kg' },
            d: { type: 'number', required: true, min: 0, desc: 'distance walked, m' },
            g: { type: 'number', min: 0.1 }, values: VALUES
        },
        parts: 'carry, carry-force, carry-displacement, pull, rope, pulley, load-rise',
        example: { m: 15, d: 2 },
        controls: [{ param: 'm', label: 'm', min: 1, max: 30, step: 1, unit: 'kg' }, { param: 'd', label: 'd', min: 0.5, max: 5, step: 0.5, unit: 'm' }],
        readout(p) {
            const g = p.g || G;
            return [['(i) force on the load (up) · displacement (across)', 'θ = 90°, so W = 0', 'note'], ['(ii) the load rises by d: W = mgd', fmt(p.m * g * p.d, 'J'), 'good']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const gy = 250;
            let body = ground(10, 270, gy) + ground(300, 550, gy);
            // (i) carrying across
            body += part(id, 'carry', `${person(150, gy, -1, 'carry')}${box(96, gy - 120, 30, 28, 'var(--fig-v)')}${tx(80, gy - 128, p.values === false ? 'm' : `${fmt(p.m)} kg`, { anchor: 'end', size: 18 })}`);
            body += part(id, 'carry-force', `${arr(id, 111, gy - 124, 111, gy - 168, 'a', 2.4)}${tx(118, gy - 160, 'force on load', { color: 'a', size: 17 })}`);
            body += part(id, 'carry-displacement', `${arr(id, 200, gy + 26, 70, gy + 26, 'v', 2.4)}${tx(135, gy + 48, p.values === false ? 'displacement d' : `d = ${fmt(p.d, 'm')}`, { anchor: 'middle', color: 'v', size: 18 })}`);
            body += tx(140, 26, '(i)', { anchor: 'middle', size: 21 });
            // (ii) pulling over a pulley on a wall
            const wx = 470, py = 70;
            body += `<rect x="${wx - 32}" y="${py + 14}" width="40" height="${gy - py - 14}" style="fill:var(--fig-brick, rgba(66,120,190,.18));stroke:var(--ink)" stroke-width="1.6"/>`;
            for (let y = py + 30; y < gy; y += 18) body += ln(wx - 32, y, wx + 8, y, 'pencil', 0.8);
            body += part(id, 'pulley', `${ball(wx + 14, py, 13, 'var(--paper)')}${ball(wx + 14, py, 3, 'var(--ink)')}${ln(wx + 8, py + 14, wx + 2, py + 22, 'ink', 2)}`);
            body += part(id, 'pull', person(355, gy, -1, 'pull'));
            body += part(id, 'rope', `${ln(395, gy - 108, wx + 14, py - 13, 'ink', 1.6)}${ln(wx + 27, py, wx + 27, py + 104, 'ink', 1.6)}`);
            body += part(id, 'load-rise', `${box(wx + 14, py + 104, 28, 28, 'var(--fig-v)')}${arr(id, wx + 52, py + 150, wx + 52, py + 110, 'v', 2.2)}${tx(wx + 30, py + 154, p.values === false ? 'rises d' : `rises ${fmt(p.d, 'm')}`, { color: 'v', size: 17, anchor: 'middle' })}
                ${arr(id, 400, gy + 26, 330, gy + 26, 'v', 2.2)}${tx(365, gy + 48, 'walks d', { anchor: 'middle', color: 'v', size: 18 })}`);
            body += tx(420, 26, '(ii)', { anchor: 'middle', size: 21 });
            return figure(id, 560, 310, body, label, key([['carry', 'man carrying the load'], ['carry-force', 'upward force on the load'], ['carry-displacement', 'horizontal displacement'],
                ['pull', 'man pulling the rope'], ['rope', 'rope'], ['pulley', 'pulley'], ['load-rise', 'load rising']]));
        }
    });

    /* ======================================================================
       Fig 5.15  pendulum bob released from an angle (may hit a bob at rest)
       ====================================================================== */
    reg('pendulum', {
        title: 'Pendulum bob released from an angle θ: height fallen h = L(1 − cos θ)',
        use_when: 'Speed at the lowest point √(2gL(1 − cos θ)); energy lost to air; a bob hitting an identical bob at rest (elastic: they exchange velocities).',
        params: {
            L: { type: 'number', required: true, min: 0.05, desc: 'm' }, theta: { type: 'number', required: true, min: 1, max: 90, desc: 'release angle from the vertical, degrees' },
            bob_b: { type: 'boolean', desc: 'a second bob B at rest at the bottom, on a table' },
            loss: { type: 'number', min: 0, max: 100, desc: 'per cent of the energy lost on the way down' },
            g: { type: 'number', min: 0.1 }, values: VALUES
        },
        parts: 'string, bob-a, bob-b, angle, height, path',
        example: { L: 1.5, theta: 30, bob_b: true },
        controls: [{ param: 'theta', label: 'θ', min: 5, max: 90, step: 5, unit: '°' }, { param: 'L', label: 'L', min: 0.5, max: 3, step: 0.1, unit: 'm' },
            { param: 'loss', label: 'energy lost', min: 0, max: 50, step: 5, unit: '%' }],
        readout(p) {
            const g = p.g || G, h = p.L * (1 - Math.cos(deg(p.theta))), v = Math.sqrt(2 * g * h * (1 - (p.loss || 0) / 100));
            const rows = [['h = L(1 − cos θ)', fmt(h, 'm')], ['speed at the bottom', fmt(v, 'm/s')]];
            if (p.bob_b) rows.push(['after an elastic hit (equal masses)', 'A stops, B moves off with that speed', 'note'], ['height A rises after the hit', '0 m', 'note']);
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const px = 270, py = 40, Lp = 210, t = deg(p.theta), A = [px + Lp * Math.sin(t), py + Lp * Math.cos(t)], bot = [px, py + Lp];
            let body = ceiling(180, 360, py);
            body += ln(px, py, px, bot[1] + 10, 'pencil', 1.3, '5 5');
            const path = [];
            for (let k = 0; k <= 40; k++) { const a = t * k / 40; path.push([px + Lp * Math.sin(a), py + Lp * Math.cos(a)]); }
            body += part(id, 'path', poly(path, 'pencil', 1.4, true) + arr(id, path[6][0], path[6][1], path[3][0], path[3][1], 'pencil', 1.4));
            body += part(id, 'angle', `${arc(px, py, 40, -90, -90 + p.theta)}${tx(px + 46 * Math.sin(t / 2) + 2, py + 46 * Math.cos(t / 2) + 6, p.values === false ? 'θ' : `${num(p.theta, 0)}°`, { size: 18 })}`);
            body += part(id, 'string', `${ln(px, py, A[0], A[1], 'v', 2)}${tx((px + A[0]) / 2 + 10, (py + A[1]) / 2, given(p, 'L', p.L, 'm'), { size: 19 })}`);
            body += part(id, 'bob-a', `${ball(A[0], A[1], 11)}${tx(A[0] + 16, A[1] - 6, 'A', { size: 21, weight: 700 })}`);
            body += part(id, 'height', `${ln(A[0], A[1], 470, A[1], 'pencil', 1.2, '3 4')}${ln(bot[0] + 14, bot[1], 470, bot[1], 'pencil', 1.2, '3 4')}${dim(id, 462, A[1], 462, bot[1], 'amber')}
                ${tx(470, (A[1] + bot[1]) / 2 + 6, 'h', { color: 'amber', size: 21, weight: 700 })}`);
            if (p.bob_b) body += part(id, 'bob-b', `${ground(160, 420, bot[1] + 11)}${ball(bot[0], bot[1], 11, 'var(--pencil)')}${tx(bot[0] - 16, bot[1] - 8, 'B', { anchor: 'end', size: 21, weight: 700 })}`);
            return figure(id, 560, 300, body, label, key([['string', 'string of length L'], ['bob-a', 'bob A'], ['bob-b', 'bob B at rest'], ['angle', 'release angle θ'], ['height', 'height h it falls'], ['path', 'path of bob A']]));
        }
    });

    /* ======================================================================
       extra: energy bar chart for several moments (K, U and heat lost)
       ====================================================================== */
    reg('energy_bars', {
        title: 'Energy bar chart: kinetic, potential and heat at several moments',
        use_when: 'Showing where the energy is at each stage of a motion (top, middle, bottom; before and after a collision); conservation and losses to friction.',
        params: {
            states: { type: 'array', required: true, desc: '[{label, K, U, Q}] energies at each moment (Q = heat or work lost to friction)' },
            unit: { type: 'string', desc: 'default J' }, values: VALUES
        },
        parts: 'kinetic, potential, heat, state-1, state-2, …',
        example: { states: [{ label: 'top', K: 0, U: 100 }, { label: 'halfway', K: 45, U: 50, Q: 5 }, { label: 'bottom', K: 90, U: 0, Q: 10 }] },
        controls: [],
        readout(p) { return p.states.map(s => [`${s.label}: K + U + heat`, fmt((s.K || 0) + (s.U || 0) + (s.Q || 0), p.unit || 'J')]); },
        validate(p) {
            const e = checkParams(this.params, p);
            (p.states || []).forEach((s, i) => ['K', 'U', 'Q'].forEach(k => { if (s[k] != null && !(s[k] >= 0)) e.push(`states[${i}].${k} must be ≥ 0`); }));
            if (!(p.states || []).length || p.states.length > 6) e.push('give 1–6 states');
            return e;
        },
        render(p, id, label) {
            const n = p.states.length, max = Math.max(...p.states.map(s => (s.K || 0) + (s.U || 0) + (s.Q || 0)), 1e-9);
            const B = 250, Hb = 190, slot = 440 / n, bw = Math.min(70, slot * 0.55);
            let body = ln(70, B, 530, B, 'ink', 2), K = '', U = '', Q = '';
            p.states.forEach((s, i) => {
                const x = 80 + slot * i + (slot - bw) / 2, hu = Hb * (s.U || 0) / max, hk = Hb * (s.K || 0) / max, hq = Hb * (s.Q || 0) / max;
                U += `<rect x="${num(x, 1)}" y="${num(B - hu, 1)}" width="${num(bw, 1)}" height="${num(hu, 1)}" style="fill:var(--amber)" opacity=".8"/>`;
                K += `<rect x="${num(x, 1)}" y="${num(B - hu - hk, 1)}" width="${num(bw, 1)}" height="${num(hk, 1)}" style="fill:var(--fig-v)" opacity=".7"/>`;
                if (hq) Q += `<rect x="${num(x, 1)}" y="${num(B - hu - hk - hq, 1)}" width="${num(bw, 1)}" height="${num(hq, 1)}" style="fill:var(--pencil)" opacity=".45"/>`;
                body += part(id, `state-${i + 1}`, `${tx(x + bw / 2, B + 24, s.label, { anchor: 'middle', size: 19 })}${p.values === false ? '' : tx(x + bw / 2, B - hu - hk - hq - 8, fmt((s.K || 0) + (s.U || 0) + (s.Q || 0)), { anchor: 'middle', size: 16, color: 'pencil' })}`);
            });
            body += part(id, 'potential', U) + part(id, 'kinetic', K) + part(id, 'heat', Q);
            body += `<rect x="80" y="20" width="14" height="14" style="fill:var(--amber)"/>${tx(100, 33, 'U potential', { size: 18 })}<rect x="210" y="20" width="14" height="14" style="fill:var(--fig-v)"/>${tx(230, 33, 'K kinetic', { size: 18 })}`
                + (p.states.some(s => s.Q) ? `<rect x="330" y="20" width="14" height="14" style="fill:var(--pencil)" opacity=".5"/>${tx(350, 33, 'heat (friction)', { size: 18 })}` : '');
            return figure(id, 560, 290, body, label, key([['kinetic', 'kinetic energy K'], ['potential', 'potential energy U'], ['heat', 'energy lost as heat'], ...p.states.map((s, i) => [`state-${i + 1}`, s.label])]));
        }
    });

    /* ======================================================================
       extra: block sliding down an incline: W_g = mgh whatever the angle
       ====================================================================== */
    reg('incline_energy', {
        title: 'Block sliding down an incline of height h: energy at the bottom',
        use_when: 'Work done by gravity depends only on the height (mgh), not on the slope or path (conservative force); with friction some energy is lost: W_f = −μmg cos θ · (h / sin θ).',
        params: {
            h: { type: 'number', required: true, min: 0.01, desc: 'height, m' }, theta: { type: 'number', required: true, min: 5, max: 85, desc: 'slope angle, degrees' },
            mu: { type: 'number', min: 0, desc: 'coefficient of kinetic friction (default 0)' }, m: { type: 'number', min: 0 }, g: { type: 'number', min: 0.1 }, values: VALUES
        },
        parts: 'incline, block, height, slope, angle',
        example: { h: 5, theta: 30, mu: 0, m: 2 },
        controls: [{ param: 'theta', label: 'θ', min: 10, max: 80, step: 5, unit: '°' }, { param: 'h', label: 'h', min: 1, max: 10, step: 0.5, unit: 'm' },
            { param: 'mu', label: 'μ', min: 0, max: 0.6, step: 0.05 }],
        readout(p) {
            const g = p.g || G, m = p.m || 1, t = deg(p.theta), s = p.h / Math.sin(t), mu = p.mu || 0;
            const Wg = m * g * p.h, Wf = -mu * m * g * Math.cos(t) * s, K = Wg + Wf;
            return [['slope length h / sin θ', fmt(s, 'm')], ['work by gravity mgh', fmt(Wg, 'J'), 'good'], ['work by friction', fmt(Wf, 'J'), Wf < 0 ? 'bad' : ''],
                [K > 0 ? 'speed at the bottom' : 'result', K > 0 ? fmt(Math.sqrt(2 * K / m), 'm/s') : 'friction is too large: it does not slide down', K > 0 ? '' : 'bad'],
                ['frictionless speed √(2gh)', fmt(Math.sqrt(2 * g * p.h), 'm/s'), 'note']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const gy = 260, Hp = clamp(40 + p.h * 18, 60, 210), t = deg(p.theta), base = Hp / Math.tan(t);
            const bw = Math.min(base, 400), sc = bw / base, Hd = Hp * sc, x1 = 450, x0 = x1 - bw, top = [x1, gy - Hd];
            let body = ground(20, 548, gy);
            body += part(id, 'incline', `<path d="M${num(x0, 1)},${gy} L${x1},${gy} L${x1},${num(gy - Hd, 1)} Z" style="fill:var(--fig-cliff, rgba(150,150,160,.3));stroke:var(--ink)" stroke-width="2"/>`);
            body += part(id, 'height', `${dim(id, x1 + 22, gy, x1 + 22, gy - Hd, 'amber')}${tx(x1 + 28, gy - Hd / 2 + 6, given(p, 'h', p.h, 'm'), { color: 'amber', size: 20 })}`);
            body += part(id, 'angle', `${arc(x0, gy, 36, 0, p.theta)}${tx(x0 + 44 * Math.cos(t / 2) + 4, gy - 44 * Math.sin(t / 2) + 4, p.values === false ? 'θ' : `${num(p.theta, 0)}°`, { size: 18 })}`);
            // block on the slope near the top, drawn rotated with the slope
            const along = 46, bx = top[0] - along * Math.cos(t), by = top[1] + along * Math.sin(t);
            body += part(id, 'block', `<g transform="rotate(${num(-p.theta, 1)} ${num(bx, 1)} ${num(by, 1)})">${box(bx - 18, by - 32, 36, 32)}</g>`);
            const mid = [(x0 + top[0]) / 2, (gy + top[1]) / 2];
            body += part(id, 'slope', `${arr(id, mid[0] + 40 * Math.cos(t), mid[1] - 40 * Math.sin(t), mid[0] - 30 * Math.cos(t), mid[1] + 30 * Math.sin(t), 'v', 2.2)}${tx(mid[0] - 14, mid[1] - 16, 'slides down', { color: 'v', size: 17, anchor: 'end' })}`);
            if (p.mu) body += tx(30, 40, `μ = ${fmt(p.mu)}`, { size: 19, color: 'amber' });
            return figure(id, 560, 290, body, label, key([['incline', 'inclined plane'], ['block', 'block'], ['height', 'height h'], ['slope', 'path down the slope'], ['angle', 'angle of the incline θ']]));
        }
    });

    /* ======================================================================
       extra: lift pulled up at a steady speed (Example 5.10): P = F v
       ====================================================================== */
    reg('lift_power', {
        title: 'Lift moving up at constant speed: the motor\'s power P = F v',
        use_when: 'Power delivered by a force at constant velocity, P = F·v; the motor balances weight plus friction; watts and horsepower.',
        params: {
            m: { type: 'number', required: true, min: 0, desc: 'lift + load, kg' }, v: { type: 'number', required: true, min: 0, desc: 'speed, m/s' },
            f: { type: 'number', min: 0, desc: 'friction opposing the motion, N' }, g: { type: 'number', min: 0.1 }, values: VALUES
        },
        parts: 'motor, cable, cabin, weight, friction, velocity',
        example: { m: 1800, v: 2, f: 4000, g: 10 },
        controls: [{ param: 'm', label: 'm', min: 200, max: 2500, step: 50, unit: 'kg' }, { param: 'v', label: 'v', min: 0.5, max: 5, step: 0.5, unit: 'm/s' },
            { param: 'f', label: 'friction', min: 0, max: 8000, step: 500, unit: 'N' }],
        readout(p) {
            const g = p.g || G, F = p.m * g + (p.f || 0), P = F * p.v;
            return [['force needed F = mg + f', fmt(F, 'N')], ['power P = F v', fmt(P, 'W'), 'good'], ['in horsepower (÷ 746)', fmt(P / 746, 'hp')]];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            let body = `<rect x="180" y="20" width="200" height="270" style="fill:none;stroke:var(--pencil)" stroke-width="1.4" stroke-dasharray="5 5"/>`;
            body += part(id, 'motor', `<rect x="240" y="22" width="80" height="34" rx="6" style="fill:var(--fig-cliff, rgba(150,150,160,.35));stroke:var(--ink)" stroke-width="2"/>${tx(280, 45, 'motor', { anchor: 'middle', size: 18 })}`);
            body += part(id, 'cable', `${ln(280, 56, 280, 120, 'ink', 2.2)}${arr(id, 292, 118, 292, 82, 'a', 2.4)}${tx(300, 92, 'F', { color: 'a', weight: 700 })}`);
            body += part(id, 'cabin', `${box(225, 120, 110, 110)}${tx(280, 182, p.values === false ? 'm' : fmt(p.m, 'kg'), { anchor: 'middle', size: 19 })}`);
            body += part(id, 'velocity', `${arr(id, 360, 200, 360, 140, 'v', 2.6)}${tx(368, 168, given(p, 'v', p.v, 'm/s'), { color: 'v', size: 19 })}`);
            body += part(id, 'weight', `${arr(id, 260, 230, 260, 284, 'ink', 2.4)}${tx(252, 278, 'mg', { anchor: 'end' })}`);
            if (p.f) body += part(id, 'friction', `${arr(id, 305, 230, 305, 270, 'amber', 2.2)}${tx(313, 266, given(p, 'f', p.f, 'N'), { color: 'amber', size: 18 })}`);
            return figure(id, 560, 300, body, label, key([['motor', 'motor'], ['cable', 'cable pulling up with force F'], ['cabin', 'lift with its load'], ['weight', 'weight mg'], ['friction', 'friction f'], ['velocity', 'velocity v (constant)']]));
        }
    });

    /* ======================================================================
       Fig 2.6  ball thrown vertically up from the top of a building (Example 2.3)
       ====================================================================== */
    function throwMotion(p) {
        const g = p.g || G, h0 = p.h0, v0 = p.v0;
        const rise = v0 > 0 ? v0 * v0 / (2 * g) : 0;
        const tUp = v0 > 0 ? v0 / g : 0, tAll = (v0 + Math.sqrt(v0 * v0 + 2 * g * h0)) / g;
        return { g, rise, top: h0 + rise, tUp, tDown: tAll - tUp, tAll, vGround: Math.sqrt(v0 * v0 + 2 * g * h0) };
    }
    reg('vertical_throw', {
        title: 'Ball thrown vertically up (or down) from the top of a building',
        use_when: 'Motion under gravity along a vertical line: how high the ball rises, time to the top, time to reach the ground, speed at the ground; choosing the y-axis (origin at the ground, up positive, a = −g).',
        params: {
            h0: { type: 'number', required: true, min: 0, desc: 'height of the launch point A above the ground, m (0 = thrown from the ground)' },
            v0: { type: 'number', required: true, desc: 'launch velocity, m/s (+ up, − thrown down, 0 dropped)' },
            g: { type: 'number', min: 0.1, desc: 'default 9.8 (the book uses 10 in Example 2.3)' },
            show_v0: { type: 'boolean', desc: 'draw the launch velocity arrow at A (default false: the textbook figure gives v₀ in the text)' },
            hints: { type: 'boolean', desc: 'false: the top point B is not drawn to scale, so the figure does not show how high the ball rises (for questions)' },
            at: { type: 'number', min: 0, desc: 'time since the throw, s: draws the ball at that instant (set by Play in the notes; leave out for the textbook figure)' },
            values: VALUES
        },
        parts: 'building, height, point-a, point-b, point-c, path-up, path-down, rise, y-axis, accel, v0, ball, ghosts, velocity',
        // Play: the ball flies A → B → C in real time; faint copies every half second show it slowing near B and speeding up after
        animate: { param: 'at', end: p => throwMotion(p).tAll, label: 't' },
        example: { h0: 25, v0: 20, g: 10 },
        controls: [{ param: 'v0', label: 'v₀ (up +)', min: -20, max: 40, step: 1, unit: 'm/s' }, { param: 'h0', label: 'building', min: 0, max: 100, step: 5, unit: 'm' }],
        readout(p) {
            const s = throwMotion(p), rows = [];
            if (p.at != null) {
                const t = Math.min(p.at, s.tAll);
                rows.push(['now: y = y₀ + v₀t − ½gt²', fmt(Math.max(0, p.h0 + p.v0 * t - s.g * t * t / 2), 'm'), 'note'], ['now: v = v₀ − gt (+ up)', fmt(p.v0 - s.g * t, 'm/s'), 'note']);
            }
            if (p.v0 > 0) rows.push(['rise above A: y − y₀ = v₀²/2g', fmt(s.rise, 'm')], ['highest point B above the ground', fmt(s.top, 'm')], ['time A → B: t₁ = v₀/g', fmt(s.tUp, 's')]);
            if (p.h0 > 0 || p.v0 > 0) rows.push([p.v0 > 0 ? 'time B → C: t₂ = √(2 × height of B / g)' : 'time A → C', fmt(s.tDown, 's')],
                ['total time (0 = y₀ + v₀t − ½gt²)', fmt(s.tAll, 's'), 'good'], ['speed at the ground √(v₀² + 2gy₀)', fmt(s.vGround, 'm/s')]);
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const s = throwMotion(p), g = s.g, h0 = p.h0, up = p.v0 > 0;
            // without hints B sits at a fixed height above A, so its position gives nothing away
            const riseV = !up ? 0 : p.hints === false ? Math.max(h0, 1) * 0.65 : s.rise;
            const gy = 330, topY = 46, scale = (gy - topY) / Math.max(h0 + riseV, 1e-6);
            const Y = y => gy - y * scale, yA = Y(h0), yB = Y(h0 + riseV);
            const bx = 120, bw = 40, ux = bx + bw + 6, dx = ux + 26, mx = (ux + dx) / 2, x1 = dx + 105, x2 = dx + 175, x3 = x2 + 42;
            const dot = (x, y) => `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="4" style="fill:var(--ink)"/>`;
            const tick = (x, y, w = 14) => ln(x - w, y, x + w, y, 'ink', 1.3);
            let body = ground(40, x2 + 30, gy);
            if (h0 > 0) {
                body += part(id, 'building', box(bx, yA, bw, gy - yA));
                body += part(id, 'height', `${dim(id, 96, yA, 96, gy)}${tick(96, yA)}${tx(88, (yA + gy) / 2 + 7, p.values === false ? 'y_0' : fmt(h0, 'm'), { anchor: 'end' })}`);
            }
            body += part(id, 'point-a', `${dot(ux, yA)}${dot(dx, yA)}${tx(mx, yA + 7, 'A', { anchor: 'middle', size: 21, weight: 700 })}`);
            if (up) {
                body += part(id, 'point-b', `${dot(ux, yB)}${dot(dx, yB)}${tx(mx, yB + 7, 'B', { anchor: 'middle', size: 21, weight: 700 })}`);
                const ym = yA - Math.min(48, (yA - yB) / 2);
                body += part(id, 'path-up', `${ln(ux, yA - 6, ux, yB + 6, 'ink', 1.6, '6 5')}${arr(id, ux, ym + 9, ux, ym - 9, 'ink', 1.8)}`);
                body += part(id, 'rise', `${dim(id, x1, yB, x1, yA)}${tick(x1, yB)}${tick(x1, yA)}${tx(x1 - 8, (yA + yB) / 2 + 7, '(y − y_0)', { anchor: 'end' })}`);
            }
            const yTop = up ? yB : yA, down = [yTop + Math.min(60, (gy - yTop) * 0.2), yTop + (gy - yTop) * 0.62];
            body += part(id, 'path-down', `${ln(dx, yTop + 6, dx, gy, 'ink', 1.6, '6 5')}${down.map(y => arr(id, dx, y - 9, dx, y + 9, 'ink', 1.8)).join('')}`);
            body += part(id, 'point-c', tx(mx, gy + 32, 'C', { anchor: 'middle', size: 21, weight: 700 }));
            body += part(id, 'y-axis', `${dim(id, x2, yTop, x2, gy)}${tick(x2, yTop)}${tx(x2 - 10, (yTop + gy) / 2 + 7, 'y', { anchor: 'end', size: 22, weight: 700 })}${tx(x2, gy + 32, '0', { anchor: 'middle', color: 'pencil' })}`);
            const ay = topY + (gy - topY) * 0.42;
            body += part(id, 'accel', `${arr(id, x3, ay, x3, ay + 80, 'a', 2.4)}${tx(x3 + 10, ay + 22, p.values === false ? 'a = −g' : `a = −${fmt(g)} m/s²`, { color: 'a' })}`);
            if (p.at != null) {
                // the ball at time t: on the left line while rising, on the right line while falling; ghosts every 0.5 s (1 s for long flights)
                const T = clamp(p.at, 0, s.tAll), yOf = q => Math.max(0, h0 + p.v0 * q - g * q * q / 2), vOf = q => p.v0 - g * q;
                const at = q => [vOf(q) > 0 ? ux : dx, Math.min(Y(yOf(q)), gy - 9)];
                const step = s.tAll > 8 ? 1 : 0.5;
                let ghosts = '';
                for (let q = 0; q < T - 1e-6; q += step) { const [x, y] = at(q); ghosts += `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="7" style="fill:var(--fig-v);opacity:.22"/>`; }
                body += part(id, 'ghosts', ghosts);
                const [bxx, byy] = at(T), v = vOf(T), len = 78 * Math.abs(v) / (s.vGround || 1);
                body += part(id, 'ball', ball(bxx, byy, 9.5));
                if (len > 6) {
                    const dir = v > 0 ? -1 : 1;
                    body += part(id, 'velocity', `${arr(id, bxx + 16, byy + dir * 4, bxx + 16, byy + dir * (4 + len), 'v', 2.6)}${tx(bxx + 24, byy + dir * (4 + len / 2) + 6, `v = ${fmt(Math.abs(v))} m/s`, { color: 'v', size: 18 })}`);
                } else body += tx(bxx + 18, byy + 6, 'v = 0', { color: 'v', size: 18 });
                body += tx(426, 268, `t = ${(Math.round(T * 100) / 100).toFixed(2)} s`, { size: 20, weight: 700 })
                    + tx(426, 292, `y = ${fmt(yOf(T))} m`, { size: 19 }) + tx(426, 316, `v = ${v > 1e-9 ? '+' : ''}${fmt(v)} m/s`, { size: 19, color: 'v' });
            }
            if (p.show_v0 && p.v0) {
                // thrown up: arrow left of the upward path; thrown down: right of the downward path, clear of the building
                const upw = p.v0 > 0, vx = upw ? ux - 26 : dx + 18, len = clamp(Math.abs(p.v0) * 2.4, 40, 70), sgn = upw ? -1 : 1;
                body += part(id, 'v0', `${arr(id, vx, yA + sgn * 8, vx, yA + sgn * (8 + len), 'v', 2.4)}${tx(upw ? vx - 8 : vx + 8, yA + sgn * (8 + len / 2) + 6, given(p, 'v_0', Math.abs(p.v0), 'm/s'), { anchor: upw ? 'end' : 'start', color: 'v', size: 19 })}`);
            }
            return figure(id, 560, 380, body, label, key([['building', 'building'], ['height', 'height of the launch point'], ['point-a', 'A: launch point'], ['point-b', 'B: highest point, v = 0'],
                ['point-c', 'C: ball reaches the ground'], ['path-up', 'upward motion A → B'], ['path-down', 'downward motion B → C'], ['rise', 'rise above A, (y − y₀)'],
                ['y-axis', 'y measured up from the ground (origin 0)'], ['accel', 'acceleration a = −g'], ['v0', 'launch velocity v₀'],
                ['ball', 'the ball now'], ['ghosts', 'where it was every half second'], ['velocity', 'its velocity now']]));
        }
    });

    /* ======================================================================
       Motion graphs (Figs 2.2, 2.3, 2.7, 2.9–2.15): x–t, v–t, a–t, speed–t
       ====================================================================== */
    // a smooth curve through points (uniform Catmull–Rom), sampled densely
    function smoothPts(pts, n = 12) {
        if (pts.length < 3) return pts.slice();
        const out = [];
        for (let i = 0; i < pts.length - 1; i++) {
            const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
            for (let k = 0; k < n; k++) {
                const t = k / n, t2 = t * t, t3 = t2 * t;
                out.push([0, 1].map(j => 0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t3)));
            }
        }
        out.push(pts[pts.length - 1]);
        return out;
    }
    // data-space samples of a curve: fn of t, xy [x(s), y(s)] for s in [from, to], or points (smoothed unless smooth: false)
    function curveSamples(c, xr) {
        if (c.fn != null) {
            const f = compileFn(String(c.fn)), a = c.from != null ? c.from : xr[0], b = c.to != null ? c.to : xr[1], out = [];
            for (let k = 0; k <= 240; k++) { const x = a + (b - a) * k / 240; out.push([x, f(x)]); }
            return out;
        }
        if (c.xy) {
            const fx = compileFn(String(c.xy[0])), fy = compileFn(String(c.xy[1])), a = c.from != null ? c.from : 0, b = c.to != null ? c.to : 2 * Math.PI, out = [];
            for (let k = 0; k <= 360; k++) { const s = a + (b - a) * k / 360; out.push([fx(s), fy(s)]); }
            return out;
        }
        const pts = (c.points || []).map(q => [+q[0], +q[1]]);
        return c.smooth === false ? pts : smoothPts(pts);
    }
    // y on a sampled curve at t (the first crossing, reading left to right)
    function yAt(s, x) {
        for (let i = 0; i < s.length - 1; i++) {
            const [x0, y0] = s[i], [x1, y1] = s[i + 1];
            if ((x - x0) * (x - x1) <= 0 && x1 !== x0) return y0 + (y1 - y0) * (x - x0) / (x1 - x0);
        }
        return null;
    }
    // a small arrowhead on a screen polyline at a fraction of its length, pointing along it
    function arrowOn(pts, f, c) {
        const seg = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1])), total = seg.reduce((a, b) => a + b, 0);
        let want = clamp(f, 0, 1) * total, i = 0;
        while (i < seg.length - 1 && want > seg[i]) { want -= seg[i]; i++; }
        const a = pts[i], b = pts[i + 1], L = seg[i] || 1, ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, r = want / L;
        const x = a[0] + (b[0] - a[0]) * r, y = a[1] + (b[1] - a[1]) * r;
        return `<path d="M${num(x + ux * 6, 1)},${num(y + uy * 6, 1)} L${num(x - ux * 5 - uy * 5, 1)},${num(y - uy * 5 + ux * 5, 1)} L${num(x - ux * 5 + uy * 5, 1)},${num(y - uy * 5 - ux * 5, 1)} Z" style="fill:${cvar(c)}"/>`;
    }
    const LABEL_AT = { n: [0, -12, 'middle'], ne: [8, -8, 'start'], e: [10, 7, 'start'], se: [8, 22, 'start'], s: [0, 26, 'middle'], sw: [-8, 22, 'end'], w: [-10, 7, 'end'], nw: [-8, -8, 'end'] };
    const AREA_FILL = c => (!c || c === 'gray' ? 'var(--fig-cliff, rgba(150,150,160,.35))' : cvar(c));
    /* ---- scenes: the situation behind a motion graph (a car on a road, a falling ball, people walking) ---- */
    // position of a scene object at time t: a formula in t, or points [[t, x], …] joined by straight lines (held at the ends)
    function scenePos(o) {
        if (Array.isArray(o.points) && o.points.length) {
            const pts = o.points;
            return t => {
                if (t <= pts[0][0]) return pts[0][1];
                for (let i = 0; i < pts.length - 1; i++) if (t <= pts[i + 1][0]) return pts[i][1] + (pts[i + 1][1] - pts[i][1]) * (t - pts[i][0]) / ((pts[i + 1][0] - pts[i][0]) || 1);
                return pts[pts.length - 1][1];
            };
        }
        const f = compileFn(String(o.x != null ? o.x : 0));
        return t => f(t);
    }
    // a small car (facing dir: +1 right, −1 left), ball or person standing at (x, y)
    function glyph(kind, x, y, dir, col, op) {
        const f = cvar(col || 'v'), o = op != null ? ` opacity="${op}"` : '', X = v => num(v, 1);
        if (kind === 'ball') return `<circle cx="${X(x)}" cy="${X(y)}" r="7" style="fill:${f};stroke:var(--ink)" stroke-width="1.2"${o}/>`;
        if (kind === 'person') return `<g${o} style="stroke:${f}" stroke-width="2.2" stroke-linecap="round"><circle cx="${X(x)}" cy="${X(y - 25)}" r="4.5" style="fill:${f}"/>`
            + `<line x1="${X(x)}" y1="${X(y - 20)}" x2="${X(x)}" y2="${X(y - 9)}"/><line x1="${X(x)}" y1="${X(y - 9)}" x2="${X(x - 5)}" y2="${X(y)}"/><line x1="${X(x)}" y1="${X(y - 9)}" x2="${X(x + 5)}" y2="${X(y)}"/>`
            + `<line x1="${X(x - 6)}" y1="${X(y - 16)}" x2="${X(x + 6)}" y2="${X(y - 14)}"/></g>`;
        const d = dir < 0 ? -1 : 1;
        return `<g${o}><rect x="${X(x - 14)}" y="${X(y - 13)}" width="28" height="9" rx="3" style="fill:${f};stroke:var(--ink)" stroke-width="1.1"/>`
            + `<rect x="${X(d > 0 ? x - 9 : x - 3)}" y="${X(y - 19)}" width="12" height="7" rx="2" style="fill:${f};stroke:var(--ink)" stroke-width="1.1"/>`
            + `<circle cx="${X(x - 8)}" cy="${X(y - 3)}" r="3.2" style="fill:var(--ink)"/><circle cx="${X(x + 8)}" cy="${X(y - 3)}" r="3.2" style="fill:var(--ink)"/></g>`;
    }
    // ghosts every `step` up to the time shown, then the object itself; returns svg
    function sceneObject(o, pos, at, tShow, t0, step) {
        let h = '';
        for (let t = t0; t < tShow - 1e-6; t += step) { const [x, y, d] = at(t); h += glyph(o.kind, x, y, d, o.color, 0.25); }
        const [x, y, d] = at(tShow);
        return h + glyph(o.kind, x, y, d, o.color);
    }
    const SCENE = { type: 'object', desc: 'the situation behind the graph: {objects: [{kind car|ball|person, x (formula in t) | points [[t, x], …], label, color}], min, max (track range), '
        + 'marks [{at, label}], vertical (a column beside the y axis, using the graph’s scale — for y–t), step (ghost every step of t, default 1), from, to (times)}' };

    reg('motion_plot', {
        title: 'Motion graph: x–t, v–t, a–t or speed–time, sketched or to scale',
        use_when: 'Any graph of motion along a line: position, velocity, speed or acceleration against time; slopes, areas under v–t, equal intervals to compare, graphs that cannot happen. Curves from a formula in t, through points (smoothed) or parametric.',
        params: {
            x: { type: 'object', required: true, desc: '{label, min, max, ticks: [number | {at, label}]} (the time axis)' },
            y: { type: 'object', required: true, desc: '{label, min, max, ticks}' },
            curves: { type: 'array', desc: '{id, fn (formula in t) | points [[t, y], …] | xy [x(s), y(s)] (parametric, s from…to), from, to, smooth (default true), color (v|a|ink|amber|green), dashed, width, arrows [fractions of its length], label, label_at [t, y]}' },
            areas: { type: 'array', desc: 'shaded down to the time axis: {id, curve (an id) | fn, from, to, color (gray|v|a|amber|green), edges (dashed sides)}, or a polygon {id, poly [[t, y], …], color}' },
            guides: { type: 'array', desc: 'dashed lines {from [t, y], to [t, y]}' },
            points: { type: 'array', desc: '{id, at [t, y], label, dot (default true), pos n|ne|e|se|s|sw|w|nw}' },
            dims: { type: 'array', desc: 'double-headed arrows {from [t, y], to [t, y], label}' },
            texts: { type: 'array', desc: '{at [t, y], text, anchor, color}' },
            origin: { type: 'string', desc: 'label where the axes cross, e.g. "0" or "O"' },
            title: { type: 'string', desc: 'heading above the graph, e.g. "Positive a"' },
            compact: { type: 'boolean', desc: 'a smaller drawing (300 wide) so its labels stay readable side by side in panels' },
            play_to: { type: 'number', min: 0, desc: 'makes the graph playable: Play draws the curves in time up to this t (the x axis is time)' },
            scene: SCENE,
            hints: { type: 'boolean', desc: 'false: leave the scene out (for questions — a moving car can give the answer away)' },
            at: { type: 'number', desc: 'time when played (set by Play): curves stop at t = at, with a dot and a time line' }
        },
        parts: 'the id of each curve, area and point',
        animate: { param: 'at', end: p => p.play_to || 0, label: 't' },
        example: { x: { label: 't', min: 0, max: 5, ticks: [{ at: 4, label: 't' }] }, y: { label: 'v', min: 0, max: 5, ticks: [{ at: 1.2, label: 'v_0' }, { at: 4, label: 'v' }] },
            curves: [{ id: 'line', points: [[0, 1.2], [4, 4]], smooth: false }], guides: [{ from: [0, 4], to: [4, 4] }, { from: [4, 4], to: [4, 0] }], origin: '0' },
        validate(p) {
            const e = checkParams(this.params, p);
            ['x', 'y'].forEach(k => { const r = p[k] || {}; if (!(typeof r.min === 'number' && typeof r.max === 'number' && r.max > r.min)) e.push(`${k} needs numeric min < max`); });
            (p.curves || []).forEach((c, i) => {
                if (c.fn == null && !c.xy && !Array.isArray(c.points)) e.push(`curves[${i}] needs fn, points or xy`);
                try { if (c.fn != null) compileFn(String(c.fn)); if (c.xy) c.xy.forEach(s => compileFn(String(s))); } catch (err) { e.push(`curves[${i}]: ${err.message}`); }
            });
            (p.areas || []).forEach((a, i) => {
                if (!a.poly && !(typeof a.from === 'number' && typeof a.to === 'number')) e.push(`areas[${i}] needs from/to or poly`);
                if (a.curve && !(p.curves || []).some(c => c.id === a.curve)) e.push(`areas[${i}]: no curve "${a.curve}"`);
            });
            return e;
        },
        render(p, id, label) {
            const sc = p.hints !== false && p.scene && (p.scene.objects || []).length ? p.scene : null, lanes = sc && !sc.vertical ? sc.objects.length : 0, top0 = p.title ? 44 : 8;
            const gapL = sc && sc.objects.some(o => o.kind === 'person') ? 40 : 30, stripH = lanes ? 34 + gapL * lanes : 0;
            const c = !!p.compact, W = (c ? 300 : 560) + (sc && sc.vertical ? 48 : 0), H = (c ? 260 : 330) + stripH, T = (p.title ? 64 : 40) + stripH, L = c ? 52 : 80, Rr = c ? 256 : 486;
            const fr = frame({ id, L, R: Rr, T, B: H - 42, x0: p.x.min, x1: p.x.max, y0: p.y.min, y1: p.y.max,
                xLabel: p.x.label || 't', yLabel: ' ', xTicks: p.x.ticks || [], yTicks: p.y.ticks || [] });
            const { X, Y } = fr, S = q => [X(q[0]), Y(q[1])], yl = p.y.label || 'x';
            // the y title sits left of the axis top, or right of it when it would run off the left edge
            const ylLeft = String(yl).length * 9.5 < fr.ay - 6;
            const dy = 0.03 * (p.y.max - p.y.min), dx = 0.01 * (p.x.max - p.x.min);
            const inside = q => isFinite(q[1]) && q[1] >= p.y.min - dy && q[1] <= p.y.max + dy && q[0] >= p.x.min - dx && q[0] <= p.x.max + dx;
            const samples = {}, keyList = [];
            (p.curves || []).forEach((c, i) => { try { samples[c.id || `curve-${i + 1}`] = curveSamples(c, [p.x.min, p.x.max]); } catch (err) { /* checked by validate */ } });
            let back = '', mid = '', front = '';
            (p.areas || []).forEach((a, i) => {
                const aid = a.id || `area-${i + 1}`;
                let pts, sides = '';
                if (a.poly) pts = a.poly.map(S);
                else {
                    const s = a.curve ? samples[a.curve] : curveSamples({ fn: a.fn, from: a.from, to: a.to }, [a.from, a.to]);
                    if (!s) return;
                    const top = [];
                    for (let k = 0; k <= 60; k++) { const x = a.from + (a.to - a.from) * k / 60, y = yAt(s, x); if (y != null) top.push([x, clamp(y, p.y.min, p.y.max)]); }
                    if (top.length < 2) return;
                    pts = [[top[0][0], 0], ...top, [top[top.length - 1][0], 0]].map(S);
                    if (a.edges) sides = [top[0], top[top.length - 1]].map(q => ln(X(q[0]), Y(0), X(q[0]), Y(q[1]), 'ink', 1.2, '4 3')).join('');
                }
                back += part(id, aid, shade(pts, AREA_FILL(a.color), !a.color || a.color === 'gray' ? 1 : 0.5) + sides);
            });
            (p.guides || []).forEach(g => { mid += ln(X(g.from[0]), Y(g.from[1]), X(g.to[0]), Y(g.to[1]), g.color || 'ink', 1.2, '5 4'); });
            (p.curves || []).forEach((c, i) => {
                const cid = c.id || `curve-${i + 1}`, s = samples[cid], col = c.color || 'v';
                if (!s || s.length < 2) return;
                const runs = [];
                let run = [];
                // played: a curve of time stops at t = at (parametric curves are not functions of time)
                const live = p.at != null && !c.xy, shown = live ? s.filter(q => q[0] <= p.at + 1e-9) : s;
                if (live && shown.length && shown[shown.length - 1][0] < p.at && s.some(q => q[0] > p.at)) { const y = yAt(s, p.at); if (y != null) shown.push([p.at, y]); }
                shown.forEach(q => { if (inside(q)) run.push(S(q)); else { if (run.length > 1) runs.push(run); run = []; } });
                if (run.length > 1) runs.push(run);
                if (!runs.length) return;
                let h = runs.map(r => poly(r, col, c.width || 2.6, c.dashed)).join('');
                if (live) { const e = runs[runs.length - 1][runs[runs.length - 1].length - 1]; h += `<circle cx="${num(e[0], 1)}" cy="${num(e[1], 1)}" r="5.5" style="fill:${cvar(col)};stroke:var(--paper, #fff)" stroke-width="1.5"/>`; }
                (c.arrows || []).forEach(f => { h += arrowOn([].concat(...runs), f, col); });
                if (c.label) {
                    const end = runs[runs.length - 1][runs[runs.length - 1].length - 1], at = c.label_at ? S(c.label_at) : [end[0] + 8, end[1] - 8];
                    h += tx(at[0], at[1], c.label, { color: col, size: 20, anchor: c.label_anchor });
                    keyList.push([cid, c.label]);
                }
                front += part(id, cid, h);
            });
            (p.dims || []).forEach(d => {
                const a = S(d.from), b = S(d.to);
                front += dim(id, a[0], a[1], b[0], b[1]) + (d.label ? tx((a[0] + b[0]) / 2 + 10, (a[1] + b[1]) / 2 + 7, d.label, { size: 20 }) : '');
            });
            (p.points || []).forEach((q, i) => {
                const [x, y] = S(q.at), o = LABEL_AT[q.pos || 'ne'] || LABEL_AT.ne, pid = q.id || `point-${i + 1}`;
                front += part(id, pid, (q.dot === false ? '' : `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="3.6" style="fill:var(--ink)"/>`)
                    + (q.label ? tx(x + o[0], y + o[1], q.label, { anchor: o[2], size: 21, color: q.color }) : ''));
                if (q.label) keyList.push([pid, q.label]);
            });
            (p.texts || []).forEach(t => { const [x, y] = S(t.at); front += tx(x, y, t.text, { anchor: t.anchor, color: t.color, size: t.size || 20 }); });
            if (p.origin) front += tx(fr.ay - 8, fr.ax + 22, p.origin, { anchor: 'end', size: 20 });
            if (p.at != null && p.at >= p.x.min && p.at <= p.x.max) mid += ln(X(p.at), Y(p.y.min), X(p.at), Y(p.y.max), 'amber', 1.2, '3 4');
            front += tx(ylLeft ? fr.ay - 10 : fr.ay + 10, T - 4, yl, { anchor: ylLeft ? 'end' : 'start', size: 21 });
            if (p.title) front += tx((L + Rr) / 2, 30, p.title, { anchor: 'middle', size: 23 });
            if (sc) {
                // the situation: ghosts every `step` show where the object was (closer together = slower)
                const t0 = sc.from != null ? sc.from : p.x.min, t1 = sc.to != null ? sc.to : (p.play_to || p.x.max), tShow = p.at != null ? clamp(p.at, t0, t1) : t1, step = sc.step || 1;
                let sh = '';
                if (sc.vertical) {
                    const cx = Rr + 44;
                    sh += ln(cx, Y(p.y.max), cx, Y(p.y.min), 'pencil', 1, '2 4');
                    sc.objects.forEach(o => { const f = scenePos(o); sh += sceneObject(o, f, t => [cx, Y(f(t)), 1], tShow, t0, step); });
                } else {
                    const mn = sc.min != null ? sc.min : 0, mx = sc.max != null ? sc.max : 1, PX = x => L + (x - mn) / ((mx - mn) || 1) * (Rr - L);
                    sc.objects.forEach((o, i) => {
                        const f = scenePos(o), ry = top0 + 34 + gapL * i;
                        sh += `<rect x="${L - 10}" y="${ry}" width="${Rr - L + 20}" height="5" rx="2" style="fill:var(--fig-cliff, rgba(150,150,160,.45))"/>`;
                        if (o.label) sh += tx(L - 14, ry + 2, o.label, { anchor: 'end', size: 15, color: o.color || 'v' });
                        sh += sceneObject(o, f, t => { const x = f(t), v = f(t + 0.02) - f(t - 0.02); return [PX(x), ry, v < 0 ? -1 : 1]; }, tShow, t0, step);
                    });
                    const rb = top0 + 34 + gapL * (lanes - 1) + 5;
                    (sc.marks || []).forEach(m => { sh += ln(PX(m.at), rb, PX(m.at), rb + 6, 'ink', 1.2) + tx(PX(m.at), rb + 20, m.label, { anchor: 'middle', size: 14 }); });
                    sh += arr(id, Rr + 14, rb - 2, Rr + 38, rb - 2, 'pencil', 1.2) + tx(Rr + 26, rb + 12, '+x', { anchor: 'middle', size: 13, color: 'pencil' });
                }
                front += part(id, 'scene', sh);
            }
            return figure(id, W, H, back + fr.body + mid + front, label, key(keyList));
        }
    });

    /* ======================================================================
       Fig 2.1  velocity at an instant: chords on x = k tⁿ shrinking to the tangent
       ====================================================================== */
    // chord widths; while played the second chord shrinks with time
    const tangentDts = p => { const d = (p.dts || [2, 1]).slice(); if (p.at != null) d[d.length > 1 ? 1 : 0] = Math.max(0.02, 2 - 0.4 * p.at); return d; };
    reg('xt_tangent', {
        title: 'Instantaneous velocity: chords of an x–t curve shrinking to the tangent',
        use_when: 'Average velocity over Δt as the slope of a chord, instantaneous velocity as the slope of the tangent (Δt → 0), for x = k tⁿ (the book: x = 0.08 t³ at t = 4 s).',
        params: {
            k: { type: 'number', required: true, min: 0, desc: 'x = k tⁿ, m' }, n: { type: 'number', min: 1, max: 4, desc: 'power (default 3)' },
            t0: { type: 'number', required: true, min: 0, desc: 'the instant P, s' },
            dts: { type: 'array', desc: 'chord widths Δt centred at t0, s (default [2, 1]); chords are labelled P₁P₂, Q₁Q₂' },
            tangent: { type: 'boolean', desc: 'draw the tangent T₁T₂ at P (default true)' },
            at: { type: 'number', min: 0, desc: 'time when played, s (set by Play): Q₁Q₂ shrinks from 2 s to 0.02 s over 5 s' },
            t_min: { type: 'number', desc: 'left end of the time axis (default t0 − 2)' }, t_max: { type: 'number', desc: 'right end (default t0 + 2)' },
            x_max: { type: 'number', desc: 'top of the x axis (default from the curve)' }
        },
        parts: 'curve, chord-1, chord-2, tangent, point-p',
        example: { k: 0.08, n: 3, t0: 4, dts: [2, 1], t_min: 2, t_max: 6, x_max: 20 },
        controls: [{ param: 'dts.1', label: 'Δt (Q₁Q₂)', min: 0.05, max: 2, step: 0.05, unit: 's' }, { param: 't0', label: 't at P', min: 1, max: 5, step: 0.5, unit: 's' }],
        // Play: the chord Q₁Q₂ shrinks from Δt = 2 s to 0.02 s in 5 s and lies down on the tangent
        animate: { param: 'at', end: () => 5, label: 'play' },
        readout(p) {
            const n = p.n || 3, x = t => p.k * t ** n, rows = [['x at P', fmt(x(p.t0), 'm')]];
            tangentDts(p).forEach((d, i) => rows.push([`Δx/Δt over ${fmt(d)} s (${i ? 'Q₁Q₂' : 'P₁P₂'})`, fmt((x(p.t0 + d / 2) - x(p.t0 - d / 2)) / d, 'm/s')]));
            rows.push(['slope of the tangent = n k t₀ⁿ⁻¹', fmt(n * p.k * p.t0 ** (n - 1), 'm/s'), 'good']);
            return rows;
        },
        validate(p) { const e = checkParams(this.params, p); if ((p.dts || []).length > 2) e.push('at most two chords'); return e; },
        render(p, id, label) {
            const n = p.n || 3, x = t => p.k * t ** n, dts = tangentDts(p);
            const t1 = p.t_min != null ? p.t_min : Math.max(0, p.t0 - 2), t2 = p.t_max != null ? p.t_max : p.t0 + 2;
            const xm = p.x_max || x(t2) * 1.05, xs = niceTicks(0, xm, 10), ts = niceTicks(t1, t2, 8);
            const fr = frame({ id, L: 84, R: 486, T: 34, B: 286, x0: t1, x1: t2, y0: 0, y1: xm * 1.07, xLabel: 't (s)', yLabel: 'x (m)', xTicks: ts, yTicks: xs.filter(v => v > 0) });
            const { X, Y } = fr, pts = [];
            for (let k = 0; k <= 160; k++) { const t = t1 + (t2 - t1) * k / 160; if (x(t) <= xm) pts.push([X(t), Y(x(t))]); }
            let body = fr.body + tx(fr.ay - 10, fr.ax + 6, '0', { anchor: 'end', size: 18, color: 'pencil' }) + part(id, 'curve', poly(pts, 'v', 2.6));
            const names = [['P_1', 'P_2'], ['Q_1', 'Q_2']];
            dts.forEach((d, i) => {
                const a = p.t0 - d / 2, b = p.t0 + d / 2, A = [X(a), Y(x(a))], B = [X(b), Y(x(b))];
                body += part(id, `chord-${i + 1}`, `${ln(A[0], A[1], B[0], B[1], 'ink', 1.6)}${ball(A[0], A[1], 3.4, 'var(--ink)')}${ball(B[0], B[1], 3.4, 'var(--ink)')}`
                    + tx(A[0] + (i ? -8 : 4), A[1] + (i ? -6 : 24), names[i][0], { anchor: i ? 'end' : 'start', size: 19, weight: 700 })
                    + tx(B[0] + (i ? 10 : 8), B[1] + (i ? 20 : 4), names[i][1], { size: 19, weight: 700 }));
            });
            const P = [X(p.t0), Y(x(p.t0))], m = n * p.k * p.t0 ** (n - 1), h = 0.32 * (t2 - t1) / 4;
            if (p.tangent !== false) {
                const A = [X(p.t0 - h), Y(x(p.t0) - m * h)], B = [X(p.t0 + h), Y(x(p.t0) + m * h)];
                body += part(id, 'tangent', `${ln(A[0], A[1], B[0], B[1], 'a', 2)}${tx(A[0] + 6, A[1] + 22, 'T_1', { color: 'a', size: 18, weight: 700 })}${tx(B[0] - 8, B[1] - 8, 'T_2', { anchor: 'end', color: 'a', size: 18, weight: 700 })}`);
            }
            body += part(id, 'point-p', `${ball(P[0], P[1], 4, 'var(--ink)')}${tx(P[0] + 10, P[1] + 4, 'P', { size: 20, weight: 700 })}`);
            return figure(id, 560, 330, body, label, key([['curve', `x = ${fmt(p.k)} t^${n}`], ['chord-1', 'chord P₁P₂'], ['chord-2', 'chord Q₁Q₂'], ['tangent', 'tangent at P'], ['point-p', 'P']]));
        }
    });

    /* ======================================================================
       Figs 2.4, 2.5  area under a v–t graph = displacement
       ====================================================================== */
    reg('vt_area', {
        title: 'Area under a velocity–time graph equals the displacement',
        use_when: 'Displacement as the area under v–t: a rectangle uT for constant velocity (Fig 2.4); rectangle OACD + triangle ABC = v₀t + ½at² for constant acceleration (Fig 2.5).',
        params: {
            v0: { type: 'number', required: true, min: 0, desc: 'velocity at t = 0, m/s' },
            a: { type: 'number', desc: 'acceleration, m/s² (default 0); v must stay ≥ 0 up to t' },
            t: { type: 'number', required: true, min: 0.01, desc: 'end of the interval, s' },
            v_label: { type: 'string', desc: 'symbol for v₀ on the axis (default "v_0"; the book uses "u" in Fig 2.4)' },
            t_label: { type: 'string', desc: 'symbol for the end time (default "t"; "T" in Fig 2.4)' },
            letters: { type: 'boolean', desc: 'corner letters O, A, B, C, D (default true when a ≠ 0)' },
            values: { type: 'boolean', desc: 'true: numbers on the axes instead of symbols' },
            road: { type: 'boolean', desc: 'a car on a road above the graph; Play drives it while the area under the line fills in (area = distance)' },
            rotation: { type: 'boolean', desc: 'rotation about a fixed axis: the same graph with ω for v and θ for x (area = angular displacement); with road, a wheel turns instead of a car (Example 6.11)' },
            at: { type: 'number', min: 0, desc: 'time when played (set by Play)' }
        },
        parts: 'rectangle, triangle, line, rise, road',
        example: { v0: 2, a: 1.2, t: 4 },
        animate: { param: 'at', end: p => (p.road ? p.t : 0), label: 't' },
        // the ranges depend on each other so that v = v₀ + at never goes below zero (the graph stays above the time axis)
        controls(p) {
            const a = p.a || 0, t = p.t || 1;
            return [{ param: 'v0', label: 'v₀', min: a < 0 ? +Math.min(20, -a * t).toFixed(1) : 0, max: 20, step: 0.5, unit: 'm/s' },
                { param: 'a', label: 'a', min: -Math.min(5, Math.floor(p.v0 / t * 10) / 10), max: 5, step: 0.1, unit: 'm/s²' },
                { param: 't', label: 't', min: 0.5, max: a < 0 ? Math.max(0.5, Math.min(10, Math.floor(p.v0 / -a * 2) / 2)) : 10, step: 0.5, unit: 's' }];
        },
        readout(p) {
            const a = p.a || 0, v = Math.max(0, p.v0 + a * p.t), tri = Math.abs(v - p.v0) * p.t / 2, rot = !!p.rotation;
            const uv = rot ? 'rad/s' : 'm/s', ux = rot ? 'rad' : 'm', w = rot ? 'ω' : 'v', al = rot ? 'α' : 'a', X = rot ? 'θ' : 'x';
            const rows = [[`${w} = ${w}₀ + ${al}t`, fmt(v, uv)], [a ? `rectangle OACD = ${w}₀t` : 'rectangle = height × base', fmt(p.v0 * p.t, ux)]];
            if (a) rows.push([a > 0 ? `plus triangle ABC = ½${al}t²` : `minus triangle ABC = ½|${al}|t²`, fmt(tri, ux)]);
            const tot = p.v0 * p.t + (a > 0 ? tri : -tri);
            rows.push([rot ? 'angular displacement θ = ω₀t + ½αt²' : 'displacement x = v₀t + ½at²', fmt(tot, ux), 'good']);
            if (rot) rows.push(['revolutions θ / 2π', fmt(tot / (2 * Math.PI)), 'good']);
            if (p.at != null) { const tt = Math.min(p.at, p.t); rows.unshift([rot ? 'now: area so far = angle turned' : 'now: area so far = distance driven', fmt(p.v0 * tt + a * tt * tt / 2, ux), 'note']); }
            return rows;
        },
        validate(p) { const e = checkParams(this.params, p); if (p.v0 + (p.a || 0) * p.t < -1e-9) e.push('v = v₀ + at must stay ≥ 0 up to t'); return e; },
        render(p, id, label) {
            const a = p.a || 0, v = p.v0 + a * p.t, vs = Math.max(0, v), top = Math.max(p.v0, vs, 1e-6);
            const rot = !!p.rotation, uv = rot ? 'rad/s' : 'm/s', wl = rot ? 'ω' : 'v';
            const letters = p.letters != null ? p.letters : a !== 0, vl = p.v_label || (rot ? 'ω_0' : 'v_0'), tl = p.t_label || 't';
            const rd = p.road ? 84 : 0;
            const fr = frame({ id, L: 84, R: 470, T: 40 + rd, B: 286 + rd, x0: 0, x1: p.t * 1.32, y0: 0, y1: top * 1.28, xLabel: 't →', yLabel: wl,
                xTicks: [{ at: p.t, label: p.values ? fmt(p.t, 's') : tl }], yTicks: [{ at: p.v0, label: p.values ? fmt(p.v0, uv) : vl }].concat(a ? [{ at: vs, label: p.values ? fmt(vs, uv) : wl }] : []) });
            const { X, Y } = fr, O = [X(0), Y(0)], A = [X(0), Y(p.v0)], B = [X(p.t), Y(vs)], C = [X(p.t), Y(p.v0)], D = [X(p.t), Y(0)];
            // a > 0: area = rectangle OACD + triangle ABC; a < 0: rectangle OACD − triangle ABC (shaded red, taken away)
            const playing = p.road && p.at != null, tt = playing ? clamp(p.at, 0, p.t) : p.t;
            let body = part(id, 'rectangle', shade([O, A, C, D], AREA_FILL('gray'), playing ? 0.35 : 1));
            if (a) body += part(id, 'triangle', shade([A, B, C], a > 0 ? 'var(--fig-v)' : 'var(--fig-a)', (a > 0 ? 0.55 : 0.3) * (playing ? 0.4 : 1)));
            // played: the area up to now fills in green while the car drives the same distance
            if (playing && tt > 0) body += shade([O, A, [X(tt), Y(p.v0 + a * tt)], [X(tt), Y(0)]], 'var(--green)', 0.45) + ln(X(tt), Y(0), X(tt), Y(p.v0 + a * tt), 'green', 1.6);
            if (p.road && rot) {
                // a wheel turning: the angle so far is the shaded area (counted in revolutions)
                const th = p.v0 * tt + a * tt * tt / 2, cx = 130, cy = 52, r = 34, sp = th / 30;     // spokes drawn slowed down 30×
                let r2 = `<circle cx="${cx}" cy="${cy}" r="${r}" style="fill:var(--fig-cliff, rgba(150,150,160,.25));stroke:var(--ink)" stroke-width="2"/>`;
                for (let i = 0; i < 4; i++) { const q = -sp + i * Math.PI / 2; r2 += ln(cx, cy, cx + r * Math.cos(q), cy + r * Math.sin(q), i ? 'pencil' : 'ink', i ? 1 : 2); }
                r2 += turnArrow(id, cx, cy, r + 10, r + 10, 150, 30, 'v', 1.6) + tx(cx + r + 30, cy - 4, `turned so far: θ = ${fmt(th, 'rad')}`, { size: 16, color: 'green' }) + tx(cx + r + 30, cy + 18, `= ${fmt(th / (2 * Math.PI))} revolutions (the shaded area)`, { size: 16, color: 'green' });
                body += part(id, 'road', r2);
            } else if (p.road) {
                const xT = p.v0 * p.t + a * p.t * p.t / 2 || 1, PX = x => 84 + x / xT * (470 - 84), ry = 62, xs = t => p.v0 * t + a * t * t / 2;
                let r = `<rect x="74" y="${ry}" width="406" height="5" rx="2" style="fill:var(--fig-cliff, rgba(150,150,160,.45))"/>`;
                r += sceneObject({ kind: 'car', color: 'v' }, null, t => [PX(xs(t)), ry, 1], tt, 0, p.t / 8);
                if (tt > 0) r += dim(id, PX(0), ry + 18, PX(xs(tt)), ry + 18, 'green') + tx((PX(0) + PX(xs(tt))) / 2, ry + 36, playing ? `distance so far = shaded area` : 'distance = area under the line', { anchor: 'middle', size: 15, color: 'green' });
                body += part(id, 'road', r);
            }
            body += fr.body;
            if (a < 0) body += ln(A[0], A[1], C[0], C[1], 'ink', 1.2, '5 4');
            if (a) body += ln(B[0], B[1], X(0), B[1], 'ink', 1.2, '5 4') + ln(C[0], C[1], X(p.t), Y(0), 'ink', 1.2, '5 4');
            body += ln(B[0], Math.min(B[1], C[1]), D[0], D[1], 'ink', 1.2, '5 4');
            body += part(id, 'line', poly([A, B], 'v', 2.8));
            if (a && Math.abs(B[1] - C[1]) > 20) {
                const xr = B[0] + 34;
                body += part(id, 'rise', `${dim(id, xr, B[1], xr, C[1])}${ln(B[0] + 4, B[1], xr + 10, B[1], 'ink', 1.1)}${ln(C[0] + 4, C[1], xr + 10, C[1], 'ink', 1.1)}${tx(xr + 10, (B[1] + C[1]) / 2 + 7, a > 0 ? `(${wl} − ${wl}_0)` : `(${wl}_0 − ${wl})`, { size: 20 })}`);
            }
            if (letters) {
                const L = (q, s, dx, dy, anchor) => tx(q[0] + dx, q[1] + dy, s, { size: 21, weight: 700, anchor });
                body += L(O, 'O', -8, 24, 'end') + L(A, 'A', 6, -8) + L(B, 'B', 8, 4) + L(C, 'C', 8, a > 0 ? 18 : -6) + L(D, 'D', 8, -8);
            } else body += tx(fr.ay - 10, fr.ax + 24, '0', { anchor: 'end', size: 18 });
            return figure(id, 560, 330 + rd, body, label, key([['road', 'the car: distance driven'], ['rectangle', a ? 'rectangle OACD' : 'rectangle: area uT'], ['triangle', a < 0 ? 'triangle ABC, taken away' : 'triangle ABC'], ['line', a ? 'v = v₀ + at' : 'v = u (constant)'], ['rise', 'v − v₀ = at']]));
        }
    });

    /* ======================================================================
       Fig 2.8  measuring reaction time with a falling ruler
       ====================================================================== */
    reg('ruler_drop', {
        title: 'Measuring reaction time: catching a dropped ruler',
        use_when: 'Reaction time from the distance a ruler falls before it is caught: d = ½ g t_r², t_r = √(2d/g).',
        params: {
            d: { type: 'number', required: true, min: 1, max: 40, desc: 'distance the ruler falls before it is caught, cm' },
            g: { type: 'number', min: 0.1, desc: 'default 9.8' },
            at: { type: 'number', min: 0, desc: 'time when played, s of slow motion (10× slower; set by Play)' },
            values: VALUES
        },
        parts: 'ruler, friends-hand, your-hand, fall',
        example: { d: 21 },
        // Play: ten times slower than real life, so 0.2 s of falling takes 2 s
        animate: { param: 'at', end: p => 10 * Math.sqrt(2 * p.d / 100 / (p.g || G)) + 1, label: 'play' },
        controls: [{ param: 'd', label: 'd', min: 2, max: 30, step: 1, unit: 'cm' }],
        readout(p) {
            const g = p.g || G, t = Math.sqrt(2 * p.d / 100 / g);
            return [['reaction time t_r = √(2d/g)', fmt(t, 's'), 'good'], ['speed of the ruler when caught', fmt(g * t, 'm/s')]];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const cm = 6.2, rl = 30 * cm, skin = 'var(--fig-skin, #F1C9A5)';
            // a ruler with its zero at the bottom; centimetre ticks, every fifth numbered
            const ruler = (x, yTop, ghost) => {
                let h = `<rect x="${x - 14}" y="${num(yTop, 1)}" width="28" height="${rl}" rx="2" style="fill:${ghost ? 'none' : 'var(--fig-ruler, #F7E7B4)'};stroke:var(--${ghost ? 'pencil' : 'ink'})" stroke-width="1.6"${ghost ? ' stroke-dasharray="6 4"' : ''}/>`;
                if (!ghost) for (let k = 0; k <= 30; k++) {
                    const y = yTop + rl - k * cm;
                    h += ln(x - 14, y, x - 14 + (k % 5 ? 6 : 11), y, 'ink', 1);
                    if (k % 5 === 0 && k) h += tx(x + 1, y + 5, String(k), { size: 13, anchor: 'start' });
                }
                return h;
            };
            const hand = (x, y, open) => {
                // thumb left of the ruler, forefinger right of it, the palm and wrist off to the right
                const gap = open ? 22 : 15;
                return `<path d="M${x + gap},${y - 12} q30,-8 62,-4 l44,0 l0,30 l-44,0 q-32,6 -62,-8 z" style="fill:${skin};stroke:var(--ink)" stroke-width="1.5"/>`
                    + `<ellipse cx="${x - gap}" cy="${y}" rx="9" ry="13" style="fill:${skin};stroke:var(--ink)" stroke-width="1.5"/>`
                    + `<ellipse cx="${x + gap}" cy="${y}" rx="9" ry="13" style="fill:${skin};stroke:var(--ink)" stroke-width="1.5"/>`;
            };
            const xa = 150, xb = 400, y0 = 64, catchY = y0 + rl + 4, d = clamp(p.d, 1, 30) * cm;
            if (p.at != null) {
                // slow motion on the left: the ruler falls ½gt² until the reaction time, then your fingers close on it
                const g = p.g || G, tr = Math.sqrt(2 * p.d / 100 / g), t = Math.min(p.at / 10, tr), fall = Math.min(d, 0.5 * g * t * t * 100 * cm), caught = p.at / 10 >= tr;
                let body = tx(xa, 28, caught ? 'caught!' : 'falling…', { anchor: 'middle', size: 20, color: caught ? 'green' : 'pencil' });
                body += part(id, 'ruler', ruler(xa, y0 + fall) + ruler(xa, y0, true));
                body += part(id, 'friends-hand', `${hand(xa, y0 + 16, true)}${tx(xa + 40, y0 - 8, "friend's hand", { size: 17 })}`);
                body += part(id, 'your-hand', `${hand(xa, catchY, !caught)}${tx(xa + 30, catchY + 40, 'your hand', { size: 17 })}`);
                body += part(id, 'fall', `${dim(id, xa - 44, y0, xa - 44, y0 + Math.max(fall, 7))}${tx(xa - 52, y0 + fall / 2 + 7, `${fmt(fall / cm)} cm`, { anchor: 'end', size: 19, color: 'a' })}`);
                body += tx(330, 120, `t = ${(Math.round(t * 1000) / 1000).toFixed(3)} s`, { size: 22, weight: 700 }) + tx(330, 148, 'slow motion, 10×', { size: 17, color: 'pencil' })
                    + tx(330, 184, `fallen ½gt² = ${fmt(fall / cm)} cm`, { size: 19 }) + (caught ? tx(330, 214, `reaction time ${fmt(tr, 's')}`, { size: 19, color: 'green' }) : '');
                return figure(id, 560, Math.max(catchY + 56, y0 + d + rl + 16), body, label, key([['ruler', 'ruler'], ['friends-hand', "friend's hand"], ['your-hand', 'your thumb and forefinger'], ['fall', 'distance fallen so far']]));
            }
            let body = tx(xa, 28, 'friend lets go', { anchor: 'middle', size: 20, color: 'pencil' }) + tx(xb, 28, 'you catch it', { anchor: 'middle', size: 20, color: 'pencil' });
            body += part(id, 'ruler', ruler(xa, y0) + ruler(xb, y0 + d));
            body += part(id, 'friends-hand', `${hand(xa, y0 + 16, false)}${tx(xa + 40, y0 - 8, "friend's hand", { size: 17 })}`);
            body += part(id, 'your-hand', `${hand(xa, catchY, true)}${hand(xb, catchY, false)}${tx(xa + 30, catchY + 40, 'your hand', { size: 17 })}`);
            body += ruler(xb, y0, true);
            const xd = xb - 44;
            body += part(id, 'fall', `${dim(id, xd, y0, xd, y0 + d)}${ln(xd - 6, y0, xb - 14, y0, 'pencil', 1, '3 3')}${tx(xd - 8, y0 + d / 2 + 7, given(p, 'd', p.d, 'cm'), { anchor: 'end', size: 20, color: 'a' })}`);
            return figure(id, 560, Math.max(catchY + 56, y0 + d + rl + 16), body, label, key([['ruler', 'ruler'], ['friends-hand', "friend's hand"], ['your-hand', 'your thumb and forefinger'], ['fall', 'distance fallen d']]));
        }
    });

    /* ======================================================================
       Class 11, Gravitation (Ch 7)
       ====================================================================== */
    // the Sun: a disc with short rays
    function sunGlyph(x, y, r = 10) {
        let rays = '';
        for (let k = 0; k < 12; k++) {
            const a = k * Math.PI / 6;
            rays += `<line x1="${num(x + (r + 2) * Math.cos(a), 1)}" y1="${num(y + (r + 2) * Math.sin(a), 1)}" x2="${num(x + (r + 7) * Math.cos(a), 1)}" y2="${num(y + (r + 7) * Math.sin(a), 1)}"/>`;
        }
        return `<g style="stroke:var(--amber)" stroke-width="1.6">${rays}</g><circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${r}" style="fill:var(--fig-sun, #F6C343);stroke:var(--ink)" stroke-width="1.4"/>`;
    }
    // eccentric anomaly E from the mean anomaly M (Kepler's equation E − e sin E = M)
    function keplerE(M, e) {
        let E = e > 0.8 ? Math.PI : M;
        for (let i = 0; i < 40; i++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
        return E;
    }

    /* Figs 7.1 (a), 7.2  a planet on an ellipse with the Sun at one focus; Play: equal areas in equal times */
    reg('kepler_orbit', {
        title: 'Planet on an elliptical orbit around the Sun (Kepler’s laws)',
        use_when: 'Kepler’s first law (Sun at a focus; perihelion P, aphelion A, semi-major axis a) and second law (equal areas in equal times; the planet is fastest at P and slowest at A).',
        params: {
            e: { type: 'number', required: true, min: 0, max: 0.9, desc: 'eccentricity of the orbit' },
            mode: { type: 'string', enum: ['axes', 'areas'], desc: 'axes: P, A, B, C, foci, 2a and 2b (Fig 7.1 a); areas: the area ΔA swept in Δt, r, F and v (Fig 7.2, default)' },
            period: { type: 'number', min: 1, desc: 'seconds one orbit takes when played (default 8)' },
            at: { type: 'number', min: 0, desc: 'time when played, s (set by Play; leave out for the still figure)' }
        },
        parts: 'orbit, sun, planet, sector, sector-p, r, force, velocity, axes, foci, sweeps',
        example: { e: 0.6, mode: 'areas' },
        controls: [{ param: 'e', label: 'e', min: 0, max: 0.85, step: 0.05 }],
        animate: { param: 'at', end: p => (p.mode === 'axes' ? 0 : 2 * (p.period || 8)), label: 't' },   // the axes view (Fig 7.1 a) stays still
        readout(p) {
            const e = p.e, rows = [['r_A / r_P = (1 + e)/(1 − e)', fmt((1 + e) / (1 - e))], ['v_P / v_A (angular momentum: r_P v_P = r_A v_A)', fmt((1 + e) / (1 - e)), 'good']];
            if (p.at != null) {
                const M = 2 * Math.PI * p.at / (p.period || 8), E = keplerE(((M % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), e), r = 1 - e * Math.cos(E);
                rows.unshift(['now: distance from the Sun / a', fmt(r), 'note'], ['now: speed / speed at A', fmt(Math.sqrt((2 / r - 1) / ((1 - e) / (1 + e)))), 'note']);
            }
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const e = clamp(p.e, 0, 0.9), axes = p.mode === 'axes', A = axes ? 170 : 185, B = A * Math.sqrt(1 - e * e), C = A * e;
            const cx = axes ? 260 : 240, cy = B + (axes ? 36 : 30), W = 560, H = 2 * B + (axes ? 120 : 60);
            const pos = E => [cx - A * Math.cos(E), cy + B * Math.sin(E)], S = [cx - C, cy];
            const atM = M => pos(keplerE(((M % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), e));
            const arcPts = (m0, m1, n = 40) => { const o = []; for (let k = 0; k <= n; k++) o.push(atM(m0 + (m1 - m0) * k / n)); return o; };
            const tangent = M => { const E = keplerE(((M % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), e), dx = A * Math.sin(E), dy = B * Math.cos(E), L = Math.hypot(dx, dy) || 1; return [dx / L, dy / L]; };
            const speed = M => { const E = keplerE(((M % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), e), r = 1 - e * Math.cos(E); return Math.sqrt(2 / r - 1); };
            const vP = Math.sqrt((1 + e) / (1 - e));
            let body = part(id, 'orbit', `<ellipse cx="${cx}" cy="${num(cy, 1)}" rx="${A}" ry="${num(B, 1)}" style="fill:none;stroke:var(--fig-v)" stroke-width="2.4"/>`);
            if (axes) {
                body += part(id, 'axes', `${ln(cx - A - 34, cy, cx + A + 30, cy, 'ink', 1.3)}${ln(cx, cy - B - 18, cx, cy + B + 18, 'ink', 1.3)}`
                    + tx(cx - A - 10, cy + 22, 'P', { anchor: 'end', size: 21 }) + tx(cx + A + 8, cy + 22, 'A', { size: 21 })
                    + tx(cx + 8, cy - B - 4, 'B', { size: 21 }) + tx(cx + 8, cy + B + 20, 'C', { size: 21 }));
                body += part(id, 'foci', `${ln(S[0], S[1], cx, cy - B, 'pencil', 1.2, '4 4')}${ln(S[0], S[1], cx, cy + B, 'pencil', 1.2, '4 4')}${ln(cx + C, cy - 7, cx + C, cy + 7, 'ink', 1.4)}`
                    + tx(cx + C, cy + 24, 'S′', { anchor: 'middle', size: 20 }) + tx(S[0] - 4, cy + 28, 'S', { anchor: 'end', size: 20 }));
                body += dim(id, cx - A, cy + B + 44, cx + A, cy + B + 44) + tx(cx, cy + B + 70, '2a', { anchor: 'middle', size: 21 })
                    + dim(id, cx + A + 56, cy - B, cx + A + 56, cy + B) + tx(cx + A + 64, cy + 6, '2b', { size: 21 });
                body += part(id, 'sun', sunGlyph(S[0], S[1], 9));
                return figure(id, W, H, body, label, key([['orbit', 'elliptical orbit'], ['sun', 'Sun at the focus S'], ['foci', 'foci S and S′'], ['axes', 'major axis PA and minor axis BC']]));
            }
            body += part(id, 'sun', `${sunGlyph(S[0], S[1], 10)}${tx(S[0] + 4, S[1] - 22, 'S', { anchor: 'middle', size: 20 })}${tx(S[0] + 8, S[1] + 42, 'Sun', { anchor: 'middle', size: 21 })}`);
            if (p.at == null) {
                // the textbook moment: P just past aphelion, P′ a little later; the same Δt at perihelion sweeps an equal, fatter area
                const dM = 0.5, mP = Math.PI + 0.3, P = atM(mP), P2 = atM(mP + dM);
                const sec = (m0, m1) => shade([S, ...arcPts(m0, m1)], 'var(--fig-cliff, rgba(150,150,160,.45))') + poly([S, ...arcPts(m0, m1), S], 'ink', 1.4);
                body += part(id, 'sector', sec(mP, mP + dM) + tx((S[0] + P[0] + P2[0]) / 3 + 10, (S[1] + P[1] + P2[1]) / 3 - 14, 'ΔA', { size: 22 }));
                body += part(id, 'sector-p', sec(-dM / 2, dM / 2));
                const u = [S[0] - P[0], S[1] - P[1]], L = Math.hypot(...u), n = [u[0] / L, u[1] / L];
                body += part(id, 'r', tx((S[0] + P[0]) / 2 + 6, (S[1] + P[1]) / 2 + 26, 'r', { size: 22, weight: 700 }));
                const fm = [(S[0] + P[0]) / 2 + 60, (S[1] + P[1]) / 2 + 30];
                body += part(id, 'force', `${arr(id, fm[0] + n[0] * -22, fm[1] + n[1] * -22, fm[0] + n[0] * 22, fm[1] + n[1] * 22, 'a', 2.2)}${tx(fm[0] + 8, fm[1] + 30, 'F', { color: 'a', size: 22 })}`);
                // velocity arrows along the orbit, labels pushed outward (away from the centre) so they clear the curve
                const out = Q => { const dx = Q[0] - cx, dy = Q[1] - cy, L = Math.hypot(dx, dy) || 1; return [dx / L, dy / L]; };
                const vArrow = (Q, t, len) => { const o = out(Q), tip = [Q[0] + t[0] * len, Q[1] + t[1] * len];
                    return `${arr(id, Q[0], Q[1], tip[0], tip[1], 'v', 2.4)}${tx(tip[0] + o[0] * 16, tip[1] + o[1] * 16 + 6, 'v', { anchor: 'middle', color: 'v', size: 21, weight: 700 })}`; };
                body += part(id, 'velocity', vArrow(P, tangent(mP), 40) + vArrow(P2, tangent(mP + dM), 58));
                const o2 = out(P2);
                body += part(id, 'planet', `${ball(P2[0], P2[1], 6)}${tx(P2[0] - o2[1] * 0 + o2[0] * 16 - 10, P2[1] + o2[1] * 16, 'P′', { anchor: 'end', size: 20 })}${ball(P[0], P[1], 7)}${tx(P[0] + 12, P[1] + 8, 'P (Planet)', { size: 21 })}`);
                return figure(id, W, H, body, label, key([['orbit', 'orbit'], ['sun', 'Sun at a focus'], ['planet', 'planet at P, then P′'], ['sector', 'area ΔA swept in Δt'],
                    ['sector-p', 'area swept in the same Δt near the Sun'], ['r', 'r from the Sun'], ['force', 'force F towards the Sun'], ['velocity', 'velocity v']]));
            }
            // played: twelve equal times per orbit; each slice the radius sweeps is shaded, alternate colours
            const T = p.period || 8, M = 2 * Math.PI * p.at / T, slice = 2 * Math.PI / 12, done = Math.floor(M / slice);
            let sw = '';
            for (let k = Math.max(0, done - 11); k <= done; k++) {
                const m0 = k * slice, m1 = Math.min(M, (k + 1) * slice);
                if (m1 <= m0) continue;
                sw += shade([S, ...arcPts(m0, m1, 24)], k % 2 ? 'var(--amber)' : 'var(--fig-v)', k === done ? 0.16 : 0.26);
            }
            body = part(id, 'sweeps', sw) + body;
            const Pn = atM(M), tn = tangent(M), len = 26 + 60 * speed(M) / vP;
            body += part(id, 'r', ln(S[0], S[1], Pn[0], Pn[1], 'ink', 1.4));
            body += part(id, 'velocity', `${arr(id, Pn[0], Pn[1], Pn[0] + tn[0] * len, Pn[1] + tn[1] * len, 'v', 2.4)}`);
            body += part(id, 'planet', ball(Pn[0], Pn[1], 8));
            body += tx(14, 24, `time = ${(p.at / T).toFixed(2)} T`, { size: 19, weight: 700 }) + tx(14, 46, 'each slice: T/12', { size: 17, color: 'pencil' });
            return figure(id, W, H, body, label, key([['orbit', 'orbit'], ['sun', 'Sun'], ['planet', 'planet now'], ['velocity', 'velocity (longer = faster)'], ['sweeps', 'areas swept in equal times']]));
        }
    });

    /* Fig 7.1 (b)  drawing an ellipse with a string pinned at the foci; Play: the pencil goes round */
    reg('ellipse_draw', {
        title: 'Drawing an ellipse with a string pinned at the two foci',
        use_when: 'What an ellipse is: for every point T on it, F₁T + TF₂ is the same (the length of the string, 2a); foci F₁, F₂, centre O, P and A.',
        params: {
            e: { type: 'number', required: true, min: 0, max: 0.9, desc: 'eccentricity' },
            a: { type: 'number', min: 0.1, desc: 'semi-major axis, cm (default 5; for the numbers)' },
            phi: { type: 'number', desc: 'where the pencil is, degrees round from A (default 70)' },
            at: { type: 'number', min: 0, desc: 'time when played, s (set by Play)' }
        },
        parts: 'axes, ellipse, string, pencil, foci',
        example: { e: 0.75 },
        controls: [{ param: 'e', label: 'e', min: 0, max: 0.9, step: 0.05 }],
        animate: { param: 'at', end: () => 6, label: 't' },
        readout(p) {
            const a = p.a || 5, b = a * Math.sqrt(1 - p.e * p.e), c = a * p.e, f = ((p.phi != null ? p.phi : 70) + (p.at || 0) * 60) * Math.PI / 180;
            const T = [a * Math.cos(f), b * Math.sin(f)], d1 = Math.hypot(T[0] + c, T[1]), d2 = Math.hypot(T[0] - c, T[1]);
            return [['F₁T', fmt(d1, 'cm')], ['TF₂', fmt(d2, 'cm')], ['F₁T + TF₂ (the string)', fmt(d1 + d2, 'cm'), 'good'], ['2a', fmt(2 * a, 'cm')]];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const cx = 280, A = 170, B = A * Math.sqrt(1 - p.e * p.e), C = A * p.e, cy = B + 70, W = 560, H = 2 * B + 120;
            const f0 = (p.phi != null ? p.phi : 70) * Math.PI / 180, f = f0 + (p.at || 0) * Math.PI / 3;
            const at = q => [cx + A * Math.cos(q), cy - B * Math.sin(q)], T = at(f), F1 = [cx - C, cy], F2 = [cx + C, cy];
            let body = part(id, 'axes', `${ln(cx - A - 70, cy, cx + A + 70, cy, 'ink', 1.4)}${ln(cx, cy - B - 60, cx, cy + B + 40, 'ink', 1.4)}`
                + tx(cx - A - 6, cy + 20, 'P', { anchor: 'end', size: 20 }) + tx(cx + A + 6, cy + 20, 'A', { size: 20 }) + tx(cx + 6, cy + 20, 'O', { size: 20 }));
            if (p.at == null) body += part(id, 'ellipse', `<ellipse cx="${cx}" cy="${num(cy, 1)}" rx="${A}" ry="${num(B, 1)}" style="fill:none;stroke:var(--ink)" stroke-width="2.2"/>`);
            else {
                const done = [], rest = [];
                for (let k = 0; k <= 120; k++) { done.push(at(f0 + (f - f0) * k / 120)); rest.push(at(f + (2 * Math.PI - (f - f0)) * k / 120)); }
                body += part(id, 'ellipse', `${f - f0 < 2 * Math.PI - 0.01 ? poly(rest, 'pencil', 1, '3 5') : ''}${poly(done, 'ink', 2.2)}`);
            }
            body += part(id, 'foci', `${ball(F1[0], F1[1], 3.5, 'var(--ink)')}${ball(F2[0], F2[1], 3.5, 'var(--ink)')}${tx(F1[0] + 6, cy + 20, 'F_1', { size: 19 })}${tx(F2[0] + 6, cy + 20, 'F_2', { size: 19 })}`);
            body += part(id, 'string', `${ln(F1[0], F1[1], T[0], T[1], 'v', 2)}${ln(T[0], T[1], F2[0], F2[1], 'v', 2)}`);
            // pencil: tip at T, leaning out from the centre
            const ux = (T[0] - cx) / (Math.hypot(T[0] - cx, T[1] - cy) || 1), uy = (T[1] - cy) / (Math.hypot(T[0] - cx, T[1] - cy) || 1);
            const d = [0.35 * ux, -1 + 0.35 * uy], dl = Math.hypot(...d), q = [d[0] / dl, d[1] / dl], nn = [-q[1] * 5, q[0] * 5];
            const tip = T, base = [T[0] + q[0] * 12, T[1] + q[1] * 12], top = [T[0] + q[0] * 50, T[1] + q[1] * 50];
            body += part(id, 'pencil', `<path d="M${num(tip[0], 1)},${num(tip[1], 1)} L${num(base[0] + nn[0], 1)},${num(base[1] + nn[1], 1)} L${num(top[0] + nn[0], 1)},${num(top[1] + nn[1], 1)} L${num(top[0] - nn[0], 1)},${num(top[1] - nn[1], 1)} L${num(base[0] - nn[0], 1)},${num(base[1] - nn[1], 1)} Z" style="fill:var(--fig-ruler, #F7E7B4);stroke:var(--ink)" stroke-width="1.4"/>`
                + tx(T[0] + (ux >= 0 ? 8 : -8), T[1] + (uy > 0 ? 22 : 18), 'T', { anchor: ux >= 0 ? 'start' : 'end', size: 20 }));
            return figure(id, W, H, body, label, key([['ellipse', 'ellipse'], ['foci', 'pins at the foci F₁ and F₂'], ['string', 'string F₁T + TF₂'], ['pencil', 'pencil at T'], ['axes', 'axes through the centre O']]));
        }
    });

    /* Fig 7.3  position vectors r₁, r₂ and r = r₂ − r₁ in three dimensions */
    reg('position_vectors_3d', {
        title: 'Two point masses: position vectors r₁, r₂ and r = r₂ − r₁',
        use_when: 'Vector form of Newton’s law of gravitation: r̂ points from m₁ to m₂, r = r₂ − r₁.',
        params: {
            p1: { type: 'array', desc: '[x, y, z] of m₁ (default [0.62, 0, 0.97])' },
            p2: { type: 'array', desc: '[x, y, z] of m₂ (default [1.55, 0, 0.84])' },
            force: { type: 'boolean', desc: 'also draw the force F on m₂, towards m₁ (opposite to r; not in the book’s figure)' }
        },
        parts: 'axes, r1, r2, r, masses, F',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const O = [170, 250], k = 130, P = v => [O[0] + k * (v[0] - 0.62 * v[1]), O[1] - k * (v[2] - 0.62 * v[1])];
            const m1 = P(p.p1 || [0.62, 0, 0.97]), m2 = P(p.p2 || [1.55, 0, 0.84]);
            let body = part(id, 'axes', `${arr(id, O[0], O[1], O[0] + 330, O[1], 'ink', 1.6)}${arr(id, O[0], O[1], O[0], O[1] - 205, 'ink', 1.6)}${arr(id, O[0], O[1], O[0] - 130, O[1] + 130, 'ink', 1.6)}`
                + tx(O[0] + 334, O[1] + 22, 'X', { size: 19 }) + tx(O[0] - 8, O[1] - 196, 'Z', { anchor: 'end', size: 19 }) + tx(O[0] - 140, O[1] + 130, 'Y', { anchor: 'end', size: 19 })
                + tx(O[0] + 4, O[1] + 26, 'O', { size: 22 }));
            body += part(id, 'r1', `${arr(id, O[0], O[1], m1[0], m1[1], 'v', 2.2)}${tx((O[0] + m1[0]) / 2 - 10, (O[1] + m1[1]) / 2, 'r_1', { anchor: 'end', size: 20, weight: 700, color: 'v' })}`);
            body += part(id, 'r2', `${arr(id, O[0], O[1], m2[0], m2[1], 'v', 2.2)}${tx((O[0] + m2[0]) / 2 + 8, (O[1] + m2[1]) / 2 + 22, 'r_2', { size: 20, weight: 700, color: 'v' })}`);
            const u = [m2[0] - m1[0], m2[1] - m1[1]], L = Math.hypot(...u);
            body += part(id, 'r', `${ln(m1[0], m1[1], m2[0], m2[1], 'ink', 1.6)}${arr(id, m1[0] + u[0] / L * 6, m1[1] + u[1] / L * 6, m1[0] + u[0] / L * 46, m1[1] + u[1] / L * 46, 'a', 2.4)}${tx(m1[0] + u[0] / L * 30, m1[1] + u[1] / L * 30 - 10, 'r', { anchor: 'middle', size: 21, weight: 700, color: 'a' })}`);
            if (p.force) body += part(id, 'F', `${arr(id, m2[0] - u[0] / L * 6, m2[1] - u[1] / L * 6, m2[0] - u[0] / L * 48, m2[1] - u[1] / L * 48 + 0.01, 'a', 2.4)}${tx(m2[0] - u[0] / L * 30, m2[1] - u[1] / L * 30 + 24, 'F', { anchor: 'middle', size: 21, weight: 700, color: 'a' })}`);
            body += part(id, 'masses', `${ball(m1[0], m1[1], 5, 'var(--ink)')}${ball(m2[0], m2[1], 5, 'var(--ink)')}${tx(m1[0] - 4, m1[1] - 12, 'm_1', { anchor: 'end', size: 20 })}${tx(m2[0] + 10, m2[1] + 2, 'm_2', { size: 20 })}`);
            return figure(id, 560, 410, body, label, key([['axes', 'axes'], ['masses', 'point masses m₁, m₂'], ['r1', 'position vector r₁'], ['r2', 'position vector r₂'], ['r', 'r = r₂ − r₁, from m₁ to m₂'], ['F', 'force F on m₂, towards m₁']]));
        }
    });

    /* Figs 7.4, 7.5, 7.9  point masses: forces on one of them, the resultant, sides and diagonals */
    function massPoint(p, ref) {
        if (Array.isArray(ref)) return ref;
        const m = (p.masses || []).find(q => q.id === ref);
        return m ? m.at : [0, 0];
    }
    function netForce(p, on) {
        const t = (p.masses || []).find(q => q.id === on);
        if (!t) return null;
        let fx = 0, fy = 0, sum = 0;
        (p.masses || []).forEach(q => {
            if (q === t) return;
            const dx = q.at[0] - t.at[0], dy = q.at[1] - t.at[1], r = Math.hypot(dx, dy);
            if (r < 1e-9) return;
            const f = (q.m != null ? q.m : 1) * (t.m != null ? t.m : 1) / (r * r);
            fx += f * dx / r; fy += f * dy / r; sum += f;
        });
        // a resultant below 0.1 % of the forces is zero (coordinates such as √3/2 are rounded)
        return Math.hypot(fx, fy) < 1e-3 * sum ? [0, 0] : [fx, fy];
    }
    reg('point_masses', {
        title: 'Point masses: gravitational forces on one of them, and their resultant',
        use_when: 'Superposition of gravitational forces: forces on a mass from several others, the resultant (zero at the centroid of equal masses), potential energy of a system of masses.',
        params: {
            masses: { type: 'array', required: true, desc: '{id, at [x, y] (y up), label, m (number, in units of m; default 1), pos (label place n|ne|e|se|s|sw|w|nw), color}' },
            edges: { type: 'array', desc: 'solid sides [[id, id], …]' },
            dotted: { type: 'array', desc: 'dotted lines [[id, id], …]' },
            arrows: { type: 'array', desc: '{from, to (an id or [x, y]), frac (0–1 of the way, default 1), label, label_frac, label_pos (n|ne|e|se|s|sw|w|nw), color, dashed}' },
            axes: { type: 'object', desc: '{at (an id or [x, y]), len, x, y}: dashed axes' },
            arcs: { type: 'array', desc: '{at, from, to (degrees, anticlockwise from +x), r, label}' },
            resultant: { type: 'string', desc: 'id of a mass: draw the net gravitational force on it (G = 1)' },
            texts: { type: 'array', desc: '{at [x, y], text, anchor, color}' }
        },
        parts: 'masses, edges, arrows, resultant, axes',
        example: { masses: [{ id: 'A', at: [0, 1], label: 'A' }, { id: 'B', at: [-0.866, -0.5], label: 'B' }, { id: 'C', at: [0.866, -0.5], label: 'C' }, { id: 'G', at: [0, 0], label: 'G', m: 2 }],
            edges: [['A', 'B'], ['B', 'C'], ['C', 'A']], resultant: 'G' },
        controls(p) {
            // the masses of named bodies can be changed (Example 7.2 (b): double the mass at A)
            return (p.masses || []).map((m, i) => ({ param: `masses.${i}.m`, label: `mass at ${m.label || m.id}`, min: 0.5, max: 4, step: 0.5, unit: '× m' }))
                .filter((c, i) => (p.masses[i] || {}).m != null);
        },
        readout(p) {
            if (!p.resultant) return [];
            const F = netForce(p, p.resultant);
            if (!F) return [];
            const mag = Math.hypot(F[0], F[1]), t = (p.masses || []).find(q => q.id === p.resultant);
            const rows = [[`net force on ${t.label || t.id} (× Gm²/unit²)`, fmt(mag), mag < 1e-6 ? 'good' : '']];
            if (mag > 1e-6) rows.push(['its direction (anticlockwise from +x)', `${fmt(Math.atan2(F[1], F[0]) * 180 / Math.PI)}°`]);
            return rows;
        },
        validate(p) {
            const e = checkParams(this.params, p);
            (p.masses || []).forEach((m, i) => { if (!Array.isArray(m.at) || m.at.length !== 2) e.push(`masses[${i}] needs at [x, y]`); });
            return e;
        },
        render(p, id, label) {
            const pts = (p.masses || []).map(m => m.at).concat((p.texts || []).map(t => t.at));
            const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]), axl = p.axes ? (p.axes.len || 0) : 0;
            if (p.axes) { const a = massPoint(p, p.axes.at); xs.push(a[0] + axl); ys.push(a[1] + axl); }
            const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
            const W = 560, k = Math.min(400 / ((x1 - x0) || 1), 300 / ((y1 - y0) || 1)), H = (y1 - y0) * k + 100;
            const S = q => [W / 2 + (q[0] - (x0 + x1) / 2) * k, 50 + (y1 - q[1]) * k], at = ref => S(massPoint(p, ref));
            let body = '';
            if (p.axes) {
                const a = at(p.axes.at), L = axl * k;
                body += part(id, 'axes', `${arr(id, a[0], a[1], a[0] + L, a[1], 'v', 1.4, true)}${arr(id, a[0], a[1], a[0], a[1] - L, 'v', 1.4, true)}${tx(a[0] + L + 8, a[1] + 6, p.axes.x || 'x', { size: 20 })}${tx(a[0] + 8, a[1] - L + 4, p.axes.y || 'y', { size: 20 })}`);
            }
            body += part(id, 'edges', (p.edges || []).map(([a, b]) => { const A = at(a), B = at(b); return ln(A[0], A[1], B[0], B[1], 'ink', 1.8); }).join('')
                + (p.dotted || []).map(([a, b]) => { const A = at(a), B = at(b); return ln(A[0], A[1], B[0], B[1], 'pencil', 1.4, '2 4'); }).join(''));
            (p.arcs || []).forEach(c => {
                const A = at(c.at), r = c.r || 28, mid = (c.from + c.to) / 2 * Math.PI / 180;
                body += arc(A[0], A[1], r, c.from, c.to, 'ink', 1.4) + (c.label ? tx(A[0] + (r + 14) * Math.cos(mid), A[1] - (r + 14) * Math.sin(mid) + 6, c.label, { anchor: 'middle', size: 18 }) : '');
            });
            let ar = '';
            (p.arrows || []).forEach(a => {
                const A = at(a.from), B = at(a.to), f = a.frac != null ? a.frac : 1, u = [B[0] - A[0], B[1] - A[1]], L = Math.hypot(...u) || 1;
                const end = [A[0] + u[0] * f - (f >= 1 ? u[0] / L * 8 : 0), A[1] + u[1] * f - (f >= 1 ? u[1] / L * 8 : 0)];
                ar += arr(id, A[0] + u[0] / L * 6, A[1] + u[1] / L * 6, end[0], end[1], a.color || 'ink', 1.8, a.dashed);
                if (a.label) {
                    const lf = a.label_frac != null ? a.label_frac : f, q = [A[0] + u[0] * lf, A[1] + u[1] * lf], side = u[0] >= 0 ? 1 : -1;
                    const o = a.label_pos ? LABEL_AT[a.label_pos] : [side * 10, -8, side > 0 ? 'start' : 'end'];
                    ar += tx(q[0] + o[0], q[1] + o[1], a.label, { anchor: o[2], size: 17, color: a.color });
                }
            });
            body += part(id, 'arrows', ar);
            if (p.resultant) {
                const F = netForce(p, p.resultant), A = at(p.resultant), mag = F ? Math.hypot(F[0], F[1]) : 0;
                if (mag > 1e-6) {
                    const L = clamp(40 + 30 * Math.log2(1 + mag), 40, 130);
                    body += part(id, 'resultant', `${arr(id, A[0], A[1], A[0] + F[0] / mag * L, A[1] - F[1] / mag * L, 'green', 3)}${tx(A[0] + F[0] / mag * L + 8, A[1] - F[1] / mag * L, 'F_R', { color: 'green', size: 20, weight: 700 })}`);
                } else body += part(id, 'resultant', tx(A[0], A[1] + 52, 'F_R = 0', { anchor: 'middle', color: 'green', size: 19 }));
            }
            body += part(id, 'masses', (p.masses || []).map(m => {
                const [x, y] = S(m.at), o = LABEL_AT[m.pos || 'ne'] || LABEL_AT.ne;
                return `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${m.r || 6}" style="fill:${m.color ? cvar(m.color) : 'var(--ink)'}"/>` + (m.label ? tx(x + o[0], y + o[1], m.label, { anchor: o[2], size: 20 }) : '');
            }).join(''));
            (p.texts || []).forEach(t => { const [x, y] = S(t.at); body += tx(x, y, t.text, { anchor: t.anchor, size: t.size || 19, color: t.color }); });
            return figure(id, W, H, body, label, key([['masses', 'point masses'], ['arrows', 'forces / directions'], ['resultant', 'resultant force'], ['edges', 'sides'], ['axes', 'axes']]));
        }
    });

    /* Fig 7.6  Cavendish's experiment, schematic */
    reg('cavendish', {
        title: 'Cavendish’s experiment (schematic)',
        use_when: 'Measuring G: a light bar AB with small spheres hangs from a fine wire; large spheres S₁, S₂ beside them twist the wire; moved to S₁′, S₂′ the torque reverses.',
        params: { labels: { type: 'boolean', desc: 'letters A, B, S₁, S₂, S₁′, S₂′ (default true)' } },
        parts: 'support, wire, bar, big-spheres, other-side, path',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const cx = 280, cy = 220, Lb = 190, lab = p.labels !== false;
            const hatch = `<defs><pattern id="${id}-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" style="stroke:var(--ink)" stroke-width="1.4"/></pattern></defs>`;
            let body = hatch + part(id, 'support', ceiling(cx - 30, cx + 30, 26));
            body += part(id, 'wire', `${ln(cx, 26, cx, cy, 'ink', 1.6)}<path d="M${cx - 10},92 a10,6 0 1,0 20,0" style="fill:none;stroke:var(--ink)" stroke-width="1.5"/>${arr(id, cx + 10, 92, cx + 11, 87, 'ink', 1.5)}`);
            body += part(id, 'path', `<ellipse cx="${cx}" cy="${cy}" rx="${Lb}" ry="46" style="fill:none;stroke:var(--pencil)" stroke-width="1.4" stroke-dasharray="2 5"/>`);
            body += part(id, 'bar', `${ln(cx - Lb, cy, cx + Lb, cy, 'ink', 2.2)}${ball(cx - Lb, cy, 5, 'var(--ink)')}${ball(cx + Lb, cy, 5, 'var(--ink)')}`
                + (lab ? tx(cx - Lb - 10, cy + 6, 'A', { anchor: 'end', size: 20, weight: 700 }) + tx(cx + Lb + 10, cy + 6, 'B', { size: 20, weight: 700 }) : ''));
            const big = (x, y) => `<circle cx="${x}" cy="${y}" r="19" style="fill:url(#${id}-hatch);stroke:var(--ink)" stroke-width="1.6"/>`;
            const ghost = (x, y) => `<circle cx="${x}" cy="${y}" r="19" style="fill:none;stroke:var(--ink)" stroke-width="1.4" stroke-dasharray="4 3"/>`;
            body += part(id, 'big-spheres', big(cx - Lb + 4, cy + 56) + big(cx + Lb - 4, cy - 56) + (lab ? tx(cx - Lb - 20, cy + 50, 'S_1', { anchor: 'end', size: 19 }) + tx(cx + Lb + 20, cy - 60, 'S_2', { size: 19 }) : ''));
            body += part(id, 'other-side', ghost(cx - Lb + 4, cy - 56) + ghost(cx + Lb - 4, cy + 56) + (lab ? tx(cx - Lb - 20, cy - 60, 'S_1′', { anchor: 'end', size: 19 }) + tx(cx + Lb + 20, cy + 50, 'S_2′', { size: 19 }) : ''));
            return figure(id, 560, 320, body, label, key([['support', 'rigid support'], ['wire', 'fine wire (twists)'], ['bar', 'bar AB with small spheres'], ['big-spheres', 'large spheres S₁, S₂'],
                ['other-side', 'large spheres moved to S₁′, S₂′'], ['path', 'path the small spheres turn along']]));
        }
    });

    /* Figs 7.7, 7.8  g at a height h above, or a depth d below, the Earth's surface */
    reg('earth_g', {
        title: 'Acceleration due to gravity above and below the Earth’s surface',
        use_when: 'g at a height h: g(h) = GM_E/(R_E + h)² ≈ g(1 − 2h/R_E); g at a depth d: only the sphere of radius R_E − d pulls, g(d) = g(1 − d/R_E); g is largest at the surface.',
        params: {
            mode: { type: 'string', required: true, enum: ['height', 'depth'], desc: 'a point above the surface or inside the Earth' },
            h: { type: 'number', min: 0, desc: 'height above the surface, km (mode height)' },
            d: { type: 'number', min: 0, desc: 'depth below the surface, km (mode depth)' },
            style: { type: 'string', enum: ['mine', 'shell'], desc: 'depth only — mine: mass m at P on the inner sphere, r and R_E (Fig 7.7); shell: d at the top, M_s and M_E (Fig 7.8 b)' },
            R: { type: 'number', min: 1, desc: 'radius of the Earth, km (default 6400)' },
            g: { type: 'number', min: 0.1, desc: 'g at the surface (default 9.8)' }
        },
        parts: 'earth, inner, point, radius, height, depth, surface',
        example: { mode: 'depth', d: 1700, style: 'mine' },
        controls(p) {
            const R = p.R || 6400;
            return p.mode === 'height' ? [{ param: 'h', label: 'h', min: 0, max: 2 * R, step: 100, unit: 'km' }] : [{ param: 'd', label: 'd', min: 0, max: R, step: 100, unit: 'km' }];
        },
        readout(p) {
            const R = p.R || 6400, g = p.g || G;
            if (p.mode === 'height') {
                const h = p.h || 0, x = (R / (R + h)) ** 2;
                return [['g(h) / g = R_E² / (R_E + h)²', fmt(x)], ['g(h)', fmt(g * x, 'm/s²'), 'good'], ['small-h formula g(1 − 2h/R_E)', fmt(g * (1 - 2 * h / R), 'm/s²'), h / R > 0.1 ? 'bad' : 'note']];
            }
            const d = Math.min(p.d || 0, R);
            return [['g(d) / g = 1 − d/R_E', fmt(1 - d / R)], ['g(d)', fmt(g * (1 - d / R), 'm/s²'), 'good']];
        },
        validate(p) { const e = checkParams(this.params, p); if (p.mode === 'depth' && (p.d || 0) > (p.R || 6400)) e.push('d must be ≤ R'); return e; },
        render(p, id, label) {
            const R = p.R || 6400, up = p.mode === 'height';
            const Rp = up ? 115 : 135, cx = up ? 230 : 250, cy = up ? 230 : 175, W = 560, H = up ? 370 : 340;
            const earth = `<circle cx="${cx}" cy="${cy}" r="${Rp}" style="fill:var(--fig-cliff, rgba(150,150,160,.35));stroke:var(--ink)" stroke-width="2"/>`;
            const surf = (ang, lx, ly) => { const a = ang * Math.PI / 180, sx = cx + Rp * Math.cos(a), sy = cy - Rp * Math.sin(a); return part(id, 'surface', `${arr(id, lx - 4, ly + 6, sx + 3, sy - 3, 'ink', 1.4)}${tx(lx, ly, 'Earth’s surface', { size: 19 })}`); };
            let body = part(id, 'earth', earth);
            if (up) {
                const hp = Math.min(150, (p.h || 0) / R * Rp), top = cy - Rp - hp;
                body += part(id, 'radius', `${ball(cx, cy, 3, 'var(--ink)')}${ln(cx, cy, cx + Rp * 0.71, cy + Rp * 0.71, 'ink', 1.8)}${tx(cx + Rp * 0.36 + 10, cy + Rp * 0.36 + 2, 'R_E', { size: 19, weight: 700 })}`);
                body += part(id, 'height', `${ln(cx, cy - Rp, cx, top, 'ink', 1.8)}${ball(cx, top, 4, 'var(--ink)')}${tx(cx + 8, (cy - Rp + top) / 2 + 7, 'h', { size: 20, weight: 700 })}`);
                body += surf(55, cx + 90, cy - Rp - 20);
                return figure(id, W, H, body, label, key([['earth', 'Earth'], ['radius', 'radius R_E'], ['height', 'height h above the surface'], ['surface', 'Earth’s surface']]));
            }
            const d = Math.min(p.d || 0, R), rp = Rp * (1 - d / R);
            body += part(id, 'inner', `<circle cx="${cx}" cy="${cy}" r="${num(Math.max(rp, 0.5), 1)}" style="fill:rgba(120,120,130,.22);stroke:var(--ink)" stroke-width="1.6" stroke-dasharray="6 5"/>`);
            if (p.style === 'shell') {
                body += part(id, 'depth', `${ln(cx, cy - Rp, cx, cy - rp, 'ink', 2.2)}${tx(cx + 8, cy - (Rp + rp) / 2 + 7, 'd', { size: 20, weight: 700 })}`);
                body += part(id, 'radius', `${ln(cx, cy, cx + Rp * 0.71, cy + Rp * 0.71, 'ink', 1.8)}${tx(cx + Rp * 0.36 + 8, cy + Rp * 0.36 - 2, 'R_E', { size: 19, weight: 700 })}`);
                body += tx(cx - rp + 8, cy + 6, 'M_s', { size: 19 }) + tx(cx + Rp + 6, cy + 6, 'M_E', { size: 19 });
                body += surf(60, cx + 70, cy - Rp - 14);
                return figure(id, W, H, body, label, key([['earth', 'Earth, mass M_E'], ['inner', 'smaller sphere of radius R_E − d, mass M_s'], ['depth', 'depth d'], ['radius', 'radius R_E'], ['surface', 'Earth’s surface']]));
            }
            const a = 62 * Math.PI / 180, P = [cx + rp * Math.cos(a), cy - rp * Math.sin(a)], b = 18 * Math.PI / 180;
            body += part(id, 'point', `${ln(cx, cy, P[0], P[1], 'ink', 1.3, '2 3')}${ball(P[0], P[1], 7)}${tx(P[0] - 2, P[1] - 14, 'P', { anchor: 'middle', size: 20 })}${tx(P[0] + 12, P[1] + 2, 'm', { size: 20 })}`
                + tx(cx + rp * 0.5 * Math.cos(a) - 14, cy - rp * 0.5 * Math.sin(a), 'r', { anchor: 'end', size: 19 }));
            body += part(id, 'radius', `${ball(cx, cy, 3, 'var(--fig-v)')}${arr(id, cx, cy, cx + Rp * Math.cos(b), cy - Rp * Math.sin(b), 'v', 2)}${tx(cx + Rp * 0.55 * Math.cos(b), cy - Rp * 0.55 * Math.sin(b) - 10, 'R_E', { size: 19, weight: 700 })}${tx(cx - 8, cy + 26, 'O', { size: 20 })}`);
            if (rp < Rp - 8) body += part(id, 'depth', `${dim(id, cx + rp, cy + 12, cx + Rp, cy + 12)}${tx((cx + rp + cx + Rp) / 2, cy + 38, 'd', { anchor: 'middle', size: 21 })}`);
            body += tx(cx + rp * 0.25, cy + rp * 0.78, 'M_r', { size: 19 });
            body += surf(45, cx + Rp * 0.71 + 30, cy - Rp * 0.71 - 26);
            return figure(id, W, H, body, label, key([['earth', 'Earth'], ['inner', 'sphere of radius r = R_E − d'], ['point', 'mass m at P, at depth d'], ['radius', 'radius R_E'], ['depth', 'depth d'], ['surface', 'Earth’s surface']]));
        }
    });

    /* Fig 7.10  two fixed spheres M and 4M; the neutral point N */
    reg('two_spheres', {
        title: 'Two fixed spheres, a projectile between them and the neutral point N',
        use_when: 'Neutral point where two gravitational pulls cancel; least speed to cross it (energy conservation), Example 7.4.',
        params: {
            M2: { type: 'number', min: 0.1, desc: 'mass of the second sphere in units of M (default 4)' },
            sep: { type: 'number', min: 2.5, desc: 'centre-to-centre distance in units of R (default 6)' }
        },
        parts: 'sphere-1, sphere-2, projectile, neutral, dims',
        example: { M2: 4, sep: 6 },
        controls: [{ param: 'M2', label: 'second mass', min: 1, max: 9, step: 0.5, unit: '× M' }, { param: 'sep', label: 'separation', min: 3, max: 10, step: 0.5, unit: '× R' }],
        readout(p) {
            const m2 = p.M2 || 4, s = p.sep || 6, rN = s / (1 + Math.sqrt(m2)), v2 = 2 * (1 + m2 / (s - 1) - 1 / rN - m2 / (s - rN));
            return [['neutral point ON = r', fmt(rN) + ' R'], ['least speed v = √(…) in √(GM/R)', v2 > 0 ? fmt(Math.sqrt(v2)) : '0', 'good']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const m2 = p.M2 || 4, s = p.sep || 6, k = 440 / (s + 2), R = k, O = [60 + R, 110], Cc = [60 + R + s * k, 110], rN = s / (1 + Math.sqrt(m2)), N = [O[0] + rN * k, 110];
            const sphere = (c, fill, name, letter) => `<circle cx="${num(c[0], 1)}" cy="${c[1]}" r="${num(R, 1)}" style="fill:${fill};stroke:var(--ink)" stroke-width="1.6"/>`
                + `${ln(c[0], c[1], c[0] + R * 0.5, c[1] - R * 0.87, 'ink', 1.4)}${tx(c[0] - R * 0.35, c[1] - 6, name, { anchor: 'middle', size: 18 })}${tx(c[0] + R * 0.36, c[1] - R * 0.5, 'R', { size: 17 })}${tx(c[0] + 2, c[1] + 22, letter, { size: 17 })}${ball(c[0], c[1], 2.5, 'var(--ink)')}`;
            let body = part(id, 'sphere-1', sphere(O, 'rgba(110,180,230,.35)', 'M', 'O')) + part(id, 'sphere-2', sphere(Cc, 'var(--fig-cliff, rgba(150,150,160,.35))', `${fmt(m2)}M`, 'C'));
            body += ln(O[0] + R, 110, Cc[0] - R, 110, 'ink', 1.2, '5 4');
            const mx = O[0] + R + 12;
            body += part(id, 'projectile', `${ball(mx, 104, 4, 'var(--ink)')}${tx(mx, 92, 'm', { anchor: 'middle', size: 17 })}${arr(id, mx + 8, 104, mx + 40, 104, 'ink', 1.6)}${tx(mx + 24, 96, 'v', { anchor: 'middle', size: 17 })}`);
            body += part(id, 'neutral', `${ball(N[0], 110, 4, 'var(--ink)')}${tx(N[0] + 4, 100, 'N', { size: 18 })}`);
            body += part(id, 'dims', `${dim(id, O[0], 190, N[0], 190)}${tx((O[0] + N[0]) / 2, 182, 'r', { anchor: 'middle', size: 18 })}${dim(id, O[0], 230, Cc[0], 230)}${tx((O[0] + Cc[0]) / 2, 222, `${fmt(s)}R`, { anchor: 'middle', size: 18 })}`);
            return figure(id, 560, 260, body, label, key([['sphere-1', 'sphere of mass M'], ['sphere-2', 'sphere of mass 4M'], ['projectile', 'projectile m with speed v'], ['neutral', 'neutral point N'], ['dims', 'distances']]));
        }
    });

    /* Fig 7.11  a hemispherical shell; arrows at its centre C and at a point P (Exercises 7.10, 7.11) */
    reg('hemisphere_shell', {
        title: 'Hemispherical shell with direction arrows at the centre C and at a point P',
        use_when: 'Direction of the gravitational intensity of a hemispherical shell at its centre and on its flat face (Exercises 7.10, 7.11) — the figure only offers the choices.',
        params: { point: { type: 'boolean', desc: 'draw P and its arrows d, e, f, g (default true)' } },
        parts: 'shell, rim, centre-arrows, point-arrows',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const cx = 280, cy = 110, rx = 170, ry = 36;
            let body = part(id, 'shell', `<path d="M${cx - rx},${cy} C${cx - rx + 20},${cy + 150} ${cx - 70},${cy + 190} ${cx},${cy + 190} C${cx + 70},${cy + 190} ${cx + rx - 20},${cy + 150} ${cx + rx},${cy} Z" style="fill:rgba(110,190,235,.6);stroke:var(--ink)" stroke-width="1.6"/>`);
            body += part(id, 'rim', `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" style="fill:rgba(200,200,205,.9);stroke:var(--ink)" stroke-width="1.6"/>`);
            const C = [cx, cy], A = (x, y, dx, dy, s) => `${arr(id, x, y, x + dx, y + dy, 'ink', 1.8)}${tx(x + dx * 1.25 + (dx > 0 ? 4 : dx < 0 ? -4 : 6), y + dy * 1.25 + (dy > 0 ? 10 : dy < 0 ? -2 : 6), s, { anchor: dx < 0 ? 'end' : 'start', size: 18, weight: 700 })}`;
            body += part(id, 'centre-arrows', `${ball(C[0], C[1], 3.5, 'var(--ink)')}${tx(C[0] - 10, C[1] + 6, 'C', { anchor: 'end', size: 18, weight: 700 })}${A(C[0], C[1], 30, 0, 'a')}${A(C[0], C[1], 0, -26, 'b')}${A(C[0], C[1], 0, 26, 'c')}`);
            if (p.point !== false) {
                const P = [cx - 80, cy - 4];
                body += part(id, 'point-arrows', `${ball(P[0], P[1], 3.5, 'var(--ink)')}${tx(P[0] - 8, P[1] - 8, 'P', { anchor: 'end', size: 18, weight: 700 })}${A(P[0], P[1], -20, 20, 'd')}${A(P[0], P[1], 0, 26, 'e')}${A(P[0], P[1], 28, 4, 'f')}${A(P[0], P[1], 24, -20, 'g')}`);
            }
            return figure(id, 560, 320, body, label, key([['shell', 'hemispherical shell'], ['rim', 'flat face'], ['centre-arrows', 'arrows a, b, c at the centre C'], ['point-arrows', 'arrows d, e, f, g at P']]));
        }
    });

    /* ======================================================================
       Class 11, Units and Measurement (Ch 1)
       ====================================================================== */
    const HINTS = { type: 'boolean', desc: 'false: no highlighted division, no part names (for questions: the student reads the scale)' };
    const leader = (x1, y1, x2, y2, s, anchor = 'start') => `${ln(x1, y1, x2, y2, 'pencil', 1)}${tx(x2 + (anchor === 'end' ? -4 : anchor === 'middle' ? 0 : 4), y2 + (y2 < y1 ? -2 : 12), s, { anchor, size: 15, color: 'pencil' })}`;

    /* Fig 1.1  plane angle dθ = ds/r and solid angle dΩ = dA/r² */
    reg('angle_measure', {
        title: 'Plane angle (radian) and solid angle (steradian)',
        use_when: 'Definitions of the radian, dθ = ds/r, and the steradian, dΩ = dA/r²; both dimensionless.',
        params: {
            mode: { type: 'string', required: true, enum: ['plane', 'solid'], desc: 'plane angle (Fig 1.1 a) or solid angle (Fig 1.1 b)' },
            r: { type: 'number', min: 0.01, desc: 'radius, m (with values: true)' },
            s: { type: 'number', min: 0, desc: 'arc length, m (plane)' },
            A: { type: 'number', min: 0, desc: 'area on the sphere, m² (solid)' },
            values: { type: 'boolean', desc: 'true: numbers instead of the symbols r, ds, dA' }
        },
        parts: 'radius, arc, angle, cone, patch',
        example: { mode: 'plane' },
        controls(p) {
            return p.mode === 'solid' ? [{ param: 'r', label: 'r', min: 1, max: 10, step: 0.5, unit: 'm' }, { param: 'A', label: 'A', min: 1, max: 60, step: 1, unit: 'm²' }]
                : [{ param: 'r', label: 'r', min: 1, max: 10, step: 0.5, unit: 'm' }, { param: 's', label: 's', min: 0.5, max: 12, step: 0.5, unit: 'm' }];
        },
        readout(p) {
            if (p.mode === 'solid') {
                if (!(p.r && p.A != null)) return [];
                const w = p.A / (p.r * p.r);
                return [['Ω = A / r²', fmt(w, 'sr'), 'good'], ['fraction of the whole sphere (4π sr)', fmt(w / (4 * Math.PI))]];
            }
            if (!(p.r && p.s != null)) return [];
            const th = p.s / p.r;
            return [['θ = s / r', fmt(th, 'rad'), 'good'], ['in degrees (× 180/π)', `${fmt(th * 180 / Math.PI)}°`]];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const vals = p.values && p.r;
            if (p.mode !== 'solid') {
                const th = vals && p.s != null ? clamp(p.s / p.r, 0.05, 2.6) : 0.5, O = [90, 210], R = 300;
                const E = a => [O[0] + R * Math.cos(a), O[1] - R * Math.sin(a)], A1 = E(0.04), A2 = E(0.04 + th);
                let body = part(id, 'radius', `${ln(O[0], O[1], A1[0], A1[1], 'ink', 2)}${ln(O[0], O[1], A2[0], A2[1], 'ink', 2)}${tx((O[0] + A2[0]) / 2 - 6, (O[1] + A2[1]) / 2 - 10, vals ? `r = ${fmt(p.r, 'm')}` : 'r', { anchor: 'end', size: 21 })}`);
                body += part(id, 'arc', `${arc(O[0], O[1], R, 0.04 * 180 / Math.PI, (0.04 + th) * 180 / Math.PI, 'v', 2.4)}${tx(O[0] + (R + 14) * Math.cos(0.04 + th / 2), O[1] - (R + 14) * Math.sin(0.04 + th / 2) + 6, vals ? `s = ${fmt(p.s, 'm')}` : 'ds', { size: 21, color: 'v' })}`);
                body += part(id, 'angle', `${arc(O[0], O[1], 42, 0.04 * 180 / Math.PI, (0.04 + th) * 180 / Math.PI, 'a', 1.8)}${tx(O[0] + 50 * Math.cos(0.04 + th / 2) + 4, O[1] - 50 * Math.sin(0.04 + th / 2) + 6, vals ? 'θ' : 'dθ', { size: 20, color: 'a' })}`);
                body += tx(O[0] - 12, O[1] + 6, 'O', { anchor: 'end', size: 20 }) + tx(280, 252, vals ? 'θ = s/r radian' : 'dθ = ds/r radian', { anchor: 'middle', size: 20 });
                return figure(id, 560, 270, body, label, key([['radius', 'radius r'], ['arc', 'arc ds'], ['angle', 'angle dθ']]));
            }
            // solid angle: a cone from O to a small patch of a sphere of radius r centred at O
            const O = [80, 150], cx = 400, h = 92, w = 30, bulge = 18;
            const TL = [cx - w, O[1] - h], BL = [cx - w, O[1] + h], TR = [cx + w, O[1] - h + 22], BR = [cx + w, O[1] + h - 22];
            const patch = `M${TL[0]},${TL[1]} Q${TL[0] + bulge * 2},${O[1]} ${BL[0]},${BL[1]} Q${cx},${BL[1] + 6} ${BR[0]},${BR[1]} Q${BR[0] + bulge * 2},${O[1]} ${TR[0]},${TR[1]} Q${cx},${TL[1] - 2} ${TL[0]},${TL[1]} Z`;
            let body = part(id, 'patch', `<path d="${patch}" style="fill:rgba(110,180,230,.25);stroke:var(--ink)" stroke-width="1.8"/>${tx(cx + 2, O[1] - h + 54, vals ? `A = ${fmt(p.A, 'm²')}` : 'dA', { anchor: 'middle', size: 20 })}`);
            body += part(id, 'cone', [TL, BL, TR, BR].map(q => ln(O[0], O[1], q[0], q[1], 'ink', 1.6)).join('') + ln(O[0], O[1], cx + w + 24, O[1], 'pencil', 1.3, '6 5')
                + tx((O[0] + TL[0]) / 2, (O[1] + TL[1]) / 2 - 10, vals ? `r = ${fmt(p.r, 'm')}` : 'r', { anchor: 'middle', size: 21 }));
            const k = 0.3, q = (P) => [O[0] + (P[0] - O[0]) * k, O[1] + (P[1] - O[1]) * k];
            body += part(id, 'angle', `<path d="M${q(TL).join(',')} L${q(TR).join(',')} L${q(BR).join(',')} L${q(BL).join(',')} Z" style="fill:rgba(220,90,70,.18);stroke:var(--fig-a)" stroke-width="1.6"/>${tx(q(TL)[0] + 22, q(TL)[1] + 30, vals ? 'Ω' : 'dΩ', { size: 20, color: 'a' })}`);
            body += tx(O[0] - 12, O[1] + 6, 'O', { anchor: 'end', size: 20 }) + tx(280, 284, vals ? 'Ω = A/r² steradian' : 'dΩ = dA/r² steradian', { anchor: 'middle', size: 20 });
            return figure(id, 560, 300, body, label, key([['cone', 'cone from O, slant r'], ['patch', 'area dA on the sphere'], ['angle', 'solid angle dΩ']]));
        }
    });

    /* Vernier callipers (beyond the book's figures; Exercise 1.? mentions 20 divisions): full view + magnified scales */
    function vernierState(p) {
        const n = p.n || 10, lc = 1 / n, target = (p.reading != null ? p.reading : 0) * 10 + (p.zero_error || 0) * lc;   // mm on the main scale
        // played: the jaw slides from closed to the length; with no object (a zero-error check) it closes from 1.5 cm open
        const zeroPos = (p.zero_error || 0) * lc, start = (p.reading || 0) > 0 ? zeroPos : zeroPos + 15, P0 = p.at != null ? start + (target - start) * Math.min(1, p.at / 3) : target;
        const P = Math.round(P0 * n) / n, msr = Math.floor(P + 1e-9), k = Math.round((P - msr) * n);
        // J: how far the jaws are open; the vernier scale sits at P = J + zero error (a zero error is an offset scale, the jaws still touch)
        return { n, lc, P, J: Math.max(0, P - zeroPos), msr: k === n ? msr + 1 : msr, vsc: k % n, target };
    }
    reg('vernier_caliper', {
        title: 'Vernier callipers: main scale, vernier scale, least count and zero error',
        use_when: 'Reading vernier callipers: least count = 1 MSD − 1 VSD; reading = MSR + VSC × LC; positive and negative zero error and the corrected reading.',
        params: {
            reading: { type: 'number', required: true, min: 0, max: 4, desc: 'true length of the object, cm (0 with no object: jaws closed, to show the zero error)' },
            n: { type: 'number', min: 5, max: 50, desc: 'vernier divisions (n VSD = n − 1 MSD; default 10, so LC = 0.1 mm)' },
            zero_error: { type: 'number', desc: 'zero error in vernier divisions: + when the vernier 0 is right of the main 0 with the jaws closed' },
            object: { type: 'boolean', desc: 'draw the cylinder between the jaws (default: when reading > 0)' },
            hints: HINTS,
            at: { type: 'number', min: 0, desc: 'time when played (set by Play): the jaw slides open over 3 s' }
        },
        parts: 'main-scale, vernier, fixed-jaw, moving-jaw, object, zoom, match',
        example: { reading: 2.34, n: 10 },
        controls: [{ param: 'reading', label: 'length', min: 0, max: 4, step: 0.01, unit: 'cm' }, { param: 'zero_error', label: 'zero error', min: -5, max: 5, step: 1, unit: 'div' },
            { param: 'n', label: 'vernier divisions', min: 10, max: 20, step: 10 }],
        animate: { param: 'at', end: () => 3, label: 't' },
        readout(p) {
            const s = vernierState(p), obs = s.msr + s.vsc * s.lc, ze = (p.zero_error || 0) * s.lc;
            return [['least count = 1 MSD − 1 VSD = 1 mm / n', fmt(s.lc, 'mm')], ['main scale reading (MSR)', fmt(s.msr, 'mm')], ['vernier division that lines up (VSC)', String(s.vsc)],
                ['observed = MSR + VSC × LC', `${fmt(obs, 'mm')}`], ['zero error', `${ze > 0 ? '+' : ''}${fmt(ze, 'mm')}`],
                ['corrected = observed − zero error', `${fmt(obs - ze, 'mm')} = ${fmt((obs - ze) / 10, 'cm')}`, 'good']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const s = vernierState(p), n = s.n, hints = p.hints !== false, W = 600;
            // overview: 7 px per mm
            const k = 7, x0 = 90, X = mm => x0 + mm * k, xs = X(s.P), xj = X(s.J), yb = 70, ys = 92;
            let body = part(id, 'main-scale', `<rect x="${x0 - 40}" y="${yb - 26}" width="${46 * k + 60}" height="26" rx="3" style="fill:var(--fig-ruler, #EDEFF2);stroke:var(--ink)" stroke-width="1.6"/>`
                + Array.from({ length: 46 }, (_, i) => ln(X(i), yb, X(i), yb - (i % 10 ? (i % 5 ? 5 : 8) : 12), 'ink', 1)).join('')
                + Array.from({ length: 5 }, (_, c) => tx(X(c * 10), yb - 14, String(c), { anchor: 'middle', size: 12 })).join(''));
            body += part(id, 'fixed-jaw', `<path d="M${x0 - 40},${yb} L${x0},${yb} L${x0},${yb + 100} L${x0 - 14},${yb + 100} L${x0 - 40},${yb + 30} Z" style="fill:var(--fig-cliff, rgba(150,150,160,.45));stroke:var(--ink)" stroke-width="1.6"/>`);
            const span = (n - 1) * k, plate = `<rect x="${num(xs - 10, 1)}" y="${yb}" width="${num(span + 30, 1)}" height="${ys - yb + 4}" style="fill:rgba(150,190,230,.45);stroke:var(--ink)" stroke-width="1.4"/>`;
            const vt = Array.from({ length: n + 1 }, (_, i) => ln(xs + i * span / n, yb, xs + i * span / n, yb + (i % 5 ? 5 : 8), 'ink', 1)).join('');
            body += part(id, 'moving-jaw', `${plate}<path d="M${num(xj, 1)},${ys + 4} L${num(xj + 34, 1)},${ys + 4} L${num(xj + 14, 1)},${yb + 100} L${num(xj, 1)},${yb + 100} Z" style="fill:rgba(150,190,230,.45);stroke:var(--ink)" stroke-width="1.6"/>`);
            body += part(id, 'vernier', vt);
            const obj = p.object != null ? p.object : (p.reading || 0) > 0.05;
            if (obj && xj - x0 > 3) body += part(id, 'object', `<rect x="${x0}" y="${yb + 52}" width="${num(xj - x0, 1)}" height="36" rx="10" style="fill:rgba(240,190,90,.55);stroke:var(--ink)" stroke-width="1.4"/>`);
            if (hints) body += leader(x0 - 30, yb - 20, x0 - 30, 22, 'main scale (mm, cm)', 'start') + leader(xs + span / 2, ys, xs + span / 2 + 30, ys + 26, 'vernier scale') + leader(x0 - 20, yb + 70, x0 - 70, yb + 110, 'fixed jaw', 'start')
                + leader(xj + 12, yb + 90, xj + 60, yb + 112, 'movable jaw');
            // magnified view of the scales
            const z = n <= 10 ? 30 : 21, top = 210, bh = 116, zx0 = 34, m0 = ((s.msr % 10) + 10) % 10 <= 3 ? Math.floor(s.msr / 10) * 10 - 1 : s.msr - 2,   // the whole vernier, and the cm mark when it is near
                ZX = mm => zx0 + (mm - m0) * z, zP = ZX(s.P), line = top + 56;
            let zb = `<defs><clipPath id="${id}-zc"><rect x="20" y="${top}" width="${W - 40}" height="${bh}"/></clipPath></defs>`;
            zb += `<rect x="20" y="${top}" width="${W - 40}" height="${bh}" rx="8" style="fill:var(--paper, #fff);stroke:var(--pencil)" stroke-width="1.2"/>`;
            let zc = `<rect x="20" y="${top + 8}" width="${W - 40}" height="${line - top - 8}" style="fill:var(--fig-ruler, #EDEFF2)"/><rect x="${num(zP - 14, 1)}" y="${line}" width="${num((n - 1) * z + 28, 1)}" height="44" style="fill:rgba(150,190,230,.35)"/>`;
            for (let mm = m0 - 1; mm <= m0 + n + 3; mm++) {
                const x = ZX(mm), big = mm % 10 === 0, mid = mm % 5 === 0;
                zc += ln(x, line, x, line - (big ? 26 : mid ? 18 : 12), 'ink', big ? 1.8 : 1.2);
                if (big) zc += tx(x, line - 32, String(mm / 10), { anchor: 'middle', size: 18, weight: 700 });
                else zc += tx(x, line - 15, String(((mm % 10) + 10) % 10), { anchor: 'middle', size: 10, color: 'pencil' });
            }
            const step = n <= 10 ? 1 : 5;
            for (let i = 0; i <= n; i++) {
                const x = zP + i * (n - 1) * z / n, lit = hints && i === s.vsc;
                zc += ln(x, line, x, line + (i % 5 ? 12 : 18), lit ? 'amber' : 'ink', lit ? 3 : 1.2);
                if (i % step === 0) zc += tx(x, line + 34, String(i), { anchor: 'middle', size: 16, color: lit ? 'amber' : undefined, weight: lit ? 700 : undefined });
            }
            zb += `<g clip-path="url(#${id}-zc)">${zc}</g>${ln(20, line, W - 20, line, 'ink', 1.4)}`;
            if (hints) {
                const xm = zP + s.vsc * (n - 1) * z / n;
                zb += part(id, 'match', `${ln(xm, top + 10, xm, top + bh - 4, 'amber', 1.2, '3 3')}${tx(Math.min(W - 30, xm + 6), top + bh - 8, 'lines up', { size: 15, color: 'amber' })}`);
                zb += tx(30, top + 20, 'main scale (magnified)', { size: 14, color: 'pencil' }) + tx(30, top + bh - 8, 'vernier', { size: 14, color: 'pencil' });
            }
            body += part(id, 'zoom', zb);
            return figure(id, W, top + bh + 10, body, label, key([['main-scale', 'main scale'], ['vernier', 'vernier scale'], ['fixed-jaw', 'fixed jaw'], ['moving-jaw', 'movable jaw'], ['object', 'object being measured'], ['zoom', 'scales magnified'], ['match', 'the division that lines up']]));
        }
    });

    /* Screw gauge: pitch, circular scale, least count and zero error; Play turns the thimble */
    function screwState(p) {
        const pitch = p.pitch || 1, n = p.n || 100, lc = pitch / n, zeroPos = (p.zero_error || 0) * lc;
        const target = (p.reading != null ? p.reading : 0) + zeroPos, end = screwEnd(p);
        // played: the thimble turns from closed to the reading; with no wire (a zero-error check) it closes from 2 mm open
        const start = (p.reading || 0) > 0 ? zeroPos : zeroPos + 2, P0 = p.at != null ? start + (target - start) * Math.min(1, p.at / end) : target;
        const P = p.at != null ? P0 : Math.round(P0 / lc) * lc, turns = P / pitch, psr = Math.floor(turns + 1e-9) * pitch, c = (turns - Math.floor(turns + 1e-9)) * n;
        return { pitch, n, lc, P, gap: Math.max(0, P - zeroPos), psr, c, csr: Math.round(c) % n };
    }
    function screwEnd(p) { return clamp(Math.abs((p.reading || 0) / (p.pitch || 1)) * 0.6, 2, 8); }
    reg('screw_gauge', {
        title: 'Screw gauge: pitch, circular scale, least count and zero error',
        use_when: 'Reading a screw gauge: least count = pitch / number of circular divisions; reading = linear scale + CSR × LC; zero error and backlash.',
        params: {
            reading: { type: 'number', required: true, min: 0, max: 6, desc: 'true diameter of the wire, mm (0 with no wire: anvil and spindle touching, to show the zero error)' },
            pitch: { type: 'number', min: 0.1, desc: 'pitch, mm (default 1)' },
            n: { type: 'number', min: 10, desc: 'divisions on the circular scale (default 100)' },
            zero_error: { type: 'number', desc: 'zero error in circular divisions: + when the circular 0 is past the reference line with the faces touching' },
            object: { type: 'boolean', desc: 'draw the wire between anvil and spindle (default: when reading > 0)' },
            hints: HINTS,
            at: { type: 'number', min: 0, desc: 'time when played (set by Play): the thimble turns from closed to the reading' }
        },
        parts: 'frame, anvil, spindle, sleeve, thimble, ratchet, object, line, zoom',
        example: { reading: 2.37, pitch: 1, n: 100 },
        controls: [{ param: 'reading', label: 'diameter', min: 0, max: 6, step: 0.01, unit: 'mm' }, { param: 'zero_error', label: 'zero error', min: -5, max: 5, step: 1, unit: 'div' },
            { param: 'pitch', label: 'pitch', min: 0.5, max: 1, step: 0.5, unit: 'mm' }],
        animate: { param: 'at', end: p => screwEnd(p), label: 't' },
        readout(p) {
            const s = screwState(p), obs = s.psr + s.csr * s.lc, ze = (p.zero_error || 0) * s.lc;
            return [['least count = pitch / n', fmt(s.lc, 'mm')], ['linear (main) scale reading', fmt(s.psr, 'mm')], ['circular division on the line (CSR)', String(s.csr)],
                ['observed = linear + CSR × LC', fmt(obs, 'mm')], ['zero error', `${ze > 0 ? '+' : ''}${fmt(ze, 'mm')}`], ['corrected = observed − zero error', fmt(obs - ze, 'mm'), 'good']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const s = screwState(p), hints = p.hints !== false, k = 20, ax = 140, af = 175, sl0 = 335, xf = af + s.gap * k, xth = sl0 + s.P * k;
            const band = (d, w) => `<path d="${d}" style="fill:none;stroke:var(--ink)" stroke-width="${w + 3}" stroke-linejoin="round"/><path d="${d}" style="fill:none;stroke:var(--fig-frame, #B9C2CC)" stroke-width="${w}" stroke-linejoin="round"/>`;
            let body = part(id, 'frame', band(`M150,140 L150,255 Q150,280 175,280 L300,280 Q325,280 325,255 L325,140`, 22));
            body += part(id, 'anvil', `<rect x="${ax - 10}" y="129" width="${af - ax + 10}" height="22" style="fill:var(--fig-metal, #C9CED6);stroke:var(--ink)" stroke-width="1.5"/>`);
            body += part(id, 'spindle', `<rect x="${num(xf, 1)}" y="131" width="${num(Math.max(0, 300 - xf), 1)}" height="18" style="fill:var(--fig-metal, #C9CED6);stroke:var(--ink)" stroke-width="1.5"/>`);
            const obj = p.object != null ? p.object : (p.reading || 0) > 0.05, gap = xf - af;
            if (obj && gap > 2) body += part(id, 'object', `<circle cx="${num(af + gap / 2, 1)}" cy="140" r="${num(gap / 2, 1)}" style="fill:rgba(205,125,60,.65);stroke:var(--ink)" stroke-width="1.3"/>`);
            // sleeve with the linear scale (mm above the line, half mm below when the pitch is 0.5 mm)
            const send = sl0 + 6.5 * k;
            let sv = `<rect x="300" y="124" width="${send - 300}" height="32" style="fill:var(--fig-ruler, #EDEFF2);stroke:var(--ink)" stroke-width="1.5"/>${ln(sl0 - 4, 140, send, 140, 'ink', 1.4)}`;
            for (let mm = 0; mm <= 6; mm++) {
                const x = sl0 + mm * k;
                if (x > xth + 0.5) break;
                sv += ln(x, 140, x, mm % 5 ? 131 : 127, 'ink', 1.3);
                sv += tx(x, 122, String(mm), { anchor: 'middle', size: 12 });
                if (s.pitch < 1 && x + k / 2 <= xth) sv += ln(x + k / 2, 140, x + k / 2, 149, 'ink', 1.2);
            }
            body += part(id, 'sleeve', sv);
            // thimble: the circular scale on its bevelled edge; division d sits at 140 + (d − c) × 7
            let th = `<path d="M${num(xth, 1)},118 L${num(xth + 12, 1)},106 L${num(xth + 84, 1)},106 L${num(xth + 84, 1)},174 L${num(xth + 12, 1)},174 L${num(xth, 1)},162 Z" style="fill:rgba(150,190,230,.55);stroke:var(--ink)" stroke-width="1.6"/>`;
            const lab = s.n >= 100 ? 10 : 5;
            for (let d = Math.floor(s.c) - 4; d <= Math.ceil(s.c) + 4; d++) {
                const y = 140 + (d - s.c) * 8;
                if (y < 120 || y > 160) continue;
                const dd = ((d % s.n) + s.n) % s.n, lit = hints && dd === s.csr;
                th += ln(xth, y, xth + (dd % 5 ? 8 : 14), y, lit ? 'amber' : 'ink', lit ? 2.4 : 1.2);
                if (dd % lab === 0) th += tx(xth + 18, y + 5, String(dd), { size: 13, color: lit ? 'amber' : undefined, weight: lit ? 700 : undefined });
            }
            for (let i = 0; i < 9; i++) th += ln(xth + 40 + i * 5, 108, xth + 40 + i * 5, 172, 'pencil', 0.8);
            body += part(id, 'thimble', th);
            body += part(id, 'ratchet', `<rect x="${num(xth + 84, 1)}" y="122" width="34" height="36" rx="4" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:var(--ink)" stroke-width="1.4"/>` + Array.from({ length: 5 }, (_, i) => ln(xth + 90 + i * 6, 124, xth + 90 + i * 6, 156, 'pencil', 0.9)).join(''));
            body += part(id, 'line', ln(sl0 - 4, 140, xth, 140, 'a', 1.2));
            if (hints) body += leader(ax, 129, ax - 20, 96, 'anvil', 'middle') + leader(300 - 30, 131, 270, 96, 'spindle', 'middle') + leader(sl0 + 8, 156, sl0 - 50, 206, 'sleeve: linear scale', 'end')
                + leader(xth + 30, 106, xth + 10, 64, 'thimble: circular scale', 'middle') + leader(xth + 100, 122, xth + 118, 92, 'ratchet', 'middle') + leader(160, 268, 110, 300, 'frame', 'start')
                + leader(sl0 + 4, 140, sl0 + 4, 92, 'reference line', 'middle');
            // magnified: the end of the linear scale and the circular scale at the reference line
            const zx = 350, zy = 222, zw = 240, zh = 100, ly = zy + zh / 2, ex = zx + 150, zk = 44, zs = 13;
            let zm = `<defs><clipPath id="${id}-zc"><rect x="${zx}" y="${zy}" width="${zw}" height="${zh}" rx="8"/></clipPath></defs>`;
            let zc = `<rect x="${zx}" y="${zy}" width="${zw}" height="${zh}" style="fill:var(--fig-ruler, #EDEFF2)"/>${ln(zx, ly, ex, ly, 'a', 1.4)}`;
            for (let h = Math.floor((s.P - 4) / 0.5) * 0.5; h <= s.P + 1e-9; h += 0.5) {
                const x = ex - (s.P - h) * zk, whole = Math.abs(h - Math.round(h)) < 1e-6;
                if (h < -1e-9 || x < zx) continue;
                if (whole) zc += ln(x, ly, x, ly - 16, 'ink', 1.6) + tx(x, ly - 22, String(Math.round(h)), { anchor: 'middle', size: 15, weight: 700 });
                else if (s.pitch < 1) zc += ln(x, ly, x, ly + 12, 'ink', 1.4);
            }
            zc += `<rect x="${ex}" y="${zy}" width="${zx + zw - ex}" height="${zh}" style="fill:rgba(150,190,230,.75)"/>${ln(ex, zy, ex, zy + zh, 'ink', 1.6)}`;
            for (let d = Math.floor(s.c) - 5; d <= Math.ceil(s.c) + 5; d++) {
                const y = ly + (d - s.c) * zs, dd = ((d % s.n) + s.n) % s.n, lit = hints && dd === s.csr;
                zc += ln(ex, y, ex + (dd % 5 ? 12 : 22), y, lit ? 'amber' : 'ink', lit ? 2.6 : 1.3);
                if (dd % 5 === 0) zc += tx(ex + 28, y + 5, String(dd), { size: 15, color: lit ? 'amber' : undefined, weight: lit ? 700 : undefined });
            }
            zm += `<g clip-path="url(#${id}-zc)">${zc}</g><rect x="${zx}" y="${zy}" width="${zw}" height="${zh}" rx="8" style="fill:none;stroke:var(--pencil)" stroke-width="1.2"/>`;
            if (hints) zm += tx(zx + 6, zy + zh - 6, 'magnified', { size: 13, color: 'pencil' });
            body += part(id, 'zoom', zm);
            return figure(id, 600, 332, body, label, key([['frame', 'U-shaped frame'], ['anvil', 'fixed anvil'], ['spindle', 'spindle (moves as the thimble turns)'], ['object', 'the wire'],
                ['sleeve', 'sleeve with the linear scale'], ['thimble', 'thimble with the circular scale'], ['ratchet', 'ratchet (stops over-tightening)'], ['line', 'reference line'], ['zoom', 'scales magnified']]));
        }
    });

    /* Parallax error: reading a scale from the wrong angle */
    reg('parallax_reading', {
        title: 'Parallax error: reading a scale with the eye not straight above the mark',
        use_when: 'Personal error from parallax: the eye must be directly in line with the mark; looking from the side gives a reading too large or too small.',
        params: {
            value: { type: 'number', required: true, min: 1, desc: 'true position of the edge, cm' },
            gap: { type: 'number', min: 0.5, desc: 'height of the edge above the scale marks, mm (default 2)' },
            eye: { type: 'number', desc: 'one eye, shifted this many cm sideways (leave out for three eyes A, B, C)' },
            hints: HINTS,
            at: { type: 'number', min: 0, desc: 'time when played (set by Play): the eye moves from left to right' }
        },
        parts: 'scale, object, eyes, sight',
        example: { value: 4.3 },
        controls: p => (p.eye != null ? [{ param: 'eye', label: 'eye shift', min: -4, max: 4, step: 0.5, unit: 'cm' }] : []),
        animate: { param: 'at', end: p => (p.eye != null ? 4 : 0), label: 't' },
        readout(p) {
            // the same geometry as the drawing: eye 180 px above the marks, the edge lifted by the gap (drawn 2.2× larger)
            const gp = (p.gap || 2) / 10 * 60 * 2.2, kk = gp / (230 - gp - 50), at = off => p.value - off * kk;
            const eyes = p.eye != null ? [['eye', p.at != null ? -4 + 2 * p.at : p.eye]] : [['A (left)', -3], ['B (straight above)', 0], ['C (right)', 3]];
            return eyes.map(([n, off]) => [`${n} reads`, fmt(at(off), 'cm'), off === 0 ? 'good' : 'bad']).concat([['true value', fmt(p.value, 'cm')]]);
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const pc = 60, c0 = Math.floor(p.value) - 3, X = cm => 70 + (cm - c0) * pc, ys = 230, gp = (p.gap || 2) / 10 * pc * 2.2, ye = 50, hints = p.hints !== false;
            let sc = `<rect x="40" y="${ys}" width="480" height="18" style="fill:var(--fig-ruler, #F7E7B4);stroke:var(--ink)" stroke-width="1.5"/>`;
            for (let mm = c0 * 10 - 3; mm <= (c0 + 7.6) * 10; mm++) { const x = X(mm / 10); if (x < 42 || x > 518) continue; sc += ln(x, ys, x, ys + (mm % 10 ? (mm % 5 ? 5 : 8) : 13), 'ink', 1); if (mm % 10 === 0) sc += tx(x, ys + 34, String(mm / 10), { anchor: 'middle', size: 15 }); }
            let body = part(id, 'scale', sc);
            const xt = X(p.value), yc = ys - gp;
            body += part(id, 'object', `<rect x="${num(xt - 170, 1)}" y="${num(yc - 34, 1)}" width="170" height="34" style="fill:rgba(150,190,230,.5);stroke:var(--ink)" stroke-width="1.5"/>`);
            const eyes = p.eye != null ? [['', p.at != null ? -4 + 2 * p.at : p.eye, 'v']] : [['A', -3, 'a'], ['B', 0, 'green'], ['C', 3, 'amber']];
            let ey = '', sl = '';
            eyes.forEach(([n, off, col]) => {
                const xe = xt + off * pc, t = (ys - ye) / (yc - ye), xh = xe + (xt - xe) * t;
                ey += `<path d="M${num(xe - 16, 1)},${ye} Q${num(xe, 1)},${ye - 12} ${num(xe + 16, 1)},${ye} Q${num(xe, 1)},${ye + 12} ${num(xe - 16, 1)},${ye} Z" style="fill:#fff;stroke:var(--ink)" stroke-width="1.4"/><circle cx="${num(xe, 1)}" cy="${ye}" r="5" style="fill:var(--ink)"/>` + (n ? tx(xe, ye - 16, n, { anchor: 'middle', size: 18, weight: 700 }) : '');
                sl += ln(xe, ye + 6, xh, ys, col, 1.4, '6 4') + (hints ? `<circle cx="${num(xh, 1)}" cy="${ys}" r="3.5" style="fill:${cvar(col)}"/>` : '');
            });
            body += part(id, 'sight', sl) + part(id, 'eyes', ey);
            if (hints) body += tx(530, ys - 8, 'scale marks', { anchor: 'end', size: 14, color: 'pencil' }) + tx(xt - 160, yc - 42, 'object edge above the scale', { size: 14, color: 'pencil' });
            return figure(id, 560, 290, body, label, key([['scale', 'scale'], ['object', 'object, its edge a little above the marks'], ['eyes', 'eye positions'], ['sight', 'lines of sight to the scale']]));
        }
    });

    /* Thread wound on a rod: diameter = length of the windings / number of turns */
    reg('wound_thread', {
        title: 'Measuring the diameter of a thin thread by winding it on a rod',
        use_when: 'Measuring something smaller than the least count of a metre scale: wind n close turns, measure their length L, diameter = L/n.',
        params: {
            n: { type: 'number', required: true, min: 2, max: 60, desc: 'number of close turns' },
            L: { type: 'number', required: true, min: 0.2, desc: 'length of the windings along the rod, cm' },
            hints: HINTS
        },
        parts: 'rod, thread, scale, length',
        example: { n: 20, L: 2.4 },
        controls: [{ param: 'n', label: 'turns', min: 5, max: 50, step: 1 }, { param: 'L', label: 'length', min: 0.5, max: 6, step: 0.1, unit: 'cm' }],
        readout(p) { return [['diameter = L / n', `${fmt(p.L / p.n, 'cm')} = ${fmt(10 * p.L / p.n, 'mm')}`, 'good'], ['metre-scale least count', '1 mm']]; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const xs = 160, Lp = 300, n = Math.round(p.n), w = Lp / n, pc = Lp / p.L;
            let body = part(id, 'rod', `<rect x="50" y="70" width="460" height="48" rx="6" style="fill:var(--fig-cliff, rgba(150,150,160,.45));stroke:var(--ink)" stroke-width="1.6"/>`);
            let th = '';
            for (let i = 0; i < n; i++) th += `<path d="M${num(xs + i * w + w * 0.15, 1)},68 L${num(xs + i * w + w * 0.85, 1)},120" style="stroke:var(--amber)" stroke-width="${num(Math.max(1.2, w * 0.7), 1)}" stroke-linecap="round"/>`;
            body += part(id, 'thread', th);
            let sc = `<rect x="${xs - 40}" y="160" width="${Lp + 80}" height="28" style="fill:var(--fig-ruler, #F7E7B4);stroke:var(--ink)" stroke-width="1.4"/>`;
            for (let mm = -Math.floor(40 / pc * 10); mm <= Math.ceil((Lp + 40) / pc * 10); mm++) {
                const x = xs + mm / 10 * pc;
                if (x < xs - 38 || x > xs + Lp + 38) continue;
                if (pc >= 40 || mm % 10 === 0) sc += ln(x, 160, x, 160 + (mm % 10 ? (mm % 5 ? 6 : 9) : 14), 'ink', 1);
                if (mm % 10 === 0) sc += tx(x, 202, String(mm / 10), { anchor: 'middle', size: 14 });
            }
            body += part(id, 'scale', sc);
            body += part(id, 'length', `${ln(xs, 124, xs, 156, 'pencil', 1, '3 3')}${ln(xs + Lp, 124, xs + Lp, 156, 'pencil', 1, '3 3')}${dim(id, xs, 140, xs + Lp, 140)}${tx(xs + Lp / 2, 136, p.hints === false ? 'L' : `L = ${fmt(p.L, 'cm')}`, { anchor: 'middle', size: 18 })}`);
            body += tx(xs + Lp / 2, 56, `${n} turns`, { anchor: 'middle', size: 18 });
            return figure(id, 560, 220, body, label, key([['rod', 'rod'], ['thread', 'thread wound in close turns'], ['scale', 'metre scale'], ['length', 'length of the windings']]));
        }
    });

    /* Accuracy and precision: shots on a target */
    reg('target_shots', {
        title: 'Accuracy and precision shown as shots on a target',
        use_when: 'Accuracy (close to the true value) versus precision (close to each other, small random error); systematic error shifts every reading the same way.',
        params: {
            kind: { type: 'string', required: true, enum: ['accurate_precise', 'precise', 'accurate', 'neither'], desc: 'precise only: tight but off-centre (systematic error); accurate only: spread around the centre' },
            shots: { type: 'number', min: 3, max: 20, desc: 'number of shots (default 8)' },
            seed: { type: 'number', desc: 'changes the pattern' },
            name: { type: 'boolean', desc: 'write the kind under the target (default true; off inside captioned panels)' }
        },
        parts: 'target, shots',
        example: { kind: 'precise' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const cx = 150, cy = 140, R = 110, n = p.shots || 8, sd = p.seed || 1;
            const rnd = i => { const x = Math.sin((i + 1) * 12.9898 * sd + 78.233) * 43758.5453; return x - Math.floor(x); };
            const tight = p.kind === 'accurate_precise' || p.kind === 'precise', centred = p.kind === 'accurate_precise' || p.kind === 'accurate';
            const spread = tight ? 0.09 : 0.42, off = centred ? [0, 0] : [0.42, -0.34];
            let tg = '';
            for (let r = 5; r >= 1; r--) tg += `<circle cx="${cx}" cy="${cy}" r="${num(R * r / 5, 1)}" style="fill:${r === 1 ? 'rgba(220,90,70,.35)' : r % 2 ? 'rgba(150,190,230,.18)' : 'var(--paper, #fff)'};stroke:var(--ink)" stroke-width="1.2"/>`;
            let sh = '';
            for (let i = 0; i < n; i++) {
                const a = rnd(i) * 2 * Math.PI, d = Math.sqrt(rnd(i + 50)) * spread;
                sh += ball(cx + R * (off[0] + d * Math.cos(a)), cy + R * (off[1] + d * Math.sin(a)), 5, 'var(--ink)');
            }
            const names = { accurate_precise: 'accurate and precise', precise: 'precise, not accurate', accurate: 'accurate, not precise', neither: 'neither' };
            return figure(id, 300, 290, part(id, 'target', tg) + part(id, 'shots', sh) + (p.name === false ? '' : tx(cx, 278, names[p.kind] || '', { anchor: 'middle', size: 20 })), label,
                key([['target', 'target: the centre is the true value'], ['shots', 'readings']]));
        }
    });

    /* ======================================================================
       Class 11, Motion in a Plane (Ch 3)
       ====================================================================== */
    // fit data points (y up) into a box; returns S([x, y]) → screen and the scale
    function fitBox(pts, x0, y0, w, h, maxK) {
        const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]);
        const a = Math.min(...xs), b = Math.max(...xs), c = Math.min(...ys), d = Math.max(...ys);
        const k = Math.min(w / ((b - a) || 1), h / ((d - c) || 1), maxK || 1e9);
        // centred across, top-aligned: bottom is where the drawing ends, so the figure height can follow it
        const ox = x0 + (w - (b - a) * k) / 2, oy = y0;
        return { k, S: q => [ox + (q[0] - a) * k, oy + (d - q[1]) * k], H: (d - c) * k, bottom: oy + (d - c) * k };
    }
    const unitTo = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1; return [dx / L, dy / L, L]; };

    /* Building a diagram step by step (Play): a part with step n is drawn in [(n − 1)·STEP, (n − 1)·STEP + MOVE] s.
       Arrows grow from their tail, or — given a start pose — appear there and slide (or turn round) into place. */
    const STEP = 1.7, MOVE = 1.2;
    // words broken into lines of at most n characters
    const wrapWords = (s, n) => String(s).split(' ').reduce((o, w) => { const l = o[o.length - 1]; if (l && (l + ' ' + w).length <= n) o[o.length - 1] = l + ' ' + w; else o.push(w); return o; }, []);
    const easeIO = f => (f < 0.5 ? 2 * f * f : 1 - 2 * (1 - f) * (1 - f));
    // 0 → 1 through a part's step; 1 for the still figure (no time) or a part without a step
    const stepRaw = (at, n) => (at == null || !n ? 1 : clamp((at - (n - 1) * STEP) / MOVE, 0, 1));
    const stepsEnd = n => (n ? (n - 1) * STEP + MOVE + 0.8 : 0);
    // a screen polyline cut at fraction e of its length
    function cutPoly(pts, e) {
        if (e >= 1) return pts;
        const seg = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]));
        let want = e * seg.reduce((a, b) => a + b, 0);
        const out = [pts[0]];
        for (let i = 0; i < seg.length; i++) {
            if (want <= seg[i]) { const r = want / (seg[i] || 1); out.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r]); return out; }
            want -= seg[i];
            out.push(pts[i + 1]);
        }
        return out;
    }
    // an arrow part-way from pose s [tail, head] to pose f: slid in a straight line, or turned round its tail or middle
    function poseAt(s, f, e, turn) {
        if (!turn) return [0, 1].map(j => [s[j][0] + (f[j][0] - s[j][0]) * e, s[j][1] + (f[j][1] - s[j][1]) * e]);
        const piv = q => (turn === 'tail' ? q[0] : [(q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2]);
        const a0 = Math.atan2(s[1][1] - s[0][1], s[1][0] - s[0][0]), a1 = Math.atan2(f[1][1] - f[0][1], f[1][0] - f[0][0]);
        let d = a1 - a0;
        while (d > Math.PI + 1e-6) d -= 2 * Math.PI;
        while (d < -Math.PI + 1e-6) d += 2 * Math.PI;
        const L0 = Math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]), L = L0 + (Math.hypot(f[1][0] - f[0][0], f[1][1] - f[0][1]) - L0) * e;
        const p0 = piv(s), p1 = piv(f), c = [p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e], a = a0 + d * e, u = [Math.cos(a), Math.sin(a)];
        return turn === 'tail' ? [c, [c[0] + u[0] * L, c[1] + u[1] * L]] : [[c[0] - u[0] * L / 2, c[1] - u[1] * L / 2], [c[0] + u[0] * L / 2, c[1] + u[1] * L / 2]];
    }

    /* Vectors given by size and direction, chained head to tail, and sums worked out by the tool: everything becomes
       plain from/to coordinates before drawing, and compute() reports the same numbers. */
    const plainLen0 = t => String(t).replace(/[_^{}]/g, '').length;
    const degOf = (x, y) => { const a = Math.atan2(y, x) * 180 / Math.PI; return Math.abs(a) < 1e-9 ? 0 : a; };
    const r4 = v => Math.round(v * 1e4) / 1e4;
    function vdResolve(p) {
        const pts = {};
        (p.points || []).forEach(q => { pts[q.id] = q.at; });
        const named = {}, table = [], extraLines = [], extraVecs = [], extraArcs = [];
        const keyOf = v => v.name || v.label;
        // a place: [x, y], a point id, or "head:A" / "tail:A" of an earlier vector
        const place = (ref, where) => {
            if (ref == null) return [0, 0];
            if (Array.isArray(ref)) return ref;
            const m = /^(head|tail):(.+)$/.exec(String(ref));
            if (m) { const w = named[m[2].trim()]; if (!w) throw new Error(`${where}: no earlier vector named "${m[2]}"`); return m[1] === 'head' ? w.to : w.from; }
            if (pts[ref]) return pts[ref];
            throw new Error(`${where}: "${ref}" is not a point id, [x, y], head:<vector> or tail:<vector>`);
        };
        let step = 0;
        const build = p.build === true, hints = p.hints !== false;
        const vectors = [];
        (p.vectors || []).forEach((v0, i) => {
            const where = `vectors[${i}]`, v = Object.assign({}, v0);
            let comp, from;
            if (v.sum) {
                if (!Array.isArray(v.sum) || !v.sum.length) throw new Error(`${where}: sum must list earlier vector names, e.g. ["A", "B"] or ["A", "-B"]`);
                const terms = v.sum.map(t => { const s = String(t).trim(), neg = /^[−-]/.test(s), n = s.replace(/^[−-]\s*/, ''), w = named[n];
                    if (!w) throw new Error(`${where}: sum names "${n}", which is not an earlier vector`); return { neg, w, n }; });
                comp = terms.reduce((a, t) => [a[0] + (t.neg ? -1 : 1) * t.w.d[0], a[1] + (t.neg ? -1 : 1) * t.w.d[1]], [0, 0]);
                from = v.from != null ? place(v.from, where) : terms[0].w.from;
                v._hide = !hints;    // the resultant is the answer: questions leave it out
                if (hints && v.construct === 'parallelogram') {
                    const to = [from[0] + comp[0], from[1] + comp[1]];
                    terms.forEach(t => { const h = [from[0] + (t.neg ? -1 : 1) * t.w.d[0], from[1] + (t.neg ? -1 : 1) * t.w.d[1]];
                        if (t.neg) extraVecs.push({ from, to: h, label: `−${t.w.label || t.n}`, color: 'pencil', dashed: true, width: 1.6, _step: build ? step + 1 : undefined });
                        extraLines.push({ from: h, to, _step: build ? step + 1 : undefined }); });
                    if (build) step++;
                }
                v._terms = v.sum.map(String);
            } else if (v.mag != null) {
                if (typeof v.mag !== 'number' || !(v.mag >= 0)) throw new Error(`${where}: mag must be a number ≥ 0`);
                const a = (v.angle || 0) * Math.PI / 180;
                comp = [v.mag * Math.cos(a), v.mag * Math.sin(a)];
                from = place(v.from, where);
            }
            if (comp) {
                v.from = from;
                v.to = [from[0] + comp[0], from[1] + comp[1]];
            }
            const f = place(v.from, where), t = place(v.to, where), d = [t[0] - f[0], t[1] - f[1]];
            const rec = { name: keyOf(v), label: v.label, from: f, to: t, d };
            if (keyOf(v)) named[keyOf(v)] = rec;
            if (build && v.step == null) {
                // a vector chained onto another's head can slide there from its own tail-at-origin pose
                if (v.slide && /^head:/.test(String(v0.from || ''))) { const base = named[String(v0.from).slice(5).trim()]; const o = base ? base.from : [0, 0]; v.start = { from: o, to: [o[0] + d[0], o[1] + d[1]] }; v.ghost = true; }
                v.step = ++step;
            }
            const mag = Math.hypot(...d), ang = degOf(d[0], d[1]);
            table.push({ name: rec.name || `vector ${i + 1}`, ...(v.sum ? { sum: v._terms } : {}), x: r4(d[0]), y: r4(d[1]), mag: r4(mag), angle_deg: r4(ang),
                from: f.map(r4), to: t.map(r4) });
            if (v.value || p.values) {
                const u = v.unit || p.unit;
                v.label = `${v.label || rec.name || ''} = ${fmt(mag, u)}`;
            }
            if (v.components && !v._hide) {
                // components are named after a short symbol: the label (A, F) or else the name (a long label like "5 N south-west" is not used)
                const lab0 = v.label ? String(v.label).split(' =')[0] : '', base = plainLen0(lab0) <= 4 || !v.name ? lab0 : v.name;
                const s = build ? ++step : v.step, u = v.unit || p.unit, val = v.value || p.values;
                extraLines.push({ from: t, to: [t[0], f[1]], _step: s, _cap: 'comp' }, { from: t, to: [f[0], t[1]], _step: s, _cap: 'comp' });
                extraVecs.push({ from: f, to: [t[0], f[1]], label: `${base}_x${val ? ` = ${fmt(d[0], u)}` : ''}`, side: d[1] >= 0 ? 'r' : 'l', color: 'a', width: 1.8, _step: s, _cap: 'comp' },
                    { from: f, to: [f[0], t[1]], label: `${base}_y${val ? ` = ${fmt(d[1], u)}` : ''}`, side: d[0] >= 0 ? 'l' : 'r', color: 'green', width: 1.8, _step: s, _cap: 'comp' });
            }
            if (!v._hide) vectors.push(v);
        });
        // angle marks named by vectors: {between: [A, B]} at their common tail, or {of: A} from the +x direction
        const arcs = (p.arcs || []).map((c, i) => {
            if (!c.between && !c.of) return Object.assign({}, c, { at: place(c.at, `arcs[${i}]`) });
            const get = n => { const w = named[n]; if (!w) throw new Error(`arcs[${i}]: no vector named "${n}"`); return w; };
            let at, a0, a1;
            if (c.of) { const w = get(c.of); at = w.from; a0 = 0; a1 = degOf(...w.d); }
            else { const [u, w] = c.between.map(get); at = u.from; a0 = degOf(...u.d); a1 = degOf(...w.d); if (a1 - a0 > 180) a1 -= 360; if (a0 - a1 > 180) a1 += 360; }
            const lab = c.label === 'auto' ? `${fmt(Math.abs(a1 - a0))}°` : c.label;
            return Object.assign({ r: 36 }, c, { at, from: Math.min(a0, a1), to: Math.max(a0, a1), label: lab, ...(build && c.step == null ? { step: Math.max(1, step) } : {}) });
        });
        const lines = (p.lines || []).map((l, i) => Object.assign({}, l, { from: place(l.from, `lines[${i}]`), to: place(l.to, `lines[${i}]`) }))
            .concat(extraLines.map(l => ({ from: l.from, to: l.to, ...(l._step != null ? { step: l._step } : {}) })));
        const allVecs = vectors.concat(extraVecs.map(v => { const o = Object.assign({}, v); if (o._step != null) o.step = o._step; delete o._step; delete o._cap; return o; }));
        // captions for an automatic build: what each vector is
        let steps = p.steps;
        if (build && !steps) {
            steps = [];
            vectors.forEach(v => {
                if (v.step == null) return;
                const nm = v.label || v.name || 'vector', v0 = (p.vectors || []).find(q => (q.name || q.label) === (v.name || v.label)) || {};
                const fromTxt = /^head:/.test(String(v0.from || '')) ? ` from the head of ${String(v0.from).slice(5)}` : '';
                steps[v.step - 1] = v._terms ? `${nm}: ${v._terms.join(' + ').replace(/\+ [−-]/g, '− ')}, from the tail of the first to the head of the last`
                    : v0.mag != null ? `${nm}${v0.value || p.values ? '' : `: ${fmt(v0.mag, v0.unit || p.unit)}`} at ${fmt(v0.angle || 0)}°${fromTxt}` : `${nm}${fromTxt}`;
            });
            extraLines.concat(extraVecs).forEach(l => { if (l._step != null && !steps[l._step - 1]) steps[l._step - 1] = l._cap === 'comp' ? 'Drop perpendiculars: its components along x and y' : 'Complete the parallelogram'; });
            for (let k = 0; k < steps.length; k++) if (!steps[k]) steps[k] = '';
        }
        return { params: Object.assign({}, p, { vectors: allVecs, lines, arcs, ...(steps ? { steps } : {}) }), table };
    }

    /* Vector diagrams: points, arrows, dashed lines, paths, angle marks, axes (Figs 3.1–3.12, 3.19, 3.20) */
    const vdParts = p => [].concat(p.vectors || [], p.lines || [], p.curves || [], p.arcs || [], p.right || [], p.circles || [], p.texts || [], p.points || [], p.axes ? [p.axes] : [], p.compass ? [p.compass] : []);
    reg('vector_diagram', {
        title: 'Vector diagram: arrows, points, paths, angles and axes',
        use_when: 'Any drawing of vectors in a plane: equal vectors, multiplying by a number, triangle and parallelogram laws, subtraction, resolution into components, position and displacement vectors, paths.',
        params: {
            points: { type: 'array', desc: '{id, at [x, y] (y up), label, pos (n|ne|e|se|s|sw|w|nw), dot}' },
            vectors: { type: 'array', desc: 'each {label, name (to refer to it; default the label), and ONE of: mag + angle (size, and degrees anticlockwise from +x) with from (default [0, 0]); '
                + 'sum ["A", "B"] or ["A", "-B"] (the tool adds earlier vectors itself, drawn from the tail of the first or from `from`; construct: "parallelogram" draws the dashed sides); '
                + 'or to (a point id or [x, y]). from/to may be [x, y], a point id, "head:A" or "tail:A". '
                + 'Also: value (write "= size" on the label), unit, components (draw its x and y parts), slide (with build and from "head:X": slides there from the tail of X), '
                + 'side (l|r of the arrow), at (0–1 along it), color (ink|v|a|amber|green), dashed, width; '
                + 'when played: step, start {from, to} (the pose it appears in, then moves from), turn (tail|mid: turn round instead of sliding), ghost (dashed copy where it started)}' },
            lines: { type: 'array', desc: '{from, to, dashed (default true), color, step}' },
            curves: { type: 'array', desc: '{points [[x, y], …], smooth (default true), color (default v), arrows [fractions], label, label_at [x, y], step (drawn along with a moving dot)}' },
            arcs: { type: 'array', desc: 'angle marks: {between: ["A", "B"]} at their common tail, {of: "A"} from +x, or {at, from, to (degrees anticlockwise from +x)}; r (px), label ("auto" writes the degrees), step' },
            right: { type: 'array', desc: 'right-angle marks {at, a, b (two directions in degrees), step}' },
            circles: { type: 'array', desc: '{at, r (data units), dashed, step}' },
            axes: { type: 'object', desc: '{at [x, y], x, y (lengths), xl, yl (names, default x, y), z (an oblique axis length), zl, origin (label), step}' },
            compass: { type: 'object', desc: '{at [x, y], len, step}: N, S, E, W arrows' },
            texts: { type: 'array', desc: '{at [x, y], text, anchor, color, size, step}' },
            compact: { type: 'boolean', desc: 'a smaller drawing (380 wide) so labels stay readable side by side in panels' },
            steps: { type: 'array', desc: 'what each step does, shown under the drawing while it plays ("Put the tail of B on the head of A")' },
            build: { type: 'boolean', desc: 'Play draws the vectors one at a time in the order listed (steps and captions made automatically)' },
            values: { type: 'boolean', desc: 'write the size of each vector on its label ("R = 6.08 N")' }, unit: { type: 'string', desc: 'unit for the sizes, e.g. "N", "m/s"' },
            hints: { type: 'boolean', desc: 'false: leave out every sum vector (the answer), for questions' },
            at: { type: 'number', min: 0, desc: 'time when played (set by Play): the parts with a step are drawn in order' }
        },
        parts: 'vector-<n>, points, curves, axes',
        example: { vectors: [{ label: 'A', mag: 4, angle: 0, side: 'r' }, { label: 'B', mag: 3, angle: 60, from: 'head:A', slide: true }, { label: 'R', sum: ['A', 'B'], color: 'v', value: true }],
            arcs: [{ between: ['A', 'R'], label: 'auto' }], build: true, unit: 'N' },
        animate: { param: 'at', end: p => { try { return stepsEnd(Math.max(0, ...vdParts(vdResolve(p).params).map(q => +q.step || 0))); } catch (e) { return 0; } }, label: 't' },
        validate(p) { const e = checkParams(this.params, p); if (!e.length) { try { vdResolve(p); } catch (x) { e.push(x.message); } } return e; },
        // every vector as numbers: components, size, direction (degrees from +x), tail and head
        compute(p) { return { vectors: vdResolve(p).table }; },
        readout(p) {
            let t = [];
            try { t = vdResolve(p).table; } catch (e) { return []; }
            return t.filter(v => v.sum && p.hints !== false).map(v => [`${v.name} = ${v.sum.join(' + ').replace(/\+ [−-]/g, '− ')}`, `${fmt(v.mag, p.unit)} at ${fmt(v.angle_deg)}° from +x`, 'good']);
        },
        render(p0, id, label) {
            const p = vdResolve(p0).params;
            const pt = ref => Array.isArray(ref) ? ref : ((p.points || []).find(q => q.id === ref) || { at: [0, 0] }).at;
            const T = p.at, play = T != null, raw = q => stepRaw(T, q && q.step), shown = q => raw(q) > 0;
            const all = [];
            (p.points || []).forEach(q => all.push(q.at));
            (p.vectors || []).concat(p.lines || []).forEach(v => { all.push(pt(v.from), pt(v.to)); if (v.start) all.push(pt(v.start.from), pt(v.start.to)); });
            (p.curves || []).forEach(c => c.points.forEach(q => all.push(q)));
            (p.texts || []).forEach(t => all.push(t.at));
            (p.circles || []).forEach(c => { const a = pt(c.at); all.push([a[0] - c.r, a[1] - c.r], [a[0] + c.r, a[1] + c.r]); });
            if (p.axes) { const a = p.axes.at || [0, 0]; all.push(a, [a[0] + (p.axes.x || 0), a[1]], [a[0], a[1] + (p.axes.y || 0)]); if (p.axes.z) all.push([a[0] - p.axes.z * 0.7, a[1] - p.axes.z * 0.7]); }
            if (p.compass) { const a = p.compass.at, L = p.compass.len || 1; all.push([a[0] - L, a[1] - L], [a[0] + L, a[1] + L]); }
            const W = p.compact ? 380 : 560, box = all.length ? all : [[0, 0], [1, 1]];
            let fb = fitBox(box, 40, 30, W - 80, p.compact ? 230 : 280);
            // free texts written to the left or right of their point must stay inside: narrow the drawing if one would stick out
            let over = [0, 0];
            (p.texts || []).forEach(t => { const x = fb.S(t.at)[0], w = String(t.text).length * (t.size || 18) * 0.42, a = t.anchor || 'start';
                const x0 = a === 'end' ? x - w : a === 'middle' ? x - w / 2 : x; over = [Math.max(over[0], 10 - x0), Math.max(over[1], x0 + w - (W - 10))]; });
            if (over[0] > 0 || over[1] > 0) fb = fitBox(box, 40 + over[0], 30, W - 80 - over[0] - over[1], p.compact ? 230 : 280);
            const S = fb.S, k = fb.k;
            // the step being drawn is written under the drawing (not before the first one starts, e.g. a panel waiting its turn)
            const nSteps = Math.max(0, ...vdParts(p).map(q => +q.step || 0)), caption = play && p.steps && p.steps.length;
            const cs = p.compact ? 18 : 19, capLines = caption ? p.steps.map((t, i) => wrapWords(`${i + 1}. ${t}`, Math.floor((W - 16) / (cs * 0.42)))) : [];
            const H = fb.bottom + 46 + (caption ? 12 + 22 * Math.max(...capLines.map(l => l.length)) : 0);

            // ---- label layout: each arrow's name (and each angle's) tries a few places and takes the clearest one
            const plainLen = t => String(t).replace(/[_^{}]/g, '').length;
            const boxAt = (x, y, t, size, anchor) => { const w = plainLen(t) * size * 0.45 + 4, x0 = anchor === 'end' ? x - w : anchor === 'middle' ? x - w / 2 : x; return [x0, y - size * 0.8, x0 + w, y + size * 0.2]; };
            const taken = [], segs = [];
            const segDist = (c, q, r) => { const d = [r[0] - q[0], r[1] - q[1]], L2 = d[0] * d[0] + d[1] * d[1] || 1, t = clamp(((c[0] - q[0]) * d[0] + (c[1] - q[1]) * d[1]) / L2, 0, 1); return Math.hypot(c[0] - q[0] - t * d[0], c[1] - q[1] - t * d[1]); };
            const overlap = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
            // does segment pq pass through box b (Liang–Barsky clipping)?
            const hits = (q, r, b) => { let t0 = 0, t1 = 1; const d = [r[0] - q[0], r[1] - q[1]];
                for (const [pp, qq] of [[-d[0], q[0] - b[0]], [d[0], b[2] - q[0]], [-d[1], q[1] - b[1]], [d[1], b[3] - q[1]]]) {
                    if (Math.abs(pp) < 1e-9) { if (qq < 0) return false; } else { const t = qq / pp; if (pp < 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t); if (t0 > t1) return false; } }
                return true; };
            const cost = (bx, own) => taken.reduce((c, t) => c + (overlap(bx, t) > 0 ? 1000 + overlap(bx, t) : 0), 0) + segs.reduce((c, sg, j) => c + (j !== own && hits(sg[0], sg[1], bx) ? 60 : 0), 0)
                + (bx[0] < 2 || bx[2] > W - 2 || bx[1] < 2 ? 500 : 0);
            (p.points || []).forEach(q => { if (!q.label) return; const [x, y] = S(q.at), o = LABEL_AT[q.pos || 'ne'] || LABEL_AT.ne; taken.push(boxAt(x + o[0], y + o[1], q.label, 19, o[2])); });
            (p.texts || []).forEach(t => { const [x, y] = S(t.at); taken.push(boxAt(x, y, t.text, t.size || 18, t.anchor)); });
            const vSeg = (p.vectors || []).map(v => [S(pt(v.from)), S(pt(v.to))]);
            vSeg.forEach(q => segs.push(q));
            (p.lines || []).forEach(l => segs.push([S(pt(l.from)), S(pt(l.to))]));
            if (p.axes) { const a = S(p.axes.at || [0, 0]); segs.push([a, [a[0] + (p.axes.x || 0) * k, a[1]]], [a, [a[0], a[1] - (p.axes.y || 0) * k]]); }
            const arcLab = (p.arcs || []).map(c => {
                if (!c.label) return null;
                const a = S(pt(c.at)), r = c.r || 26, mid = (c.from + c.to) / 2 * Math.PI / 180, half = Math.abs(c.to - c.from) / 2 * Math.PI / 180;
                // far enough out along the bisector that the text fits between the arms, then the clearest of a few distances
                const need = (plainLen(c.label) * 17 * 0.45 + 6) / 2 / Math.max(0.05, Math.sin(Math.min(half, Math.PI / 2)));
                let best = null;
                const tryAt = (ang, d, extra) => {
                    const x = a[0] + d * Math.cos(ang), y = a[1] - d * Math.sin(ang) + 6, bx = boxAt(x, y, c.label, 17, 'middle'), sc = cost(bx, -1) + d * 0.2 + extra;
                    if (!best || sc < best.sc) best = { x, y, bx, sc };
                };
                // inside the angle: on the bisector, or off it when another line runs through the middle (as R does in a parallelogram)
                const a0 = Math.min(c.from, c.to) * Math.PI / 180, sw = Math.abs(c.to - c.from) * Math.PI / 180;
                [0.5, 0.3, 0.7, 0.2, 0.8].forEach((fr, j) => [r + 12, r + 22, need, need * 1.25, r + 36].filter(d => d >= r + 10 && d <= Math.max(r + 40, 150))
                    .forEach(d => { if (j === 0 || plainLen(c.label) * 17 * 0.45 / 2 < d * Math.sin(Math.min(fr, 1 - fr) * sw)) tryAt(a0 + fr * sw, d, j ? 6 : 0); }));
                // too narrow to fit inside: just outside one arm, beside the arc
                const w2 = (plainLen(c.label) * 17 * 0.45 + 6) / 2, d2 = r + 10, out = Math.asin(Math.min(1, w2 / d2)) + 0.12;
                [mid + half + out, mid - half - out].forEach(ang => tryAt(ang, d2, 90));
                taken.push(best.bx);
                return best;
            });
            const vLab = (p.vectors || []).map((v, i) => {
                if (!v.label) return null;
                const [a, b] = vSeg[i], [ux, uy] = unitTo(a, b), f0 = v.at != null ? v.at : 0.5, s0 = v.side === 'r' ? -1 : 1;
                let best = null;
                [f0, f0 - 0.18, f0 + 0.18, f0 - 0.32, f0 + 0.32].map(f => clamp(f, 0.12, 0.88)).forEach(f => [s0, -s0].forEach(sg => [14, 26].forEach(off => {
                    const n = [uy * sg, -ux * sg], m = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f], anchor = Math.abs(n[0]) < 0.35 ? 'middle' : (n[0] > 0 ? 'start' : 'end');
                    const bx = boxAt(m[0] + n[0] * off, m[1] + n[1] * off + 6, v.label, 19, anchor);
                    // a name nearer to another arrow than to its own would read as that arrow's
                    const c = [(bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2], dOwn = segDist(c, a, b), dOther = Math.min(Infinity, ...vSeg.filter((q, j) => j !== i).map(q => segDist(c, q[0], q[1])));
                    const sc = cost(bx, i) + Math.abs(f - f0) * 20 + (sg !== s0 ? 8 : 0) + (off - 14) * 0.4 + (dOther < dOwn ? 70 : 0);
                    if (!best || sc < best.sc) best = { f, sg, off, bx, sc };
                })));
                taken.push(best.bx);
                return best;
            });
            let body = '';
            (p.circles || []).forEach(c => {
                if (!shown(c)) return;
                const a = S(pt(c.at)), r = c.r * k, e = easeIO(raw(c));
                if (e >= 1) { body += `<circle cx="${num(a[0], 1)}" cy="${num(a[1], 1)}" r="${num(r, 1)}" style="fill:none;stroke:var(--ink)" stroke-width="1.6"${c.dashed ? ' stroke-dasharray="6 5"' : ''}/>`; return; }
                const ring = [];
                for (let i = 0; i <= 72; i++) ring.push([a[0] + r * Math.cos(i * Math.PI / 36), a[1] - r * Math.sin(i * Math.PI / 36)]);
                body += poly(cutPoly(ring, e), 'ink', 1.6, c.dashed ? '6 5' : undefined);
            });
            if (p.axes && shown(p.axes)) {
                const a = S(p.axes.at || [0, 0]), X = (p.axes.x || 0) * k, Y = (p.axes.y || 0) * k, Z = (p.axes.z || 0) * k * 0.7;
                let ax = '';
                if (X) ax += arr(id, a[0], a[1], a[0] + X, a[1], 'ink', 1.6) + tx(a[0] + X - 2, a[1] + 22, p.axes.xl || 'x', { anchor: 'end', size: 19 });
                if (Y) ax += arr(id, a[0], a[1], a[0], a[1] - Y, 'ink', 1.6) + tx(a[0] - 8, a[1] - Y + 6, p.axes.yl || 'y', { anchor: 'end', size: 19 });
                if (Z) ax += arr(id, a[0], a[1], a[0] - Z, a[1] + Z, 'ink', 1.6) + tx(a[0] - Z - 4, a[1] + Z + 16, p.axes.zl || 'z', { anchor: 'end', size: 19 });
                if (p.axes.origin) ax += tx(a[0] - 8, a[1] + 20, p.axes.origin, { anchor: 'end', size: 19 });
                body += part(id, 'axes', ax);
            }
            if (p.compass && shown(p.compass)) {
                const a = S(p.compass.at), L = (p.compass.len || 1) * k;
                body += part(id, 'compass', arr(id, a[0], a[1], a[0], a[1] - L, 'ink', 1.4) + arr(id, a[0], a[1], a[0], a[1] + L, 'ink', 1.4) + arr(id, a[0], a[1], a[0] + L, a[1], 'ink', 1.4) + arr(id, a[0], a[1], a[0] - L, a[1], 'ink', 1.4)
                    + tx(a[0], a[1] - L - 6, 'N', { anchor: 'middle', size: 18 }) + tx(a[0], a[1] + L + 18, 'S', { anchor: 'middle', size: 18 }) + tx(a[0] + L + 6, a[1] + 6, 'E', { size: 18 }) + tx(a[0] - L - 6, a[1] + 6, 'W', { anchor: 'end', size: 18 }));
            }
            (p.lines || []).forEach(l => {
                if (!shown(l)) return;
                const a = S(pt(l.from)), b0 = S(pt(l.to)), e = easeIO(raw(l)), b = [a[0] + (b0[0] - a[0]) * e, a[1] + (b0[1] - a[1]) * e];
                body += ln(a[0], a[1], b[0], b[1], l.color || 'ink', 1.3, l.dashed === false ? undefined : '5 4');
            });
            (p.curves || []).forEach((c, i) => {
                if (!shown(c)) return;
                const full = (c.smooth === false ? c.points : smoothPts(c.points)).map(S), e = raw(c), pts = cutPoly(full, e);
                let h = poly(pts, c.color || 'v', 2.2);
                (c.arrows || []).forEach(f => { if (f <= e) h += arrowOn(full, f, c.color || 'v'); });
                if (e < 1) { const q = pts[pts.length - 1]; h += ball(q[0], q[1], 6, cvar(c.color || 'v')); }
                if (c.label && e >= 1) { const at = c.label_at ? S(c.label_at) : full[full.length - 1]; h += tx(at[0], at[1], c.label, { size: 18, color: c.color || 'v' }); }
                body += part(id, `curve-${i + 1}`, h);
            });
            (p.arcs || []).forEach((c, i) => {
                if (!shown(c)) return;
                const a = S(pt(c.at)), r = c.r || 26, e = easeIO(raw(c)), to = c.from + (c.to - c.from) * e, L = arcLab[i];
                body += arc(a[0], a[1], r, c.from, to, 'ink', 1.3) + (L && e >= 1 ? tx(L.x, L.y, c.label, { anchor: 'middle', size: 17 }) : '');
            });
            (p.right || []).forEach(c => {
                if (raw(c) < 1) return;
                const a = S(pt(c.at)), u = [Math.cos(c.a * Math.PI / 180), -Math.sin(c.a * Math.PI / 180)], v = [Math.cos(c.b * Math.PI / 180), -Math.sin(c.b * Math.PI / 180)];
                body += rightMark(a[0], a[1], u, v, 9, 'ink');
            });
            (p.vectors || []).forEach((v, i) => {
                const r = raw(v);
                if (r <= 0) return;
                const fin = [S(pt(v.from)), S(pt(v.to))], st = v.start ? [S(pt(v.start.from)), S(pt(v.start.to))] : null;
                let a, b, labelled = true;
                if (r >= 1) [a, b] = fin;
                else if (st) {
                    // appear where it starts (grow there), then move into place
                    const g = clamp(r / 0.3, 0, 1), m = easeIO(clamp((r - 0.3) / 0.7, 0, 1));
                    [a, b] = g < 1 ? [st[0], [st[0][0] + (st[1][0] - st[0][0]) * easeIO(g), st[0][1] + (st[1][1] - st[0][1]) * easeIO(g)]] : poseAt(st, fin, m, v.turn);
                    labelled = false;    // named once it is in place
                } else {
                    const e = easeIO(r);
                    [a, b] = [fin[0], [fin[0][0] + (fin[1][0] - fin[0][0]) * e, fin[0][1] + (fin[1][1] - fin[0][1]) * e]];
                    labelled = e > 0.6;
                }
                let h = '';
                if (play && st && v.ghost && r > 0.3) h += arr(id, st[0][0], st[0][1], st[1][0], st[1][1], 'pencil', 1.4, true);
                // the label: left of the arrow looking along it (side: 'r' for the right), moved along or across if that place is crowded
                const Lb = vLab[i] || { f: 0.5, sg: 1, off: 14 }, [ux, uy] = unitTo(a, b), f = Lb.f, sg = Lb.sg;
                const m = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f], n = [uy * sg, -ux * sg];
                h += arr(id, a[0], a[1], b[0], b[1], v.color || 'ink', v.width || 2, v.dashed);
                if (v.label && labelled) h += tx(m[0] + n[0] * Lb.off, m[1] + n[1] * Lb.off + 6, v.label, { anchor: Math.abs(n[0]) < 0.35 ? 'middle' : (n[0] > 0 ? 'start' : 'end'), size: 19, weight: 700, color: v.color });
                body += part(id, `vector-${i + 1}`, h);
            });
            // a point's name appears with the first arrow, line or path that starts there (or once one arrives there)
            const users = (p.vectors || []).concat(p.lines || []);
            const pointShown = q => {
                if (!play || q.step === 0) return true;
                if (q.step) return raw(q) > 0;
                const refs = users.filter(u => u.from === q.id || u.to === q.id);
                return !refs.length || refs.some(u => !u.step || (u.from === q.id && !u.start ? raw(u) > 0 : raw(u) >= 1));
            };
            body += part(id, 'points', (p.points || []).filter(pointShown).map(q => {
                const [x, y] = S(q.at), o = LABEL_AT[q.pos || 'ne'] || LABEL_AT.ne;
                return (q.dot ? ball(x, y, 3.5, 'var(--ink)') : '') + (q.label ? tx(x + o[0], y + o[1], q.label, { anchor: o[2], size: 19 }) : '');
            }).join(''));
            (p.texts || []).forEach(t => { if (raw(t) < 1) return; const [x, y] = S(t.at); body += tx(x, y, t.text, { anchor: t.anchor, size: t.size || 18, color: t.color }); });
            if (caption && T > 0) {
                const n = clamp(Math.floor(T / STEP) + 1, 1, nSteps), lines = capLines[n - 1] || [];
                lines.forEach((l, i) => { body += tx(W / 2, fb.bottom + 46 + 16 + 22 * i, l, { anchor: 'middle', size: cs, color: 'v' }); });
            }
            return figure(id, W, H, body, label, key((p.vectors || []).map((v, i) => [`vector-${i + 1}`, v.label || `vector ${i + 1}`])));
        }
    });

    /* Beyond the book: two vectors added (triangle or parallelogram), subtracted, or one resolved — with sliders */
    function vecSum(p) {
        const r = d => d * Math.PI / 180, A = [p.A * Math.cos(r(p.alpha || 0)), p.A * Math.sin(r(p.alpha || 0))], B = [(p.B || 0) * Math.cos(r(p.beta || 0)), (p.B || 0) * Math.sin(r(p.beta || 0))];
        const sg = p.mode === 'subtract' ? -1 : 1, R = [A[0] + sg * B[0], A[1] + sg * B[1]];
        return { A, B, R, Rm: Math.hypot(...R), Rang: Math.atan2(R[1], R[0]) * 180 / Math.PI };
    }
    reg('vector_add', {
        title: 'Adding, subtracting and resolving vectors (live)',
        use_when: 'Triangle and parallelogram laws, R = √(A² + B² + 2AB cos θ), subtraction A − B = A + (−B), components A cos θ and A sin θ.',
        params: {
            A: { type: 'number', required: true, min: 0, desc: 'magnitude of A' }, alpha: { type: 'number', desc: 'direction of A, degrees from +x (default 0)' },
            B: { type: 'number', min: 0, desc: 'magnitude of B' }, beta: { type: 'number', desc: 'direction of B, degrees from +x' },
            mode: { type: 'string', enum: ['triangle', 'parallelogram', 'subtract', 'resolve'], desc: 'default triangle' },
            hints: { type: 'boolean', desc: 'false: no resultant drawn (for questions)' },
            at: { type: 'number', min: 0, desc: 'time when played (set by Play): the sum is built step by step (B appears, turns round for −B, slides to the head of A, then R)' }
        },
        parts: 'A, B, R, construction, components',
        example: { A: 4, alpha: 0, B: 3, beta: 60, mode: 'triangle' },
        controls(p) {
            return p.mode === 'resolve' ? [{ param: 'A', label: 'A', min: 1, max: 10, step: 0.5 }, { param: 'alpha', label: 'θ', min: 0, max: 360, step: 5, unit: '°' }]
                : [{ param: 'A', label: 'A', min: 1, max: 10, step: 0.5 }, { param: 'B', label: 'B', min: 0, max: 10, step: 0.5 }, { param: 'beta', label: 'angle of B', min: 0, max: 360, step: 5, unit: '°' }];
        },
        animate: { param: 'at', end: p => ({ triangle: 4, subtract: 5.3, parallelogram: 3.8, resolve: 2.7 }[p.mode || 'triangle']), label: 't' },
        readout(p) {
            const s = vecSum(p);
            if (p.mode === 'resolve') return [['A_x = A cos θ', fmt(s.A[0])], ['A_y = A sin θ', fmt(s.A[1])], ['check √(A_x² + A_y²)', fmt(Math.hypot(...s.A)), 'good']];
            const th = ((p.mode === 'subtract' ? (p.beta || 0) + 180 : (p.beta || 0)) - (p.alpha || 0));
            const t360 = ((th % 360) + 360) % 360;
            return [[`angle between A and ${p.mode === 'subtract' ? '−B' : 'B'}`, `${fmt(Math.min(t360, 360 - t360))}°`], [p.mode === 'subtract' ? '|A − B|' : 'R = √(A² + B² + 2AB cos θ)', fmt(s.Rm), 'good'],
                ['direction of R (from +x)', `${fmt(s.Rang)}°`]];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const s = vecSum(p), mode = p.mode || 'triangle', hints = p.hints !== false, O = [0, 0], T = p.at, play = T != null;
            // how far a stage that runs from t0 to t1 has got (1 for the still figure)
            const ph = (t0, t1) => (play ? easeIO(clamp((T - t0) / (t1 - t0), 0, 1)) : 1);
            const Bv = mode === 'subtract' ? [-s.B[0], -s.B[1]] : s.B;
            const sub = mode === 'subtract', grow = ph(0, 0.6), turn = sub ? ph(0.8, 2) : 1, slide = mode === 'parallelogram' || mode === 'resolve' ? 0 : sub ? ph(2.3, 3.5) : ph(0.8, 2.2);
            const rGrow = { triangle: ph(2.5, 3.5), subtract: ph(3.8, 4.8), parallelogram: ph(2.3, 3.3) }[mode];
            // B while it is being turned round into −B (about its tail at O), then slid onto the head of A
            const dirB = sub ? (() => { const a = Math.atan2(s.B[1], s.B[0]) + Math.PI * turn, L = Math.hypot(...s.B); return [L * Math.cos(a), L * Math.sin(a)]; })() : Bv;
            const Bt = [s.A[0] * slide, s.A[1] * slide], Bh = [Bt[0] + dirB[0] * grow, Bt[1] + dirB[1] * grow];
            const pts = [O, s.A, s.B, s.R, Bv, [s.A[0] + Bv[0], s.A[1] + Bv[1]]];
            const fb = fitBox(pts, 70, 40, 420, 240, 46), S = fb.S, o = S(O);
            // a name beside the middle of its arrow, on the side away from the middle of the whole drawing
            const mid0 = S([(2 * s.A[0] + s.R[0] + Bv[0]) / 3, (2 * s.A[1] + s.R[1] + Bv[1]) / 3]);
            const vec = (a, b, c, lab, w = 2.6, dash) => {
                const A1 = S(a), B1 = S(b), [ux, uy] = unitTo(A1, B1), m = [(A1[0] + B1[0]) / 2, (A1[1] + B1[1]) / 2];
                let n = [uy, -ux];
                if ((m[0] + n[0] - mid0[0]) ** 2 + (m[1] + n[1] - mid0[1]) ** 2 < (m[0] - n[0] - mid0[0]) ** 2 + (m[1] - n[1] - mid0[1]) ** 2) n = [-n[0], -n[1]];
                return arr(id, A1[0], A1[1], B1[0], B1[1], c, w, dash) + (lab ? tx(m[0] + n[0] * 16, m[1] + n[1] * 16 + 7, lab, { size: 21, weight: 700, color: c, anchor: Math.abs(n[0]) < 0.35 ? 'middle' : n[0] > 0 ? 'start' : 'end' }) : '');
            };
            const part1 = (a, b, e) => [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e];
            let body = `<circle cx="${num(o[0], 1)}" cy="${num(o[1], 1)}" r="3.5" style="fill:var(--ink)"/>${tx(o[0] - 8, o[1] + 20, 'O', { anchor: 'end', size: 19 })}`;
            if (mode === 'resolve') {
                const a = S(s.A), x = S([s.A[0], 0]), y = S([0, s.A[1]]), e1 = ph(0, 1), e2 = ph(1.2, 2.2), x1 = part1(a, x, e1), y1 = part1(a, y, e1);
                body += part(id, 'construction', ln(a[0], a[1], x1[0], x1[1], 'pencil', 1.3, '5 4') + ln(a[0], a[1], y1[0], y1[1], 'pencil', 1.3, '5 4'));
                if (e2 > 0) body += part(id, 'components', vec(O, [s.A[0] * e2, 0], 'a', '', 2.4) + vec(O, [0, s.A[1] * e2], 'green', '', 2.4)
                    + (e2 >= 1 ? tx(x[0], x[1] + 22, 'A_x', { anchor: 'middle', size: 19, color: 'a' }) + tx(y[0] - 10, y[1] + 6, 'A_y', { anchor: 'end', size: 19, color: 'green' }) : ''));
                body += part(id, 'A', vec(O, s.A, 'v', 'A')) + arc(o[0], o[1], 30, 0, p.alpha || 0, 'ink', 1.3) + tx(o[0] + 40, o[1] - 8, 'θ', { size: 18 });
                return figure(id, 560, fb.bottom + 50, body, label, key([['A', 'vector A'], ['components', 'components A_x and A_y'], ['construction', 'perpendiculars to the axes']]));
            }
            body += part(id, 'A', vec(O, s.A, 'ink', 'A'));
            if (mode === 'parallelogram') {
                const P = S(s.A), Q = S(s.B), Sx = S(s.R), q1 = part1(Q, Sx, ph(0, 1)), p1 = part1(P, Sx, ph(1, 2));
                body += part(id, 'construction', ln(Q[0], Q[1], q1[0], q1[1], 'pencil', 1.3, '5 4') + ln(P[0], P[1], p1[0], p1[1], 'pencil', 1.3, '5 4'));
                body += part(id, 'B', vec(O, s.B, 'ink', 'B'));
            } else {
                if (play && slide > 0) body += vec(O, dirB, 'pencil', '', 1.4, true);    // where B was
                body += part(id, 'B', vec(Bt, Bh, 'ink', grow < 1 ? '' : sub && turn >= 1 ? '−B' : turn > 0.1 && turn < 1 ? '' : 'B'));
            }
            if (hints && rGrow > 0) body += part(id, 'R', vec(O, part1(O, s.R, rGrow), 'v', rGrow >= 1 ? (sub ? 'A − B' : 'R') : ''));
            return figure(id, 560, fb.bottom + 50, body, label, key([['A', 'vector A'], ['B', sub ? '−B, head of A to …' : 'vector B'], ['R', 'resultant'], ['construction', 'sides of the parallelogram']]));
        }
    });

    /* Figs 3.12 (b)–3.15  average velocity / acceleration over Δt, and the limit Δt → 0 */
    const PATHS = {
        velocity: [[0.08, 0.48], [0.22, 0.62], [0.42, 0.74], [0.65, 0.8], [0.92, 0.82]],
        displacement: [[0.08, 0.48], [0.22, 0.62], [0.42, 0.74], [0.65, 0.8], [0.92, 0.82]],
        acceleration: [[0.1, 0.1], [0.3, 0.13], [0.45, 0.3], [0.55, 0.62], [0.68, 0.86], [0.92, 0.92]],
        components: [[0.1, 0.08], [0.3, 0.12], [0.42, 0.4], [0.52, 0.72], [0.66, 0.86], [0.9, 0.9]]
    };
    reg('path_limit', {
        title: 'Average velocity and acceleration over Δt, and the limit Δt → 0, on a curved path',
        use_when: 'Position and displacement vectors in a plane; average velocity along Δr; instantaneous velocity along the tangent; average acceleration along Δv; components v_x = v cos θ, v_y = v sin θ.',
        params: {
            mode: { type: 'string', required: true, enum: ['velocity', 'acceleration', 'displacement', 'components'], desc: 'velocity: r, r′, Δr (Fig 3.13); acceleration: v, v′, Δv (Fig 3.15); displacement: Δr with Δx, Δy (Fig 3.12 b); components: v_x, v_y, θ (Fig 3.14)' },
            dt: { type: 'number', min: 0, max: 0.8, desc: 'how far along the path P′ is after P (fraction of the path); 0 = the limit' },
            point: { type: 'number', min: 0, max: 1, desc: 'where P is on the path (fraction)' },
            index: { type: 'number', desc: 'subscript for P′, r′, Δr (1, 2, 3 as in the book; default ′)' },
            path: { type: 'array', desc: 'points [[x, y], …] in 0–1 the path passes through (smoothed)' },
            at: { type: 'number', min: 0, desc: 'time when played (set by Play): Δt shrinks to 0 (velocity, acceleration); P′ moves away from P (displacement); v, then its components (components)' }
        },
        parts: 'path, r, r2, dr, direction, v, v2, triangle, components',
        example: { mode: 'velocity', dt: 0.4 },
        controls: p => (p.mode === 'velocity' || p.mode === 'acceleration' ? [{ param: 'dt', label: 'Δt', min: 0, max: 0.6, step: 0.02 }] : []),
        animate: { param: 'at', end: p => ({ velocity: 4, acceleration: 4, displacement: 3, components: 3 }[p.mode] || 0), label: 't' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const mode = p.mode, acc = mode === 'acceleration', W = 560, H = acc ? 420 : 330, x0 = 70, y0 = 290;
            const Sx = q => [x0 + q[0] * 430, y0 - q[1] * 250];
            const pts = smoothPts(p.path || PATHS[mode], 30).map(Sx), seg = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1])), tot = seg.reduce((a, b) => a + b, 0);
            const at = f => { let want = clamp(f, 0, 1) * tot, i = 0; while (i < seg.length - 1 && want > seg[i]) { want -= seg[i]; i++; } const a = pts[i], b = pts[i + 1], r = want / (seg[i] || 1); return [a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r]; };
            const tan = f => unitTo(at(f - 0.004), at(f + 0.004));
            const f0 = p.point != null ? p.point : { velocity: 0.16, displacement: 0.3, acceleration: 0.14, components: 0.62 }[mode];
            const dt0 = p.dt != null ? p.dt : 0.4, sub = p.index ? `_${p.index}` : '′';
            // played: Δt shrinks to the limit, or (displacement) P′ moves off along the path from P
            const dt = p.at == null ? dt0 : mode === 'displacement' ? dt0 * easeIO(clamp(p.at / 2.4, 0, 1)) : Math.max(0, dt0 * (1 - p.at / 4));
            const P = at(f0), Q = at(f0 + dt), O = [x0, y0];
            let body = `${arr(id, x0 - 6, y0, x0 + 450, y0, 'ink', 1.6)}${arr(id, x0, y0 + 6, x0, 26, 'ink', 1.6)}${tx(x0 + 446, y0 + 22, 'x', { anchor: 'end', size: 19 })}${tx(x0 - 10, 34, 'y', { anchor: 'end', size: 19 })}${tx(x0 - 10, y0 + 20, 'O', { anchor: 'end', size: 19 })}`;
            body += part(id, 'path', poly(pts, 'v', 2.4) + arrowOn(pts, 0.03, 'v') + arrowOn(pts, 0.985, 'v'));
            // an arrow along u with its name written along it, set off to the upper-left of `base`
            const along = (base, u, txt, off, col) => { const b = [base[0] + u[1] * off, base[1] - u[0] * off], e = [b[0] + u[0] * 80, b[1] + u[1] * 80], ang = Math.atan2(-u[1], u[0]) * 180 / Math.PI, t = [b[0] + u[1] * 12, b[1] - u[0] * 12];
                const up = ang > 90 ? ang - 180 : ang < -90 ? ang + 180 : ang;   // keep the words upright
                return arr(id, b[0], b[1], e[0], e[1], col || 'ink', 1.8) + tx(up === ang ? t[0] : t[0] + u[0] * 80, up === ang ? t[1] : t[1] + u[1] * 80, txt, { size: 17, rotate: -up, color: col }); };
            const dirArrow = (u, txt) => part(id, 'direction', along([P[0] + u[0] * 20, P[1] + u[1] * 20], u, txt, 52));
            const lab = (q, s, dx, dy, anchor) => tx(q[0] + dx, q[1] + dy, s, { size: 19, anchor });
            if (mode === 'velocity' || mode === 'displacement') {
                body += part(id, 'r', ln(O[0], O[1], P[0], P[1], 'ink', 1.8) + arr(id, O[0], O[1], P[0], P[1], 'ink', 1.8) + lab([(O[0] + P[0]) / 2, (O[1] + P[1]) / 2], 'r', -14, 0, 'end'));
                if (dt > 0.003) {
                    body += part(id, 'r2', arr(id, O[0], O[1], Q[0], Q[1], 'ink', 1.8) + lab([(O[0] + Q[0]) / 2, (O[1] + Q[1]) / 2], `r${sub}`, 10, 16));
                    body += part(id, 'dr', arr(id, P[0], P[1], Q[0], Q[1], 'ink', 2.2) + lab([(P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2], `Δr${sub === '′' ? '' : sub}`, 4, 22));
                    body += dirArrow(unitTo(P, Q), 'Direction of v̄');
                    if (mode === 'displacement') {
                        body += ln(P[0], P[1], P[0], y0, 'ink', 1.2, '5 4') + ln(Q[0], Q[1], Q[0], y0, 'ink', 1.2, '5 4') + ln(P[0], P[1], x0, P[1], 'ink', 1.2, '5 4') + ln(Q[0], Q[1], x0, Q[1], 'ink', 1.2, '5 4')
                            + dim(id, P[0], y0 + 16, Q[0], y0 + 16) + tx((P[0] + Q[0]) / 2, y0 + 34, 'Δx', { anchor: 'middle', size: 18 }) + dim(id, x0 - 18, P[1], x0 - 18, Q[1]) + tx(x0 - 24, (P[1] + Q[1]) / 2 + 6, 'Δy', { anchor: 'end', size: 18 });
                    }
                } else if (mode === 'velocity') body += dirArrow(tan(f0), 'Direction of v');
                body += ball(P[0], P[1], 3.5, 'var(--ink)') + lab(P, 'P', -6, -10, 'end') + (dt > 0.003 ? ball(Q[0], Q[1], 3.5, 'var(--ink)') + lab(Q, `P${sub}`, 6, -8) : '');
            } else if (acc) {
                const L = 62, u = tan(f0), w = tan(f0 + dt), Vtip = [P[0] + u[0] * L, P[1] + u[1] * L];
                body += part(id, 'v', arr(id, P[0], P[1], Vtip[0], Vtip[1], 'ink', 2.2) + lab(Vtip, 'v', 6, 14));
                // triangle below the axes: v and v′ from one tail, Δv from the tip of v to the tip of v′
                const T0 = [250, 395], a1 = [T0[0] + u[0] * L, T0[1] + u[1] * L], a2 = [T0[0] + w[0] * L, T0[1] + w[1] * L], dv = unitTo(a1, a2);
                if (dt > 0.003) {
                    body += part(id, 'v2', arr(id, Q[0], Q[1], Q[0] + w[0] * L, Q[1] + w[1] * L, 'ink', 2.2) + lab([Q[0] + w[0] * L, Q[1] + w[1] * L], `v${sub === '′' ? '′' : '′'}`, 6, 4))
                        + ball(Q[0], Q[1], 3.5, 'var(--ink)') + lab(Q, `P${sub}`, 8, 18);
                    body += part(id, 'triangle', arr(id, T0[0], T0[1], a1[0], a1[1], 'ink', 2) + arr(id, T0[0], T0[1], a2[0], a2[1], 'ink', 2) + arr(id, a1[0], a1[1], a2[0], a2[1], 'v', 2.2)
                        + lab(a1, 'v', 6, 10) + lab(a2, 'v′', -6, -2, 'end') + tx((a1[0] + a2[0]) / 2 + 6, (a1[1] + a2[1]) / 2 - 8, 'Δv', { size: 18, color: 'v' }));
                    body += part(id, 'direction', along([x0 + 70 - dv[0] * 40, 150 - dv[1] * 40], dv, 'Direction of ā', 0, 'v'));
                } else {
                    // the limit: a along the change of the tangent
                    const u2 = tan(f0 + 0.03), d = unitTo([u[0], u[1]], [u2[0], u2[1]]);
                    body += part(id, 'direction', arr(id, P[0], P[1], P[0] + d[0] * 50, P[1] + d[1] * 50, 'v', 2.2) + lab([P[0] + d[0] * 50, P[1] + d[1] * 50], 'a', -6, -4, 'end'));
                    body += part(id, 'triangle', arr(id, T0[0], T0[1], a1[0], a1[1], 'ink', 2) + lab(a1, 'v', 6, 10) + arr(id, T0[0], T0[1], T0[0] + d[0] * 40, T0[1] + d[1] * 40, 'v', 2) + lab([T0[0] + d[0] * 40, T0[1] + d[1] * 40], 'a', -6, -2, 'end'));
                }
                body += ball(P[0], P[1], 3.5, 'var(--ink)') + lab(P, 'P', 4, 20);
            } else {
                // played: v grows along the tangent, then its components
                const g1 = p.at == null ? 1 : easeIO(clamp(p.at / 1.2, 0, 1)), g2 = p.at == null ? 1 : easeIO(clamp((p.at - 1.5) / 1.2, 0, 1));
                const u = tan(f0), L = 110, V = [P[0] + u[0] * L, P[1] + u[1] * L], Vg = [P[0] + u[0] * L * g1, P[1] + u[1] * L * g1];
                body += part(id, 'v', arr(id, P[0], P[1], Vg[0], Vg[1], 'ink', 2.2) + (g1 >= 1 ? lab([(P[0] + V[0]) / 2, (P[1] + V[1]) / 2], 'v', -8, -10, 'end') : ''));
                if (g2 > 0) body += part(id, 'components', arr(id, P[0], P[1], P[0] + (V[0] - P[0]) * g2, P[1], 'ink', 1.6) + ln(V[0], V[1], V[0], V[1] + (P[1] - V[1]) * g2, 'ink', 1.2, '4 3')
                    + arr(id, V[0], P[1], V[0], P[1] + (V[1] - P[1]) * g2, 'ink', 1.6) + arc(P[0], P[1], 26, 0, Math.atan2(-u[1], u[0]) * 180 / Math.PI * g2, 'ink', 1.2)
                    + (g2 >= 1 ? tx((P[0] + V[0]) / 2, P[1] + 20, 'v_x î', { anchor: 'middle', size: 18 }) + tx(V[0] + 8, (P[1] + V[1]) / 2 + 6, 'v_y ĵ', { size: 18 }) + tx(P[0] + 32, P[1] - 6, 'θ', { size: 17 }) : ''));
                body += ball(P[0], P[1], 3.5, 'var(--ink)') + lab(P, 'P', -6, -6, 'end');
            }
            return figure(id, W, H, body, label, key([['path', 'path of the object'], ['r', 'position vector r'], ['dr', 'displacement Δr'], ['direction', 'direction of average velocity / acceleration'],
                ['v', 'velocity at P'], ['v2', 'velocity at P′'], ['triangle', 'Δv from v and v′'], ['components', 'v_x and v_y']]));
        }
    });

    /* Figs 3.16, 3.17  projectile: launch components, the parabola with velocity components; Play flies the ball */
    function projState(p) {
        const g = p.g || G, th = (p.theta || 0) * Math.PI / 180, vx = p.v0 * Math.cos(th), vy0 = p.v0 * Math.sin(th), h0 = p.h0 || 0;
        const T = (vy0 + Math.sqrt(vy0 * vy0 + 2 * g * h0)) / g, H = h0 + vy0 * vy0 / (2 * g);
        return { g, th, vx, vy0, h0, T, H, R: vx * T, pos: t => [vx * t, h0 + vy0 * t - g * t * t / 2], vel: t => [vx, vy0 - g * t] };
    }
    const LAUNCH_INTRO = 3.2;   // s of drawing v₀ and its components before a launch-mode ball flies
    reg('projectile', {
        title: 'Projectile: launch velocity components, the parabolic path, velocity along the way',
        use_when: 'Projectile motion: v₀ cos θ₀ and v₀ sin θ₀; v_x constant, v_y = v₀ sin θ₀ − gt; time of flight, maximum height, range; equal ranges for θ and 90° − θ; thrown horizontally from a height.',
        params: {
            v0: { type: 'number', required: true, min: 0.1, desc: 'launch speed, m/s' },
            theta: { type: 'number', required: true, min: -89, max: 90, desc: 'launch angle above the horizontal, degrees' },
            h0: { type: 'number', min: 0, desc: 'launch height above the ground, m (default 0)' },
            g: { type: 'number', min: 0.1, desc: 'default 9.8' },
            mode: { type: 'string', enum: ['launch', 'path', 'plain'], desc: 'launch: v₀ and its components (Fig 3.16); path: velocity components at several points (Fig 3.17); plain: just the path' },
            compare: { type: 'array', desc: 'other launch angles to draw with the same speed, e.g. [30, 60]' },
            explode: { type: 'object', desc: '{at (fraction of the flight time, default 0.55), pieces [{m (share of the mass), dv [vx, vy] (m/s, kick relative to the shell)}]}: it bursts in mid-air (Fig 6.12). Internal forces only: the kicks are made to carry no net momentum, so the CM of the fragments keeps to the parabola' },
            values: { type: 'boolean', desc: 'true: numbers (range, height) on the figure' },
            hints: HINTS,
            at: { type: 'number', min: 0, desc: 'time when played, s (set by Play)' }
        },
        parts: 'path, launch, components, velocities, ball, others',
        example: { v0: 20, theta: 50, mode: 'path' },
        controls: [{ param: 'v0', label: 'v₀', min: 5, max: 40, step: 1, unit: 'm/s' }, { param: 'theta', label: 'θ₀', min: 0, max: 90, step: 1, unit: '°' }],
        animate: { param: 'at', end: p => (p.explode ? explodeState(p).tEnd : projState(p).T + (p.mode === 'launch' ? LAUNCH_INTRO : 0)), label: 't' },
        readout(p) {
            if (p.explode) { const e = explodeState(p); return [['CM of the fragments', e.tAll >= e.s.T - e.tb - 1e-6 ? 'stays on the parabola and lands where the shell would have' : 'on the parabola while all fragments are in the air', 'good'], ['range of the unburst shell', fmt(e.s.R, 'm')]]; }
            const s = projState(p), rows = [];
            const at = p.at == null ? null : p.at - (p.mode === 'launch' ? LAUNCH_INTRO : 0);
            if (at != null && at >= 0) { const t = Math.min(at, s.T), [x, y] = s.pos(t), [vx, vy] = s.vel(t); rows.push(['now: x, y', `${fmt(x, 'm')}, ${fmt(y, 'm')}`, 'note'], ['now: v_x (stays), v_y', `${fmt(vx, 'm/s')}, ${fmt(vy, 'm/s')}`, 'note']); }
            rows.push(['time of flight', fmt(s.T, 's')], ['greatest height', fmt(s.H, 'm')], ['range', fmt(s.R, 'm'), 'good']);
            if (!s.h0) rows.push(['R = v₀² sin 2θ₀ / g', fmt(p.v0 * p.v0 * Math.sin(2 * s.th) / s.g, 'm')]);
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            if (p.explode) return projExplode(p, id, label);
            // launch mode, played: first v₀ is drawn and split into its components, then the ball flies
            const intro = p.mode === 'launch' && p.at != null && p.at < LAUNCH_INTRO, at = p.at == null || intro ? null : p.at - (p.mode === 'launch' ? LAUNCH_INTRO : 0);
            const g1 = intro ? easeIO(clamp(p.at / 1.2, 0, 1)) : 1, g2 = intro ? easeIO(clamp((p.at - 1.5) / 1.2, 0, 1)) : 1;
            const s = projState(p), mode = p.mode || 'path', hints = p.hints !== false, others = (p.compare || []).map(a => projState(Object.assign({}, p, { theta: a })));
            const Rmax = Math.max(s.R, ...others.map(o => o.R), 1e-6), Hmax = Math.max(s.H, ...others.map(o => o.H), 1e-6);
            const k = Math.min(420 / Rmax, 230 / Hmax), W = 560, gy = 40 + Hmax * k, H = gy + 60, X = x => 80 + x * k, Y = y => gy - y * k;
            const pathPts = (st, t1) => { const o = []; for (let i = 0; i <= 80; i++) { const t = t1 * i / 80, [x, y] = st.pos(t); o.push([X(x), Y(y)]); } return o; };
            let body = `${arr(id, X(0) - 6, gy, X(Rmax) + 40, gy, 'ink', 1.6)}${arr(id, X(0), gy + 6, X(0), Math.max(14, Y(Hmax) - 30), 'ink', 1.6)}${tx(X(Rmax) + 36, gy + 22, 'x', { anchor: 'end', size: 19 })}${tx(X(0) - 8, Math.max(26, Y(Hmax) - 22), 'y', { anchor: 'end', size: 19 })}${tx(X(0) - 8, gy + 20, 'O', { anchor: 'end', size: 19 })}`;
            if (s.h0) body += `<rect x="${X(0) - 50}" y="${num(Y(s.h0), 1)}" width="50" height="${num(s.h0 * k, 1)}" style="fill:var(--fig-cliff, rgba(150,150,160,.35));stroke:var(--ink)" stroke-width="1.4"/>`;
            others.forEach((o, i) => { const pts = pathPts(o, o.T), m = pts[Math.round(pts.length * 0.5)]; body += part(id, 'others', poly(pts, ['amber', 'green', 'a'][i % 3], 2) + tx(m[0], m[1] - 10, `${p.compare[i]}°`, { anchor: 'middle', size: 17, color: ['amber', 'green', 'a'][i % 3] })); });
            const tShow = at != null ? clamp(at, 0, s.T) : s.T, full = pathPts(s, s.T);
            if (at != null) body += poly(full, 'pencil', 1, '3 5');
            if (!intro) body += part(id, 'path', poly(mode === 'launch' && at == null ? pathPts(s, s.T * 0.62) : pathPts(s, tShow), 'v', 2.4) + (at == null ? arrowOn(mode === 'launch' ? pathPts(s, s.T * 0.62) : full, mode === 'launch' ? 0.98 : 0.5, 'v') : ''));
            if (p.compare && p.compare.length) body += tx(X(s.R / 2), Y(s.H) - 10, `${p.theta}°`, { anchor: 'middle', size: 17, color: 'v' });
            const kv = 70 / Math.sqrt(p.v0 * p.v0 + 2 * s.g * s.h0), O = [X(0), Y(s.h0)];   // arrows scaled to the fastest speed, at landing
            const vbox = (t, labels) => {
                const [x, y] = s.pos(t), [vx, vy] = s.vel(t), P = [X(x), Y(y)], V = [P[0] + vx * kv, P[1] - vy * kv];
                let h = arr(id, P[0], P[1], V[0], V[1], 'ink', 2) + arr(id, P[0], P[1], V[0], P[1], 'ink', 1.5) + (Math.abs(vy) > 0.05 * p.v0 ? arr(id, P[0], P[1], P[0], V[1], 'a', 1.5) : '')
                    + ln(V[0], V[1], V[0], P[1], 'pencil', 1, '4 3') + ln(V[0], V[1], P[0], V[1], 'pencil', 1, '4 3');
                if (labels) h += tx(V[0] + 6, V[1] + (vy > 0 ? -2 : 14), 'v', { size: 18, weight: 700 }) + tx(V[0] + 4, P[1] + 16, 'v_x', { size: 15 }) + (Math.abs(vy) > 0.05 * p.v0 ? tx(P[0] - 6, (P[1] + V[1]) / 2 + 5, 'v_y', { anchor: 'end', size: 15, color: 'a' }) : tx(P[0], P[1] - 14, 'v_y = 0', { anchor: 'middle', size: 15, color: 'a' }));
                return h;
            };
            if (mode === 'launch' && at == null) {
                const kl = Math.min(3, (Y(0) - Y(s.H)) * 0.9 / Math.max(1e-6, s.vy0 * kv)), V = [O[0] + s.vx * kv * kl, O[1] - s.vy0 * kv * kl];   // as tall as the rise
                const Vg = [O[0] + (V[0] - O[0]) * g1, O[1] + (V[1] - O[1]) * g1], cx = O[0] + (V[0] - O[0]) * g2, cy = O[1] + (V[1] - O[1]) * g2;
                body += part(id, 'launch', arr(id, O[0], O[1], Vg[0], Vg[1], 'ink', 2.4) + (g1 >= 1 ? tx((O[0] + V[0]) / 2 - 10, (O[1] + V[1]) / 2, p.values ? `v_0 = ${fmt(p.v0, 'm/s')}` : 'v_0', { anchor: 'end', size: 19, weight: 700 }) : '')
                    + arc(O[0], O[1], 30, 0, p.theta * g1, 'ink', 1.3) + (g1 >= 1 ? tx(O[0] + 36, O[1] - 6, p.values ? `${fmt(p.theta)}°` : 'θ_0', { size: 18 }) : ''));
                // played: dashed drops from the head of v₀ to the axes, and the two components open out
                if (g2 > 0) body += part(id, 'components', ln(V[0], V[1], V[0], V[1] + (gy - V[1]) * g2, 'ink', 1.2, '5 4') + ln(V[0], V[1], V[0] + (O[0] - V[0]) * g2, V[1], 'ink', 1.2, '5 4')
                    + dim(id, O[0], gy + 18, cx, gy + 18) + dim(id, O[0] - 18, O[1], O[0] - 18, cy)
                    + (g2 >= 1 ? tx((O[0] + V[0]) / 2, gy + 38, 'v_0 cos θ_0', { anchor: 'middle', size: 17 }) + tx(O[0] - 26, (O[1] + V[1]) / 2, 'v_0 sin θ_0', { anchor: 'middle', size: 17, rotate: -90 }) : ''));
                if (g2 >= 1) body += arr(id, X(s.R * 0.85), Y(s.H * 0.9), X(s.R * 0.85), Y(s.H * 0.9) + 50, 'a', 2) + tx(X(s.R * 0.85) + 10, Y(s.H * 0.9) + 30, 'a = −g ĵ', { size: 18, color: 'a' });
            } else if (mode === 'path' && at == null && hints) {
                body += part(id, 'velocities', [0, 0.27, 0.5, 0.8, 1].map(f => vbox(s.T * f, true)).join(''));
            }
            if (at != null) {
                let gh = '';
                for (let t = 0; t < tShow - 1e-6; t += s.T / 10) { const [x, y] = s.pos(t); gh += `<circle cx="${num(X(x), 1)}" cy="${num(Y(y), 1)}" r="5" style="fill:var(--fig-v);opacity:.25"/>`; }
                const [x, y] = s.pos(tShow);
                body += part(id, 'ball', gh + vbox(tShow, true) + ball(X(x), Y(y), 7));
            }
            if (p.values && at == null) body += tx(X(s.R), gy + 22, `R = ${fmt(s.R, 'm')}`, { anchor: 'middle', size: 16, color: 'pencil' });
            return figure(id, W, H, body, label, key([['path', 'parabolic path'], ['launch', 'launch velocity v₀'], ['components', 'v₀ cos θ₀ and v₀ sin θ₀'], ['velocities', 'velocity and its components along the path'], ['ball', 'the ball now'], ['others', 'other launch angles']]));
        }
    });

    /* Fig 6.12  the shell bursts in mid-air: each fragment flies its own parabola, their CM (cmOf) keeps to the shell's */
    function explodeState(p) {
        const s = projState(p), e = p.explode || {}, tb = clamp(e.at != null ? e.at : 0.55, 0.05, 0.95) * s.T;
        let pieces = (e.pieces && e.pieces.length ? e.pieces : [{ m: 0.5, dv: [0.3 * p.v0, 0] }, { m: 0.5, dv: [-0.3 * p.v0, 0] }]).map(q => ({ m: q.m != null ? q.m : 1, dv: q.dv || [0, 0] }));
        // internal forces: whatever net momentum the kicks were given is taken out
        const M = pieces.reduce((a, q) => a + q.m, 0), mean = [0, 1].map(j => pieces.reduce((a, q) => a + q.m * q.dv[j], 0) / M);
        pieces = pieces.map(q => ({ m: q.m, dv: [q.dv[0] - mean[0], q.dv[1] - mean[1]] }));
        const [xb, yb] = s.pos(tb), [vxb, vyb] = s.vel(tb);
        const frag = pieces.map(q => { const vx = vxb + q.dv[0], vy = vyb + q.dv[1], tl = (vy + Math.sqrt(vy * vy + 2 * s.g * yb)) / s.g;
            return { m: q.m, tl, pos: t => { const u = Math.min(t, tl); return [xb + vx * u, Math.max(0, yb + vy * u - s.g * u * u / 2)]; } }; });
        const tAll = Math.min(...frag.map(f => f.tl));          // the CM keeps to the parabola until a fragment lands
        return { s, tb, xb, yb, frag, tAll, tEnd: tb + Math.max(...frag.map(f => f.tl)) + 0.3 };
    }
    function projExplode(p, id, label) {
        const e = explodeState(p), s = e.s, T = p.at, play = T != null, hints = p.hints !== false;
        const xs = [s.R].concat(e.frag.map(f => f.pos(f.tl)[0])), Hm = Math.max(s.H, ...e.frag.map(f => { let m = 0; for (let i = 0; i <= 40; i++) m = Math.max(m, f.pos(f.tl * i / 40)[1]); return m; }));
        const xMax = Math.max(...xs), xMin = Math.min(0, ...xs), k = Math.min(400 / (xMax - xMin), 200 / Hm), W = 560, gy = 50 + Hm * k, H = gy + 52;
        const X = x => 70 + (x - xMin) * k, Y = y => gy - y * k, P = q => [X(q[0]), Y(q[1])];
        const trace = (f, t0, t1) => { const o = []; for (let i = 0; i <= 50; i++) o.push(P(f(t0 + (t1 - t0) * i / 50))); return o; };
        let body = arr(id, X(xMin) - 10, gy, X(xMax) + 40, gy, 'ink', 1.6) + arr(id, X(0), gy + 6, X(0), 24, 'ink', 1.6) + tx(X(xMax) + 36, gy + 22, 'x', { anchor: 'end', size: 19 })
            + tx(X(0) - 8, 32, 'y', { anchor: 'end', size: 19 }) + tx(X(0) - 8, gy + 20, 'O', { anchor: 'end', size: 18 });
        const t = play ? T : e.tEnd, tb = e.tb;
        body += part(id, 'path', poly(trace(s.pos, 0, Math.min(t, tb)), 'ink', 2.2));
        if (!play) body += tx(X(s.R * 0.2), Y(s.H * 0.5), 'parabolic path', { size: 17 }) + tx(X(s.R * 0.2), Y(s.H * 0.5) + 20, 'of the projectile', { size: 17 });
        if (t < tb) return figure(id, W, H, body + ball(...P(s.pos(t)), 7), label, key([['path', 'path of the projectile']]));
        const after = Math.min(t - tb, Math.max(...e.frag.map(f => f.tl)));
        // the burst
        const B = P([e.xb, e.yb]);
        let star = '';
        for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8, r = i % 2 ? 12 : 22; star += ln(B[0], B[1], B[0] + r * Math.cos(a), B[1] + r * Math.sin(a), 'amber', 1.4); }
        body += part(id, 'explosion', star + tx(B[0] + 4, B[1] - 26, 'explosion', { size: 17 }));
        // the shell's parabola goes on, dashed: the path of the CM of the fragments
        const cmEnd = tb + Math.min(e.tAll, s.T - tb), mid = s.pos((tb + cmEnd) / 2);
        if (hints) body += part(id, 'cm-path', poly(trace(s.pos, tb, play ? Math.min(t, cmEnd) : cmEnd), 'v', 1.8, '7 5')
            + (!play ? tx(X(mid[0]) + 16, Y(mid[1]) + 6, 'path of the CM', { size: 16, color: 'v' }) + tx(X(mid[0]) + 16, Y(mid[1]) + 24, 'of the fragments', { size: 16, color: 'v' }) : ''));
        const cols = ['amber', 'green', 'a'], Mt = e.frag.reduce((a, z) => a + z.m, 0);
        let fr = '';
        e.frag.forEach((f, i) => {
            fr += poly(trace(f.pos, 0, after), cols[i % 3], 1.8);
            if (play) { const q = P(f.pos(after)); fr += ball(q[0], q[1], 3 + 5 * Math.sqrt(f.m / Mt), cvar(cols[i % 3])); }
        });
        body += part(id, 'fragments', fr);
        // the CM, worked out from where the fragments are now
        if (hints) {
            const tc = play ? Math.min(t - tb, e.tAll) : Math.min(e.tAll, s.T - tb), C = P(cmOf(e.frag.map(f => ({ m: f.m, at: f.pos(tc) }))).at);
            body += part(id, 'cm', `<path d="M${num(C[0] - 6, 1)},${num(C[1] - 6, 1)} L${num(C[0] + 6, 1)},${num(C[1] + 6, 1)} M${num(C[0] - 6, 1)},${num(C[1] + 6, 1)} L${num(C[0] + 6, 1)},${num(C[1] - 6, 1)}" style="stroke:var(--fig-v)" stroke-width="2.6"/>`
                + ((!play || t - tb >= s.T - tb) && e.tAll >= s.T - tb - 1e-6 ? ln(C[0], C[1] + 6, C[0], gy, 'pencil', 1, '3 4') + tx(C[0], gy + 22, 'x_c', { anchor: 'middle', size: 18 }) : ''));
        }
        return figure(id, W, H, body, label, key([['path', 'path of the projectile'], ['explosion', 'explosion'], ['fragments', 'paths of the fragments'], ['cm-path', 'path of the CM of the fragments'], ['cm', 'their centre of mass']]));
    }

    /* Fig 3.18  uniform circular motion: v, v′ and Δv; the limit Δt → 0; Play goes round */
    reg('circular_motion', {
        title: 'Uniform circular motion: velocity, change of velocity and centripetal acceleration',
        use_when: 'Uniform circular motion: v tangent, Δv points to the centre, a_c = v²/R towards the centre; similar triangles |Δv|/v = |Δr|/R.',
        params: {
            dtheta: { type: 'number', min: 0, max: 150, desc: 'angle Δθ between P and P′, degrees (0 = the limit: a at P, Fig 3.18 c)' },
            triangle: { type: 'boolean', desc: 'draw the triangle v, v′, Δv beside the circle (default true when Δθ > 0)' },
            R: { type: 'number', min: 0.01, desc: 'radius, m (for the numbers)' }, v: { type: 'number', min: 0, desc: 'speed, m/s (for the numbers)' },
            full: { type: 'boolean', desc: 'draw the whole circle (default: the arc the book shows)' },
            string: { type: 'boolean', desc: 'with full: a stone whirled on a string — the force towards the centre is the tension T = mv²/R (needs m for the number)' },
            m: { type: 'number', min: 0, desc: 'mass, kg (with string)' },
            at: { type: 'number', min: 0, desc: 'time when played (set by Play): with full, the object goes round (one turn takes 4 s); otherwise v and v′ are drawn, carried to G and Δv joins their heads' }
        },
        parts: 'circle, r, v, dr, triangle, a',
        example: { dtheta: 90 },
        controls: p => (p.R != null ? [{ param: 'v', label: 'v', min: 1, max: 30, step: 1, unit: 'm/s' }, { param: 'R', label: 'R', min: 1, max: 50, step: 1, unit: 'm' }] : [{ param: 'dtheta', label: 'Δθ', min: 0, max: 140, step: 5, unit: '°' }]),
        animate: { param: 'at', end: p => (p.full ? 8 : p.dtheta ? 6.6 : 3.3), label: 't' },
        readout(p) {
            const rows = [];
            if (p.dtheta) rows.push(['|Δv| / v = |Δr| / R = 2 sin(Δθ/2)', fmt(2 * Math.sin((p.dtheta || 0) * Math.PI / 360))]);
            if (p.string && p.m && p.R && p.v != null) rows.push(['tension T = m v² / R', fmt(p.m * p.v * p.v / p.R, 'N'), 'good']);
            if (p.R && p.v != null) rows.push(['a_c = v² / R (towards the centre)', fmt(p.v * p.v / p.R, 'm/s²'), 'good'], ['ω = v / R', fmt(p.v / p.R, 'rad/s')], ['period T = 2πR / v', fmt(2 * Math.PI * p.R / (p.v || 1e-9), 's')]);
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const C = [170, 175], R = 130, d = (p.dtheta || 0) * Math.PI / 180, W = 560, H = 350, play = !!p.full;    // full: still figure = the moment t = 0.5 s
            // played without full: the book's figure drawn in stages (how far a stage from t0 to t1 has got)
            const ph = (t0, t1) => (p.at == null || p.full ? 1 : easeIO(clamp((p.at - t0) / (t1 - t0), 0, 1)));
            const pos = a => [C[0] + R * Math.cos(a), C[1] - R * Math.sin(a)], tng = a => [-Math.sin(a), -Math.cos(a)];   // screen tangent, anticlockwise
            let body = '';
            if (p.full || play) body += part(id, 'circle', `<circle cx="${C[0]}" cy="${C[1]}" r="${R}" style="fill:none;stroke:var(--fig-v)" stroke-width="2"/>`);
            else { const pts = []; for (let i = 0; i <= 60; i++) { const a = -1.25 + 2.6 * i / 60; pts.push(pos(a)); } body += part(id, 'circle', poly(pts, 'v', 2) + arrowOn(pts, 0.12, 'v') + arrowOn(pts, 0.9, 'v')); }
            if (!(p.full && p.string)) body += ball(C[0], C[1], 3, 'var(--ink)') + tx(C[0] - 10, C[1] + 6, 'C', { anchor: 'end', size: 19 });
            const vL = 62;
            if (play) {
                const a = -Math.PI / 4 + 2 * Math.PI * (p.at != null ? p.at : 0.5) / 4, P = pos(a), t = tng(a);
                let gh = '';
                for (let k = 1; k <= 7; k++) { const q = pos(a - k * Math.PI / 6); gh += `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="5" style="fill:var(--fig-v);opacity:${num(0.3 - k * 0.035, 2)}"/>`; }
                body += part(id, 'r', (p.at != null ? gh : '') + ln(C[0], C[1], P[0], P[1], 'ink', p.string ? 2.6 : 1.4) + (p.string ? `<circle cx="${C[0]}" cy="${C[1]}" r="9" style="fill:var(--paper);stroke:var(--ink)" stroke-width="2"/>` + tx(C[0] - 14, C[1] + 26, 'hand', { anchor: 'end', size: 15 }) : ''));
                body += part(id, 'v', arr(id, P[0], P[1], P[0] + t[0] * vL, P[1] + t[1] * vL, 'ink', 2.4) + tx(P[0] + t[0] * vL + 6, P[1] + t[1] * vL, 'v', { size: 19, weight: 700 }));
                const u = unitTo(P, C);
                const fn = p.string ? 'T' : 'a';
                body += part(id, 'a', arr(id, P[0], P[1], P[0] + u[0] * 52, P[1] + u[1] * 52, 'a', 2.4) + tx(P[0] + u[0] * 60 + u[1] * 14, P[1] + u[1] * 60 + 5 - u[0] * 14, fn, { anchor: 'middle', size: 19, weight: 700, color: 'a' }));
                body += ball(P[0], P[1], 7) + tx(380, 120, p.string ? 'the string pulls' : 'speed stays the same,', { size: 18 }) + tx(380, 144, p.string ? 'the stone inwards:' : 'direction keeps turning:', { size: 18 })
                    + tx(380, 168, p.string ? 'T turns its momentum' : 'a points to the centre', { size: 18, color: 'a' });
                return figure(id, W, H, body, label, key([['circle', 'circular path'], ['v', 'velocity (tangent)'], ['a', 'centripetal acceleration']]));
            }
            if (d < 1e-6) {
                const a = -0.7, P = pos(a), t = tng(a), u = unitTo(P, C), g1 = ph(0, 1.2), g2 = ph(1.5, 2.7);
                body += part(id, 'r', ln(C[0], C[1], P[0], P[1], 'ink', 1.8) + tx((C[0] + P[0]) / 2 + 8, (C[1] + P[1]) / 2 - 6, 'r', { size: 19 }));
                body += part(id, 'v', arr(id, P[0], P[1], P[0] + t[0] * vL * g1, P[1] + t[1] * vL * g1, 'ink', 2.2) + (g1 >= 1 ? tx(P[0] + t[0] * vL + 8, P[1] + t[1] * vL + 4, 'v', { size: 19 }) : ''));
                if (g2 > 0) body += part(id, 'a', arr(id, P[0] + u[0] * 4, P[1] + u[1] * 4, P[0] + u[0] * (4 + 66 * g2), P[1] + u[1] * (4 + 66 * g2), 'a', 2.4) + (g2 >= 1 ? tx(P[0] + u[0] * 80, P[1] + u[1] * 80, 'a', { anchor: 'middle', size: 19, color: 'a' }) : ''));
                body += ball(P[0], P[1], 3.5, 'var(--ink)') + tx(P[0] + 8, P[1] + 20, 'P', { size: 19 });
                return figure(id, W, H, body, label, key([['circle', 'circular path'], ['r', 'r'], ['v', 'velocity v'], ['a', 'acceleration towards the centre']]));
            }
            const aP = -d / 2, aQ = d / 2, P = pos(aP), Q = pos(aQ), tP = tng(aP), tQ = tng(aQ);
            body += part(id, 'r', ln(C[0], C[1], P[0], P[1], 'ink', 1.8) + ln(C[0], C[1], Q[0], Q[1], 'ink', 1.8) + tx((C[0] + P[0]) / 2 + 2, (C[1] + P[1]) / 2 + 20, 'r', { size: 19 }) + tx((C[0] + Q[0]) / 2 + 2, (C[1] + Q[1]) / 2 - 10, 'r′', { size: 19 })
                + arc(C[0], C[1], 26, -d / 2 * 180 / Math.PI, d / 2 * 180 / Math.PI, 'ink', 1.3) + tx(C[0] + 32, C[1] + 6, 'Δθ', { size: 17 }) + ln(C[0], C[1], 360, C[1], 'ink', 1.1, '5 4'));
            body += part(id, 'dr', arr(id, P[0], P[1], Q[0], Q[1], 'ink', 1.8) + tx(P[0] - 6, C[1] - 6, 'Δr', { anchor: 'end', size: 18 }));
            const g1 = ph(0, 1.2), g2 = ph(1.5, 2.7), g3 = ph(3, 4.4), g4 = ph(4.7, 5.9);
            body += part(id, 'v', arr(id, P[0], P[1], P[0] + tP[0] * vL * g1, P[1] + tP[1] * vL * g1, 'ink', 2.2) + (g1 >= 1 ? tx(P[0] + tP[0] * vL + 6, P[1] + tP[1] * vL + 6, 'v', { size: 19 }) : '')
                + arr(id, Q[0], Q[1], Q[0] + tQ[0] * vL * g2, Q[1] + tQ[1] * vL * g2, 'ink', 2.2) + (g2 >= 1 ? tx(Q[0] + tQ[0] * vL + 4, Q[1] + tQ[1] * vL - 2, 'v′', { size: 19 }) : ''));
            body += ball(P[0], P[1], 3, 'var(--ink)') + tx(P[0] + 4, P[1] + 22, 'P', { size: 19 }) + ball(Q[0], Q[1], 3, 'var(--ink)') + tx(Q[0] + 6, Q[1] - 8, 'P′', { size: 19 });
            if (p.triangle !== false && g3 > 0) {
                // copies of v and v′ carried (without turning) from P and P′ to one point G; Δv joins their heads
                const G0 = [440, C[1] + 60], gv = [P[0] + (G0[0] - P[0]) * g3, P[1] + (G0[1] - P[1]) * g3], gw = [Q[0] + (G0[0] - Q[0]) * g3, Q[1] + (G0[1] - Q[1]) * g3];
                const Vt = [G0[0] + tP[0] * vL, G0[1] + tP[1] * vL], Wt = [G0[0] + tQ[0] * vL, G0[1] + tQ[1] * vL], Dt = [Vt[0] + (Wt[0] - Vt[0]) * g4, Vt[1] + (Wt[1] - Vt[1]) * g4];
                let tri = arr(id, gv[0], gv[1], gv[0] + tP[0] * vL, gv[1] + tP[1] * vL, 'ink', 2) + arr(id, gw[0], gw[1], gw[0] + tQ[0] * vL, gw[1] + tQ[1] * vL, 'ink', 2);
                if (g3 >= 1) tri += tx(Vt[0] + 6, Vt[1] + 8, 'v', { size: 18 }) + tx(Wt[0] - 6, Wt[1] + 8, 'v′', { anchor: 'end', size: 18 }) + tx(G0[0], G0[1] + 22, 'G', { anchor: 'middle', size: 18 })
                    + arc(G0[0], G0[1], 20, 90 - d / 2 * 180 / Math.PI, 90 + d / 2 * 180 / Math.PI, 'ink', 1.2) + tx(G0[0], G0[1] - 26, 'Δθ', { anchor: 'middle', size: 15 });
                if (g4 > 0) tri += arr(id, Vt[0], Vt[1], Dt[0], Dt[1], 'v', 2.4) + (g4 >= 1 ? tx((Vt[0] + Wt[0]) / 2, Vt[1] - 10, 'Δv', { anchor: 'middle', size: 18, color: 'v' }) : '');
                body += part(id, 'triangle', tri);
            }
            return figure(id, W, H, body, label, key([['circle', 'circular path'], ['r', 'r and r′'], ['dr', 'Δr'], ['v', 'velocities v, v′'], ['triangle', 'Δv = v′ − v, pointing to the centre']]));
        }
    });

    /* ======================================================================
       Class 11, Laws of Motion (Ch 4)
       ====================================================================== */
    // a force's direction: degrees anticlockwise from +x, or a word; slope words are relative to a surface rising to the right by s°
    const DIRS = { right: 0, up: 90, left: 180, down: 270 };
    const DIR_WORDS = { right: 'to the right', left: 'to the left', up: 'straight up', down: 'straight down', up_slope: 'up the slope', down_slope: 'down the slope',
        normal: 'perpendicular to the surface, out of it', into: 'perpendicular to the surface, into it' };
    function dirDeg(f, s, where) {
        if (typeof f.angle === 'number') return f.angle;
        const d = f.dir != null ? f.dir : f.angle;
        if (d in DIRS) return DIRS[d];
        if (d === 'up_slope') return s;
        if (d === 'down_slope') return s + 180;
        if (d === 'normal') return s + 90;
        if (d === 'into') return s - 90;
        throw new Error(`${where}: give angle (degrees from +x) or dir (right|left|up|down|up_slope|down_slope|normal|into)`);
    }
    const ang360 = a => ((a % 360) + 360) % 360;
    // forces as numbers: each force's components, the net force, and its parts along and across the surface
    function fbdSolve(p) {
        const s = (p.surface && p.surface.angle) || 0, rad = d => d * Math.PI / 180;
        const forces = (p.forces || []).map((f, i) => {
            const a = dirDeg(f, s, `forces[${i}]`), m = typeof f.mag === 'number' ? f.mag : null;
            if (m != null && m < 0) throw new Error(`forces[${i}]: mag must be ≥ 0 (point it the other way instead)`);
            return { name: f.name || f.label || `F${i + 1}`, label: f.label || f.name || `F${i + 1}`, mag: m, angle_deg: r4(ang360(a)), x: m == null ? null : r4(m * Math.cos(rad(a))), y: m == null ? null : r4(m * Math.sin(rad(a))) };
        });
        // the net force is the vector sum, worked out by the same code as vector_diagram's sum (one place for vector maths)
        const known = forces.filter(f => f.mag != null), keys = known.map((f, i) => `f${i}`);
        const vt = known.length ? vdResolve({ vectors: known.map((f, i) => ({ name: keys[i], mag: f.mag, angle: f.angle_deg })).concat([{ name: 'net', sum: keys }]) }).table : [];
        const netRow = vt.find(v => v.name === 'net') || { x: 0, y: 0 }, nx = netRow.x, ny = netRow.y, nm = Math.hypot(nx, ny);
        const big = Math.max(1e-9, ...known.map(f => f.mag)), zero = nm < 1e-3 * big;   // given sizes are rounded: within 0.1% counts as balanced
        const along = nx * Math.cos(rad(s)) + ny * Math.sin(rad(s)), across = -nx * Math.sin(rad(s)) + ny * Math.cos(rad(s));
        const out = { forces, net: { x: r4(zero ? 0 : nx), y: r4(zero ? 0 : ny), mag: r4(zero ? 0 : nm), angle_deg: zero ? null : r4(ang360(degOf(nx, ny))) }, equilibrium: zero };
        if (p.surface) Object.assign(out, { net_along_surface: r4(zero ? 0 : along), net_perpendicular_to_surface: r4(zero ? 0 : across) });
        if (forces.some(f => f.mag == null)) out.note = 'forces without mag are drawn but left out of the sums';
        if (p.mass) {
            out.acceleration = { x: r4(out.net.x / p.mass), y: r4(out.net.y / p.mass), mag: r4(out.net.mag / p.mass) };
            if (p.surface) out.acceleration.along_surface = r4(out.net_along_surface / p.mass);
        }
        return out;
    }
    const FBD_STEP = 1.5;
    reg('free_body', {
        title: 'Free-body diagram: a body with the forces on it, the net force and the motion it causes',
        use_when: 'Any free-body diagram: forces on a block, ball, car or point (weight, normal reaction, friction, tension, applied, spring, buoyancy), on level ground, on an incline or hanging; '
            + 'components along and across a slope; equilibrium (net force zero); F = ma. The tool adds the forces itself; Play can draw them one by one and move the body under the net force.',
        params: {
            forces: { type: 'array', required: true, desc: 'each {label (e.g. "mg", "N", "T_1"), name (to refer to it), mag (size; arrows are drawn to scale), angle (degrees anticlockwise from +x) OR dir (right|left|up|down|up_slope|down_slope|normal|into), '
                + 'value (write "= size unit" on the label), unknown (true: never write its size), color (ink|v|a|amber|green), dashed, note (caption for its step when played), '
                + 'angle_mark (optional text, e.g. "θ = 37°": draws the angle between the force and the surface, or the floor line, with this label)}' },
            body: { type: 'string', enum: ['box', 'dot', 'ball', 'car', 'block_cylinder', 'trolley'], desc: 'what the forces act on (default box; dot for a particle or a point of a rope)' },
            body_label: { type: 'string', desc: 'written on the body, e.g. "m", "20 kg", "W"' },
            surface: { type: 'object', desc: '{angle (degrees; > 0 rises to the right), label (angle name, default θ), kind (ground default | none)} — the body rests on it and slope words follow it' },
            components: { type: 'array', desc: 'resolve a force along and across the surface (or an axis): {of (force name), axis ("surface" or degrees), labels [along, across] e.g. ["mg sin θ", "mg cos θ"], chain ("along" | "across": drawn head to tail ending at the force tip, that part first, instead of both from the body)}' },
            net: { type: 'boolean', desc: 'draw the net force (the tool adds the forces); "net force = 0" is written when they cancel' },
            acceleration: { type: 'object', desc: 'an acceleration arrow beside the body: {label (default a), angle or dir, value text e.g. "0.1 m s⁻²"}' },
            mass: { type: 'number', min: 0, desc: 'kg: compute() gives a = F_net / m, and Play moves the body' },
            move: { type: 'boolean', desc: 'Play moves the body along the surface (or along x) under the net force, a = F_net / m (needs mass)' },
            v0: { type: 'number', desc: 'speed along the surface at the start, m/s (+ = up the slope / to the right), when it moves' },
            values: { type: 'boolean', desc: 'write every known size on its label' }, unit: { type: 'string', desc: 'force unit (default N)' },
            build: { type: 'boolean', desc: 'Play draws the forces one at a time in the order listed (then components, then the net force), before any motion' },
            hints: { type: 'boolean', desc: 'false: no net force, no sizes of unknown forces (for questions)' },
            avoid_arrows: { type: 'boolean', desc: 'true: names and values are placed clear of the arrows as well as of each other (default false: beside the arrow heads as usual)' },
            at: { type: 'number', min: 0, desc: 'time when played (set by Play)' }
        },
        parts: 'body, surface, force-<name>, components, net, acceleration',
        example: { body: 'box', body_label: 'm', surface: { angle: 15 }, mass: 4, values: true,
            forces: [{ label: 'mg', mag: 39.2, dir: 'down' }, { label: 'N', mag: 37.86, dir: 'normal' }, { label: 'f_s', mag: 10.15, dir: 'up_slope' }],
            components: [{ of: 'mg', axis: 'surface', labels: ['mg sin θ', 'mg cos θ'] }], net: true, build: true },
        compute(p) { return fbdSolve(p); },
        readout(p) {
            let s;
            try { s = fbdSolve(p); } catch (e) { return []; }
            if (p.hints === false) return [];
            const u = p.unit || 'N', rows = [['net force', s.equilibrium ? '0 (equilibrium)' : `${fmt(s.net.mag, u)} at ${fmt(s.net.angle_deg)}° from +x`, 'good']];
            if (p.surface && !s.equilibrium) rows.push(['along the surface / across it', `${fmt(s.net_along_surface, u)} / ${fmt(s.net_perpendicular_to_surface, u)}`]);
            if (s.acceleration) rows.push(['a = F_net / m', fmt(p.surface ? s.acceleration.along_surface : s.acceleration.mag, 'm/s²'), 'good']);
            return rows;
        },
        animate: { param: 'at', end: p => { try { return fbdTimes(p).end; } catch (e) { return 0; } }, label: 't' },
        validate(p) { const e = checkParams(this.params, p); if (!e.length) { try { fbdSolve(p); (p.components || []).forEach((c, i) => { if (!(p.forces || []).some(f => (f.name || f.label) === c.of)) e.push(`components[${i}]: no force named "${c.of}"`); }); } catch (x) { e.push(x.message); } } return e; },
        render(p, id, label) { return fbdRender(p, id, label); }
    });
    // when each part is drawn while playing, and how the body moves after that
    function fbdTimes(p) {
        const nF = (p.forces || []).length, build = p.build === true;
        const steps = build ? nF + ((p.components || []).length ? 1 : 0) + (p.net && p.hints !== false ? 1 : 0) + (p.acceleration ? 1 : 0) : 0;
        const buildEnd = steps ? steps * FBD_STEP + 0.3 : 0;
        let move = null;
        if (p.move && p.mass) {
            const s = fbdSolve(p), a = (p.surface ? s.net_along_surface : s.net.x) / p.mass, v0 = p.v0 || 0;
            if (Math.abs(a) > 1e-9 || Math.abs(v0) > 1e-9) {
                // stops when it comes to rest (friction does not push it back); otherwise 3 s of motion
                const tStop = a * v0 < 0 ? -v0 / a : Infinity, T = Math.min(3, tStop);
                move = { a, v0, T };
            }
        }
        return { steps, buildEnd, move, end: buildEnd + (move ? move.T + 0.4 : 0) };
    }
    function fbdRender(p, id, label) {
        const sol = fbdSolve(p), sA = (p.surface && p.surface.angle) || 0, rad = d => d * Math.PI / 180, hints = p.hints !== false, unit = p.unit || 'N';
        const times = fbdTimes(p), T = p.at, play = T != null;
        const stepE = n => (!play || !times.steps ? 1 : easeIO(clamp((T - (n - 1) * FBD_STEP) / 1.1, 0, 1)));
        // motion: distance along the surface so far (m) → px
        let shift = 0, vNow = null;
        if (play && times.move && T > times.buildEnd) {
            const { a, v0, T: Tm } = times.move, t = Math.min(T - times.buildEnd, Tm), smax = Math.max(Math.abs(v0 * Tm + a * Tm * Tm / 2), 0.2);
            const kpx = 150 / smax;
            shift = (v0 * t + a * t * t / 2) * kpx;
            vNow = v0 + a * t;
        }
        let W = 560;
        const bodyKind = p.body || 'box', u = [Math.cos(rad(sA)), -Math.sin(rad(sA))], nrm = [-Math.sin(rad(sA)), -Math.cos(rad(sA))];
        const half = { box: [30, 22], dot: [4, 4], ball: [20, 20], car: [50, 32], block_cylinder: [30, 22], trolley: [34, 20] }[bodyKind];
        // arrows to scale: the largest is 110 px, none shorter than reaches past the body
        const known = sol.forces.filter(f => f.mag != null), big = Math.max(1e-9, ...known.map(f => f.mag));
        const minL = Math.max(34, Math.max(...half) + 22);
        const len = f => (f.mag == null ? 80 : Math.max(minL, 110 * f.mag / big));
        // lay the drawing out around the body centre C, then fit the height
        const tips = sol.forces.map(f => [Math.cos(rad(f.angle_deg)) * len(f), -Math.sin(rad(f.angle_deg)) * len(f)]);
        const ys = tips.map(q => q[1]).concat([-half[1] - (bodyKind === 'block_cylinder' ? 56 : 10), half[1] + (p.surface ? (Math.abs(sA) >= 0.5 ? 70 : 24) : 10)]), top = -Math.min(...ys) + 40, bottom = Math.max(...ys) + 44;
        // as wide as the arrows and their names need (narrower figures stay readable side by side); a slope or motion needs the full width
        if (!(p.surface && Math.abs(sA) >= 0.5) && !(p.move && p.mass) && !p.acceleration) W = clamp(2 * Math.max(half[0] + 30, ...tips.map(q => Math.abs(q[0]))) + 150, 300, 560);
        const C0 = [W / 2 - (p.surface && sA ? 20 : 0), top], C = [C0[0] + u[0] * shift, C0[1] + u[1] * shift];
        const H = top + bottom + (p.acceleration ? 10 : 0);
        let body = '';
        // the surface under the body
        if (p.surface && p.surface.kind !== 'none') {
            const contact0 = [C0[0] - nrm[0] * half[1], C0[1] - nrm[1] * half[1]];
            if (Math.abs(sA) < 0.5) body += part(id, 'surface', ground(30, W - 30, contact0[1]));
            else {
                const drop = Math.min(70, 200 * Math.abs(Math.sin(rad(sA)))), sg = sA > 0 ? 1 : -1;
                const foot = [contact0[0] - u[0] * drop / Math.abs(Math.sin(rad(sA))), contact0[1] - u[1] * drop / Math.abs(Math.sin(rad(sA)))];
                const crest = [contact0[0] + u[0] * 190, contact0[1] + u[1] * 190], baseY = foot[1];
                body += part(id, 'surface', shade([foot, crest, [crest[0], baseY]], 'var(--fig-cliff, rgba(150,150,160,.25))')
                    + poly([foot, crest], 'ink', 2.2) + ln(Math.min(foot[0], crest[0]) - 10, baseY, Math.max(foot[0], crest[0]) + 10, baseY, 'ink', 2) + ln(crest[0], crest[1], crest[0], baseY, 'ink', 1.2, '5 4')
                    + arc(foot[0], foot[1], 34, sg > 0 ? 0 : 180 - Math.abs(sA), sg > 0 ? Math.abs(sA) : 180, 'ink', 1.3)
                    + tx(foot[0] + sg * 46, foot[1] - 6, p.surface.label || (p.values ? `${fmt(Math.abs(sA))}°` : 'θ'), { anchor: 'middle', size: 18 }));
            }
        }
        // ghosts of the body where it was, every 0.5 s of the motion
        if (play && times.move && T > times.buildEnd) {
            const { a, v0 } = times.move, Tm = times.move.T, smax = Math.max(Math.abs(v0 * Tm + a * Tm * Tm / 2), 0.2), kpx = 150 / smax;
            for (let t = 0; t < Math.min(T - times.buildEnd, Tm) - 1e-6; t += 0.5) {
                const sh = (v0 * t + a * t * t / 2) * kpx, g = [C0[0] + u[0] * sh, C0[1] + u[1] * sh];
                body += `<g opacity="0.22">${fbdBody(bodyKind, g, half, sA, '')}</g>`;
            }
        }
        fbdBody.angles = sol.forces.map(f => f.angle_deg);
        body += part(id, 'body', fbdBody(bodyKind, C, half, sA, p.body_label));
        // label boxes already used, to keep names apart
        const taken = [[C[0] - half[0] - 4, C[1] - half[1] - 4, C[0] + half[0] + 4, C[1] + half[1] + 4]];
        const ov = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
        // avoid_arrows: points along every arrow (forces, their parts, the net force), which names then keep clear of
        const arrowPts = p.avoid_arrows ? fbdArrowPoints(p, sol, C, len, sA, minL, big, half, bodyKind, hints) : [];
        const placeLabel = (tip, dirv, text, size) => {
            // beyond the arrow head, or beside it if that is crowded
            const w = plainLen0(text) * size * 0.45 + 4, cands = [[dirv[0] * 14, dirv[1] * 14 + 6], [-dirv[1] * 16 + dirv[0] * 4, dirv[0] * 16 + 6], [dirv[1] * 16 + dirv[0] * 4, -dirv[0] * 16 + 6], [dirv[0] * 30, dirv[1] * 30 + 6]];
            if (p.avoid_arrows) cands.push([-dirv[1] * 30 + dirv[0] * 8, dirv[0] * 30 + 6], [dirv[1] * 30 + dirv[0] * 8, -dirv[0] * 30 + 6], [dirv[0] * 48, dirv[1] * 48 + 6]);
            let best = null;
            cands.forEach((o, i) => {
                const x = tip[0] + o[0], y = tip[1] + o[1], anchor = Math.abs(o[0]) < 6 ? 'middle' : o[0] > 0 ? 'start' : 'end';
                const x0 = anchor === 'end' ? x - w : anchor === 'middle' ? x - w / 2 : x, bx = [x0, y - size * 0.8, x0 + w, y + size * 0.2];
                const crossed = arrowPts.length ? arrowPts.filter(q => q[0] > bx[0] - 2 && q[0] < bx[2] + 2 && q[1] > bx[1] - 2 && q[1] < bx[3] + 2).length : 0;
                const sc = taken.reduce((c, t) => c + ov(bx, t), 0) * 10 + i * 30 + crossed * 400 + (bx[0] < 2 || bx[2] > W - 2 ? 2000 : 0);
                if (!best || sc < best.sc) best = { x, y, anchor, bx, sc };
            });
            taken.push(best.bx);
            return best;
        };
        const nameOf = (f, sf) => ((p.values || f.value) && sf.mag != null && !f.unknown ? `${sf.label} = ${fmt(sf.mag, unit)}` : sf.label);
        let n = 0;
        (p.forces || []).forEach((f, i) => {
            const sf = sol.forces[i], e = stepE(++n);
            if (e <= 0) return;
            const L = len(sf) * e, d = [Math.cos(rad(sf.angle_deg)), -Math.sin(rad(sf.angle_deg))], tip = [C[0] + d[0] * L, C[1] + d[1] * L];
            let h = arr(id, C[0], C[1], tip[0], tip[1], f.color || 'ink', 2.4, f.dashed);
            if (e >= 1) { const lb = placeLabel(tip, d, nameOf(f, sf), 19); h += tx(lb.x, lb.y, nameOf(f, sf), { anchor: lb.anchor, size: 19, weight: 700, color: f.color }); }
            if (e >= 1 && f.angle_mark) h += fbdAngleMark(f, sf, C, sA, half, placeLabel);
            body += part(id, `force-${slugify(sf.name)}`, h);
        });
        if ((p.components || []).length) {
            const e = stepE(++n);
            if (e > 0) {
                let h = '';
                (p.components || []).forEach(c => {
                    const sf = sol.forces.find(f => f.name === c.of || f.label === c.of);
                    if (!sf) return;
                    const ax = c.axis == null || c.axis === 'surface' ? sA : +c.axis, L = len(sf), d = rad(sf.angle_deg - ax), pa = L * Math.cos(d), pp = L * Math.sin(d);
                    const ua = [Math.cos(rad(ax)), -Math.sin(rad(ax))], un = [-Math.sin(rad(ax)), -Math.cos(rad(ax))];
                    const A = [C[0] + ua[0] * pa * e, C[1] + ua[1] * pa * e], B = [C[0] + un[0] * pp * e, C[1] + un[1] * pp * e];
                    const full = [C[0] + Math.cos(rad(sf.angle_deg)) * L, C[1] - Math.sin(rad(sf.angle_deg)) * L];
                    if (c.chain) {
                        // head to tail, ending at the force's tip (a right triangle): first one part from the body, then the other from its end
                        const across1 = c.chain === 'across', P1 = across1 ? B : A, d1 = across1 ? un : ua, d2 = across1 ? ua : un, s1 = across1 ? pp : pa, s2 = across1 ? pa : pp;
                        const Q = [C[0] + d1[0] * s1, C[1] + d1[1] * s1], Q2 = [Q[0] + d2[0] * s2 * e, Q[1] + d2[1] * s2 * e];
                        h += arr(id, C[0], C[1], P1[0], P1[1], 'pencil', 1.8, true) + (e > 0.3 ? arr(id, Q[0], Q[1], Q2[0], Q2[1], 'pencil', 1.8, true) : '');
                        if (e >= 1) {
                            const labs = c.labels || [`${sf.label}∥`, `${sf.label}⊥`], lab1 = across1 ? labs[1] : labs[0], lab2 = across1 ? labs[0] : labs[1];
                            const m1 = [(C[0] + Q[0]) / 2, (C[1] + Q[1]) / 2], m2 = [(Q[0] + full[0]) / 2, (Q[1] + full[1]) / 2];
                            // each name beside the middle of its part, on the side away from the force arrow
                            [[m1, s1 < 0 ? [-d1[0], -d1[1]] : d1, lab1, m2], [m2, s2 < 0 ? [-d2[0], -d2[1]] : d2, lab2, m1]].forEach(([m, dv, t, other]) => {
                                let nn = [-dv[1], dv[0]];
                                if ((m[0] + nn[0] - other[0]) ** 2 + (m[1] + nn[1] - other[1]) ** 2 < (m[0] - nn[0] - other[0]) ** 2 + (m[1] - nn[1] - other[1]) ** 2) nn = [-nn[0], -nn[1]];
                                const lb = placeLabel([m[0] + nn[0] * 4 - dv[0] * 0, m[1] + nn[1] * 4], nn, t, 17);
                                h += tx(lb.x, lb.y, t, { anchor: lb.anchor, size: 17, color: 'pencil' });
                            });
                        }
                        return;
                    }
                    h += arr(id, C[0], C[1], A[0], A[1], 'pencil', 1.8, true) + arr(id, C[0], C[1], B[0], B[1], 'pencil', 1.8, true);
                    if (e >= 1) {
                        h += ln(full[0], full[1], A[0], A[1], 'pencil', 1, '3 4') + ln(full[0], full[1], B[0], B[1], 'pencil', 1, '3 4');
                        const labs = c.labels || [`${sf.label}∥`, `${sf.label}⊥`], vals = [sf.mag != null ? sf.mag * Math.cos(d) : null, sf.mag != null ? sf.mag * Math.sin(d) : null];
                        [[A, ua, pa], [B, un, pp]].forEach(([q, uu, s0], j) => {
                            const dv = s0 < 0 ? [-uu[0], -uu[1]] : uu, t = p.values && vals[j] != null ? `${labs[j]} = ${fmt(Math.abs(vals[j]), unit)}` : labs[j];
                            const lb = placeLabel(q, dv, t, 17);
                            h += tx(lb.x, lb.y, t, { anchor: lb.anchor, size: 17, color: 'pencil' });
                        });
                    }
                });
                body += part(id, 'components', h);
            }
        }
        if (p.net && hints) {
            const e = stepE(++n);
            if (e > 0) {
                if (sol.equilibrium) { if (e >= 1) body += part(id, 'net', tx(W / 2, H + 14, 'net force = 0', { anchor: 'middle', size: 19, color: 'v' })); }
                else {
                    // along a force already drawn, the net force runs beside it, not on top of it
                    const L = Math.max(minL, 110 * sol.net.mag / big) * e, d = [Math.cos(rad(sol.net.angle_deg)), -Math.sin(rad(sol.net.angle_deg))];
                    const along = sol.forces.some(f => Math.abs(((f.angle_deg - sol.net.angle_deg + 540) % 360) - 180) < 8), sep = bodyKind === 'dot' ? 14 : Math.max(...half) + 16, off = along ? [d[1] * sep, -d[0] * sep] : [0, 0];
                    const c0 = [C[0] + off[0], C[1] + off[1]], tip = [c0[0] + d[0] * L, c0[1] + d[1] * L];
                    let h = arr(id, c0[0], c0[1], tip[0], tip[1], 'v', 3);
                    if (e >= 1) { const t = p.values ? `F_net = ${fmt(sol.net.mag, unit)}` : 'F_net', lb = placeLabel(tip, d, t, 19); h += tx(lb.x, lb.y, t, { anchor: lb.anchor, size: 19, weight: 700, color: 'v' }); }
                    body += part(id, 'net', h);
                }
            }
        }
        if (p.acceleration) {
            const e = stepE(++n);
            if (e > 0) {
                const a = p.acceleration, ad = dirDeg(a, sA, 'acceleration'), d = [Math.cos(rad(ad)), -Math.sin(rad(ad))];
                // beside the body, on whichever side is clearer of the force arrows
                const off = Math.max(...half) + 70, sides = Array.from({ length: 8 }, (_, i) => [Math.cos((i - 1) * Math.PI / 4), Math.sin((i - 1) * Math.PI / 4)])
                    .map(sd => [sd, Math.min(...tips.flatMap(t => [0.5, 1].map(f => Math.hypot(sd[0] * off - t[0] * f, sd[1] * off - t[1] * f))), 1e9) - (Math.abs(sd[1]) > 0.9 ? 0 : 0)]);
                const side = sides.sort((x, y) => y[1] - x[1])[0][0], o = [C[0] + side[0] * off, C[1] + side[1] * off];
                const b0 = [o[0] - d[0] * 30, o[1] - d[1] * 30], b1 = [o[0] + d[0] * 30 * (2 * e - 1), o[1] + d[1] * 30 * (2 * e - 1)];
                body += part(id, 'acceleration', arr(id, b0[0], b0[1], b1[0], b1[1], 'a', 2.2) + (e >= 1 ? tx(o[0] + side[0] * 14 + 6, o[1] + side[1] * 14 + 6, a.value ? `${a.label || 'a'} = ${a.value}` : (a.label || 'a'), { size: 18, color: 'a' }) : ''));
            }
        }
        if (vNow != null) {
            const vd = vNow >= 0 ? u : [-u[0], -u[1]], L = Math.min(90, 14 + Math.abs(vNow) * 12), o = [C[0] + nrm[0] * (half[1] + 30), C[1] + nrm[1] * (half[1] + 30)];
            if (Math.abs(vNow) > 1e-3) body += arr(id, o[0], o[1], o[0] + vd[0] * L, o[1] + vd[1] * L, 'green', 2) + tx(o[0] + vd[0] * L + 6, o[1] + vd[1] * L - 4, `v = ${fmt(Math.abs(vNow), 'm/s')}`, { size: 16, color: 'green' });
        }
        // the step being drawn, under the drawing
        if (play && times.steps && T > 0 && T < times.buildEnd + 0.01) {
            const k = clamp(Math.floor(T / FBD_STEP) + 1, 1, times.steps), nf = (p.forces || []).length;
            let cap = '';
            if (k <= nf) { const f = p.forces[k - 1], sf = sol.forces[k - 1]; cap = f.note || `${sf.label}${(p.values || f.value) && sf.mag != null && !f.unknown ? ` = ${fmt(sf.mag, unit)}` : ''}: ${DIR_WORDS[f.dir] || `at ${fmt(sf.angle_deg)}° from +x`}`; }
            else {
                const rest = [(p.components || []).length ? 'Resolve into parts along and across the surface' : null, p.net && hints ? (sol.equilibrium ? 'The forces cancel: net force = 0' : 'Add them: the net force') : null, p.acceleration ? 'The acceleration is along the net force' : null].filter(Boolean);
                cap = rest[k - nf - 1] || '';
            }
            if (cap) body += tx(W / 2, H + (p.net && hints && sol.equilibrium ? 24 : 0) + 12, `${k}. ${cap}`, { anchor: 'middle', size: 18, color: 'v' });
        }
        return figure(id, W, H + (play && times.steps ? 22 : 0) + (p.net && hints && sol.equilibrium ? 24 : 0), body, label,
            key([['body', 'the body'], ...sol.forces.map(f => [`force-${slugify(f.name)}`, f.label]), ['components', 'components'], ['net', 'net force']]));
    }
    const slugify = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'f';
    // angle_mark: the angle between a force and the surface line (whichever way along it is nearer), with its label
    function fbdAngleMark(f, sf, C, sA, half, placeLabel) {
        const a = sf.angle_deg, near = [sA, sA + 180].map(r => ((a - r) % 360 + 540) % 360 - 180).sort((x, y) => Math.abs(x) - Math.abs(y))[0];
        if (Math.abs(near) < 2 || Math.abs(near) > 178) return '';
        const ref = a - near, r = Math.max(...half) + 18, a0 = Math.min(ref, ref + near), a1 = Math.max(ref, ref + near), mid = (ref + ref + near) / 2 * Math.PI / 180;
        const end = [C[0] + Math.cos(ref * Math.PI / 180) * (r + 10), C[1] - Math.sin(ref * Math.PI / 180) * (r + 10)];
        const lb = placeLabel([C[0] + Math.cos(mid) * (r + 4), C[1] - Math.sin(mid) * (r + 4)], [Math.cos(mid), -Math.sin(mid)], f.angle_mark, 17);
        return ln(C[0], C[1], end[0], end[1], 'pencil', 1, '3 4') + arc(C[0], C[1], r, a0, a1, f.color || 'ink', 1.4)
            + tx(lb.x, lb.y, f.angle_mark, { anchor: lb.anchor, size: 17, color: f.color });
    }
    // points every few px along each arrow fbdRender will draw (forces, their parts, the net force), for avoid_arrows
    function fbdArrowPoints(p, sol, C, len, sA, minL, big, half, bodyKind, hints) {
        const rad = d => d * Math.PI / 180, out = [], seg = (x0, y0, x1, y1) => { const n = Math.max(2, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 6)); for (let k = 2; k <= n; k++) out.push([x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n]); };
        sol.forces.forEach(f => seg(C[0], C[1], C[0] + Math.cos(rad(f.angle_deg)) * len(f), C[1] - Math.sin(rad(f.angle_deg)) * len(f)));
        (p.components || []).forEach(c => {
            const sf = sol.forces.find(f => f.name === c.of || f.label === c.of);
            if (!sf || c.chain) return;
            const ax = c.axis == null || c.axis === 'surface' ? sA : +c.axis, L = len(sf), d = rad(sf.angle_deg - ax), pa = L * Math.cos(d), pp = L * Math.sin(d);
            seg(C[0], C[1], C[0] + Math.cos(rad(ax)) * pa, C[1] - Math.sin(rad(ax)) * pa);
            seg(C[0], C[1], C[0] - Math.sin(rad(ax)) * pp, C[1] - Math.cos(rad(ax)) * pp);
        });
        if (p.net && hints && !sol.equilibrium) {
            const L = Math.max(minL, 110 * sol.net.mag / big), d = [Math.cos(rad(sol.net.angle_deg)), -Math.sin(rad(sol.net.angle_deg))];
            const along = sol.forces.some(f => Math.abs(((f.angle_deg - sol.net.angle_deg + 540) % 360) - 180) < 8), sep = bodyKind === 'dot' ? 14 : Math.max(...half) + 16, off = along ? [d[1] * sep, -d[0] * sep] : [0, 0];
            seg(C[0] + off[0], C[1] + off[1], C[0] + off[0] + d[0] * L, C[1] + off[1] + d[1] * L);
        }
        return out;
    }
    // the body itself, centred at c and turned to the surface
    function fbdBody(kind, c, half, sA, lab) {
        const rot = ` transform="rotate(${num(-sA, 2)} ${num(c[0], 1)} ${num(c[1], 1)})"`, [hw, hh] = half;
        let g = '';
        if (kind === 'dot') {
            // the point's name goes in the corner farthest from every force
            const dirs = (fbdBody.angles || []), pick = [45, 135, 225, 315].map(a => [a, Math.min(360, ...dirs.map(d => Math.abs(((a - d + 540) % 360) - 180)))]).sort((x, y) => y[1] - x[1])[0][0];
            const o = [Math.cos(pick * Math.PI / 180) * 14, -Math.sin(pick * Math.PI / 180) * 14 + 6];
            return `<circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="4" style="fill:var(--ink)"/>` + (lab ? tx(c[0] + o[0], c[1] + o[1], lab, { anchor: o[0] < 0 ? 'end' : 'start', size: 18 }) : '');
        }
        if (kind === 'ball') return ball(c[0], c[1], hw) + (lab ? tx(c[0], c[1] + 6, lab, { anchor: 'middle', size: 18 }) : '');
        if (kind === 'car') {
            const yb = c[1] - 4, bh = hh - 6, wy = c[1] + hh - 8;
            g = `<path d="M${num(c[0] - hw + 16, 1)},${num(yb, 1)} L${num(c[0] - hw + 30, 1)},${num(c[1] - hh, 1)} L${num(c[0] + hw - 26, 1)},${num(c[1] - hh, 1)} L${num(c[0] + hw - 10, 1)},${num(yb, 1)} Z" style="fill:var(--fig-v);stroke:var(--ink)" stroke-width="1.8"/>`
                + `<rect x="${num(c[0] - hw, 1)}" y="${num(yb, 1)}" width="${2 * hw}" height="${bh}" rx="7" style="fill:var(--fig-v);stroke:var(--ink)" stroke-width="1.8"/>`
                + `<circle cx="${num(c[0] - hw + 16, 1)}" cy="${num(wy, 1)}" r="8" style="fill:var(--ink)"/><circle cx="${num(c[0] + hw - 16, 1)}" cy="${num(wy, 1)}" r="8" style="fill:var(--ink)"/>`;
        } else if (kind === 'trolley') {
            g = box(c[0] - hw, c[1] - hh, 2 * hw, 2 * hh - 8, 'var(--fig-box, #9CCBEA)') + `<circle cx="${num(c[0] - hw + 10, 1)}" cy="${num(c[1] + hh - 4, 1)}" r="5" style="fill:var(--paper);stroke:var(--ink)" stroke-width="1.6"/><circle cx="${num(c[0] + hw - 10, 1)}" cy="${num(c[1] + hh - 4, 1)}" r="5" style="fill:var(--paper);stroke:var(--ink)" stroke-width="1.6"/>`;
        } else {
            g = box(c[0] - hw, c[1] - hh, 2 * hw, 2 * hh);
            if (kind === 'block_cylinder') g += `<rect x="${num(c[0] - 15, 1)}" y="${num(c[1] - hh - 46, 1)}" width="30" height="46" style="fill:var(--fig-cliff, rgba(150,150,160,.45));stroke:var(--ink)" stroke-width="1.8"/>`;
        }
        // the name sits in the top corner, clear of arrows drawn from the centre
        return `<g${rot}>${g}</g>` + (lab ? tx(c[0] - hw + 5, c[1] - hh + 16, lab, { size: 15, weight: 700 }) : '');
    }

    // another figure placed inside this one (its own viewBox kept), w px wide at (x, y)
    function embed(svgText, x, y, w) {
        const m = /viewBox="0 0 ([\d.]+) ([\d.]+)"/.exec(svgText), vw = m ? +m[1] : 560, vh = m ? +m[2] : 320;
        return { svg: svgText.replace(/^<svg /, `<svg x="${num(x, 1)}" y="${num(y, 1)}" width="${num(w, 1)}" height="${num(w * vh / vw, 1)}" `), h: w * vh / vw };
    }
    const playE = (T, t0, t1) => (T == null ? 1 : easeIO(clamp((T - t0) / (t1 - t0), 0, 1)));

    /* Fig 4.1  Galileo: a ball on one inclined plane (down speeds up, up slows down, level keeps going) and on a double incline */
    function galileoMotion(p) {
        const g = p.g || G, h = p.h || 1, a1 = (p.angle1 || 30) * Math.PI / 180, a2 = (p.angle2 != null ? p.angle2 : 30) * Math.PI / 180;
        const s1 = h / Math.sin(a1), acc1 = g * Math.sin(a1), t1 = Math.sqrt(2 * s1 / acc1), v = Math.sqrt(2 * g * h);
        const flat = a2 < 1e-6, acc2 = flat ? 0 : g * Math.sin(a2), t2 = flat ? Infinity : v / acc2, s2 = flat ? Infinity : h / Math.sin(a2);
        return { g, h, a1, a2, s1, acc1, t1, v, flat, acc2, t2, s2 };
    }
    reg('galileo_planes', {
        title: 'Galileo’s inclined planes: a ball rolling down, up, along the level, and on a double incline',
        use_when: 'The law of inertia (first law): down a slope a ball speeds up, up a slope it slows down, on a level frictionless plane its speed stays the same; on a double incline it rises to the same height, and travels for ever if the second plane is level.',
        params: {
            mode: { type: 'string', enum: ['single', 'double'], desc: 'single: one plane (kind); double: down one plane and up another (Fig 4.1 b)' },
            kind: { type: 'string', enum: ['down', 'up', 'level'], desc: 'single: which way the ball moves' },
            angle1: { type: 'number', min: 5, max: 70, desc: 'slope of the first plane, degrees (default 30)' },
            angle2: { type: 'number', min: 0, max: 70, desc: 'double: slope of the second plane, degrees; 0 = level (default 30)' },
            h: { type: 'number', min: 0.1, desc: 'starting height, m (default 1)' }, g: { type: 'number', min: 0.1 },
            at: { type: 'number', min: 0, desc: 'time when played (set by Play), slowed down so the run takes about 4 s' }
        },
        parts: 'plane, ball, path, same-height',
        example: { mode: 'double', angle1: 30, angle2: 15 },
        controls: p => (p.mode === 'double' ? [{ param: 'angle2', label: 'second slope', min: 0, max: 60, step: 5, unit: '°' }] : []),
        animate: { param: 'at', end: () => 4.4, label: 't' },
        readout(p) {
            if (p.mode !== 'double') return [];
            const s = galileoMotion(p);
            return [['speed at the bottom √(2gh)', fmt(s.v, 'm/s')], ['distance up the second plane', s.flat ? 'never stops (no friction)' : fmt(s.s2, 'm'), 'good'], ['height reached', s.flat ? '—' : `${fmt(s.h, 'm')} (the same)`]];
        },
        compute(p) { const s = galileoMotion(p); return { speed_at_bottom: r4(s.v), distance_up_second_plane: s.flat ? null : r4(s.s2), height_reached: s.flat ? null : s.h, time_down: r4(s.t1), time_up: s.flat ? null : r4(s.t2) }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 560, T = p.at;
            if (p.mode !== 'double') {
                // one A-frame plane (or the level floor), the ball and its arrow
                const kind = p.kind || 'down', H = 230, gy = 190, a = (p.angle1 || 30) * Math.PI / 180;
                let body = ground(40, W - 40, gy);
                const f = playE(T, 0.2, 3.8);
                if (kind === 'level') {
                    const x = 120 + 300 * (T == null ? 0 : f);
                    body += part(id, 'plane', `<rect x="90" y="${gy - 12}" width="380" height="12" style="fill:var(--fig-cliff, rgba(150,150,160,.35));stroke:var(--ink)" stroke-width="1.6"/>`);
                    body += part(id, 'path', arr(id, 150, gy - 24, 420, gy - 24, 'ink', 2) + `<circle cx="430" cy="${gy - 24}" r="12" style="fill:none;stroke:var(--fig-v)" stroke-dasharray="4 3" stroke-width="1.6"/>`);
                    body += part(id, 'ball', ball(x, gy - 24, 12)) + tx(W / 2, 36, 'level: the speed stays the same', { anchor: 'middle', size: 19 });
                    return figure(id, W, H, body, label, key([['plane', 'level plane'], ['ball', 'ball'], ['path', 'its motion']]));
                }
                const L = 260, top = [140 + L * Math.cos(a) * 0, gy - L * Math.sin(a)], foot = [140 + L * Math.cos(a), gy];
                body += part(id, 'plane', `<path d="M${num(top[0], 1)},${num(top[1], 1)} L${num(foot[0], 1)},${num(foot[1], 1)} L${num(top[0], 1)},${num(gy, 1)} Z" style="fill:var(--fig-cliff, rgba(150,150,160,.35));stroke:var(--ink)" stroke-width="1.8"/>`);
                const along = q => [top[0] + (foot[0] - top[0]) * q, top[1] + (foot[1] - top[1]) * q], nrm = [-Math.sin(a), -Math.cos(a)], off = q => { const b = along(q); return [b[0] + nrm[0] * 13, b[1] + nrm[1] * 13]; };
                // down: speeds up (distance ∝ t²); up: slows down to rest at the top
                const q = kind === 'down' ? 0.08 + 0.84 * (T == null ? 0 : f * f) : 0.92 - 0.84 * (T == null ? 0 : 1 - (1 - f) * (1 - f));
                const s0 = kind === 'down' ? [0.2, 0.75] : [0.8, 0.25], A = off(s0[0]), B = off(s0[1]), end = off(kind === 'down' ? 0.92 : 0.08);
                body += part(id, 'path', arr(id, A[0] + nrm[0] * 12, A[1] + nrm[1] * 12, B[0] + nrm[0] * 12, B[1] + nrm[1] * 12, 'ink', 2) + `<circle cx="${num(end[0], 1)}" cy="${num(end[1], 1)}" r="12" style="fill:none;stroke:var(--fig-v)" stroke-dasharray="4 3" stroke-width="1.6"/>`);
                const bq = off(q);
                body += part(id, 'ball', ball(bq[0], bq[1], 12)) + tx(W / 2 + 60, 40, kind === 'down' ? 'moving down: it speeds up' : 'moving up: it slows down', { anchor: 'middle', size: 19 });
                return figure(id, W, H, body, label, key([['plane', 'inclined plane'], ['ball', 'ball'], ['path', 'its motion']]));
            }
            // double incline: down at angle1, up at angle2 (level: on for ever); no friction
            const s = galileoMotion(p), gy = 230, H = 270;
            const ext2 = s.flat ? Infinity : s.h / Math.tan(s.a2), ext1 = s.h / Math.tan(s.a1);
            const k = Math.min(150, 200 / ext1, s.flat ? 1e9 : 320 / ext2), bx = 60 + ext1 * k, hpx = s.h * k;
            const X = x => bx + x * k, Y = y => gy - y * k;
            const left = [[X(-ext1), Y(s.h)], [X(0), Y(0)]], right = s.flat ? [[X(0), Y(0)], [W - 20, Y(0)]] : [[X(0), Y(0)], [X(ext2 * 1.08), Y(s.h * 1.08)]];
            let body = `<line x1="20" y1="${gy + 8}" x2="${W - 20}" y2="${gy + 8}" style="stroke:var(--ink)" stroke-width="1.4"/>`;
            for (let x = 26; x < W - 20; x += 14) body += ln(x, gy + 8, x - 8, gy + 16, 'ink', 1);
            body += part(id, 'plane', poly([...left, ...right.slice(1)], 'ink', 3) + (s.flat ? ln(W - 140, Y(0), W - 20, Y(0), 'ink', 3) + tx(W - 30, Y(0) - 14, '→ on for ever', { anchor: 'end', size: 17 }) : ''));
            body += part(id, 'same-height', ln(X(-ext1) - 10, Y(s.h), s.flat ? W - 20 : X(ext2) + 30, Y(s.h), 'pencil', 1.2, '6 5') + tx(X(-ext1) - 6, Y(s.h) - 8, 'starting height', { size: 15, color: 'pencil' }));
            // the ball: Play runs the physics slowed so it all takes about 4 s
            const total = s.flat ? s.t1 + (W - 60 - X(0)) / k / s.v : s.t1 + s.t2, f = total / 4, t = T == null ? null : Math.min(Math.max(0, T - 0.2) * f, total);
            const pos = tt => {
                if (tt <= s.t1) { const d = s.s1 - s.acc1 * tt * tt / 2; return [X(-d * Math.cos(s.a1)), Y(d * Math.sin(s.a1))]; }
                const t2 = tt - s.t1, d = s.v * t2 - s.acc2 * t2 * t2 / 2;
                return [X(d * Math.cos(s.a2)), Y(d * Math.sin(s.a2))];
            };
            const r = 11, lift = q => { const n = q[0] < X(0) ? [-Math.sin(s.a1), -Math.cos(s.a1)] : [Math.sin(s.a2), -Math.cos(s.a2)]; return [q[0] + n[0] * r, q[1] + n[1] * r]; };
            const n1 = [-Math.sin(s.a1), -Math.cos(s.a1)].map(v => v * -1);
            void n1; void hpx;
            let gh = '';
            if (t != null) for (let tt = 0; tt < t - 1e-9; tt += total / 12) { const q = lift(pos(tt)); gh += `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="${r}" style="fill:var(--fig-v);opacity:.2"/>`; }
            else body += part(id, 'path', (s.flat ? '' : `<circle cx="${num(lift(pos(total))[0], 1)}" cy="${num(lift(pos(total))[1], 1)}" r="${r}" style="fill:none;stroke:var(--fig-v)" stroke-dasharray="4 3" stroke-width="1.6"/>`)
                + arrowOn([lift(pos(0)), lift(pos(s.t1 * 0.7))], 0.9, 'v'));
            const q = lift(pos(t == null ? 0 : t));
            body += part(id, 'ball', gh + ball(q[0], q[1], r));
            return figure(id, W, H, body, label, key([['plane', 'the two planes'], ['ball', 'ball'], ['same-height', 'the height it started from']]));
        }
    });

    /* Fig 4.3  catching a ball: the same change of momentum over a longer time needs a smaller force */
    reg('impulse_catch', {
        title: 'Catching a ball: hands held still versus drawn back (impulse = F Δt)',
        use_when: 'Force depends on how fast momentum changes: a fielder draws the hands back to stop the ball over a longer time, so the force is smaller; impulse F Δt = Δp = mu is the same; F–t areas equal.',
        params: {
            m: { type: 'number', required: true, min: 0.001, desc: 'mass of the ball, kg' }, u: { type: 'number', required: true, min: 0.1, desc: 'speed of the ball, m/s' },
            t1: { type: 'number', required: true, min: 0.001, desc: 'stopping time with the hands held still, s' },
            t2: { type: 'number', required: true, min: 0.001, desc: 'stopping time with the hands drawn back, s' },
            hints: { type: 'boolean', desc: 'false: no forces written (for questions)' },
            at: { type: 'number', min: 0, desc: 'time when played: the ball comes in, then each catch in slow motion' }
        },
        parts: 'still, drawn-back, graph',
        example: { m: 0.15, u: 20, t1: 0.01, t2: 0.1 },
        controls: [{ param: 't2', label: 'Δt (drawn back)', min: 0.02, max: 0.3, step: 0.01, unit: 's' }],
        animate: { param: 'at', end: () => 4, label: 't' },
        readout(p) { const dp = p.m * p.u; return [['change of momentum mu', fmt(dp, 'kg m/s')], ['force, hands still: mu/Δt₁', fmt(dp / p.t1, 'N')], ['force, hands drawn back: mu/Δt₂', fmt(dp / p.t2, 'N'), 'good']]; },
        compute(p) { const dp = p.m * p.u; return { impulse: r4(dp), force_still: r4(dp / p.t1), force_drawn_back: r4(dp / p.t2), ratio: r4(p.t2 / p.t1) }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 560, H = 330, T = p.at, hints = p.hints !== false, dp = p.m * p.u;
            // each catch: ball arrives (0–1 s), then stops over its own time, played so the longer one takes 2 s
            const k = 2 / Math.max(p.t1, p.t2), lanes = [{ y: 90, dt: p.t1, name: 'hands held still', back: 0 }, { y: 210, dt: p.t2, name: 'hands drawn back', back: 45 }];
            let body = '';
            lanes.forEach((ln0, i) => {
                const tIn = T == null ? 1 : clamp(T / 1, 0, 1), tStop = T == null ? 1 : clamp((T - 1.2) / (ln0.dt * k), 0, 1);
                const handX = 250 + ln0.back * (1 - (1 - tStop) * (1 - tStop)) * (T == null ? 0 : 1), bxs = T == null ? 242 : (tIn < 1 ? 40 + 202 * tIn : handX - 8);
                const hand = `<path d="M${num(handX, 1)},${ln0.y - 26} q20,26 0,52" style="fill:none;stroke:var(--ink)" stroke-width="3" stroke-linecap="round"/><path d="M${num(handX + 4, 1)},${ln0.y - 18} l26,-6 M${num(handX + 4, 1)},${ln0.y + 18} l26,6" style="stroke:var(--ink)" stroke-width="2.4" stroke-linecap="round"/>`;
                body += part(id, i ? 'drawn-back' : 'still', hand + ball(bxs, ln0.y, 11, 'var(--red, #d33)') + (T == null || tIn < 1 ? arr(id, bxs - 60, ln0.y, bxs - 18, ln0.y, 'v', 2) + tx(bxs - 40, ln0.y - 14, 'u', { anchor: 'middle', size: 18, color: 'v' }) : '')
                    + (ln0.back && T == null ? arr(id, 250, ln0.y + 40, 300, ln0.y + 40, 'ink', 1.6) + tx(275, ln0.y + 58, 'hands move back', { anchor: 'middle', size: 15 }) : '')
                    + tx(20, ln0.y - 40, `${ln0.name}: stops in Δt${i ? '₂' : '₁'} = ${fmt(ln0.dt, 's')}`, { size: 17 }));
            });
            // F–t graph: two rectangles of equal area mu
            const gx = 360, gw = 130, gyb = 290, gh = 230, Fmax = dp / Math.min(p.t1, p.t2), tmax = Math.max(p.t1, p.t2) * 1.15;
            const X = t => gx + t / tmax * gw, Y = F => gyb - F / Fmax * gh * 0.92;
            let gr = arr(id, gx, gyb, gx + gw + 12, gyb, 'ink', 1.6) + arr(id, gx, gyb, gx, gyb - gh - 6, 'ink', 1.6) + tx(gx + gw + 10, gyb + 20, 't', { anchor: 'end', size: 18 }) + tx(gx - 6, gyb - gh, 'F', { anchor: 'end', size: 18 });
            [[p.t1, 'a', '₁'], [p.t2, 'v', '₂']].forEach(([dt, c, sub]) => { gr += `<rect x="${gx}" y="${num(Y(dp / dt), 1)}" width="${num(X(dt) - gx, 1)}" height="${num(gyb - Y(dp / dt), 1)}" style="fill:${cvar(c)};fill-opacity:.25;stroke:${cvar(c)}" stroke-width="1.6"/>`
                + tx(dt === Math.max(p.t1, p.t2) ? X(dt) - 4 : X(dt) + 4, Y(dp / dt) - 6, hints ? `F${sub} = ${fmt(dp / dt, 'N')}` : `F${sub}`, { size: 15, color: c, anchor: dt === Math.max(p.t1, p.t2) ? 'end' : 'start' }); });
            body += part(id, 'graph', gr + tx(gx + gw / 2, gyb + 34, 'equal areas: F Δt = mu', { anchor: 'middle', size: 15, color: 'pencil' }));
            return figure(id, W, H + 20, body, label, key([['still', 'hands held still'], ['drawn-back', 'hands drawn back'], ['graph', 'force against time']]));
        }
    });

    /* Fig 4.5  a stone dropped from an accelerating train: after release only gravity acts */
    function trainDrop(p) {
        const g = p.g || G, h = p.h || 2.5, a = p.a != null ? p.a : 2, v0 = p.v0 != null ? p.v0 : 10, tf = Math.sqrt(2 * h / g);
        return { g, h, a, v0, tf, stone_x: v0 * tf, train_x: v0 * tf + a * tf * tf / 2, behind: a * tf * tf / 2 };
    }
    reg('train_drop', {
        title: 'A stone dropped from an accelerating train: no horizontal force once it is let go',
        use_when: 'The second law is local in time: acceleration depends on the force now, not on the motion before. Once released, the stone has only g (no horizontal acceleration); seen from the train it falls back behind the window.',
        params: {
            a: { type: 'number', min: 0, desc: 'acceleration of the train, m/s² (default 2)' }, v0: { type: 'number', min: 0, desc: 'speed of the train at release, m/s (default 10)' },
            h: { type: 'number', min: 0.2, desc: 'height of release above the ground, m (default 2.5)' }, g: { type: 'number', min: 0.1 },
            frame: { type: 'string', enum: ['train', 'ground', 'both'], desc: 'the path as seen from the train (the book’s figure, default), from the ground, or both one above the other on one clock (how the book’s path comes about)' },
            at: { type: 'number', min: 0, desc: 'time when played (slowed down: the fall takes 3 s)' }
        },
        parts: 'train, stone, path',
        example: { a: 2, v0: 10, h: 2.5 },
        controls: [{ param: 'a', label: 'a of train', min: 0, max: 5, step: 0.5, unit: 'm/s²' }],
        animate: { param: 'at', end: () => 3.4, label: 't' },
        readout(p) { const s = trainDrop(p); return [['time to fall √(2h/g)', fmt(s.tf, 's')], ['horizontal acceleration of the stone', '0', 'note'], ['stone lands behind the release point (seen from the train): ½ a t²', fmt(s.behind, 'm'), 'good']]; },
        compute(p) { const s = trainDrop(p); return { fall_time: r4(s.tf), stone_horizontal_distance: r4(s.stone_x), train_distance: r4(s.train_x), lands_behind_by: r4(s.behind) }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            if (p.frame === 'both') {
                // the ground view (where the gap opens up) above the train view (the book's path), on one clock
                const g = embed(this.render(Object.assign({}, p, { frame: 'ground' }), `${id}-g`, 'seen from the ground'), 0, 0, 560);
                const tr = embed(this.render(Object.assign({}, p, { frame: 'train' }), `${id}-t`, 'seen from the train'), 0, g.h + 10, 560);
                return figure(id, 560, g.h + tr.h + 10, part(id, 'ground-view', g.svg) + `<line x1="20" y1="${num(g.h + 5, 1)}" x2="540" y2="${num(g.h + 5, 1)}" style="stroke:var(--pencil)" stroke-width="1" stroke-dasharray="4 4"/>` + part(id, 'train-view', tr.svg),
                    label, key([['ground-view', 'seen from the ground: the stone keeps v₀, the train pulls ahead'], ['train-view', 'seen from the train: the stone falls back by ½at²']]));
            }
            const s = trainDrop(p), W = 560, H = 350, gy = 300, T = p.at, ground0 = p.frame === 'ground';
            const t = T == null ? s.tf : clamp(T / 3, 0, 1) * s.tf;
            // metres to px: the release height fills 150 px; horizontal uses the same scale, squeezed if it would not fit
            const k = Math.min(150 / s.h, ground0 ? 380 / Math.max(s.train_x, 1e-6) : 1e9), kx = ground0 ? k : Math.min(k, 150 / Math.max(s.behind, 1e-6));
            const doorX0 = ground0 ? 90 : 260, trainShift = ground0 ? (s.v0 * t + s.a * t * t / 2) * kx : 0;
            const doorX = doorX0 + trainShift, relY = y => gy - 18 - y * k;
            let body = `<line x1="10" y1="${gy}" x2="${W - 10}" y2="${gy}" style="stroke:var(--ink)" stroke-width="2"/>`;
            // the carriage, its door at the back (left) end; the stone is let go just outside it
            const cx = doorX - 34;
            body += part(id, 'train', `<rect x="${num(cx, 1)}" y="${gy - 200}" width="250" height="168" rx="4" style="fill:var(--paper);stroke:var(--ink)" stroke-width="2"/>`
                + `<rect x="${num(doorX - 14, 1)}" y="${gy - 180}" width="44" height="120" style="fill:none;stroke:var(--ink)" stroke-width="1.8"/>`
                + [cx + 40, cx + 200].map(x => `<circle cx="${num(x, 1)}" cy="${gy - 20}" r="18" style="fill:var(--paper);stroke:var(--ink)" stroke-width="2.2"/><circle cx="${num(x, 1)}" cy="${gy - 20}" r="4" style="fill:var(--ink)"/>`).join('')
                + arr(id, cx + 95, gy - 212, cx + 155, gy - 212, 'a', 2.4) + tx(cx + 165, gy - 207, 'a (train)', { size: 16, color: 'a' }));
            // the stone: from the train it falls back by ½ a t²; from the ground it keeps the speed it had
            const sx = tt => ground0 ? doorX0 - 46 + s.v0 * tt * kx : doorX - 46 - s.a * tt * tt / 2 * kx, sy = tt => relY(s.h - s.g * tt * tt / 2);
            let path = '';
            const n = 6;
            for (let i = 0; i <= n; i++) {
                const tt = s.tf * i / n;
                if (tt > t + 1e-9) break;
                const x = sx(tt), y = sy(tt);
                path += `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="5" style="fill:var(--fig-v);opacity:${i === n || tt + s.tf / n > t ? 1 : 0.45}"/>` + (i < n && i % 2 ? arr(id, x, y + 6, x, y + 34, 'ink', 1.4) + tx(x - 6, y + 30, 'a', { anchor: 'end', size: 15 }) : '');
                if (ground0 && i > 0) {
                    // where the door was at that moment: the gap to it is ½ a t², the distance the stone falls behind
                    const dx = doorX0 - 46 + (s.v0 * tt + s.a * tt * tt / 2) * kx;
                    path += ln(x + 6, y, dx, y, 'a', 1.2, '3 3') + ln(dx, y - 7, dx, y + 7, 'a', 1.6);
                    if ((i === n || tt + s.tf / n > t) && dx - x > 40) path += tx((x + dx) / 2, y - 12, `gap ½at² = ${fmt(s.a * tt * tt / 2, 'm')}`, { anchor: 'middle', size: 15, color: 'a' });
                }
            }
            body += part(id, 'path', path) + tx(20, 30, ground0 ? 'seen from the ground: the stone keeps its speed v₀, the door (red ticks) pulls ahead' : 'seen from the train: it falls back behind the door', { size: 17 });
            body += tx(20, 52, 'after release: a = g, straight down (no horizontal force)', { size: 16, color: 'pencil' });
            return figure(id, W, H, body, label, key([['train', 'accelerating train'], ['path', 'the stone’s positions, with its acceleration']]));
        }
    });

    /* Fig 4.6  balls bouncing off a wall: the impulse is normal to the wall */
    reg('wall_bounce', {
        title: 'A ball rebounding from a rigid wall at the same speed: the impulse (and force) is normal to the wall',
        use_when: 'Impulse = change of momentum; a ball striking a wall head-on or obliquely at the same speed; the y-component of momentum is unchanged, the x-component reverses: impulse 2mu cos θ along the normal.',
        params: {
            angle: { type: 'number', required: true, min: 0, max: 80, desc: 'angle with the normal to the wall, degrees (0 = head-on)' },
            u: { type: 'number', min: 0, desc: 'speed before and after, m/s (for the numbers)' }, m: { type: 'number', min: 0, desc: 'mass, kg (for the numbers)' },
            impulse: { type: 'boolean', desc: 'draw the impulse on the ball (normal to the wall, away from it)' },
            at: { type: 'number', min: 0, desc: 'time when played: the ball comes in and goes out' }
        },
        parts: 'wall, in, out, normal, impulse, axes',
        example: { angle: 30, u: 5, m: 0.2 },
        animate: { param: 'at', end: () => 3, label: 't' },
        readout(p) { const m = p.m || 1, u = p.u || 1, th = p.angle * Math.PI / 180; return [['impulse along x (normal)', `−2mu cos θ = ${fmt(-2 * m * u * Math.cos(th), 'N s')}`, 'good'], ['impulse along y', '0']]; },
        compute(p) { const th = p.angle * Math.PI / 180, m = p.m || 1, u = p.u || 1; return { impulse_x: r4(-2 * m * u * Math.cos(th)), impulse_y: 0, impulse_mag: r4(2 * m * u * Math.cos(th)), direction: 'normal to the wall, away from it (on the ball)' }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 560, H = 300, wx = 420, cy = 150, th = p.angle * Math.PI / 180, L = 200, T = p.at;
            let body = part(id, 'wall', ln(wx, 30, wx, 270, 'ink', 2.6) + Array.from({ length: 17 }, (_, i) => ln(wx, 36 + i * 14, wx + 10, 28 + i * 14, 'ink', 1.2)).join(''));
            body += part(id, 'axes', arr(id, 60, 270, 60, 230, 'ink', 1.4) + arr(id, 60, 270, 100, 270, 'ink', 1.4) + tx(56, 232, 'y', { anchor: 'end', size: 17 }) + tx(100, 288, 'x', { size: 17 }));
            const hit = [wx - 4, cy], din = [Math.cos(th), Math.sin(th)];   // coming in: rightwards and down
            const A = [hit[0] - din[0] * L, hit[1] - din[1] * L], B = [hit[0] - din[0] * L, hit[1] + din[1] * L];
            if (p.angle < 0.5) {
                body += part(id, 'in', arr(id, 120, cy - 8, 300, cy - 8, 'v', 2.2) + tx(210, cy - 18, 'u', { anchor: 'middle', size: 19 }));
                body += part(id, 'out', arr(id, 400, cy + 8, 220, cy + 8, 'v', 2.2) + tx(310, cy + 30, 'u', { anchor: 'middle', size: 19 }));
            } else {
                body += part(id, 'normal', ln(hit[0] - 190, cy, hit[0], cy, 'ink', 1.2, '6 5'));
                body += part(id, 'in', arr(id, A[0], A[1], hit[0] - din[0] * 18, hit[1] - din[1] * 18, 'v', 2.2) + tx((A[0] + hit[0]) / 2 + 6, (A[1] + hit[1]) / 2 - 10, 'u', { size: 19 }));
                body += part(id, 'out', arr(id, hit[0] - din[0] * 18, hit[1] + din[1] * 18, B[0], B[1], 'v', 2.2) + tx((B[0] + hit[0]) / 2 + 6, (B[1] + hit[1]) / 2 + 22, 'u', { size: 19 }));
                const deg = Math.round(p.angle);
                body += arc(hit[0], hit[1], 36, 180, 180 + deg, 'ink', 1.2) + arc(hit[0], hit[1], 36, 180 - deg, 180, 'ink', 1.2)
                    + tx(hit[0] - 42, cy - 22, `${deg}°`, { anchor: 'end', size: 15 }) + tx(hit[0] - 42, cy + 34, `${deg}°`, { anchor: 'end', size: 15 });
            }
            if (p.impulse) body += part(id, 'impulse', arr(id, hit[0] - 14, cy, hit[0] - 90, cy, 'a', 3) + tx(hit[0] - 90, cy - 12, 'impulse', { size: 16, color: 'a' }));
            // the ball: in along the first path, out along the second
            const f = T == null ? null : clamp(T / 2.6, 0, 1);
            if (f == null) body += ball(p.angle < 0.5 ? 110 : A[0], p.angle < 0.5 ? cy : A[1], 9);
            else {
                const ins = p.angle < 0.5 ? [[110, cy], [wx - 12, cy]] : [A, [hit[0] - din[0] * 10, hit[1] - din[1] * 10]], outs = p.angle < 0.5 ? [[wx - 12, cy], [110, cy]] : [[hit[0] - din[0] * 10, hit[1] + din[1] * 10], B];
                const seg = f < 0.5 ? ins : outs, q = (f < 0.5 ? f : f - 0.5) * 2;
                body += ball(seg[0][0] + (seg[1][0] - seg[0][0]) * q, seg[0][1] + (seg[1][1] - seg[0][1]) * q, 9);
            }
            return figure(id, W, H, body, label, key([['wall', 'rigid wall'], ['in', 'velocity before'], ['out', 'velocity after'], ['impulse', 'impulse on the ball']]));
        }
    });

    /* Fig 4.8 (a)  a mass hung by a rope, pulled sideways at the middle: equilibrium of the point P */
    function ropePull(p) {
        const W = p.W != null ? p.W : (p.m || 6) * (p.g || 10), F = p.F, th = Math.atan2(F, W);
        return { W, F, theta_deg: th * 180 / Math.PI, T1: Math.hypot(F, W), T2: W };
    }
    reg('rope_pull', {
        title: 'A weight hung by a rope, pulled sideways at a point P: equilibrium of three forces',
        use_when: 'Equilibrium of concurrent forces: tensions T₁ (upper rope), T₂ (lower rope, = W) and a horizontal pull F at P; T₁ cos θ = W, T₁ sin θ = F, tan θ = F/W.',
        params: {
            W: { type: 'number', min: 0, desc: 'weight hung, N (or give m and g)' }, m: { type: 'number', min: 0, desc: 'mass hung, kg' }, g: { type: 'number', min: 0.1, desc: 'default 10' },
            F: { type: 'number', required: true, min: 0, desc: 'horizontal pull at P, N' },
            L1: { type: 'number', min: 0, desc: 'rope above P, m (label only, default 1)' }, L2: { type: 'number', min: 0, desc: 'rope below P, m (label only, default 1)' },
            values: VALUES, hints: { type: 'boolean', desc: 'false: θ is not worked out on the figure (it is drawn to scale but named θ)' }
        },
        parts: 'ceiling, rope, pull, weight, angle',
        example: { m: 6, g: 10, F: 50 },
        controls: [{ param: 'F', label: 'F', min: 0, max: 150, step: 5, unit: 'N' }],
        readout(p) { const s = ropePull(p); return [['tan θ = F / W', fmt(s.F / s.W)], ['θ', `${fmt(s.theta_deg)}°`, 'good'], ['T₁ = √(F² + W²)', fmt(s.T1, 'N')], ['T₂ = W', fmt(s.T2, 'N')]]; },
        compute(p) { const s = ropePull(p); return { theta_deg: r4(s.theta_deg), T1: r4(s.T1), T2: r4(s.T2) }; },
        validate(p) { const e = checkParams(this.params, p); if (p.W == null && p.m == null) e.push('give W, or m (and g)'); return e; },
        render(p, id, label) {
            const s = ropePull(p), W = 380, H = 380, top = [140, 40], L = 140, th = s.theta_deg * Math.PI / 180, v = p.values !== false;
            const P = [top[0] + L * Math.sin(th), top[1] + L * Math.cos(th)], M = [P[0], P[1] + 110];
            let body = part(id, 'ceiling', ceiling(60, 240, top[1]));
            body += part(id, 'rope', ln(top[0], top[1], P[0], P[1], 'ink', 2.2) + ln(P[0], P[1], M[0], M[1] - 14, 'ink', 2.2) + ball(P[0], P[1], 4, 'var(--ink)')
                + tx(P[0] - 10, P[1] + 6, 'P', { anchor: 'end', size: 18 }) + tx((top[0] + P[0]) / 2 - 12 * Math.cos(th), (top[1] + P[1]) / 2 + 12 * Math.sin(th) + 14, `${fmt(p.L1 || 1)} m`, { anchor: 'end', size: 16 })
                + tx(P[0] - 10, (P[1] + M[1]) / 2, `${fmt(p.L2 || 1)} m`, { anchor: 'end', size: 16 }) + tx((top[0] + P[0]) / 2 + 12, (top[1] + P[1]) / 2 - 6, 'T₁', { size: 17 }) + tx(P[0] + 8, P[1] + 40, 'T₂', { size: 17 }));
            body += part(id, 'angle', ln(top[0], top[1], top[0], top[1] + 90, 'pencil', 1.2, '5 4') + arc(top[0], top[1], 40, -90, -90 + s.theta_deg, 'ink', 1.3)
                + tx(top[0] + 54 * Math.sin(th / 2), top[1] + 54 * Math.cos(th / 2) + 6, p.hints === false ? 'θ' : `θ = ${fmt(s.theta_deg)}°`, { anchor: 'middle', size: 16 }));
            body += part(id, 'pull', arr(id, P[0] + 4, P[1], P[0] + 90, P[1], 'a', 2.4) + tx(P[0] + 96, P[1] + 6, v ? `${fmt(s.F)} N` : 'F', { size: 18, color: 'a' }));
            body += part(id, 'weight', box(M[0] - 16, M[1] - 14, 32, 26) + tx(M[0] - 22, M[1] + 6, 'W', { anchor: 'end', size: 17 }) + arr(id, M[0], M[1] + 12, M[0], M[1] + 60, 'ink', 2) + tx(M[0] + 8, M[1] + 56, v ? `${fmt(s.W)} N` : 'W', { size: 17 }));
            return figure(id, W, H, body, label, key([['rope', 'rope'], ['pull', 'horizontal pull'], ['weight', 'weight'], ['angle', 'angle with the vertical']]));
        }
    });

    /* Fig 4.9  contact forces: tension (crane), spring force, viscous drag, buoyancy */
    reg('contact_forces', {
        title: 'Examples of contact forces: tension in a crane rope, a spring force, viscous drag, buoyancy',
        use_when: 'Contact forces in mechanics: tension T in a rope, spring force kx, viscous drag in a liquid, upthrust (buoyant force) on a body in a fluid — each with the weight mg.',
        params: { kind: { type: 'string', required: true, enum: ['crane', 'spring', 'stir', 'immersed'], desc: 'which example' } },
        parts: 'object, force',
        example: { kind: 'spring' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 300, H = 320;
            let body = '';
            if (p.kind === 'crane') {
                body += part(id, 'object', `<path d="M210,300 L230,60 L250,300 Z M220,180 L240,180 M215,240 L245,240 M225,120 L235,120" style="fill:none;stroke:var(--ink)" stroke-width="1.8"/>`
                    + ln(230, 60, 70, 60, 'ink', 2.4) + ln(250, 300, 290, 300, 'ink', 2) + ln(80, 62, 80, 150, 'ink', 1.6) + box(64, 150, 32, 26, 'var(--fig-v)'));
                body += part(id, 'force', arr(id, 80, 150, 80, 108, 'ink', 2) + tx(72, 114, 'T', { anchor: 'end', size: 18 }) + arr(id, 80, 176, 80, 220, 'ink', 2) + tx(72, 222, 'mg', { anchor: 'end', size: 18 })
                    + arr(id, 150, 60, 190, 60, 'ink', 1.8) + tx(170, 50, 'T', { anchor: 'middle', size: 18 }));
            } else if (p.kind === 'spring') {
                body += ceiling(100, 200, 30) + `<g transform="rotate(90 150 40)">${coil(150, 290, 40, 12, 14)}</g>` + part(id, 'object', `<rect x="128" y="190" width="44" height="50" rx="3" style="fill:var(--fig-cliff, rgba(150,150,160,.5));stroke:var(--ink)" stroke-width="2"/>`);
                body += part(id, 'force', arr(id, 186, 196, 186, 156, 'ink', 2) + tx(194, 170, 'kx', { size: 18 }) + arr(id, 150, 240, 150, 290, 'ink', 2) + tx(158, 290, 'mg', { size: 18 }));
            } else if (p.kind === 'stir') {
                body += part(id, 'object', `<rect x="40" y="150" width="220" height="120" style="fill:var(--fig-v);fill-opacity:.35;stroke:var(--ink)" stroke-width="1.6"/>` + Array.from({ length: 6 }, (_, i) => `<path d="M50,${170 + i * 17} q20,-6 40,0 t40,0 t40,0 t40,0 t40,0" style="fill:none;stroke:var(--ink)" stroke-width="1" opacity=".6"/>`).join('')
                    + ln(110, 250, 200, 40, 'ink', 4));
                body += part(id, 'force', arr(id, 150, 120, 200, 120, 'v', 2) + tx(175, 110, 'rod moves', { anchor: 'middle', size: 15, color: 'v' }) + arr(id, 150, 210, 100, 210, 'a', 2.4) + tx(96, 200, 'viscous drag', { anchor: 'end', size: 15, color: 'a' }));
            } else {
                body += part(id, 'object', `<path d="M70,80 L90,290 L210,290 L230,80" style="fill:none;stroke:var(--ink)" stroke-width="2.2"/><path d="M77,130 L223,130 L210,290 L90,290 Z" style="fill:var(--fig-v);fill-opacity:.3;stroke:none"/>`
                    + `<rect x="130" y="190" width="40" height="34" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:var(--ink)" stroke-width="1.8"/>`);
                body += part(id, 'force', arr(id, 150, 190, 150, 150, 'v', 2.2) + tx(158, 160, 'upthrust', { size: 15, color: 'v' }) + arr(id, 150, 224, 150, 266, 'ink', 2.2) + tx(158, 262, 'mg', { size: 16 }));
            }
            return figure(id, W, H, body, label, key([['object', 'the body'], ['force', 'contact force and weight']]));
        }
    });

    /* Fig 4.12  a block on a table pulled by a hanging block over a pulley (or two blocks over a pulley) */
    function pulleySolve(p) {
        const g = p.g || G, m1 = p.m1, m2 = p.m2, mu = p.mu_k || 0;
        if (p.mode === 'atwood') { const a = (m2 - m1) * g / (m1 + m2); return { a, T: m1 * (g + a), moves: Math.abs(a) > 1e-9 }; }
        const pull = m2 * g, fr = mu * m1 * g;
        if (pull <= fr) return { a: 0, T: pull, friction: pull, moves: false };
        const a = (pull - fr) / (m1 + m2);
        return { a, T: m1 * a + fr, friction: fr, moves: true };
    }
    reg('pulley_blocks', {
        title: 'Blocks joined by a string over a pulley: a trolley on a table pulled by a hanging block (or two hanging blocks)',
        use_when: 'Connected bodies and tension: m₂g − T = m₂a, T − μ_k m₁g = m₁a; the Atwood machine a = (m₂ − m₁)g/(m₁ + m₂). Play moves them.',
        params: {
            m1: { type: 'number', required: true, min: 0.01, desc: 'kg: the body on the table (Atwood: the left block)' }, m2: { type: 'number', required: true, min: 0.01, desc: 'kg: the hanging block (Atwood: the right block)' },
            mu_k: { type: 'number', min: 0, desc: 'coefficient of kinetic friction on the table (default 0)' }, g: { type: 'number', min: 0.1 },
            mode: { type: 'string', enum: ['table', 'atwood'], desc: 'default table' }, values: VALUES,
            hints: { type: 'boolean', desc: 'false: no tension or acceleration worked out (for questions)' },
            at: { type: 'number', min: 0, desc: 'time when played: the blocks move' }
        },
        parts: 'table, trolley, string, pulley, hanging, forces',
        example: { m1: 20, m2: 3, mu_k: 0.04, g: 10 },
        controls: [{ param: 'm2', label: 'm₂', min: 0.5, max: 20, step: 0.5, unit: 'kg' }, { param: 'mu_k', label: 'μ_k', min: 0, max: 0.5, step: 0.01 }],
        animate: { param: 'at', end: p => (pulleySolve(p).moves ? 2.5 : 0), label: 't' },
        readout(p) { const s = pulleySolve(p); return p.hints === false ? [] : [['acceleration a', fmt(s.a, 'm/s²'), 'good'], ['tension T', fmt(s.T, 'N'), 'good']]; },
        compute(p) { const s = pulleySolve(p); return { acceleration: r4(s.a), tension: r4(s.T), moves: s.moves, ...(s.friction != null ? { friction: r4(s.friction) } : {}) }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const s = pulleySolve(p), g = p.g || G, W = 560, T = p.at, v = p.values !== false;
            const d = T == null || !s.moves ? 0 : Math.min(120, 0.5 * Math.abs(s.a) * T * T * 40) * Math.sign(s.a);   // px moved (scaled)
            if (p.mode === 'atwood') {
                const H = 400, pc = [280, 70], r = 34, dd = clamp(d, -90, 90), yL = 200 - dd, yR = 200 + dd;    // a > 0: m₂ (right) goes down
                let body = ceiling(220, 340, 20) + ln(pc[0], 20, pc[0], pc[1], 'ink', 2) + part(id, 'pulley', `<circle cx="${pc[0]}" cy="${pc[1]}" r="${r}" style="fill:none;stroke:var(--ink)" stroke-width="2.4"/>`);
                body += part(id, 'string', ln(pc[0] - r, pc[1], pc[0] - r, yL, 'ink', 1.8) + ln(pc[0] + r, pc[1], pc[0] + r, yR, 'ink', 1.8));
                body += part(id, 'trolley', box(pc[0] - r - 22, yL, 44, 40) + tx(pc[0] - r, yL + 26, v ? `${fmt(p.m1)} kg` : 'm₁', { anchor: 'middle', size: 15 }));
                body += part(id, 'hanging', box(pc[0] + r - 22, yR, 44, 40) + tx(pc[0] + r, yR + 26, v ? `${fmt(p.m2)} kg` : 'm₂', { anchor: 'middle', size: 15 }));
                body += part(id, 'forces', arr(id, pc[0] - r - 40, yL + 4, pc[0] - r - 40, yL - 36, 'ink', 1.8) + tx(pc[0] - r - 46, yL - 26, 'T', { anchor: 'end', size: 17 })
                    + arr(id, pc[0] - r - 40, yL + 40, pc[0] - r - 40, yL + 84, 'ink', 1.8) + tx(pc[0] - r - 46, yL + 82, 'm₁g', { anchor: 'end', size: 17 })
                    + arr(id, pc[0] + r + 40, yR + 4, pc[0] + r + 40, yR - 36, 'ink', 1.8) + tx(pc[0] + r + 46, yR - 26, 'T', { size: 17 })
                    + arr(id, pc[0] + r + 40, yR + 40, pc[0] + r + 40, yR + 84, 'ink', 1.8) + tx(pc[0] + r + 46, yR + 82, 'm₂g', { size: 17 }));
                return figure(id, W, H, body, label, key([['pulley', 'pulley'], ['string', 'string'], ['forces', 'tensions and weights']]));
            }
            const H = 330, ty = 120, edge = 380, pc = [edge + 22, ty - 22], r = 20, bx = 110 + d, hy = 200 + d;
            let body = part(id, 'table', `<line x1="40" y1="${ty}" x2="${edge}" y2="${ty}" style="stroke:var(--ink)" stroke-width="2.4"/>` + Array.from({ length: 24 }, (_, i) => ln(48 + i * 14.4, ty, 40 + i * 14.4, ty + 9, 'ink', 1.1)).join(''));
            body += part(id, 'pulley', `<circle cx="${pc[0]}" cy="${pc[1]}" r="${r}" style="fill:none;stroke:var(--ink)" stroke-width="2.2"/>` + ln(edge, ty, pc[0], pc[1], 'ink', 1.6));
            body += part(id, 'trolley', box(bx, ty - 56, 90, 44) + `<circle cx="${bx + 16}" cy="${ty - 7}" r="6" style="fill:var(--paper);stroke:var(--ink)" stroke-width="1.6"/><circle cx="${bx + 74}" cy="${ty - 7}" r="6" style="fill:var(--paper);stroke:var(--ink)" stroke-width="1.6"/>`
                + tx(bx + 45, ty - 26, 'W', { anchor: 'middle', size: 19, weight: 700 }) + tx(bx + 45, ty - 66, v ? `${fmt(p.m1)} kg` : 'm₁', { anchor: 'middle', size: 17 }));
            body += part(id, 'string', ln(bx + 90, pc[1] - r, pc[0], pc[1] - r, 'ink', 1.6) + ln(pc[0] + r, pc[1], pc[0] + r, hy, 'ink', 1.6));
            body += part(id, 'hanging', box(pc[0] + r - 14, hy, 28, 22) + tx(pc[0] + r - 20, hy + 16, v ? `${fmt(p.m2)} kg` : 'm₂', { anchor: 'end', size: 16 }) + tx(pc[0] + r + 22, hy + 16, 'w', { size: 16 }));
            body += part(id, 'forces', arr(id, bx + 100, ty - 52, bx + 140, ty - 52, 'ink', 1.8) + tx(bx + 140, ty - 60, 'T', { size: 17 })
                + (p.mu_k ? arr(id, bx - 4, ty - 4, bx - 44, ty - 4, 'ink', 1.8) + tx(bx - 46, ty - 10, 'f_k', { anchor: 'end', size: 17 }) : '')
                + arr(id, pc[0] + r, hy - 4, pc[0] + r, hy - 40, 'ink', 1.6) + tx(pc[0] + r + 6, hy - 28, 'T', { size: 17 })
                + arr(id, pc[0] + r, hy + 22, pc[0] + r, hy + 66, 'ink', 1.6) + tx(pc[0] + r + 6, hy + 66, v ? `${fmt(p.m2 * g)} N` : 'm₂g', { size: 16 }));
            return figure(id, 490, H, body, label, key([['trolley', 'trolley on the table'], ['hanging', 'hanging block'], ['string', 'string'], ['forces', 'tension, friction, weight']]));
        }
    });

    /* Fig 4.13  ways of reducing friction: ball bearings, an air cushion */
    reg('friction_reducers', {
        title: 'Reducing friction: ball bearings between moving parts, a cushion of air',
        use_when: 'Rolling friction is much smaller than sliding friction (ball bearings); a thin cushion of air between surfaces (air-cushion puck, hovercraft) reduces friction further.',
        params: { kind: { type: 'string', required: true, enum: ['bearings', 'air_cushion'] }, at: { type: 'number', min: 0, desc: 'time when played: the shaft turns and the balls roll; air flows out' } },
        parts: 'outer, balls, shaft, balloon, disc, air',
        example: { kind: 'bearings' },
        animate: { param: 'at', end: () => 4, label: 't' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 300, H = 300, T = p.at || 0;
            let body = '';
            if (p.kind === 'bearings') {
                const c = [150, 150], R1 = 110, R2 = 58, rb = (R1 - R2) / 2 - 3, rm = (R1 + R2) / 2, turn = T * 60;   // shaft turns; balls roll at half the angle
                body += part(id, 'outer', `<circle cx="${c[0]}" cy="${c[1]}" r="${R1 + 14}" style="fill:var(--fig-cliff, rgba(150,150,160,.35));stroke:var(--ink)" stroke-width="2"/><circle cx="${c[0]}" cy="${c[1]}" r="${R1}" style="fill:var(--paper);stroke:var(--ink)" stroke-width="2"/>`);
                let balls = '';
                for (let i = 0; i < 8; i++) { const a = (i * 45 + turn / 2) * Math.PI / 180, q = [c[0] + rm * Math.cos(a), c[1] + rm * Math.sin(a)]; balls += `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="${num(rb, 1)}" style="fill:var(--fig-v);stroke:var(--ink)" stroke-width="1.6"/>` + ln(q[0], q[1], q[0] + rb * Math.cos(a * 3), q[1] + rb * Math.sin(a * 3), 'ink', 1); }
                body += part(id, 'balls', balls) + part(id, 'shaft', `<circle cx="${c[0]}" cy="${c[1]}" r="${R2}" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:var(--ink)" stroke-width="2"/>` + ln(c[0], c[1], c[0] + R2 * Math.cos(turn * Math.PI / 180), c[1] + R2 * Math.sin(turn * Math.PI / 180), 'ink', 2));
                body += tx(c[0], 292, 'balls roll between the parts', { anchor: 'middle', size: 16 });
            } else {
                const cy = 230;
                body += part(id, 'disc', `<ellipse cx="150" cy="${cy}" rx="110" ry="24" style="fill:var(--fig-cliff, rgba(150,150,160,.3));stroke:var(--ink)" stroke-width="2"/>`);
                body += part(id, 'balloon', `<path d="M150,${cy - 26} L150,${cy - 60}" style="stroke:var(--ink)" stroke-width="6"/><ellipse cx="150" cy="${cy - 130}" rx="60" ry="72" style="fill:var(--fig-v);stroke:var(--ink)" stroke-width="2"/>`
                    + tx(220, cy - 160, 'balloon', { size: 15 }));
                let air = '';
                for (let i = 0; i < 4; i++) { const o = ((T * 40 + i * 20) % 80); air += ln(150 - 40 - o, cy + 30, 150 - 70 - o, cy + 30, 'v', 1.4) + ln(150 + 40 + o, cy + 30, 150 + 70 + o, cy + 30, 'v', 1.4); }
                body += part(id, 'air', air + tx(150, cy + 56, 'cushion of air under the disc', { anchor: 'middle', size: 15, color: 'v' }));
            }
            return figure(id, W, H, body, label, key(p.kind === 'bearings' ? [['outer', 'outer ring'], ['balls', 'ball bearings'], ['shaft', 'shaft']] : [['balloon', 'inflated balloon'], ['disc', 'plastic disc with hole'], ['air', 'air cushion']]));
        }
    });

    /* Fig 4.14  a car on a level road and on a banked road: what provides the centripetal force */
    function bankSolve(p) {
        const g = p.g || G, th = (p.theta || 0) * Math.PI / 180, mu = p.mu_s || 0, R = p.R || 1, t = Math.tan(th);
        const den = 1 - mu * t;
        return { g, th, mu, R, vmax: den > 0 ? Math.sqrt(R * g * (mu + t) / den) : Infinity, vo: Math.sqrt(R * g * t), vlevel: Math.sqrt(mu * R * g) };
    }
    reg('banked_road', {
        title: 'Car turning on a level road (friction provides the centripetal force) and on a banked road (N sin θ + f cos θ)',
        use_when: 'Circular motion of a car: on a level road f = mv²/R ≤ μ_s mg so v_max = √(μ_s R g); on a banked road N cos θ = mg + f sin θ, N sin θ + f cos θ = mv²/R, v_max = √(Rg(μ_s + tan θ)/(1 − μ_s tan θ)), no friction needed at v_o = √(Rg tan θ).',
        params: {
            mode: { type: 'string', required: true, enum: ['level', 'banked'] },
            theta: { type: 'number', min: 0, max: 60, desc: 'banking angle, degrees (banked)' }, mu_s: { type: 'number', min: 0, desc: 'coefficient of static friction' },
            R: { type: 'number', min: 0.1, desc: 'radius of the turn, m (for the numbers)' }, g: { type: 'number', min: 0.1 },
            hints: { type: 'boolean', desc: 'false: no speeds worked out (for questions)' }
        },
        parts: 'road, car, forces, components',
        example: { mode: 'banked', theta: 15, mu_s: 0.2, R: 300 },
        controls: p => (p.mode === 'banked' ? [{ param: 'theta', label: 'θ', min: 0, max: 45, step: 1, unit: '°' }, { param: 'mu_s', label: 'μ_s', min: 0, max: 1, step: 0.05 }] : [{ param: 'mu_s', label: 'μ_s', min: 0, max: 1, step: 0.05 }]),
        readout(p) {
            if (p.hints === false) return [];
            const s = bankSolve(p);
            return p.mode === 'level' ? [['v_max = √(μ_s R g)', fmt(s.vlevel, 'm/s'), 'good']] : [['v_max = √(Rg(μ_s + tan θ)/(1 − μ_s tan θ))', isFinite(s.vmax) ? fmt(s.vmax, 'm/s') : 'no limit', 'good'], ['no friction needed at v_o = √(Rg tan θ)', fmt(s.vo, 'm/s')]];
        },
        compute(p) { const s = bankSolve(p); return p.mode === 'level' ? { v_max: r4(s.vlevel) } : { v_max: isFinite(s.vmax) ? r4(s.vmax) : null, v_optimum: r4(s.vo) }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 760, s = bankSolve(p), th = p.theta || 0;
            let body = '', H;
            if (p.mode === 'level') {
                // top view: the turn, its centre O and radius R, the car with a = v²/R towards O
                H = 330;
                const O = [70, 170];
                body += part(id, 'road', [150, 190].map(r => `<path d="M${O[0] + r * Math.cos(-0.9)},${O[1] + r * Math.sin(-0.9)} A${r},${r} 0 0 1 ${num(O[0] + r * Math.cos(0.9), 1)},${num(O[1] + r * Math.sin(0.9), 1)}" style="fill:none;stroke:var(--ink)" stroke-width="2"/>`).join('')
                    + ball(O[0], O[1], 3.5, 'var(--ink)') + tx(O[0] - 8, O[1] + 6, 'O', { anchor: 'end', size: 18 }) + ln(O[0], O[1], O[0] + 170 * Math.cos(-0.5), O[1] + 170 * Math.sin(-0.5), 'ink', 1.2, '4 4') + tx(O[0] + 70, O[1] - 60, 'R', { size: 18 }));
                body += part(id, 'car', box(O[0] + 162, O[1] - 16, 16, 32, 'var(--fig-v)') + tx(O[0] + 200, O[1] + 6, 'speed = v', { size: 18 }));
                body += part(id, 'forces', arr(id, O[0] + 156, O[1], O[0] + 80, O[1], 'a', 2.2) + tx(O[0] + 110, O[1] + 24, 'a = v²/R', { anchor: 'middle', size: 16, color: 'a' }));
                const fb = embed(fbdRender({ body: 'car', surface: { angle: 0 }, forces: [{ label: 'N', mag: 10, dir: 'up' }, { label: 'mg', mag: 10, dir: 'down' }, { label: 'f', mag: 5, dir: 'left' }] }, `${id}-fbd`, 'forces on the car'), 400, 0, 340);
                H = Math.max(H, fb.h + 30);
                body += fb.svg + tx(570, fb.h + 18, 'front view: friction f towards the centre', { anchor: 'middle', size: 15, color: 'pencil' });
            } else {
                // the car on the banked road with a = v²/R towards the centre (left), and its free-body diagram resolved
                const left = embed(fbdRender({ body: 'car', surface: { angle: th, label: 'θ' }, forces: [{ label: 'N', mag: 10, dir: 'normal' }, { label: 'mg', mag: 8.1, dir: 'down' }, { label: 'f', mag: 6, dir: 'down_slope' }],
                    acceleration: { label: 'a = v²/R', dir: 'left' } }, `${id}-car`, 'car on a banked road'), 0, 0, 420);
                // (forces consistent with the turn: N cos θ = mg + f sin θ, and N sin θ + f cos θ to the left)
                const right = embed(fbdRender({ body: 'dot', forces: [{ label: 'N', mag: 10, angle: 90 + th }, { label: 'mg', mag: 8.1, dir: 'down' }, { label: 'f', mag: 6, angle: 180 + th }],
                    components: [{ of: 'N', axis: 0, labels: ['N sin θ', 'N cos θ'], chain: 'across' }, { of: 'f', axis: 0, labels: ['f cos θ', 'f sin θ'], chain: 'along' }] }, `${id}-fbd`, 'components'), 420, 0, 340);
                H = Math.max(left.h, right.h) + 10;
                body += part(id, 'car', left.svg) + part(id, 'components', right.svg);
            }
            return figure(id, W, H, body, label, key([['road', 'the turn'], ['car', 'car'], ['forces', 'forces'], ['components', 'components of N and f']]));
        }
    });

    /* Beyond the book: pushing harder and harder — static friction matches the push up to μ_s N, then the block slides with μ_k N */
    function frictionAt(p, F) {
        const g = p.g || G, N = p.m * g, fsMax = p.mu_s * N, fk = p.mu_k * N;
        return F <= fsMax ? { f: F, sliding: false, N, fsMax, fk } : { f: fk, sliding: true, N, fsMax, fk, a: (F - fk) / p.m };
    }
    reg('friction_ramp', {
        title: 'Static and kinetic friction as the applied force grows (friction against applied force)',
        use_when: 'Static friction is self-adjusting: it equals the applied force up to (f_s)max = μ_s N; once the block slides, kinetic friction μ_k N (smaller) acts and the block accelerates.',
        params: {
            m: { type: 'number', required: true, min: 0.01, desc: 'mass of the block, kg' }, mu_s: { type: 'number', required: true, min: 0, desc: 'coefficient of static friction' },
            mu_k: { type: 'number', required: true, min: 0, desc: 'coefficient of kinetic friction (≤ μ_s)' }, g: { type: 'number', min: 0.1 },
            F: { type: 'number', min: 0, desc: 'applied force shown on the still figure, N (default 0.7 of the limit)' },
            at: { type: 'number', min: 0, desc: 'time when played: the push grows steadily to 1.5 × the limit over 5 s' }
        },
        parts: 'block, graph',
        example: { m: 2, mu_s: 0.5, mu_k: 0.3 },
        controls: [{ param: 'mu_s', label: 'μ_s', min: 0.1, max: 1, step: 0.05 }, { param: 'mu_k', label: 'μ_k', min: 0.05, max: 1, step: 0.05 }],
        animate: { param: 'at', end: () => 5, label: 't' },
        readout(p) { const s = frictionAt(p, 0); return [['normal reaction N = mg', fmt(s.N, 'N')], ['(f_s)max = μ_s N', fmt(s.fsMax, 'N'), 'good'], ['kinetic friction f_k = μ_k N', fmt(s.fk, 'N')]]; },
        compute(p) { const s = frictionAt(p, 0); return { normal: r4(s.N), static_max: r4(s.fsMax), kinetic: r4(s.fk) }; },
        validate(p) { const e = checkParams(this.params, p); if (p.mu_k > p.mu_s) e.push('mu_k should not be more than mu_s'); return e; },
        render(p, id, label) {
            const s0 = frictionAt(p, 0), Fmax = 1.5 * s0.fsMax, F = p.at != null ? Fmax * clamp(p.at / 5, 0, 1) : (p.F != null ? p.F : 0.7 * s0.fsMax), s = frictionAt(p, F);
            // the block's forces come from free_body (the same drawing as every free-body diagram)
            const fb = embed(fbdRender({ body: 'box', body_label: `${fmt(p.m)} kg`, surface: { angle: 0 }, values: true,
                forces: [{ label: 'F', mag: Math.max(F, 1e-6), dir: 'right' }, { label: s.sliding ? 'f_k' : 'f_s', mag: Math.max(s.f, 1e-6), dir: 'left' }] }, `${id}-fb`, 'block'), 0, 20, 330);
            // the f–F graph: up the 45° line to μ_s N, then down to μ_k N
            const gx = 370, gy = 260, gw = 170, gh = 190, X = v => gx + v / Fmax * gw, Y = v => gy - v / (s0.fsMax * 1.15) * gh;
            let gr = arr(id, gx, gy, gx + gw + 14, gy, 'ink', 1.6) + arr(id, gx, gy, gx, gy - gh - 10, 'ink', 1.6) + tx(gx + gw + 10, gy + 20, 'F', { anchor: 'end', size: 18 }) + tx(gx - 6, gy - gh, 'f', { anchor: 'end', size: 18 });
            gr += poly([[X(0), Y(0)], [X(s0.fsMax), Y(s0.fsMax)]], 'v', 2.4) + poly([[X(s0.fsMax), Y(s0.fk)], [X(Fmax), Y(s0.fk)]], 'a', 2.4) + ln(X(s0.fsMax), Y(s0.fsMax), X(s0.fsMax), Y(s0.fk), 'pencil', 1.2, '4 3')
                + tx(X(s0.fsMax) - 6, Y(s0.fsMax) - 8, '(f_s)max = μ_s N', { anchor: 'end', size: 14, color: 'v' }) + tx(X(Fmax), Y(s0.fk) - 8, 'μ_k N', { anchor: 'end', size: 14, color: 'a' })
                + tx(gx + 30, gy - 14, 'static', { size: 13, color: 'v' }) + `<circle cx="${num(X(F), 1)}" cy="${num(Y(s.f), 1)}" r="5" style="fill:var(--ink)"/>`;
            const body = part(id, 'block', fb.svg) + part(id, 'graph', gr) + tx(20, 300, s.sliding ? `sliding: a = (F − f_k)/m = ${fmt(s.a, 'm/s²')}` : 'at rest: static friction equals the push', { size: 17, color: s.sliding ? 'a' : 'v' });
            return figure(id, 560, 316, body, label, key([['block', 'block, push and friction'], ['graph', 'friction against push']]));
        }
    });

    /* Beyond the book: tilting the plane until the block slips — tan θ_max = μ_s (Example 4.8) */
    reg('incline_tilt', {
        title: 'Tilting a plane until the block just slips: tan θ_max = μ_s',
        use_when: 'Angle of repose: on an incline mg sin θ is balanced by static friction up to μ_s mg cos θ, so the block slips when tan θ > μ_s, whatever its mass.',
        params: {
            mu_s: { type: 'number', required: true, min: 0.01, max: 1.5, desc: 'coefficient of static friction' }, m: { type: 'number', min: 0.01, desc: 'mass, kg (default 4)' }, g: { type: 'number', min: 0.1 },
            theta: { type: 'number', min: 0, max: 80, desc: 'angle shown on the still figure, degrees (default just below the limit)' },
            hints: { type: 'boolean', desc: 'false: θ_max not written (for questions)' },
            at: { type: 'number', min: 0, desc: 'time when played: the plane tilts slowly from 0' }
        },
        parts: 'body, surface, components',
        example: { mu_s: 0.27, m: 4 },
        controls: [{ param: 'mu_s', label: 'μ_s', min: 0.05, max: 1, step: 0.01 }],
        animate: { param: 'at', end: p => Math.atan(p.mu_s) * 180 / Math.PI / 6 + 2.5, label: 't' },
        readout(p) { return p.hints === false ? [] : [['θ_max = tan⁻¹ μ_s', `${fmt(Math.atan(p.mu_s) * 180 / Math.PI)}°`, 'good']]; },
        compute(p) { return { theta_max_deg: r4(Math.atan(p.mu_s) * 180 / Math.PI) }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const g = p.g || G, m = p.m || 4, tmax = Math.atan(p.mu_s) * 180 / Math.PI, T = p.at;
            // played: tilts at 6°/s up to just past θ_max, then slides
            const th = T == null ? (p.theta != null ? p.theta : Math.max(1, tmax - 3)) : Math.max(0.5, Math.min(T * 6, tmax + 1)), slip = T != null && T * 6 > tmax + 1;
            const r = th * Math.PI / 180, mg = m * g, N = mg * Math.cos(r), f = slip ? 0.8 * p.mu_s * N : Math.min(mg * Math.sin(r), p.mu_s * N);
            const fp = { body: 'box', body_label: 'm', surface: { angle: th, label: `${fmt(th)}°` },
                forces: [{ label: 'mg', mag: mg, dir: 'down' }, { label: 'N', mag: N, dir: 'normal' }, { label: slip ? 'f_k' : 'f_s', mag: Math.max(f, 1e-6), dir: 'up_slope' }],
                components: [{ of: 'mg', axis: 'surface', labels: ['mg sin θ', 'mg cos θ'] }], mass: m, move: slip, ...(slip ? { at: T - (tmax + 1) / 6 } : {}) };
            const fb = embed(fbdRender(fp, `${id}-fb`, 'block on the plane'), 0, 0, 560);
            const note = slip ? 'past θ_max: mg sin θ beats the friction, the block slides' : `θ = ${fmt(th)}°: mg sin θ = ${fmt(mg * Math.sin(r), 'N')} ≤ μ_s N = ${fmt(p.mu_s * N, 'N')}`;
            return figure(id, 560, fb.h + 40, fb.svg + tx(20, fb.h + 24, note, { size: 17, color: slip ? 'a' : 'v' }), label, key([['body', 'block'], ['components', 'parts of the weight']]));
        }
    });

    /* Beyond the book: a person on a weighing scale in a lift (Exercise 4.13): the reading is N = m(g + a) */
    reg('lift_scale', {
        title: 'A person on a weighing scale in a lift: apparent weight N = m(g + a)',
        use_when: 'Apparent weight in a lift: the scale reads the normal force N = m(g + a) (a up positive): more when accelerating up, less when accelerating down, the true weight at rest or uniform speed, zero in free fall.',
        params: {
            m: { type: 'number', required: true, min: 1, desc: 'mass of the person, kg' }, a: { type: 'number', required: true, desc: 'acceleration of the lift, m/s² (+ up, − down; −g = free fall)' },
            v: { type: 'number', desc: 'velocity of the lift, m/s (+ up), for Play (default 0)' }, g: { type: 'number', min: 0.1, desc: 'default 10' },
            hints: { type: 'boolean', desc: 'false: no reading on the scale (for questions)' },
            at: { type: 'number', min: 0, desc: 'time when played: the lift moves' }
        },
        parts: 'lift, person, scale, forces',
        example: { m: 70, a: 5, g: 10 },
        controls: [{ param: 'a', label: 'a (up +)', min: -10, max: 10, step: 1, unit: 'm/s²' }],
        animate: { param: 'at', end: () => 3, label: 't' },
        readout(p) { const g = p.g || 10, N = Math.max(0, p.m * (g + p.a)); return p.hints === false ? [] : [['scale reading N = m(g + a)', `${fmt(N, 'N')} (${fmt(N / g)} kg)`, 'good'], ['true weight mg', fmt(p.m * g, 'N')]]; },
        compute(p) { const g = p.g || 10, N = Math.max(0, p.m * (g + p.a)); return { reading_N: r4(N), reading_kg: r4(N / g), weight: r4(p.m * g) }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const g = p.g || 10, N = Math.max(0, p.m * (g + p.a)), T = p.at, W = 560, H = 380;
            // the cabin moves a little (scaled) when played
            const t = T == null ? 0 : T, y = clamp(-((p.v || 0) * t + p.a * t * t / 2) * 6, -60, 60), cy = 110 + y;
            let body = part(id, 'lift', ln(60, 20, 60, 370, 'pencil', 1.4) + ln(260, 20, 260, 370, 'pencil', 1.4) + ln(160, 20, 160, cy, 'ink', 1.6)
                + `<rect x="80" y="${num(cy, 1)}" width="160" height="200" style="fill:none;stroke:var(--ink)" stroke-width="2.4"/>`);
            body += part(id, 'scale', `<rect x="130" y="${num(cy + 182, 1)}" width="60" height="14" style="fill:var(--fig-cliff, rgba(150,150,160,.5));stroke:var(--ink)" stroke-width="1.6"/>`
                + tx(160, cy + 222, p.hints === false ? 'reading ?' : `reads ${fmt(N / g)} kg`, { anchor: 'middle', size: 15 }));
            body += part(id, 'person', person(160, cy + 182, -1, 'stand'));
            if (Math.abs(p.a) > 1e-9) body += arr(id, 280, cy + 100, 280, cy + 100 - Math.sign(p.a) * 50, 'a', 2.4) + tx(290, cy + 80, `a = ${fmt(Math.abs(p.a), 'm/s²')} ${p.a > 0 ? 'up' : 'down'}`, { size: 15, color: 'a' });
            const fb = embed(fbdRender({ body: 'dot', body_label: 'person', forces: [{ label: 'N', mag: Math.max(N, 1e-6), dir: 'up' }, { label: 'mg', mag: p.m * g, dir: 'down' }], values: p.hints !== false }, `${id}-fb`, 'forces on the person'), 330, 40, 220);
            body += part(id, 'forces', fb.svg);
            return figure(id, W, H, body, label, key([['lift', 'lift'], ['scale', 'weighing scale'], ['forces', 'forces on the person']]));
        }
    });

    /* Beyond the book: a gun recoils — the total momentum stays zero (conservation of momentum, third law) */
    reg('recoil', {
        title: 'Recoil of a gun: equal and opposite momenta, total momentum zero',
        use_when: 'Conservation of momentum: before firing the total momentum is zero, after it the bullet and gun have equal and opposite momenta, so the recoil speed V = m v / M.',
        params: {
            M: { type: 'number', required: true, min: 0.01, desc: 'mass of the gun, kg' }, m: { type: 'number', required: true, min: 0.0001, desc: 'mass of the bullet, kg' },
            v: { type: 'number', required: true, min: 0, desc: 'speed of the bullet, m/s' }, hints: { type: 'boolean', desc: 'false: recoil speed not written' },
            at: { type: 'number', min: 0, desc: 'time when played: fired at 0.5 s' }
        },
        parts: 'gun, bullet, momenta',
        example: { M: 4, m: 0.05, v: 300 },
        animate: { param: 'at', end: () => 3, label: 't' },
        readout(p) { const V = p.m * p.v / p.M; return [['momentum of the bullet m v', fmt(p.m * p.v, 'kg m/s')], ['recoil speed V = m v / M', fmt(V, 'm/s'), 'good'], ['total momentum after', '0']]; },
        compute(p) { return { bullet_momentum: r4(p.m * p.v), recoil_speed: r4(p.m * p.v / p.M), total_momentum: 0 }; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 560, H = 240, T = p.at, t = T == null ? 1 : Math.max(0, T - 0.5), V = p.m * p.v / p.M;
            const bx = 330 + Math.min(110, t * 220), gx = -Math.min(60, t * 220 * V / p.v * 12);   // bullet, and the recoil drawn 12× larger
            let body = `<line x1="10" y1="200" x2="${W - 10}" y2="200" style="stroke:var(--pencil)" stroke-width="1.2"/>`;
            body += part(id, 'gun', `<g transform="translate(${num(gx, 1)} 0)"><path d="M90,120 L320,120 L320,136 L170,136 L150,180 L110,180 L128,136 L90,136 Z" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:var(--ink)" stroke-width="2"/></g>`);
            body += part(id, 'bullet', `<rect x="${num(bx, 1)}" y="123" width="16" height="10" rx="4" style="fill:var(--amber, #c80);stroke:var(--ink)" stroke-width="1.4"/>`);
            if (T == null || t > 0) body += part(id, 'momenta', arr(id, bx + 20, 100, bx + 100, 100, 'v', 2.4) + tx(bx + 60, 90, 'p = m v', { anchor: 'middle', size: 16, color: 'v' })
                + arr(id, 200 + gx, 100, 120 + gx, 100, 'a', 2.4) + tx(160 + gx, 90, p.hints === false ? '−p' : `−p (V = ${fmt(V, 'm/s')})`, { anchor: 'middle', size: 16, color: 'a' }));
            body += tx(W / 2, 228, 'total momentum: 0 before, 0 after', { anchor: 'middle', size: 16, color: 'pencil' });
            return figure(id, W, H, body, label, key([['gun', 'gun'], ['bullet', 'bullet'], ['momenta', 'equal and opposite momenta']]));
        }
    });

    /* ======================================================================
       Class 11, Systems of Particles and Rotational Motion (Ch 6)
       ====================================================================== */
    const HINTS6 = { type: 'boolean', desc: 'false: leave out what a question asks for (no worked-out numbers, no answer drawn)' };
    // 3-D drawings: z up, y to the right, x towards the reader (drawn down-left, foreshortened)
    const proj3 = (O, k, s = 0.55) => v => [O[0] + k * (v[1] - s * 0.7071 * v[0]), O[1] - k * (v[2] - s * 0.7071 * v[0])];
    const cross3 = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    // the turning effect about the z-axis of a force f at r (both [x, y], y up): τ = x F_y − y F_x, + anticlockwise
    const torqueZ = (r, f) => r[0] * f[1] - r[1] * f[0];
    // centre of mass of point masses {m, at [x, y(, z)]}: R = Σ m r / M (one place for it: CM figures, explosions, decays, binary stars)
    function cmOf(list) {
        const M = list.reduce((s, q) => s + q.m, 0) || 1, n = list[0] ? list[0].at.length : 2;
        return { M, at: Array.from({ length: n }, (_, j) => list.reduce((s, q) => s + q.m * q.at[j], 0) / M) };
    }
    // a smooth closed curve through points (Catmull–Rom), sampled as a polygon so it can be drawn and its centroid found
    function sampleClosed(pts, per = 10) {
        const n = pts.length, P = i => pts[(i + n) % n], out = [];
        for (let i = 0; i < n; i++) {
            const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
            for (let k = 0; k < per; k++) {
                const t = k / per, t2 = t * t, t3 = t2 * t;
                out.push([0, 1].map(j => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
            }
        }
        return out;
    }
    // an irregular rigid body (a lump of card or stone) around (cx, cy)
    function blobPts(cx, cy, rx, ry, seed = 1, n = 14) {
        const out = [];
        for (let i = 0; i < n; i++) {
            const a = 2 * Math.PI * i / n, r = 1 + 0.1 * Math.sin(3 * a + seed) + 0.07 * Math.sin(5 * a + 2 * seed) + 0.05 * Math.cos(2 * a + 3 * seed);
            out.push([cx + rx * r * Math.cos(a), cy + ry * r * Math.sin(a)]);
        }
        return sampleClosed(out);
    }
    // centroid of a polygon: where a uniform lamina of that shape balances
    function polyCentroid(pts) {
        let A = 0, cx = 0, cy = 0;
        pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length], c = p[0] * q[1] - q[0] * p[1]; A += c; cx += (p[0] + q[0]) * c; cy += (p[1] + q[1]) * c; });
        return [cx / (3 * A), cy / (3 * A)];
    }
    const closedPath = (pts, fill, c = 'ink', w = 2) => `<path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:${fill};stroke:${cvar(c)}" stroke-width="${w}" stroke-linejoin="round"/>`;
    // a turning arrow: part of an ellipse (angles in degrees, anticlockwise from +x on screen) ending in an arrowhead
    function turnArrow(id, cx, cy, rx, ry, a0, a1, c = 'ink', w = 1.6) {
        const pts = [];
        for (let k = 0; k <= 28; k++) { const a = (a0 + (a1 - a0) * k / 28) * Math.PI / 180; pts.push([cx + rx * Math.cos(a), cy - ry * Math.sin(a)]); }
        return `<path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')}" style="fill:none;stroke:${cvar(c)}" stroke-width="${w}" stroke-linecap="round" marker-end="url(#${id}-${MK[c] || 'ink'})"/>`;
    }
    const rot2 = (q, a) => [q[0] * Math.cos(a) - q[1] * Math.sin(a), q[0] * Math.sin(a) + q[1] * Math.cos(a)];

    /* Figs 6.1, 6.2, 6.6  pure translation (every particle has the same velocity) and translation with rotation.
       Velocities of a rolling cylinder are v_cm + ω × r, added by vector_diagram's sum. */
    const RM_FLASK = [[-12, 0], [12, 0], [14, 10], [9, 25], [9, 34], [13, 38], [13, 46], [-13, 46], [-13, 38], [-9, 34], [-9, 25], [-14, 10]];
    // the velocity of a point q (y up, from the centre) of a body moving with v_c and turning at ω: v_c + ω ẑ × q
    function rollVel(vc, w, q) {
        const turn = [-w * q[1], w * q[0]], m = Math.hypot(...turn), mc = Math.hypot(...vc);
        const t = vdResolve({ vectors: [{ name: 'c', mag: mc, angle: degOf(vc[0], vc[1]) }, { name: 'w', mag: m, angle: degOf(turn[0], turn[1]), from: 'head:c' }, { name: 'v', sum: ['c', 'w'] }] }).table;
        const v = t.find(r => r.name === 'v');
        return { v: [v.x, v.y], turn, mag: v.mag };
    }
    const RM_POINTS = { roll: [{ id: 'P_1', q: [0, 0] }, { id: 'P_2', q: [-0.5, -0.45] }, { id: 'P_3', q: [0, -1] }, { id: 'P_4', q: [0, 1] }] };
    reg('rigid_motion', {
        title: 'Pure translation and translation with rotation: a block sliding, a cylinder rolling, a body along a path',
        use_when: 'Kinds of motion of a rigid body: in pure translation every particle has the same velocity at any instant (block sliding down an incline, Fig 6.1; a body carried along a path without turning, Fig 6.6 a); '
            + 'rolling is translation plus rotation, so the particles of a rolling cylinder have different velocities and the point of contact is at rest (Fig 6.2; Fig 6.6 b).',
        params: {
            mode: { type: 'string', enum: ['slide', 'roll', 'path'], required: true, desc: 'slide: block down an incline (Fig 6.1); roll: cylinder rolling down it (Fig 6.2); path: a body at three instants along a curved path (Fig 6.6)' },
            theta: { type: 'number', min: 10, max: 45, desc: 'slope of the incline, degrees (default 28)' },
            rotate: { type: 'boolean', desc: 'path: the body also turns as it moves (Fig 6.6 b); default false: pure translation (Fig 6.6 a)' },
            decompose: { type: 'boolean', desc: 'roll: draw each velocity as v_cm plus the turning part ω × r, head to tail' },
            hints: HINTS6,
            at: { type: 'number', min: 0, desc: 'time when played: the body moves' }
        },
        parts: 'incline, body, points, velocities, path',
        example: { mode: 'roll' },
        animate: { param: 'at', end: p => (p.mode === 'path' ? 5.5 : 3.4), label: 't' },
        compute(p) {
            if (p.mode !== 'roll') return { note: 'every particle has the same velocity (pure translation)' + (p.mode === 'path' && p.rotate ? ' — except here: the body also turns, so v_P = v_O + ω × OP' : '') };
            // speeds in units of v_cm: centre 1, top 2, contact 0
            return { velocities: RM_POINTS.roll.map(q => { const r = rollVel([1, 0], -1, q.q); return { point: q.id, x: r4(r.v[0]), y: r4(r.v[1]), speed_over_vcm: r4(r.mag) }; }) };
        },
        readout(p) {
            if (p.hints === false) return [];
            if (p.mode === 'roll') return [['centre P₁', 'v_cm'], ['top P₄', '2 v_cm (v_cm + ωR)', 'good'], ['contact P₃', '0 (v_cm − ωR, no slipping)', 'good']];
            if (p.mode === 'path' && p.rotate) return [['O and P', 'different velocities: translation + rotation', 'note']];
            return [['every particle', 'the same velocity at each instant', 'good']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const T = p.at, play = T != null, hints = p.hints !== false;
            if (p.mode === 'path') return rmPath(p, id, label);
            const th = (p.theta || 28) * Math.PI / 180, W = 560, B = [70, 270], run = 380, Ax = B[0] + run, Ay = B[1] - run * Math.tan(th);
            const S = q => [B[0] + q[0], B[1] - q[1]], up = [Math.cos(th), Math.sin(th)], dn = [-up[0], -up[1]], nrm = [-Math.sin(th), Math.cos(th)];
            const L = run / Math.cos(th);
            let body = part(id, 'incline', shade([S([0, 0]), S([run, 0]), S([run, run * Math.tan(th)])], 'var(--fig-cliff, rgba(150,150,160,.22))')
                + poly([S([0, 0]), S([run, run * Math.tan(th)]), S([run, 0]), S([0, 0])], 'ink', 2) + arc(B[0], B[1], 40, 0, p.theta || 28, 'ink', 1.4)
                + tx(B[0] + 48, B[1] - 8, 'θ', { size: 19 }) + tx(B[0] - 8, B[1] + 6, 'B', { anchor: 'end', size: 20 }) + tx(Ax + 8, B[1] + 6, 'C', { size: 20 }) + tx(Ax + 6, Ay - 4, 'A', { size: 20 })
                + `<circle cx="${B[0]}" cy="${B[1]}" r="3" style="fill:var(--ink)"/><circle cx="${Ax}" cy="${B[1]}" r="3" style="fill:var(--ink)"/><circle cx="${Ax}" cy="${num(Ay, 1)}" r="3" style="fill:var(--ink)"/>`);
            // played: starts at rest near the top and speeds up down the slope (a = g sin θ sliding, ⅔ g sin θ rolling)
            const Tm = 3, s0 = L * 0.8, s1 = L * 0.22, aPx = 2 * (s0 - s1) / (Tm * Tm), t = play ? clamp(T, 0, Tm) : null;
            const s = play ? s0 - aPx * t * t / 2 : L * 0.52, vNow = play ? aPx * t : null;
            const kv = 58 / (aPx * Tm * 0.75);                  // px of arrow per px/s: the centre's arrow is 58 px three quarters of the way down
            const vPx = vNow == null ? 58 : vNow * kv;
            if (p.mode === 'slide') {
                const hw = 46, hh = 28, c = [s * up[0] + nrm[0] * hh, s * up[1] + nrm[1] * hh], corner = (a, b) => S([c[0] + up[0] * a + nrm[0] * b, c[1] + up[1] * a + nrm[1] * b]);
                body += part(id, 'body', `<path d="M${[corner(-hw, -hh), corner(hw, -hh), corner(hw, hh), corner(-hw, hh)].map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="2"/>`);
                const pts = [{ id: 'P_1', q: [-10, -10] }, { id: 'P_2', q: [22, 12] }];
                let v = '', lab = '';
                pts.forEach(o => {
                    const P = corner(o.q[0], o.q[1]), d = [dn[0] * vPx, -dn[1] * vPx];
                    v += arr(id, P[0], P[1], P[0] + d[0], P[1] + d[1], 'v', 2.4);
                    lab += `<circle cx="${num(P[0], 1)}" cy="${num(P[1], 1)}" r="3.5" style="fill:var(--ink)"/>` + tx(P[0] + 7, P[1] - 7, o.id, { size: 18 });
                });
                body += part(id, 'velocities', v) + part(id, 'points', lab);
                if (hints) body += tx(W / 2, 312, play && t < 0.05 ? 'at rest at the top' : 'same velocity for every particle', { anchor: 'middle', size: 17, color: 'v' });
                return figure(id, W, 324, body, label, key([['incline', 'inclined plane'], ['body', 'block'], ['points', 'particles P₁, P₂'], ['velocities', 'their velocities (equal)']]));
            }
            // roll: the centre moves down the slope, the cylinder turns anticlockwise by s/R
            const Rr = 46, c = [s * up[0] + nrm[0] * Rr, s * up[1] + nrm[1] * Rr], phi = play ? (s0 - s) / Rr : 0, Cs = S(c);
            const vc = [dn[0] * vPx, dn[1] * vPx], w = vPx / Rr;
            let g = `<circle cx="${num(Cs[0], 1)}" cy="${num(Cs[1], 1)}" r="${Rr}" style="fill:var(--fig-box, #9CCBEA);fill-opacity:.35;stroke:var(--ink)" stroke-width="2.2"/>`;
            // a spoke drawn on the cylinder shows it turning
            [0, Math.PI / 2, Math.PI, 3 * Math.PI / 2].forEach((a0, i) => { const q = rot2([Rr * 0.85, 0], a0 + phi); g += ln(Cs[0], Cs[1], Cs[0] + q[0], Cs[1] - q[1], 'pencil', i ? 0.8 : 1.6); });
            body += part(id, 'body', g);
            let v = '', lab = '', dec = '';
            RM_POINTS.roll.forEach(o => {
                // body frame: [up the slope, along the normal] → world; turning anticlockwise by φ
                const qBody = rot2([o.q[0] * Rr, o.q[1] * Rr], phi), qw = [up[0] * qBody[0] + nrm[0] * qBody[1], up[1] * qBody[0] + nrm[1] * qBody[1]];
                const P = S([c[0] + qw[0], c[1] + qw[1]]), r = rollVel(vc, w, qw);
                lab += `<circle cx="${num(P[0], 1)}" cy="${num(P[1], 1)}" r="3.5" style="fill:var(--ink)"/>`;
                // the name goes away from the point's own arrow (and outwards from the centre)
                const vm = Math.hypot(...r.v) || 1, rad0 = Math.hypot(...qw) > 1 ? [qw[0] / Math.hypot(...qw), -qw[1] / Math.hypot(...qw)] : [0.7, -0.7];
                let out = [rad0[0] - r.v[0] / vm, rad0[1] + r.v[1] / vm];
                const om = Math.hypot(...out) || 1; out = [out[0] / om, out[1] / om];
                lab += tx(P[0] + out[0] * 16, P[1] + out[1] * 16 + 6, o.id, { anchor: out[0] >= 0.3 ? 'start' : out[0] <= -0.3 ? 'end' : 'middle', size: 18 });
                if (p.decompose && Math.hypot(...r.turn) > 1) {
                    const h1 = [P[0] + vc[0], P[1] - vc[1]];
                    // the turning part runs back along v_cm at the contact point: drawn a little to one side so both show
                    const back = Math.abs(r.mag) < 1e-6 ? [nrm[0] * 6, -nrm[1] * 6] : [0, 0];
                    dec += arr(id, P[0], P[1], h1[0], h1[1], 'pencil', 1.6, true) + arr(id, h1[0] + back[0], h1[1] + back[1], h1[0] + r.turn[0] + back[0], h1[1] - r.turn[1] + back[1], 'amber', 2);
                }
                v += arr(id, P[0], P[1], P[0] + r.v[0], P[1] - r.v[1], 'v', 2.4);
            });
            // while it rolls, whichever particle is touching the slope is at rest that instant
            if (play && t > 0.05) { const K = S([c[0] - nrm[0] * Rr, c[1] - nrm[1] * Rr]); v += `<circle cx="${num(K[0], 1)}" cy="${num(K[1], 1)}" r="7" style="fill:none;stroke:var(--green)" stroke-width="2"/>` + tx(K[0] + 10, K[1] + 22, 'contact: v = 0', { size: 15, color: 'green' }); }
            if (dec) body += part(id, 'parts', dec);
            body += part(id, 'velocities', v) + part(id, 'points', lab);
            if (hints) body += tx(W / 2, 312, p.decompose ? 'v = v_cm (grey) + ω × r (amber): P₄ gets 2v_cm, P₃ gets 0' : play && t < 0.05 ? 'at rest at the top' : 'different velocities; the point of contact P₃ is at rest', { anchor: 'middle', size: 17, color: 'v' });
            return figure(id, W, 324, body, label, key([['incline', 'inclined plane'], ['body', 'rolling cylinder'], ['points', 'particles P₁–P₄'], ['velocities', 'their velocities'], ['parts', 'v_cm and ω × r']]));
        }
    });
    // Fig 6.6: a body (O its centre of mass, P any particle) along a curved path, at three instants; Play carries it along
    function rmPath(p, id, label) {
        const W = 560, H = 320, T = p.at, play = T != null, Tm = 5, rot = !!p.rotate, hints = p.hints !== false;
        const cx = 268, cy = 440, Rr = 305, a0 = 142, a1 = 46, k = 1.8;
        const at = u => { const a = (a0 + (a1 - a0) * u) * Math.PI / 180; return [cx + Rr * Math.cos(a), cy - Rr * Math.sin(a)]; };
        const tang = u => { const a = (a0 + (a1 - a0) * u) * Math.PI / 180; return [Math.sin(a), Math.cos(a)]; };   // screen, along the motion
        const turnTot = rot ? -100 : 0, beta = u => turnTot * u * Math.PI / 180;     // the body's turn (anticlockwise +)
        const speed = Rr * Math.abs(a1 - a0) * Math.PI / 180 / Tm, w = turnTot * Math.PI / 180 / Tm, kv = 48 / speed;
        let body = '';
        const pathPts = [];
        for (let i = 0; i <= 60; i++) pathPts.push(at(-0.04 + 1.08 * i / 60));
        body += part(id, 'path', poly(pathPts, 'ink', 1.8) + tx(pathPts[60][0] - 14, pathPts[60][1] + 4, rot ? 'Tr_2' : 'Tr_1', { anchor: 'end', size: 18 }));
        const draw = (u, n, faint) => {
            const O = at(u), b = beta(u), toS = q => { const r = rot2([q[0] * k, q[1] * k], b); return [O[0] + r[0], O[1] - r[1]]; };
            const base = [0, -8 * k];                                // the flask is drawn from its base; O sits 8 units up
            const shape = RM_FLASK.map(q => toS([q[0] + base[0] / k, q[1] + base[1] / k]));
            const Pb = [4, 30], P = toS(Pb), OP = [P[0] - O[0], -(P[1] - O[1])];
            let g = `<path d="M${shape.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:var(--fig-box, #9CCBEA);fill-opacity:.55;stroke:var(--fig-v)" stroke-width="2"/>`;
            const tg = tang(u), vO = [tg[0] * speed * kv, -tg[1] * speed * kv], vP = [vO[0] - w * OP[1] * kv, vO[1] + w * OP[0] * kv];
            g += ln(O[0], O[1], P[0], P[1], 'pencil', 1.3, '4 3') + ln(O[0], O[1], O[0] + 34, O[1], 'ink', 1.1, '3 3');
            const aOP = Math.atan2(OP[1], OP[0]) * 180 / Math.PI, am = aOP / 2 * Math.PI / 180;
            g += arc(O[0], O[1], 20, Math.min(0, aOP), Math.max(0, aOP), 'ink', 1.2) + tx(O[0] + 30 * Math.cos(am) + 2, O[1] - 30 * Math.sin(am) + 6, n ? `α_${n}` : 'α', { size: 16 });
            g += arr(id, O[0], O[1], O[0] + vO[0], O[1] + vO[1], 'v', 2.2) + arr(id, P[0], P[1], P[0] + vP[0], P[1] + vP[1], 'v', 2.2);
            g += `<circle cx="${num(O[0], 1)}" cy="${num(O[1], 1)}" r="3" style="fill:var(--ink)"/><circle cx="${num(P[0], 1)}" cy="${num(P[1], 1)}" r="3" style="fill:var(--ink)"/>`
                + tx(O[0] - 10, O[1] + 18, n ? `O_${n}` : 'O', { anchor: 'end', size: 16 }) + tx(P[0] - 8, P[1] - 6, n ? `P_${n}` : 'P', { anchor: 'end', size: 16 });
            return faint ? `<g opacity="0.35">${g}</g>` : g;
        };
        const marks = [0.1, 0.5, 0.86];
        if (!play) body += part(id, 'body', marks.map((u, i) => draw(u, i + 1)).join(''));
        else {
            const u = clamp(T / Tm, 0, 1);
            body += part(id, 'body', marks.filter(m => m < u - 0.02).map((m, i) => draw(m, i + 1, true)).join('') + draw(u, 0));
        }
        if (hints) body += tx(W / 2, H - 8, rot ? 'translation + rotation: OP turns, v_P ≠ v_O' : 'pure translation: OP keeps its direction (α₁ = α₂ = α₃), v_P = v_O', { anchor: 'middle', size: 17, color: 'v' });
        return figure(id, W, H, body, label, key([['path', 'trajectory of O'], ['body', 'the body at three instants: O, P and their velocities']]));
    }

    /* Figs 6.3, 6.5, 6.17 a  bodies turning about an axis: ceiling fan, potter's wheel, spinning top, oscillating table fan, a disc and its ω */
    reg('rotating_objects', {
        title: 'Rotation about an axis: ceiling fan, potter’s wheel, spinning top, oscillating table fan, a disc with its angular velocity',
        use_when: 'Rotation about a fixed axis (ceiling fan, potter’s wheel, Fig 6.3); rotation about a fixed point with a moving axis (spinning top precessing, oscillating table fan, Fig 6.5); '
            + 'the direction of angular velocity by the right-hand screw rule (Fig 6.17 a). Play turns the body.',
        params: {
            kind: { type: 'string', enum: ['ceiling_fan', 'potter_wheel', 'top', 'table_fan', 'disc'], required: true, desc: 'which body' },
            sense: { type: 'string', enum: ['acw', 'cw'], desc: 'disc: anticlockwise or clockwise as you look at its face (default acw); ω points towards you or away' },
            labels: { type: 'boolean', desc: 'names of the axes and points (default true)' },
            at: { type: 'number', min: 0, desc: 'time when played: the body turns' }
        },
        parts: 'body, axis, omega',
        example: { kind: 'table_fan' },
        animate: { param: 'at', end: () => 6, label: 't' },
        readout(p) {
            const r = { ceiling_fan: ['axis', 'fixed: every point moves in a horizontal circle'], potter_wheel: ['axis', 'fixed: every point moves in a horizontal circle'],
                top: ['fixed', 'only the tip O; the axis sweeps out a cone (precession)'], table_fan: ['fixed', 'only the pivot O; the blades’ axis swings sideways'],
                disc: ['ω', p.sense === 'cw' ? 'clockwise as seen: ω points away from you' : 'anticlockwise as seen: ω points towards you'] }[p.kind];
            return r ? [[r[0], r[1], 'note']] : [];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const T = p.at, t = T == null ? 0 : T, lab = p.labels !== false, W = 560;
            let body = '', H = 340;
            if (p.kind === 'ceiling_fan') {
                const c = [280, 168], phi = 0.4 + t * 2.2;
                const rod = ln(220, 18, 340, 18, 'ink', 2.4) + `<rect x="272" y="18" width="16" height="140" style="fill:var(--paper, #fff);stroke:none"/><rect x="272" y="18" width="16" height="140" style="fill:var(--fig-cliff, rgba(150,150,160,.5));stroke:var(--ink)" stroke-width="1.6"/>`;
                const blade = a => {
                    const pts = [];
                    for (let i = 0; i <= 20; i++) { const u = 24 + 150 * i / 20, wdt = 26 * Math.sin(Math.PI * Math.min(1, (i + 2) / 22)) + 4; pts.push([u, wdt]); }
                    for (let i = 20; i >= 0; i--) { const u = 24 + 150 * i / 20, wdt = 26 * Math.sin(Math.PI * Math.min(1, (i + 2) / 22)) + 4; pts.push([u, -wdt * 0.35]); }
                    return pts.map(q => { const r = rot2(q, a); return [c[0] + r[0], c[1] + r[1] * 0.36]; });
                };
                const bl = [0, 1, 2].map(i => phi + i * 2 * Math.PI / 3).sort((a, b) => Math.sin(a) - Math.sin(b));
                // blades behind the rod first, then the rod, the hub and the blades in front
                let g = '';
                bl.forEach(a => { if (Math.sin(a) < 0) g += closedPath(blade(a), 'var(--fig-cliff, rgba(150,150,160,.55))', 'ink', 1.6); });
                g += rod + `<ellipse cx="${c[0]}" cy="${c[1]}" rx="30" ry="12" style="fill:var(--fig-cliff, rgba(150,150,160,.7));stroke:var(--ink)" stroke-width="1.8"/>`;
                bl.forEach(a => { if (Math.sin(a) >= 0) g += closedPath(blade(a), 'var(--fig-cliff, rgba(150,150,160,.55))', 'ink', 1.6); });
                body += part(id, 'body', g) + part(id, 'axis', ln(280, 160, 280, 318, 'ink', 1.4, '6 5') + turnArrow(id, 280, 296, 16, 6, 210, -60, 'ink', 1.6))
                    + (lab ? tx(298, 312, 'axis of rotation (fixed)', { size: 16 }) : '');
            } else if (p.kind === 'potter_wheel') {
                const c = [280, 232], phi = t * 1.6;
                let g = `<path d="M110,${c[1]} L110,${c[1] + 22} A170,52 0 0,0 450,${c[1] + 22} L450,${c[1]}" style="fill:var(--fig-cliff, rgba(150,150,160,.75));stroke:var(--ink)" stroke-width="2"/>`
                    + `<ellipse cx="${c[0]}" cy="${c[1]}" rx="170" ry="52" style="fill:var(--fig-cliff, rgba(150,150,160,.45));stroke:var(--ink)" stroke-width="2"/>`
                    + `<ellipse cx="${c[0]}" cy="${c[1]}" rx="110" ry="33" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:none"/>`;
                // marks on the rim go round with the wheel
                for (let i = 0; i < 8; i++) { const a = phi + i * Math.PI / 4; if (Math.sin(a) > -0.2) g += `<circle cx="${num(c[0] + 150 * Math.cos(a), 1)}" cy="${num(c[1] + 46 * Math.sin(a), 1)}" r="4" style="fill:var(--ink)"/>`; }
                // the pot on the wheel: its stripes slide round
                const pot = [[-26, 0], [-38, -40], [-30, -78], [-14, -100], [-18, -116], [18, -116], [14, -100], [30, -78], [38, -40], [26, 0]].map(q => [c[0] + q[0], c[1] - 6 + q[1]]);
                g += closedPath(pot, 'var(--paper, #fff)', 'ink', 1.8);
                for (let i = 0; i < 5; i++) { const a = phi * 1.0 + i * 2 * Math.PI / 5; if (Math.cos(a) > 0) { const x = c[0] + 30 * Math.sin(a); g += ln(x, c[1] - 30, x * 0.96 + c[0] * 0.04, c[1] - 92, 'pencil', 1.2); } }
                g += turnArrow(id, c[0], c[1] + 4, 120, 36, 230, 290, 'ink', 2);
                body += part(id, 'body', g) + part(id, 'axis', ln(c[0], 40, c[0], 330, 'ink', 1.6, '7 5') + turnArrow(id, c[0], 72, 14, 6, 200, -70, 'ink', 1.6) + arr(id, c[0], 52, c[0], 30, 'ink', 1.6))
                    + (lab ? tx(c[0] + 22, 50, 'axis of rotation (fixed)', { size: 16 }) : '');
                H = 345;
            } else if (p.kind === 'top') {
                // the top's tip O stays put; its axis leans 28° from the vertical and goes round it (precession)
                const P3 = proj3([250, 280], 150), psi = -0.6 + t * 0.9, beta = 28 * Math.PI / 180, Lt = 1.25;
                const ax = [Math.sin(beta) * Math.cos(psi), Math.sin(beta) * Math.sin(psi), Math.cos(beta)];
                let g = arr(id, ...P3([0, 0, 0]), ...P3([0, 1.9, 0]), 'ink', 1.4) + arr(id, ...P3([0, 0, 0]), ...P3([0, 0, 1.65]), 'ink', 1.4) + arr(id, ...P3([0, 0, 0]), ...P3([1.0, 0, 0]), 'ink', 1.4);
                g += tx(...P3([0, 1.95, -0.08]), 'y', { size: 18 }) + tx(P3([0, 0, 1.65])[0] - 8, P3([0, 0, 1.65])[1] + 6, 'z', { anchor: 'end', size: 18 }) + tx(P3([1.05, 0, 0])[0] - 4, P3([1.05, 0, 0])[1] + 8, 'x', { anchor: 'end', size: 18 });
                // the cone swept by the axis
                const ring = [];
                for (let i = 0; i <= 48; i++) { const a = 2 * Math.PI * i / 48; ring.push(P3([Lt * Math.sin(beta) * Math.cos(a), Lt * Math.sin(beta) * Math.sin(a), Lt * Math.cos(beta)])); }
                g += poly(ring, 'pencil', 1.2, '4 4') + ln(...P3([0, 0, 0]), ...P3([-Lt * Math.sin(beta), 0, Lt * Math.cos(beta)]), 'pencil', 1, '4 4') + ln(...P3([0, 0, 0]), ...P3([Lt * Math.sin(beta), 0, Lt * Math.cos(beta)]), 'pencil', 1, '4 4');
                // the top: a cone from the tip widening to a rim, then a dome and a short stem, all along its axis
                const e1 = (() => { const a = cross3(ax, [0, 0, 1]), m = Math.hypot(...a) || 1; return a.map(v => v / m); })(), e2 = cross3(ax, e1);
                const ptAt = (d, r, a) => P3([0, 1, 2].map(j => ax[j] * d + r * (Math.cos(a) * e1[j] + Math.sin(a) * e2[j])));
                const rim = [], dome = [];
                for (let i = 0; i < 36; i++) { const a = 2 * Math.PI * i / 36; rim.push(ptAt(0.72, 0.42, a)); dome.push(ptAt(0.86, 0.3, a)); }
                const tip = P3([0, 0, 0]), hull = pts => { // silhouette: the outline of tip + rim + dome (convex)
                    const all = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
                    const lo = [], hi = [];
                    all.forEach(q => { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); });
                    all.slice().reverse().forEach(q => { while (hi.length >= 2 && cr(hi[hi.length - 2], hi[hi.length - 1], q) <= 0) hi.pop(); hi.push(q); });
                    return lo.slice(0, -1).concat(hi.slice(0, -1));
                };
                g += closedPath(hull([tip].concat(rim, dome)), 'var(--fig-cliff, rgba(150,150,160,.45))', 'ink', 1.8);
                // spin lines drawn on it turn fast
                for (let i = 0; i < 6; i++) { const a = t * 7 + i * Math.PI / 3, q1 = ptAt(0.72, 0.42, a); if (Math.sin(a) > -0.1) g += ln(tip[0], tip[1], q1[0], q1[1], 'pencil', 1); }
                g += poly(rim.concat([rim[0]]), 'ink', 1.4);
                const s0 = ptAt(0.9, 0, 0), s1 = ptAt(1.18, 0, 0);
                g += ln(s0[0], s0[1], s1[0], s1[1], 'ink', 5) + ln(...tip, ...P3(ax.map(v => v * Lt * 1.12)), 'ink', 1.2, '5 4');
                const top = P3(ax.map(v => v * Lt * 1.08));
                g += turnArrow(id, top[0], top[1], 16, 6, 200, -60, 'ink', 1.5);
                body += part(id, 'body', g) + tx(tip[0] + 8, tip[1] + 22, 'O', { size: 19 });
                if (lab) body += tx(380, 320, 'the tip O is fixed', { size: 16, color: 'pencil' });
                H = 335;
            } else if (p.kind === 'table_fan') {
                const O = [330, 150], psi = (48 + 32 * Math.sin(t * 1.1)) * Math.PI / 180, spin = t * 9;
                let g = `<ellipse cx="${O[0]}" cy="306" rx="90" ry="22" style="fill:var(--fig-cliff, rgba(150,150,160,.55));stroke:var(--ink)" stroke-width="1.8"/>`
                    + `<path d="M${O[0] - 50},302 L${O[0] - 10},${O[1] + 14} L${O[0] + 10},${O[1] + 14} L${O[0] + 50},302 Z" style="fill:var(--fig-cliff, rgba(150,150,160,.75));stroke:var(--ink)" stroke-width="1.8"/>`;
                // the head turns about the vertical through O: its blades' axis points left and towards you by ψ
                // the blades' axis points left and towards you by ψ: its length on paper shrinks as cos ψ, the guard's face opens as sin ψ
                const face = Math.max(0.18, Math.sin(psi)), C = [O[0] - 95 * Math.cos(psi) - 12, O[1]], Rg = 52;
                g += `<rect x="${num(Math.min(C[0], O[0]) + 6, 1)}" y="${O[1] - 13}" width="${num(Math.abs(O[0] - C[0]) - 6, 1)}" height="26" rx="10" style="fill:var(--fig-cliff, rgba(150,150,160,.8));stroke:var(--ink)" stroke-width="1.8"/>`;
                g += `<ellipse cx="${num(C[0], 1)}" cy="${O[1]}" rx="${num(Rg * face, 1)}" ry="${Rg}" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="2.2"/>`;
                for (let i = 0; i < 3; i++) {
                    const a = spin + i * 2 * Math.PI / 3, tipP = [C[0] + 40 * Math.cos(a) * face, O[1] + 40 * Math.sin(a)], s1 = [C[0] + 16 * Math.cos(a + 0.5) * face, O[1] + 16 * Math.sin(a + 0.5)], s2 = [C[0] + 16 * Math.cos(a - 0.5) * face, O[1] + 16 * Math.sin(a - 0.5)];
                    g += `<path d="M${num(s1[0], 1)},${num(s1[1], 1)} Q${num(C[0] + 46 * Math.cos(a + 0.35) * face, 1)},${num(O[1] + 46 * Math.sin(a + 0.35), 1)} ${num(tipP[0], 1)},${num(tipP[1], 1)} Q${num(C[0] + 40 * Math.cos(a - 0.4) * face, 1)},${num(O[1] + 40 * Math.sin(a - 0.4), 1)} ${num(s2[0], 1)},${num(s2[1], 1)} Z" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:var(--ink)" stroke-width="1.3"/>`;
                }
                g += `<circle cx="${num(C[0], 1)}" cy="${O[1]}" r="7" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="1.6"/>`;
                g += `<circle cx="${O[0]}" cy="${O[1]}" r="9" style="fill:var(--fig-cliff, rgba(150,150,160,.9));stroke:var(--ink)" stroke-width="1.6"/>`;
                body += part(id, 'body', g);
                body += part(id, 'axis', ln(O[0], O[1] - 120, O[0], O[1] + 150, 'ink', 1.4, '6 5') + turnArrow(id, O[0], O[1] - 100, 14, 6, 200, -70, 'ink', 1.6)
                    + ln(C[0] - 90, O[1], O[0] + 40, O[1], 'ink', 1.4, '6 5') + turnArrow(id, C[0] - 76, O[1], 6, 14, 110, -160, 'ink', 1.6));
                if (lab) body += tx(O[0] + 6, 22, 'axis of oscillation', { size: 17 }) + tx(C[0] - 92, O[1] - 30, 'axis of rotation', { anchor: 'end', size: 17 }) + tx(C[0] - 92, O[1] - 10, 'of the blades', { anchor: 'end', size: 17 })
                    + tx(O[0] + 12, O[1] - 14, 'O', { size: 19 }) + tx(O[0] + 70, O[1] + 4, 'pivot O is fixed', { size: 15, color: 'pencil' });
                H = 335;
            } else {
                // a disc turning about its axis, the axis drawn obliquely; the face you see is towards the lower right
                const c = [280, 165], ax = [Math.cos(-0.42), Math.sin(-0.42)], nx = [-ax[1], ax[0]], rx = 95, ry = 44, sg = p.sense === 'cw' ? -1 : 1, phi = sg * t * 1.4;
                const E = (a, r1 = rx, r2 = ry) => [c[0] + nx[0] * r1 * Math.cos(a) + ax[0] * r2 * Math.sin(a), c[1] + nx[1] * r1 * Math.cos(a) + ax[1] * r2 * Math.sin(a)];
                const ring = [], back = [];
                for (let i = 0; i < 60; i++) { const a = 2 * Math.PI * i / 60; ring.push(E(a)); back.push([E(a)[0] - ax[0] * 12, E(a)[1] - ax[1] * 12]); }
                let g = ln(c[0] - ax[0] * 190, c[1] - ax[1] * 190, c[0] - ax[0] * 12, c[1] - ax[1] * 12, 'ink', 1.6);
                g += closedPath(back, 'var(--fig-cliff, rgba(110,110,120,.85))', 'ink', 1.4) + closedPath(ring, 'var(--fig-cliff, rgba(150,150,160,.6))', 'ink', 1.8);
                // the sense of turning drawn on the face, and a mark that turns with the disc
                const arcPts = [];
                for (let i = 0; i <= 30; i++) { const a = sg > 0 ? -2.6 + 4.4 * i / 30 : 1.8 - 4.4 * i / 30; arcPts.push(E(a, rx * 0.55, ry * 0.55)); }
                g += `<path d="M${arcPts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')}" style="fill:none;stroke:var(--ink)" stroke-width="2" marker-end="url(#${id}-ink)"/>`;
                const m = E(phi, rx * 0.82, ry * 0.82);
                g += `<circle cx="${num(m[0], 1)}" cy="${num(m[1], 1)}" r="5" style="fill:var(--amber, #c80)"/><circle cx="${c[0]}" cy="${c[1]}" r="4" style="fill:var(--ink)"/>`;
                g += ln(c[0], c[1], c[0] + ax[0] * 140, c[1] + ax[1] * 140, 'ink', 1.6);
                body += part(id, 'body', g);
                // right-hand screw: anticlockwise as you look at the face → ω towards you (along the visible end of the axis)
                const w0 = sg > 0 ? [c[0] + ax[0] * 70, c[1] + ax[1] * 70] : [c[0] - ax[0] * 30, c[1] - ax[1] * 30], w1 = sg > 0 ? [c[0] + ax[0] * 175, c[1] + ax[1] * 175] : [c[0] - ax[0] * 150, c[1] - ax[1] * 150];
                body += part(id, 'omega', arr(id, w0[0], w0[1], w1[0], w1[1], 'v', 3) + tx(w1[0] + (sg > 0 ? 8 : -6), w1[1] + (sg > 0 ? -6 : 22), 'ω', { anchor: sg > 0 ? 'start' : 'end', size: 24, weight: 700, color: 'v' }));
                if (lab) body += tx(W / 2, 318, sg > 0 ? 'anticlockwise as you look at it: ω points towards you' : 'clockwise as you look at it: ω points away from you', { anchor: 'middle', size: 16, color: 'pencil' });
                H = 330;
            }
            return figure(id, W, H, body, label, key([['body', p.kind.replace('_', ' ')], ['axis', 'axis of rotation'], ['omega', 'angular velocity ω']]));
        }
    });

    /* Figs 6.4, 6.16, 6.17 b, 6.29  a rigid body turning about the fixed z-axis: every particle moves in a circle about the axis */
    const AX_SPEED = 0.9;   // rad/s when played
    reg('axis_rotation', {
        title: 'Rotation about a fixed axis: circles of the particles, angular displacement, v = ω × r',
        use_when: 'Rotation of a rigid body about a fixed (z) axis: each particle moves in a circle in a plane perpendicular to the axis with its centre on the axis, particles on the axis stay at rest (Fig 6.4); '
            + 'angular displacement Δθ and angular velocity ω = dθ/dt (Fig 6.16); ω along the axis and v = ω × r = ω r⊥ (Fig 6.17 b); angular position θ from a fixed direction x′ (Fig 6.29).',
        params: {
            mode: { type: 'string', enum: ['circles', 'particle', 'omega', 'angle'], required: true, desc: 'circles: P₁, P₂ on circles, P₃ on the axis (Fig 6.4); particle: P, P′ and Δθ (Fig 6.16); omega: ω, r, r⊥ and v (Fig 6.17 b); angle: θ₀ and θ from x′ (Fig 6.29)' },
            omega0: { type: 'number', min: 0, desc: 'angle mode: angular velocity at t = 0, rad/s (default 0.6)' },
            alpha: { type: 'number', desc: 'angle mode: angular acceleration, rad/s² (default 0): θ = θ₀ + ω₀t + ½αt²' },
            hints: HINTS6,
            at: { type: 'number', min: 0, desc: 'time when played: the body turns' }
        },
        parts: 'body, axes, circles, points, radius, velocity, omega, angles',
        example: { mode: 'circles' },
        animate: { param: 'at', end: () => 7, label: 't' },
        compute(p) {
            if (p.mode === 'omega') {
                // v = ω × r for ω = 1 rad/s along z and P at r⊥ = 0.8 from the axis, 1 above O
                const w = [0, 0, 1], r = [0.8 * Math.cos(-0.35), 0.8 * Math.sin(-0.35), 1], v = cross3(w, r);
                return { omega: w, r: r.map(r4), v: v.map(r4), speed: r4(Math.hypot(...v)), r_perp: 0.8, note: 'v = ω r⊥: the part of r along the axis gives nothing' };
            }
            if (p.mode === 'angle') { const w0 = p.omega0 != null ? p.omega0 : 0.6, a = p.alpha || 0; return { theta_t: 'θ₀ + ω₀t + ½αt²', omega_t: 'ω₀ + αt', omega0: w0, alpha: a }; }
            return { note: 'all particles turn through the same angle in the same time: one ω for the whole body' };
        },
        readout(p) {
            const T = p.at;
            if (p.mode === 'angle') {
                const w0 = p.omega0 != null ? p.omega0 : 0.6, a = p.alpha || 0, t = T == null ? 0 : T;
                return [['θ − θ₀ = ω₀t + ½αt²', `${fmt((w0 * t + a * t * t / 2) * 180 / Math.PI)}°`], ['ω = ω₀ + αt', fmt(w0 + a * t, 'rad/s')]];
            }
            if (p.mode === 'omega') return [['speed of P', 'v = ω r⊥ (r⊥ = CP)', 'good'], ['direction of v', 'perpendicular to ω and to r: along the tangent']];
            if (p.mode === 'particle') return [['ω = lim Δθ/Δt', 'the same for every particle', 'good']];
            return [['P₃ on the axis', 'r = 0: stays at rest', 'note'], ['P₁, P₂', 'circles about C₁, C₂, in planes ⟂ the axis']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const T = p.at, play = T != null, mode = p.mode, hints = p.hints !== false, W = 560;
            const P3 = proj3([250, 312], 165), O = P3([0, 0, 0]);
            let body = '', H = 378;
            const turn = play ? AX_SPEED * T : 0;
            // the body, behind everything
            if (mode !== 'omega') {
                const blob = blobPts(272, 176, 178, 148, mode === 'angle' ? 4 : mode === 'particle' ? 2.2 : 1).map(q => [q[0], Math.max(q[1], 24)]);
                const fill = mode === 'particle' ? 'var(--fig-cliff, rgba(150,150,160,.35))' : 'var(--fig-v)';
                const d = `M${blob.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z`;
                body += part(id, 'body', `<path d="${d}" style="fill:${fill};stroke:none" opacity="${mode === 'particle' ? 1 : 0.3}"/><path d="${d}" style="fill:none;stroke:var(--ink)" stroke-width="2"/>`);
            }
            const lab = (q, s, dx, dy, a) => tx(q[0] + dx, q[1] + dy, s, { anchor: a, size: 18 });
            // axes through O: z up (the axis of rotation), y to the right, x towards you
            let axs = arr(id, ...P3([0, 0, -0.25]), ...P3([0, 0, 1.82]), 'ink', 1.6) + arr(id, ...P3([0, -0.55, 0]), ...P3([0, 1.7, 0]), 'ink', 1.4) + arr(id, ...P3([-0.3, 0, 0]), ...P3([0.85, 0, 0]), 'ink', 1.4);
            axs += lab(P3([0, 0, 1.82]), 'z', -8, 4, 'end') + lab(P3([0, 1.7, 0]), 'y', 0, 20, 'end') + lab(P3([0.85, 0, 0]), 'x', -6, 8, 'end') + lab(O, 'O', 8, 20);
            axs += turnArrow(id, ...P3([0, 0, 1.68]), 13, 6, 200, -60, 'ink', 1.5);
            body += part(id, 'axes', axs);
            // a horizontal circle about the axis at height h, radius r, dashed, with small arrows showing the sense
            const circle = (h, r, dash = true) => {
                const pts = [];
                for (let i = 0; i <= 72; i++) { const a = 2 * Math.PI * i / 72; pts.push(P3([r * Math.cos(a), r * Math.sin(a), h])); }
                const m = P3([r * Math.cos(-0.9), r * Math.sin(-0.9), h]), m2 = P3([r * Math.cos(-0.75), r * Math.sin(-0.75), h]);
                return poly(pts, 'ink', 1.4, dash ? '6 5' : null) + arr(id, m[0], m[1], m2[0], m2[1], 'ink', 1.4);
            };
            const dot = (q, c = 'ink') => `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="4" style="fill:${cvar(c)}"/>`;
            if (mode === 'circles') {
                const pts = [{ n: 2, h: 1.32, r: 0.95, a: 1.75 }, { n: 1, h: 0.98, r: 0.55, a: 1.6 }];
                let c = '', pt = '';
                pts.forEach(q => {
                    const a = q.a + turn, C = P3([0, 0, q.h]), Pq = P3([q.r * Math.cos(a), q.r * Math.sin(a), q.h]);
                    c += circle(q.h, q.r);
                    pt += ln(C[0], C[1], Pq[0], Pq[1], 'ink', 1.8) + dot(C) + dot(Pq, 'v') + lab(C, `C_${q.n}`, -8, -6, 'end') + lab(Pq, `P_${q.n}`, 8, -6)
                        + tx((C[0] + Pq[0]) / 2, (C[1] + Pq[1]) / 2 - 8, `r_${q.n}`, { anchor: 'middle', size: 17 });
                });
                const P3p = P3([0, 0, 0.5]);
                pt += dot(P3p, 'v') + lab(P3p, 'P_3', -8, 6, 'end');
                body += part(id, 'circles', c) + part(id, 'points', pt);
            } else if (mode === 'particle') {
                const h = 1.15, r = 0.85, a = 0.7 + turn, d = 0.7, C = P3([0, 0, h]), Pq = P3([r * Math.cos(a), r * Math.sin(a), h]), Pp = P3([r * Math.cos(a + d), r * Math.sin(a + d), h]);
                body += part(id, 'circles', circle(h, r));
                const tg = [-Math.sin(a), Math.cos(a), 0], V = P3([r * Math.cos(a) + 0.34 * tg[0], r * Math.sin(a) + 0.34 * tg[1], h]);
                let g = ln(C[0], C[1], Pq[0], Pq[1], 'ink', 1.8) + ln(C[0], C[1], Pp[0], Pp[1], 'ink', 1.8) + dot(C) + dot(Pq, 'v') + dot(Pp, 'pencil');
                // Δθ between CP and CP′, drawn on the plane of the circle
                const arcPts = [];
                for (let i = 0; i <= 12; i++) { const b = a + d * i / 12; arcPts.push(P3([0.2 * Math.cos(b), 0.2 * Math.sin(b), h])); }
                g += poly(arcPts, 'ink', 1.2) + tx(arcPts[6][0] + 4, arcPts[6][1] - 4, 'Δθ', { size: 16 });
                g += lab(C, 'C', -8, 6, 'end') + lab(Pq, 'P', 0, 24, 'middle') + lab(Pp, 'P′', 6, -8) + tx((C[0] + Pq[0]) / 2 - 6, (C[1] + Pq[1]) / 2 + 18, 'r', { anchor: 'end', size: 18, weight: 700 });
                body += part(id, 'points', g) + part(id, 'velocity', arr(id, Pq[0], Pq[1], V[0], V[1], 'v', 2.4) + tx(V[0] + 4, V[1] + 18, 'v', { size: 19, weight: 700, color: 'v' }));
            } else if (mode === 'omega') {
                // a disc of the body at height h; O on the axis below it; P on the rim
                const h = 1.05, r = 0.85, a = 0.75 + turn, C = P3([0, 0, h]), Pq = P3([r * Math.cos(a), r * Math.sin(a), h]);
                const rim = [];
                for (let i = 0; i < 72; i++) { const b = 2 * Math.PI * i / 72; rim.push(P3([r * Math.cos(b), r * Math.sin(b), h])); }
                body += part(id, 'circles', closedPath(rim, 'var(--fig-cliff, rgba(150,150,160,.3))', 'ink', 1.2).replace('stroke-width="1.2"', 'stroke-width="1.2" stroke-dasharray="7 5"') + circle(h, r));
                const w = [0, 0, 1], rv = [r * Math.cos(a), r * Math.sin(a), h], v = cross3(w, rv);       // v = ω × r
                const V = P3([rv[0] + 0.55 * v[0] / Math.hypot(...v), rv[1] + 0.55 * v[1] / Math.hypot(...v), h]);
                let g = arr(id, O[0], O[1], Pq[0], Pq[1], 'ink', 2) + ln(C[0], C[1], Pq[0], Pq[1], 'ink', 1.6) + dot(O) + dot(C) + dot(Pq, 'v')
                    + lab(C, 'C', -8, 6, 'end') + lab(Pq, 'P', 6, 22) + tx((O[0] + Pq[0]) / 2 + 10, (O[1] + Pq[1]) / 2 + 8, 'r', { size: 19, weight: 700 })
                    + tx((C[0] + Pq[0]) / 2, (C[1] + Pq[1]) / 2 - 8, 'r_⊥', { anchor: 'middle', size: 17 });
                // ω: along the axis at C, and the same vector drawn at P
                const Wt = P3([0, 0, h + 0.55]), Pw = P3([rv[0], rv[1], h + 0.55]);
                g += part(id, 'omega', arr(id, C[0], C[1], Wt[0], Wt[1], 'a', 2.6) + tx(Wt[0] - 10, Wt[1] + 14, 'ω', { anchor: 'end', size: 21, weight: 700, color: 'a' })
                    + arr(id, Pq[0], Pq[1], Pw[0], Pw[1], 'a', 1.8, true) + tx(Pw[0] + 8, Pw[1] + 6, 'ω', { size: 19, color: 'a' }));
                const u1 = unitTo(Pq, V), u2 = unitTo(Pq, C);
                g += part(id, 'velocity', arr(id, Pq[0], Pq[1], V[0], V[1], 'v', 2.6) + tx(V[0] - 4, V[1] - 8, 'v', { anchor: 'end', size: 20, weight: 700, color: 'v' }) + rightMark(Pq[0], Pq[1], [u1[0], u1[1]], [u2[0], u2[1]], 9));
                body += part(id, 'points', g);
                if (hints) { H += 22; body += tx(W / 2, H - 8, 'v = ω × r: perpendicular to ω and r, along the tangent; v = ω r⊥', { anchor: 'middle', size: 16, color: 'v' }); }
            } else {
                // angle: θ measured in the plane of P's circle from x′ (parallel to x, through C)
                const h = 1.1, r = 0.85, w0 = p.omega0 != null ? p.omega0 : 0.6, al = p.alpha || 0, th0 = 0.45, t = play ? T : 1.1;
                const th = th0 + w0 * t + al * t * t / 2, C = P3([0, 0, h]), P0 = P3([r * Math.cos(th0), r * Math.sin(th0), h]), Pq = P3([r * Math.cos(th), r * Math.sin(th), h]);
                body += part(id, 'circles', circle(h, r));
                let g = arr(id, ...P3([-0.25, 0, h]), ...P3([1.15, 0, h]), 'ink', 1.4) + ln(...P3([0, -1.0, h]), ...P3([0, 1.0, h]), 'ink', 1.2, '6 5') + arr(id, ...P3([0, 1.0, h]), ...P3([0, 1.55, h]), 'ink', 1.4);
                g += lab(P3([1.15, 0, h]), 'x′', -6, 10, 'end') + lab(P3([0, 1.55, h]), 'y′', 2, -6);
                const arcAt = (a0, a1, rr) => { const o = []; for (let i = 0; i <= 20; i++) { const b = a0 + (a1 - a0) * i / 20; o.push(P3([rr * Math.cos(b), rr * Math.sin(b), h])); } return o; };
                const A0 = arcAt(0, th0, 0.22), A1 = arcAt(0, th % (2 * Math.PI), 0.34);
                g += poly(A0, 'ink', 1.2) + tx(A0[10][0] + 2, A0[10][1] - 4, 'θ_0', { size: 15 }) + poly(A1, 'v', 1.6) + tx(A1[Math.min(20, 14)][0] + 4, A1[14][1] + 14, 'θ', { size: 17, color: 'v' });
                g += ln(C[0], C[1], P0[0], P0[1], 'pencil', 1.4) + ln(C[0], C[1], Pq[0], Pq[1], 'ink', 1.8) + dot(C) + dot(P0, 'pencil') + dot(Pq, 'v')
                    + lab(C, 'C', -8, -6, 'end') + lab(P0, 'P_0', 4, 20) + lab(Pq, 'P', 8, -6);
                body += part(id, 'angles', g);
            }
            return figure(id, W, H, body, label, key([['body', 'the rigid body'], ['axes', 'axes; the axis of rotation is z'], ['circles', 'circles described by the particles'], ['points', 'particles and centres'],
                ['velocity', 'linear velocity v'], ['omega', 'angular velocity ω'], ['angles', 'angular position θ']]));
        }
    });

    /* Figs 6.7–6.11  centre of mass: point masses, a rod, a triangular lamina, an L-shaped lamina (R = Σ m r / M, worked out by cmOf) */
    const CM_STEP = 1.6;
    function cmSolve(p) {
        const mode = p.mode || 'points';
        if (mode === 'lamina') {
            const sq = p.squares || [[0, 0], [1, 0], [0, 1]], ms = p.square_masses || sq.map(() => 1);
            const list = sq.map((q, i) => ({ m: ms[i] != null ? ms[i] : 1, at: [q[0] + 0.5, q[1] + 0.5] }));
            const c = cmOf(list);
            return { parts: list.map((q, i) => ({ name: `C_${i + 1}`, m: q.m, at: q.at })), M: c.M, X: r4(c.at[0]), Y: r4(c.at[1]) };
        }
        if (mode === 'rod') return { X: 0, note: 'for every element dm at x there is one at −x: Σ x dm = 0' };
        if (mode === 'triangle') { const L = [0, 1.6], M = [-1.2, 0], N = [1.3, 0]; return { X: r4((L[0] + M[0] + N[0]) / 3), Y: r4((L[1] + M[1] + N[1]) / 3), note: 'the CM is where the medians meet (the centroid G)' }; }
        const list = (p.masses || []).map(q => ({ m: q.m != null ? q.m : 1, at: Array.isArray(q.at) ? q.at : [q.at, 0] }));
        const c = cmOf(list);
        return { M: c.M, X: r4(c.at[0]), Y: r4(c.at[1]) };
    }
    reg('centre_of_mass', {
        title: 'Centre of mass of particles and of uniform bodies (rod, triangle, L-shape)',
        use_when: 'Centre of mass X = Σ m x / M (two particles on a line, Fig 6.7; three particles at the corners of a triangle, Fig 6.9); by symmetry for a uniform rod (Fig 6.8); '
            + 'of a triangular lamina where the medians meet (Fig 6.10); of an L-shaped lamina from the CMs of its squares (Fig 6.11). Play builds it up step by step.',
        params: {
            mode: { type: 'string', enum: ['points', 'rod', 'triangle', 'lamina'], desc: 'points (default): point masses; rod: thin rod, elements dm at ±x; triangle: strips and medians; lamina: squares of side 1' },
            masses: { type: 'array', desc: 'points: {at (x, or [x, y]), m, label (e.g. "m_1", "100 g"), name (a point letter, e.g. "A"), coord (text written beside it, e.g. "(0.5, 0)")}' },
            edges: { type: 'array', desc: 'points: sides joining masses by index, e.g. [[0, 1], [1, 2], [2, 0]]' },
            line: { type: 'boolean', desc: 'points: masses on the x-axis with x₁, x₂ and X marked as distances from O (Fig 6.7)' },
            squares: { type: 'array', desc: 'lamina: lower-left corners of unit squares (default [[0,0],[1,0],[0,1]], the L of Fig 6.11)' },
            square_masses: { type: 'array', desc: 'lamina: mass of each square (default 1 each)' },
            letters: { type: 'array', desc: 'lamina: corner names {at [x, y], name, coord}' },
            cm_label: { type: 'string', desc: 'name of the centre of mass (default C)' }, cm_coord: { type: 'string', desc: 'text beside it, e.g. "(5/18, 1/(3√3))"' },
            balance: { type: 'boolean', desc: 'points on a line: a light rod through them balanced on a support under the CM' },
            build: { type: 'boolean', desc: 'Play adds the masses (or squares, strips, medians) one at a time; the CM moves to the new weighted average' },
            hints: HINTS6,
            at: { type: 'number', min: 0, desc: 'time when played' }
        },
        parts: 'axes, masses, cm, dims, strips, medians, squares',
        example: { masses: [{ at: 2, m: 2, label: 'm_1' }, { at: 5, m: 3, label: 'm_2' }], line: true },
        compute(p) { return cmSolve(p); },
        readout(p) {
            if (p.hints === false) return [];
            const s = cmSolve(p);
            if (s.note && s.Y == null) return [['X', '0', 'good'], ['why', s.note]];
            return [['X = Σ m x / M', fmt(s.X), 'good'].concat([]), ...(s.Y != null && (p.mode === 'lamina' || p.mode === 'triangle' || (p.masses || []).some(q => Array.isArray(q.at))) ? [['Y = Σ m y / M', fmt(s.Y), 'good']] : [])];
        },
        animate: { param: 'at', end: p => { const m = p.mode || 'points'; const n = m === 'triangle' ? 4 : m === 'rod' ? 3 : m === 'lamina' ? (p.squares || [0, 0, 0]).length + 1 : (p.masses || []).length; return p.build || m === 'rod' || m === 'triangle' ? n * CM_STEP + 0.8 : 0; }, label: 't' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const mode = p.mode || 'points';
            if (mode === 'rod') return cmRod(p, id, label);
            if (mode === 'triangle') return cmTriangle(p, id, label);
            if (mode === 'lamina') return cmLamina(p, id, label);
            const T = p.at, play = T != null && p.build, hints = p.hints !== false, W = 560;
            const list = (p.masses || []).map(q => Object.assign({}, q, { m: q.m != null ? q.m : 1, at: Array.isArray(q.at) ? q.at : [q.at, 0] }));
            const shownN = play ? clamp(Math.floor(T / CM_STEP) + 1, 1, list.length) : list.length;
            const pts = list.map(q => q.at).concat([[0, 0]]), fb = fitBox(pts, 70, p.line ? 110 : 60, W - 160, p.line ? 40 : 230, 380);
            const S = fb.S, Ob = S([0, 0]);
            let H = p.line ? 300 : fb.bottom + 70;
            let body = '';
            const xs = pts.map(q => S(q)[0]), ys = pts.map(q => S(q)[1]);
            body += part(id, 'axes', arr(id, Math.min(...xs) - 40, Ob[1], Math.max(...xs) + 60, Ob[1], 'ink', 1.6) + (p.line ? ln(Ob[0], Ob[1] - 140, Ob[0], Ob[1] + 50, 'ink', 1.6) + arr(id, Ob[0], Ob[1] + 50, Ob[0], Ob[1] - 150, 'ink', 1.6) : arr(id, Ob[0], Ob[1] + 20, Ob[0], Math.min(...ys) - 40, 'ink', 1.6))
                + tx(Math.max(...xs) + 64, Ob[1] + 6, 'x', { size: 19 }) + tx(Ob[0] - 8, (p.line ? Ob[1] - 150 : Math.min(...ys) - 40) + 4, 'y', { anchor: 'end', size: 19 }) + tx(Ob[0] - 6, Ob[1] + 22, 'O', { anchor: 'end', size: 18 }));
            if (p.edges) body += part(id, 'edges', p.edges.map(([a, b]) => { const A = S(list[a].at), B = S(list[b].at); return ln(A[0], A[1], B[0], B[1], 'ink', 1.8); }).join(''));
            let ms = '';
            list.slice(0, shownN).forEach((q, i) => {
                const P = S(q.at), r = 5 + 3 * Math.sqrt(q.m / Math.max(...list.map(z => z.m)));
                ms += `<circle cx="${num(P[0], 1)}" cy="${num(P[1], 1)}" r="${num(r, 1)}" style="fill:var(--ink)"/>`;
                if (q.label) ms += tx(P[0] - 6, P[1] - 12, q.label, { anchor: q.at[0] <= list[0].at[0] && !p.line ? 'end' : 'middle', size: 18 });
                if (q.name) ms += tx(P[0] + (p.edges && q.at[0] > 0 ? 8 : -6), P[1] + 22, q.name, { anchor: p.edges && q.at[0] > 0 ? 'start' : 'end', size: 18 });
                if (q.coord) ms += tx(P[0] + (q.name ? 22 : 8), P[1] + 22, q.coord, { size: 16, weight: 700 });
            });
            body += part(id, 'masses', ms);
            // the centre of mass of the masses shown so far: the weighted average moves as each one is added
            const c = cmOf(list.slice(0, shownN)), Cs = S(c.at), cl = p.cm_label || 'C';
            if (hints && (shownN > 1 || !play)) {
                let g = `<circle cx="${num(Cs[0], 1)}" cy="${num(Cs[1], 1)}" r="5" style="fill:var(--paper, #fff);stroke:var(--a, var(--fig-a))" stroke-width="2.4"/>`;
                g += tx(Cs[0] + (p.line ? 0 : 8), Cs[1] + (p.line ? 26 : -8), cl, { anchor: p.line ? 'middle' : 'start', size: 19, weight: 700, color: 'a' });
                if (p.cm_coord) g += tx(Cs[0] + 8, Cs[1] + 16, p.cm_coord, { size: 15 });
                if (p.line) g += ln(Cs[0], Cs[1] - 6, Cs[0], Ob[1] - 100, 'ink', 1.2, '4 4');
                body += part(id, 'cm', g);
            }
            if (p.line) {
                // distances from O: x₁, x₂ below the axis, X above
                let d = '';
                list.slice(0, shownN).forEach((q, i) => { const P = S(q.at), y = Ob[1] + 30 + 28 * i; d += dim(id, Ob[0], y, P[0], y, 'v') + tx((Ob[0] + P[0]) / 2, y - 6, `x_${i + 1}`, { anchor: 'middle', size: 17, color: 'v' }); });
                if (hints && shownN > 1) d += dim(id, Ob[0], Ob[1] - 90, Cs[0], Ob[1] - 90, 'a') + tx((Ob[0] + Cs[0]) / 2, Ob[1] - 98, 'X', { anchor: 'middle', size: 18, color: 'a' });
                body += part(id, 'dims', d);
                if (p.balance) {
                    const y0 = Ob[1] + 4;
                    body += part(id, 'support', `<path d="M${num(Cs[0], 1)},${num(y0 + 4, 1)} l-14,26 l28,0 z" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:var(--ink)" stroke-width="1.6"/>`) + tx(Cs[0] + 20, y0 + 28, 'balances here', { size: 15, color: 'pencil' });
                }
                H = Ob[1] + 50 + 28 * list.length;
            }
            if (play && p.build) {
                const n = shownN, s = n === 1 ? `Start with ${list[0].label || 'one mass'}: the CM is at it` : `Add ${list[n - 1].label || 'a mass'}: the CM moves towards it, in proportion to its mass`;
                body += tx(W / 2, H + 14, `${n}. ${s}`, { anchor: 'middle', size: 17, color: 'v' }); H += 22;
            }
            return figure(id, W, H, body, label, key([['axes', 'axes'], ['masses', 'the masses'], ['cm', 'centre of mass'], ['dims', 'distances from O']]));
        }
    });
    // Fig 6.8: a uniform thin rod; for every element dm at x there is one at −x
    function cmRod(p, id, label) {
        const W = 560, H = 170, T = p.at, play = T != null, y = 92, x0 = 280, L = 210;
        let body = part(id, 'axes', arr(id, 40, y, 520, y, 'ink', 1.4) + ln(40, y, 50, y, 'ink', 1.4) + arr(id, 70, y, 40, y, 'ink', 1.4) + tx(518, y + 28, 'x-axis', { anchor: 'end', size: 18 }) + ln(x0, y - 50, x0, y + 30, 'ink', 1.4) + tx(x0 - 4, y - 36, 'O', { anchor: 'end', size: 18 }));
        body += part(id, 'rod', `<rect x="${x0 - L}" y="${y - 7}" width="${2 * L}" height="14" style="fill:var(--fig-cliff, rgba(150,150,160,.3));stroke:var(--ink)" stroke-width="1.8"/>`);
        // the pair: when played it sweeps out from the middle to the ends
        const f = play ? clamp(T / (2.4 * CM_STEP), 0.08, 0.92) : 0.55, xp = x0 + f * L, xm = x0 - f * L;
        let g = '';
        [xm, xp].forEach((x, i) => {
            g += `<rect x="${num(x - 6, 1)}" y="${y - 7}" width="12" height="14" style="fill:var(--fig-v);stroke:var(--ink)" stroke-width="1.4"/>` + arr(id, x, y - 40, x, y - 12, 'ink', 1.4) + tx(x, y - 46, 'dm', { anchor: 'middle', size: 18 })
                + tx(x, y + 30, i ? 'x' : '−x', { anchor: 'middle', size: 17 });
        });
        if (play) for (let k = 1; k <= 8; k++) { const ff = k / 9; if (ff < f - 0.02) g += [x0 + ff * L, x0 - ff * L].map(x => `<rect x="${num(x - 6, 1)}" y="${y - 7}" width="12" height="14" style="fill:var(--fig-v);opacity:.25"/>`).join(''); }
        body += part(id, 'elements', g);
        if (p.hints !== false) body += tx(W / 2, H - 12, 'x dm + (−x) dm = 0 for every pair, so ∫ x dm = 0: the CM is at O', { anchor: 'middle', size: 16, color: 'v' });
        return figure(id, W, H, body, label, key([['rod', 'thin rod'], ['elements', 'equal elements dm at x and −x'], ['axes', 'x-axis, origin at the centre']]));
    }
    // Fig 6.10: strips parallel to MN have their midpoints on the median LP; the medians meet at G
    function cmTriangle(p, id, label) {
        const W = 560, H = 330, T = p.at, play = T != null, hints = p.hints !== false, k = 165;
        const S = q => [280 + q[0] * k, 296 - q[1] * k], L = [0.1, 1.55], M = [-1.25, 0], N = [1.3, 0];
        const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], P = mid(M, N), Q = mid(L, N), Rr = mid(L, M), G = [(L[0] + M[0] + N[0]) / 3, (L[1] + M[1] + N[1]) / 3];
        const e = n => (!play ? 1 : easeIO(clamp((T - (n - 1) * CM_STEP) / 1.1, 0, 1)));
        let body = part(id, 'lamina', closedPath([S(L), S(M), S(N)], 'var(--fig-cliff, rgba(150,150,160,.18))', 'ink', 2.2));
        let st = '';
        const n = 7;
        for (let i = 1; i <= n; i++) {
            const f = i / (n + 1), a = [L[0] + (M[0] - L[0]) * f, L[1] + (M[1] - L[1]) * f], b = [L[0] + (N[0] - L[0]) * f, L[1] + (N[1] - L[1]) * f];
            if (e(1) > (i - 1) / n) st += ln(...S(a), ...S(b), 'ink', 1.4);
            if (e(2) > (i - 1) / n) st += `<circle cx="${num(S(mid(a, b))[0], 1)}" cy="${num(S(mid(a, b))[1], 1)}" r="3.5" style="fill:var(--fig-v)"/>`;
        }
        body += part(id, 'strips', st);
        let md = '';
        if (e(2) > 0) md += ln(...S(L), ...S([L[0] + (P[0] - L[0]) * e(2), L[1] + (P[1] - L[1]) * e(2)]), 'ink', 1.6, '7 5');
        if (hints && e(3) > 0) md += ln(...S(M), ...S([M[0] + (Q[0] - M[0]) * e(3), M[1] + (Q[1] - M[1]) * e(3)]), 'v', 1.6, '7 5');
        if (hints && e(4) > 0) md += ln(...S(N), ...S([N[0] + (Rr[0] - N[0]) * e(4), N[1] + (Rr[1] - N[1]) * e(4)]), 'v', 1.6, '7 5');
        body += part(id, 'medians', md);
        const dot = q => `<circle cx="${num(S(q)[0], 1)}" cy="${num(S(q)[1], 1)}" r="4" style="fill:var(--ink)"/>`;
        let lb = dot(L) + dot(M) + dot(N) + tx(S(L)[0], S(L)[1] - 10, 'L', { anchor: 'middle', size: 19 }) + tx(S(M)[0] - 10, S(M)[1] + 6, 'M', { anchor: 'end', size: 19 }) + tx(S(N)[0] + 10, S(N)[1] + 6, 'N', { size: 19 });
        if (e(2) >= 1) lb += dot(P) + tx(S(P)[0], S(P)[1] + 24, 'P', { anchor: 'middle', size: 19 });
        if (hints && e(3) >= 1) lb += dot(Q) + tx(S(Q)[0] + 10, S(Q)[1] - 2, 'Q', { size: 19 });
        if (hints && e(4) >= 1) lb += dot(Rr) + tx(S(Rr)[0] - 10, S(Rr)[1] - 2, 'R', { anchor: 'end', size: 19 }) + `<circle cx="${num(S(G)[0], 1)}" cy="${num(S(G)[1], 1)}" r="5" style="fill:var(--paper, #fff);stroke:var(--fig-a)" stroke-width="2.4"/>` + tx(S(G)[0] - 8, S(G)[1] - 8, 'G', { anchor: 'end', size: 19, weight: 700, color: 'a' });
        body += part(id, 'points', lb);
        if (play && T > 0) {
            const caps = ['Cut the lamina into thin strips parallel to MN', 'Each strip balances at its midpoint: they all lie on the median LP', 'Strips parallel to LN: the CM is on the median MQ too', 'and on NR: the CM is G, where the medians meet'];
            const kk = clamp(Math.floor(T / CM_STEP), 0, 3);
            body += tx(W / 2, H + 12, `${kk + 1}. ${caps[kk]}`, { anchor: 'middle', size: 17, color: 'v' });
        }
        return figure(id, W, H + (play ? 22 : 0), body, label, key([['lamina', 'triangular lamina LMN'], ['strips', 'strips parallel to MN and their midpoints'], ['medians', 'medians LP, MQ, NR'], ['points', 'G, where the medians meet']]));
    }
    // Fig 6.11: an L of three unit squares; each square's CM is its centre, and the L's CM is the CM of those points
    function cmLamina(p, id, label) {
        const W = 560, T = p.at, play = T != null && p.build, hints = p.hints !== false, s = cmSolve(p), sq = p.squares || [[0, 0], [1, 0], [0, 1]];
        const xs = sq.flatMap(q => [q[0], q[0] + 1]), ys = sq.flatMap(q => [q[1], q[1] + 1]), k = Math.min(130, 360 / (Math.max(...xs) || 1), 230 / (Math.max(...ys) || 1));
        const S = q => [110 + q[0] * k, 60 + (Math.max(...ys) - q[1]) * k], H = 60 + Math.max(...ys) * k + 60, O = S([0, 0]);
        const shown = play ? clamp(Math.floor(T / CM_STEP) + 1, 1, sq.length + 1) : sq.length + 1;
        let body = part(id, 'axes', arr(id, O[0] - 70, O[1], S([Math.max(...xs), 0])[0] + 70, O[1], 'ink', 1.6) + arr(id, O[0], O[1] + 20, O[0], 30, 'ink', 1.6)
            + tx(S([Math.max(...xs), 0])[0] + 74, O[1] + 6, 'x', { size: 19 }) + tx(O[0] - 8, 38, 'y', { anchor: 'end', size: 19 }));
        let g = '';
        sq.forEach((q, i) => { const a = S([q[0], q[1] + 1]); g += `<rect x="${num(a[0], 1)}" y="${num(a[1], 1)}" width="${num(k, 1)}" height="${num(k, 1)}" style="fill:var(--fig-box, #9CCBEA);fill-opacity:${(p.square_masses || [])[i] > 1 ? 0.6 : 0.25};stroke:var(--ink)" stroke-width="1.6" stroke-dasharray="${i ? '6 4' : 'none'}"/>`; });
        body += part(id, 'squares', g);
        let c = '';
        s.parts.forEach((q, i) => {
            if (i + 1 > shown) return;
            const P = S(q.at);
            c += `<circle cx="${num(P[0], 1)}" cy="${num(P[1], 1)}" r="4.5" style="fill:var(--ink)"/>` + tx(P[0] + 8, P[1] + 6, `C_${i + 1}`, { size: 18 });
        });
        body += part(id, 'parts', c);
        (p.letters || []).forEach(l => { const P = S(l.at); body += tx(P[0] + 6, P[1] - 6, `${l.name}${l.coord ? ` ${l.coord}` : ''}`, { size: 16 }); });
        if (hints && shown > sq.length) {
            const C = S([s.X, s.Y]);
            body += part(id, 'cm', `<circle cx="${num(C[0], 1)}" cy="${num(C[1], 1)}" r="6" style="fill:var(--paper, #fff);stroke:var(--fig-a)" stroke-width="2.6"/>` + tx(C[0] - 10, C[1] - 12, `C (${fmt(s.X)}, ${fmt(s.Y)})`, { anchor: 'end', size: 17, weight: 700, color: 'a' })
                + ((p.square_masses || []).every(m => m === 1) && sq.length === 3 && !p.squares ? ln(O[0], O[1], ...S([1, 1]), 'a', 1.2, '4 4') : ''));
        }
        let h = H;
        if (play) {
            const n = shown;
            body += tx(W / 2, H + 12, n <= sq.length ? `${n}. Square ${n}: its CM C_${n} is at its centre` : `${n}. Put each square’s mass at its centre: the L’s CM is the CM of these points`, { anchor: 'middle', size: 17, color: 'v' });
            h += 22;
        }
        return figure(id, W, h, body, label, key([['squares', 'the lamina as squares'], ['parts', 'centres of the squares'], ['cm', 'centre of mass of the lamina']]));
    }

    /* Fig 6.13  a moving nucleus splits in two: the products fly apart but their CM goes on as before (internal forces only) */
    function splitMotion(p) {
        const m1 = p.m1 || 4, m2 = p.m2 || 1, V = p.frame === 'cm' ? 0 : (p.V != null ? p.V : 1), ang = (p.angle != null ? p.angle : 140) * Math.PI / 180, ub = p.u != null ? p.u : 1.6;
        const u2 = [ub * Math.cos(ang), ub * Math.sin(ang)], u1 = [-m2 / m1 * u2[0], -m2 / m1 * u2[1]];
        return { m1, m2, V, u1, u2, v1: [V + u1[0], u1[1]], v2: [V + u2[0], u2[1]], p_total: [r4(m1 * (V + u1[0]) + m2 * (V + u2[0])), r4(m1 * u1[1] + m2 * u2[1])] };
    }
    reg('split_cm', {
        title: 'A nucleus splits in two: the centre of mass keeps moving as before',
        use_when: 'Conservation of momentum for a system of particles: a radium nucleus (moving, or at rest) decays into radon and an alpha particle; with no external force the CM moves on unchanged (Fig 6.13 a), '
            + 'and in the CM frame the products fly back to back (Fig 6.13 b).',
        params: {
            frame: { type: 'string', enum: ['lab', 'cm', 'both'], desc: 'lab: the nucleus was moving (Fig 6.13 a); cm: seen from the CM, at rest (Fig 6.13 b); both, one above the other' },
            m1: { type: 'number', min: 0.1, desc: 'mass of the heavier product (Rn), default 4 (not to scale: radon is 222/4 times the alpha)' },
            m2: { type: 'number', min: 0.1, desc: 'mass of the lighter product (He), default 1' },
            V: { type: 'number', min: 0, desc: 'lab frame: speed of the nucleus before (and of the CM after), default 1' },
            angle: { type: 'number', desc: 'direction the alpha particle flies off, seen from the CM, degrees from +x (default 140)' },
            u: { type: 'number', min: 0.1, desc: 'speed of the alpha particle seen from the CM (default 1.6)' },
            names: { type: 'object', desc: '{parent, a, b}: default Ra, Rn, He' },
            at: { type: 'number', min: 0, desc: 'time when played: the nucleus moves, splits at 1.4 s' }
        },
        parts: 'parent, products, cm',
        example: { frame: 'lab' },
        animate: { param: 'at', end: () => 3.6, label: 't' },
        compute(p) { const s = splitMotion(p); return { v_heavy: s.v1.map(r4), v_light: s.v2.map(r4), cm_velocity: [s.V, 0], total_momentum_after: s.p_total, total_momentum_before: [r4((s.m1 + s.m2) * s.V), 0] }; },
        readout(p) { const s = splitMotion(p); return [['total momentum before', fmt((s.m1 + s.m2) * s.V)], ['total momentum after (m₁v₁ + m₂v₂)', `${fmt(s.p_total[0])} along x, ${fmt(s.p_total[1])} across`, 'good'], ['CM velocity', fmt(s.V), 'good']]; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            if (p.frame === 'both') {
                const a = embed(this.render(Object.assign({}, p, { frame: 'lab' }), `${id}-l`, 'lab frame'), 0, 0, 560), b = embed(this.render(Object.assign({}, p, { frame: 'cm' }), `${id}-c`, 'CM frame'), 0, a.h, 560);
                return figure(id, 560, a.h + b.h, part(id, 'lab', a.svg) + part(id, 'cm-frame', b.svg), label, key([['lab', 'seen from the lab'], ['cm-frame', 'seen from the CM']]));
            }
            const s = splitMotion(p), nm = Object.assign({ parent: 'Ra', a: 'Rn', b: 'He' }, p.names || {}), T = p.at, W = 560, H = 250, lab = p.frame !== 'cm';
            const t0 = 1.4, D = lab ? [240, 150] : [280, 125], k = lab ? 95 : 52;
            const t = T == null ? null : T - t0;
            let body = '';
            const ballAt = (q, r, c, name, dx, dy, an) => `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="${r}" style="fill:${c};stroke:var(--ink)" stroke-width="1.4"/>` + tx(q[0] + dx, q[1] + dy, name, { anchor: an, size: 18 });
            const at = (v, tt) => [D[0] + v[0] * k * tt, D[1] - v[1] * k * tt];
            if (lab) body += part(id, 'parent', ln(30, D[1], D[0], D[1], 'ink', 1.6) + arr(id, 120, D[1], 160, D[1], 'ink', 1.6));
            if (t == null || t < 0) {
                const q = t == null ? [90, D[1]] : lab ? [D[0] + s.V * k * t, D[1]] : D;
                if (t == null && !lab) body += part(id, 'parent', `<g opacity="0.35">${ballAt(D, 10, 'var(--fig-v)', '', 0, 0, 'start')}</g>` + tx(D[0] + 16, D[1] + 6, `${nm.parent} (before)`, { size: 16, color: 'pencil' }));
                else body += part(id, 'parent', ballAt(q, 10, 'var(--fig-v)', nm.parent, 0, 30, 'middle'));
            }
            const tt = t == null ? 1.25 : Math.max(0, t);
            if (t == null || t >= 0) {
                const A = at(s.v1, tt), B = at(s.v2, tt);
                let g = ln(D[0], D[1], A[0], A[1], 'ink', 1.4) + ln(D[0], D[1], B[0], B[1], 'ink', 1.4);
                const uA = unitTo(D, A), uB = unitTo(D, B);
                if (t == null) g += arr(id, A[0] - uA[0] * 40, A[1] - uA[1] * 40, A[0] - uA[0] * 14, A[1] - uA[1] * 14, 'ink', 1.8) + arr(id, B[0] - uB[0] * 40, B[1] - uB[1] * 40, B[0] - uB[0] * 14, B[1] - uB[1] * 14, 'ink', 1.8);
                g += ballAt(A, 8, 'var(--fig-v)', nm.a, uA[0] >= 0 ? -6 : 6, 26, uA[0] >= 0 ? 'end' : 'start') + ballAt(B, 5, 'var(--amber, #c80)', nm.b, -10, 0, 'end');
                body += part(id, 'products', g);
            }
            // the CM of the two products, worked out from where they are now: it stays on the original line, moving at V
            const tc = t == null ? 1.25 : t, Cq = tc >= 0 ? cmOf([{ m: s.m1, at: at(s.v1, tc) }, { m: s.m2, at: at(s.v2, tc) }]).at : lab ? [D[0] + s.V * k * tc, D[1]] : D;
            let cm = `<path d="M${num(Cq[0] - 7, 1)},${num(Cq[1] - 7, 1)} L${num(Cq[0] + 7, 1)},${num(Cq[1] + 7, 1)} M${num(Cq[0] - 7, 1)},${num(Cq[1] + 7, 1)} L${num(Cq[0] + 7, 1)},${num(Cq[1] - 7, 1)}" style="stroke:var(--fig-a)" stroke-width="2.6"/>`;
            cm += tx(Cq[0], Cq[1] - 14, 'CM', { anchor: 'middle', size: 17, color: 'a' });
            if (lab) cm += ln(D[0], D[1], Math.max(Cq[0], D[0] + 60), D[1], 'a', 1.6, '6 5') + arr(id, Math.max(Cq[0], D[0] + 60), D[1], Math.max(Cq[0], D[0] + 60) + 34, D[1], 'a', 1.6, true);
            body += part(id, 'cm', cm);
            body += tx(W / 2, H - 10, lab ? 'the CM goes on along the same line at the same speed' : 'CM at rest: the products fly apart back to back', { anchor: 'middle', size: 16, color: 'v' });
            return figure(id, W, H, body, label, key([['parent', `${nm.parent} nucleus`], ['products', `${nm.a} and ${nm.b}`], ['cm', 'centre of mass']]));
        }
    });

    /* Fig 6.14  a binary star: the CM moves uniformly; about it the stars go round in circles */
    function binState(p) {
        const m1 = p.m1 || 1, m2 = p.m2 || 1, a = 1, r1 = m2 / (m1 + m2) * a, r2 = m1 / (m1 + m2) * a, w = 1.6, V = p.frame === 'cm' ? 0 : (p.V != null ? p.V : 0.5);
        return { m1, m2, r1, r2, w, V, pos: t => { const c = [V * t, 0], ph = w * t + Math.PI / 2; return { c, s1: [c[0] + r1 * Math.cos(ph), r1 * Math.sin(ph)], s2: [c[0] - r2 * Math.cos(ph), -r2 * Math.sin(ph)] }; } };
    }
    reg('binary_stars', {
        title: 'Binary stars: the CM moves like a free particle; about it the two stars go round in circles',
        use_when: 'Separating the motion of a system into the motion of its CM and motion about the CM: two stars bound by gravity; with no external force the CM moves uniformly (Fig 6.14 a), '
            + 'seen from the CM the stars move in circles, always opposite each other (Fig 6.14 b).',
        params: {
            frame: { type: 'string', enum: ['lab', 'cm', 'both'], desc: 'lab: CM moving (Fig 6.14 a); cm: CM at rest (Fig 6.14 b); both, side by side' },
            m1: { type: 'number', min: 0.1, desc: 'mass of S₁ (default 1)' }, m2: { type: 'number', min: 0.1, desc: 'mass of S₂ (default 1)' },
            V: { type: 'number', min: 0, desc: 'lab: speed of the CM compared with the stars’ speed round it (default 0.5)' },
            at: { type: 'number', min: 0, desc: 'time when played' }
        },
        parts: 'paths, stars, cm',
        example: { frame: 'both' },
        animate: { param: 'at', end: () => 9, label: 't' },
        compute(p) { const s = binState(p); return { r1_over_separation: r4(s.r1), r2_over_separation: r4(s.r2), speed_ratio_v1_over_v2: r4(s.r1 / s.r2), cm_velocity: s.V }; },
        readout(p) { const s = binState(p); return [['r₁ : r₂ (distances from C)', `${fmt(s.r1)} : ${fmt(s.r2)} = m₂ : m₁`], ['the CM', s.V ? 'moves in a straight line at constant speed' : 'stays at rest', 'good']]; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            if (p.frame === 'both') {
                const a = embed(this.render(Object.assign({}, p, { frame: 'lab' }), `${id}-l`, 'CM moving'), 0, 0, 380), b = embed(this.render(Object.assign({}, p, { frame: 'cm' }), `${id}-c`, 'CM at rest'), 390, 0, 170);
                return figure(id, 560, Math.max(a.h, b.h) + 22, part(id, 'lab', a.svg) + part(id, 'cm-frame', b.svg) + tx(190, Math.max(a.h, b.h) + 16, '(a) CM moving', { anchor: 'middle', size: 16 }) + tx(475, Math.max(a.h, b.h) + 16, '(b) CM at rest', { anchor: 'middle', size: 16 }), label, key([['lab', 'CM moving'], ['cm-frame', 'CM at rest']]));
            }
            const s = binState(p), T = p.at, lab = p.frame !== 'cm';
            if (!lab) {
                const W = 260, H = 250, k = 150 / Math.max(s.r1, s.r2) / 2, c = [130, 120], t = T == null ? 0 : T, q = s.pos(t), S = v => [c[0] + v[0] * k, c[1] - v[1] * k];
                let body = part(id, 'paths', `<circle cx="${c[0]}" cy="${c[1]}" r="${num(s.r1 * k, 1)}" style="fill:none;stroke:var(--ink)" stroke-width="1.8"/>` + (Math.abs(s.r1 - s.r2) > 1e-6 ? `<circle cx="${c[0]}" cy="${c[1]}" r="${num(s.r2 * k, 1)}" style="fill:none;stroke:var(--ink)" stroke-width="1.8" stroke-dasharray="6 5"/>` : ''));
                const A = S(q.s1), B = S(q.s2), ph = s.w * t + Math.PI / 2, v1 = [-Math.sin(ph), Math.cos(ph)];
                body += part(id, 'stars', `<circle cx="${num(A[0], 1)}" cy="${num(A[1], 1)}" r="5" style="fill:var(--ink)"/><circle cx="${num(B[0], 1)}" cy="${num(B[1], 1)}" r="5" style="fill:var(--ink)"/>`
                    + arr(id, A[0], A[1], A[0] + v1[0] * 46, A[1] - v1[1] * 46, 'ink', 1.8) + arr(id, B[0], B[1], B[0] - v1[0] * 46 * s.r2 / s.r1, B[1] + v1[1] * 46 * s.r2 / s.r1, 'ink', 1.8)
                    + tx(A[0], A[1] - 12, 'S_1', { anchor: 'middle', size: 18 }) + tx(B[0], B[1] + 26, 'S_2', { anchor: 'middle', size: 18 }) + ln(A[0], A[1], B[0], B[1], 'pencil', 1, '3 4'));
                body += part(id, 'cm', `<circle cx="${c[0]}" cy="${c[1]}" r="4" style="fill:var(--fig-a)"/>` + tx(c[0] + 8, c[1] - 6, 'C', { size: 18, color: 'a' }));
                return figure(id, W, H, body, label, key([['paths', 'circular orbits about C'], ['stars', 'S₁ and S₂, always opposite'], ['cm', 'C at rest']]));
            }
            const W = 560, H = 210, t1 = 9, k = 66, x0 = 50, y0 = 95, S = v => [x0 + v[0] * k, y0 - v[1] * k], t = T == null ? 4.9 : clamp(T, 0, t1);
            const tr = (f, tEnd) => { const o = []; for (let i = 0; i <= 240; i++) { const tt = tEnd * i / 240; o.push(S(s.pos(tt)[f])); } return o; };
            let body = part(id, 'paths', ln(x0 - 20, y0, W - 20, y0, 'ink', 1.4) + arr(id, W - 60, y0, W - 20, y0, 'ink', 1.4) + poly(tr('s1', T == null ? t1 : t), 'ink', 1.6, '5 4') + poly(tr('s2', T == null ? t1 : t), 'ink', 1.8));
            const q = s.pos(t), A = S(q.s1), B = S(q.s2), C = S(q.c);
            const ph = s.w * t + Math.PI / 2, v1 = [s.V - s.r1 * s.w * Math.sin(ph), s.r1 * s.w * Math.cos(ph)];
            body += part(id, 'stars', `<circle cx="${num(A[0], 1)}" cy="${num(A[1], 1)}" r="5" style="fill:var(--ink)"/><circle cx="${num(B[0], 1)}" cy="${num(B[1], 1)}" r="5" style="fill:var(--ink)"/>` + ln(A[0], A[1], B[0], B[1], 'pencil', 1, '3 4')
                + arr(id, A[0], A[1], A[0] + v1[0] * 34, A[1] - v1[1] * 34, 'ink', 1.8) + tx(A[0], A[1] - 12, 'S_1', { anchor: 'middle', size: 18 }) + tx(B[0], B[1] + 26, 'S_2', { anchor: 'middle', size: 18 }));
            body += part(id, 'cm', `<circle cx="${num(C[0], 1)}" cy="${num(C[1], 1)}" r="4" style="fill:var(--fig-a)"/>` + tx(C[0] + 8, C[1] + 20, 'C', { size: 18, color: 'a' }));
            body += tx(W / 2, H - 8, 'S₁ dotted, S₂ solid; C moves uniformly along the line', { anchor: 'middle', size: 16, color: 'v' });
            return figure(id, W, H, body, label, key([['paths', 'trajectories of S₁ (dotted) and S₂ (solid)'], ['stars', 'the stars now'], ['cm', 'their centre of mass C']]));
        }
    });

    /* Figs 6.15, 6.18  vector product c = a × b: right-handed screw, right hand, and the moment of a force τ = r × F */
    const XP_STEP = 1.5;
    function xpVecs(p) {
        const A = p.a != null ? p.a : 1, B = p.b != null ? p.b : 0.85, th = (p.theta != null ? p.theta : 50) * Math.PI / 180, phi = (p.mode === 'torque' ? 12 : 62) * Math.PI / 180;
        // the plane of the two vectors: horizontal (x–y), or for a torque a tilted plane through the y-axis
        const e1 = p.mode === 'torque' ? [0, 1, 0] : [1, 0, 0], e2 = p.mode === 'torque' ? [-0.8, 0, 0.6] : [0, 1, 0];
        const inPlane = (r, q) => [0, 1, 2].map(j => r * (Math.cos(q) * e1[j] + Math.sin(q) * e2[j]));
        const a = inPlane(A, phi), ub = inPlane(1, phi + th), b = ub.map(v => v * B);
        const c = p.reverse ? cross3(b, a) : cross3(a, b);
        return { A, B, th, phi, a, b, c, mag: A * B * Math.sin(th) };
    }
    reg('cross_product', {
        title: 'Vector product c = a × b (right-handed screw, right hand), and torque τ = r × F',
        use_when: 'Vector (cross) product: |a × b| = ab sin θ, perpendicular to the plane of a and b, direction by the right-handed screw or right-hand rule (Fig 6.15); a × b = −b × a; '
            + 'the moment of a force about a point, τ = r × F, τ = rF sin θ = r⊥F, perpendicular to the plane of r and F (Fig 6.18). Play turns the screw or curls the fingers from a to b.',
        params: {
            mode: { type: 'string', enum: ['screw', 'hand', 'plain', 'torque'], desc: 'screw (Fig 6.15 a), hand (Fig 6.15 b), plain: just the three vectors, torque: τ = r × F with r⊥ = r sin θ (Fig 6.18)' },
            a: { type: 'number', min: 0.1, desc: 'magnitude of a (or r), default 1' }, b: { type: 'number', min: 0.1, desc: 'magnitude of b (or F), default 0.85' },
            theta: { type: 'number', min: 0, max: 180, desc: 'angle between them, degrees (default 50)' },
            reverse: { type: 'boolean', desc: 'draw b × a instead: it points the other way' },
            names: { type: 'object', desc: '{a, b, c}: default a, b, c = a × b; torque mode r, F, τ' },
            values: VALUES,
            at: { type: 'number', min: 0, desc: 'time when played' }
        },
        parts: 'axes, a, b, angle, c, screw, hand, perpendicular',
        example: { mode: 'screw' },
        animate: { param: 'at', end: p => (p.mode === 'torque' ? 5 : 4) * XP_STEP + 0.6, label: 't' },
        controls: [{ param: 'theta', label: 'θ', min: 0, max: 180, step: 5, unit: '°' }],
        compute(p) { const v = xpVecs(p); return { a: v.a.map(r4), b: v.b.map(r4), product: v.c.map(r4), magnitude: r4(v.mag), direction: v.mag < 1e-9 ? 'none: the two vectors are parallel' : p.mode === 'torque' ? 'perpendicular to the plane of r and F (right-handed screw from r to F)' : v.c[2] > 0 ? '+z (up, perpendicular to the plane of a and b)' : '−z (down)' }; },
        readout(p) {
            const v = xpVecs(p), n = Object.assign(p.mode === 'torque' ? { a: 'r', b: 'F', c: 'τ' } : { a: 'a', b: 'b', c: 'c' }, p.names || {});
            return [[`|${n.c}| = ${n.a}${n.b} sin θ`, fmt(v.mag), 'good'], ['direction', v.mag < 1e-9 ? 'none (θ = 0° or 180°)' : (v.c[2] > 0 ? 'up: perpendicular to the plane' : 'down: perpendicular to the plane')]].concat(p.mode === 'torque' ? [['r⊥ = r sin θ', fmt(v.A * Math.sin(v.th))]] : [['b × a', 'same size, opposite direction']]);
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const v = xpVecs(p), mode = p.mode || 'screw', T = p.at, play = T != null, W = 560;
            const n = Object.assign(mode === 'torque' ? { a: 'r', b: 'F', c: 'τ' } : { a: 'a', b: 'b', c: p.reverse ? 'c = b × a' : 'c = a × b' }, p.names || {});
            const e = k => (!play ? 1 : easeIO(clamp((T - (k - 1) * XP_STEP) / 1.1, 0, 1)));
            const cz = v.c[2] / (Math.max(v.mag, 1e-9)) * Math.min(1.15, 0.45 + 0.75 * v.mag);   // c drawn to a readable length, up or down
            const sg = v.c[2] < -1e-9 ? -1 : 1, reach = mode === 'plain' ? Math.abs(cz) : 1.42, kk = mode === 'torque' ? 160 : 140;
            const zUp = mode === 'torque' ? 1.3 : sg > 0 ? reach : 0.05, zDn = mode === 'torque' ? 0 : sg < 0 ? reach : 0;
            const O3 = [mode === 'torque' ? 200 : 210, 34 + kk * (zUp + 0.14)], P3 = proj3(O3, kk), O = P3([0, 0, 0]);
            const lab = (q, s, dx, dy, o = {}) => tx(q[0] + dx, q[1] + dy, s, Object.assign({ size: 20, weight: 700 }, o));
            let body = '', H = O3[1] + kk * (mode === 'torque' ? 0.62 : Math.max(0.5, zDn)) + 44;
            if (mode === 'torque') {
                // axes, r from O to P, F at P, the line of F, and the perpendicular from O to it — all in the plane of r and F
                const add = (q, w, f = 1) => q.map((x, j) => x + w[j] * f), mul = (q, f) => q.map(x => x * f);
                body += part(id, 'axes', arr(id, ...P3([0, 0, 0]), ...P3([0, 0, 1.25]), 'ink', 1.4) + arr(id, ...P3([0, -0.25, 0]), ...P3([0, 1.7, 0]), 'ink', 1.4) + arr(id, ...P3([0, 0, 0]), ...P3([1.15, 0, 0]), 'ink', 1.4)
                    + tx(P3([0, 0, 1.25])[0] - 10, P3([0, 0, 1.25])[1] + 6, 'z', { anchor: 'end', size: 18 }) + tx(P3([0, 1.72, 0])[0] + 4, P3([0, 1.72, 0])[1] + 6, 'y', { size: 18 }) + tx(P3([1.2, 0, 0])[0] - 6, P3([1.2, 0, 0])[1] + 10, 'x', { anchor: 'end', size: 18 })
                    + tx(O[0] - 10, O[1] - 6, 'O', { anchor: 'end', size: 19 }));
                const Pp = v.a, Ps = P3(Pp), ub = mul(v.b, 1 / v.B), Fs = P3(add(Pp, v.b, e(2)));
                const foot = add(Pp, ub, -(Pp[0] * ub[0] + Pp[1] * ub[1] + Pp[2] * ub[2])), Fo = P3(foot);
                const e3 = e(3), e4 = e(4);
                if (e3 > 0) body += part(id, 'perpendicular', ln(...Ps, ...P3(mul(Pp, 1 + 0.4 * e3)), 'ink', 1.2, '5 4') + ln(...Ps, ...P3(add(Pp, add(foot, Pp, -1), e3)), 'ink', 1.2, '5 4'));
                if (e4 > 0) body += part(id, 'perpendicular', (e4 >= 1 ? shade([O, Ps, Fo], 'var(--fig-cliff, rgba(150,150,160,.3))') : '') + ln(...O, ...P3(mul(foot, e4)), 'ink', 1.4, '5 4')
                    + (e4 >= 1 ? rightMark(Fo[0], Fo[1], unitTo(Fo, O), unitTo(Fo, Ps), 9, 'ink') + tx((O[0] + Fo[0]) / 2 + 10, (O[1] + Fo[1]) / 2 + 4, 'r sin θ', { size: 17 }) : ''));
                body += part(id, 'a', arr(id, ...O, ...P3(mul(Pp, e(1))), 'ink', 2.6) + (e(1) >= 1 ? lab([(O[0] + Ps[0]) / 2, (O[1] + Ps[1]) / 2], n.a, 0, -10, { anchor: 'middle' }) + tx(Ps[0] - 6, Ps[1] - 10, 'P', { anchor: 'end', size: 19 }) : ''));
                if (e(2) > 0) body += part(id, 'b', arr(id, ...Ps, ...Fs, 'v', 2.6) + (e(2) >= 1 ? lab(Fs, n.b, 8, -2, { color: 'v' }) : ''));
                if (e3 >= 1) {
                    // θ between r (extended beyond P) and F
                    const ext = P3(mul(Pp, 1.4)), a0 = Math.atan2(-(ext[1] - Ps[1]), ext[0] - Ps[0]) * 180 / Math.PI, a1 = Math.atan2(-(Fs[1] - Ps[1]), Fs[0] - Ps[0]) * 180 / Math.PI;
                    body += part(id, 'angle', arc(Ps[0], Ps[1], 26, Math.min(a0, a1), Math.max(a0, a1), 'ink', 1.3) + tx(Ps[0] + 36 * Math.cos((a0 + a1) / 2 * Math.PI / 180) + 2, Ps[1] - 36 * Math.sin((a0 + a1) / 2 * Math.PI / 180) + 6, 'θ', { size: 18 }));
                }
                // τ: perpendicular to the plane of r and F, by the right-handed screw rule
                if (e(5) > 0 && v.mag > 1e-9) { const un = mul(v.c, 1 / v.mag), Ct = P3(mul(un, 1.15 * e(5))); body += part(id, 'c', arr(id, ...O, ...Ct, 'a', 3) + (e(5) >= 1 ? lab(Ct, n.c, -10, 4, { anchor: 'end', color: 'a' }) : '')); }
                if (play && T > 0) { const caps = ['r: from O to the point P where the force acts', 'F at P', 'θ: the angle between r and F', 'r⊥ = r sin θ: the perpendicular from O to the line of F', 'τ = r × F: perpendicular to the plane of r and F, size rF sin θ']; body += tx(W / 2, H + 12, `${clamp(Math.floor(T / XP_STEP), 0, 4) + 1}. ${caps[clamp(Math.floor(T / XP_STEP), 0, 4)]}`, { anchor: 'middle', size: 16, color: 'v' }); H += 20; }
                return figure(id, W, H, body, label, key([['axes', 'axes'], ['a', 'position vector r of P'], ['b', 'force F'], ['angle', 'θ between r and F'], ['perpendicular', 'r sin θ, the perpendicular distance'], ['c', 'τ = r × F']]));
            }
            // a and b in the horizontal plane, c along the vertical through their tails
            const Ta = P3(v.a.map(q => q * e(1))), Tb = P3(v.b.map(q => q * e(2)));
            const turnE = mode === 'plain' ? 1 : e(3);
            // the plane of a and b, lightly shaded
            const pl = [[-0.35, -0.2], [1.25, -0.2], [1.25, 1.35], [-0.35, 1.35]].map(q => P3([q[0], q[1], 0]));
            body += part(id, 'plane', `<path d="M${pl.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:var(--fig-cliff, rgba(150,150,160,.12));stroke:var(--pencil)" stroke-width="1" stroke-dasharray="4 4"/>`);
            // the turn from a to b (always through the smaller angle)
            const ang0 = v.phi, ang1 = v.phi + v.th * (p.reverse ? -1 : 1), from = p.reverse ? v.th + v.phi : v.phi, sweep = (p.reverse ? -1 : 1) * v.th;
            if (mode === 'screw') {
                // the screw stands on the plane, head at O; turning it from a to b drives it along c (the threads creep that way)
                const len = 0.95, nT = 9, creep = turnE * len / nT;
                let s2 = '';
                for (let i = -1; i < nT; i++) {
                    const z0 = 0.12 + i * len / nT + creep, z1 = z0 + len / nT * 0.6;
                    if (z0 < 0.1 || z1 > len + 0.08) continue;
                    const L1 = P3([0, -0.06, sg * z0]), R1 = P3([0, 0.06, sg * z1]); s2 += ln(L1[0], L1[1], R1[0], R1[1], 'ink', 1.6);
                }
                const t1 = P3([0, -0.06, sg * 0.1]), t2 = P3([0, -0.06, sg * (len + 0.1)]), t3 = P3([0, 0.06, sg * (len + 0.1)]), t4 = P3([0, 0.06, sg * 0.1]), tip = P3([0, 0, sg * (len + 0.25)]);
                s2 = `<path d="M${num(t1[0], 1)},${num(t1[1], 1)} L${num(t2[0], 1)},${num(t2[1], 1)} L${num(tip[0], 1)},${num(tip[1], 1)} L${num(t3[0], 1)},${num(t3[1], 1)} L${num(t4[0], 1)},${num(t4[1], 1)} Z" style="fill:var(--fig-cliff, rgba(150,150,160,.45));stroke:var(--ink)" stroke-width="1.6"/>` + s2;
                // the head: a disc in the plane, its slot turning from a towards b
                const head = [];
                for (let i = 0; i < 36; i++) { const q = 2 * Math.PI * i / 36; head.push(P3([0.2 * Math.cos(q), 0.2 * Math.sin(q), 0])); }
                const slot = ang0 + sweep * turnE, q1 = P3([0.2 * Math.cos(slot), 0.2 * Math.sin(slot), 0]), q2 = P3([-0.2 * Math.cos(slot), -0.2 * Math.sin(slot), 0]);
                const turnPts = [];
                for (let i = 0; i <= 20; i++) { const q = ang0 + sweep * i / 20; turnPts.push(P3([0.3 * Math.cos(q), 0.3 * Math.sin(q), 0])); }
                body += part(id, 'screw', closedPath(head, 'var(--fig-cliff, rgba(150,150,160,.7))', 'ink', 1.6) + ln(...q1, ...q2, 'ink', 2.6) + s2
                    + `<path d="M${turnPts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')}" style="fill:none;stroke:var(--amber)" stroke-width="2" marker-end="url(#${id}-amber)"/>`);
            } else if (mode === 'hand') {
                // the fingers curl from a to b round the line of c; the thumb points along c
                let h = '';
                const curl = [];
                for (let f = 0; f < 4; f++) {
                    const z = sg * (0.1 + f * 0.11), r = 0.3, pts = [];
                    for (let i = 0; i <= 24; i++) { const q = from + sweep * turnE * i / 24; pts.push(P3([r * Math.cos(q), r * Math.sin(q), z])); }
                    curl.push(pts);
                }
                // palm behind the fingers, then each finger as a thick rounded stroke
                const palm = [P3([0, -0.14, 0.02 * sg]), P3([0, 0.14, 0.02 * sg]), P3([0, 0.12, sg * 0.5]), P3([0, -0.12, sg * 0.5])];
                h += closedPath(palm, 'var(--fig-skin, #F2D3B5)', 'ink', 1.4);
                curl.forEach(pts => { h += `<path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')}" style="fill:none;stroke:var(--ink)" stroke-width="13" stroke-linecap="round"/><path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')}" style="fill:none;stroke:var(--fig-skin, #F2D3B5)" stroke-width="10" stroke-linecap="round"/>`; });
                const th0 = P3([0, 0, sg * 0.45]), th1 = P3([0, 0, sg * (0.45 + 0.42 * turnE)]);
                h += `<line x1="${num(th0[0], 1)}" y1="${num(th0[1], 1)}" x2="${num(th1[0], 1)}" y2="${num(th1[1], 1)}" style="stroke:var(--ink)" stroke-width="17" stroke-linecap="round"/><line x1="${num(th0[0], 1)}" y1="${num(th0[1], 1)}" x2="${num(th1[0], 1)}" y2="${num(th1[1], 1)}" style="stroke:var(--fig-skin, #F2D3B5)" stroke-width="14" stroke-linecap="round"/>`;
                const lastCurl = curl[3][24];
                body += part(id, 'hand', h + tx(lastCurl[0] - 20, lastCurl[1] - 14, 'fingers curl from a to b', { anchor: 'end', size: 15, color: 'pencil' }) + tx(th1[0] + 16, th1[1] + 8, 'thumb: along c', { size: 15, color: 'pencil' }));
            }
            body += part(id, 'a', arr(id, ...O, ...Ta, 'ink', 2.8) + (e(1) >= 1 ? lab(Ta, n.a, 4, 22) : ''));
            if (e(2) > 0) body += part(id, 'b', arr(id, ...O, ...Tb, 'ink', 2.8) + (e(2) >= 1 ? lab(Tb, n.b, 8, 6) : ''));
            if (e(2) >= 1) {
                const pts = [];
                for (let i = 0; i <= 20; i++) { const q = ang0 + (ang1 - ang0) * i / 20; pts.push(P3([0.3 * Math.cos(q), 0.3 * Math.sin(q), 0])); }
                body += part(id, 'angle', poly(pts, 'ink', 1.3) + tx(pts[10][0] + 4, pts[10][1] + 16, p.values ? `${fmt(v.th * 180 / Math.PI)}°` : 'θ', { size: 18 }));
            }
            const eC = mode === 'plain' ? e(3) : e(4);
            if (eC > 0 && v.mag > 1e-9) {
                const z0 = mode === 'plain' ? 0 : 1.12, z1 = mode === 'plain' ? Math.abs(cz) : 1.42, c0 = P3([0, 0, sg * z0]), c1 = P3([0, 0, sg * (z0 + (z1 - z0) * eC)]);
                body += part(id, 'c', (mode === 'plain' ? '' : ln(...O, ...c0, 'ink', 1.1, '5 4')) + arr(id, ...c0, ...c1, 'a', 3) + (eC >= 1 ? lab(c1, n.c, 12, sg > 0 ? 14 : -4, { color: 'a' }) : ''));
            }
            if (play && T > 0) {
                const caps = mode === 'plain' ? [`${n.a}`, `${n.b}, at θ to ${n.a}`, `${n.c}: perpendicular to both, size ${n.a}${n.b} sin θ`]
                    : [`${n.a}`, `${n.b}, at θ to ${n.a}`, mode === 'screw' ? `Turn the head from ${p.reverse ? 'b to a' : 'a to b'}: the screw advances` : `Curl the fingers from ${p.reverse ? 'b to a' : 'a to b'}`, `${n.c} points the way the ${mode === 'screw' ? 'screw advances' : 'thumb points'}`];
                const kk = clamp(Math.floor(T / XP_STEP), 0, caps.length - 1);
                body += tx(W / 2, H + 12, `${kk + 1}. ${caps[kk]}`, { anchor: 'middle', size: 16, color: 'v' }); H += 20;
            }
            return figure(id, W, H, body, label, key([['a', `vector ${n.a}`], ['b', `vector ${n.b}`], ['angle', 'angle θ'], ['c', n.c], ['screw', 'right-handed screw'], ['hand', 'right hand: fingers and thumb'], ['plane', 'plane of a and b']]));
        }
    });

    /* Fig 6.19  a particle moving in a straight line: its angular momentum about O, l = m v r sin θ, stays the same */
    reg('line_angular_momentum', {
        title: 'Angular momentum of a particle moving in a straight line: l = m v r sin θ is constant',
        use_when: 'Angular momentum l = r × p of a particle about a point O: as it moves uniformly along a line, r and θ change but r sin θ (= OM, the perpendicular distance of the line) does not, so l stays the same (Example 6.5, Fig 6.19).',
        params: {
            d: { type: 'number', min: 0, desc: 'perpendicular distance OM of the line from O, m (default 2)' },
            v: { type: 'number', min: 0.01, desc: 'speed, m/s (default 3)' }, m: { type: 'number', min: 0.001, desc: 'mass, kg (default 1)' },
            x: { type: 'number', desc: 'distance MP on the still figure, m (default 3)' },
            hints: HINTS6,
            at: { type: 'number', min: 0, desc: 'time when played: P moves along the line' }
        },
        parts: 'line, O, r, v, angle, perpendicular',
        example: { d: 2, v: 3, m: 1 },
        animate: { param: 'at', end: () => 5, label: 't' },
        compute(p) { const d = p.d || 2, v = p.v || 3, m = p.m || 1; return { l: r4(m * v * d), r_sin_theta: d, note: 'l = m v r sin θ = m v (OM), the same wherever P is' }; },
        readout(p) {
            const d = p.d || 2, v = p.v || 3, m = p.m || 1, x = p.at == null ? (p.x != null ? p.x : 3) : -1.5 + v * p.at * 0.5, r = Math.hypot(x, d), th = Math.atan2(d, x);
            return p.hints === false ? [] : [['r, θ (change)', `${fmt(r, 'm')}, ${fmt(th * 180 / Math.PI)}°`], ['r sin θ = OM', fmt(d, 'm')], ['l = m v r sin θ', fmt(m * v * d, 'kg m²/s'), 'good']];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const d = p.d || 2, v = p.v || 3, T = p.at, x = T == null ? (p.x != null ? p.x : 3) : -1.5 + v * T * 0.5, k = 230 / Math.max(d, 1) * 0.75, W = 560, H = 300;
            const M = [150, 70], O = [150, 70 + d * k], P = [M[0] + x * k, M[1]];
            let body = part(id, 'line', ln(40, M[1], 520, M[1], 'ink', 1.8) + `<circle cx="${M[0]}" cy="${M[1]}" r="4" style="fill:var(--ink)"/>` + tx(M[0] - 6, M[1] - 10, 'M', { anchor: 'end', size: 19 }));
            body += part(id, 'perpendicular', ln(M[0], M[1], O[0], O[1], 'ink', 1.4, '5 4') + tx(M[0] - 10, (M[1] + O[1]) / 2 + 6, 'r sin θ', { anchor: 'end', size: 18 }));
            body += part(id, 'O', `<circle cx="${O[0]}" cy="${O[1]}" r="4" style="fill:var(--ink)"/>` + tx(O[0] - 8, O[1] + 20, 'O', { anchor: 'end', size: 19 }));
            body += part(id, 'r', ln(O[0], O[1], P[0], P[1], 'ink', 2) + tx((O[0] + P[0]) / 2 + 12, (O[1] + P[1]) / 2 + 6, 'r', { size: 20, weight: 700 }));
            const u = unitTo(O, P);
            body += part(id, 'v', `<circle cx="${num(P[0], 1)}" cy="${num(P[1], 1)}" r="5" style="fill:var(--fig-v)"/>` + arr(id, P[0], P[1], P[0] + 60, P[1], 'v', 2.6) + tx(P[0] + 64, P[1] + 20, 'v', { size: 20, weight: 700, color: 'v' }) + tx(P[0] + 4, P[1] + 24, 'P', { size: 19 }));
            // θ between r and v, at P: r extended beyond P
            const a1 = Math.atan2(-u[1], u[0]) * 180 / Math.PI;
            body += part(id, 'angle', ln(P[0], P[1], P[0] + u[0] * 60, P[1] + u[1] * 60, 'ink', 1.2, '5 4') + arc(P[0], P[1], 26, Math.min(0, a1), Math.max(0, a1), 'ink', 1.3) + tx(P[0] + 34 * Math.cos(a1 / 2 * Math.PI / 180), P[1] - 34 * Math.sin(a1 / 2 * Math.PI / 180) + 6, 'θ', { size: 18 }));
            if (p.hints !== false) body += tx(W / 2, H - 10, `r and θ change, r sin θ = OM does not: l = m v r sin θ stays ${p.m != null || p.v != null ? `${fmt((p.m || 1) * v * d)} kg m²/s` : 'the same'}`, { anchor: 'middle', size: 16, color: 'v' });
            return figure(id, W, H, body, label, key([['line', 'the line of motion'], ['O', 'the point O'], ['r', 'position vector r'], ['v', 'velocity v'], ['angle', 'angle θ between r and v'], ['perpendicular', 'OM = r sin θ']]));
        }
    });

    /* Section 6.7 (presentation tool)  a door seen from above: where and how a push turns it. One story for the whole
       torque lesson: r, θ and F move with sliders or jump with case chips; the push splits into the part along the door
       (pulls the hinge, turns nothing) and the part across it (turns); the line of action and r⊥ are drawn; a small
       τ–θ graph marks where this push sits on the sine curve; the readout writes the answer large. */
    reg('door_torque', {
        title: 'Torque on a door: τ = r F sin θ = r⊥ F, with the push split and its line of action drawn',
        use_when: 'Teaching torque from a door or spanner: the same force turns more at the edge than at the middle, '
            + 'and not at all along the door or at the hinge. Shows F sin θ (turning part), F cos θ (pulls the hinge), r⊥ to the line of action, and τ against θ.',
        params: {
            L: { type: 'number', min: 0.2, max: 3, desc: 'width of the door (hinge to edge), m (default 0.8)' },
            r: { type: 'number', min: 0, desc: 'distance of the push from the hinge, m (default L)' },
            F: { type: 'number', min: 0, max: 40, desc: 'size of the push, N (default 20)' },
            theta: { type: 'number', min: 0, max: 180, desc: 'angle between the door (hinge → push point) and the push, degrees (default 90)' },
            split: { type: 'boolean', desc: 'draw the two parts of the push, F sin θ and F cos θ (default true)' },
            arm: { type: 'boolean', desc: 'draw the line of action and r⊥ from the hinge (default true)' },
            graph: { type: 'boolean', desc: 'draw the small τ–θ graph with this push marked (default true)' },
            hints: HINTS6
        },
        parts: 'hinge, door, r, F, along, across, line, rperp, turn, graph',
        example: { L: 0.8, r: 0.8, F: 20, theta: 90 },
        controls: p => [
            { param: 'r', label: 'push point r (from the hinge)', min: 0, max: p.L || 0.8, step: 0.05, unit: 'm' },
            { param: 'theta', label: 'angle θ (door to push)', min: 0, max: 180, step: 5, unit: '°' },
            { param: 'F', label: 'push F', min: 0, max: 40, step: 1, unit: 'N' }],
        presets: [
            { label: 'Edge, at 90°', values: { r: 0.8, theta: 90 } }, { label: 'Middle, at 90°', values: { r: 0.4, theta: 90 } },
            { label: 'Edge, slanting 30°', values: { r: 0.8, theta: 30 } }, { label: 'Towards the hinge', values: { r: 0.8, theta: 180 } },
            { label: 'At the hinge', values: { r: 0, theta: 90 } }],
        cards: true,
        compute(p) {
            const L = p.L || 0.8, r = p.r != null ? p.r : L, F = p.F != null ? p.F : 20, th = p.theta != null ? p.theta : 90, sn = Math.sin(th * Math.PI / 180);
            return { tau: r4(r * F * sn), F_perp: r4(F * sn), F_along: r4(F * Math.cos(th * Math.PI / 180)), r_perp: r4(r * sn) };
        },
        readout(p) {
            if (p.hints === false) return [];
            const c = this.compute(p), r = p.r != null ? p.r : (p.L || 0.8);
            return [['r (hinge to push)', fmt(r, 'm'), 'green'], ['turning part F sin θ', fmt(c.F_perp, 'N'), 'blue'],
                ['r⊥ = r sin θ', fmt(c.r_perp, 'm'), 'green'], ['torque τ = r F sin θ', fmt(c.tau, 'N m'), 'red']];
        },
        validate(p) { const e = checkParams(this.params, p); if (p.r != null && p.r > (p.L || 0.8) + 1e-9) e.push('r cannot be more than the door width L'); return e; },
        render(p, id, label) {
            const L = p.L || 0.8, r = p.r != null ? p.r : L, F = p.F != null ? p.F : 20, th = p.theta != null ? p.theta : 90, rad = th * Math.PI / 180;
            const sn = Math.sin(rad), cs = Math.cos(rad), tau = r * F * sn, hints = p.hints !== false, graph = p.graph !== false;
            const W = 560, H = graph ? 480 : 290, Hx = 70, Hy = 180, Lp = 300, k = Lp / L, P = [Hx + r * k, Hy], Fp = 4.2 * F, d = [cs, -sn];
            const Q = [P[0] + Fp * d[0], P[1] + Fp * d[1]], yLow = graph ? 335 : 280;
            let body = '';
            // the line of action, both ways, kept inside the scene (behind everything)
            if (p.arm !== false && F > 0) {
                const lim = (q, dd) => { let t = 600; if (dd[0]) t = Math.min(t, ((dd[0] > 0 ? W - 12 : 12) - q[0]) / dd[0]); if (dd[1]) t = Math.min(t, ((dd[1] > 0 ? yLow : 16) - q[1]) / dd[1]); return Math.max(0, t); };
                const t1 = lim(P, d), t0 = lim(P, [-d[0], -d[1]]), lab = [P[0] - Math.min(t0, 150) * d[0], P[1] - Math.min(t0, 150) * d[1]];
                body += part(id, 'line', ln(P[0] - t0 * d[0], P[1] - t0 * d[1], P[0] + t1 * d[0], P[1] + t1 * d[1], 'pencil', 1.2, '3 5')
                    + (t0 > 60 ? tx(lab[0] + 6 * sn, lab[1] + 6 * cs + 16, 'line of action', { size: 15, color: 'pencil', anchor: 'middle', rotate: -th > -90 ? -th : 180 - th }) : ''));
            }
            // the door from above, hinge at the left
            body += part(id, 'door', `<rect x="${Hx}" y="${Hy - 7}" width="${Lp}" height="14" rx="3" style="fill:var(--paper-edge, #E4DDCC);stroke:var(--ink)" stroke-width="2"/>`
);
            body += part(id, 'hinge', `<circle cx="${Hx}" cy="${Hy}" r="9" style="fill:var(--paper);stroke:var(--ink)" stroke-width="2.4"/><circle cx="${Hx}" cy="${Hy}" r="2.5" style="fill:var(--ink)"/>`
                + tx(Hx - 14, Hy + 6, 'hinge', { size: 17, anchor: 'end' }));
            // r along the door
            if (r > 0) body += part(id, 'r', dim(id, Hx, Hy + 26, P[0], Hy + 26, 'green', 1.6) + tx((Hx + P[0]) / 2 + 30, Hy + 48, `r${hints ? ` = ${fmt(r, 'm')}` : ''}`, { size: 18, color: 'green', anchor: 'middle', weight: 700 }));
            // r⊥: from the hinge to the line of action, at right angles
            if (p.arm !== false && F > 0 && r > 0 && sn > 0.02) {
                const t = (Hx - P[0]) * d[0] + (Hy - P[1]) * d[1], foot = [P[0] + t * d[0], P[1] + t * d[1]], u = [(Hx - foot[0]), (Hy - foot[1])], m = Math.hypot(u[0], u[1]) || 1;
                body += part(id, 'rperp', ln(Hx, Hy, foot[0], foot[1], 'green', 2.2, '7 5') + rightMark(foot[0], foot[1], [u[0] / m, u[1] / m], [-d[0], -d[1]], 9, 'green')
                    + tx((Hx + foot[0]) / 2 - 10, (Hy + foot[1]) / 2 - 6, 'r⊥', { size: 19, color: 'green', anchor: 'end', weight: 700 }));
            }
            // the push and its two parts
            body += `<circle cx="${num(P[0], 1)}" cy="${P[1]}" r="5" style="fill:var(--ink)"/>` + tx(P[0] - 6, P[1] - 12, 'P', { size: 17, anchor: 'end' });
            if (F > 0) {
                if (p.split !== false && sn > 0.02 && Math.abs(cs) > 0.02) {
                    body += part(id, 'along', arr(id, P[0], P[1], P[0] + Fp * cs, P[1], 'pencil', 2, true) + tx(Math.min(470, Math.max(90, P[0] + Fp * cs)), P[1] + 22, 'F cos θ: pulls the hinge', { size: 15, color: 'pencil', anchor: 'middle' }));
                    body += part(id, 'across', arr(id, P[0], P[1], P[0], P[1] - Fp * sn, 'v', 2.4, true) + tx(P[0] - 8, P[1] - Fp * sn + 6, 'F sin θ: turns', { size: 15, color: 'v', anchor: 'end' }));
                }
                body += part(id, 'F', arr(id, P[0], P[1], Q[0], Q[1], 'v', 3) + tx(Q[0] + (cs >= 0 && Q[0] < 460 ? 8 : -8), Q[1] - 8, `F${hints ? ` = ${fmt(F, 'N')}` : ''}`, { size: 19, color: 'v', weight: 700, anchor: cs >= 0 && Q[0] < 460 ? 'start' : 'end' }));
                if (th > 2 && th < 178) body += arc(P[0], P[1], 30, 0, th, 'ink', 1.4) + tx(P[0] + 40 * Math.cos(rad / 2), P[1] - 40 * Math.sin(rad / 2) + 6, 'θ', { size: 18 });
            }
            // the turning: an arc at the hinge, as long as the torque is large
            const tmax = L * 40, sweep = tmax ? Math.max(0, tau) / tmax * 150 : 0;
            if (hints) body += part(id, 'turn', sweep > 3
                ? arc(Hx, Hy, 46, 10, 10 + sweep, 'red', 3) + tx(Hx + 4, Hy - 58, `τ = ${fmt(tau, 'N m')}`, { size: 19, color: 'red', weight: 700 })
                : tx(Hx + 4, Hy - 30, 'τ = 0: no turning', { size: 19, color: 'red', weight: 700 }));
            // τ against θ for this r and F: the sine curve, this push marked
            if (p.graph !== false) {
                const ymax = Math.max(1, L * 40), fr = frame({ id, L: 330, R: 500, T: 350, B: 440, x0: 0, x1: 180, y0: 0, y1: ymax, xLabel: '', yLabel: 'τ',
                    xTicks: [0, 90, 180].map(v => ({ at: v, label: `${v}°` })), yTicks: [] });
                let curve = '';
                for (let a = 0; a <= 180; a += 5) curve += `${a ? ' L' : 'M'}${num(fr.X(a), 1)},${num(fr.Y(r * F * Math.sin(a * Math.PI / 180)), 1)}`;
                body += part(id, 'graph', fr.body + tx(540, fr.ax - 8, 'θ', { size: 20, anchor: 'end' }) + `<path d="${curve}" style="fill:none;stroke:var(--red)" stroke-width="2.2"/>`
                    + `<circle cx="${num(fr.X(th), 1)}" cy="${num(fr.Y(tau), 1)}" r="6" style="fill:var(--red)"/>`);
                if (hints) {
                    body += tx(24, 372, 'τ = r × F × sin θ', { size: 20, weight: 700 });
                    body += tx(24, 404, `= ${fmt(r)} × ${fmt(F)} × ${num(sn, 2)}`, { size: 20 });
                    body += tx(24, 438, `= ${fmt(tau, 'N m')}`, { size: 22, color: 'red', weight: 700 });
                }
            }
            return figure(id, W, H, body, label, key([['hinge', 'the hinge (the axis)'], ['door', 'the door'], ['r', 'r, hinge to the push'], ['F', 'the push F'],
                ['along', 'F cos θ, along the door'], ['across', 'F sin θ, across the door'], ['line', 'line of action of F'], ['rperp', 'r⊥, hinge to the line of action'],
                ['turn', 'the turning effect τ'], ['graph', 'τ against θ']]));
        }
    });

    /* Section 6.7 (presentation tool)  several balls moving in straight lines past one point O, in one scene: a path through
       O has r⊥ = 0 and no angular momentum about O; a path that misses O by r⊥ has l = r⊥ p. Plays: the balls move,
       r⊥ stays put. */
    reg('paths_about_point', {
        title: 'Straight paths past a point O: l = r⊥ p, zero when the path goes through O',
        use_when: 'Angular momentum of particles moving in straight lines about a point: compare a path through O with paths that miss it (l = r⊥ p), in one picture.',
        params: {
            m: { type: 'number', min: 0.01, desc: 'mass of each ball, kg (default 2)' },
            v: { type: 'number', min: 0.01, desc: 'speed of each ball, m/s (default 3)' },
            paths: { type: 'array', required: true, desc: '1–3 paths {d (m from O, ≥ 0), label, color (blue|green|red|amber)}' },
            hints: HINTS6,
            at: { type: 'number', min: 0, desc: 'time when played' }
        },
        parts: 'O, path-0, path-1, path-2, rperp',
        example: { m: 2, v: 3, paths: [{ d: 0, label: 'A' }, { d: 4, label: 'B', color: 'green' }] },
        animate: { param: 'at', end: () => 4, label: 't' },
        validate(p) { const e = checkParams(this.params, p); if (!(p.paths || []).length || p.paths.length > 3) e.push('paths: 1 to 3'); (p.paths || []).forEach((q, i) => { if (!(q.d >= 0)) e.push(`paths[${i}].d must be 0 or more`); }); return e; },
        render(p, id, label) {
            const m = p.m || 2, v = p.v || 3, ps = p.paths || [], hints = p.hints !== false, W = 560;
            const dmax = Math.max(1, ...ps.map(q => q.d)), k = 150 / dmax, O = [120, 70 + dmax * k], H = O[1] + 50;
            const x = p.at == null ? 300 : 40 + p.at * 110;
            let body = part(id, 'O', `<circle cx="${O[0]}" cy="${O[1]}" r="5" style="fill:var(--ink)"/>` + tx(O[0] - 10, O[1] + 22, 'O', { size: 20, anchor: 'end' }));
            ps.forEach((q, i) => {
                const y = O[1] - q.d * k, c = q.color || ['blue', 'green', 'red'][i] || 'blue', l = m * v * q.d;
                let g = ln(20, y, 540, y, c, 1.6, '2 6') + `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="9" style="fill:${cvar(c)}"/>` + arr(id, x + 12, y, x + 62, y, c, 2.6)
                    + tx(30, y - 10, q.label || String.fromCharCode(65 + i), { size: 20, color: c, weight: 700 });
                if (hints) g += tx(540, y - 10, q.d ? `l = ${fmt(q.d)} × ${fmt(m * v)} = ${fmt(l)}` : 'through O: l = 0', { size: 17, color: c, anchor: 'end', weight: 700 });
                if (q.d > 0) g += part(id, 'rperp', ln(O[0], O[1], O[0], y, c, 2, '6 4') + rightMark(O[0], y, [0, 1], [1, 0], 9, c) + tx(O[0] - 8, (O[1] + y) / 2 + 6, `r⊥ = ${fmt(q.d, 'm')}`, { size: 17, color: c, anchor: 'end' }));
                body += part(id, `path-${i}`, g);
            });
            return figure(id, W, H, body, label, key(ps.map((q, i) => [`path-${i}`, `path ${q.label || i + 1}`]).concat([['O', 'the point O'], ['rperp', 'r⊥, O to a path']])));
        }
    });

    /* Figs 6.20–6.23, 6.26, 6.27, 6.33  a rigid rod (or bar, needle, ladder, lid) and the forces on it: net force and net torque.
       The net force is added by fbdSolve (vector_diagram's sum); torques are r × F about the pivot. Unknown forces can be solved for. */
    function rodSolve(p) {
        const L = p.length || 1, ang = p.angle || 0, ra = ang * Math.PI / 180, u = [Math.cos(ra), Math.sin(ra)];
        const pts = { A: 0, B: L };
        (p.points || []).forEach(q => { pts[q.name] = q.at; });
        const posOf = (ref, where) => { const s = typeof ref === 'number' ? ref : pts[ref]; if (s == null) throw new Error(`${where}: "${ref}" is not a distance along the rod or a point name`); return [u[0] * s, u[1] * s]; };
        const real = (p.forces || []).filter(f => !f.sum), solveFor = p.solve || [];
        // directions first (fbdSolve reads dir words relative to the rod: normal = perpendicular to it), then the known sizes
        const dirs = fbdSolve({ forces: real.map(f => Object.assign({}, f, { mag: 1 })), surface: { angle: ang } }).forces.map(f => f.angle_deg);
        let mags = real.map(f => (solveFor.includes(f.name || f.label) ? null : (typeof f.mag === 'number' ? f.mag : null)));
        const piv = posOf(p.pivot != null ? p.pivot : ((p.supports || [])[0] ? p.supports[0].at : 'A'), 'pivot');
        const rOf = real.map((f, i) => { const q = posOf(f.at, `forces[${i}]`); return [q[0] - piv[0], q[1] - piv[1]]; });
        const dv = dirs.map(a => [Math.cos(a * Math.PI / 180), Math.sin(a * Math.PI / 180)]);
        let solved = null;
        if (solveFor.length) {
            // equilibrium: ΣFx = 0, ΣFy = 0, Στ = 0, linear in the unknown sizes (least squares, then checked)
            const idx = real.map((f, i) => (solveFor.includes(f.name || f.label) ? i : -1)).filter(i => i >= 0);
            const rows = [[], [], []], rhs = [0, 0, 0];
            real.forEach((f, i) => { if (idx.includes(i) || mags[i] == null) return; rhs[0] -= mags[i] * dv[i][0]; rhs[1] -= mags[i] * dv[i][1]; rhs[2] -= mags[i] * torqueZ(rOf[i], dv[i]); });
            idx.forEach(i => { rows[0].push(dv[i][0]); rows[1].push(dv[i][1]); rows[2].push(torqueZ(rOf[i], dv[i])); });
            const n = idx.length, AtA = Array.from({ length: n }, (_, a) => Array.from({ length: n }, (_, b) => rows.reduce((s, r) => s + r[a] * r[b], 0))), Atb = Array.from({ length: n }, (_, a) => rows.reduce((s, r, j) => s + r[a] * rhs[j], 0));
            // Gauss–Jordan
            const Mx = AtA.map((r, i) => r.concat([Atb[i]]));
            for (let c = 0; c < n; c++) {
                let piv2 = c; for (let r = c + 1; r < n; r++) if (Math.abs(Mx[r][c]) > Math.abs(Mx[piv2][c])) piv2 = r;
                [Mx[c], Mx[piv2]] = [Mx[piv2], Mx[c]];
                if (Math.abs(Mx[c][c]) < 1e-12) throw new Error('solve: these unknown forces cannot be found from equilibrium (choose different ones)');
                for (let r = 0; r < n; r++) if (r !== c) { const f = Mx[r][c] / Mx[c][c]; for (let k = c; k <= n; k++) Mx[r][k] -= f * Mx[c][k]; }
            }
            solved = {};
            idx.forEach((i, j) => { const val = Mx[j][n] / Mx[j][j]; mags[i] = val; solved[real[i].name || real[i].label] = r4(val); });
        }
        const forces = real.map((f, i) => ({ name: f.name || f.label, label: f.label != null ? f.label : f.name, at: f.at, mag: mags[i] == null ? null : r4(mags[i]), angle_deg: r4(((dirs[i] % 360) + 360) % 360), r: rOf[i].map(r4),
            torque: mags[i] == null ? null : r4(mags[i] * torqueZ(rOf[i], dv[i])) }));
        const known = forces.filter(f => f.mag != null);
        // the net force: added by the free-body tool (one place for vector sums)
        const fb = fbdSolve({ forces: known.map(f => ({ name: f.name, mag: Math.abs(f.mag), angle: f.mag < 0 ? f.angle_deg + 180 : f.angle_deg })) });
        const tauSum = known.reduce((s, f) => s + f.torque, 0), tauBig = Math.max(1e-9, ...known.map(f => Math.abs(f.torque)));
        const rotEq = Math.abs(tauSum) < 1e-3 * tauBig || known.every(f => Math.abs(f.torque) < 1e-9);
        // torque about the middle of the rod too (how a free rod turns)
        const mid = [u[0] * L / 2 - piv[0], u[1] * L / 2 - piv[1]], tauMid = known.reduce((s, f, i) => { const fi = forces.indexOf(f), q = [rOf[fi][0] - mid[0], rOf[fi][1] - mid[1]]; return s + f.mag * torqueZ(q, dv[fi]); }, 0);
        const resultants = (p.forces || []).filter(f => f.sum).map(f => {
            const parts = f.sum.map(nm => forces.find(q => q.name === nm));
            if (parts.some(q => !q || q.mag == null)) return { name: f.name || f.label, label: f.label || f.name, at: f.at, mag: null, angle_deg: null };
            const t = vdResolve({ vectors: parts.map((q, i) => ({ name: `s${i}`, mag: Math.abs(q.mag), angle: q.mag < 0 ? q.angle_deg + 180 : q.angle_deg })).concat([{ name: 'R', sum: parts.map((q, i) => `s${i}`) }]) }).table.find(q => q.name === 'R');
            return { name: f.name || f.label, label: f.label || f.name, at: f.at != null ? f.at : parts[0].at, mag: t.mag, angle_deg: r4(((t.angle_deg % 360) + 360) % 360), sum: f.sum };
        });
        return { L, ang, u, pts, piv, forces, resultants, net_force: fb.net, translational_equilibrium: fb.equilibrium, net_torque: r4(rotEq ? 0 : tauSum), rotational_equilibrium: rotEq, torque_about_middle: r4(tauMid), solved };
    }
    const ROD_STEP = 1.4;
    reg('rod_forces', {
        title: 'Forces on a rigid rod: couples, levers, supports, ladders — net force and net torque',
        use_when: 'Equilibrium of a rigid body: ΣF = 0 and Στ = 0. Two equal parallel forces (no rotation, Fig 6.20 a); a couple (rotation without translation, Fig 6.20 b, 6.21); '
            + 'the principle of moments for a lever d₁F₁ = d₂F₂ (Fig 6.23); reactions of knife-edge supports (Fig 6.26); a ladder against a wall (Fig 6.27); a bar hung by two strings (Fig 6.33). '
            + 'The tool adds the forces, takes moments about the pivot, and can solve for unknown forces.',
        params: {
            length: { type: 'number', min: 0.01, desc: 'length of the rod AB, m (default 1)' },
            angle: { type: 'number', min: -89, max: 89, desc: 'tilt of the rod, degrees anticlockwise from +x (default 0)' },
            body: { type: 'string', enum: ['rod', 'bar', 'needle', 'ladder', 'lid'], desc: 'how it is drawn (default rod; needle = compass needle on a pivot, lid = a jar lid seen from the side, the rod is its diameter)' },
            ends: { type: 'array', desc: 'names of the two ends (default ["A", "B"]; [] for none)' },
            points: { type: 'array', desc: 'named points on the rod {name, at (m from A), side (above|below)}' },
            forces: { type: 'array', required: true, desc: 'each {label, name, at (m from A or a point name), mag, angle (degrees from +x) OR dir (up|down|left|right|normal = perpendicular to the rod, upwards|into), '
                + 'value, unknown, color, from_below (draw the arrow ending at the point, a push from underneath), arc (true/false: draw its turning sense)} — or {label, sum: [names], at}: a resultant of earlier forces, drawn dashed (not added again)' },
            supports: { type: 'array', desc: '{at, kind (knife|fulcrum|pivot|stand)} drawn under the rod' },
            strings: { type: 'array', desc: '{at, angle (degrees from the vertical; + leans right going up), length (m, default 0.9 × rod), label}: a string from the point up to a wall or ceiling; angle marked at the wall' },
            walls: { type: 'object', desc: '{floor (true: ground through A), wall_x (m: a vertical wall at this x, for a ladder), sides (true: walls at the tops of the strings)}' },
            dims: { type: 'array', desc: '{from, to (m along the rod, point names, or [x, y] in m), label, offset (px, + above)}' },
            pivot: { type: 'string|number', desc: 'point (name, or a number of m from A) about which moments are taken (default the first support, else A)' },
            solve: { type: 'array', desc: 'names of forces whose sizes are unknown: found from ΣF = 0 and Στ = 0 (up to 3)' },
            net: { type: 'boolean', desc: 'write the net force and net torque under the drawing' },
            move: { type: 'boolean', desc: 'Play: an unbalanced rod moves — tips about its support, or slides and turns if it is free' },
            build: { type: 'boolean', desc: 'Play draws the forces one at a time' },
            values: { type: 'boolean', desc: 'write every known size on its label' }, unit: { type: 'string', desc: 'force unit (default N)' },
            hints: { type: 'boolean', desc: 'false: no solved sizes, no net force/torque (for questions)' },
            at: { type: 'number', min: 0, desc: 'time when played' }
        },
        parts: 'rod, supports, strings, walls, force-<name>, dims, net',
        example: { length: 2, points: [{ name: 'C', at: 1 }], forces: [{ label: 'F', at: 'A', mag: 10, dir: 'down' }, { label: 'F', name: 'F2', at: 'B', mag: 10, dir: 'up' }], pivot: 'C', net: true, move: true },
        compute(p) { const s = rodSolve(p); return { forces: s.forces.map(f => ({ name: f.name, mag: f.mag, angle_deg: f.angle_deg, torque_about_pivot: f.torque })), resultants: s.resultants, net_force: s.net_force, net_torque: s.net_torque,
            equilibrium: s.translational_equilibrium && s.rotational_equilibrium, translational_equilibrium: s.translational_equilibrium, rotational_equilibrium: s.rotational_equilibrium, ...(s.solved ? { solved: s.solved } : {}) }; },
        readout(p) {
            let s;
            try { s = rodSolve(p); } catch (e) { return []; }
            if (p.hints === false) return [];
            const u = p.unit || 'N', rows = [];
            if (s.solved) Object.entries(s.solved).forEach(([k, v]) => rows.push([k, fmt(v, u), 'good']));
            s.resultants.filter(r => r.mag != null).forEach(r => rows.push([`${r.label} = ${r.sum.join(' + ')}`, `${fmt(r.mag, u)} at ${fmt(r.angle_deg)}°`]));
            const held = (p.supports || []).some(q => q.kind !== 'stand') || (p.strings || []).length;
            rows.push(['net force ΣF', s.translational_equilibrium ? '0' : `${fmt(s.net_force.mag, u)} at ${fmt(s.net_force.angle_deg)}°${held ? ' (the support pushes back)' : ''}`, s.translational_equilibrium ? 'good' : held ? 'note' : 'bad']);
            rows.push([`net torque Στ about ${p.pivot != null ? p.pivot : 'the pivot'}`, s.rotational_equilibrium ? '0' : `${fmt(Math.abs(s.net_torque), `${u} m`)} ${s.net_torque > 0 ? 'anticlockwise' : 'clockwise'}`, s.rotational_equilibrium ? 'good' : 'bad']);
            return rows;
        },
        animate: { param: 'at', end: p => (p.build ? (p.forces || []).length * ROD_STEP : 0) + (p.move ? 3 : 0) + 0.4, label: 't' },
        validate(p) { const e = checkParams(this.params, p); if (!e.length) { try { rodSolve(p); } catch (x) { e.push(x.message); } } return e; },
        render(p, id, label) { return rodRender(p, id, label); }
    });
    function rodRender(p, id, label) {
        const s = rodSolve(p), T = p.at, play = T != null, hints = p.hints !== false, unit = p.unit || 'N', kind = p.body || 'rod';
        const nF = (p.forces || []).length, buildEnd = p.build ? nF * ROD_STEP : 0;
        const fe = i => (!play || !p.build ? 1 : easeIO(clamp((T - i * ROD_STEP) / 1.0, 0, 1)));
        // motion when played: tips about a support (to 14° at most), or a free rod slides along the net force and turns
        let tilt = 0, shift = [0, 0];
        if (play && p.move && T > buildEnd) {
            const tm = Math.min(T - buildEnd, 3), Fb = Math.max(1e-9, ...s.forces.filter(f => f.mag != null).map(f => Math.abs(f.mag))), Lb = s.L;
            const pivoted = (p.supports || []).some(q => q.kind !== 'stand') || (p.strings || []).length;
            if (pivoted) { if (!s.rotational_equilibrium) tilt = Math.sign(s.net_torque) * Math.min(14, 9 * Math.abs(s.net_torque) / (Fb * Lb) * tm * tm); }
            else {
                if (!s.translational_equilibrium) { const a = s.net_force.mag / Fb * 14; shift = [a * tm * tm * Math.cos(s.net_force.angle_deg * Math.PI / 180), a * tm * tm * Math.sin(s.net_force.angle_deg * Math.PI / 180)]; }
                if (Math.abs(s.torque_about_middle) > 1e-6 * Fb * Lb) tilt = Math.sign(s.torque_about_middle) * Math.min(160, 22 * Math.abs(s.torque_about_middle) / (Fb * Lb) * tm * tm);
            }
        }
        const free = !((p.supports || []).some(q => q.kind !== 'stand') || (p.strings || []).length);
        const turnAbout = free ? [s.u[0] * s.L / 2, s.u[1] * s.L / 2] : s.piv;
        const moveP = q => { const r = rot2([q[0] - turnAbout[0], q[1] - turnAbout[1]], tilt * Math.PI / 180); return [turnAbout[0] + r[0] + shift[0] * s.L / 10, turnAbout[1] + r[1] + shift[1] * s.L / 10]; };
        const at = ref => { const d = typeof ref === 'number' ? ref : s.pts[ref]; return [s.u[0] * d, s.u[1] * d]; };
        // force arrows to scale: the biggest 110 px
        const all = s.forces.concat(s.resultants), big = Math.max(1e-9, ...all.filter(f => f.mag != null).map(f => Math.abs(f.mag)));
        // fit: the rod, string tops, walls, and room for the arrows
        const strTop = (p.strings || []).map(q => { const a = (q.angle || 0) * Math.PI / 180, l = q.length || s.L * 0.9, b = at(q.at); return [b[0] + l * Math.sin(a), b[1] + l * Math.cos(a)]; });
        const box = [at('A'), at('B')].concat(strTop);
        if (p.walls && p.walls.wall_x != null) box.push([p.walls.wall_x, 0]);
        (p.dims || []).forEach(d => [d.from, d.to].forEach(r => { if (Array.isArray(r)) box.push(r); }));
        const W = 560, xs = box.map(q => q[0]), ys = box.map(q => q[1]), xr = Math.max(...xs) - Math.min(...xs), yr = Math.max(...ys) - Math.min(...ys);
        const kf = Math.min(xr > 1e-9 ? 330 / xr : 1e9, yr > 1e-9 ? (yr > 2 * xr ? 310 : 250) / yr : 1e9, (kind === 'lid' ? 190 : 380) / s.L), x0f = (W - xr * kf) / 2, y0f = kind === 'lid' ? 40 + kf * s.L / 2 : 70;
        const fb = { k: kf, S: q => [x0f + (q[0] - Math.min(...xs)) * kf, y0f + (Math.max(...ys) - q[1]) * kf] };
        const kpx = fb.k, flen = f => (f.mag == null ? 70 : Math.max(36, 105 * Math.abs(f.mag) / big));
        // where every arrow ends, to size the figure
        const ext = [];
        all.forEach(f => {
            if (f.angle_deg == null) return;
            const src = (p.forces || []).find(q => (q.name || q.label) === f.name) || {}, sg = (f.mag != null && f.mag < 0 ? -1 : 1) * (src.from_below ? -1 : 1);
            const P = fb.S(at(f.at)), d = [Math.cos(f.angle_deg * Math.PI / 180), -Math.sin(f.angle_deg * Math.PI / 180)];
            // a free rod may turn right over when played: leave room on both sides
            ext.push([P[1] + sg * d[1] * (flen(f) + 28), p.move && !((p.supports || []).some(q => q.kind !== 'stand') || (p.strings || []).length) ? P[1] - sg * d[1] * (flen(f) + 28) : P[1]]);
        });
        // a rod that tips about its support when played (up to 14°) needs a little more room above and below
        const tipRoom = p.move && !free ? 0.25 * s.L * kpx : 0;
        const top = Math.min(fb.S(at('A'))[1], fb.S(at('B'))[1], ...ext.flat(), ...strTop.map(q => fb.S(q)[1])) - 30 - tipRoom, dy = top < 10 ? 10 - top : 0;
        const S = q => { const r = fb.S(moveP(q)); return [r[0], r[1] + dy]; }, Sfix = q => { const r = fb.S(q); return [r[0], r[1] + dy]; };
        let H = Math.max(fb.S(at('A'))[1], fb.S(at('B'))[1], ...ext.flat()) + dy + 40 + tipRoom;
        let body = '';
        // floor and wall (ladder), walls for strings
        if (p.walls) {
            let w = '';
            if (p.walls.floor) { const y = Sfix([0, 0])[1]; w += ground(Math.min(Sfix(at('A'))[0], Sfix(at('B'))[0]) - 60, (p.walls.wall_x != null ? Sfix([p.walls.wall_x, 0])[0] : Sfix(at('B'))[0] + 60), y); }
            if (p.walls.wall_x != null) { const xw = Sfix([p.walls.wall_x, 0])[0], yb = Sfix([0, 0])[1]; w += `<g transform="translate(${num(2 * xw, 1)} 0) scale(-1 1)">${wall(xw, Sfix(at('B'))[1] - 40, yb)}</g>`; }
            if (p.walls.sides && strTop.length) strTop.forEach((q, i) => { const Q = Sfix(q), left = q[0] < s.L / 2, y1 = Q[1] - 50, y2 = Sfix(at('A'))[1] + 70; w += left ? wall(Q[0], y1, y2) : `<g transform="translate(${num(2 * Q[0], 1)} 0) scale(-1 1)">${wall(Q[0], y1, y2)}</g>`; });
            body += part(id, 'walls', w);
        }
        (p.strings || []).forEach((q, i) => {
            const B0 = S(at(q.at)), Tp = Sfix(strTop[i]), a = q.angle || 0;
            let g = ln(B0[0], B0[1], Tp[0], Tp[1], 'ink', 1.6);
            // the angle between the string and the vertical, at the top
            const a0 = 270, a1 = 270 + (a > 0 ? -1 : 1) * Math.abs(a);
            g += arc(Tp[0], Tp[1], 30, Math.min(a0, a1), Math.max(a0, a1), 'ink', 1.2) + tx(Tp[0] + (a > 0 ? -1 : 1) * 10, Tp[1] + 48, q.label || `${fmt(Math.abs(a))}°`, { anchor: a > 0 ? 'end' : 'start', size: 17 });
            body += part(id, 'strings', g);
        });
        // the body
        const A = S(at('A')), B = S(at('B')), ud = unitTo(A, B), nd = [ud[1], -ud[0]];   // nd: perpendicular, pointing up the page
        let g = '';
        if (kind === 'lid') {
            // the lid seen from above: the rod is a diameter; fingers push along the rim at its two ends
            const c = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], R = Math.hypot(B[0] - A[0], B[1] - A[1]) / 2;
            g += `<circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="${num(R + 8, 1)}" style="fill:var(--fig-cliff, rgba(150,150,160,.55));stroke:var(--ink)" stroke-width="2"/>`
                + `<circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="${num(R - 6, 1)}" style="fill:var(--fig-cliff, rgba(150,150,160,.3));stroke:var(--ink)" stroke-width="1.2"/>`;
            for (let i = 0; i < 48; i++) { const a = 2 * Math.PI * i / 48; g += ln(c[0] + (R + 2) * Math.cos(a), c[1] + (R + 2) * Math.sin(a), c[0] + (R + 8) * Math.cos(a), c[1] + (R + 8) * Math.sin(a), 'ink', 1); }
            g += ln(A[0], A[1], B[0], B[1], 'pencil', 1.2, '5 4') + `<circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="3" style="fill:var(--ink)"/>`
                + turnArrow(id, c[0], c[1], R * 0.45, R * 0.45, 210, 330, 'ink', 1.8)
                + [A, B].map(q => `<ellipse cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" rx="9" ry="13" style="fill:var(--fig-skin, #F2D3B5);stroke:var(--ink)" stroke-width="1.4"/>`).join('')
                + tx(c[0], c[1] + R + 34, 'seen from above', { anchor: 'middle', size: 15, color: 'pencil' });
            H = Math.max(H, c[1] + R + 44);
        } else if (kind === 'needle') {
            const c = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], w = 10;
            g += `<path d="M${num(A[0], 1)},${num(A[1], 1)} L${num(c[0] + nd[0] * w, 1)},${num(c[1] + nd[1] * w, 1)} L${num(B[0], 1)},${num(B[1], 1)} L${num(c[0] - nd[0] * w, 1)},${num(c[1] - nd[1] * w, 1)} Z" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="2"/>`
                + `<path d="M${num(c[0] + nd[0] * w, 1)},${num(c[1] + nd[1] * w, 1)} L${num(B[0], 1)},${num(B[1], 1)} L${num(c[0] - nd[0] * w, 1)},${num(c[1] - nd[1] * w, 1)} Z" style="fill:var(--fig-a);opacity:.55"/>`
                + tx(A[0] + ud[0] * 46, A[1] + ud[1] * 46 + 6, 'S', { anchor: 'middle', size: 19 }) + tx(B[0] - ud[0] * 46, B[1] - ud[1] * 46 + 6, 'N', { anchor: 'middle', size: 19 })
                + `<circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="4" style="fill:var(--ink)"/>`;
        } else if (kind === 'ladder') {
            g += ln(A[0], A[1], B[0], B[1], 'ink', 3);
            for (let i = 1; i < 10; i++) { const q = [A[0] + (B[0] - A[0]) * i / 10, A[1] + (B[1] - A[1]) * i / 10]; g += ln(q[0] - nd[0] * 5, q[1] - nd[1] * 5, q[0] + nd[0] * 5, q[1] + nd[1] * 5, 'ink', 1.2); }
        } else {
            const hw = kind === 'bar' ? 7 : 5, c = [[A[0] + nd[0] * hw, A[1] + nd[1] * hw], [B[0] + nd[0] * hw, B[1] + nd[1] * hw], [B[0] - nd[0] * hw, B[1] - nd[1] * hw], [A[0] - nd[0] * hw, A[1] - nd[1] * hw]];
            g += closedPath(c, kind === 'bar' ? 'var(--paper, #fff)' : 'var(--fig-cliff, rgba(120,120,130,.8))', 'ink', kind === 'bar' ? 1.8 : 1.2);
        }
        body += part(id, 'rod', g);
        (p.supports || []).forEach(q => {
            const P = Sfix(at(q.at)), k = q.kind || 'knife';
            if (k === 'stand') body += part(id, 'supports', `<rect x="${num(P[0] - 9, 1)}" y="${num(P[1] + 8, 1)}" width="18" height="120" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="1.8"/><ellipse cx="${num(P[0], 1)}" cy="${num(P[1] + 130, 1)}" rx="38" ry="9" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:var(--ink)" stroke-width="1.8"/>`);
            else if (k === 'pivot') body += part(id, 'supports', `<circle cx="${num(P[0], 1)}" cy="${num(P[1], 1)}" r="6" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="2"/>`);
            else { const sz = k === 'fulcrum' ? 18 : 12, y = P[1] + (kind === 'bar' ? 7 : 5); body += part(id, 'supports', `<path d="M${num(P[0], 1)},${num(y, 1)} l${-sz * 0.6},${sz} l${sz * 1.2},0 z" style="fill:var(--ink)"/>`); }
            if (k === 'stand') H = Math.max(H, P[1] + 150);
        });
        // names along the rod
        const ends = p.ends || ['A', 'B'];
        if (ends[0] && kind !== 'lid') body += tx(A[0] - ud[0] * 14 - (Math.abs(ud[0]) > 0.5 ? 4 : 12), A[1] - ud[1] * 14 + 6, ends[0], { anchor: 'end', size: 19 });
        if (ends[1] && kind !== 'lid') body += tx(B[0] + ud[0] * 14 + (Math.abs(ud[0]) > 0.5 ? 4 : 10), B[1] + ud[1] * 14 + 6, ends[1], { size: 19 });
        (p.points || []).forEach(q => { const P = S(at(q.at)), below = q.side === 'below'; body += `<circle cx="${num(P[0], 1)}" cy="${num(P[1], 1)}" r="3.5" style="fill:var(--ink)"/>` + tx(P[0] + nd[0] * (below ? -22 : 14) + 6, P[1] + nd[1] * (below ? -22 : 14) + 6, q.name, { size: 18 }); });
        // forces (and resultants, dashed)
        const taken = [];
        for (let i = 0; i <= 20; i++) { const q = [A[0] + (B[0] - A[0]) * i / 20, A[1] + (B[1] - A[1]) * i / 20]; taken.push([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5]); }
        if (p.walls && p.walls.floor) { const y = Sfix([0, 0])[1]; taken.push([0, y - 2, W, y + 12]); }
        if (p.walls && p.walls.wall_x != null) { const xw = Sfix([p.walls.wall_x, 0])[0]; taken.push([xw - 2, 0, xw + 12, 2000]); }
        const ov = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
        const place = (tip, d, text) => {
            const w = plainLen0(text) * 19 * 0.45 + 4, cands = [[d[0] * 14, d[1] * 14 + 6], [-d[1] * 14 + 4, d[0] * 14 + 6], [d[1] * 14 - 4, -d[0] * 14 + 6], [d[0] * 30, d[1] * 30 + 6], [8, 30], [-8, 30], [8, -14], [-8, -14]];
            let best = null;
            cands.forEach((o, i) => { const x = tip[0] + o[0], y = tip[1] + o[1], an = Math.abs(o[0]) < 6 ? 'middle' : o[0] > 0 ? 'start' : 'end', x0 = an === 'end' ? x - w : an === 'middle' ? x - w / 2 : x, bx = [x0, y - 15, x0 + w, y + 4];
                const sc = taken.reduce((c, t) => c + ov(bx, t), 0) * 10 + i * 25 + (bx[0] < 2 || bx[2] > W - 2 ? 3000 : 0); if (!best || sc < best.sc) best = { x, y, an, bx, sc }; });
            taken.push(best.bx);
            return best;
        };
        const nameOf = f => (f.mag != null && ((p.values && !(p.forces.find(q => (q.name || q.label) === f.name) || {}).unknown) || (s.solved && s.solved[f.name] != null && hints)) ? `${f.label} = ${fmt(Math.abs(f.mag), unit)}` : f.label);
        all.forEach((f, i) => {
            const isRes = i >= s.forces.length, e = isRes ? (play && p.build ? (T >= buildEnd ? 1 : 0) : 1) : fe(i);
            if (e <= 0 || f.angle_deg == null) return;
            const src = (p.forces || []).find(q => (q.name || q.label) === f.name) || {}, P = S(at(f.at)), a = (f.angle_deg + tilt * (free || !isRes ? 1 : 1)) * Math.PI / 180, dneg = f.mag != null && f.mag < 0 ? -1 : 1;
            const d = [Math.cos(a) * dneg, -Math.sin(a) * dneg], L = flen(f) * e, col = src.color || (isRes ? 'pencil' : 'ink');
            const t0 = src.from_below ? [P[0] - d[0] * L, P[1] - d[1] * L] : P, t1 = src.from_below ? P : [P[0] + d[0] * L, P[1] + d[1] * L];
            let h = arr(id, t0[0], t0[1], t1[0], t1[1], col, isRes ? 1.8 : 2.4, isRes);
            if (e >= 1) {
                const tip = src.from_below ? t0 : t1, lb = place(tip, src.from_below ? [-d[0], -d[1]] : d, nameOf(f));
                h += tx(lb.x, lb.y, nameOf(f), { anchor: lb.an, size: 19, weight: 700, color: col });
                // its turning sense about the pivot: a small curved arrow beside the tip
                if (src.arc && f.torque && Math.abs(f.torque) > 1e-9) {
                    // a small round arrow beside the force, on the side away from the middle of the rod
                    const sg = Math.sign(f.torque), mid = [t0[0] + (t1[0] - t0[0]) * (src.from_below ? 0.3 : 0.7), t0[1] + (t1[1] - t0[1]) * (src.from_below ? 0.3 : 0.7)], cR = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
                    let side = [-d[1], d[0]];
                    if ((mid[0] + side[0] - cR[0]) ** 2 + (mid[1] + side[1] - cR[1]) ** 2 < (mid[0] - side[0] - cR[0]) ** 2 + (mid[1] - side[1] - cR[1]) ** 2) side = [-side[0], -side[1]];
                    const c0 = [mid[0] + side[0] * 24, mid[1] + side[1] * 24];
                    h += turnArrow(id, c0[0], c0[1], 11, 11, sg > 0 ? -70 : 250, sg > 0 ? 190 : -10, 'ink', 1.5);
                }
            }
            body += part(id, `force-${slugify(f.name)}`, h);
        });
        (p.dims || []).forEach(dm => {
            const Pa = Array.isArray(dm.from) ? Sfix(dm.from) : S(at(dm.from)), Pb = Array.isArray(dm.to) ? Sfix(dm.to) : S(at(dm.to)), u2 = unitTo(Pa, Pb), n2 = [u2[1], -u2[0]], off = dm.offset != null ? dm.offset : 26;
            const a1 = [Pa[0] + n2[0] * off, Pa[1] + n2[1] * off], b1 = [Pb[0] + n2[0] * off, Pb[1] + n2[1] * off];
            let rot = Math.atan2(b1[1] - a1[1], b1[0] - a1[0]) * 180 / Math.PI; if (rot > 90) rot -= 180; if (rot < -90) rot += 180;
            body += part(id, 'dims', dim(id, a1[0], a1[1], b1[0], b1[1], 'pencil', 1.3) + tx((a1[0] + b1[0]) / 2 + n2[0] * 12, (a1[1] + b1[1]) / 2 + n2[1] * 12 + 6, dm.label || '', { anchor: 'middle', size: 18, rotate: Math.abs(rot) > 2 ? rot : null }));
        });
        if (p.net && hints) {
            const t = `ΣF = ${s.translational_equilibrium ? '0' : fmt(s.net_force.mag, unit)},  Στ = ${s.rotational_equilibrium ? '0' : `${fmt(Math.abs(s.net_torque), `${unit} m`)} ${s.net_torque > 0 ? 'anticlockwise' : 'clockwise'}`}`;
            // a rod held at a support cannot move along (the support pushes back); it can only turn about it
            const held = !free, note = held ? (s.rotational_equilibrium ? 'balanced: it does not turn' : 'it turns about the support (which holds it in place)')
                : s.translational_equilibrium && s.rotational_equilibrium ? 'in equilibrium' : s.translational_equilibrium ? 'it turns but does not move along: rotational motion' : s.rotational_equilibrium ? 'it moves along without turning' : 'it moves along and turns';
            const t2 = held && !s.translational_equilibrium ? `Στ = ${s.rotational_equilibrium ? '0' : `${fmt(Math.abs(s.net_torque), `${unit} m`)} ${s.net_torque > 0 ? 'anticlockwise' : 'clockwise'}`} about the support` : t;
            body += part(id, 'net', tx(W / 2, H + 6, t2, { anchor: 'middle', size: 18, color: 'v' }) + tx(W / 2, H + 28, note, { anchor: 'middle', size: 16, color: 'pencil' }));
            H += 40;
        }
        return figure(id, W, H, body, label, key([['rod', 'the rod'], ['supports', 'supports'], ['strings', 'strings'], ...all.map(f => [`force-${slugify(f.name)}`, f.label]), ['dims', 'distances'], ['net', 'net force and torque']]));
    }

    /* Figs 6.24, 6.25  centre of gravity of an irregular lamina: balanced on a pencil; found by hanging it from three points */
    // a wavy, lopsided card (so its centre of gravity is not at an obvious place)
    const CG_SHAPE = Array.from({ length: 20 }, (_, i) => { const a = 2 * Math.PI * i / 20, r = 94 + 14 * Math.sin(5 * a + 0.4) + 9 * Math.sin(3 * a + 1.3) + 8 * Math.cos(a); return [1.22 * r * Math.cos(a), 0.95 * r * Math.sin(a)]; });
    function cgShape() {
        const pts = sampleClosed(CG_SHAPE, 8), G = polyCentroid(pts);
        return { pts, G };
    }
    reg('centre_of_gravity', {
        title: 'Centre of gravity of an irregular lamina: balanced on a pencil tip; found by hanging it from three points',
        use_when: 'Centre of gravity: the point where the total gravitational torque is zero, so a support there balances the body (Fig 6.24); found by suspending the body from points A, B, C — '
            + 'each time the vertical through the point of suspension passes through G (Fig 6.25). In uniform gravity it is the centre of mass.',
        params: {
            mode: { type: 'string', enum: ['balance', 'suspend'], required: true, desc: 'balance: on a pencil tip (Fig 6.24); suspend: hung from A, B, C in turn (Fig 6.25)' },
            hints: HINTS6,
            at: { type: 'number', min: 0, desc: 'time when played: suspend mode hangs it from A, then B, then C, drawing the vertical each time' }
        },
        parts: 'lamina, support, forces, lines, G',
        example: { mode: 'suspend' },
        animate: { param: 'at', end: p => (p.mode === 'suspend' ? 3 * 3.2 + 1.5 : 4.5), label: 't' },
        compute() { const s = cgShape(); return { G_relative_to_shape_centre: s.G.map(v => r4(v)), note: 'G is the centroid of the shape (uniform card); every vertical through a point of suspension passes through it' }; },
        readout(p) { return p.hints === false ? [] : p.mode === 'suspend' ? [['each vertical (AA₁, BB₁, CC₁)', 'passes through G', 'good'], ['why', 'hanging at rest, the torque of the weight about the pin is zero: G is right below it']] : [['R', 'equal and opposite to Mg', 'good'], ['torques of m₁g, m₂g, … about G', 'add up to zero']]; },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const s = cgShape(), T = p.at, play = T != null, hints = p.hints !== false, W = 560;
            if (p.mode === 'balance') {
                // the card seen at a slant (squashed), the pencil under G
                const c = [270, 140], sq = 0.42, S = q => [c[0] + q[0] - s.G[0], c[1] + (q[1] - s.G[1]) * sq], G = S(s.G), e = k => (!play ? 1 : easeIO(clamp((T - k * 1.1) / 0.9, 0, 1)));
                let body = part(id, 'lamina', `<path d="M${s.pts.map(q => S(q)).map(q => `${num(q[0], 1)},${num(q[1] + 14, 1)}`).join(' L')} Z" style="fill:var(--fig-cliff, rgba(110,110,120,.8));stroke:var(--ink)" stroke-width="1.4"/>`
                    + `<path d="M${s.pts.map(q => S(q)).map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:var(--fig-cliff, rgba(150,150,160,.6));stroke:var(--ink)" stroke-width="2"/>`);
                body += part(id, 'support', `<path d="M${G[0] - 14},310 L${G[0] - 14},${G[1] + 60} L${G[0]},${G[1] + 16} L${G[0] + 14},${G[1] + 60} L${G[0] + 14},310" style="fill:var(--fig-ruler, #F7E7B4);stroke:var(--ink)" stroke-width="1.6"/>` + ln(G[0] - 14, G[1] + 60, G[0] + 14, G[1] + 60, 'ink', 1.2));
                const m1 = S([s.G[0] + 85, s.G[1] - 30]), m2 = S([s.G[0] - 95, s.G[1] + 40]);
                let f = '';
                if (e(0) > 0) f += arr(id, G[0], G[1], G[0], G[1] - 90 * e(0), 'v', 2.6) + (e(0) >= 1 ? tx(G[0] + 8, G[1] - 76, 'R', { size: 20, weight: 700, color: 'v' }) : '');
                if (e(1) > 0) f += arr(id, G[0], G[1], G[0], G[1] + 120 * e(1), 'a', 2.2, true) + (e(1) >= 1 ? tx(G[0] + 20, G[1] + 116, 'Mg', { size: 20, weight: 700, color: 'a' }) : '');
                [[m1, 'm_1g'], [m2, 'm_2g']].forEach(([q, t], i) => { if (e(2 + i) > 0) f += `<circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="3" style="fill:var(--ink)"/>` + arr(id, q[0], q[1], q[0], q[1] + 30 * e(2 + i), 'ink', 1.8) + (e(2 + i) >= 1 ? tx(q[0] + (i ? -6 : 6), q[1] + 46, t, { anchor: i ? 'end' : 'start', size: 18 }) : ''); });
                body += part(id, 'forces', f) + part(id, 'G', `<circle cx="${num(G[0], 1)}" cy="${num(G[1], 1)}" r="3.5" style="fill:var(--ink)"/>` + tx(G[0] - 8, G[1] - 6, 'G', { anchor: 'end', size: 19 }));
                if (hints) body += tx(W / 2, 334, 'R = Mg; the torques of m₁g, m₂g, … about G add up to zero', { anchor: 'middle', size: 16, color: 'v' });
                return figure(id, W, 344, body, label, key([['lamina', 'cardboard'], ['support', 'pencil tip at G'], ['forces', 'R, Mg and the weights of small pieces'], ['G', 'centre of gravity G']]));
            }
            // suspend: hang from A, then B, then C; when it comes to rest G is straight below the pin
            const holes = { A: s.pts[Math.round(s.pts.length * 0.73)], B: s.pts[Math.round(s.pts.length * 0.93)], C: s.pts[Math.round(s.pts.length * 0.5)] };
            const far = (Q) => {   // where the line from Q through G leaves the card again
                const u = unitTo(Q, s.G);
                let best = null;
                s.pts.forEach((a, i) => { const b = s.pts[(i + 1) % s.pts.length], d = [b[0] - a[0], b[1] - a[1]], den = u[0] * d[1] - u[1] * d[0]; if (Math.abs(den) < 1e-9) return;
                    const t = ((a[0] - Q[0]) * d[1] - (a[1] - Q[1]) * d[0]) / den, v = ((a[0] - Q[0]) * u[1] - (a[1] - Q[1]) * u[0]) / den; if (t > 1 && v >= 0 && v <= 1 && (!best || t > best)) best = t; });
                return [Q[0] + u[0] * (best || 0), Q[1] + u[1] * (best || 0)];
            };
            const pin = [280, 46], orient = Q => { const g = [s.G[0] - Q[0], s.G[1] - Q[1]]; return Math.PI / 2 - Math.atan2(g[1], g[0]); };   // screen y down: G straight below
            const order = ['A', 'B', 'C'], STAGE = 3.2;
            let stage = 0, swing = 0;
            if (play) { stage = clamp(Math.floor(T / STAGE), 0, 2); const tt = T - stage * STAGE, prev = stage ? orient(holes[order[stage - 1]]) : orient(holes.A) + 0.5, Q = holes[order[stage]], eq = orient(Q);
                swing = (prev - eq) * Math.exp(-tt * 1.4) * Math.cos(tt * 3.2); }
            const Q = play ? holes[order[stage]] : holes.A, phi = orient(Q) + swing;
            const X = q => { const r = rot2([q[0] - Q[0], q[1] - Q[1]], phi); return [pin[0] + r[0], pin[1] + 28 + r[1]]; };
            let body = part(id, 'support', ceiling(200, 360, 22) + ln(pin[0], 22, ...X(Q), 'ink', 1.6) + `<circle cx="${pin[0]}" cy="22" r="4" style="fill:var(--ink)"/>` + tx(pin[0] + 8, 40, 'S', { size: 18 }));
            body += part(id, 'lamina', `<path d="M${s.pts.map(q => X(q)).map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="2.2"/>`);
            // lines drawn on the card so far (they turn with it)
            let ln2 = '';
            const done = play ? order.slice(0, stage + (T - stage * STAGE > 2 ? 1 : 0)) : order;
            done.forEach(n => { const a = X(holes[n]), b = X(far(holes[n])); ln2 += ln(a[0], a[1], b[0], b[1], 'ink', 1.4, '6 5') + `<circle cx="${num(b[0], 1)}" cy="${num(b[1], 1)}" r="5" style="fill:var(--ink)"/>` + tx(b[0] + 8, b[1] + 14, `${n}_1`, { size: 17 }); });
            // the plumb line through the pin while it hangs
            if (play && T - stage * STAGE > 1.2) ln2 += ln(pin[0], pin[1], pin[0], 352, 'v', 1.2, '2 4');
            body += part(id, 'lines', ln2);
            order.forEach(n => { const a = X(holes[n]); body += `<circle cx="${num(a[0], 1)}" cy="${num(a[1], 1)}" r="5" style="fill:var(--ink)"/>` + tx(a[0] + 8, a[1] - 6, n, { size: 18 }); });
            if (hints && done.length >= 2) { const Gs = X(s.G); body += part(id, 'G', `<circle cx="${num(Gs[0], 1)}" cy="${num(Gs[1], 1)}" r="5" style="fill:var(--fig-a)"/>` + tx(Gs[0] + 10, Gs[1] + 20, 'G', { size: 19, weight: 700, color: 'a' })); }
            let H = 362;
            if (play) { const tt = T - stage * STAGE, n = order[stage]; body += tx(W / 2, H + 10, tt < 1.2 ? `Hang it from ${n}: it swings and comes to rest` : tt < 2 ? `At rest, G is straight below ${n}: mark the vertical through ${n}` : `Line ${n}${n}₁ drawn${stage === 2 ? ': the three lines meet at G' : ''}`, { anchor: 'middle', size: 16, color: 'v' }); H += 20; }
            return figure(id, W, H, body, label, key([['support', 'point of suspension S'], ['lamina', 'the card'], ['lines', 'verticals AA₁, BB₁, CC₁'], ['G', 'centre of gravity G']]));
        }
    });

    /* Fig 6.28, Table 6.1  moments of inertia of regular bodies (one table, used by the flywheel and spinning figures too) */
    const MOI = {
        ring: { body: 'Thin circular ring, radius R', axis: 'Perpendicular to plane, at centre', I: 'M R²', k: 1 },
        ring_diameter: { body: 'Thin circular ring, radius R', axis: 'Diameter', I: 'M R²/2', k: 1 / 2 },
        rod: { body: 'Thin rod, length L', axis: 'Perpendicular to rod, at mid point', I: 'M L²/12', k: 1 / 12, useL: true },
        disc: { body: 'Circular disc, radius R', axis: 'Perpendicular to disc at centre', I: 'M R²/2', k: 1 / 2 },
        disc_diameter: { body: 'Circular disc, radius R', axis: 'Diameter', I: 'M R²/4', k: 1 / 4 },
        hollow_cylinder: { body: 'Hollow cylinder, radius R', axis: 'Axis of cylinder', I: 'M R²', k: 1 },
        solid_cylinder: { body: 'Solid cylinder, radius R', axis: 'Axis of cylinder', I: 'M R²/2', k: 1 / 2 },
        sphere: { body: 'Solid sphere, radius R', axis: 'Diameter', I: '2 M R²/5', k: 2 / 5 },
        dumbbell: { body: 'Two masses M/2 on a light rod, length l', axis: 'Perpendicular to the rod, at the middle', I: 'M l²/4', k: 1 / 4, useL: true }
    };
    const moiOf = (body, M, R, L) => { const b = MOI[body]; return b.k * M * (b.useL ? L * L : R * R); };
    // a body turning about its axis (pseudo-3D), centred at (cx, cy), size s px, turned by φ
    function moiDraw(id, kind, cx, cy, s, phi) {
        const grey = 'var(--fig-cliff, rgba(150,150,160,.55))', dark = 'var(--fig-cliff, rgba(80,80,90,.85))';
        const vAxis = (h1, h2) => ln(cx, cy - h1, cx, cy + h2, 'ink', 1.3, '5 4') + turnArrow(id, cx, cy - h1 + 8, 9, 4, 200, -60, 'ink', 1.4);
        const hAxis = (w1, w2) => ln(cx - w1, cy, cx + w2, cy, 'ink', 1.3, '5 4') + turnArrow(id, cx - w1 + 8, cy, 4, 9, 110, -150, 'ink', 1.4);
        const mark = (x, y) => `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="3.2" style="fill:var(--amber, #c80)"/>`;
        const R = s * 0.45, sq = 0.3;
        let g = '';
        if (kind === 'ring' || kind === 'disc') {
            if (kind === 'disc') g += `<path d="M${num(cx - R, 1)},${num(cy, 1)} l0,7 A${num(R, 1)},${num(R * sq, 1)} 0 0,0 ${num(cx + R, 1)},${num(cy + 7, 1)} l0,-7" style="fill:${dark};stroke:var(--ink)" stroke-width="1.3"/><ellipse cx="${cx}" cy="${cy}" rx="${num(R, 1)}" ry="${num(R * sq, 1)}" style="fill:${grey};stroke:var(--ink)" stroke-width="1.5"/>`;
            else g += `<ellipse cx="${cx}" cy="${cy}" rx="${num(R, 1)}" ry="${num(R * sq, 1)}" style="fill:none;stroke:var(--ink)" stroke-width="3.2"/><ellipse cx="${cx}" cy="${cy}" rx="${num(R - 3, 1)}" ry="${num(R * sq - 2, 1)}" style="fill:none;stroke:var(--paper, #fff)" stroke-width="1"/>`;
            g = vAxis(s * 0.55, s * 0.5) + g + (Math.sin(phi) > -0.2 ? mark(cx + R * 0.92 * Math.cos(phi), cy + R * sq * 0.92 * Math.sin(phi)) : '') + ln(cx, cy - R * sq, cx, cy + s * 0.5, 'ink', 1.3, '5 4');
        } else if (kind === 'ring_diameter' || kind === 'disc_diameter') {
            // turning about a horizontal diameter: it looks flatter and fatter in turn
            const ry = Math.max(3, R * Math.abs(Math.cos(phi + 1.2)));
            g += kind === 'disc_diameter' ? `<ellipse cx="${cx}" cy="${cy}" rx="${num(R, 1)}" ry="${num(ry, 1)}" style="fill:${grey};stroke:var(--ink)" stroke-width="1.5"/>` : `<ellipse cx="${cx}" cy="${cy}" rx="${num(R, 1)}" ry="${num(ry, 1)}" style="fill:none;stroke:var(--ink)" stroke-width="3.2"/>`;
            g = g + hAxis(s * 0.6, s * 0.55) + `<circle cx="${cx}" cy="${cy}" r="2.5" style="fill:var(--ink)"/>` + mark(cx, cy - ry * Math.sign(Math.cos(phi + 1.2) || 1));
        } else if (kind === 'rod') {
            const P3 = proj3([cx, cy], s * 0.55), h = 0.95, a = phi + 0.25;
            g += arr(id, ...P3([0, -1.05, 0]), ...P3([0, 1.15, 0]), 'ink', 1) + arr(id, ...P3([-1.1, 0, 0]), ...P3([1.25, 0, 0]), 'ink', 1) + tx(...P3([1.3, 0, 0]), 'x', { anchor: 'end', size: 13 }) + tx(...P3([0, 1.2, -0.12]), 'y', { size: 13 });
            const e1 = P3([h * Math.cos(a), h * Math.sin(a), 0]), e2 = P3([-h * Math.cos(a), -h * Math.sin(a), 0]);
            g += `<line x1="${num(e1[0], 1)}" y1="${num(e1[1], 1)}" x2="${num(e2[0], 1)}" y2="${num(e2[1], 1)}" style="stroke:var(--ink)" stroke-width="7" stroke-linecap="round"/><line x1="${num(e1[0], 1)}" y1="${num(e1[1], 1)}" x2="${num(e2[0], 1)}" y2="${num(e2[1], 1)}" style="stroke:var(--fig-cliff, #bbb)" stroke-width="4.5" stroke-linecap="round"/>` + mark(...e1);
            g += ln(cx, cy + s * 0.25, cx, cy - s * 0.62, 'ink', 1.2) + turnArrow(id, cx, cy - s * 0.55, 8, 3.5, 200, -60, 'ink', 1.3) + tx(cx + 4, cy - s * 0.66, 'z', { size: 13 });
        } else if (kind === 'hollow_cylinder' || kind === 'solid_cylinder') {
            const r = s * 0.32, len = s * 0.95, x0 = cx - len / 2, x1 = cx + len / 2;
            g += `<path d="M${num(x0, 1)},${num(cy - r, 1)} L${num(x1, 1)},${num(cy - r, 1)} A${num(r * 0.3, 1)},${num(r, 1)} 0 0,1 ${num(x1, 1)},${num(cy + r, 1)} L${num(x0, 1)},${num(cy + r, 1)}" style="fill:${dark};stroke:var(--ink)" stroke-width="1.4"/>`;
            // a line painted along it goes round as it turns
            const yy = cy + r * Math.sin(phi);
            if (Math.cos(phi) > 0) g += ln(x0 + r * 0.3 * Math.cos(phi), yy, x1, yy, 'amber', 2);
            g += kind === 'solid_cylinder' ? `<ellipse cx="${num(x0, 1)}" cy="${cy}" rx="${num(r * 0.3, 1)}" ry="${num(r, 1)}" style="fill:var(--ink);stroke:var(--ink)" stroke-width="1.4"/>`
                : `<ellipse cx="${num(x0, 1)}" cy="${cy}" rx="${num(r * 0.3, 1)}" ry="${num(r, 1)}" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="5"/>`;
            g = g + ln(x0 - s * 0.35, cy, x0 - 4, cy, 'ink', 1.3, '5 4') + ln(x1 + 4, cy, x1 + s * 0.25, cy, 'ink', 1.3, '5 4') + turnArrow(id, x0 - s * 0.28, cy, 4, 9, 110, -150, 'ink', 1.4);
        } else if (kind === 'sphere') {
            const r = s * 0.4;
            g += `<defs><radialGradient id="${id}-sph" cx="35%" cy="35%" r="70%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#555"/></radialGradient></defs><circle cx="${cx}" cy="${cy}" r="${num(r, 1)}" style="fill:url(#${id}-sph);stroke:var(--ink)" stroke-width="1.2"/>`;
            // a meridian turning about the tilted diameter
            const ax = [Math.cos(-0.85), Math.sin(-0.85)], m = Math.sin(phi);
            g += `<ellipse cx="${cx}" cy="${cy}" rx="${num(Math.max(1, r * Math.abs(m)), 1)}" ry="${num(r, 1)}" transform="rotate(${num(-0.85 * 180 / Math.PI + 90, 1)} ${cx} ${cy})" style="fill:none;stroke:var(--amber, #c80)" stroke-width="1.6" opacity="${Math.cos(phi) > 0 ? 1 : 0.35}"/>`;
            g += ln(cx - ax[0] * r * 1.6, cy - ax[1] * r * 1.6, cx + ax[0] * r * 1.6, cy + ax[1] * r * 1.6, 'ink', 1.4, '6 4') + turnArrow(id, cx + ax[0] * r * 1.45, cy + ax[1] * r * 1.45, 9, 4, 200, -60, 'ink', 1.3);
        }
        return g;
    }
    function moiCompute(p) {
        const M = p.M != null ? p.M : 1, R = p.R != null ? p.R : 0.5, L = p.L != null ? p.L : 1, w = p.omega != null ? p.omega : 2;
        if (p.table) return { table: Object.entries(MOI).filter(([k]) => k !== 'dumbbell').map(([k, b]) => ({ body: b.body, axis: b.axis, I: b.I })) };
        const body = p.body || 'dumbbell', I = moiOf(body, M, R, L);
        return { formula: MOI[body].I, I: r4(I), radius_of_gyration: r4(Math.sqrt(I / (M || 1))), kinetic_energy: r4(I * w * w / 2) };
    }
    reg('moment_of_inertia', {
        title: 'Moment of inertia: I = Σ m r², for two masses on a rod and for regular bodies (Table 6.1)',
        use_when: 'Moment of inertia and radius of gyration: two masses M/2 at l/2 from the axis, I = Ml²/4 (Fig 6.28); I of a ring, rod, disc, cylinder, sphere about the given axis (Table 6.1); '
            + 'rotational kinetic energy K = ½ I ω²; I depends on how the mass is spread about the axis. Play turns the body.',
        params: {
            body: { type: 'string', enum: Object.keys(MOI), desc: 'which body (dumbbell = Fig 6.28)' },
            table: { type: 'boolean', desc: 'draw the whole of Table 6.1: every body, its axis and I' },
            M: { type: 'number', min: 0, desc: 'mass, kg (default 1)' }, R: { type: 'number', min: 0, desc: 'radius, m (default 0.5)' }, L: { type: 'number', min: 0, desc: 'length l or L, m (default 1)' },
            omega: { type: 'number', min: 0, desc: 'angular speed, rad/s, for the kinetic energy (default 2)' },
            values: VALUES,
            scale: { type: 'boolean', desc: 'dumbbell: draw the rod to scale (60 px per m), so two figures side by side show different lengths' },
            at: { type: 'number', min: 0, desc: 'time when played: the body turns' }
        },
        parts: 'body, axis, masses, dims, table',
        example: { body: 'dumbbell', M: 2, L: 1 },
        animate: { param: 'at', end: () => 6, label: 't' },
        controls(p) { return p.table ? [] : [{ param: 'M', label: 'M', min: 0.5, max: 10, step: 0.5, unit: 'kg' }].concat(MOI[p.body || 'dumbbell'].useL ? [{ param: 'L', label: 'l', min: 0.2, max: 3, step: 0.1, unit: 'm' }] : [{ param: 'R', label: 'R', min: 0.1, max: 2, step: 0.1, unit: 'm' }]); },
        compute(p) { return moiCompute(p); },
        readout(p) {
            if (p.table) return [];
            const c = moiCompute(p);
            return [[`I = ${c.formula}`, fmt(c.I, 'kg m²'), 'good'], ['radius of gyration k = √(I/M)', fmt(c.radius_of_gyration, 'm')], [`K = ½Iω² at ω = ${fmt(p.omega != null ? p.omega : 2)} rad/s`, fmt(c.kinetic_energy, 'J')]];
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const phi = p.at == null ? 0.6 : 0.6 + p.at * 1.6, W = 560;
            if (p.table) {
                // Table 6.1: Z, body, axis, figure, I
                const cw = [36, 130, 150, 130, 82], hh = 40, rh = 100, xs = cw.reduce((a, w) => (a.push(a[a.length - 1] + w), a), [6]), rows = Object.entries(MOI).filter(([k]) => k !== 'dumbbell');
                const Ht = hh + rows.length * rh;
                let body = `<rect x="6" y="6" width="${xs[5] - 6}" height="${hh}" style="fill:var(--sticky-amber, #FCEBCB)"/>`;
                ['Z', 'Body', 'Axis', 'Figure', 'I'].forEach((h, j) => { body += tx(xs[j] + cw[j] / 2, 6 + 27, h, { anchor: 'middle', size: 18, weight: 700 }); });
                rows.forEach(([k, b], i) => {
                    const y = 6 + hh + i * rh, cyc = y + rh / 2;
                    body += i % 2 ? `<rect x="6" y="${y}" width="${xs[5] - 6}" height="${rh}" style="fill:var(--sticky-gray, #EEF0F3)" opacity="0.6"/>` : '';
                    const cell = (j, text) => { const ls = wrapWords(text, j === 1 ? 15 : 17); return ls.map((l, n) => tx(xs[j] + cw[j] / 2, cyc - (ls.length - 1) * 10 + n * 20 + 6, l, { anchor: 'middle', size: 16 })).join(''); };
                    body += part(id, `row-${i + 1}`, tx(xs[0] + cw[0] / 2, cyc + 6, `(${i + 1})`, { anchor: 'middle', size: 16 }) + cell(1, b.body) + cell(2, b.axis) + moiDraw(`${id}-r${i}`, k, xs[3] + cw[3] / 2, cyc, 72, phi) + tx(xs[4] + cw[4] / 2, cyc + 6, b.I, { anchor: 'middle', size: 18, weight: 700 }));
                    body += ln(6, y + rh, xs[5], y + rh, 'pencil', 1);
                });
                body += `<rect x="6" y="6" width="${xs[5] - 6}" height="${Ht}" style="fill:none;stroke:var(--ink)" stroke-width="1.6"/>` + xs.slice(1, -1).map(x => ln(x, 6, x, 6 + Ht, 'pencil', 1)).join('');
                return figure(id, xs[5] + 6, Ht + 12, body, label, key(rows.map(([k], i) => [`row-${i + 1}`, MOI[k].body])));
            }
            const kind = p.body || 'dumbbell';
            if (kind !== 'dumbbell') return figure(id, 300, 230, part(id, 'body', moiDraw(id, kind, 150, 120, 160, phi)) + tx(150, 222, `I = ${MOI[kind].I}`, { anchor: 'middle', size: 18, weight: 700 }), label, key([['body', MOI[kind].body]]));
            // Fig 6.28: two masses M/2 on a light rod of length l, turning about the vertical through C
            const c = [280, 120], half = p.scale ? Math.max(24, Math.min(250, (p.L != null ? p.L : 1) * 60)) : 160, H = 230, x = half * Math.cos(phi - 0.6), z = half * Math.sin(phi - 0.6) * 0.22;
            let body = part(id, 'axis', ln(c[0], 22, c[0], c[1] + 40, 'ink', 1.4, '6 5') + turnArrow(id, c[0], 52, 12, 5, 200, -60, 'ink', 1.6) + arr(id, c[0], 30, c[0], 14, 'ink', 1.4));
            const m1 = [c[0] - x, c[1] - z], m2 = [c[0] + x, c[1] + z];
            body += part(id, 'masses', ln(m1[0], m1[1], m2[0], m2[1], 'ink', 2) + `<circle cx="${num(m1[0], 1)}" cy="${num(m1[1], 1)}" r="8" style="fill:var(--ink)"/><circle cx="${num(m2[0], 1)}" cy="${num(m2[1], 1)}" r="8" style="fill:var(--ink)"/>`
                + tx(m1[0], m1[1] - 16, p.values ? `${fmt((p.M != null ? p.M : 1) / 2, 'kg')}` : 'M/2', { anchor: 'middle', size: 18 }) + tx(m2[0], m2[1] - 16, p.values ? `${fmt((p.M != null ? p.M : 1) / 2, 'kg')}` : 'M/2', { anchor: 'middle', size: 18 }) + tx(c[0] + 4, c[1] + 24, 'C', { size: 18 }));
            if (p.at == null) body += part(id, 'dims', dim(id, c[0] - half, c[1] + 50, c[0], c[1] + 50, 'ink') + dim(id, c[0], c[1] + 50, c[0] + half, c[1] + 50, 'ink')
                + tx(c[0] - half / 2, c[1] + 44, p.values ? fmt((p.L != null ? p.L : 1) / 2, 'm') : 'l/2', { anchor: 'middle', size: 18 }) + tx(c[0] + half / 2, c[1] + 44, p.values ? fmt((p.L != null ? p.L : 1) / 2, 'm') : 'l/2', { anchor: 'middle', size: 18 }));
            return figure(id, W, H, body, label, key([['axis', 'axis through the centre of mass, perpendicular to the rod'], ['masses', 'two masses M/2 on a light rod'], ['dims', 'each at l/2 from the axis']]));
        }
    });

    /* Fig 6.31  a flywheel turned by a cord pulled with a steady force (Example 6.12): τ = FR = Iα, work done = ½ I ω² */
    function flyState(p) {
        const M = p.M != null ? p.M : 20, R = p.R != null ? p.R : 0.2, F = p.F != null ? p.F : 25, s = p.s != null ? p.s : 2;
        const I = moiOf('disc', M, R), tau = F * R, al = tau / I, th = s / R, w = Math.sqrt(2 * al * th);
        return { M, R, F, s, I, tau, al, th, w, work: F * s, K: I * w * w / 2, tEnd: Math.sqrt(2 * th / al) };
    }
    reg('flywheel', {
        title: 'A flywheel turned by a cord pulled with a steady force: τ = FR = Iα, work done = gain in ½Iω²',
        use_when: 'Dynamics of rotation about a fixed axis (Example 6.12, Fig 6.31): torque τ = FR, angular acceleration α = τ/I with I = MR²/2, work done by the pull F s equals the kinetic energy gained ½Iω².',
        params: {
            M: { type: 'number', min: 0.01, desc: 'mass of the wheel, kg (default 20)' }, R: { type: 'number', min: 0.01, desc: 'radius, m (default 0.2)' },
            F: { type: 'number', min: 0, desc: 'steady pull on the cord, N (default 25)' }, s: { type: 'number', min: 0, desc: 'length of cord unwound, m (default 2)' },
            values: { type: 'boolean', desc: 'write M, R and F on the figure (default true)' },
            hints: HINTS6,
            at: { type: 'number', min: 0, desc: 'time when played (slowed down 3×): the cord unwinds and the wheel speeds up' }
        },
        parts: 'wheel, cord, force',
        example: { M: 20, R: 0.2, F: 25, s: 2 },
        controls: [{ param: 'F', label: 'F', min: 5, max: 60, step: 5, unit: 'N' }, { param: 'M', label: 'M', min: 5, max: 50, step: 5, unit: 'kg' }],
        animate: { param: 'at', end: p => 3 * flyState(p).tEnd + 0.5, label: 't' },
        compute(p) { const f = flyState(p); return { I: r4(f.I), torque: r4(f.tau), alpha: r4(f.al), angle_rad: r4(f.th), omega: r4(f.w), work: r4(f.work), kinetic_energy: r4(f.K) }; },
        readout(p) {
            if (p.hints === false) return [];
            const f = flyState(p), rows = [['I = MR²/2', fmt(f.I, 'kg m²')], ['τ = FR', fmt(f.tau, 'N m')], ['α = τ/I', fmt(f.al, 'rad/s²'), 'good'], ['work done F s', fmt(f.work, 'J')], ['½ I ω² after s', fmt(f.K, 'J'), 'good']];
            if (p.at != null) { const t = Math.min(p.at / 3, f.tEnd), th = f.al * t * t / 2; rows.unshift(['now: cord unwound, ω', `${fmt(th * f.R, 'm')}, ${fmt(f.al * t, 'rad/s')}`, 'note']); }
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const f = flyState(p), W = 560, c = [250, 140], Rp = 100, T = p.at, t = T == null ? 0 : Math.min(T / 3, f.tEnd), th = f.al * t * t / 2, vals = p.values !== false;
            // pulled down on the right, the wheel turns clockwise
            let g = `<circle cx="${c[0]}" cy="${c[1]}" r="${Rp}" style="fill:var(--fig-cliff, rgba(150,150,160,.18));stroke:var(--ink)" stroke-width="2.4"/>`;
            [0, 1, 2].forEach(i => { const a = -th + 2.3 + i * 2 * Math.PI / 3; g += ln(c[0], c[1], c[0] + Rp * 0.92 * Math.cos(a), c[1] + Rp * 0.92 * Math.sin(a), i ? 'pencil' : 'ink', i ? 1 : 1.6); });
            const a0 = 2.3 - th, Rt = [c[0] + Rp * Math.cos(a0), c[1] + Rp * Math.sin(a0)];
            g += `<circle cx="${c[0]}" cy="${c[1]}" r="4" style="fill:var(--ink)"/>` + tx((c[0] + Rt[0]) / 2 - 8, (c[1] + Rt[1]) / 2, 'R', { anchor: 'end', size: 19 }) + ln(c[0], c[1], c[0] + Rp, c[1], 'ink', 1.2, '6 5');
            if (vals) g += tx(c[0] - 30, c[1] + Rp + 30, `M = ${fmt(f.M, 'kg')}`, { size: 17 }) + tx(c[0] - 30, c[1] + Rp + 50, `R = ${fmt(f.R * 100, 'cm')}`, { size: 17 });
            const yEnd = c[1] + 200 + Math.min(80, th * f.R * 40);
            let cd = ln(c[0] + Rp, c[1], c[0] + Rp, yEnd, 'ink', 1.6);
            cd += arr(id, c[0] + Rp, yEnd - 4, c[0] + Rp, yEnd + 40, 'a', 2.6) + tx(c[0] + Rp + 8, yEnd + 34, vals ? `F = ${fmt(f.F, 'N')}` : 'F', { size: 19, weight: 700, color: 'a' });
            if (T != null) cd += turnArrow(id, c[0], c[1], Rp + 16, Rp + 16, 120, 40, 'v', 2);
            const H = yEnd + 60;
            return figure(id, W, H, part(id, 'wheel', g) + part(id, 'cord', cd), label, key([['wheel', 'flywheel, axle at the centre'], ['cord', 'cord pulled with force F']]));
        }
    });

    /* Fig 6.32  conservation of angular momentum: pulling the arms in (or tucking) lowers I, so ω rises (L = Iω fixed) */
    function spinState(p) {
        const I1 = p.I_out != null ? p.I_out : 3, I2 = p.I_in != null ? p.I_in : 1.2, w1 = p.omega0 != null ? p.omega0 : 1.6, L = I1 * w1;
        // 0–3 s out, 3–4.5 s pulling in, then in; I changes smoothly in between
        const Iat = t => (t < 3 ? I1 : t < 4.5 ? I1 + (I2 - I1) * easeIO((t - 3) / 1.5) : I2), wAt = t => L / Iat(t);
        const angAt = t => { let a = 0; const n = 200; for (let i = 0; i < n; i++) a += wAt(t * (i + 0.5) / n) * t / n; return a; };
        return { I1, I2, w1, w2: L / I2, L, Iat, wAt, angAt, inF: t => (t < 3 ? 0 : t < 4.5 ? easeIO((t - 3) / 1.5) : 1) };
    }
    reg('spin_change', {
        title: 'Conservation of angular momentum: a spinning person pulls the arms in (or a diver tucks) and turns faster',
        use_when: 'With no external torque L = Iω stays the same: a person on a swivel chair turns faster on bringing the arms in (Fig 6.32 a); an acrobat or diver tucks to spin faster (Fig 6.32 b).',
        params: {
            kind: { type: 'string', enum: ['chair', 'diver'], required: true, desc: 'chair (Fig 6.32 a) or diver (Fig 6.32 b)' },
            I_out: { type: 'number', min: 0.1, desc: 'moment of inertia stretched out, kg m² (default 3)' }, I_in: { type: 'number', min: 0.1, desc: 'pulled in / tucked, kg m² (default 1.2)' },
            omega0: { type: 'number', min: 0, desc: 'angular speed stretched out, rad/s (default 1.6)' },
            arms: { type: 'string', enum: ['out', 'in'], desc: 'still figure: arms out (default) or in' },
            hints: HINTS6,
            at: { type: 'number', min: 0, desc: 'time when played: spins stretched out for 3 s, then pulls in' }
        },
        parts: 'person, chair, axis',
        example: { kind: 'chair' },
        controls: [{ param: 'I_in', label: 'I (pulled in)', min: 0.4, max: 3, step: 0.1, unit: 'kg m²' }],
        animate: { param: 'at', end: () => 8, label: 't' },
        compute(p) { const s = spinState(p); return { L: r4(s.L), omega_out: r4(s.w1), omega_in: r4(s.w2), ratio: r4(s.w2 / s.w1) }; },
        readout(p) {
            if (p.hints === false) return [];
            const s = spinState(p), t = p.at, rows = [['L = Iω (no external torque)', fmt(s.L, 'kg m²/s'), 'good'], ['ω stretched out → pulled in', `${fmt(s.w1, 'rad/s')} → ${fmt(s.w2, 'rad/s')}`, 'good']];
            if (t != null) rows.unshift(['now: I, ω', `${fmt(s.Iat(t), 'kg m²')}, ${fmt(s.wAt(t), 'rad/s')}`, 'note']);
            return rows;
        },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const s = spinState(p), T = p.at, W = 560, ink = 'style="fill:none;stroke:var(--ink)" stroke-linecap="round" stroke-linejoin="round"';
            const inF = T == null ? (p.arms === 'in' ? 1 : 0) : s.inF(T), ang = T == null ? 0.35 : 0.35 + s.angAt(T);
            if (p.kind === 'diver') {
                // a dive: off the board, along a parabola; the body turns at ω = L/I
                const H = 360, board = [[60, 60], [190, 60]], tt = T == null ? 0 : T, path = u => [190 + 260 * u, 70 - 160 * u + 330 * u * u];
                let body = part(id, 'board', `<rect x="40" y="56" width="160" height="9" style="fill:var(--fig-cliff, rgba(150,150,160,.7));stroke:var(--ink)" stroke-width="1.4"/>` + ln(40, 65, 40, 130, 'ink', 2)
                    + `<path d="M10,${H - 30} Q140,${H - 40} 280,${H - 30} T550,${H - 30}" style="fill:none;stroke:var(--fig-v)" stroke-width="2"/>`);
                void board;
                const KS = { head: [0, 40], sh: [0, 27], hip: [0, 0], knee: [0, -19], foot: [0, -38], hand: [0, 54] }, KT = { head: [5, 21], sh: [0, 13], hip: [0, -8], knee: [17, 9], foot: [14, -10], hand: [16, 4] };
                const fig = (q, a, tuck, op = 1) => {
                    // stretched: a straight body, arms above the head; tucked: knees to the chest, hands on the shins
                    const P = k => { const b = [1.35 * (KS[k][0] + (KT[k][0] - KS[k][0]) * tuck), 1.35 * (KS[k][1] + (KT[k][1] - KS[k][1]) * tuck)], r = rot2(b, -a); return [q[0] + r[0], q[1] - r[1]]; };
                    const pt = k => `${num(P(k)[0], 1)},${num(P(k)[1], 1)}`;
                    return `<g opacity="${op}"><path d="M${pt('sh')} L${pt('hip')} L${pt('knee')} L${pt('foot')} M${pt('sh')} L${pt('hand')}" ${ink} stroke-width="4.5"/>`
                        + `<circle cx="${num(P('head')[0], 1)}" cy="${num(P('head')[1], 1)}" r="8" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="2"/></g>`;
                };
                const tEnd = 8, u = clamp(tt / tEnd, 0, 1);
                if (T == null) [[0.08, 0], [0.4, 1], [0.75, 1], [0.95, 0]].forEach(([uu, tk], i) => { body += part(id, 'person', fig(path(uu), 0.35 + i * 1.7, tk)); });
                else {
                    for (let k = 1; k < 6; k++) { const tk = tEnd * k / 6; if (tk < tt) body += fig(path(tk / tEnd), 0.35 + s.angAt(tk), s.inF(tk), 0.25); }
                    body += part(id, 'person', fig(path(u), ang, inF));
                }
                body += turnArrow(id, 330, 160, 34, 34, 120, -40, 'v', 2) + tx(W / 2, H - 6, T == null ? 'tucked, the diver turns faster: L = Iω stays the same' : `I = ${fmt(s.Iat(tt), 'kg m²')}, ω = ${fmt(s.wAt(tt), 'rad/s')}`, { anchor: 'middle', size: 16, color: 'v' });
                return figure(id, W, H, body, label, key([['board', 'diving board and water'], ['person', 'the diver, stretched and tucked']]));
            }
            // swivel chair, seen from the side; turning about the vertical axis the arms swing towards you and away (foreshortened)
            const H = 360, c = [280, 0], seatY = 220, shoulder = [280, 140], La = 120 * (1 - 0.68 * inF);
            let body = part(id, 'axis', ln(280, 40, 280, 340, 'ink', 1.2, '6 5') + turnArrow(id, 280, 62, 22, 8, 200, -60, 'ink', 1.8));
            body += part(id, 'chair', `<rect x="248" y="${seatY - 96}" width="64" height="92" rx="8" style="fill:var(--fig-cliff, rgba(150,150,160,.55));stroke:var(--ink)" stroke-width="1.6"/>`
                + `<ellipse cx="280" cy="${seatY + 4}" rx="52" ry="12" style="fill:var(--fig-cliff, rgba(150,150,160,.8));stroke:var(--ink)" stroke-width="1.6"/>`
                + ln(280, seatY + 16, 280, 300, 'ink', 4) + [-1, -0.35, 0.35, 1].map(k => ln(280, 300, 280 + 60 * k, 316, 'ink', 3) + `<circle cx="${num(280 + 60 * k, 1)}" cy="320" r="5" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="1.6"/>`).join(''));
            void c;
            // the person, from the front: head, body, legs hanging over the seat; arms out at the sides, or folded in
            let pr = `<circle cx="280" cy="102" r="16" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="2.4"/>`
                + `<path d="M280,118 L280,${seatY - 2} M268,${seatY} L262,${seatY + 50} L258,${seatY + 72} M292,${seatY} L298,${seatY + 50} L302,${seatY + 72}" ${ink} stroke-width="3.2"/>`;
            const fx = Math.cos(ang), fz = Math.sin(ang);                 // the line of the arms turns about the vertical
            [-1, 1].forEach(sd => {
                const hand = [shoulder[0] + sd * La * fx, shoulder[1] + sd * La * fz * 0.25], elbow = [shoulder[0] + sd * La * 0.5 * fx, shoulder[1] + 18 * inF + sd * La * 0.5 * fz * 0.25];
                const behind = sd * fz < 0;
                pr += `<path d="M${shoulder[0]},${shoulder[1]} L${num(elbow[0], 1)},${num(elbow[1], 1)} L${num(hand[0], 1)},${num(hand[1], 1)}" ${ink} stroke-width="3.2" opacity="${behind ? 0.45 : 1}"/>`;
            });
            body += part(id, 'person', pr);
            const t = T == null ? 0 : T;
            body += tx(W / 2, H - 4, T == null ? (p.arms === 'in' ? 'arms in: smaller I, larger ω' : 'arms out: larger I, smaller ω') : `I = ${fmt(s.Iat(t), 'kg m²')},  ω = ${fmt(s.wAt(t), 'rad/s')},  L = Iω = ${fmt(s.L, 'kg m²/s')}`, { anchor: 'middle', size: 16, color: 'v' });
            return figure(id, W, H + 6, body, label, key([['axis', 'axis of the swivel chair'], ['chair', 'swivel chair'], ['person', 'the person, arms out or in']]));
        }
    });

    /* ================================================================ ELECTROMAGNETIC SPECTRUM (NCERT Chem 11 Fig 2.7)
       One bar from γ rays to long radio waves, frequency on top, wavelength below. Both axes come from c = νλ with the
       exact c, so 10²⁴ Hz sits above 3 × 10⁻¹⁶ m (the book's two scales are offset by about half a decade). Region
       edges are the usual conventions (the regions overlap in reality; the readout says so). */
    const SCI = F.sci;
    const EMR = [   // [name, short, λ from, λ to (m)] in order of decreasing frequency
        ['γ rays', 'γ rays', 0, 1e-11], ['X rays', 'X rays', 1e-11, 1e-8], ['ultraviolet', 'UV', 1e-8, 4e-7], ['visible', '', 4e-7, 7.5e-7 + 1e-15],
        ['infrared', 'IR', 7.5e-7, 1e-3], ['microwave', 'Microwave', 1e-3, 1], ['FM radio', 'FM', 1, 10], ['radio', '', 10, 100], ['AM radio (medium wave)', 'AM', 100, 1000],
        ['long radio waves', 'Long radio waves', 1000, Infinity]];
    const EM_USES = [[1e-11, 'from nuclei; radiotherapy'], [1e-8, 'medical X-ray pictures (about 0.1 nm, NCERT)'], [4e-7, 'part of sunlight; causes sunburn'],
        [7.5e-7, 'what our eyes detect'], [1e-3, 'felt as heat; TV remotes (about 940 nm)'], [1, 'radar; microwave ovens (2.45 GHz)'], [10, 'FM broadcasting (88–108 MHz)'],
        [100, 'shortwave radio'], [1000, 'AM broadcasting, e.g. 1368 kHz Vividh Bharati (NCERT Problem 2.3)'], [Infinity, 'long-wave radio']];
    const supNum = n => String(n).split('').map(c => SUP[c] || c).join('');
    const lerp = (a, b, u) => a + (b - a) * u;
    const SUB = ['₀', '₁', '₂', '₃', '₄', '₅', '₆', '₇', '₈', '₉'];
    // 3 significant figures at any size (fmt rounds tiny values to 0): 6.63 × 10⁻¹⁹ J
    const sci3 = (v, unit) => {
        if (!v || !isFinite(v)) return '—';
        const a = Math.abs(v);
        if (a >= 0.01 && a < 1e5) return `${a >= 100 ? num(v, 0) : a >= 10 ? num(v, 1) : num(v, 2)}${unit ? ` ${unit}` : ''}`;
        const e = Math.floor(Math.log10(a)), m = v / Math.pow(10, e);
        return `${m.toFixed(2)} × 10${supNum(e)}${unit ? ` ${unit}` : ''}`;
    };
    const p10 = e => `10${supNum(e)}`;
    function emAt(lambda) {
        const nu = SCI.K.c / lambda, E = SCI.K.h * nu, reg = EMR.find(r => lambda >= r[2] && lambda < r[3]) || EMR[EMR.length - 1];
        return { lambda_m: lambda, frequency_hz: nu, wavenumber_per_cm: 1 / (lambda * 100), photon_J: E, photon_eV: E / SCI.K.e, region: reg[0],
            use: EM_USES[EMR.indexOf(reg)][1], colour: SCI.wavelengthColour(lambda * 1e9), c_check: nu * lambda };
    }
    const EM_PLAY = 8;
    const lamText = l => (l >= 1 ? sci3(l, 'm') : l >= 1e-3 ? sci3(l * 1e3, 'mm') : l >= 1e-6 ? sci3(l * 1e6, 'μm') : l >= 1e-9 ? sci3(l * 1e9, 'nm') : sci3(l * 1e12, 'pm'));
    function emLambda(p) {
        if (p.at != null) return Math.pow(10, lerp(4, -13, clamp(p.at / EM_PLAY, 0, 1)));   // radio → γ
        if (p.log_lambda != null) return Math.pow(10, p.log_lambda);
        if (p.frequency_hz) return SCI.K.c / p.frequency_hz;
        if (p.wavelength_nm) return p.wavelength_nm * 1e-9;
        return null;
    }
    F.register('em_spectrum', {
        title: 'Electromagnetic spectrum: regions by frequency and wavelength, and the visible part',
        use_when: 'The electromagnetic spectrum (NCERT Chem 11 Fig 2.7; Physics 12 EM waves): γ, X, UV, visible, IR, microwave, '
            + 'radio; c = νλ links the two scales; the visible band 400–750 nm. To understand it: slide a marker (or Play from radio '
            + 'to γ) and read ν, λ, wavenumber and photon energy E = hν, which region and what it is used for; ν × λ stays c.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            log_lambda: { type: 'number', min: -14, max: 5, desc: 'a marker at λ = 10^log_lambda m (a slider)' },
            wavelength_nm: { type: 'number', min: 0.00001, desc: 'a marker at this wavelength, nm (e.g. 580)' },
            frequency_hz: { type: 'number', min: 1, desc: 'a marker at this frequency, Hz (e.g. 1368000)' },
            visible: { type: 'boolean', desc: 'false hides the (b) visible strip (default shown, as in the book)' },
            values: { type: 'boolean', desc: 'false hides the marker\'s numbers (for a question)' },
            at: { type: 'number', min: 0, desc: 'time when played, s: the marker sweeps from radio waves to γ rays' }
        },
        parts: 'gamma, xray, uv, visible, ir, microwave, radio (regions), frequency_axis, wavelength_axis, visible_spectrum, marker',
        example: {},
        validate(p) {
            const e = checkParams(this.params, p);
            if ([p.log_lambda, p.wavelength_nm, p.frequency_hz].filter(v => v != null).length > 1) e.push('give one of log_lambda, wavelength_nm, frequency_hz');
            return e;
        },
        controls: p => (p.log_lambda != null ? [{ param: 'log_lambda', label: 'wavelength λ = 10^x m', min: -14, max: 5, step: 0.05 }] : []),
        animate: { param: 'at', end: () => EM_PLAY, label: 't' },
        compute(p) {
            const l = emLambda(p);
            return Object.assign({ visible_range: { from_nm: 400, to_nm: 750, from_hz: SCI.K.c / 750e-9, to_hz: SCI.K.c / 400e-9 } }, l ? { marker: emAt(l) } : {});
        },
        readout(p) {
            const l = emLambda(p);
            if (!l) return [['visible light', `400–750 nm = ${sci3(SCI.K.c / 750e-9, 'Hz')} to ${sci3(SCI.K.c / 400e-9, 'Hz')}`]];
            const m = emAt(l);
            const lam = lamText(l);
            return [['region', m.region], ['wavelength λ', lam], ['frequency ν = c/λ', sci3(m.frequency_hz, 'Hz')], ['wavenumber 1/λ', sci3(m.wavenumber_per_cm, 'cm⁻¹')],
                ['photon energy E = hν', `${sci3(m.photon_J, 'J')} (${sci3(m.photon_eV, 'eV')})`], ['ν × λ', `${sci3(m.c_check, 'm/s')}, the same for every wave`, 'good'], ['used for', m.use]];
        },
        render(p, id, label) {
            const W = 940, x0 = 60, x1 = 840, top = 70, bh = 64;
            const lmin = -16.5, lmax = 9;                       // log10 λ across the bar (λ grows to the right, ν falls)
            const X = lam => x0 + (Math.log10(lam) - lmin) / (lmax - lmin) * (x1 - x0);
            const XN = nu => X(SCI.K.c / nu);
            const showVis = p.visible !== false, H = showVis ? 400 : 230;
            let s = '';
            // regions
            let g = '';
            EMR.forEach(([name, short, a, b]) => {
                const xa = a ? Math.max(x0, X(a)) : x0, xb = isFinite(b) ? Math.min(x1, X(b)) : x1;
                if (name === 'visible') {
                    for (let nm = 400; nm < 750; nm += 10) g += `<rect x="${num(X(nm * 1e-9), 2)}" y="${top}" width="${num(X((nm + 10) * 1e-9) - X(nm * 1e-9) + 0.3, 2)}" height="${bh}" style="fill:${SCI.wavelengthColour(nm)}"/>`;
                    return;
                }
                g += `<rect x="${num(xa, 1)}" y="${top}" width="${num(xb - xa, 1)}" height="${bh}" style="fill:#E4E6EA;stroke:var(--ink)" stroke-width="1"/>`;
                if (short) g += tx((xa + xb) / 2, top + bh / 2 + 6, short, { size: short.length > 10 ? 18 : 20, anchor: 'middle' });
            });
            // the radio bracket under FM, AM and the gaps between them
            g += ln(X(1), top + bh - 16, X(1000), top + bh - 16, 'pencil', 1) + tx((X(1) + X(1000)) / 2, top + bh - 4, 'Radio waves', { size: 16, anchor: 'middle', color: 'pencil' });
            s += `<g data-figpart="${id}:regions">${g}</g>`;
            // frequency axis on top (10²⁴ … 10⁰ Hz) and wavelength axis below (10⁻¹⁶ … 10⁸ m), both from c = νλ
            let ax = '';
            for (let e = 24; e >= 0; e -= 2) { const x = XN(Math.pow(10, e)); if (x >= x0 - 1 && x <= x1 + 1) ax += ln(x, top - 6, x, top, 'ink', 1) + tx(x, top - 12, p10(e), { size: 20, anchor: 'middle' }); }
            ax += tx(x1 + 14, top + 4, 'ν (Hz)', { size: 20 });
            for (let e = -16; e <= 8; e += 2) { const x = X(Math.pow(10, e)); if (x >= x0 - 1 && x <= x1 + 1) ax += ln(x, top + bh, x, top + bh + 6, 'ink', 1) + tx(x, top + bh + 27, p10(e), { size: 20, anchor: 'middle' }); }
            ax += tx(x1 + 14, top + bh + 6, 'λ (m)', { size: 20, weight: 700 });
            s += `<g data-figpart="${id}:axes">${ax}</g>` + tx(14, top + bh / 2 + 7, '(a)', { size: 22 });
            // (b) the visible part, opened out
            if (showVis) {
                const vy = 250, vx0 = 160, vx1 = 760, VX = nm => vx0 + (nm - 400) / 350 * (vx1 - vx0);
                let v = ln(X(400e-9), top + bh + 30, vx0, vy - 24, 'pencil', 1, '2 3') + ln(X(750e-9), top + bh + 30, vx1, vy - 24, 'pencil', 1, '2 3');
                v += tx(vx0, vy - 8, 'Visible spectrum', { size: 21 });
                for (let nm = 400; nm < 750; nm += 2) v += `<rect x="${num(VX(nm), 2)}" y="${vy}" width="${num(VX(nm + 2) - VX(nm) + 0.4, 2)}" height="70" style="fill:${SCI.wavelengthColour(nm)}"/>`;
                [400, 450, 500, 550, 600, 650, 700, 750].forEach(nm => { v += ln(VX(nm), vy + 70, VX(nm), vy + 78, 'ink', 1) + (nm % 100 === 0 || nm === 750 ? tx(VX(nm), vy + 98, String(nm), { size: 20, anchor: 'middle' }) : ''); });
                v += tx((vx0 + vx1) / 2, vy + 128, 'Wavelength λ (nanometres)', { size: 20, anchor: 'middle' }) + tx(14, vy + 42, '(b)', { size: 22 });
                s += `<g data-figpart="${id}:visible_spectrum">${v}</g>`;
            }
            // the marker
            const l = emLambda(p);
            if (l) {
                const m = emAt(l), x = clamp(X(l), x0, x1);
                let mk = `<path d="M${num(x, 1)},${top - 30} l-7,-12 h14 z" style="fill:var(--amber)"/>` + ln(x, top - 28, x, top + bh + 30, 'amber', 2.2);
                if (p.values !== false) {
                    const nuTxt = sci3(m.frequency_hz, 'Hz'), lTxt = lamText(l);
                    const side = x > (x0 + x1) / 2 ? 'end' : 'start', dx = side === 'end' ? -10 : 10;
                    const halo = (xx, yy, t) => `<text x="${num(xx, 1)}" y="${num(yy, 1)}" font-size="15" font-weight="700" text-anchor="${side}" style="fill:var(--amber);stroke:var(--paper, #fff);stroke-width:4;paint-order:stroke">${esc(t)}</text>`;
                    mk += halo(x + dx, top - 46, `ν = ${nuTxt}`) + halo(x + dx, top + bh + 46, `λ = ${lTxt}: ${m.region}`);
                }
                if (showVis && l >= 400e-9 && l <= 750e-9) { const vx = 160 + (l * 1e9 - 400) / 350 * 600; mk += ln(vx, 244, vx, 326, 'ink', 2.4) + `<path d="M${num(vx, 1)},242 l-6,-10 h12 z" style="fill:var(--ink)"/>`; }
                s += `<g data-figpart="${id}:marker">${mk}</g>`;
            }
            return figure(id, W, H, s, label || 'The electromagnetic spectrum');
        }
    });

    /* ================================================================ ELECTROMAGNETIC WAVE (NCERT Chem 11 Fig 2.6)
       E along z in the vertical plane, B along y in the horizontal plane, travelling along +x. In phase, perpendicular,
       and E × B points along the travel, so with E = E₀ sin(kx − ωt) ẑ the field is B = −(E₀/c) sin(kx − ωt) ŷ.
       The window is a fixed 1.2 μm of space, so a shorter wavelength fits more waves into it. */
    const EMW_WIN = 1200;                                // nm of space drawn
    function emWave(p) {
        const lam = p.wavelength_nm || 600, E0 = p.E0 || 100, nu = SCI.K.c / (lam * 1e-9);
        return { wavelength_nm: lam, frequency_hz: nu, period_s: 1 / nu, speed: SCI.K.c, E0, B0: E0 / SCI.K.c, photon_eV: SCI.K.h * nu / SCI.K.e, cycles: EMW_WIN / lam };
    }
    /* Where the wave comes from (the book: "when an electrically charged particle moves under acceleration, alternating
       electrical and magnetic fields are produced and transmitted"). A charge oscillates on an antenna, z = z₀ sin ωt, so
       its acceleration is −ω²z. The radiated field at distance x is set by the acceleration at the earlier time t − x/c,
       opposite to it, and weakens as 1/r: E ∝ sin ω(t − x/c) / r. The front moves one wavelength per oscillation: c = λ/T.
       Played from the switch-on the wave grows outward; without a time the antenna has been running for a while. */
    function emOrigin(p, id, label) {
        const w = emWave(p), W = 820, H = 470, O = [150, 215], Lx = 560, A = 120;
        const P = (x, y, z) => [O[0] + x * 0.95 - y * 0.62, O[1] + x * 0.26 - z + y * 0.42];
        const pt = q => `${num(q[0], 1)},${num(q[1], 1)}`;
        const lamPx = Lx / w.cycles, T = 2, t = p.at != null ? p.at : 1e6;      // one oscillation shown in 2 s
        const front = Math.min(Lx, (t / T) * lamPx), om = 2 * Math.PI / T;
        const x0 = 90, fall = x => x0 / (x0 + x);                                // the 1/r weakening, softened at the antenna
        const Ez = x => (x > front ? 0 : A * 0.75 * fall(x) * Math.sin(om * t - 2 * Math.PI * x / lamPx));
        let s = '';
        s += `<path d="M${pt(P(0, 0, A + 10))} L${pt(P(Lx + 20, 0, A + 10))} L${pt(P(Lx + 20, 0, -A - 10))} L${pt(P(0, 0, -A - 10))} Z" style="fill:#9EA3AB;opacity:.25"/>`;
        s += part(id, 'axes', arr(id, ...P(-10, 0, 0), ...P(Lx + 60, 0, 0), 'ink', 1.6) + tx(...P(Lx + 70, 0, -6), 'x', { size: 20 }));
        // the antenna: two rods and the charge moving on them
        const zc = 34 * Math.sin(om * t), acc = -zc;
        s += part(id, 'antenna', ln(...P(0, 0, 8), ...P(0, 0, 70), 'ink', 4) + ln(...P(0, 0, -8), ...P(0, 0, -70), 'ink', 4)
            + `<circle cx="${num(P(0, 0, zc)[0], 1)}" cy="${num(P(0, 0, zc)[1], 1)}" r="9" style="fill:var(--red)"/>` + `<text x="${num(P(0, 0, zc)[0], 1)}" y="${num(P(0, 0, zc)[1] + 5, 1)}" font-size="15" text-anchor="middle" style="fill:#fff">+</text>`
            + (Math.abs(acc) > 3 ? arr(id, P(0, 0, zc)[0] - 22, P(0, 0, zc)[1], P(0, 0, zc)[0] - 22, P(0, 0, zc)[1] - acc * 0.9, 'amber', 2.2) : '')
            + tx(P(0, 0, -96)[0], P(0, 0, -96)[1], 'charge oscillating on an antenna', { size: 14, anchor: 'middle' })
            + tx(P(0, 0, zc)[0] - 32, P(0, 0, zc)[1] - acc * 0.45, 'a', { size: 15, anchor: 'end', color: 'amber' }));
        // the field it has sent out: E arrows (and the curve) up to the front; B at right angles in the horizontal plane
        let d = '', ve = '', vb = '';
        for (let i = 0; i <= 280; i++) { const x = Lx * i / 280; if (x > front) break; d += `${i ? 'L' : 'M'}${pt(P(x, 0, Ez(x)))} `; }
        for (let i = 1; i <= 28; i++) { const x = Lx * i / 28; if (x > front) break; ve += ln(...P(x, 0, 0), ...P(x, 0, Ez(x)), 'red', 1.3); vb += ln(...P(x, 0, 0), ...P(x, -Ez(x) * 0.8, 0), 'v', 1.1); }
        s += part(id, 'magnetic_field', vb) + part(id, 'electric_field', `<path d="${d}" style="fill:none;stroke:#D7263D" stroke-width="2.4"/>${ve}`);
        if (front < Lx) s += part(id, 'front', ln(...P(front, 0, -A), ...P(front, 0, A), 'pencil', 1.4, '5 4') + tx(...P(front, 0, A + 14), 'front: x = ct', { size: 14, anchor: 'middle', color: 'pencil' }));
        // the λ the antenna makes: one oscillation sends the front one wavelength
        if (front >= lamPx * 1.6) { const xa = lamPx * 0.25, xb = xa + lamPx; s += dim(id, ...P(xa, 0, -A - 18), ...P(xb, 0, -A - 18), 'ink') + tx((P(xa, 0, -A - 30)[0] + P(xb, 0, -A - 30)[0]) / 2, (P(xa, 0, -A - 30)[1] + P(xb, 0, -A - 30)[1]) / 2 + 20, 'λ: one oscillation of the charge', { size: 14, anchor: 'middle' }); }
        s += tx(W - 10, 26, 'the field is set by the charge’s acceleration a moment earlier (t − x/c)', { size: 15, anchor: 'end' })
            + tx(W - 10, 46, 'E (red) and B (blue) travel out at c and weaken as 1/r', { size: 15, anchor: 'end', color: 'pencil' });
        return figure(id, W, H, s, label || 'An accelerating charge sends out an electromagnetic wave');
    }
    F.register('em_wave', {
        title: 'Electromagnetic wave: electric and magnetic fields at right angles, travelling together',
        use_when: 'NCERT Chem 11 Fig 2.6 and Physics 12 EM waves: E and B oscillate in phase, perpendicular to each other and to the '
            + 'direction of travel, B₀ = E₀/c, c = νλ. To understand it: change λ (more waves fit in the same space), Play to see '
            + 'the wave travel and the fields swing at one point, show the field vectors.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            wavelength_nm: { type: 'number', min: 200, max: 1200, desc: 'wavelength, nm (default 600); the drawing shows 1.2 μm of space' },
            E0: { type: 'number', min: 1, max: 1000, desc: 'electric amplitude, V/m (default 100): B₀ = E₀/c' },
            mode: { type: 'string', enum: ['wave', 'origin'], desc: '"wave" Fig 2.6 (default); "origin": where the wave comes from, a charge oscillating on an antenna sends out the fields at speed c (Play)' },
            vectors: { type: 'boolean', desc: 'draw field arrows along both curves' },
            probe: { type: 'boolean', desc: 'mark one point and its two field arrows (default on when played)' },
            values: { type: 'boolean', desc: 'false hides the numbers' },
            at: { type: 'number', min: 0, desc: 'time when played (one wave period is stretched to 2 s so it can be seen)' }
        },
        parts: 'electric_field, magnetic_field, propagation, axes, probe',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls: p => (p.wavelength_nm != null ? [{ param: 'wavelength_nm', label: 'wavelength λ', min: 300, max: 1200, step: 10, unit: 'nm' }] : [])
            .concat(p.E0 != null ? [{ param: 'E0', label: 'amplitude E₀', min: 10, max: 1000, step: 10, unit: 'V/m' }] : []),
        animate: { param: 'at', end: p => (p.mode === 'origin' ? 12 : 8), label: 't' },
        compute: emWave,
        readout(p) {
            const w = emWave(p);
            return [['wavelength λ', `${num(w.wavelength_nm, 0)} nm`], ['frequency ν = c/λ', sci3(w.frequency_hz, 'Hz')], ['one oscillation takes', sci3(w.period_s, 's')],
                ['speed', '3.00 × 10⁸ m/s (no medium needed)'], ['E₀ and B₀ = E₀/c', `${num(w.E0, 0)} V/m and ${sci3(w.B0, 'T')}`], ['photon energy hν', `${sci3(w.photon_eV, 'eV')}`]];
        },
        render(p, id, label) {
            if (p.mode === 'origin') return emOrigin(p, id, label);
            const w = emWave(p), W = 820, H = 500, O = [170, 200], Lx = 500, A = 105;
            const ph = p.at != null ? (p.at / 2) * 2 * Math.PI : 0;                 // ωt, one period per 2 s
            const P = (x, y, z) => [O[0] + x * 0.95 - y * 0.62, O[1] + x * 0.26 - z + y * 0.42];   // oblique like the book: x down-right, z up, y down-left
            const pt = q => `${num(q[0], 1)},${num(q[1], 1)}`;
            const k = 2 * Math.PI * w.cycles / Lx;
            let s = '';
            // the two planes, as in the book: vertical grey (x–z), horizontal blue (x–y)
            s += `<path d="M${pt(P(0, 0, A + 20))} L${pt(P(Lx + 30, 0, A + 20))} L${pt(P(Lx + 30, 0, -A - 20))} L${pt(P(0, 0, -A - 20))} Z" style="fill:#9EA3AB;opacity:.35"/>`;
            s += `<path d="M${pt(P(0, -A - 20, 0))} L${pt(P(Lx + 30, -A - 20, 0))} L${pt(P(Lx + 30, A + 20, 0))} L${pt(P(0, A + 20, 0))} Z" style="fill:#7CC3EA;opacity:.35"/>`;
            // axes
            s += part(id, 'axes', arr(id, ...P(-20, 0, 0), ...P(Lx + 70, 0, 0), 'ink', 1.6) + arr(id, ...P(0, 0, -10), ...P(0, 0, A + 50), 'ink', 1.6) + arr(id, ...P(0, -10, 0), ...P(0, A + 70, 0), 'ink', 1.6)
                + tx(...P(Lx + 80, 0, -6), 'x', { size: 20 }) + tx(...P(-6, 0, A + 60), 'z', { size: 20 }) + tx(...P(-12, A + 84, 0), 'y', { size: 20 }));
            // the curves (E red, B blue), sampled; B = −E/c along y
            const Ez = x => A * Math.sin(k * x - ph), By = x => -A * Math.sin(k * x - ph);
            let dE = '', dB = '';
            for (let i = 0; i <= 240; i++) { const x = Lx * i / 240; dE += `${i ? 'L' : 'M'}${pt(P(x, 0, Ez(x)))} `; dB += `${i ? 'L' : 'M'}${pt(P(x, By(x), 0))} `; }
            let ve = '', vb = '';
            if (p.vectors) for (let i = 1; i < 24; i++) { const x = Lx * i / 24; ve += ln(...P(x, 0, 0), ...P(x, 0, Ez(x)), 'red', 1.2); vb += ln(...P(x, 0, 0), ...P(x, By(x), 0), 'v', 1.2); }
            s += part(id, 'magnetic_field', `<path d="${dB}" style="fill:none;stroke:#1F78C8" stroke-width="2.4"/>${vb}`);
            s += part(id, 'electric_field', `<path d="${dE}" style="fill:none;stroke:#D7263D" stroke-width="2.4"/>${ve}`);
            // a probe point: the fields there swing up and down in time, the wave itself moves on
            if (p.probe || (p.probe !== false && p.at != null)) {
                const xp = Lx * 0.18, e = Ez(xp), b = By(xp);
                const pp = P(xp, 0, 0);
                s += part(id, 'probe', `<circle cx="${num(pp[0], 1)}" cy="${num(pp[1], 1)}" r="4" style="fill:var(--ink)"/>` + arr(id, ...P(xp, 0, 0), ...P(xp, 0, e), 'red', 2.6) + arr(id, ...P(xp, 0, 0), ...P(xp, b, 0), 'v', 2.6)
                    + tx(...P(xp - 8, 0, -A - 40), 'one point: E and B swing in step', { size: 14, anchor: 'middle', color: 'pencil' }));
            }
            // the book's labels
            s += part(id, 'electric_field', tx(...P(Lx * 0.58, 0, A + 60), 'Electric field component', { size: 16, anchor: 'middle', color: 'red' }));
            s += part(id, 'magnetic_field', tx(...P(70, A + 60, -40), 'Magnetic field component', { size: 16, color: 'v' }));
            s += part(id, 'propagation', tx(...P(Lx + 92, 0, 6), 'Direction of', { size: 15 }) + tx(...P(Lx + 92, 0, -14), 'propagation', { size: 15 }));
            if (p.values !== false) s += tx(W - 10, H - 10, `λ = ${num(w.wavelength_nm, 0)} nm, 1.2 μm of space shown; E ⊥ B ⊥ direction of travel`, { size: 14, anchor: 'end', color: 'pencil' });
            return figure(id, W, H, s, label || 'The electric and magnetic field components of an electromagnetic wave');
        }
    });

    /* ================================================================ BLACK-BODY RADIATION (NCERT Chem 11 Figs 2.8, 2.8 a)
       Planck's law B(λ, T) = 2hc²/λ⁵ / (e^(hc/λkT) − 1), drawn with real numbers (kW m⁻² sr⁻¹ nm⁻¹). The book's picture
       implies about 1900 K and 3600 K, where the cooler curve would be 20 times lower and hardly visible; 3000 K and 4000 K
       keep both readable with the peaks in the book's place. "classical" adds Rayleigh–Jeans (2ckT/λ⁴): right at long
       wavelengths, unbounded in the ultraviolet — the failure that needed Planck's quantum E = hν.
       mode "cavity" (Fig 2.8 a): a ray entering a small hole bounces inside, a part absorbed at each wall. */
    const BB_ABSORB = 0.3;                                 // fraction a wall absorbs per bounce (illustrative)
    function bbFacts(T) {
        const K = SCI.K, lmax = K.bWien / T;
        return { T, peak_nm: lmax * 1e9, peak_radiance: SCI.planck(lmax, T) * 1e-12, total_W_m2: K.sigma * Math.pow(T, 4), glow: SCI.hex(SCI.blackbodyRGB(T)) };
    }
    function renderCavity(p, id, label) {
        const W = 560, H = 420, cx = 250, cy = 210, R = 160, t = p.at, steps = 11, shown = t == null ? steps : Math.min(steps, Math.floor(t / 0.6) + 1);
        const pt = a => [cx + R * Math.cos(a), cy - R * Math.sin(a)];
        let s = `<circle cx="${cx}" cy="${cy}" r="${R}" style="fill:#F7F5F1;stroke:var(--ink)" stroke-width="2.4"/>`;
        s += `<line x1="${cx + R - 3}" y1="${cy - 9}" x2="${cx + R - 3}" y2="${cy + 9}" style="stroke:#F7F5F1" stroke-width="8"/>` + tx(cx + R + 10, cy - 18, 'small hole', { size: 15 });
        // the ray: in through the hole, then chords turning by a fixed angle (each reflection keeps the angle with the wall)
        let a = 0.03, power = 1, path = '';
        path += arr(id, cx + R + 120, cy - 4, cx + R, cy - 4, 'red', 2.4);
        const turn = 2.42;                                   // radians between successive wall points
        for (let i = 0; i < shown; i++) {
            const A = pt(a + (i ? 0 : Math.PI) * 0), B = pt(a + turn), op = Math.max(0.08, power);
            path += `<line x1="${num(i ? A[0] : cx + R, 1)}" y1="${num(i ? A[1] : cy - 4, 1)}" x2="${num(B[0], 1)}" y2="${num(B[1], 1)}" style="stroke:var(--red);opacity:${num(op, 2)}" stroke-width="${num(1 + 1.6 * op, 2)}" marker-end="url(#${id}-a)"/>`;
            power *= 1 - BB_ABSORB; a += turn;
        }
        s += part(id, 'ray', path) + part(id, 'cavity', '');
        s += tx(W / 2, H - 34, `each bounce the wall absorbs ${Math.round(BB_ABSORB * 100)}%: after ${shown} bounce${shown > 1 ? 's' : ''} ${(Math.pow(1 - BB_ABSORB, shown) * 100).toFixed(1)}% is left`, { size: 15, anchor: 'middle' });
        s += tx(W / 2, H - 12, 'almost nothing comes back out: the hole absorbs like a perfect black body', { size: 14, anchor: 'middle', color: 'pencil' });
        return figure(id, W, H, s, label || 'Black body: a cavity with a small hole');
    }
    F.register('blackbody', {
        title: 'Black-body radiation: Planck\'s intensity–wavelength curves (and the cavity black body)',
        use_when: 'NCERT Chem 11 Figs 2.8 and 2.8 a; Physics 11 thermal radiation: the curves rise, peak and fall; the peak moves to '
            + 'shorter λ as T rises (Wien, λmax T = 2.898 mm K); total power σT⁴; the glow colour; why classical physics failed '
            + '(Rayleigh–Jeans, the ultraviolet catastrophe) and Planck\'s E = hν fixed it; a cavity with a small hole as a black body.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            mode: { type: 'string', enum: ['curves', 'cavity'], desc: '"curves" Fig 2.8 (default); "cavity" Fig 2.8 a' },
            T: { type: 'array', desc: 'temperatures, K (1–3 of them, 300–12000); default [3000, 4000] (T₁ < T₂, as in the book)' },
            classical: { type: 'boolean', desc: 'add the classical Rayleigh–Jeans prediction for the hottest curve (the "why")' },
            lambda_max_nm: { type: 'number', min: 500, max: 10000, desc: 'right end of the wavelength axis (default 3000 nm, as in the book)' },
            visible: { type: 'boolean', desc: 'shade the visible band (default true)' },
            values: { type: 'boolean', desc: 'false hides the axis numbers and readings (for a question)' },
            at: { type: 'number', min: 0, desc: 'cavity mode, time when played: the ray bounces' }
        },
        parts: 'curve-1, curve-2 …, peaks, classical, visible_band, axes; ray, cavity (cavity mode)',
        example: {},
        validate(p) {
            const e = checkParams(this.params, p);
            (p.T || []).forEach(T => { if (typeof T !== 'number' || T < 300 || T > 12000) e.push('each T must be 300–12000 K'); });
            if (p.T && (p.T.length < 1 || p.T.length > 3)) e.push('give 1–3 temperatures');
            return e;
        },
        controls: p => (p.mode === 'cavity' ? [] : (p.T || [3000, 4000]).map((T, i) => ({ param: `T.${i}`, label: `T${(p.T || [1, 2]).length > 1 ? SUB[i + 1] || i + 1 : ''}`, min: 500, max: 8000, step: 50, unit: 'K' }))),
        animate: { param: 'at', end: p => (p.mode === 'cavity' ? 7 : 0), label: 't' },
        compute(p) { return p.mode === 'cavity' ? { absorbed_per_bounce: BB_ABSORB } : { curves: (p.T || [3000, 4000]).map(bbFacts), wien_mK: SCI.K.bWien * 1e3 }; },
        readout(p) {
            if (p.mode === 'cavity') return [['after 10 bounces', `${(Math.pow(1 - BB_ABSORB, 10) * 100).toFixed(1)}% of the ray is left`]];
            const c = this.compute(p);
            const glowName = T => (T < 800 ? 'no visible glow (infrared)' : T < 1100 ? 'dull red' : T < 1800 ? 'red' : T < 3000 ? 'orange' : T < 4500 ? 'yellow-white' : T < 7000 ? 'white' : 'blue-white');
            return c.curves.flatMap((f, i) => [[`T = ${f.T} K: peak (Wien)`, `${Math.round(f.peak_nm)} nm`], [`total σT⁴`, sci3(f.total_W_m2, 'W/m²')], ['glows', glowName(f.T)]])
                .concat([['λmax × T', `${num(c.wien_mK, 3)} mm K, the same for every T`, 'good']]);
        },
        render(p, id, label) {
            if (p.mode === 'cavity') return renderCavity(p, id, label);
            const Ts = (p.T || [3000, 4000]).slice().sort((a, b) => a - b), lmaxAx = p.lambda_max_nm || 3000;
            const W = 640, H = 470, x0 = 90, x1 = 590, y0 = 400, y1 = 60;
            const peakAll = Math.max(...Ts.map(T => SCI.planck(SCI.K.bWien / T, T))) * 1e-12;   // kW m⁻² sr⁻¹ nm⁻¹
            const tk = niceTicks(0, peakAll * 1.12, 5), stp = tk.length > 1 ? tk[1] - tk[0] : peakAll / 4, ymax = Math.ceil(peakAll * 1.12 / stp) * stp;
            const X = nm => x0 + nm / lmaxAx * (x1 - x0), Y = v => y0 - v / ymax * (y0 - y1);
            let s = `<rect x="${x0}" y="${y1 - 10}" width="${x1 - x0}" height="${y0 - y1 + 10}" style="fill:#FDF6D8"/>`;
            if (p.visible !== false) for (let nm = 400; nm < Math.min(750, lmaxAx); nm += 5) s += `<rect x="${num(X(nm), 1)}" y="${y1 - 10}" width="${num(X(nm + 5) - X(nm) + 0.3, 2)}" height="${y0 - y1 + 10}" style="fill:${SCI.wavelengthColour(nm)};opacity:.13"/>`;
            // axes and ticks (numbers from Planck's law)
            let ax = ln(x0, y0, x1 + 10, y0, 'ink', 1.6) + ln(x0, y0, x0, y1 - 14, 'ink', 1.6);
            const xt = niceTicks(0, lmaxAx, 4);
            xt.forEach(v => { if (v > 0) ax += ln(X(v), y0, X(v), y0 + 6, 'ink', 1) + (p.values !== false ? tx(X(v), y0 + 24, String(v), { size: 16, anchor: 'middle' }) : ''); });
            niceTicks(0, ymax, 5).forEach(v => { if (v > 0) ax += ln(x0 - 6, Y(v), x0, Y(v), 'ink', 1) + (p.values !== false ? tx(x0 - 10, Y(v) + 5, num(v, 2), { size: 15, anchor: 'end' }) : ''); });
            ax += tx((x0 + x1) / 2, y0 + 50, 'Wavelength λ (nm)  →', { size: 17, anchor: 'middle' });
            ax += `<text transform="translate(26 ${(y0 + y1) / 2}) rotate(-90)" font-size="16" text-anchor="middle" style="fill:var(--ink)">Intensity${p.values !== false ? ' (kW m⁻² sr⁻¹ nm⁻¹)' : ''}  →</text>`;
            s += part(id, 'axes', ax);
            const cols = ['#1F78C8', '#C8102E', '#B7791F'];
            // the classical prediction (Rayleigh–Jeans) for the hottest curve
            if (p.classical) {
                const T = Ts[Ts.length - 1]; let d = '', started = false;
                for (let nm = lmaxAx; nm >= 20; nm -= lmaxAx / 300) { const v = SCI.rayleighJeans(nm * 1e-9, T) * 1e-12; if (v > ymax * 1.05) { d += `L${num(X(nm), 1)},${y1 - 10}`; break; } d += `${started ? 'L' : 'M'}${num(X(nm), 1)},${num(Y(v), 1)} `; started = true; }
                s += part(id, 'classical', `<path d="${d}" style="fill:none;stroke:var(--pencil)" stroke-width="2" stroke-dasharray="7 5"/>`
                    + tx(x1 - 8, y1 + 64, 'classical (Rayleigh–Jeans): no peak,', { size: 14, anchor: 'end', color: 'pencil' }) + tx(x1 - 8, y1 + 82, 'rises without limit towards the UV', { size: 14, anchor: 'end', color: 'pencil' }));
            }
            Ts.forEach((T, i) => {
                let d = '';
                for (let k = 1; k <= 400; k++) { const nm = lmaxAx * k / 400, v = SCI.planck(nm * 1e-9, T) * 1e-12; d += `${k > 1 ? 'L' : 'M'}${num(X(nm), 1)},${num(Y(Math.min(v, ymax * 1.02)), 1)} `; }
                const f = bbFacts(T), col = Ts.length === 2 ? cols[i] : cols[i % 3];
                let g = `<path d="${d}" style="fill:none;stroke:${col}" stroke-width="2.6"/>`;
                if (f.peak_nm < lmaxAx) g += `<circle cx="${num(X(f.peak_nm), 1)}" cy="${num(Y(f.peak_radiance), 1)}" r="4" style="fill:${col}"/>` + ln(X(f.peak_nm), Y(f.peak_radiance), X(f.peak_nm), y0, 'pencil', 1, '3 3');
                const name = Ts.length === 2 ? `T${SUB[i + 1]}` : '';
                const lx = Math.min(x1 - 70, X(f.peak_nm) + 6), ly = Y(f.peak_radiance) - 12;
                g += tx(lx, ly, p.values !== false ? `${name}${name ? ' = ' : ''}${T} K` : name, { size: 17 })
                    + `<circle cx="${num(lx - 14, 1)}" cy="${num(ly - 5, 1)}" r="7" style="fill:${f.glow};stroke:var(--pencil)" stroke-width="0.8"/>`;
                s += part(id, `curve-${i + 1}`, g);
            });
            if (Ts.length === 2) s += tx(x1 - 10, y1 + 36, 'T₂ > T₁', { size: 18, anchor: 'end' });
            return figure(id, W, H, s, label || 'Wavelength–intensity relationship');
        }
    });

    /* ================================================================ APPARATUS PARTS (shared by the Ch 2 apparatus tools)
       Shaded glass, electrodes, a high-voltage supply, a battery, an ammeter, plates and screens, drawn the same way in
       every figure so a student recognises them from one figure to the next. */
    const APP = {
        defs: id => `<defs><linearGradient id="${id}-glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EAF3FA"/><stop offset="0.35" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C9DCEA"/></linearGradient>`
            + `<linearGradient id="${id}-metal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8D939C"/><stop offset="0.5" stop-color="#D7DBE0"/><stop offset="1" stop-color="#7C828B"/></linearGradient>`
            + `<radialGradient id="${id}-glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#E9FFC8"/><stop offset="0.55" stop-color="#9BE36A" stop-opacity=".8"/><stop offset="1" stop-color="#5CC23E" stop-opacity="0"/></radialGradient></defs>`,
        // a tube with rounded ends (x0..x1, centre y, half-height r) and an optional stem going up at sx
        tube(id, x0, x1, y, r, sx) {
            let d = `M${x0 + r},${y - r} L${x1 - r},${y - r} A${r},${r} 0 0 1 ${x1 - r},${y + r} L${x0 + r},${y + r} A${r},${r} 0 0 1 ${x0 + r},${y - r} Z`;
            let s = `<path d="${d}" style="fill:url(#${id}-glass);stroke:var(--ink)" stroke-width="1.8"/>`;
            if (sx != null) s += `<path d="M${sx - 6},${y - r} V${y - r - 34} M${sx + 6},${y - r} V${y - r - 34}" style="fill:none;stroke:var(--ink)" stroke-width="1.8"/>`
                + `<rect x="${sx - 5}" y="${y - r - 2}" width="10" height="5" style="fill:#F2F7FB"/>`;
            return s;
        },
        sign: (x, y, plus) => `<circle cx="${x}" cy="${y}" r="9" style="fill:var(--paper, #fff);stroke:var(--ink)" stroke-width="1.6"/>${ln(x - 5, y, x + 5, y, 'ink', 1.8)}${plus ? ln(x, y - 5, x, y + 5, 'ink', 1.8) : ''}`,
        // a high-voltage supply (cells) drawn at (x, y), terminals to the left (−) and right (+)
        cells(x, y, n = 3) { let s = ''; for (let i = 0; i < n; i++) s += ln(x + i * 9, y - 9, x + i * 9, y + 9, 'ink', 1.6) + ln(x + i * 9 + 4, y - 5, x + i * 9 + 4, y + 5, 'ink', 3); return s; },
        ammeter: (x, y) => `<circle cx="${x}" cy="${y}" r="16" style="fill:#F4F6F8;stroke:var(--ink)" stroke-width="1.6"/>${ln(x, y + 6, x + 8, y - 9, 'ink', 1.6)}<text x="${x}" y="${y + 13}" font-size="9" text-anchor="middle" style="fill:var(--ink)">A</text>`
    };

    /* ================================================================ CATHODE RAY DISCHARGE TUBE (NCERT Chem 11 Figs 2.1 a, b)
       Electrons leave the cathode (−) and move to the anode (+); they are invisible and are seen only where they make a
       coating glow. A discharge needs a low pressure and a high voltage. The stages as air is pumped out are the usual
       ones (about): ordinary pressure — nothing; ~1–10 mmHg — the gas glows; ~0.01 mmHg — the tube goes dark and the
       cathode rays reach the far end, where the glass or coating glows. e/m of the particles is the same for every gas
       and electrode (they are electrons). */
    const DT_STAGES = [[760, 'ordinary pressure: no current, no glow'], [10, 'the gas glows: a discharge'], [0.01, 'tube dark: cathode rays reach the end']];
    function dtStage(p) {
        const mm = p.pressure_mmHg != null ? p.pressure_mmHg : 0.01, kv = p.voltage_kV != null ? p.voltage_kV : 10;
        if (kv < 1) return { k: 0, why: 'voltage too low: no discharge', mm, kv };
        return mm > 50 ? { k: 0, why: DT_STAGES[0][1], mm, kv } : mm > 0.1 ? { k: 1, why: DT_STAGES[1][1], mm, kv } : { k: 2, why: DT_STAGES[2][1], mm, kv };
    }
    F.register('discharge_tube', {
        title: 'Cathode ray discharge tube (with a perforated anode and fluorescent coating)',
        use_when: 'NCERT Chem 11 Figs 2.1 a, b: cathode rays go from cathode (−) to anode (+), in straight lines, seen only where they '
            + 'make a fluorescent coating glow; discharge needs low pressure and high voltage; the same rays for any gas (electrons). '
            + 'To understand it: pump the air out and raise the voltage (sliders), Play to see electrons stream out.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            anode: { type: 'string', enum: ['plate', 'perforated'], desc: '"plate" Fig 2.1 a (default); "perforated" Fig 2.1 b with the fluorescent coating' },
            pressure_mmHg: { type: 'number', min: 0.001, max: 760, desc: 'gas pressure in the tube, mmHg (a slider; default 0.01)' },
            voltage_kV: { type: 'number', min: 0, max: 30, desc: 'voltage across the electrodes, kV (a slider; default 10)' },
            gas: { type: 'string', enum: ['air', 'hydrogen', 'neon'], desc: 'gas left in the tube (the rays do not depend on it)' },
            electrons: { type: 'boolean', desc: 'show the electrons as − dots (default on when played)' },
            values: { type: 'boolean', desc: 'false hides the readings' },
            at: { type: 'number', min: 0, desc: 'time when played: electrons stream from the cathode' }
        },
        parts: 'cathode, anode, tube, pump, supply, coating, rays',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls: p => (p.pressure_mmHg != null ? [{ param: 'pressure_mmHg', label: 'pressure (mmHg)', min: 0.01, max: 760, step: 0.01 }] : [])
            .concat(p.voltage_kV != null ? [{ param: 'voltage_kV', label: 'voltage', min: 0, max: 20, step: 0.5, unit: 'kV' }] : []),
        animate: { param: 'at', end: () => 6, label: 't' },
        compute(p) { const st = dtStage(p); return { stage: st.why, discharge: st.k > 0, cathode_rays_reach_end: st.k === 2, e_over_m: SCI.K.e / SCI.K.me, gas: p.gas || 'air' }; },
        readout(p) {
            const c = this.compute(p);
            return [['in the tube', c.stage, c.discharge ? 'good' : 'bad'], ['gas', c.gas], ['e/m of the rays', `${sci3(c.e_over_m, 'C/kg')}, the same for every gas`]];
        },
        render(p, id, label) {
            const W = 640, H = 320, perf = p.anode === 'perforated', st = dtStage(p);
            const y = 110, x0 = 90, x1 = perf ? 560 : 520, r = 24, xc = 125, xa = perf ? 470 : 480, sx = 330;
            let s = APP.defs(id);
            // the glowing gas at middling pressure, a pale column between the electrodes
            const body = APP.tube(id, x0, x1, y, r, sx);
            s += part(id, 'tube', body);
            if (st.k === 1) s += `<rect x="${xc + 6}" y="${y - r + 5}" width="${xa - xc - 10}" height="${2 * r - 10}" rx="8" style="fill:${p.gas === 'neon' ? '#FF8A50' : p.gas === 'hydrogen' ? '#D88BD8' : '#B9A7F5'};opacity:.55"/>`;
            s += part(id, 'pump', tx(sx, y - r - 52, 'To vacuum pump', { size: 15, anchor: 'middle' }) + arr(id, sx, y - r - 30, sx, y - r - 44, 'ink', 1.4));
            // electrodes
            s += part(id, 'cathode', `<rect x="${xc - 2}" y="${y - 15}" width="5" height="30" style="fill:#2B7BC9"/>` + ln(x0 + 2, y, xc - 2, y, 'ink', 1.6) + APP.sign(x0 - 4, y - 22, false) + tx(x0 - 18, y - 18, 'cathode', { size: 15, anchor: 'end' }));
            if (perf) {
                s += part(id, 'anode', `<path d="M${xa},${y - 18} V${y - 3} M${xa},${y + 3} V${y + 18}" style="stroke:#D7263D" stroke-width="4" stroke-dasharray="4 2"/>`);
                s += part(id, 'coating', `<path d="M${x1 - r},${y - r + 2} A${r - 2},${r - 2} 0 0 1 ${x1 - r},${y + r - 2}" style="fill:none;stroke:#F2B51B" stroke-width="5"/>`
                    + tx(x1 - 30, y - r - 30, 'Fluorescent', { size: 14, anchor: 'end' }) + tx(x1 - 30, y - r - 15, 'coating', { size: 14, anchor: 'end' }) + ln(x1 - 26, y - r - 12, x1 - 6, y - 10, 'ink', 1.2));
            } else s += part(id, 'anode', `<rect x="${xa - 2}" y="${y - 15}" width="5" height="30" style="fill:#D7263D"/>`);
            s += part(id, 'anode', ln(x1 - 2, y, x1 + 28, y, 'ink', 1.6) + APP.sign(x1 + 6, y + (perf ? 28 : -22), true) + tx(x1 + 20, y + (perf ? 33 : -18), 'anode', { size: 15 }));
            // the circuit and the supply
            const by = 250, bx = 315;
            s += part(id, 'supply', `<path d="M${x0 + 2},${y} H${x0 - 34} V${by} H${bx} M${bx + 30},${by} H${x1 + 28} V${y}" style="fill:none;stroke:var(--ink)" stroke-width="1.6"/>` + APP.cells(bx + 2, by) + tx(bx + 14, by + 30, 'High voltage', { size: 15, anchor: 'middle' }));
            // the rays: invisible in the gas, seen only where they hit the end (or the coating)
            if (st.k === 2) {
                const end = perf ? x1 - r + 2 : x1 - 4;
                if (perf) s += part(id, 'rays', `<ellipse cx="${end}" cy="${y}" rx="10" ry="9" style="fill:url(#${id}-glow)"/>`);   // through the hole: a bright spot on the coating
                const t = p.at, show = p.electrons || (p.electrons !== false && t != null);
                if (show) {
                    let dots = '';
                    for (let i = 0; i < 9; i++) { const ph = ((t || 0) * 0.9 + i / 9) % 1, x = xc + 6 + ph * (end - xc - 10), yy = y + ((i * 37) % 9 - 4) * (x > xa && perf ? 0.3 : 1.6);
                        if (!perf && x > xa - 4) continue; dots += `<circle cx="${num(x, 1)}" cy="${num(yy, 1)}" r="4" style="fill:#2B7BC9"/><text x="${num(x, 1)}" y="${num(yy + 3, 1)}" font-size="8" text-anchor="middle" style="fill:#fff">−</text>`; }
                    s += part(id, 'electrons', dots);
                }
            }
            if (p.values !== false && (p.pressure_mmHg != null || p.voltage_kV != null)) s += tx(W - 10, H - 12, `${st.mm} mmHg, ${st.kv} kV: ${st.why}`, { size: 14, anchor: 'end', color: st.k ? 'ink' : 'red' });
            return figure(id, W, H, s, label || (perf ? 'A cathode ray discharge tube with perforated anode' : 'A cathode ray discharge tube'));
        }
    });

    /* ================================================================ THOMSON'S e/m APPARATUS (NCERT Chem 11 Fig 2.2)
       Electrons accelerated through V_a: v = √(2eV_a/m). Plates of length L, gap d, voltage V_p give E = V_p/d and a
       spot shift y_E = (e/m) E L (L/2 + D)/v² towards the + plate (A); the magnet alone gives y_B = −(e/m) B L (L/2 + D)/v
       (C); when eE = evB the forces cancel and the beam goes straight (B). Thomson's working: v = E/B at balance, then
       e/m = y_E E / (B² L (L/2 + D)). Default sizes: L = 5 cm, d = 1 cm, D = 15 cm (screen distance from the plates). */
    const TH_L = 0.05, TH_d = 0.01, TH_D = 0.15;
    function thomsonEM(p) {
        const em = SCI.K.e / SCI.K.me, Va = p.V_accel || 2000, Vp = p.V_plates != null ? p.V_plates : 100;
        const B = p.B_mT != null ? p.B_mT * 1e-3 : (Vp / TH_d) / Math.sqrt(2 * em * Va);      // default: exactly the balancing field
        const field = p.field || 'both', useE = field === 'electric' || field === 'both', useB = field === 'magnetic' || field === 'both';
        const v = Math.sqrt(2 * em * Va), E = Vp / TH_d, arm = TH_L * (TH_L / 2 + TH_D);
        const yE = useE ? em * E * arm / (v * v) : 0, yB = useB ? -em * B * arm / v : 0, y = yE + yB;   // small-angle deflections
        const Bbal = E / v, yEonly = em * E * arm / (v * v), emFound = Bbal > 0 ? yEonly * E / (Bbal * Bbal * arm) : null;
        return { v, E, B, Va, Vp, field, y_cm: y * 100, yE_cm: yE * 100, yB_cm: yB * 100, B_balance_mT: Bbal * 1e3, balanced: useE && useB && Math.abs(y) < 0.0005,
            forces: { electric_N: useE ? SCI.K.e * E : 0, magnetic_N: useB ? SCI.K.e * v * B : 0 }, e_over_m: emFound, e_over_m_true: em };
    }
    F.register('thomson_em', {
        title: 'Thomson\'s apparatus for e/m: a cathode-ray beam between charged plates and a magnet',
        use_when: 'NCERT Chem 11 Fig 2.2 (spot at A with the electric field only, C with the magnetic only, B when balanced); '
            + 'Physics 12 moving charges. To understand it: change the plate voltage, B and the accelerating voltage; the spot '
            + 'moves by the real amount; at balance v = E/B and e/m comes out as 1.76 × 10¹¹ C/kg; "why" shows the two forces.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            field: { type: 'string', enum: ['both', 'electric', 'magnetic', 'none'], desc: 'which fields are on (default both, balanced: spot at B)' },
            V_plates: { type: 'number', min: 0, max: 500, desc: 'voltage across the plates, V (a slider; default 100)' },
            B_mT: { type: 'number', min: 0, max: 2, desc: 'magnetic field, mT (a slider; default: the field that balances E)' },
            V_accel: { type: 'number', min: 200, max: 10000, desc: 'accelerating voltage, V (default 2000)' },
            why: { type: 'boolean', desc: 'show one electron between the plates with its two forces' },
            points: { type: 'boolean', desc: 'mark A, B and C on the screen (default true, as in the book)' },
            values: { type: 'boolean', desc: 'false hides the readings' }
        },
        parts: 'cathode, anode, plates, magnet, beam, screen, forces',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls: p => [p.V_plates != null && { param: 'V_plates', label: 'plate voltage', min: 0, max: 300, step: 5, unit: 'V' }, p.B_mT != null && { param: 'B_mT', label: 'magnetic field B', min: 0, max: 1.2, step: 0.01, unit: 'mT' },
            p.V_accel != null && { param: 'V_accel', label: 'accelerating voltage', min: 500, max: 5000, step: 100, unit: 'V' }].filter(Boolean),
        compute: thomsonEM,
        readout(p) {
            const c = thomsonEM(p);
            return [['electron speed v = √(2eV/m)', sci3(c.v, 'm/s')], ['spot shift', `${num(c.y_cm, 2)} cm${c.balanced ? ' (balanced: at B)' : c.y_cm > 0.05 ? ' up (towards A)' : c.y_cm < -0.05 ? ' down (towards C)' : ''}`, c.balanced ? 'good' : undefined],
                ['forces eE and evB', `${sci3(c.forces.electric_N, 'N')} and ${sci3(c.forces.magnetic_N, 'N')}`], ['B that balances E', `${num(c.B_balance_mT, 3)} mT (then v = E/B)`],
                ['e/m from the measurement', `${sci3(c.e_over_m, 'C/kg')} (NCERT 1.758820 × 10¹¹)`, 'good']];
        },
        render(p, id, label) {
            const c = thomsonEM(p), W = 860, H = 470, yb = 250;
            let s = APP.defs(id) + `<defs><linearGradient id="${id}-scr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FCE6B8"/><stop offset="1" stop-color="#F6C97E"/></linearGradient>`
                + `<linearGradient id="${id}-mag" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#A3A8AF"/><stop offset="1" stop-color="#6E747C"/></linearGradient></defs>`;
            // the tube: a neck from the cathode, widening into a cone to the screen
            s += part(id, 'tube', `<path d="M70,${yb - 46} L270,${yb - 46} L640,${yb - 170} M70,${yb + 46} L270,${yb + 46} L640,${yb + 170} M70,${yb - 46} A40,46 0 0 0 70,${yb + 46}" style="fill:none;stroke:var(--ink)" stroke-width="1.6"/>`);
            // screen: an ellipse seen at an angle, ±6 cm drawn as ±150 px
            const scx = 660, kpx = 150 / 6;
            s += part(id, 'screen', `<ellipse cx="${scx + 10}" cy="${yb}" rx="58" ry="174" style="fill:#F2B06A"/><ellipse cx="${scx}" cy="${yb}" rx="56" ry="170" style="fill:url(#${id}-scr);stroke:var(--ink)" stroke-width="1.4"/>`
                + tx(scx + 30, yb + 205, 'Fluorescent screen', { size: 20, anchor: 'middle' }) + ln(scx + 6, yb + 186, scx - 6, yb + 140, 'ink', 1.2));
            // cathode and anode discs with the battery between them
            s += part(id, 'cathode', `<ellipse cx="100" cy="${yb}" rx="8" ry="20" style="fill:url(#${id}-metal);stroke:var(--ink)" stroke-width="1"/>` + tx(84, yb - 64, 'Cathode', { size: 20, anchor: 'middle' }) + ln(88, yb - 58, 98, yb - 22, 'ink', 1.1));
            s += part(id, 'anode', `<ellipse cx="190" cy="${yb}" rx="10" ry="32" style="fill:url(#${id}-metal);stroke:var(--ink)" stroke-width="1"/><ellipse cx="190" cy="${yb}" rx="3" ry="5" style="fill:#555"/>` + tx(200, yb - 64, 'Anode', { size: 20, anchor: 'middle' }) + ln(196, yb - 58, 192, yb - 34, 'ink', 1.1));
            s += part(id, 'supply', `<path d="M100,${yb + 20} V${yb + 100} H130 M160,${yb + 100} H190 V${yb + 32}" style="fill:none;stroke:var(--ink)" stroke-width="1.4"/>` + APP.cells(134, yb + 100, 3));
            // plates (+ top, blue; − bottom, orange) and the magnet behind them
            const px0 = 330, px1 = 450;
            s += part(id, 'magnet', `<path d="M${px0 - 10},${yb - 70} h40 v-30 h70 v240 h-70 v-30 h-40 Z" style="fill:url(#${id}-mag);stroke:var(--ink)" stroke-width="1"/>`
                + `<text x="${px0 + 78}" y="${yb - 77}" font-size="19" font-weight="700" style="fill:#fff">N</text><text x="${px0 + 8}" y="${yb + 64}" font-size="19" font-weight="700" style="fill:#fff">S</text>`
                + tx(px0 + 70, yb + 200, 'Magnet', { size: 20, anchor: 'middle' }));
            s += part(id, 'plates', `<path d="M${px0},${yb - 42} L${px1},${yb - 42} L${px1 + 30},${yb - 60} L${px0 + 30},${yb - 60} Z" style="fill:#62C2F0;stroke:var(--ink)" stroke-width="1"/>`
                + `<path d="M${px0},${yb + 42} L${px1},${yb + 42} L${px1 + 30},${yb + 24} L${px0 + 30},${yb + 24} Z" style="fill:#F2B31B;stroke:var(--ink)" stroke-width="1"/>`
                + ln(px0 + 60, yb - 60, px0 + 60, yb - 120, '#2B9BE0', 3) + tx(px0 + 50, yb - 112, '+', { size: 20, anchor: 'end' })
                + ln(px0 + 60, yb + 42, px0 + 60, yb + 110, 'red', 3) + tx(px0 + 50, yb + 108, '−', { size: 20, anchor: 'end' }));
            // the beam: straight, bent between the plates, straight to the screen; screen y from the real deflection
            const yScr = yb - clamp(c.y_cm, -6.5, 6.5) * kpx, yExit = yb - (yScr - yb) * -1 * (TH_L / 2) / (TH_L / 2 + TH_D);
            const yOut = yb + (yScr - yb) * (TH_L / 2) / (TH_L / 2 + TH_D);
            let beam = `<path d="M108,${yb} L${px0},${yb} Q${(px0 + px1) / 2},${yb} ${px1},${num(yOut, 1)} L${scx - 4},${num(yScr, 1)}" style="fill:none;stroke:#E8262E" stroke-width="5" stroke-linecap="round"/>`;
            beam += `<circle cx="${scx - 2}" cy="${num(yScr, 1)}" r="6" style="fill:#E8262E"/>`;
            s += part(id, 'beam', beam);
            // the book's points: A (electric only), B (balanced / none), C (magnetic only)
            if (p.points !== false) {
                const P = (yy, l) => `<circle cx="${scx + 6}" cy="${num(yy, 1)}" r="4" style="fill:#C8102E"/>` + tx(scx + 18, yy + 6, l, { size: 17 });
                const cE = thomsonEM(Object.assign({}, p, { field: 'electric' })), cB = thomsonEM(Object.assign({}, p, { field: 'magnetic' }));
                s += part(id, 'points', P(yb - clamp(cE.y_cm, -6.5, 6.5) * kpx, 'A') + P(yb, 'B') + P(yb - clamp(cB.y_cm, -6.5, 6.5) * kpx, 'C'));
            }
            // the why: one electron between the plates and its two forces (electric up to +, magnetic down)
            if (p.why) {
                const ex = (px0 + px1) / 2, ey = yb + (yOut - yb) * 0.25, kf = 34 / Math.max(c.forces.electric_N, c.forces.magnetic_N, 1e-30);
                s += part(id, 'forces', `<circle cx="${ex}" cy="${num(ey, 1)}" r="7" style="fill:#2B7BC9"/><text x="${ex}" y="${num(ey + 4, 1)}" font-size="11" text-anchor="middle" style="fill:#fff">−</text>`
                    + (c.forces.electric_N ? arr(id, ex, ey - 8, ex, ey - 8 - c.forces.electric_N * kf, 'v', 2.6) + tx(ex + 8, ey - 20 - c.forces.electric_N * kf * 0.5, 'eE', { size: 16, color: 'v' }) : '')
                    + (c.forces.magnetic_N ? arr(id, ex, ey + 8, ex, ey + 8 + c.forces.magnetic_N * kf, 'red', 2.6) + tx(ex + 8, ey + 22 + c.forces.magnetic_N * kf * 0.5, 'evB', { size: 16, color: 'red' }) : ''));
            }
            if (p.values !== false && (p.V_plates != null || p.B_mT != null || p.field)) s += tx(W - 10, 26, `spot ${c.balanced ? 'at B: eE = evB' : `${num(c.y_cm, 2)} cm from B`}`, { size: 16, anchor: 'end', color: c.balanced ? 'green' : 'ink' });
            return figure(id, W, H, s, label || 'The apparatus to determine the charge to the mass ratio of electron');
        }
    });

    /* ================================================================ MILLIKAN'S OIL DROP (NCERT Chem 11 Fig 2.3)
       Forces on a drop of radius r and charge q = ne between plates d apart at voltage V (top plate +): weight mg down,
       electric force qE up (a negative drop is pulled to the + plate), viscous drag 6πηrv against the motion. It reaches
       the terminal speed v = (mg − qE)/(6πηr) at once; at V = mgd/(ne) it hangs still. Oil 886 kg/m³ (buoyancy of air
       ignored, as in the book's three forces), air η = 1.81 × 10⁻⁵ Pa s, d = 1.5 cm. */
    const MIL = { rho: 886, eta: 1.81e-5, d: 0.015, g: 9.81 };
    function millikan(p) {
        const r = (p.radius_um || 1) * 1e-6, n = p.n != null ? p.n : 3, V = p.voltage != null ? p.voltage : null, K = SCI.K;
        const m = 4 / 3 * Math.PI * r ** 3 * MIL.rho, W = m * MIL.g, q = n * K.e;
        const Vbal = W * MIL.d / q, Vuse = V == null ? Vbal : V, Fe = q * Vuse / MIL.d;
        const v = (W - Fe) / (6 * Math.PI * MIL.eta * r);           // + = falling
        return { r, n, q, m, weight: W, V: Vuse, V_balance: Vbal, electric: Fe, v, drag: Math.abs(v) * 6 * Math.PI * MIL.eta * r, v_free: W / (6 * Math.PI * MIL.eta * r) };
    }
    F.register('millikan', {
        title: 'Millikan\'s oil drop apparatus: a charged drop between two plates, seen through a telescope',
        use_when: 'NCERT Chem 11 Fig 2.3: atomiser, charged plates, X-rays ionising the air, telescope; the forces on a drop '
            + '(gravity, electric, viscous drag); q = ne. To understand it: change the drop size, its charge n and the plate '
            + 'voltage; Play shows it fall, rise or hang still; the readout gives the balancing voltage V = mgd/(ne).',
        subjects: ['Chemistry', 'Physics'],
        params: {
            radius_um: { type: 'number', min: 0.3, max: 3, desc: 'drop radius, μm (a slider; default 1)' },
            n: { type: 'number', min: 0, max: 10, desc: 'charges on the drop, q = ne (a slider; default 3)' },
            voltage: { type: 'number', min: 0, max: 2000, desc: 'plate voltage, V (a slider; default: the voltage that holds the drop still)' },
            why: { type: 'boolean', desc: 'arrows for the three forces on the observed drop' },
            values: { type: 'boolean', desc: 'false hides the readings' },
            at: { type: 'number', min: 0, desc: 'time when played: the drop moves (speed shown ×2000 so it can be seen)' }
        },
        parts: 'chamber, top_plate, bottom_plate, atomizer, telescope, xray, drop, forces',
        example: {},
        validate(p) { const e = checkParams(this.params, p); if (p.n != null && !Number.isInteger(p.n)) e.push('n must be a whole number'); return e; },
        controls: p => [p.radius_um != null && { param: 'radius_um', label: 'drop radius', min: 0.4, max: 2.5, step: 0.05, unit: 'μm' }, p.n != null && { param: 'n', label: 'charges n (q = ne)', min: 0, max: 8, step: 1 },
            p.voltage != null && { param: 'voltage', label: 'plate voltage', min: 0, max: 1500, step: 5, unit: 'V' }].filter(Boolean),
        animate: { param: 'at', end: () => 6, label: 't' },
        compute: millikan,
        readout(p) {
            const c = millikan(p), still = Math.abs(c.v) < 1e-8;
            return [['charge q = ne', `${c.n} × 1.602 × 10⁻¹⁹ = ${sci3(c.q, 'C')}`], ['weight mg', sci3(c.weight, 'N')], ['electric force qE', sci3(c.electric, 'N')],
                ['drop', still ? 'hangs still: qE = mg' : `${c.v > 0 ? 'falls' : 'rises'} at ${sci3(Math.abs(c.v) * 1e6, 'μm/s')} (drag 6πηrv balances the rest)`, still ? 'good' : undefined],
                ['voltage that holds it', `${num(c.V_balance, 1)} V = mgd/(ne)`], ['falling with no field', sci3(c.v_free * 1e6, 'μm/s')]];
        },
        render(p, id, label) {
            const c = millikan(p), W = 680, H = 470, cx = 330, top = 120, bot = 330;
            let s = APP.defs(id) + `<defs><linearGradient id="${id}-cyl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E9B9D9"/><stop offset="0.45" stop-color="#FBE9F3"/><stop offset="1" stop-color="#D79AC4"/></linearGradient>`
                + `<radialGradient id="${id}-pt" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#BEE6FB"/><stop offset="1" stop-color="#4EA8DE"/></radialGradient>`
                + `<radialGradient id="${id}-pb" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#FDE0C4"/><stop offset="1" stop-color="#F0A35E"/></radialGradient></defs>`;
            // the chamber: a cylinder
            s += part(id, 'chamber', `<path d="M${cx - 150},${top - 30} V${bot + 50} A150,32 0 0 0 ${cx + 150},${bot + 50} V${top - 30}" style="fill:url(#${id}-cyl);stroke:var(--ink)" stroke-width="1.4"/>`
                + `<ellipse cx="${cx}" cy="${top - 30}" rx="150" ry="32" style="fill:#F4D6E8;stroke:var(--ink)" stroke-width="1.4"/>`);
            // the plates: top + (blue, with the small hole), bottom − (orange)
            s += part(id, 'top_plate', `<ellipse cx="${cx}" cy="${top}" rx="132" ry="26" style="fill:url(#${id}-pt);stroke:var(--ink)" stroke-width="1"/><ellipse cx="${cx}" cy="${top}" rx="5" ry="2" style="fill:#1D3A5C"/>`
                + tx(cx + 60, top - 70, 'Charged plate (+)', { size: 14 }) + ln(cx + 70, top - 64, cx + 40, top - 6, 'ink', 1.1) + tx(W - 10, top + 4, 'Small hole', { size: 14, anchor: 'end' }) + ln(W - 84, top, cx + 8, top, 'ink', 1));
            s += part(id, 'bottom_plate', `<ellipse cx="${cx}" cy="${bot}" rx="132" ry="26" style="fill:url(#${id}-pb);stroke:var(--ink)" stroke-width="1"/>`
                + tx(cx - 70, bot + 110, 'Charged plate (−)', { size: 14, anchor: 'middle' }) + ln(cx - 70, bot + 96, cx - 50, bot + 14, 'ink', 1.1));
            // the atomiser spraying droplets above the top plate
            let mist = '';
            for (let i = 0; i < 40; i++) { const x = cx - 50 + ((i * 53) % 120), y = top - 52 + ((i * 29) % 20); mist += `<circle cx="${x}" cy="${y}" r="1.7" style="fill:#E8C30F"/>`; }
            s += part(id, 'atomizer', `<path d="M${cx - 260},${top - 50} q-26,-4 -26,14 q0,18 26,14 l50,-6 v-16 Z" style="fill:#9A9EA6;stroke:var(--ink)" stroke-width="1"/>` + ln(cx - 210, top - 44, cx - 150, top - 44, 'ink', 2)
                + `<rect x="${cx - 230}" y="${top - 38}" width="26" height="28" rx="3" style="fill:#F6F0C8;stroke:var(--ink)" stroke-width="1"/>` + mist
                + tx(cx - 262, top - 60, 'Atomizer', { size: 14 }) + tx(cx - 120, top - 76, 'Oil droplets', { size: 14 }) + ln(cx - 80, top - 70, cx - 40, top - 28, 'ink', 1));
            // telescope and X-rays
            s += part(id, 'telescope', `<path d="M${cx - 290},${(top + bot) / 2 - 8} h120 v16 h-120 Z" style="fill:url(#${id}-metal);stroke:var(--ink)" stroke-width="1"/><rect x="${cx - 300}" y="${(top + bot) / 2 - 11}" width="14" height="22" style="fill:#555"/>`
                + tx(cx - 290, (top + bot) / 2 + 34, 'Telescope', { size: 14 }));
            s += part(id, 'xray', arr(id, W - 40, (top + bot) / 2 - 10, cx + 160, (top + bot) / 2 - 10, 'red', 2) + tx(W - 12, (top + bot) / 2 + 14, 'X-ray from', { size: 14, anchor: 'end' }) + tx(W - 12, (top + bot) / 2 + 30, 'the source', { size: 14, anchor: 'end' }));
            // the observed drop: its height follows its real speed (shown ×2000), bouncing back to the middle at the plates
            const span = bot - top - 50, mid = (top + bot) / 2;
            let dy = 0;
            if (p.at != null) { const travel = c.v * 2000 * p.at * 1e3; dy = ((travel % (2 * span)) + 2 * span) % (2 * span); dy = (dy > span ? 2 * span - dy : dy) - span / 2; }
            const yd = mid + dy;
            s += part(id, 'drop', `<circle cx="${cx}" cy="${num(yd, 1)}" r="6" style="fill:#E8B90F;stroke:#8A6A00" stroke-width="1"/>` + tx(cx + 30, bot + 96, 'Oil droplet', { size: 14 }) + tx(cx + 30, bot + 112, 'under observation', { size: 14 }) + ln(cx + 40, bot + 84, cx + 4, yd + 8, 'ink', 1));
            if (p.why) {
                const k = 46 / Math.max(c.weight, c.electric, c.drag, 1e-30);
                let f = arr(id, cx, yd + 8, cx, yd + 8 + c.weight * k, 'red', 2.6) + tx(cx + 8, yd + 14 + c.weight * k, 'mg', { size: 15, color: 'red' });
                if (c.electric) f += arr(id, cx, yd - 8, cx, yd - 8 - c.electric * k, 'v', 2.6) + tx(cx + 8, yd - 4 - c.electric * k, 'qE', { size: 15, color: 'v' });
                if (c.drag > 1e-25) { const dir = c.v > 0 ? -1 : 1; f += arr(id, cx - 14, yd, cx - 14, yd + dir * c.drag * k, 'green', 2.4) + tx(cx - 20, yd + dir * c.drag * k, 'drag', { size: 14, anchor: 'end', color: 'green' }); }
                s += part(id, 'forces', f);
            }
            if (p.values !== false && (p.voltage != null || p.n != null || p.radius_um != null)) s += tx(W - 10, 26, Math.abs(c.v) < 1e-8 ? 'drop hangs still: qE = mg' : `drop ${c.v > 0 ? 'falls' : 'rises'} at ${num(Math.abs(c.v) * 1e6, 1)} μm/s`, { size: 16, anchor: 'end', color: Math.abs(c.v) < 1e-8 ? 'green' : 'ink' });
            return figure(id, W, H, s, label || 'The Millikan oil drop apparatus for measuring charge e');
        }
    });

    /* ================================================================ RUTHERFORD SCATTERING (NCERT Chem 11 Fig 2.5)
       An α particle (charge 2e, energy K) aimed with impact parameter b at a nucleus of charge Ze: the closest a head-on
       one gets is d₀ = 2Z·ke²/K (ke² = 1.44 MeV fm), and it turns through θ = 2 arctan(d₀ / 2b). Paths are integrated from
       Coulomb's law. Fraction turned back (θ > 90°) by a foil of thickness t: n t π (d₀/2)² (single scattering). In a
       Thomson atom the same charge is spread over the whole atom (R ≈ 0.14 nm for gold) and the largest deflection is only
       about d₀/R radians — a few hundredths of a degree. */
    const KE2 = 1.43996;                                   // ke², MeV fm
    const RU_TARGET = { Au: { Z: 79, n: 5.90e28, R: 0.144e-9 }, Ag: { Z: 47, n: 5.86e28, R: 0.144e-9 }, Al: { Z: 13, n: 6.03e28, R: 0.143e-9 } };
    function ruFacts(p) {
        const K = p.energy_MeV || 5, T = RU_TARGET[p.target || 'Au'], d0 = 2 * T.Z * KE2 / K;            // fm
        const b = p.b_fm != null ? p.b_fm : 40, theta = 2 * Math.atan(d0 / (2 * b)) * 180 / Math.PI;
        const rmin = d0 / 2 * (1 + Math.sqrt(1 + (2 * b / d0) ** 2));                                    // closest approach at impact parameter b
        const t = (p.foil_nm || 100) * 1e-9, back = T.n * t * Math.PI * (d0 * 1e-15 / 2) ** 2;
        return { d0_fm: d0, b_fm: b, theta_deg: theta, closest_fm: rmin, back_fraction: back, one_in: Math.round(1 / back), thomson_max_deg: (d0 * 1e-15 / T.R) * 180 / Math.PI, Z: T.Z, K };
    }
    // a path in units of d₀: start far left at height b, integrate a repulsive 1/r² force (head-on turning point at 1)
    function ruPath(bd, steps = 900) {
        let x = -14, y = bd, vx = 1, vy = 0;
        const pts = [[x, y]], dt = 0.04, k = 0.5;                                         // ½ m v² = k / d₀ with m = v = d₀ = 1
        for (let i = 0; i < steps; i++) {
            const acc = (px, py) => { const r = Math.hypot(px, py), f = k / (r * r * r); return [f * px, f * py]; };
            const [ax, ay] = acc(x, y), [ax2, ay2] = acc(x + vx * dt / 2, y + vy * dt / 2);
            vx += ax2 * dt; vy += ay2 * dt; x += vx * dt; y += vy * dt;
            if (i % 3 === 0) pts.push([x, y]);
            if (Math.hypot(x, y) > 16) break;
        }
        return pts;
    }
    // a whole path across a window: straight in from xmin, the Coulomb turn near the nucleus (nx, ny), straight out
    function ruScreenPath(bd, nx, ny, S, xmin, xmax, ymin, ymax) {
        const core = ruPath(bd, 1400).map(([x, y]) => [nx + x * S, ny - y * S]);
        const pts = [[xmin, core[0][1]], ...core];
        const a = core[core.length - 2], b = core[core.length - 1], dx = b[0] - a[0], dy = b[1] - a[1];
        let t = 1e9;
        if (dx > 1e-9) t = Math.min(t, (xmax - b[0]) / dx); if (dx < -1e-9) t = Math.min(t, (xmin - b[0]) / dx);
        if (dy > 1e-9) t = Math.min(t, (ymax - b[1]) / dy); if (dy < -1e-9) t = Math.min(t, (ymin - b[1]) / dy);
        if (t > 0 && t < 1e9) pts.push([b[0] + dx * t, b[1] + dy * t]);
        return pts;
    }
    const ptsD = pts => pts.map(([x, y], j) => `${j ? 'L' : 'M'}${num(x, 1)},${num(y, 1)}`).join(' ');
    F.register('rutherford', {
        title: 'Rutherford\'s α-particle scattering: the apparatus, a schematic gold foil, and one path near a nucleus',
        use_when: 'NCERT Chem 11 Fig 2.5 (A apparatus, B schematic view of the foil); Physics 12 Atoms. Most α particles pass '
            + 'straight through, a few are deflected, about 1 in 10⁴–10⁵ bounces back. To understand it: aim one α particle '
            + '(impact parameter, energy, target) — θ = 2 arctan(d₀/2b); the "why" mode compares a Thomson atom (≈ 0.02° at most) '
            + 'with a nucleus.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            mode: { type: 'string', enum: ['book', 'apparatus', 'foil', 'single', 'why'], desc: '"book": A above B (default); "single": one α near one nucleus (sliders); "why": Thomson atom against a nucleus' },
            b_fm: { type: 'number', min: 1, max: 300, desc: 'single: impact parameter, fm (a slider; default 40)' },
            energy_MeV: { type: 'number', min: 1, max: 10, desc: 'α energy, MeV (default 5)' },
            target: { type: 'string', enum: ['Au', 'Ag', 'Al'], desc: 'foil element (default gold)' },
            foil_nm: { type: 'number', min: 10, max: 1000, desc: 'foil thickness, nm (default 100, as in the book)' },
            values: { type: 'boolean', desc: 'false hides the readings' },
            at: { type: 'number', min: 0, desc: 'time when played: α particles fly' }
        },
        parts: 'source, lead_plate, foil, screen, flashes, nuclei, paths, nucleus, path',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls: p => (p.mode === 'single' ? [{ param: 'b_fm', label: 'aim (impact parameter b)', min: 2, max: 250, step: 1, unit: 'fm' }].concat(p.energy_MeV != null ? [{ param: 'energy_MeV', label: 'α energy', min: 1, max: 10, step: 0.5, unit: 'MeV' }] : []) : []),
        animate: { param: 'at', end: p => (p.mode === 'single' || p.mode === 'why' ? 4 : p.mode === 'foil' ? 0 : 6), label: 't' },
        compute: ruFacts,
        readout(p) {
            const f = ruFacts(p);
            return [['closest approach head-on d₀', `${num(f.d0_fm, 1)} fm (nucleus of gold ≈ 7 fm, atom ≈ 144 000 fm)`],
                ...(p.mode === 'single' ? [['deflection θ = 2 arctan(d₀/2b)', `${num(f.theta_deg, 1)}°`], ['closest it comes', `${num(f.closest_fm, 1)} fm`]] : []),
                ['turned back by the foil (θ > 90°)', `about 1 in ${f.one_in.toLocaleString('en-US')} (NCERT: ~1 in 20 000)`],
                ['largest turn by a Thomson atom', `≈ ${num(f.thomson_max_deg, 3)}°`]];
        },
        render(p, id, label) {
            const mode = p.mode || 'book', f = ruFacts(p);
            if (mode === 'single' || mode === 'why') {
                const W = 760, H = 380;
                let s = '';
                const drawPanel = (x0, w, kind, title) => {
                    const cid = `${id}-clip-${kind}`;
                    let g = `<defs><clipPath id="${cid}"><rect x="${x0}" y="40" width="${w}" height="300" rx="8"/></clipPath></defs><rect x="${x0}" y="40" width="${w}" height="300" rx="8" style="fill:#F7F8FB;stroke:var(--pencil)" stroke-width="1"/>` + tx(x0 + w / 2, 30, title, { size: 16, anchor: 'middle', weight: 700 });
                    const cx = x0 + w * 0.55, cy = 190, S = kind === 'single' ? 60 : 22;
                    if (kind === 'thomson') {
                        g += `<circle cx="${cx}" cy="${cy}" r="110" style="fill:#F6C7A0;opacity:.6"/>` + tx(cx, cy + 128, 'positive charge spread through the atom', { size: 13, anchor: 'middle', color: 'pencil' });
                        for (let i = -3; i <= 3; i++) g += ln(x0 + 10, cy + i * 24, x0 + w - 10, cy + i * 24 + i * 0.05, 'red', 1.8);
                        g += tx(x0 + w / 2, 330, `every path bends by less than ${num(f.thomson_max_deg, 2)}°`, { size: 14, anchor: 'middle' });
                    } else {
                        g += `<circle cx="${cx}" cy="${cy}" r="5" style="fill:#C8102E"/>` + tx(cx + 8, cy + 18, kind === 'single' ? `nucleus (Z = ${f.Z})` : 'nucleus', { size: 13 });
                        const bs = kind === 'single' ? [f.b_fm / f.d0_fm] : [-3, -1.6, -0.9, -0.45, -0.15, 0.15, 0.45, 0.9, 1.6, 3];
                        let pd = '';
                        bs.forEach(bd => {
                            const pts = ruScreenPath(bd, cx, cy, S, x0, x0 + w, 40, 340), tt = p.at == null ? 1 : clamp(p.at / 3.5, 0, 1), m = Math.max(2, Math.round(pts.length * tt));
                            pd += `<path d="${ptsD(pts.slice(0, m))}" style="fill:none;stroke:${kind === 'single' ? '#E8262E' : 'var(--fig-v)'}" stroke-width="${kind === 'single' ? 2.6 : 1.6}"/>`;
                        });
                        g += `<g clip-path="url(#${cid})">${pd}</g>`;
                        if (kind === 'single') g += dim(id, x0 + 40, cy, x0 + 40, cy - f.b_fm / f.d0_fm * S, 'pencil') + tx(x0 + 48, cy - f.b_fm / f.d0_fm * S / 2 + 5, 'b', { size: 15, color: 'pencil' }) + ln(x0 + 30, cy, cx, cy, 'pencil', 0.8, '3 3')
                            + tx(x0 + w - 10, 330, `θ = ${num(f.theta_deg, 1)}°, closest ${num(f.closest_fm, 0)} fm`, { size: 15, anchor: 'end', weight: 700 });
                        else g += tx(x0 + w / 2, 330, 'close passes are turned through large angles', { size: 14, anchor: 'middle' });
                    }
                    return g;
                };
                if (mode === 'single') s += part(id, 'path', drawPanel(20, W - 40, 'single', `one α particle (${f.K} MeV) aimed at ${p.target || 'Au'}: lengths in units of d₀ = ${num(f.d0_fm, 1)} fm`));
                else s += part(id, 'paths', drawPanel(20, 350, 'thomson', 'Thomson atom') + drawPanel(390, 350, 'nuclear', 'nuclear atom (zoomed in)'));
                return figure(id, W, H, s, label || 'α particle near a nucleus');
            }
            // the book: A (apparatus) above B (schematic foil)
            const showA = mode !== 'foil', showB = mode !== 'apparatus', W = 760, H = (showA ? 270 : 0) + (showB ? 330 : 0);
            let s = APP.defs(id), y0 = 0;
            if (showA) {
                const cy = 120, fx = 520;
                s += part(id, 'source', `<path d="M40,${cy - 36} h62 l14,-12 v62 l-14,12 h-62 Z" style="fill:#9EA3AB;stroke:var(--ink)" stroke-width="1"/><path d="M102,${cy - 36} l14,-12 h-62 l-14,12 Z" style="fill:#C3C7CD;stroke:var(--ink)" stroke-width="1"/>`
                    + tx(76, cy + 66, 'Source of', { size: 14, anchor: 'middle' }) + tx(76, cy + 82, 'alpha particles', { size: 14, anchor: 'middle' }) + ln(76, cy + 52, 80, cy, 'ink', 1));
                s += part(id, 'lead_plate', `<path d="M210,${cy - 50} l12,-10 v90 l-12,10 Z" style="fill:#6E747C"/><rect x="198" y="${cy - 50}" width="12" height="100" style="fill:#9EA3AB;stroke:var(--ink)" stroke-width="1"/>` + tx(204, cy + 70, 'Lead plate', { size: 14, anchor: 'middle' }));
                // the circular screen: a cylinder band around the foil
                s += part(id, 'screen', `<path d="M380,${cy - 70} A150,40 0 0 1 680,${cy - 70} V${cy + 40} A150,40 0 0 1 380,${cy + 40} Z" style="fill:#C9CDD3;stroke:var(--ink)" stroke-width="1.2"/>`
                    + `<ellipse cx="530" cy="${cy - 70}" rx="150" ry="40" style="fill:#F2F3F5;stroke:var(--ink)" stroke-width="1.2"/>` + tx(500, cy + 106, 'Photographic plate', { size: 14, anchor: 'middle' }) + ln(500, cy + 92, 470, cy + 66, 'ink', 1));
                s += part(id, 'foil', `<path d="M${fx - 10},${cy - 22} l22,-10 v40 l-22,10 Z" style="fill:#F2C21B;stroke:#8A6A00" stroke-width="1"/>` + tx(fx + 40, cy - 90, 'Gold foil', { size: 14 }) + ln(fx + 38, cy - 86, fx + 4, cy - 12, 'ink', 1));
                s += ln(90, cy - 4, fx, cy - 4, '#E8862E', 2);
                // deflected paths and flashes on the screen (directions real-looking; large angles made common so they show)
                let fl = '';
                [-160, -120, -70, -35, -15, 10, 25, 55, 100, 150, 175].forEach((a, i) => {
                    const r = 150, ex = 530 + r * Math.cos(a * Math.PI / 180), ey = cy - 15 + 40 * Math.sin(a * Math.PI / 180) * 0.6 + (i % 3) * 6;
                    fl += `<line x1="${fx}" y1="${cy - 6}" x2="${num(ex, 1)}" y2="${num(ey, 1)}" style="stroke:var(--ink)" stroke-width="0.9" stroke-dasharray="3 3"/>` + tx(ex, ey + 5, '✶', { size: 15, anchor: 'middle' });
                });
                s += part(id, 'flashes', fl) + tx(W / 2, 258, 'A. Rutherford’s scattering experiment', { size: 16, anchor: 'middle', weight: 700 });
                y0 = 270;
            }
            if (showB) {
                // a few gold nuclei (enlarged, not to scale) and computed paths
                const cx0 = 260, cy0 = y0 + 150, sp = 70, S = 4;
                let g = '';
                const nuc = [];
                for (let i = 0; i < 3; i++) for (let j = -2; j <= 2; j++) if ((i + j) % 2 === 0 || i === 1) nuc.push([cx0 + i * sp, cy0 + j * 40 + (i % 2) * 20]);
                nuc.forEach(([x, y]) => { g += `<circle cx="${x}" cy="${y}" r="11" style="fill:#7EC8F2;stroke:#2E86C1" stroke-width="1"/><circle cx="${x}" cy="${y}" r="4" style="fill:#1B4F8A"/>`; });
                s += part(id, 'nuclei', g);
                // the nuclei are drawn hugely enlarged; the paths use their true size: 1 px ≈ 2 d₀ here, so lines between the
                // rows bend by only a few degrees, and only a few aimed almost at a nucleus are turned far (as in the book)
                let paths = '';
                const Sd = 0.5, lines = [];
                for (let k = -6; k <= 5; k++) lines.push({ y: cy0 + k * 20 + 10 });
                lines.push({ y: nuc[4][1], nucleus: nuc[4], bd: 1.2 }, { y: nuc[7][1], nucleus: nuc[7], bd: -0.35 }, { y: nuc[2][1], nucleus: nuc[2], bd: 0.12 });
                lines.forEach(L => {
                    let best = L.nucleus ? { bd: L.bd, nx: L.nucleus[0], ny: L.nucleus[1] } : null;
                    if (!best) nuc.forEach(([nx, ny]) => { const bd = (ny - L.y) / Sd; if (!best || Math.abs(bd) < Math.abs(best.bd)) best = { bd, nx, ny }; });
                    const pts = ruScreenPath(best.bd, best.nx, best.ny, Sd, 60, 640, y0 + 40, y0 + 290);
                    paths += `<path d="${ptsD(pts)}" style="fill:none;stroke:var(--ink)" stroke-width="1.1" marker-end="url(#${id}-ink)"/>`;
                });
                s += part(id, 'paths', paths) + tx(70, y0 + 34, 'Beam of α particles', { size: 14 }) + tx(cx0 + sp, y0 + 34, 'Thin gold foil', { size: 14, anchor: 'middle' })
                    + tx(W / 2, y0 + 316, 'B. Schematic molecular view of the gold foil (nuclei hugely enlarged)', { size: 16, anchor: 'middle', weight: 700 });
            }
            return figure(id, W, H, s, label || 'Schematic view of Rutherford’s scattering experiment');
        }
    });

    /* ================================================================ PHOTOELECTRIC EFFECT (NCERT Chem 11 Fig 2.9)
       Einstein: hν = W₀ + ½mv². Below ν₀ = W₀/h nothing comes out however bright the light; above it each photon frees
       one electron at once, with K = hν − W₀ whatever the brightness; brightness sets how many (the current). W₀ from the
       book's Table 2.2 (eV). The "why" mode sets the classical expectation beside what is seen. */
    const WORK = { Li: 2.42, Na: 2.3, K: 2.25, Mg: 3.7, Cu: 4.8, Ag: 4.3 };
    function photo(p) {
        const K = SCI.K, W0 = WORK[p.metal || 'K'], lam = p.wavelength_nm || 400, I = p.intensity != null ? p.intensity : 1;
        const Eph = K.h * K.c / (lam * 1e-9) / K.e, KE = Eph - W0, on = KE > 0;
        return { metal: p.metal || 'K', W0_eV: W0, threshold_hz: W0 * K.e / K.h, threshold_nm: K.h * K.c / (W0 * K.e) * 1e9, photon_eV: Eph, frequency_hz: K.c / (lam * 1e-9),
            ejected: on, KE_eV: on ? KE : 0, KE_J: on ? KE * K.e : 0, speed: on ? Math.sqrt(2 * KE * K.e / K.me) : 0, intensity: I, current_rel: on ? I : 0, stopping_V: on ? KE : 0 };
    }
    F.register('photoelectric', {
        title: 'Photoelectric effect: light on a clean metal in a vacuum ejects electrons (and when it does not)',
        use_when: 'NCERT Chem 11 Fig 2.9 and Table 2.2; Physics 12 dual nature: threshold frequency, no time lag, number of electrons ∝ '
            + 'brightness, kinetic energy ½mv² = h(ν − ν₀) independent of brightness. To understand it: change the wavelength, '
            + 'the brightness and the metal; bars compare hν with W₀; the "why" mode shows what classical physics predicted.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            wavelength_nm: { type: 'number', min: 200, max: 800, desc: 'light wavelength, nm (a slider; default 400)' },
            intensity: { type: 'number', min: 0, max: 3, desc: 'brightness, relative (a slider; default 1)' },
            metal: { type: 'string', enum: Object.keys(WORK), desc: 'metal surface (Table 2.2; default K)' },
            mode: { type: 'string', enum: ['apparatus', 'energy', 'why'], desc: '"apparatus" Fig 2.9 (default); "energy": hν against W₀ bars; "why": classical vs observed' },
            values: { type: 'boolean', desc: 'false hides the readings' },
            at: { type: 'number', min: 0, desc: 'time when played: photons arrive, electrons fly to the detector' }
        },
        parts: 'light, metal, electrons, detector, chamber, ammeter, battery, bars',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls: p => [p.wavelength_nm != null && { param: 'wavelength_nm', label: 'wavelength', min: 250, max: 750, step: 5, unit: 'nm' }, p.intensity != null && { param: 'intensity', label: 'brightness', min: 0, max: 3, step: 0.1 }].filter(Boolean),
        animate: { param: 'at', end: p => (p.mode === 'why' ? 0 : 6), label: 't' },
        compute: photo,
        readout(p) {
            const c = photo(p);
            return [['photon energy hν', `${num(c.photon_eV, 2)} eV (λ = ${p.wavelength_nm || 400} nm)`], [`work function W₀ of ${c.metal}`, `${c.W0_eV} eV (NCERT Table 2.2)`],
                ['threshold', `ν₀ = ${sci3(c.threshold_hz, 'Hz')}, λ₀ = ${Math.round(c.threshold_nm)} nm`],
                ['electrons', c.ejected ? `ejected at once: ½mv² = hν − W₀ = ${num(c.KE_eV, 2)} eV, v = ${sci3(c.speed, 'm/s')}` : 'none, however bright the light', c.ejected ? 'good' : 'bad'],
                ['current', c.ejected ? `∝ brightness: ${num(c.current_rel, 1)} (relative)` : '0']];
        },
        render(p, id, label) {
            const c = photo(p), mode = p.mode || 'apparatus', W = 700, H = 440, lam = p.wavelength_nm || 400;
            const col = SCI.wavelengthColour(lam) || (lam < 380 ? '#7A3CC8' : '#8A1F1F');
            if (mode === 'energy' || mode === 'why') {
                let s = '';
                const base = 360, k = 52, bx = 120;
                const bar = (x, v, colr, lab, top) => `<rect x="${x}" y="${num(base - v * k, 1)}" width="80" height="${num(v * k, 1)}" style="fill:${colr}"/>` + tx(x + 40, base + 22, lab, { size: 15, anchor: 'middle' }) + tx(x + 40, base - v * k - 8, top, { size: 15, anchor: 'middle', weight: 700 });
                s += ln(60, base, 480, base, 'ink', 1.4);
                s += part(id, 'bars', bar(bx, c.photon_eV, col, 'photon hν', `${num(c.photon_eV, 2)} eV`) + bar(bx + 130, c.W0_eV, '#9EA3AB', `W₀ (${c.metal})`, `${c.W0_eV} eV`)
                    + (c.ejected ? bar(bx + 260, c.KE_eV, '#2B7BC9', 'electron ½mv²', `${num(c.KE_eV, 2)} eV`) : tx(bx + 300, base - 30, 'no electron:', { size: 15, anchor: 'middle', color: 'red' }) + tx(bx + 300, base - 12, 'hν < W₀', { size: 15, anchor: 'middle', color: 'red' })));
                s += tx(270, 40, c.ejected ? 'one photon gives all its energy to one electron: hν = W₀ + ½mv²' : 'one photon has too little energy, and photons do not add up', { size: 16, anchor: 'middle' });
                if (mode === 'why') {
                    const rows = [['brighter light', 'more energy per electron, faster electrons', 'more electrons, same speed'], ['dim light', 'a delay while energy builds up', 'no delay at all'],
                        ['red light on K', 'works if bright enough', 'never: ν < ν₀']];
                    let t = tx(520, 90, 'classical waves predicted', { size: 14, weight: 700 }) + tx(520, 230, 'what is seen (photons)', { size: 14, weight: 700, color: 'green' });
                    rows.forEach(([a, b, cc], i) => { t += tx(520, 112 + i * 34, `${a}: ${b}`, { size: 13 }) + tx(520, 252 + i * 34, `${a}: ${cc}`, { size: 13, color: 'green' }); });
                    s += part(id, 'why', t);
                    return figure(id, 960, H, s, label || 'Photoelectric effect: classical prediction and observation');
                }
                return figure(id, 520, H, s, label || 'Photoelectric effect: photon energy and work function');
            }
            let s = APP.defs(id);
            const cx = 330, cy = 200;
            s += part(id, 'chamber', `<rect x="${cx - 190}" y="${cy - 150}" width="380" height="270" rx="16" style="fill:url(#${id}-glass);stroke:var(--ink)" stroke-width="1.6"/>` + tx(cx + 170, cy + 140, 'Vacuum chamber', { size: 15, anchor: 'end' }));
            s += part(id, 'metal', `<path d="M${cx - 150},${cy + 70} l200,0 l40,-30 l-200,0 Z" style="fill:url(#${id}-metal);stroke:var(--ink)" stroke-width="1"/>` + tx(cx - 140, cy + 96, 'Metal surface', { size: 15 }));
            s += part(id, 'detector', `<rect x="${cx + 70}" y="${cy - 120}" width="90" height="46" rx="6" style="fill:#5D6D7E;stroke:var(--ink)" stroke-width="1"/>` + `<text x="${cx + 115}" y="${cy - 92}" font-size="14" text-anchor="middle" style="fill:#fff">Detector</text>`);
            // light rays (brightness = how many) coming in from upper left
            const nr = Math.max(0, Math.round(c.intensity * 4));
            let rays = '';
            for (let i = 0; i < nr; i++) { const x0 = 40 + i * 18, y0 = 20 + i * 4, x1 = cx - 90 + i * 20, y1 = cy + 52; rays += `<line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}" style="stroke:${col}" stroke-width="3" opacity=".85"/>`; }
            s += part(id, 'light', rays + tx(30, 16, `Light (${lam} nm)`, { size: 15 }));
            // electrons flying from the surface to the detector, faster when K is larger
            if (c.ejected) {
                let e = '';
                const t = p.at, n = Math.max(1, Math.round(c.intensity * 5)), spd = 0.25 + Math.min(1.5, Math.sqrt(c.KE_eV)) * 0.5;
                for (let i = 0; i < n; i++) {
                    const ph = t == null ? 0.25 + i * 0.13 : ((t * spd + i / n) % 1), x = cx - 70 + i * 22 + ph * (130 - i * 10), y = cy + 46 - ph * 190;
                    e += `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="6" style="fill:#2B7BC9"/><text x="${num(x, 1)}" y="${num(y + 3, 1)}" font-size="9" text-anchor="middle" style="fill:#fff">−</text>`;
                }
                s += part(id, 'electrons', e + tx(cx - 20, cy - 10, 'Electrons', { size: 15 }));
            } else s += tx(cx - 60, cy, 'no electrons (hν < W₀)', { size: 15, color: 'red' });
            // circuit: ammeter and battery
            s += part(id, 'ammeter', `<path d="M${cx + 160},${cy - 98} H${cx + 250} V${cy + 160} H${cx + 60} M${cx},${cy + 160} H${cx - 230} V${cy + 55} H${cx - 150}" style="fill:none;stroke:var(--ink)" stroke-width="1.4"/>` + APP.ammeter(cx + 250, cy + 40) + tx(cx + 274, cy + 46, 'Ammeter', { size: 14 }));
            s += part(id, 'battery', APP.cells(cx + 4, cy + 160, 4) + tx(cx + 20, cy + 190, 'Battery', { size: 14, anchor: 'middle' }) + tx(cx - 10, cy + 150, '−', { size: 16 }) + tx(cx + 46, cy + 150, '+', { size: 16 }));
            if (p.values !== false) s += tx(W - 10, H - 6, c.ejected ? `K = ${num(c.KE_eV, 2)} eV per electron; current ∝ brightness` : `below threshold (λ₀ = ${Math.round(c.threshold_nm)} nm for ${c.metal})`, { size: 14, anchor: 'end', color: c.ejected ? 'ink' : 'red' });
            return figure(id, W, H, s, label || 'Equipment for studying the photoelectric effect');
        }
    });

    /* ================================================================ THERMOMETERS (NCERT Chem 11 Fig 1.8; Physics, thermal properties)
       Kelvin, Celsius and Fahrenheit side by side, every mark from the book's equations: K = °C + 273.15 and
       °F = 9/5 °C + 32, on linear scales (the book's drawing spaces its marks unevenly: 0→25 °C is longer than 37→100 °C).
       The book prints 373 K, 310 K and 298 K; the equation gives 373.15 K, 310.15 K and 298.15 K, and the figure says so.
       To understand it: one temperature moves all three columns together, the graduations show why a Fahrenheit degree
       is smaller (180 of them between freezing and boiling, against 100), the named points can be tapped, and going
       down far enough shows absolute zero, below which the Kelvin scale has no numbers. */
    const THERMO_POINTS = [[100, 'Boiling point', 'of water'], [37, 'Human body', 'temperature'], [25, 'Room', 'temperature'], [0, 'Freezing point', 'of water']];
    const toK = c => c + 273.15, toF = c => 9 / 5 * c + 32;
    const tnum = (v, d = 2) => num(v, d).replace(/^-/, '−');
    reg('thermometers', {
        title: 'Thermometers: Kelvin, Celsius and Fahrenheit scales together',
        use_when: 'Temperature scales (NCERT Chem 11 Fig 1.8; Physics, thermal properties of matter): K = °C + 273.15, '
            + '°F = 9/5 °C + 32; boiling and freezing points of water, body and room temperature. With T_C (a slider) all three '
            + 'columns move together, the graduations show 100 Celsius degrees = 180 Fahrenheit degrees, the named points can '
            + 'be tapped, and absolute zero (0 K = −273.15 °C) appears when it is cold enough.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            T_C: { type: 'number', min: -273.15, max: 400, desc: 'temperature, °C: the understanding view (a slider); without it, the book figure' },
            values: VALUES
        },
        parts: 'kelvin, celsius, fahrenheit, point-<°C> (each named point), absolute-zero',
        example: {},
        validate(p) { return checkParams(this.params, p); },
        controls: p => (p.T_C != null ? [{ param: 'T_C', label: 'temperature', min: -273.15, max: 150, step: 0.05, unit: '°C', digits: 2 }] : []),
        act(p, action) {
            const m = /^go:(-?[\d.]+)$/.exec(action || '');
            return m && p.T_C != null ? Object.assign({}, p, { T_C: +m[1] }) : null;
        },
        compute(p) {
            const c = p.T_C != null ? p.T_C : 25;
            const near = THERMO_POINTS.find(([pc]) => Math.abs(pc - c) < 0.01);
            return { celsius: c, kelvin: toK(c), fahrenheit: toF(c), point: near ? `${near[1]} ${near[2]}` : null,
                points: THERMO_POINTS.map(([pc, a, b]) => ({ name: `${a} ${b}`, celsius: pc, kelvin: toK(pc), fahrenheit: toF(pc) })),
                below_absolute_zero: c < -273.15, fahrenheit_degree_in_celsius: 5 / 9 };
        },
        readout(p) {
            if (p.T_C == null) return [];
            const c = this.compute(p), C0 = tnum(c.celsius);
            const rows = [['Celsius', `${C0} °C${c.point ? ` (${c.point.toLowerCase()})` : ''}`],
                ['Kelvin', `K = °C + 273.15 = ${C0} + 273.15 = ${tnum(c.kelvin)} K`],
                ['Fahrenheit', `°F = 9/5 × ${C0} + 32 = ${tnum(c.fahrenheit)} °F`]];
            if (Math.abs(c.celsius + 40) < 0.01) rows.push(['note', '−40 °C = −40 °F: the two scales cross here', 'good']);
            else if (c.kelvin < 0.01) rows.push(['note', 'absolute zero: nothing can be colder, so the Kelvin scale has no negative numbers', 'good']);
            else rows.push(['steps', '1 °C step = 1 K step = 1.8 °F steps (100 °C ↔ 180 °F between freezing and boiling)']);
            return rows;
        },
        render(p, id, label) {
            const live = p.T_C != null, T = live ? p.T_C : 25;
            // the live scale reaches below absolute zero (to −300 °C) once it gets that cold, so 0 K has room for its label
            const lo = live ? (T - 15 < -273.15 ? -300 : Math.min(-20, Math.floor((T - 15) / 10) * 10)) : -12, hi = live ? Math.max(110, Math.ceil((T + 15) / 10) * 10) : 110;
            const W = 600, top = live ? 70 : 20, y0 = top + 26, y1 = top + 386, H = top + 466 + (live ? 30 : 18);
            const Y = c => y1 - (c - lo) / (hi - lo) * (y1 - y0);
            const xs = { kelvin: 150, celsius: 280, fahrenheit: 460 };
            let s = `<defs><linearGradient id="${id}-tube" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#D6E4EF"/><stop offset="0.35" stop-color="#FFFFFF"/><stop offset="1" stop-color="#B9CCDB"/></linearGradient>`
                + `<linearGradient id="${id}-liq" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B3261E"/><stop offset="0.4" stop-color="#E8574B"/><stop offset="1" stop-color="#9C1F18"/></linearGradient>`
                + `<radialGradient id="${id}-bulb" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="#F7A39B"/><stop offset="0.5" stop-color="#D9392D"/><stop offset="1" stop-color="#8E1A13"/></radialGradient></defs>`;
            if (!live) s += `<rect x="40" y="${top - 6}" width="${W - 80}" height="${H - top - 2}" style="fill:#FFF6C9;opacity:.55"/>`;
            const yl = Math.max(y0, Math.min(y1 + 30, Y(Math.max(T, lo))));
            const tube = (key, name) => {
                const x = xs[key];
                let g = `<rect x="${x - 7}" y="${y0 - 16}" width="14" height="${y1 + 30 - y0 + 16}" rx="7" style="fill:url(#${id}-tube);stroke:#6E8598" stroke-width="1.4"/>`
                    + `<rect x="${x - 3}" y="${num(yl, 1)}" width="6" height="${num(y1 + 34 - yl, 1)}" style="fill:url(#${id}-liq)"/>`
                    + `<circle cx="${x}" cy="${y1 + 42}" r="12" style="fill:url(#${id}-bulb);stroke:#6E8598" stroke-width="1.4"/>`
                    + `<path d="M${x - 4},${y0 - 6} V${y1 + 20}" style="stroke:#fff;stroke-linecap:round" stroke-width="2" opacity=".8"/>`;
                g += tx(x, y1 + 66, name, { size: 21, anchor: 'middle', weight: 700 });
                return part(id, key, g);
            };
            s += tube('kelvin', 'Kelvin') + tube('celsius', 'Celsius') + tube('fahrenheit', 'Fahrenheit');
            // graduations (the live view): a Fahrenheit degree is 5/9 of a Celsius degree, so its marks sit closer
            if (live) {
                const span = hi - lo, stepC = span > 200 ? 50 : 10, stepF = span > 200 ? 100 : 20;
                const grad = (x, side, from, to, step, conv, unit, minor) => {
                    let g = '';
                    for (let v = Math.ceil(from / minor) * minor; v <= to + 1e-9; v += minor) {
                        const c = conv(v), y = Y(c), major = Math.abs(v / step - Math.round(v / step)) < 1e-9;
                        if (y < y0 - 1 || y > y1 + 1) continue;
                        g += ln(x + side * 8, y, x + side * (major ? 18 : 13), y, 'ink', major ? 1.4 : 0.8);
                        if (major) g += tx(x + side * 22, y + 5, `${tnum(v, 0)}${unit}`, { size: 14, anchor: side < 0 ? 'end' : 'start', color: 'pencil' });
                    }
                    return g;
                };
                s += grad(xs.kelvin, -1, Math.max(0, toK(lo)), toK(hi), stepC, k => k - 273.15, ' K', stepC / 5);
                s += grad(xs.celsius, -1, lo, hi, stepC, c => c, '°', stepC / 5);
                s += grad(xs.fahrenheit, 1, toF(lo), toF(hi), stepF, f => (f - 32) * 5 / 9, '°', stepF / 5);
                if (lo <= -273.15) {
                    const ya = Y(-273.15), mid = (xs.celsius + xs.fahrenheit) / 2;
                    s += part(id, 'absolute-zero', ln(70, ya, W - 40, ya, 'a', 1.6, '6 4') + tx(mid, ya + 17, 'absolute zero', { size: 14, anchor: 'middle', color: 'a', weight: 700 })
                        + tx(mid, ya + 32, '0 K = −273.15 °C', { size: 13, anchor: 'middle', color: 'a' }) + tx(mid, ya + 46, '= −459.67 °F', { size: 13, anchor: 'middle', color: 'a' }));
                }
                // where the columns stand now: a line across, and the three readings under the thermometers' names
                const c = this.compute(p);
                s += ln(xs.kelvin - 30, yl, xs.fahrenheit + 30, yl, 'amber', 1.4, '3 4');
                s += tx(xs.kelvin, y1 + 94, `${tnum(c.kelvin)} K`, { size: 18, weight: 700, color: 'amber', anchor: 'middle' })
                    + tx(xs.celsius, y1 + 94, `${tnum(c.celsius)} °C`, { size: 18, weight: 700, color: 'amber', anchor: 'middle' })
                    + tx(xs.fahrenheit, y1 + 94, `${tnum(c.fahrenheit)} °F`, { size: 18, weight: 700, color: 'amber', anchor: 'middle' });
                s += tx(20, 30, 'One temperature, three scales', { size: 21, weight: 700 })
                    + tx(20, 52, 'K = °C + 273.15     °F = 9/5 °C + 32     (tap a named point)', { size: 15, color: 'pencil' });
            }
            // the named points, as the book labels them, with arrows from the Celsius to the Fahrenheit thermometer
            // two points close together (37 and 25 °C): the upper one's words go above its line, the lower one's below,
            // as the book sets them; when the scale is squeezed (very cold), only boiling and freezing keep their words
            const yOf = THERMO_POINTS.map(([pc]) => Y(pc));
            THERMO_POINTS.forEach(([pc, a, b], i) => {
                const y = Y(pc);
                if (y < y0 - 2 || y > y1 + 2) return;
                const gapUp = i ? y - yOf[i - 1] : 1e9, gapDown = i < THERMO_POINTS.length - 1 ? yOf[i + 1] - y : 1e9;
                const squeezed = Math.min(gapUp, gapDown) < 24 && pc !== 0 && pc !== 100;
                const place = gapDown < 40 ? 'above' : gapUp < 40 ? 'below' : 'split';
                const mid = (xs.celsius + xs.fahrenheit) / 2, act = live ? ` data-act="go:${pc}" tabindex="0" role="button" style="cursor:pointer"` : '';
                let g = (live ? `<rect x="${xs.celsius + 8}" y="${num(y - 18, 1)}" width="${xs.fahrenheit - xs.celsius - 16}" height="36" style="fill:transparent"/>` : '')
                    + ln(xs.kelvin - 7, y, xs.kelvin + 7, y, 'ink', 1.4) + ln(xs.celsius - 7, y, xs.celsius + 7, y, 'ink', 1.4) + ln(xs.fahrenheit - 7, y, xs.fahrenheit + 7, y, 'ink', 1.4);
                if (!live) g += tx(xs.kelvin - 12, y + 6, `${tnum(toK(pc))} K`, { size: 17, anchor: 'end' }) + tx(xs.celsius - 12, y + 6, `${tnum(pc, 0)}°C`, { size: 17, anchor: 'end' })
                    + tx(xs.fahrenheit + 12, y + 6, `${tnum(toF(pc), 1)}°F`, { size: 17 });
                if (!squeezed) {
                    const ya = place === 'above' ? y - 21 : place === 'below' ? y + 13 : y - 4, yb = place === 'above' ? y - 5 : place === 'below' ? y + 29 : y + 13;
                    g += arr(id, mid - 10, y, xs.celsius + 12, y, 'ink', 1.2) + arr(id, mid + 10, y, xs.fahrenheit - 12, y, 'ink', 1.2)
                        + tx(mid, ya, a, { size: 15, anchor: 'middle' }) + tx(mid, yb, b, { size: 15, anchor: 'middle' });
                }
                s += part(id, `point-${pc}`, g, act);
            });
            if (p.values !== false && !live) s += tx(W / 2, H - 6, 'the book prints 373 K, 310 K and 298 K; K = °C + 273.15 gives 373.15, 310.15 and 298.15', { size: 12, anchor: 'middle', color: 'pencil' });
            return figure(id, W, H, s, label || 'Thermometers using different temperature scales');
        }
    });

    /* ================================================================ VOLUME UNITS (NCERT Chem 11 Fig 1.6; Physics Ch 1)
       A cube 10 cm on each side, built of 1000 cubes 1 cm on each side: 1 cm³ = 1 mL, 1000 cm³ = (10 cm)³ = 1 dm³ = 1 L,
       and 1 L = 10⁻³ m³. To understand it: a slider (or Play) fills the big cube one 1 mL cube at a time, a row of 10, a
       layer of 100, then layer on layer; the readout counts it in every unit. Only the faces that show are drawn. */
    const VU_PLAY = 10;
    function volumeCount(p) { return p.at != null ? Math.min(1000, Math.round(p.at / VU_PLAY * 1000)) : p.filled; }
    reg('volume_units', {
        title: 'Volume units: a 10 cm cube of 1000 one-centimetre cubes (1 cm³ = 1 mL, 1 dm³ = 1 L)',
        use_when: 'Units of volume (NCERT Chem 11 Fig 1.6; Physics Ch 1 Units and Measurement): 1 L = 1000 mL, '
            + '1000 cm³ = 1 dm³, 1 cm³ = 1 mL, 1 L = 10⁻³ m³. With filled (a slider, or Play) the big cube fills one millilitre '
            + 'cube at a time so a student sees why 1000 cm³ make one litre.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            filled: { type: 'number', min: 0, max: 1000, desc: 'how many 1 cm³ cubes are in, 0–1000 (a slider); without it, the book figure (all 1000)' },
            at: { type: 'number', min: 0, desc: 'time when played, s: fills 1000 cubes in 10 s' },
            values: VALUES
        },
        parts: 'litre (the big cube), cube (the 1 cm³ cube), edge, unit-edge',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (p.filled != null && !Number.isInteger(p.filled)) errs.push('filled must be a whole number');
            return errs;
        },
        controls: p => (p.filled != null ? [{ param: 'filled', label: '1 mL cubes in', min: 0, max: 1000, step: 1 }] : []),
        animate: { param: 'at', end: p => (p.filled != null ? VU_PLAY : 0), label: 't' },
        compute(p) {
            const n = volumeCount(p) == null ? 1000 : volumeCount(p);
            return { cubes: n, cm3: n, mL: n, dm3: n / 1000, L: n / 1000, m3: n * 1e-6, full_rows: Math.floor(n / 10), full_layers: Math.floor(n / 100),
                edge_cm: 10, big_cube_cm3: 1000, litre_in_m3: 1e-3 };
        },
        readout(p) {
            if (p.filled == null) return [];
            const c = this.compute(p);
            return [['in the cube', `${c.cubes} cubes of 1 cm³ = ${c.cm3} cm³ = ${c.mL} mL`],
                ['in litres', `${c.cm3} ÷ 1000 = ${num(c.L, 3)} L = ${num(c.dm3, 3)} dm³${c.cubes === 1000 ? ' (full!)' : ''}`, c.cubes === 1000 ? 'good' : null],
                ['so far', `${c.full_layers} full layer${c.full_layers === 1 ? '' : 's'} of 100, ${c.full_rows % 10} more row${c.full_rows % 10 === 1 ? '' : 's'} of 10, ${c.cubes % 10} more`],
                ['why 1000', '1 dm³ = (10 cm)³ = 10 × 10 × 10 cm³; and 1 L = 1 dm³ = 10⁻³ m³']];
        },
        render(p, id, label) {
            const live = p.filled != null, n = live ? volumeCount(p) : 1000;
            const W = 640, H = live ? 500 : 440, s = live ? 23 : 25, dx = 0.36 * s, dy = -0.27 * s, x0 = 70, yb = live ? 410 : 350;
            // a point of the cube grid: x right, y up, z back (drawn up and to the right)
            const P = (x, y, z) => [x0 + x * s + z * dx, yb - y * s + z * dy];
            const filled = new Set();
            for (let i = 0; i < n; i++) filled.add(`${i % 10},${Math.floor(i / 100)},${Math.floor(i / 10) % 10}`);
            const has = (x, y, z) => filled.has(`${x},${y},${z}`);
            const col = live ? { front: '#CFE3F7', top: '#EEF6FF', right: '#9DC0E6', edge: '#4F79A8' } : { front: '#ECEFF2', top: '#FFFFFF', right: '#C4CBD3', edge: '#6F7A86' };
            const poly = (pts, fill) => `<path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:${fill};stroke:${col.edge}" stroke-width="0.7"/>`;
            let cubes = '';
            for (let z = 9; z >= 0; z--) for (let y = 0; y < 10; y++) for (let x = 0; x < 10; x++) {
                if (!has(x, y, z)) continue;
                if (!has(x, y, z - 1)) cubes += poly([P(x, y, z), P(x + 1, y, z), P(x + 1, y + 1, z), P(x, y + 1, z)], col.front);
                if (!has(x, y + 1, z)) cubes += poly([P(x, y + 1, z), P(x + 1, y + 1, z), P(x + 1, y + 1, z + 1), P(x, y + 1, z + 1)], col.top);
                if (!has(x + 1, y, z)) cubes += poly([P(x + 1, y, z), P(x + 1, y, z + 1), P(x + 1, y + 1, z + 1), P(x + 1, y + 1, z)], col.right);
            }
            // the whole litre as a wire frame, so the empty part shows what is still to fill
            const c = [P(0, 0, 0), P(10, 0, 0), P(10, 10, 0), P(0, 10, 0), P(0, 0, 10), P(10, 0, 10), P(10, 10, 10), P(0, 10, 10)];
            const e = (a, b, dash) => ln(c[a][0], c[a][1], c[b][0], c[b][1], 'ink', 1.2, dash);
            const back = live ? e(4, 5, '4 4') + e(4, 7, '4 4') + e(0, 4, '4 4') : '';
            const frame = live ? e(0, 1) + e(1, 2) + e(2, 3) + e(3, 0) + e(1, 5) + e(2, 6) + e(3, 7) + e(5, 6) + e(6, 7) : '';
            let s2 = part(id, 'litre', back + cubes + frame);
            // dimensions under the front edge, as in the book: the whole edge (10 cm = 1 dm) and one cube (1 cm)
            const yd = yb + 44;
            s2 += part(id, 'edge', ln(x0, yb + 4, x0, yd + 8, 'ink', 1) + ln(x0 + 10 * s, yb + 4, x0 + 10 * s, yd + 8, 'ink', 1) + dim(id, x0, yd, x0 + 10 * s, yd) + `<rect x="${x0 + 5 * s - 54}" y="${yd - 11}" width="108" height="20" style="fill:var(--paper, #FFFBEA)"/>` + tx(x0 + 5 * s, yd + 6, '10 cm = 1 dm', { size: 17, anchor: 'middle', weight: 700 }));
            s2 += part(id, 'unit-edge', ln(x0 + s, yb + 4, x0 + s, yb + 20, 'ink', 1) + arr(id, x0 + s + 34, yb + 14, x0 + s + 2, yb + 14, 'ink', 1.2) + tx(x0 + s + 38, yb + 19, '1 cm', { size: 15, weight: 700 }));
            // the single 1 cm³ cube at the side
            const ux = x0 + 10 * s + 0.36 * s * 10 + 90, uy = yb;
            const U = (x, y, z) => [ux + x * s + z * dx, uy - y * s + z * dy];
            s2 += part(id, 'cube', poly([U(0, 0, 0), U(1, 0, 0), U(1, 1, 0), U(0, 1, 0)], col.front) + poly([U(0, 1, 0), U(1, 1, 0), U(1, 1, 1), U(0, 1, 1)], col.top) + poly([U(1, 0, 0), U(1, 0, 1), U(1, 1, 1), U(1, 1, 0)], col.right)
                + arr(id, ux - 26, uy + 14, ux - 2, uy + 14, 'ink', 1.2) + arr(id, ux + s + 26, uy + 14, ux + s + 2, uy + 14, 'ink', 1.2) + tx(ux + s + 30, uy + 19, '1 cm', { size: 15, weight: 700 })
                + tx(ux - 20, uy - 66, 'Volume: 1 cm³', { size: 16, weight: 700 }) + tx(ux + 6, uy - 46, '= 1 mL', { size: 16, weight: 700 }));
            const tl = W - 30;
            if (!live) s2 += [['Volume: 1000 cm³;', 0], ['1000 mL;', 1], ['1 dm³;', 2], ['1 L.', 3]].map(([t, i]) => tx(tl, 40 + i * 22, t, { size: 17, anchor: 'end', weight: 700 })).join('');
            else {
                const k = this.compute(p);
                s2 += tx(20, 30, 'Filling one litre, one millilitre at a time', { size: 21, weight: 700 })
                    + tx(20, 54, `${k.cubes} cubes of 1 cm³ = ${k.cm3} cm³ = ${k.mL} mL = ${num(k.L, 3)} L`, { size: 17, color: k.cubes === 1000 ? 'green' : 'ink', weight: 700 })
                    + tx(20, 76, k.cubes === 1000 ? 'full: (10 cm)³ = 1000 cm³ = 1 dm³ = 1 L' : 'a row is 10 mL, a layer 100 mL; 10 layers make the litre', { size: 15, color: 'pencil' });
            }
            if (!live) s2 = `<rect x="0" y="0" width="${W}" height="${H}" style="fill:#FFF6C9;opacity:.45"/>` + s2;
            return figure(id, W, H, s2, label || 'Different units used to express volume');
        }
    });

    /* ================================================================ GLASSWARE (NCERT Chem 11 Fig 1.7; titration)
       Burette, pipette, graduated cylinder and volumetric flask in shaded glass, as the book shows them. To understand
       them: read the meniscus. A water surface in glass curves up at the wall (the capillary length of water is 2.7 mm),
       so the reading is taken at the bottom of the curve, with the eye level with it. The marks are on the front of the
       glass and the bottom of the meniscus is on the tube's axis, a radius R behind them, so an eye h above the level and
       D = 25 cm away sees the bottom of the meniscus against a mark h·R/(D + R) higher (the parallax of parallax_reading).
       A cylinder's numbers grow upwards, so it reads high; a burette's grow downwards, so it reads low. Tube sizes are
       typical ones (100 mL cylinder: inner radius 13.5 mm; 50 mL burette 5.5 mm; 25 mL pipette stem 2 mm; 1 L flask neck
       9 mm), and the error follows from them. */
    const GLASS = {
        burette: { name: 'Burette', R: 5.5, dir: -1, minor: 0.1, major: 1, label: 1, cap: 50, unit: 'mL' },
        cylinder: { name: 'Graduated cylinder', R: 13.5, dir: 1, minor: 1, major: 10, label: 10, cap: 100, unit: 'mL' },
        pipette: { name: 'Pipette', R: 2, dir: 1, mark: 25, cap: 25, unit: 'mL' },
        flask: { name: 'Volumetric flask', R: 9, dir: 1, mark: 1000, cap: 1000, unit: 'mL' }
    };
    const gdot = (x, y, r, fill) => `<circle cx="${num(x, 1)}" cy="${num(y, 1)}" r="${r}" style="fill:${fill}"/>`;
    const CAP_LEN = 2.7, EYE_D = 250;                         // capillary length of water, mm; reading distance, mm
    const mlPerMm = d => Math.PI * GLASS[d].R * GLASS[d].R / 1000;
    function glassFacts(p) {
        const d = GLASS[p.device], v = p.volume_mL != null ? p.volume_mL : (d.mark || (d.dir > 0 ? 60 : 12.3)), h = p.eye_mm || 0;
        const shift_mm = h * d.R / (EYE_D + d.R);             // where the sight line meets the front of the glass, above the level
        const reading = d.mark ? null : v + d.dir * shift_mm * mlPerMm(p.device);
        const offMark_mm = d.mark ? (v - d.mark) / mlPerMm(p.device) : null;   // meniscus bottom above (+) or below the mark
        return { device: p.device, name: d.name, true_reading: v, eye_mm: h, eye_distance_mm: EYE_D, radius_mm: d.R, shift_mm, mL_per_mm: mlPerMm(p.device),
            read: reading, error_mL: reading == null ? null : reading - v, mark: d.mark || null, meniscus_vs_mark_mm: offMark_mm,
            looks_on_mark: d.mark ? Math.abs(offMark_mm + shift_mm) < 0.25 : null, wall_rise_mm: Math.min(Math.SQRT2 * CAP_LEN, d.R) };
    }
    // the drawings of the book's four devices (px); each returns {svg, levelY(reading), ...} with the liquid at `level`
    function drawBurette(id, cx, y0, y1, level) {
        const hw = 8, yz = y0 + 26, y50 = y1 - 34, Y = r => yz + r / 50 * (y50 - yz), yl = Y(level);
        let s = `<path d="M${cx - hw},${y0} V${y1 - 14} H${cx + hw} V${y0} Z" style="fill:url(#${id}-glback)"/>`;
        s += `<rect x="${cx - hw + 2}" y="${num(yl, 1)}" width="${2 * hw - 4}" height="${num(y1 - 14 - yl, 1)}" style="fill:url(#${id}-liq)"/>`;
        s += `<path d="M${cx - 3},${y1 + 4} L${cx - 1},${y1 + 34} H${cx + 1} L${cx + 3},${y1 + 4} Z" style="fill:url(#${id}-liq);stroke:#5F86A3" stroke-width="1"/>`;
        s += `<path d="M${cx - hw},${y0} V${y1 - 14} H${cx + hw} V${y0}" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1.5"/>`;
        // stopcock: barrel and handle
        s += `<rect x="${cx - 5}" y="${y1 - 14}" width="10" height="18" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1.2"/><circle cx="${cx}" cy="${y1 - 4}" r="7" style="fill:#E8EEF3;stroke:#5F86A3" stroke-width="1.3"/>`
            + `<rect x="${cx + 6}" y="${y1 - 7}" width="16" height="6" rx="2" style="fill:#C9D3DC;stroke:#5F86A3" stroke-width="1"/>`;
        for (let r = 0; r <= 50; r++) {
            const y = Y(r), big = r % 10 === 0, mid = r % 5 === 0;
            s += ln(cx - hw, y, cx - hw + (big ? 9 : mid ? 7 : 4), y, 'ink', big ? 1.2 : 0.7);
            if (big) s += tx(cx - hw - 4, y + 5, String(r), { size: 13, anchor: 'end' });
        }
        s += tx(cx - hw - 4, y0 + 10, 'mL', { size: 13, anchor: 'end' });
        return { svg: s, Y, level: yl };
    }
    function drawPipette(id, cx, y0, y1, level) {
        const ym = y0 + 64, bt = y0 + 120, bb = y0 + 230, hw = 3, bw = 12, tip = y1;
        const out = `M${cx - hw},${y0} V${bt} C${cx - hw},${bt + 10} ${cx - bw},${bt + 14} ${cx - bw},${bt + 30} V${bb - 30} C${cx - bw},${bb - 14} ${cx - hw},${bb - 10} ${cx - hw},${bb} L${cx - 1},${tip} H${cx + 1} L${cx + hw},${bb} C${cx + hw},${bb - 10} ${cx + bw},${bb - 14} ${cx + bw},${bb - 30} V${bt + 30} C${cx + bw},${bt + 14} ${cx + hw},${bt + 10} ${cx + hw},${bt} V${y0}`;
        const yl = ym - (level - 25) / mlPerMm('pipette') * 2;     // 2 px per mm near the mark
        let s = `<path d="${out} Z" style="fill:url(#${id}-glback)"/>`;
        s += `<clipPath id="${id}-pipc"><path d="${out} Z"/></clipPath><rect x="${cx - bw}" y="${num(yl, 1)}" width="${2 * bw}" height="${num(tip - yl, 1)}" clip-path="url(#${id}-pipc)" style="fill:url(#${id}-liq)"/>`;
        s += `<path d="${out}" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1.4"/>`;
        s += ln(cx - hw - 3, ym, cx + hw + 3, ym, 'ink', 1.4);
        s += `<text x="${cx + 5}" y="${(bt + bb) / 2}" font-size="13" text-anchor="middle" transform="rotate(-90 ${cx + 5} ${(bt + bb) / 2})" style="fill:var(--ink)">25 mL</text>`;
        return { svg: s, mark: ym, level: yl };
    }
    function drawCylinder(id, cx, y0, y1, level) {
        const hw = 22, yb = y1 - 12, y100 = y0 + 26, Y = r => yb - r / 100 * (yb - y100), yl = Y(level);
        let s = `<path d="M${cx - hw},${y0} V${yb} H${cx + hw} V${y0} Z" style="fill:url(#${id}-glback)"/>`;
        s += `<rect x="${cx - hw + 2}" y="${num(yl, 1)}" width="${2 * hw - 4}" height="${num(yb - yl, 1)}" style="fill:url(#${id}-liq)"/>`
            + `<path d="M${cx - hw + 2},${num(yl - 4, 1)} Q${cx},${num(yl + 3, 1)} ${cx + hw - 2},${num(yl - 4, 1)}" style="fill:none;stroke:rgba(40,90,140,.6)" stroke-width="1.2"/>`;
        s += `<path d="M${cx - hw},${y0} V${yb} H${cx + hw} V${y0}" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1.6"/>`
            + `<path d="M${cx + hw},${y0} q6,-2 8,-9" style="fill:none;stroke:#5F86A3" stroke-width="1.6"/>`
            + `<path d="M${cx - hw - 4},${yb} L${cx - 44},${y1} H${cx + 44} L${cx + hw + 4},${yb} Z" style="fill:#4C5562;stroke:#2E343C" stroke-width="1"/>`;
        for (let r = 0; r <= 100; r += 2) {
            const y = Y(r), big = r % 10 === 0;
            if (r === 0) continue;
            s += ln(cx - hw, y, cx - hw + (big ? 14 : 7), y, 'ink', big ? 1.2 : 0.7);
            if (big) s += tx(cx - hw - 4, y + 5, String(r), { size: 13, anchor: 'end' });
        }
        s += tx(cx - hw - 4, y0 + 10, 'mL', { size: 13, anchor: 'end' });
        return { svg: s, Y, level: yl };
    }
    function drawFlask(id, cx, y0, y1, level) {
        const nw = 7, nb = y0 + 96, ym = y0 + 46, bw = 66;
        const out = `M${cx - nw},${y0} V${nb} C${cx - nw},${nb + 50} ${cx - bw},${y1 - 105} ${cx - bw},${y1 - 38} Q${cx - bw},${y1} ${cx - bw + 26},${y1} H${cx + bw - 26} Q${cx + bw},${y1} ${cx + bw},${y1 - 38} C${cx + bw},${y1 - 105} ${cx + nw},${nb + 50} ${cx + nw},${nb} V${y0}`;
        const yl = ym - (level - 1000) / mlPerMm('flask') * 2;
        let s = `<path d="${out} Z" style="fill:url(#${id}-glback)"/>`;
        s += `<clipPath id="${id}-flc"><path d="${out} Z"/></clipPath><rect x="${cx - bw}" y="${num(yl, 1)}" width="${2 * bw}" height="${num(y1 - yl, 1)}" clip-path="url(#${id}-flc)" style="fill:url(#${id}-liq)"/>`;
        s += `<path d="${out}" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1.6"/>`
            + `<path d="M${cx - bw + 14},${y1 - 40} C${cx - bw + 12},${y1 - 80} ${cx - 30},${nb + 40} ${cx - 14},${nb + 20}" style="fill:none;stroke:#fff;stroke-linecap:round" stroke-width="5" opacity=".6"/>`;
        s += ln(cx - nw - 4, ym, cx + nw + 4, ym, 'ink', 1.5);
        s += `<path d="M${cx - nw - 3},${y0 - 6} H${cx + nw + 3} L${cx + nw},${y0 + 10} H${cx - nw} Z" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1.2"/><circle cx="${cx}" cy="${y0 - 14}" r="9" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1.2"/>`;
        s += tx(cx, y1 - 40, '1 litre', { size: 16, anchor: 'middle', weight: 700 });
        return { svg: s, mark: ym, level: yl };
    }
    const glassDefsAll = id => `<defs>${F.paint.glassDefs(id)}<linearGradient id="${id}-liq" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8FC3EA" stop-opacity=".75"/><stop offset="0.4" stop-color="#C9E5F8" stop-opacity=".65"/><stop offset="1" stop-color="#7AB4E0" stop-opacity=".8"/></linearGradient></defs>`;
    reg('glassware', {
        title: 'Volume measuring glassware: burette, pipette, graduated cylinder, volumetric flask; reading the meniscus',
        use_when: 'Measuring volumes of liquids (NCERT Chem 11 Fig 1.7; titration practicals). Without device: the book\'s four '
            + 'devices. With device and eye_mm (sliders): the meniscus magnified, the line of sight from the eye, and the '
            + 'reading the eye gets: correct only at eye level (the error is computed from the tube\'s radius).',
        subjects: ['Chemistry', 'Physics'],
        params: {
            device: { type: 'string', enum: Object.keys(GLASS), desc: 'one device, magnified at the meniscus (the understanding view)' },
            volume_mL: { type: 'number', min: 0, max: 1100, desc: 'true reading at the bottom of the meniscus (a slider)' },
            eye_mm: { type: 'number', min: -60, max: 60, desc: 'eye height above (+) or below (−) the bottom of the meniscus, mm (a slider)' },
            values: VALUES
        },
        parts: 'burette, pipette, cylinder, flask (book view); device, meniscus, scale, sight, eye (one device)',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (errs.length || !p.device) return errs.concat(p.device == null && (p.volume_mL != null || p.eye_mm != null) ? ['volume_mL and eye_mm need a device'] : []);
            const d = GLASS[p.device], v = p.volume_mL;
            if (v != null && d.mark && Math.abs(v - d.mark) / mlPerMm(p.device) > 12) errs.push(`volume_mL: keep within 12 mm of the ${d.mark} mL mark (${num(d.mark - 12 * mlPerMm(p.device), 2)}–${num(d.mark + 12 * mlPerMm(p.device), 2)} mL)`);
            if (v != null && !d.mark && (v < 1 || v > d.cap - 1)) errs.push(`volume_mL must be between 1 and ${d.cap - 1} mL on this scale`);
            return errs;
        },
        controls(p) {
            if (!p.device) return [];
            const d = GLASS[p.device], k = mlPerMm(p.device);
            return [d.mark ? { param: 'volume_mL', label: 'liquid', min: +num(d.mark - 8 * k, 2), max: +num(d.mark + 8 * k, 2), step: +num(k / 10, 3) || 0.001, unit: 'mL', digits: 3 }
                : { param: 'volume_mL', label: 'true reading', min: 1, max: d.cap - 1, step: d.minor, unit: 'mL' },
            { param: 'eye_mm', label: 'eye height', min: -60, max: 60, step: 1, unit: 'mm' }].filter(c => p[c.param] != null);
        },
        compute(p) {
            if (!p.device) return { devices: Object.values(GLASS).map(d => d.name) };
            return glassFacts(p);
        },
        readout(p) {
            if (!p.device) return [];
            const f = glassFacts(p), d = GLASS[p.device], dig = d.minor ? (d.minor < 1 ? 2 : 1) : 3;
            const where = f.eye_mm === 0 ? 'level with the meniscus' : `${Math.abs(f.eye_mm)} mm ${f.eye_mm > 0 ? 'above' : 'below'} it, 25 cm away`;
            const rows = [['eye', where, f.eye_mm === 0 ? 'good' : null]];
            if (d.mark) {
                rows.push(['meniscus', `bottom ${num(Math.abs(f.meniscus_vs_mark_mm), 2)} mm ${f.meniscus_vs_mark_mm >= 0 ? 'above' : 'below'} the ${d.mark} mL mark (${num(f.true_reading, 3)} mL)`, Math.abs(f.meniscus_vs_mark_mm) < 0.25 ? 'good' : null]);
                rows.push(['it looks', f.looks_on_mark ? 'on the mark' : `${f.meniscus_vs_mark_mm + f.shift_mm > 0 ? 'above' : 'below'} the mark`, f.looks_on_mark === (Math.abs(f.meniscus_vs_mark_mm) < 0.25) ? 'good' : 'bad']);
            } else {
                rows.push(['true reading', `${f.true_reading.toFixed(dig)} mL (bottom of the meniscus)`]);
                rows.push(['you read', `${f.read.toFixed(dig)} mL`, Math.abs(f.error_mL) < d.minor / 2 ? 'good' : 'bad']);
            }
            rows.push(['why', `the marks are on the front of the glass, the meniscus ${d.R} mm behind: shift = h·R/(D + R) = ${num(f.shift_mm, 2)} mm${d.mark ? '' : ` = ${num(Math.abs(f.error_mL), 3)} mL`}`]);
            return rows;
        },
        render(p, id, label) {
            if (!p.device) {
                const W = 640, H = 430;
                let s = glassDefsAll(id) + `<rect x="0" y="0" width="${W}" height="${H}" style="fill:#FFF6C9;opacity:.45"/>`;
                s += part(id, 'burette', drawBurette(id, 70, 36, 334, 0.3).svg);
                s += part(id, 'pipette', drawPipette(id, 170, 30, 368, 25).svg);
                s += part(id, 'cylinder', drawCylinder(id, 300, 84, 368, 60).svg);
                s += part(id, 'flask', drawFlask(id, 500, 120, 368, 1000).svg);
                [['Burette', 70], ['Pipette', 170], ['Graduated cylinder', 300], ['Volumetric flask', 500]].forEach(([t, x]) => { s += tx(x, 404, t, { size: 17, anchor: 'middle' }); });
                return figure(id, W, H, s, label || 'Some volume measuring devices');
            }
            const f = glassFacts(p), d = GLASS[p.device], W = 660, H = 470;
            let s = glassDefsAll(id);
            // the whole device on the left, with a box where the zoom is
            const small = { burette: () => drawBurette(id, 80, 60, 420, f.true_reading), cylinder: () => drawCylinder(id, 90, 110, 430, f.true_reading),
                pipette: () => drawPipette(id, 80, 50, 420, f.true_reading), flask: () => drawFlask(id, 110, 150, 430, f.true_reading) }[p.device]();
            s += part(id, 'device', small.svg);
            const zy = small.level, zx = p.device === 'flask' ? 110 : p.device === 'cylinder' ? 90 : 80;
            s += `<rect x="${zx - 28}" y="${num(zy - 18, 1)}" width="56" height="36" rx="4" style="fill:none;stroke:var(--amber)" stroke-width="2"/>`
                + ln(zx + 28, zy - 18, 250, 90, 'amber', 1, '4 3') + ln(zx + 28, zy + 18, 250, 400, 'amber', 1, '4 3');
            // the magnified cross-section: front wall (with the marks) on the left, the axis, the back wall
            const wx0 = 250, wy0 = 90, ww = 390, wh = 310, k = Math.min(10, 230 / (2 * d.R + 6)), Rpx = d.R * k, xf = wx0 + 120, xa = xf + Rpx, xb = xf + 2 * Rpx, yc = wy0 + wh / 2;
            const Ymm = mm => yc - mm * k;                    // height above the bottom of the meniscus, mm → px
            let z = `<rect x="${wx0}" y="${wy0}" width="${ww}" height="${wh}" rx="10" style="fill:var(--paper, #fff);stroke:var(--amber)" stroke-width="2"/>`;
            z += `<clipPath id="${id}-zc"><rect x="${wx0}" y="${wy0}" width="${ww}" height="${wh}" rx="10"/></clipPath><g clip-path="url(#${id}-zc)">`;
            // liquid with its meniscus: y(x) rises towards each wall over the capillary length
            const rise = x => f.wall_rise_mm * (Math.exp(-(d.R - Math.abs(x)) / CAP_LEN) - Math.exp(-d.R / CAP_LEN)) / (1 - Math.exp(-d.R / CAP_LEN));
            let men = '';
            for (let i = 0; i <= 60; i++) { const x = -d.R + 2 * d.R * i / 60; men += `${i ? 'L' : 'M'}${num(xa + x * k, 1)},${num(Ymm(rise(x)), 1)}`; }
            z += `<path d="${men} L${num(xb, 1)},${wy0 + wh} L${num(xf, 1)},${wy0 + wh} Z" style="fill:url(#${id}-liq)"/>`;
            z += part(id, 'meniscus', `<path d="${men}" style="fill:none;stroke:#2E6FA8" stroke-width="2"/>` + gdot(xa, Ymm(0), 3.5, '#2E6FA8'));
            z += `<rect x="${num(xf - 5, 1)}" y="${wy0}" width="5" height="${wh}" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1"/><rect x="${num(xb, 1)}" y="${wy0}" width="5" height="${wh}" style="fill:url(#${id}-gl);stroke:#5F86A3" stroke-width="1"/>`;
            z += ln(xa, wy0, xa, wy0 + wh, 'pencil', 0.8, '2 4');
            // the scale on the front of the glass: the true value sits at the bottom of the meniscus
            let sc = '';
            const span = wh / 2 / k;
            if (d.mark) {
                const ym = Ymm(-f.meniscus_vs_mark_mm);
                // the mark is etched all round the neck: on the front and the back of the glass
                sc += ln(xf - 5, ym, xf - 22, ym, 'ink', 1.8) + ln(xb + 5, ym, xb + 18, ym, 'ink', 1.8) + tx(xb + 22, ym - 2, `${d.mark} mL`, { size: 14, weight: 700 }) + tx(xb + 22, ym + 14, 'mark', { size: 14, weight: 700 });
            } else {
                const step = d.minor, per = step / mlPerMm(p.device);
                for (let r = Math.ceil((f.true_reading - span * mlPerMm(p.device)) / step) * step; r <= f.true_reading + span * mlPerMm(p.device); r += step) {
                    const rr = Math.round(r / step) * step, y = Ymm(d.dir * (rr - f.true_reading) / mlPerMm(p.device));
                    const big = Math.abs(rr / d.major - Math.round(rr / d.major)) < 1e-6, half = Math.abs(rr / (d.major / 2) - Math.round(rr / (d.major / 2))) < 1e-6;
                    if (per * k < 3 && !half) continue;
                    sc += ln(xf - 5, y, xf - 5 - (big ? 22 : half ? 15 : 9), y, 'ink', big ? 1.4 : 0.9);
                    if (big || (per * k > 9 && half)) sc += tx(xf - 32, y + 5, num(rr, 1), { size: 14, anchor: 'end' });
                }
            }
            z += part(id, 'scale', sc);
            // the line of sight: from the eye (D = 25 cm to the left, h up) to the bottom of the meniscus
            const h = f.eye_mm, slope = h / (EYE_D + d.R), yAt = xpx => Ymm(slope * (xa - xpx) / k);
            const xs = xf - 5, ysh = yAt(xs);
            z += part(id, 'sight', `<line x1="${wx0}" y1="${num(yAt(wx0), 1)}" x2="${num(xa, 1)}" y2="${num(Ymm(0), 1)}" style="stroke:${h === 0 ? 'var(--green)' : 'var(--red, #C0392B)'}" stroke-width="1.8" stroke-dasharray="7 4"/>`
                + gdot(xs, ysh, 4, h === 0 ? 'var(--green)' : 'var(--red, #C0392B)'));
            z += '</g>';
            // the eye, off to the left of the window, at its real height (drawn closer than 25 cm)
            const eyY = clamp(yAt(wx0) - 0, wy0 + 14, wy0 + wh - 14);
            z += part(id, 'eye', `<path d="M${wx0 - 34},${num(eyY, 1)} Q${wx0 - 20},${num(eyY - 11, 1)} ${wx0 - 6},${num(eyY, 1)} Q${wx0 - 20},${num(eyY + 11, 1)} ${wx0 - 34},${num(eyY, 1)} Z" style="fill:#fff;stroke:var(--ink)" stroke-width="1.4"/>` + gdot(wx0 - 14, eyY, 4, 'var(--ink)'));
            s += z;
            const col = f.eye_mm === 0 ? 'green' : 'a';
            s += tx(20, 30, `${d.name}: read the bottom of the meniscus at eye level`, { size: 18, weight: 700 });
            if (d.mark) s += tx(20, 52, f.looks_on_mark ? 'it looks on the mark' + (Math.abs(f.meniscus_vs_mark_mm) < 0.25 ? '' : ' (but it is not: the eye is not level)') : `it looks ${f.meniscus_vs_mark_mm + f.shift_mm > 0 ? 'above' : 'below'} the mark`, { size: 16, weight: 700, color: col });
            else s += tx(20, 52, `true ${f.true_reading.toFixed(d.minor < 1 ? 2 : 1)} mL; the eye reads ${f.read.toFixed(d.minor < 1 ? 2 : 1)} mL`, { size: 16, weight: 700, color: col });
            s += tx(wx0 + 4, wy0 + wh + 20, `magnified ${num(k, 1)}×: the marks are on the front of the glass,`, { size: 12.5, color: 'pencil' })
                + tx(wx0 + 4, wy0 + wh + 36, `the meniscus ${d.R} mm behind them (typical inner radius);`, { size: 12.5, color: 'pencil' })
                + tx(wx0 + 4, wy0 + wh + 52, 'the eye is 25 cm away (drawn closer)', { size: 12.5, color: 'pencil' });
            return figure(id, W, H, s, label || `${d.name}: reading the meniscus`);
        }
    });

    /* ================================================================ ANALYTICAL BALANCE (NCERT Chem 11 Fig 1.5; practicals)
       An equal-arm beam balance in its glass case, with the book's eight labels. Weighing to 0.0001 g, as a chemist does:
       weights from the box go on the right pan (grams down to 10 mg), the 10 mg rider is slid along the graduated right
       arm (at division n it balances n mg, because torque = mass × distance and the arm is ten divisions long), and the
       last fraction of a milligram is read from the pointer: the balance is set so that 1 division of the pointer scale
       is 0.1 mg (its sensitivity). Equal arms mean equal masses balance; the beam tilts towards the heavier pan, up to
       its stops. */
    const WEIGHTS = [['10g', 10], ['5g', 5], ['2g', 2], ['2g*', 2], ['1g', 1], ['500mg', 0.5], ['200mg', 0.2], ['200mg*', 0.2], ['100mg', 0.1], ['50mg', 0.05], ['20mg', 0.02], ['20mg*', 0.02], ['10mg', 0.01]];
    const WMAP = Object.fromEntries(WEIGHTS);
    const wLabel = k => k.replace('*', '');
    const DIV_MG = 0.1, STOP_DIV = 10, TILT_PER_DIV = 0.6;   // pointer: 0.1 mg per division; stops at ±10 divisions; 0.6° per division
    function balanceFacts(p) {
        const ws = p.weights || [], wsum = ws.reduce((a, k) => a + WMAP[k], 0), rider = (p.rider_mg || 0) / 1000;
        const m = p.mass_g != null ? p.mass_g : 0, diff_mg = (m - wsum - rider) * 1000;    // + : the sample side is heavier
        const div = diff_mg / DIV_MG, off = Math.abs(div) > STOP_DIV;
        const shown = Math.max(-STOP_DIV, Math.min(STOP_DIV, div));
        return { sample_g: m, weights: ws.map(wLabel), weights_g: Math.round(wsum * 1e6) / 1e6, rider_mg: p.rider_mg || 0, difference_mg: diff_mg,
            pointer_div: Math.round(shown * 10) / 10, off_scale: off, heavier: Math.abs(diff_mg) < 1e-9 ? 'balanced' : diff_mg > 0 ? 'sample' : 'weights',
            reading_g: off ? null : Math.round((wsum + rider + Math.round(shown * 10) / 10 * DIV_MG / 1000) * 1e5) / 1e5, tilt_deg: shown * TILT_PER_DIV,
            least_count_g: DIV_MG / 1000 };
    }
    reg('balance', {
        title: 'Analytical balance: weights, rider and pointer, reading to 0.0001 g',
        use_when: 'Measuring mass in the laboratory (NCERT Chem 11 Fig 1.5; practicals): the parts of an analytical balance. '
            + 'With mass_g: weigh a sample by tapping weights from the box onto the pan, sliding the 10 mg rider along the '
            + 'beam and reading the pointer (1 division = 0.1 mg), so the mass is known to 0.0001 g.',
        subjects: ['Chemistry', 'Physics'],
        params: {
            mass_g: { type: 'number', min: 0, max: 30, desc: 'the sample\'s true mass, g: the weighing view' },
            weights: { type: 'array', items: { enum: WEIGHTS.map(w => w[0]) }, desc: 'weights on the right pan (tap the box to add or remove)' },
            rider_mg: { type: 'number', min: 0, max: 10, desc: 'rider position on the beam, mg (a slider)' },
            values: VALUES
        },
        parts: 'rider-carrier, beam, rider-knob, pan, levelling-screw, pan-release, beam-release, pointer, weights, sample, box',
        example: {},
        validate(p) {
            const errs = checkParams(this.params, p);
            if (p.weights && new Set(p.weights).size !== p.weights.length) errs.push('each weight can be used once');
            if (p.mass_g == null && (p.weights || p.rider_mg != null)) errs.push('weights and rider_mg need mass_g (the weighing view)');
            return errs;
        },
        controls: p => (p.rider_mg != null ? [{ param: 'rider_mg', label: 'rider', min: 0, max: 10, step: 0.1, unit: 'mg' }] : []),
        act(p, action) {
            const m = /^w:(.+)$/.exec(action || '');
            if (!m || p.mass_g == null || !(m[1] in WMAP)) return null;
            const ws = p.weights || [];
            return Object.assign({}, p, { weights: ws.includes(m[1]) ? ws.filter(k => k !== m[1]) : ws.concat([m[1]]) });
        },
        compute(p) { return p.mass_g == null ? { parts: ['Rider carrier', 'Beam', 'Rider carrier knob', 'Pan', 'Levelling screw', 'Pan release', 'Beam release', 'Pointer and scale'] } : balanceFacts(p); },
        readout(p) {
            if (p.mass_g == null) return [];
            const f = balanceFacts(p);
            const rows = [['weights', `${f.weights.length ? f.weights.join(' + ') : 'none'} = ${f.weights_g.toFixed(2)} g`], ['rider', `${num(f.rider_mg, 1)} mg = ${(f.rider_mg / 1000).toFixed(4)} g`]];
            if (f.off_scale) rows.push(['pointer', `at the stop: the ${f.heavier === 'sample' ? 'sample is heavier: add weights' : 'weights are heavier: take some off'}`, 'bad']);
            else {
                rows.push(['pointer', `${f.pointer_div >= 0 ? '+' : '−'}${Math.abs(f.pointer_div).toFixed(1)} divisions × 0.1 mg = ${f.pointer_div >= 0 ? '+' : '−'}${(Math.abs(f.pointer_div) * DIV_MG / 1000).toFixed(5)} g`]);
                rows.push(['mass', `${f.reading_g.toFixed(4)} g (to 0.0001 g)`, 'good']);
            }
            return rows;
        },
        render(p, id, label) {
            const live = p.mass_g != null, f = live ? balanceFacts(p) : { tilt_deg: 0, weights: [], pointer_div: 0, rider_mg: 0 };
            const W = 680, H = live ? 680 : 520, top = live ? 92 : 30, PL = 196;
            const cx = 340, py = top + 120, L = 140, th = -f.tilt_deg * Math.PI / 180;   // beam pivot; heavier sample (left) tilts it down on the left
            const rot = (x, y) => [cx + (x - cx) * Math.cos(th) - (y - py) * Math.sin(th), py + (x - cx) * Math.sin(th) + (y - py) * Math.cos(th)];
            let s = `<defs><linearGradient id="${id}-wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7A4B2A"/><stop offset="0.5" stop-color="#5B3519"/><stop offset="1" stop-color="#3E230F"/></linearGradient>`
                + `<linearGradient id="${id}-pillar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3E230F"/><stop offset="0.4" stop-color="#7A4B2A"/><stop offset="1" stop-color="#3A210E"/></linearGradient>`
                + `<linearGradient id="${id}-metal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7C828B"/><stop offset="0.5" stop-color="#E1E4E8"/><stop offset="1" stop-color="#6E747D"/></linearGradient>`
                + `<linearGradient id="${id}-brass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9A6E1C"/><stop offset="0.45" stop-color="#F4D483"/><stop offset="1" stop-color="#8A5F14"/></linearGradient>`
                + `<linearGradient id="${id}-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#EAF4FA" stop-opacity=".55"/><stop offset="0.5" stop-color="#FFFFFF" stop-opacity=".15"/><stop offset="1" stop-color="#D4E6F2" stop-opacity=".45"/></linearGradient></defs>`;
            const yb = top + 340;                                   // top of the base
            // case: back glass, pillars, top frame
            s += `<rect x="128" y="${top + 34}" width="424" height="${yb - top - 34}" style="fill:url(#${id}-glass);stroke:#8FA6B8" stroke-width="1.2"/>`;
            // central column and the beam (it turns about the knife edge at the top of the column)
            s += `<rect x="${cx - 6}" y="${py + 6}" width="12" height="${yb - py - 6}" style="fill:url(#${id}-metal);stroke:#4E545C" stroke-width="1"/>`;
            const e1 = rot(cx - L, py), e2 = rot(cx + L, py);
            let beam = `<path d="M${num(rot(cx - L - 8, py - 4)[0], 1)},${num(rot(cx - L - 8, py - 4)[1], 1)} L${num(rot(cx + L + 8, py - 4)[0], 1)},${num(rot(cx + L + 8, py - 4)[1], 1)} L${num(rot(cx + L + 8, py + 4)[0], 1)},${num(rot(cx + L + 8, py + 4)[1], 1)} L${num(rot(cx - L - 8, py + 4)[0], 1)},${num(rot(cx - L - 8, py + 4)[1], 1)} Z" style="fill:url(#${id}-metal);stroke:#3F444B" stroke-width="1.1"/>`;
            for (let i = -10; i <= 10; i++) { if (!i) continue; const a = rot(cx + i * L / 10, py - 4), b = rot(cx + i * L / 10, py - (i % 5 ? 8 : 11)); beam += `<line x1="${num(a[0], 1)}" y1="${num(a[1], 1)}" x2="${num(b[0], 1)}" y2="${num(b[1], 1)}" style="stroke:#2B2F35" stroke-width="1"/>`; }
            beam += `<path d="M${cx - 7},${py + 6} L${cx},${py - 2} L${cx + 7},${py + 6} Z" style="fill:#2B2F35"/>`;
            // the pointer hangs from the beam and swings with it
            const pt = rot(cx, py + PL);
            beam += `<line x1="${cx}" y1="${py}" x2="${num(pt[0], 1)}" y2="${num(pt[1], 1)}" style="stroke:#1F2328" stroke-width="2"/>`;
            // the rider, a small wire hook on the right arm at rider_mg divisions
            const rd = rot(cx + (f.rider_mg || 0) * L / 10, py - 4);
            const rider = `<path d="M${num(rd[0] - 4, 1)},${num(rd[1], 1)} L${num(rd[0], 1)},${num(rd[1] - 10, 1)} L${num(rd[0] + 4, 1)},${num(rd[1], 1)}" style="fill:none;stroke:#B07A10" stroke-width="2.2"/>`;
            s += part(id, 'beam', beam) + part(id, 'rider-carrier', `<rect x="140" y="${top + 82}" width="410" height="5" rx="2" style="fill:url(#${id}-metal);stroke:#4E545C" stroke-width=".8"/>` + rider);
            // pans on stirrups at each end of the beam
            const pan = (e, side) => {
                const [x, y] = e, yp = y + 186;
                let g = `<path d="M${num(x, 1)},${num(y + 4, 1)} V${num(y + 22, 1)}" style="stroke:#3F444B" stroke-width="1.6"/>`
                    + `<path d="M${num(x - 44, 1)},${num(yp, 1)} C${num(x - 46, 1)},${num(y + 70, 1)} ${num(x - 10, 1)},${num(y + 24, 1)} ${num(x, 1)},${num(y + 22, 1)} C${num(x + 10, 1)},${num(y + 24, 1)} ${num(x + 46, 1)},${num(y + 70, 1)} ${num(x + 44, 1)},${num(yp, 1)}" style="fill:none;stroke:#3F444B" stroke-width="1.6"/>`
                    + `<ellipse cx="${num(x, 1)}" cy="${num(yp + 2, 1)}" rx="48" ry="7" style="fill:url(#${id}-metal);stroke:#3F444B" stroke-width="1.1"/>`;
                return { svg: g, x, y: yp };
            };
            const lp = pan(e1, -1), rp = pan(e2, 1);
            s += part(id, 'pan', lp.svg + rp.svg);
            // what is on the pans: the sample (left) and the weights (right), standing on the pans
            if (live) {
                s += part(id, 'sample', `<path d="M${num(lp.x - 24, 1)},${num(lp.y - 3, 1)} Q${num(lp.x, 1)},${num(lp.y - 30, 1)} ${num(lp.x + 24, 1)},${num(lp.y - 3, 1)} Z" style="fill:#F4F1E8;stroke:#9A9585" stroke-width="1"/>`
                    + `<ellipse cx="${num(lp.x, 1)}" cy="${num(lp.y - 1, 1)}" rx="30" ry="5" style="fill:url(#${id}-glass);stroke:#8FA6B8" stroke-width="1"/>`);
                let wx = rp.x - 40, wg = '';
                (p.weights || []).slice().sort((a, b) => WMAP[b] - WMAP[a]).forEach(k => {
                    const g = WMAP[k] >= 1, w = g ? 6 + 4 * Math.cbrt(WMAP[k]) : 7, h = g ? 8 + 6 * Math.cbrt(WMAP[k]) : 3;
                    if (g) wg += `<rect x="${num(wx, 1)}" y="${num(rp.y - h, 1)}" width="${num(w, 1)}" height="${num(h, 1)}" rx="1.5" style="fill:url(#${id}-brass);stroke:#6E4C0E" stroke-width=".8"/><rect x="${num(wx + w / 2 - 2, 1)}" y="${num(rp.y - h - 4, 1)}" width="4" height="4" style="fill:url(#${id}-brass)"/>`;
                    else wg += `<rect x="${num(wx, 1)}" y="${num(rp.y - h, 1)}" width="${num(w, 1)}" height="${h}" style="fill:#D6D9DE;stroke:#6E747D" stroke-width=".6"/>`;
                    wx += w + 2;
                });
                s += part(id, 'weights', wg);
            }
            // pillars, top frame, base and its knobs (drawn over the glass)
            s += `<rect x="96" y="${top + 26}" width="34" height="${yb - top - 26}" style="fill:url(#${id}-pillar)"/><rect x="550" y="${top + 26}" width="34" height="${yb - top - 26}" style="fill:url(#${id}-pillar)"/>`
                + `<rect x="116" y="${top + 26}" width="450" height="10" style="fill:url(#${id}-wood)"/>`;
            s += part(id, 'rider-knob', `<rect x="584" y="${top + 78}" width="10" height="12" style="fill:url(#${id}-metal)"/><circle cx="600" cy="${top + 84}" r="7" style="fill:#2B2F35"/>`);
            s += `<rect x="86" y="${yb}" width="508" height="40" rx="3" style="fill:url(#${id}-wood);stroke:#2E1A0B" stroke-width="1"/><rect x="96" y="${yb + 6}" width="488" height="4" style="fill:#8A5A35;opacity:.6"/>`;
            s += part(id, 'levelling-screw', [116, 564].map(x => `<rect x="${x - 3}" y="${yb + 40}" width="6" height="10" style="fill:#3F444B"/><ellipse cx="${x}" cy="${yb + 52}" rx="12" ry="5" style="fill:#2B2F35"/>`).join(''));
            s += part(id, 'pan-release', `<circle cx="${cx - 34}" cy="${yb + 22}" r="8" style="fill:url(#${id}-metal);stroke:#2B2F35" stroke-width="1"/>`);
            s += part(id, 'beam-release', `<circle cx="${cx + 20}" cy="${yb + 22}" r="13" style="fill:url(#${id}-metal);stroke:#2B2F35" stroke-width="1.2"/><circle cx="${cx + 20}" cy="${yb + 22}" r="6" style="fill:#2B2F35"/>`);
            // the pointer scale at the foot of the column: ±10 divisions, 0.1 mg each
            const sy = py + PL + 4;
            let scl = `<rect x="${cx - 34}" y="${sy}" width="68" height="12" style="fill:#F7F3E3;stroke:#3F444B" stroke-width="1"/>`;
            // tick i sits where the pointer's tip is when it reads i divisions (the tip moves PL·sin(tilt) sideways)
            for (let i = -10; i <= 10; i++) { const x = cx + PL * Math.sin(i * TILT_PER_DIV * Math.PI / 180); scl += `<line x1="${num(x, 1)}" y1="${sy}" x2="${num(x, 1)}" y2="${sy + (i % 5 ? 4 : 7)}" style="stroke:#1F2328" stroke-width="${i % 5 ? 0.6 : 1}"/>`; }
            s += part(id, 'pointer', scl + `<line x1="${num(pt[0], 1)}" y1="${num(pt[1] - 6, 1)}" x2="${num(pt[0], 1)}" y2="${num(sy + 9, 1)}" style="stroke:#C0392B" stroke-width="2"/>`);
            // front glass over everything
            s += `<path d="M140,${top + 40} L200,${top + 40} L150,${yb - 10} Z" style="fill:#fff;opacity:.18"/>`;
            // the book's labels with leader lines
            // a label at (tx0, ty0) with a leader to (x1, y1); centred labels stack away from the part (above or below it)
            const lab = (t, tx0, ty0, x1, y1, anchor) => {
                const lines = t.split('\n'), below = ty0 > y1;
                return ln(tx0, ty0, x1, y1, 'ink', 0.9) + lines.map((ln2, i) => tx(anchor === 'end' ? tx0 - 4 : anchor === 'start' ? tx0 + 4 : tx0,
                    anchor !== 'middle' ? ty0 + 5 + i * 19 : below ? ty0 + 17 + i * 19 : ty0 - 6 - (lines.length - 1 - i) * 19, ln2, { size: 16, anchor })).join('');
            };
            if (!live || p.values !== false) {
                s += lab('Rider\ncarrier', 410, top + 6, 450, top + 82, 'middle');
                s += lab('Beam', 84, top + 92, cx - 60, py - 2, 'end');
                s += lab('Rider\ncarrier\nknob', 622, top + 128, 600, top + 92, 'start');
                s += lab('Pan', 84, py + 140, lp.x - 20, lp.y - 2, 'end');
                s += lab('Levelling\nscrew', 112, yb + 78, 116, yb + 56, 'middle');
                s += lab('Pan\nrelease', 272, yb + 86, cx - 36, yb + 30, 'middle');
                s += lab('Beam\nrelease', 368, yb + 106, cx + 20, yb + 36, 'middle');
                s += lab('Pointer\nand scale', 530, yb + 86, cx + 30, sy + 10, 'middle');
            }
            if (live) {
                // the weight box: tap a weight to put it on the pan or take it off
                const by = H - 52;
                let box = `<rect x="20" y="${by - 26}" width="${W - 40}" height="56" rx="8" style="fill:#5B3519;stroke:#2E1A0B" stroke-width="1"/>`;
                const n = WEIGHTS.length, cw = (W - 60) / n;
                WEIGHTS.forEach(([k, g], i) => {
                    const x = 30 + i * cw + cw / 2, on = (p.weights || []).includes(k);
                    box += `<g data-act="w:${k}" tabindex="0" role="button" aria-label="${wLabel(k)} weight" style="cursor:pointer"><rect x="${num(x - cw / 2 + 2, 1)}" y="${by - 22}" width="${num(cw - 4, 1)}" height="48" rx="5" style="fill:${on ? '#3A2210' : '#E9DCC5'};stroke:#2E1A0B" stroke-width=".8"/>`
                        + (on ? '' : g >= 1 ? `<rect x="${num(x - 5, 1)}" y="${by - 16}" width="10" height="${num(8 + 6 * Math.cbrt(g), 1)}" rx="1.5" style="fill:url(#${id}-brass)"/>` : `<rect x="${num(x - 6, 1)}" y="${by - 10}" width="12" height="4" style="fill:#C9CDD3"/>`)
                        + tx(x, by + 20, wLabel(k), { size: 12.5, anchor: 'middle', color: on ? 'pencil' : 'ink' }) + '</g>';
                });
                s += part(id, 'box', box);
                const c = this.compute(p);
                s += tx(20, 30, 'Weighing to 0.0001 g', { size: 21, weight: 700 })
                    + tx(20, 52, c.off_scale ? `pointer at the stop: the ${c.heavier === 'sample' ? 'sample is heavier, add weights' : 'weights are heavier, take some off'}` : `${c.weights_g.toFixed(2)} g + ${num(c.rider_mg, 1)} mg (rider) ${c.pointer_div >= 0 ? '+' : '−'} ${Math.abs(c.pointer_div).toFixed(1)} × 0.1 mg (pointer) = ${c.reading_g.toFixed(4)} g`,
                        { size: 15, color: c.off_scale ? 'a' : 'green', weight: 700 });
                s += tx(W - 20, H - 88, 'tap a weight to put it on the pan or take it off; slide the rider', { size: 12.5, anchor: 'end', color: 'pencil' });
            }
            return figure(id, W, H, s, label || 'Analytical balance');
        }
    });

    /* ======================================================================
       Class 11, Mechanical Properties of Solids (Chapter 8)
       Real strains are 10⁻⁶ to 10⁻², far too small to see, so a drawing magnifies the deformation on a log
       scale (a bigger strain always looks bigger) and the readout gives the true numbers.
       Played (t), the load goes on smoothly and, where it teaches something, comes off again: an elastic body
       springs back, a plastic one keeps its set. choose: [...] adds tappable chips (kind, material, …) to a
       live figure; a question never passes it, so its figure stays the book's.
       ====================================================================== */
    // moduli in GPa: Y from Table 8.1, G from Table 8.2, B from Table 8.3; brass Y from the text of 8.5.1
    // (900 N gives a 0.1 cm² wire a strain of 0.1 %)
    const MODULI = {
        aluminium: { Y: 70, G: 25, B: 72 }, brass: { Y: 90, G: 36, B: 61 }, copper: { Y: 110, G: 42, B: 140 },
        iron: { Y: 190, G: 70, B: 100 }, steel: { Y: 200, G: 84, B: 160 }, glass: { Y: 65, G: 23, B: 37 },
        lead: { G: 5.6 }, nickel: { G: 77, B: 260 }, tungsten: { G: 150 }, wood: { Y: 13, G: 10 }, concrete: { Y: 30 },
        bone: { Y: 9.4 }, polystyrene: { Y: 3 }, water: { B: 2.2 }, ethanol: { B: 0.9 }, carbon_disulphide: { B: 1.56 },
        glycerine: { B: 4.76 }, mercury: { B: 25 }, air: { B: 1.0e-4 }
    };
    const modulusOf = (p, kind) => (typeof p.modulus === 'number' ? p.modulus : (MODULI[p.material] || {})[kind]);
    const sup = e => String(e).split('').map(c => SUP[c]).join('');
    // readouts: 3 significant figures, powers of ten below 0.01 and from 10⁴ — a strain is never rounded to 0
    function sig(v, unit) {
        if (v == null || !isFinite(v)) return '—';
        const a = Math.abs(v);
        let s;
        if (a === 0) s = '0';
        else if (a >= 1e4 || a < 1e-2) {
            let e = Math.floor(Math.log10(a)), m = +(v / 10 ** e).toPrecision(3);
            if (Math.abs(m) >= 10) { m /= 10; e += 1; }
            s = `${m.toFixed(2)} × 10${sup(e)}`;
        } else s = String(+v.toPrecision(3));
        return s.replace(/^-/, '−') + (unit ? ` ${unit}` : '');
    }
    // a given value as the book writes it: 9.0 × 10⁴ N, 1.5 m, 0.25 cm
    function gnum(v) {
        const a = Math.abs(v);
        if (a !== 0 && (a >= 1e4 || a < 1e-2)) {
            let e = Math.floor(Math.log10(a)), m = +(v / 10 ** e).toPrecision(3);
            if (Math.abs(m) >= 10) { m /= 10; e += 1; }
            return `${Number.isInteger(m) ? m.toFixed(1) : m} × 10${sup(e)}`.replace(/^-/, '−');
        }
        return String(+v.toPrecision(4)).replace(/^-/, '−');
    }
    const giv = (p, sym, v, unit) => (p.values === false || v == null ? sym : `${sym} = ${gnum(v)}${unit ? ` ${unit}` : ''}`);
    // a strain of 10⁻⁶ … 10⁻¹ drawn as lo … hi px
    const magnify = (strain, lo, hi) => { const a = Math.abs(strain); return a > 0 ? lo + (hi - lo) * clamp((Math.log10(a) + 6) / 5, 0, 1) : 0; };
    // a slider from 0 to a round number about twice the value, in steps that land on the value
    function upTo(param, label, v, unit, from0 = true) {
        const top = v > 0 ? 2 * v : 1, e = 10 ** Math.floor(Math.log10(top));
        const max = [1, 2, 2.5, 5, 10].map(k => k * e).find(x => x >= top * (1 - 1e-12));
        let step = max / 20;
        for (let k = Math.floor(Math.log10(max / 20)); k > Math.floor(Math.log10(max / 20)) - 7; k--) {
            const s = [5, 2, 1].map(f => f * 10 ** k).find(x => x <= max / 20 * (1 + 1e-9) && Math.abs(v / x - Math.round(v / x)) < 1e-6);
            if (s) { step = s; break; }
        }
        return { param, label, min: from0 ? 0 : step, max, step: +step.toPrecision(6), unit };
    }
    // upright cylinder: sides, the front half of the bottom rim, the top face; dash: outline only
    function cylinder(cx, top, h, rx, o = {}) {
        const ry = o.ry || 9, b = top + h, st = o.dash ? 'var(--pencil)' : 'var(--ink)', da = o.dash ? ' stroke-dasharray="6 5"' : '';
        const fill = o.dash ? 'none' : (o.fill || 'var(--fig-box, #9CCBEA)'), dx = o.shift || 0;   // shift: the top face moved right (shear)
        return `<path d="M${num(cx - rx + dx, 1)},${num(top, 1)} L${num(cx - rx, 1)},${num(b, 1)} A${num(rx, 1)},${ry} 0 0 0 ${num(cx + rx, 1)},${num(b, 1)} L${num(cx + rx + dx, 1)},${num(top, 1)} Z" style="fill:${fill};stroke:${st}" stroke-width="1.8"${da}/>`
            + `<ellipse cx="${num(cx + dx, 1)}" cy="${num(top, 1)}" rx="${num(rx, 1)}" ry="${ry}" style="fill:${o.dash ? 'none' : 'var(--paper, #FCFAF4)'};stroke:${st}" stroke-width="1.8"${da}/>`
            + (o.dash ? `<path d="M${num(cx - rx, 1)},${num(b, 1)} A${num(rx, 1)},${ry} 0 0 1 ${num(cx + rx, 1)},${num(b, 1)}" style="fill:none;stroke:${st}" stroke-width="1.4"${da}/>` : '');
    }
    const quad = (pts, fill, c = 'ink', w = 1.8, dash) => `<path d="M${pts.map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L')} Z" style="fill:${fill};stroke:${cvar(c)}" stroke-width="${w}"${dash ? ' stroke-dasharray="6 5"' : ''} stroke-linejoin="round"/>`;
    const scaled = (x, y, k, body) => `<g transform="translate(${num(x, 1)} ${num(y, 1)}) scale(${k}) translate(${num(-x, 1)} ${num(-y, 1)})">${body}</g>`;

    // played load: rises smoothly to full in RAMP s and holds; released, it comes off again in DROP s
    const RAMP = 2.5, HOLD = 1, DROP = 1.5;
    const ease = x => { const u = clamp(x, 0, 1); return u * u * (3 - 2 * u); };
    function loadAt(t, release) {
        if (t == null) return 1;   // the still figure: the full load
        if (t <= RAMP) return ease(t / RAMP);
        if (!release || t <= RAMP + HOLD) return 1;
        return 1 - ease((t - RAMP - HOLD) / DROP);
    }
    const loadEnd = release => RAMP + (release ? HOLD + DROP + 0.5 : 0.5);
    const T_PARAM = { type: 'number', min: 0, desc: 'time when played, s: the load goes on (set by Play)' };
    const RELEASE = { type: 'boolean', desc: 'when played, take the load off again at the end (default true): an elastic body springs back' };
    // played and past the hold: the load is coming off
    const unloading = (t, release) => t != null && release && t > RAMP + HOLD;
    const pct = k => `${Math.round(k * 100)} %`;
    // a row of tappable chips: [{act, text, on}]; drawn only for choose: [...] (live notes), so questions never show them
    function chips(x, y, list, title) {
        let cx = x, s = title ? tx(x, y - 7, title, { size: 15, color: 'pencil' }) : '';
        list.forEach(c => {
            const w = Math.max(48, c.text.length * 8.6 + 22);
            s += `<g data-act="${esc(c.act)}" tabindex="0" role="button" aria-pressed="${c.on ? 'true' : 'false'}" aria-label="${esc(c.text)}" style="cursor:pointer">`
                + `<rect x="${num(cx, 1)}" y="${num(y, 1)}" width="${num(w, 1)}" height="28" rx="14" style="fill:${c.on ? 'var(--fig-v)' : 'var(--paper, #FCFAF4)'};stroke:${c.on ? 'var(--fig-v)' : 'var(--pencil)'}" stroke-width="1.4"/>`
                + `<text x="${num(cx + w / 2, 1)}" y="${num(y + 19.5, 1)}" font-size="16" text-anchor="middle" font-family="Inter, system-ui, sans-serif" style="fill:${c.on ? 'var(--paper, #FCFAF4)' : 'var(--ink)'}">${esc(c.text)}</text></g>`;
            cx += w + 8;
        });
        return s;
    }
    const CHOOSE = (opts, what) => ({ type: 'array', items: { enum: opts }, desc: `live notes: tappable chips to switch ${what}` });
    const chose = (p, k) => Array.isArray(p.choose) && p.choose.includes(k);
    const nice = m => m.replace('_', ' ');
    // a horizontal meter: a filled bar, its value and a mark for a limit (fraction 0–1 of the bar)
    function meter(x, y, w, frac, text, o = {}) {
        const f = clamp(frac, 0, 1), over = o.limit != null && frac > o.limit;
        return `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(w, 1)}" height="14" rx="3" style="fill:var(--sticky-gray, #EEF0F3);stroke:var(--pencil)" stroke-width="1"/>`
            + (f > 0 ? `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(w * f, 1)}" height="14" rx="3" style="fill:${cvar(over ? 'a' : o.color || 'v')}"/>` : '')
            + (o.limit != null ? ln(x + w * o.limit, y - 5, x + w * o.limit, y + 19, 'ink', 2) : '')
            + tx(x, y - 6, text, { size: 16, color: over ? 'a' : 'ink' });
    }

    /* ======================================================================
       Section 8.1  elastic and plastic: a spring returns, putty keeps the dent; the ball-and-spring picture of a solid
       ====================================================================== */
    const EP_PULL = 1.6, EP_HOLD = 2.4, EP_BACK = 3.6, EP_END = 4.2;
    // how deformed now (0–1) and whether the force is on, at time t; null t: the still figure, held deformed
    function epState(t, plastic) {
        if (t == null) return { k: 1, on: true, phase: 'held' };
        if (t <= EP_PULL) return { k: ease(t / EP_PULL), on: true, phase: 'pulling' };
        if (t <= EP_HOLD) return { k: 1, on: true, phase: 'held' };
        return { k: plastic ? 1 : 1 - ease((t - EP_HOLD) / (EP_BACK - EP_HOLD)), on: false, phase: 'released' };
    }
    reg('elastic_plastic', {
        title: 'Elastic or plastic: a spring springs back, putty keeps its new shape',
        use_when: 'Elasticity and plasticity (Section 8.1): a helical spring pulled and let go regains its length (elastic deformation); a lump of putty or mud pressed and let go stays dented (plastic deformation); lattice: atoms joined by spring-like bonds, the picture behind the restoring force.',
        params: {
            kind: { type: 'string', required: true, enum: ['compare', 'spring', 'putty', 'lattice'], desc: 'compare: spring and putty side by side; lattice: atoms and bonds stretched' },
            t: { type: 'number', min: 0, desc: 'time when played, s: pulled or pressed, held, then let go' }
        },
        parts: 'spring, putty, force, original, atoms, bonds, restoring',
        example: { kind: 'compare' },
        animate: { param: 't', end: () => EP_END, label: 't' },
        validate(p) { return checkParams(this.params, p); },
        compute(p) {
            const s = epState(p.t, false), q = epState(p.t, true);
            return { phase: s.phase, spring_stretch: s.k, putty_dent: q.k, force_on: s.on };
        },
        readout(p) {
            const c = this.compute(p), rows = [['now', { pulling: 'the force is being applied', held: 'deformed: the force holds it', released: 'the force is removed' }[c.phase]]];
            if (p.kind !== 'putty') rows.push([p.kind === 'lattice' ? 'atoms' : 'spring', c.phase !== 'released' ? (p.kind === 'lattice' ? 'bonds stretched: they pull back' : 'stretched') : c.spring_stretch < 0.02 ? 'back to its size: elastic' : 'springing back…', c.phase === 'released' ? 'good' : null]);
            if (p.kind === 'compare' || p.kind === 'putty') rows.push(['putty', c.phase !== 'released' ? 'dented' : 'stays dented: plastic', c.phase === 'released' ? 'bad' : null]);
            return rows;
        },
        render(p, id, label) {
            const c = this.compute(p), on = c.force_on, W = p.kind === 'compare' ? 620 : 420, H = 300;
            let body = '';
            const spring = (x0, y) => {
                const L0 = 150, L = L0 + 70 * c.spring_stretch, xe = x0 + L, nat = x0 + L0 + 8;
                let s = wall(x0, y - 50, y + 50);
                s += part(id, 'original', `${ln(nat, y - 34, nat, y + 34, 'pencil', 1.4, true)}${tx(nat, y + 54, 'natural length', { anchor: 'middle', size: 15, color: 'pencil' })}`);
                s += part(id, 'spring', coil(x0 + 4, xe, y, 7, 11) + ball(xe + 8, y, 8, 'var(--fig-box, #9CCBEA)'));
                if (on) s += part(id, 'force', `${arr(id, xe + 18, y, xe + 18 + 26 + 44 * c.spring_stretch, y, 'a', 3)}${tx(xe + 26, y - 14, 'pull', { size: 18, color: 'a' })}`);
                return s;
            };
            const putty = (cx, gy) => {
                const w = 150, h = 60, dent = 26 * c.putty_dent, top = gy - h;
                let s = ground(cx - 110, cx + 110, gy);
                s += part(id, 'original', `<path d="M${cx - w / 2},${gy} L${cx - w / 2},${top} Q${cx},${top - 16} ${cx + w / 2},${top} L${cx + w / 2},${gy}" style="fill:none;stroke:var(--pencil)" stroke-width="1.4" stroke-dasharray="6 5"/>`);
                s += part(id, 'putty', `<path d="M${cx - w / 2 - 6 * c.putty_dent},${gy} L${cx - w / 2 - 4 * c.putty_dent},${top + 4 * c.putty_dent} Q${cx - 34},${top - 10} ${cx - 26},${num(top + dent * 0.6, 1)} Q${cx},${num(top + dent * 1.4, 1)} ${cx + 26},${num(top + dent * 0.6, 1)} Q${cx + 34},${top - 10} ${cx + w / 2 + 4 * c.putty_dent},${top + 4 * c.putty_dent} L${cx + w / 2 + 6 * c.putty_dent},${gy} Z" style="fill:var(--fig-a);fill-opacity:0.35;stroke:var(--ink)" stroke-width="2"${R(id)}/>`);
                if (on) s += part(id, 'force', `${arr(id, cx, top - 70, cx, num(top + dent * 0.9 - 8, 1), 'a', 3)}${tx(cx + 10, top - 50, 'press', { size: 18, color: 'a' })}`);
                return s;
            };
            if (p.kind === 'compare') {
                body += spring(30, 120) + tx(120, 40, 'helical spring', { anchor: 'middle', size: 20 });
                body += putty(470, 250) + tx(470, 40, 'lump of putty', { anchor: 'middle', size: 20 });
            } else if (p.kind === 'spring') body += spring(40, 140);
            else if (p.kind === 'putty') body += putty(210, 240);
            else {
                // 4 × 3 atoms; the right column is pulled, the bonds stretch evenly and pull back on the atoms
                const nx = 4, ny = 3, a0 = 70, x0 = 70, y0 = 80, s = 1 + 0.32 * c.spring_stretch, ax = i => x0 + i * a0 * s, ay = j => y0 + j * a0;
                let bonds = '', atoms = '', back = '';
                for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
                    if (i < nx - 1) bonds += coil(ax(i) + 12, ax(i + 1) - 12, ay(j), 4, 6, c.spring_stretch > 0.05 ? 'amber' : 'ink');
                    if (j < ny - 1) bonds += `<g transform="rotate(90 ${num(ax(i), 1)} ${num(ay(j), 1)})">${coil(ax(i) + 12, ax(i) + a0 - 12, ay(j), 4, 6)}</g>`;
                    atoms += ball(ax(i), ay(j), 11, 'var(--fig-box, #9CCBEA)');
                }
                if (c.spring_stretch > 0.05) for (let j = 0; j < ny; j++) back += arr(id, ax(nx - 1) - 14, ay(j) - 16, ax(nx - 1) - 14 - 30 * c.spring_stretch, ay(j) - 16, 'green', 2.2);
                body += part(id, 'original', ln(x0 + (nx - 1) * a0, y0 - 30, x0 + (nx - 1) * a0, ay(ny - 1) + 30, 'pencil', 1.4, true));
                body += part(id, 'bonds', bonds) + part(id, 'atoms', atoms) + part(id, 'restoring', back);
                if (on) body += part(id, 'force', [0, 1, 2].map(j => arr(id, ax(nx - 1) + 16, ay(j), ax(nx - 1) + 40 + 30 * c.spring_stretch, ay(j), 'a', 2.6)).join('') + tx(ax(nx - 1) + 22, y0 - 26, 'pull', { size: 18, color: 'a' }));
                body += tx(W - 12, H - 12, 'bonds act like springs', { anchor: 'end', size: 16, color: 'pencil' });
            }
            const k = [['spring', 'spring'], ['putty', 'putty'], ['force', 'applied force'], ['original', 'shape before'], ['atoms', 'atoms'], ['bonds', 'interatomic bonds, like springs'], ['restoring', 'restoring forces']];
            const want = { compare: ['spring', 'putty', 'force', 'original'], spring: ['spring', 'force', 'original'], putty: ['putty', 'force', 'original'], lattice: ['atoms', 'bonds', 'restoring', 'force', 'original'] }[p.kind];
            return figure(id, W, H, body, label, key(k.filter(q => want.includes(q[0]))));
        }
    });

    /* ======================================================================
       Fig 8.1 (a)–(d)  a body under tensile, shearing or hydraulic stress
       ====================================================================== */
    const KIND_MOD = { tension: 'Y', compression: 'Y', shear: 'G', book: 'G', hydraulic: 'B' };
    const KIND_CHIPS = [['tension', 'stretch'], ['compression', 'squeeze'], ['shear', 'shear'], ['hydraulic', 'all round']];
    const MAT_CHIPS = { Y: ['steel', 'copper', 'aluminium', 'glass', 'bone'], G: ['steel', 'copper', 'aluminium', 'lead'], B: ['steel', 'glass', 'water', 'mercury'] };
    const bodyArea = p => (p.A != null ? p.A : p.d_mm != null ? Math.PI * (p.d_mm / 2000) ** 2 : null);
    reg('stress_body', {
        title: 'A body under stress: stretched, compressed, sheared or squeezed all round',
        use_when: 'Stress and strain (Fig 8.1): a cylinder stretched by ΔL or compressed (Young\'s modulus, Example 8.1), a cylinder or a book sheared through an angle θ (shear modulus), a body in a fluid losing volume ΔV (bulk modulus, Example 8.5); Poisson\'s ratio: the stretched rod gets thinner; atoms: the bonds inside stretch and pull back (the restoring force). Moduli from the book\'s Tables 8.1–8.3 by material.',
        params: {
            kind: { type: 'string', required: true, enum: ['tension', 'compression', 'shear', 'book', 'hydraulic'], desc: 'tension or compression: a cylinder along its length (Fig 8.1 a); shear: a cylinder sheared through θ (8.1 b); book: a book pushed sideways (8.1 c); hydraulic: a body in a fluid (8.1 d)' },
            F: { type: 'number', min: 0, desc: 'force, N (all kinds but hydraulic)' },
            A: { type: 'number', min: 1e-12, desc: 'area, m²: the cross-section (tension) or the face the force acts along (shear)' },
            d_mm: { type: 'number', min: 0.01, desc: 'instead of A: the diameter of a round rod, mm (A = πd²/4; gives a diameter slider)' },
            L: { type: 'number', min: 1e-6, desc: 'length (tension) or height (shear), m' },
            p: { type: 'number', min: 0, desc: 'hydraulic: pressure, MPa' },
            V: { type: 'number', min: 1e-12, desc: 'hydraulic: volume, m³ (optional)' },
            material: { type: 'string', enum: Object.keys(MODULI), desc: 'takes Y, G or B from Tables 8.1–8.3' },
            modulus: { type: 'number', min: 1e-6, desc: 'the modulus that applies (Y, G or B), GPa; wins over material' },
            poisson: { type: 'number', min: 0, max: 0.5, desc: 'tension: Poisson\'s ratio — the waist narrows and the readout gives the lateral strain' },
            atoms: { type: 'boolean', desc: 'an inset: the atoms inside, their bonds stretched (or sheared, squeezed) and pulling back' },
            choose: CHOOSE(['kind', 'material'], 'the kind of stress or the material'),
            t: T_PARAM, release: RELEASE,
            values: VALUES
        },
        parts: 'body, original, force, strain-mark, angle, atoms, restoring',
        example: { kind: 'tension', F: 1e5, A: 3.1416e-4, L: 1, material: 'steel' },
        animate: { param: 't', end: p => loadEnd(p.release !== false), label: 't' },
        controls(p) {
            const sym = KIND_MOD[p.kind], c = [p.kind === 'hydraulic' ? upTo('p', 'p', p.p, 'MPa') : upTo('F', 'F', p.F, 'N')];
            if (p.kind !== 'hydraulic' && p.A == null && typeof p.d_mm === 'number') c.push(upTo('d_mm', 'diameter d', p.d_mm, 'mm', false));
            if ((p.kind === 'tension' || p.kind === 'compression') && typeof p.L === 'number' && (p.d_mm != null || p.atoms || p.choose)) c.push(upTo('L', 'length L', p.L, 'm', false));
            if (typeof p.modulus === 'number') c.push(upTo('modulus', sym, p.modulus, 'GPa', false));
            if (typeof p.poisson === 'number') c.push({ param: 'poisson', label: 'Poisson\'s ratio', min: 0, max: 0.5, step: 0.01 });
            return c;
        },
        tappable: p => chose(p, 'kind') || chose(p, 'material'),
        act(p, action) {
            const [what, v] = String(action || '').split(':');
            if (what === 'mat' && MODULI[v]) { const q = Object.assign({}, p, { material: v }); delete q.modulus; return q; }
            if (what !== 'kind' || !KIND_MOD[v]) return null;
            const q = Object.assign({}, p, { kind: v });
            if (v !== 'tension') delete q.poisson;
            delete q.modulus;   // a given modulus is the old kind's (Y, G or B); the new kind takes it from the material
            if (modulusOf(q, KIND_MOD[v]) == null) q.material = 'steel';
            if (v === 'hydraulic' && q.p == null) q.p = 100;
            if (v !== 'hydraulic' && (q.F == null || bodyArea(q) == null || q.L == null)) Object.assign(q, { F: 1e5, A: 3.1416e-4, L: 1 });
            return q;
        },
        validate(p) {
            const e = checkParams(this.params, p);
            if (p.kind === 'hydraulic' ? p.p == null : (p.F == null || bodyArea(p) == null || p.L == null)) e.push(p.kind === 'hydraulic' ? 'hydraulic needs p' : `${p.kind} needs F, A (or d_mm) and L`);
            if (modulusOf(p, KIND_MOD[p.kind]) == null) e.push(`give modulus or a material with ${KIND_MOD[p.kind]} in the book's tables`);
            if (p.poisson != null && p.kind !== 'tension') e.push('poisson is for tension only');
            return e;
        },
        compute(p) {
            const M = modulusOf(p, KIND_MOD[p.kind]) * 1e9, k = loadAt(p.t, p.release !== false);
            if (p.kind === 'hydraulic') {
                const vs = -(k * p.p * 1e6) / M;
                return { load_fraction: k, stress: k * p.p * 1e6, strain: vs, volume_strain: vs, dV: p.V != null ? vs * p.V : null };
            }
            const A = bodyArea(p), stress = k * p.F / A, strain = stress / M;
            if (p.kind === 'shear' || p.kind === 'book') return { load_fraction: k, A, stress, strain, theta: strain, dx: strain * p.L };
            const sgn = p.kind === 'compression' ? -1 : 1;
            return { load_fraction: k, A, stress, strain: sgn * strain, dL: sgn * strain * p.L, lateral: p.poisson != null ? -sgn * p.poisson * strain : null };
        },
        readout(p) {
            const c = this.compute(p), M = modulusOf(p, KIND_MOD[p.kind]), rel = p.release !== false;
            const now = p.t == null ? [] : [['load now', unloading(p.t, rel) ? `${pct(c.load_fraction)} — coming off` : pct(c.load_fraction), unloading(p.t, rel) ? 'note' : null]];
            const after = unloading(p.t, rel) && c.load_fraction < 0.02 ? [['load removed', 'back to its original shape and size: elastic', 'good']] : [];
            if (p.kind === 'hydraulic') {
                const rows = [['hydraulic stress = p', sig(c.stress, 'N m⁻²')], ['ΔV/V = −p/B', sig(c.volume_strain)], ['as a percentage', sig(c.volume_strain * 100, '%')]];
                if (c.dV != null) rows.push(['ΔV', sig(c.dV, 'm³')]);
                return now.concat(rows, after, [['B (bulk modulus)', `${gnum(M)} GPa${p.material && typeof p.modulus !== 'number' ? ` (${nice(p.material)})` : ''}`, 'note']]);
            }
            if (p.kind === 'shear' || p.kind === 'book') {
                return now.concat([['shearing stress = F/A', sig(c.stress, 'N m⁻²')], ['shearing strain θ = stress/G', sig(c.theta, 'rad')], ['Δx = Lθ (the top moves)', sig(c.dx, 'm')]], after,
                    [['G (shear modulus)', `${gnum(M)} GPa${p.material && typeof p.modulus !== 'number' ? ` (${nice(p.material)})` : ''}`, 'note']]);
            }
            const rows = [[p.kind === 'tension' ? 'tensile stress σ = F/A' : 'compressive stress σ = F/A', sig(c.stress, 'N m⁻²')], ['strain ΔL/L = σ/Y', sig(c.strain)], ['ΔL', sig(c.dL, 'm')]];
            if (p.A == null && p.d_mm != null) rows.unshift(['A = πd²/4', sig(c.A, 'm²')]);
            if (c.lateral != null) rows.push(['lateral strain Δd/d (Poisson)', sig(c.lateral)]);
            return now.concat(rows, after, [['Y (Young\'s modulus)', `${gnum(M)} GPa${p.material && typeof p.modulus !== 'number' ? ` (${nice(p.material)})` : ''}`, 'note']]);
        },
        render(p, id, label) {
            const c = this.compute(p), M = modulusOf(p, KIND_MOD[p.kind]), msym = KIND_MOD[p.kind], k = c.load_fraction;
            const inset = !!p.atoms, rows = (chose(p, 'kind') ? 1 : 0) + (chose(p, 'material') ? 1 : 0), W = 560 + (inset ? 170 : 0), H = 350 + rows * 50;
            let body = '';
            // the given data in a corner; with values: false the figure keeps only its own symbols
            const quiet = p.values === false, modText = quiet ? '' : tx(18, 34, `${p.material && typeof p.modulus !== 'number' ? nice(p.material) + ': ' : ''}${msym} = ${gnum(M)} GPa`, { size: 19, color: 'pencil' });
            const fl = (L0, L1) => L0 + (L1 - L0) * k;   // an arrow's length grows with the load
            if (p.kind === 'tension' || p.kind === 'compression') {
                const top = 80, h = 140, rx = 32, d = magnify(c.dL, 8, 44) * (p.kind === 'tension' ? 1 : -1);   // ΔL itself: a longer rod stretches more
                const thin = c.lateral != null ? rx * (1 - magnify(c.lateral, 0.03, 0.2)) : rx, x1 = 170, x2 = 370;
                body += part(id, 'original', `${cylinder(x1, top, h, rx)}${dim(id, x1 - rx - 22, top, x1 - rx - 22, top + h)}${tx(x1 - rx - 30, top + h / 2 + 7, 'L', { anchor: 'end', size: 21 })}`);
                body += part(id, 'body', `<g${R(id)}>${cylinder(x2, top, h + d, thin)}</g>`);
                body += part(id, 'strain-mark', `${ln(x2 - rx - 8, top + h, x2 + rx + 8, top + h, 'pencil', 1.4, true)}${dim(id, x2 + rx + 24, top, x2 + rx + 24, top + h + d, 'v')}`
                    + tx(x2 + rx + 32, top + (h + d) / 2 + 7, p.kind === 'tension' ? 'L + ΔL' : 'L − ΔL', { size: 21, color: 'v' })
                    + (c.lateral != null ? tx(x2 - thin - 10, top + (h + d) / 2 + 6, 'thinner (Δd)', { anchor: 'end', size: 17, color: 'amber' }) : ''));
                const out = p.kind === 'tension', yb = top + h + d + 9, len = fl(0, 46);
                const fa = k <= 0 ? '' : out ? arr(id, x2, top - 12, x2, top - 12 - len, 'a', 3) + arr(id, x2, yb + 4, x2, yb + 4 + len, 'a', 3)
                    : arr(id, x2, top - 13 - len, x2, top - 13, 'a', 3) + arr(id, x2, yb + 5 + len, x2, yb + 5, 'a', 3);
                if (k > 0) body += part(id, 'force', fa + tx(x2 + 14, top - 34, giv(p, 'F', p.F, 'N'), { color: 'a', size: 20 }) + tx(x2 + 14, yb + 38, 'F', { color: 'a', size: 20 }));
                body += tx(x1, top + h + 40, 'before', { anchor: 'middle', size: 18, color: 'pencil' }) + modText
                    + (quiet ? '' : tx(18, 58, p.A == null && p.d_mm != null ? giv(p, 'd', p.d_mm, 'mm') : giv(p, 'A', p.A, 'm²'), { size: 19, color: 'pencil' }));
            } else if (p.kind === 'shear') {
                const top = 104, h = 150, rx = 62, cx = 250, s = magnify(c.theta, 12, 60), b = top + h;
                body += part(id, 'original', cylinder(cx, top, h, rx, { dash: true }));
                body += part(id, 'body', `<g${R(id)}>${cylinder(cx, top, h, rx, { shift: s })}</g>`);
                if (k > 0) body += part(id, 'force', `${arr(id, cx + s + 70 - fl(0, 110), top - 26, cx + s + 70, top - 26, 'a', 3)}${tx(cx + s + 78, top - 20, giv(p, 'F', p.F, 'N'), { color: 'a', size: 20 })}`
                    + `${arr(id, cx - 70 + fl(0, 110), b + 30, cx - 70, b + 30, 'a', 3)}${tx(cx - 78, b + 36, 'F', { color: 'a', size: 20, anchor: 'end' })}`);
                const th = Math.atan(s / h) * 180 / Math.PI;
                body += part(id, 'angle', `${ln(cx - rx, b, cx - rx, top, 'pencil', 1.3, true)}${arc(cx - rx, b, 54, 90 - th, 90, 'amber', 2)}${tx(cx - rx + 4, b - 62, 'θ', { size: 21, color: 'amber' })}`);
                body += part(id, 'strain-mark', `${dim(id, cx - rx, top - 50, cx - rx + s, top - 50, 'v')}${tx(cx - rx + s + 8, top - 44, 'Δx', { color: 'v', size: 20 })}`);
                body += modText + (quiet ? '' : tx(18, 320, giv(p, 'L', p.L, 'm'), { size: 19, color: 'pencil' }));
            } else if (p.kind === 'book') {
                const x0 = 150, y0 = 110, w = 240, h = 130, s = magnify(c.theta, 12, 60), gy = y0 + h;
                body += ground(60, 500, gy + 8);
                body += part(id, 'original', quad([[x0, gy], [x0 + w, gy], [x0 + w, y0], [x0, y0]], 'none', 'pencil', 1.4, true));
                let pages = '';
                for (let j = 1; j < 9; j++) { const y = gy - j * h / 9, sh = s * j / 9; pages += ln(x0 + sh, y, x0 + w + sh, y, 'pencil', 1); }
                body += part(id, 'body', `<g${R(id)}>${quad([[x0, gy + 8], [x0 + w, gy + 8], [x0 + w, gy], [x0, gy]], 'var(--fig-a)', 'ink', 1.4)}${quad([[x0, gy], [x0 + w, gy], [x0 + w + s, y0], [x0 + s, y0]], 'var(--paper, #FCFAF4)')}${pages}${quad([[x0 + s, y0], [x0 + w + s, y0], [x0 + w + s, y0 - 9], [x0 + s, y0 - 9]], 'var(--fig-a)', 'ink', 1.4)}</g>`);
                if (k > 0) body += part(id, 'force', `${arr(id, x0 + s + w / 2 + 70 - fl(0, 120), y0 - 32, x0 + s + w / 2 + 70, y0 - 32, 'a', 3)}${tx(x0 + s + w / 2 + 78, y0 - 26, giv(p, 'F', p.F, 'N'), { color: 'a', size: 20 })}`
                    + `${arr(id, x0 + w / 2 - 70 + fl(0, 120), gy + 30, x0 + w / 2 - 70, gy + 30, 'a', 3)}${tx(x0 + w / 2 - 78, gy + 36, 'F (from the table)', { color: 'a', size: 18, anchor: 'end' })}`);
                const th = Math.atan(s / h) * 180 / Math.PI;
                body += part(id, 'angle', `${arc(x0, gy, 46, 90 - th, 90, 'amber', 2)}${tx(x0 + 6, gy - 52, 'θ', { size: 21, color: 'amber' })}`);
                body += part(id, 'strain-mark', `${dim(id, x0 + w, y0 - 50, x0 + w + s, y0 - 50, 'v')}${tx(x0 + w + s + 8, y0 - 44, 'Δx', { color: 'v', size: 20 })}`);
                body += modText;
            } else {
                const cx = 270, cy = 168, R0 = 92, r = phi => R0 * (1 + 0.16 * Math.cos(2 * phi + 0.6) + 0.07 * Math.sin(3 * phi));
                const sq = magnify(c.volume_strain, 0.05, 0.2), P = (phi, f) => [cx + f * r(phi) * Math.cos(phi), cy + f * r(phi) * Math.sin(phi)];
                const loop = f => 'M' + Array.from({ length: 73 }, (_, i) => P(i * Math.PI / 36, f)).map(q => `${num(q[0], 1)},${num(q[1], 1)}`).join(' L') + ' Z';
                body += part(id, 'original', `<path d="${loop(1)}" style="fill:none;stroke:var(--pencil)" stroke-width="1.6" stroke-dasharray="6 5"/>`);
                body += part(id, 'body', `<path d="${loop(1 - sq)}" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="2"${R(id)}/>`);
                let ars = '';
                for (let i = 0; i < 14 && k > 0; i++) {
                    const phi = i * 2 * Math.PI / 14 + 0.1, a = P(phi - 0.01, 1), b = P(phi + 0.01, 1), q = P(phi, 1);
                    let nx = b[1] - a[1], ny = -(b[0] - a[0]);
                    const L0 = Math.hypot(nx, ny); nx /= L0; ny /= L0;
                    if (nx * (q[0] - cx) + ny * (q[1] - cy) < 0) { nx = -nx; ny = -ny; }
                    ars += arr(id, q[0] + nx * (6 + fl(0, 46)), q[1] + ny * (6 + fl(0, 46)), q[0] + nx * 6, q[1] + ny * 6, 'a', 2.4);
                }
                if (k > 0) body += part(id, 'force', ars);
                body += part(id, 'strain-mark', tx(cx, cy + 7, 'ΔV < 0', { anchor: 'middle', size: 21 }));
                body += modText + (quiet ? '' : tx(18, 58, giv(p, 'p', p.p, 'MPa'), { size: 19, color: 'a' }));
            }
            body += tx(560 - 12, 340, 'deformation magnified', { anchor: 'end', size: 15, color: 'pencil' });
            if (inset) {
                // the atoms inside, 3 × 3, deformed like the body (magnified more) with their bonds; the restoring pulls in green
                const x0 = 590, y0 = 90, a = 44, e = (p.kind === 'hydraulic' ? -1 : 1) * magnify(c.strain, 0.04, 0.34), sh = p.kind === 'shear' || p.kind === 'book';
                const at = (i, j) => {
                    if (sh) return [x0 + i * a + (2 - j) * a * e * 0.6, y0 + j * a];
                    if (p.kind === 'hydraulic') return [x0 + a + (i - 1) * a * (1 + e), y0 + a + (j - 1) * a * (1 + e)];
                    const along = p.kind === 'compression' ? -Math.abs(e) : Math.abs(e);
                    return [x0 + a + (i - 1) * a * (1 - 0.3 * along), y0 + j * a * (1 + along)];
                };
                let s = `<rect x="${x0 - 34}" y="${y0 - 52}" width="${2 * a + 68}" height="${2 * a + 130}" rx="10" style="fill:var(--paper, #FCFAF4);stroke:var(--pencil)" stroke-width="1.3" stroke-dasharray="4 4"/>`
                    + tx(x0 + a, y0 - 30, 'inside: atoms', { anchor: 'middle', size: 17, color: 'pencil' });
                let bonds = '', dots = '', pull = '';
                for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) {
                    const q = at(i, j);
                    if (i < 2) { const r = at(i + 1, j); bonds += ln(q[0], q[1], r[0], r[1], Math.abs(e) > 0.02 ? 'amber' : 'pencil', 2.2); }
                    if (j < 2) { const r = at(i, j + 1); bonds += ln(q[0], q[1], r[0], r[1], Math.abs(e) > 0.02 ? 'amber' : 'pencil', 2.2); }
                    dots += ball(q[0], q[1], 8, 'var(--fig-box, #9CCBEA)');
                }
                if (Math.abs(e) > 0.02) {
                    const ends = sh ? [[at(0, 0), [-1, 0]], [at(2, 2), [1, 0]]] : p.kind === 'hydraulic' ? [[at(1, 0), [0, 1]], [at(1, 2), [0, -1]], [at(0, 1), [1, 0]], [at(2, 1), [-1, 0]]]
                        : p.kind === 'compression' ? [[at(1, 0), [0, -1]], [at(1, 2), [0, 1]]] : [[at(1, 0), [0, 1]], [at(1, 2), [0, -1]]];
                    ends.forEach(([q, u]) => { pull += arr(id, q[0] + u[0] * 10, q[1] + u[1] * 10, q[0] + u[0] * 30, q[1] + u[1] * 30, 'green', 2.2); });
                }
                s += part(id, 'atoms', bonds + dots) + part(id, 'restoring', pull);
                s += tx(x0 + a, y0 + 2 * a + 50, 'bonds pull back:', { anchor: 'middle', size: 15, color: 'green' }) + tx(x0 + a, y0 + 2 * a + 68, 'the restoring force', { anchor: 'middle', size: 15, color: 'green' });
                body += s;
            }
            let cy = 362;
            if (chose(p, 'kind')) { body += chips(18, cy, KIND_CHIPS.map(([kd, t]) => ({ act: `kind:${kd}`, text: t, on: p.kind === kd || (kd === 'shear' && p.kind === 'book') }))); cy += 50; }
            if (chose(p, 'material')) body += chips(18, cy, MAT_CHIPS[msym].map(m => ({ act: `mat:${m}`, text: m, on: p.material === m && typeof p.modulus !== 'number' })));
            const keyList = [['body', p.kind === 'hydraulic' ? 'the body, squeezed' : 'the body, deformed'], ['original', 'its shape before'], ['force', p.kind === 'hydraulic' ? 'pressure of the fluid, normal to the surface everywhere' : 'the deforming forces'],
                ['strain-mark', p.kind === 'hydraulic' ? 'change in volume ΔV' : p.kind === 'shear' || p.kind === 'book' ? 'displacement Δx' : 'change in length ΔL'], ['angle', 'shearing strain θ']]
                .filter(q => q[0] !== 'angle' || p.kind === 'shear' || p.kind === 'book').concat(inset ? [['atoms', 'atoms and the bonds between them'], ['restoring', 'restoring forces of the bonds']] : []);
            return figure(id, W, H, body, label, key(keyList));
        }
    });

    /* ======================================================================
       Figs 8.2, 8.3, 8.9, 8.10  stress–strain curves: a point slides along the curve; past the yield point
       the metal unloads along a line parallel to OA and keeps a permanent set. Played: a tensile test, the
       point climbs the curve to `at` (to fracture without it) and, with unload, the load comes off again;
       specimen draws the test wire beside the graph — it lengthens, necks after D and breaks at E.
       ====================================================================== */
    // Fig 8.2 read off the book: strain and stress as fractions of E's strain and D's stress (the book draws it not to scale)
    const METAL = [[0, 0], [0.095, 0.676], [0.152, 0.74], [0.228, 0.772], [0.42, 0.875], [0.62, 0.96], [0.821, 1], [0.93, 0.975], [1, 0.896]];
    const METAL_PTS = { A: 1, B: 2, C: 3, D: 6, E: 8 };
    // Fig 8.3: stress (10⁶ N m⁻²) = 0.0082 (e^(4.86 ε) − 1), fitted to the book's curve (0.085 at 0.5, about 1.05 at 1.0)
    const TISSUE = Array.from({ length: 52 }, (_, i) => [i * 0.02, 0.0082 * (Math.exp(4.86 * i * 0.02) - 1)]);
    const SS_UP = 3.6, SS_DOWN = 1.6;
    // a smooth curve (Catmull–Rom) through pts from index s on; pts[0..s] stay straight segments
    function smoothFrom(pts, s = 0, n = 14) {
        const out = pts.slice(0, s + 1);
        for (let i = s; i < pts.length - 1; i++) {
            const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
            for (let k = 1; k <= n; k++) {
                const t = k / n, t2 = t * t, t3 = t2 * t;
                out.push([0, 1].map(j => 0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t3)));
            }
        }
        return out;
    }
    function yAt(curve, x) {
        if (x <= curve[0][0]) return curve[0][1];
        for (let i = 1; i < curve.length; i++) if (curve[i][0] >= x) { const [a, b] = [curve[i - 1], curve[i]]; return a[1] + (b[1] - a[1]) * (x - a[0]) / ((b[0] - a[0]) || 1); }
        return curve[curve.length - 1][1];
    }
    function ssModel(p) {
        if (p.curve === 'metal') return { pts: METAL, straight: 1, x1: 1.12, y1: 1.34, limit: METAL[2][0], end: 1 };
        if (p.curve === 'tissue') return { pts: TISSUE, straight: TISSUE.length - 1, x1: 1.15, y1: 1.3, limit: 1.02, end: 1.02, xs: 1, ys: 1e6 };
        const pts = p.points || [], s = Math.min(p.straight == null ? 1 : p.straight, pts.length - 1);
        return { pts, straight: s, x1: (p.x || {}).max, y1: (p.y || {}).max, limit: (pts[s] || [0])[0], end: (pts[pts.length - 1] || [0])[0], xs: (p.x || {}).scale, ys: (p.y || {}).scale };
    }
    // where the point is: the target strain, and when played how far up the curve (or down the unloading line) it is
    function ssState(p, m, curve) {
        const slope = m.pts[1][1] / (m.pts[1][0] || 1);
        const target = p.at == null ? (p.t != null ? m.end : null) : Math.min(p.at, m.end);
        if (target == null) return null;
        const yT = yAt(curve, target), elastic = target <= m.limit + 1e-12, set = elastic ? 0 : Math.max(0, target - yT / slope);
        const st = { target, yT, elastic, set, x: target, y: yT, phase: 'still', reached: target };
        if (p.t == null) return st;
        if (p.t <= SS_UP) { const x = target * ease(p.t / SS_UP); return Object.assign(st, { x, y: yAt(curve, x), phase: 'loading', reached: x }); }
        if (!p.unload || target >= m.end - 1e-9 && p.curve === 'metal') return Object.assign(st, { phase: target >= m.end - 1e-9 && p.curve === 'metal' ? 'broken' : 'held' });
        const u = ease((p.t - SS_UP) / SS_DOWN);
        if (elastic) { const x = target * (1 - u); return Object.assign(st, { x, y: yAt(curve, x), phase: u >= 1 ? 'unloaded' : 'unloading' }); }
        return Object.assign(st, { x: target - u * (target - set), y: yT * (1 - u), phase: u >= 1 ? 'unloaded' : 'unloading' });
    }
    reg('stress_strain', {
        title: 'Stress–strain curve: Hooke\'s law, yield point, permanent set and fracture',
        use_when: 'The stress–strain curve of a metal (Fig 8.2: proportional limit A, yield point B, permanent set, ultimate strength D, fracture E), of elastic tissue (Fig 8.3: no linear part), a book\'s data curve to read Young\'s modulus and yield strength from (Fig 8.9), two materials compared (Fig 8.10, or one graph with also); elastic energy per volume u = ½σε as the area under the line. Played: a tensile test with the test wire drawn beside it (specimen).',
        params: {
            curve: { type: 'string', required: true, enum: ['metal', 'tissue', 'points'], desc: 'metal: Fig 8.2; tissue: Fig 8.3 (aorta); points: your own curve' },
            points: { type: 'array', desc: 'points: [[strain, stress], …] in axis units, from [0, 0]' },
            straight: { type: 'number', min: 0, desc: 'points: segments drawn straight from the origin (the Hooke\'s-law part; default 1), the rest is smooth' },
            x: { type: 'object', desc: 'points: strain axis {label, max, ticks (step), scale: SI per unit (default 1)}' },
            y: { type: 'object', desc: 'points: stress axis {label, max, ticks (step), scale: N m⁻² per unit, e.g. 1e6}' },
            grid: { type: 'boolean', desc: 'graph-paper grid at the ticks (Fig 8.9)' },
            name: { type: 'string', desc: 'a letter written by the curve (Fig 8.10: "A")' },
            also: { type: 'object', desc: 'points: a second material on the same axes {points, name, straight} (Fig 8.10 as one graph)' },
            at: { type: 'number', min: 0, desc: 'strain of the moving point (axis units; metal: fraction of the strain at fracture)' },
            unload: { type: 'boolean', desc: 'from the point, unload: back along a line parallel to the straight part, leaving a permanent set' },
            energy: { type: 'boolean', desc: 'shade the area under the straight part up to the point: energy per unit volume ½σε' },
            labels: { type: 'boolean', desc: 'metal: the book\'s names (proportional limit, yield point, fracture point); default true' },
            regions: { type: 'boolean', desc: 'metal: shade the elastic region (O to B) and the plastic region (B to E)' },
            specimen: { type: 'boolean', desc: 'draw the test wire beside the graph: it lengthens with the strain, necks after D, breaks at E, keeps its permanent set' },
            t: { type: 'number', min: 0, desc: 'time when played, s: the tensile test runs up the curve to at (and back down with unload)' }
        },
        parts: 'axes, curve, point, unloading, permanent-set, energy, proportional-limit, yield-point, ultimate, fracture, elastic-region, plastic-region, specimen, also',
        example: { curve: 'metal', at: 0.45, unload: true },
        animate: { param: 't', end: p => SS_UP + (p.unload ? SS_DOWN + 0.4 : 0.4), label: 't' },
        controls(p) {
            const m = ssModel(p), end = m.end || 1, step = +(10 ** Math.floor(Math.log10(end / 50))).toPrecision(1);   // a power of ten: the book's points sit on it
            return p.at == null ? [] : [{ param: 'at', label: 'strain', min: 0, max: +(Math.ceil(end / step) * step).toPrecision(6), step }];
        },
        tappable: p => p.curve === 'metal',
        act(p, action) {
            const m = /^go:([A-E])$/.exec(action || '');
            return m && p.curve === 'metal' ? Object.assign({}, p, { at: METAL[METAL_PTS[m[1]]][0] }) : null;
        },
        validate(p) {
            const e = checkParams(this.params, p);
            const bad = pts => !Array.isArray(pts) || pts.length < 2 || pts.some(q => !Array.isArray(q) || q.length !== 2 || q.some(v => typeof v !== 'number'));
            if (p.curve === 'points') {
                if (bad(p.points)) e.push('points needs at least two [strain, stress] pairs');
                else if (p.points.some((q, i) => i && q[0] <= p.points[i - 1][0])) e.push('points must go to larger strain');
                ['x', 'y'].forEach(k => { if (!p[k] || !(p[k].max > 0)) e.push(`points needs ${k}.max`); });
            }
            if (p.also != null && (p.curve !== 'points' || bad(p.also.points))) e.push('also needs curve: points and its own points');
            return e;
        },
        compute(p) {
            const m = ssModel(p), curve = smoothFrom(m.pts, m.straight), s = ssState(p, m, curve);
            const r = { region: null };
            if (s == null) return r;
            const slope = m.pts[1][1] / (m.pts[1][0] || 1);
            Object.assign(r, { strain: s.x, stress: s.y, elastic: s.elastic, permanent_set: s.elastic ? 0 : s.set, phase: s.phase, target: s.target });
            if (m.xs != null && m.ys != null) {
                Object.assign(r, { strain_SI: s.x * m.xs, stress_SI: s.y * m.ys });
                if (p.curve === 'points') r.Y = slope * m.ys / m.xs;
                if (p.curve === 'tissue') r.slope_SI = 0.0082 * 4.86 * Math.exp(4.86 * s.x) * m.ys;
                if (s.x <= m.pts[m.straight][0] + 1e-12 && p.curve === 'points' && s.phase !== 'unloading') r.energy_density = 0.5 * r.stress_SI * r.strain_SI;
            }
            const reach = s.reached;
            if (p.curve === 'metal') r.region = reach <= METAL[1][0] ? 'OA' : reach <= METAL[2][0] ? 'AB' : reach < METAL[6][0] ? 'BD' : reach < 1 ? 'DE' : 'E';
            return r;
        },
        readout(p) {
            const c = this.compute(p);
            if (c.strain == null) return [];
            const play = p.t == null ? [] : [['the test', { loading: 'loading: the force goes up step by step', held: 'held at the point', broken: 'the wire has broken', unloading: 'the load is coming off', unloaded: 'load removed' }[c.phase] || '—']];
            if (p.curve === 'metal') {
                const say = { OA: ['O to A: stress ∝ strain (Hooke\'s law)', 'unloading returns to O'], AB: ['A to B: elastic, but no longer proportional', 'unloading still returns to O'],
                    BD: ['past the yield point B: plastic deformation', 'unloading leaves a permanent set'], DE: ['past D (ultimate tensile strength σᵤ): the wire thins and fractures soon', 'a permanent set remains'],
                    E: ['fracture at E', '—'] }[c.region];
                const good = c.region === 'OA' || c.region === 'AB';
                const done = c.phase === 'unloaded' ? [['after unloading', c.permanent_set > 0 ? 'longer than before: permanent set' : 'back to its original length', c.permanent_set > 0 ? 'bad' : 'good']] : [];
                return play.concat([['where the point is', say[0], good ? 'good' : 'bad'], ['when the load is removed', say[1]]], done, [['scale', 'not to scale: A is under 1 % strain, E near 30 %', 'note']]);
            }
            const rows = c.strain_SI == null ? [] : [['strain', sig(c.strain_SI)], ['stress', sig(c.stress_SI, 'N m⁻²')]];
            if (c.Y != null) rows.push(['slope of the straight part: Y', sig(c.Y, 'N m⁻²')]);
            if (c.slope_SI != null) rows.push(['slope here (stiffening)', sig(c.slope_SI, 'N m⁻²'), 'note'], ['linear part', 'none: tissue does not obey Hooke\'s law', 'note']);
            if (c.energy_density != null && p.energy) rows.push(['u = ½σε (energy per volume)', sig(c.energy_density, 'J m⁻³')]);
            if (p.curve === 'points') rows.push(['state', c.elastic ? 'on the straight part: elastic' : 'beyond the straight part', c.elastic ? 'good' : 'bad']);
            return play.concat(rows);
        },
        render(p, id, label) {
            const m = ssModel(p), spec = !!p.specimen, W = spec ? 720 : 560, H = 340, pts = p.curve === 'points';
            const tick = (ax, step) => step ? Array.from({ length: Math.floor(ax.max / step + 1e-9) }, (_, i) => { const v = +((i + 1) * step).toPrecision(6); return { at: v, label: String(v) }; }) : [];
            const o = { id, L: 96, R: 512, T: 44, B: 286, x0: 0, x1: m.x1, y0: 0, y1: m.y1, xLabel: ' ', yLabel: ' ' };
            if (p.curve === 'metal') { o.xTicks = [{ at: 0.065, label: '<1%' }, { at: 0.89, label: '30%' }]; o.yTicks = [{ at: METAL[2][1], label: 'σ_y' }, { at: 1, label: 'σ_u' }]; }
            if (p.curve === 'tissue') { o.xTicks = [{ at: 0.5, label: '0.5' }, { at: 1, label: '1.0' }]; o.yTicks = [{ at: 0.5, label: '0.5' }, { at: 1, label: '1.0' }]; }
            if (pts) { o.xTicks = tick(p.x, p.x.ticks); o.yTicks = tick(p.y, p.y.ticks); if (p.x.ticks == null) o.xTicks = []; if (p.y.ticks == null) o.yTicks = []; }
            const f = frame(o), X = f.X, Y = f.Y;
            let body = '';
            if (p.grid && pts) {
                let g = '';
                o.xTicks.forEach(t => { g += ln(X(t.at), o.T, X(t.at), o.B, 'pencil', 0.8); });
                o.yTicks.forEach(t => { g += ln(o.L, Y(t.at), o.R, Y(t.at), 'pencil', 0.8); });
                body += `<g opacity="0.6">${g}${ln(o.L, o.T, o.R, o.T, 'pencil', 0.8)}${ln(o.R, o.T, o.R, o.B, 'pencil', 0.8)}</g>`;
            }
            if (p.regions && p.curve === 'metal') {
                const xb = X(METAL[2][0]);
                body += part(id, 'elastic-region', `<rect x="${o.L}" y="${o.T}" width="${num(xb - o.L, 1)}" height="${o.B - o.T}" style="fill:var(--fig-pos)" opacity="0.55"/>${tx((o.L + xb) / 2 + 3, o.B - 8, 'elastic', { anchor: 'middle', size: 15, color: 'green' })}`);
                body += part(id, 'plastic-region', `<rect x="${num(xb, 1)}" y="${o.T}" width="${num(X(1) - xb, 1)}" height="${o.B - o.T}" style="fill:var(--fig-neg)" opacity="0.4"/>${tx(X(0.72), Y(0.32), 'plastic region', { anchor: 'middle', size: 17, color: 'a' })}`);
            }
            const xl = p.curve === 'metal' || p.curve === 'tissue' ? 'Strain' : (p.x.label || 'Strain'), yl = p.curve === 'metal' ? 'Stress' : p.curve === 'tissue' ? 'Stress (10⁶ N m⁻²)' : (p.y.label || 'Stress');
            body += part(id, 'axes', f.body + tx((o.L + o.R) / 2, H - 8, xl, { anchor: 'middle', size: 20 }) + tx(26, (o.T + o.B) / 2, yl, { anchor: 'middle', size: 20, rotate: -90 }));
            const curve = smoothFrom(m.pts, m.straight), c = this.compute(p), s = ssState(p, m, curve);
            if (p.energy && c.strain != null && c.elastic && c.phase !== 'unloading') body += part(id, 'energy', shade([[X(0), Y(0)], [X(c.strain), Y(c.stress)], [X(c.strain), Y(0)]], 'var(--fig-pos)'));
            if (p.also && pts) {
                const a2 = smoothFrom(p.also.points, Math.min(p.also.straight == null ? 1 : p.also.straight, p.also.points.length - 1));
                const q = a2[Math.floor(a2.length * 0.55)];
                body += part(id, 'also', poly(a2.map(r => [X(r[0]), Y(r[1])]), 'amber', 3) + (p.also.name ? tx(X(q[0]) + 14, Y(q[1]) - 12, p.also.name, { size: 24, weight: 700, color: 'amber' }) : ''));
            }
            // played: the curve so far is drawn bold, the rest faint
            const traced = s && p.t != null ? curve.filter(q => q[0] <= s.reached + 1e-9).concat([[s.reached, yAt(curve, s.reached)]]) : null;
            body += part(id, 'curve', traced ? `${poly(curve.map(q => [X(q[0]), Y(q[1])]), 'pencil', 1.6, true)}<g${R(id)}>${poly(traced.map(q => [X(q[0]), Y(q[1])]), 'v', 3)}</g>`
                : `<g${R(id)}>${poly(curve.map(q => [X(q[0]), Y(q[1])]), 'v', 3)}</g>`);
            if (p.name) { const q = curve[Math.floor(curve.length * 0.55)]; body += tx(X(q[0]) - 18, Y(q[1]) + 40, p.name, { size: 24, weight: 700 }); }
            if (p.curve === 'metal') {
                const P = i => [X(METAL[i][0]), Y(METAL[i][1])], live = true;
                const dot = (q, L) => live ? `<g data-act="go:${L}" tabindex="0" role="button" aria-label="go to ${L}" style="cursor:pointer"><circle cx="${num(q[0], 1)}" cy="${num(q[1], 1)}" r="13" style="fill:transparent"/>${ball(q[0], q[1], 4.5, 'var(--ink)')}</g>` : ball(q[0], q[1], 4.5, 'var(--ink)');
                body += `<g opacity="0.8">${ln(o.L, Y(1), P(6)[0], Y(1), 'pencil', 1.2, '3 4')}${ln(o.L, Y(METAL[2][1]), P(2)[0], Y(METAL[2][1]), 'pencil', 1.2, '3 4')}</g>`;
                const show = p.labels !== false, lx = X(0.24);
                // the names sit above the curve, clear of the σ_u line, with leaders down to A and B
                body += part(id, 'proportional-limit', dot(P(1), 'A') + tx(P(1)[0] + 8, P(1)[1] + 22, 'A', { size: 19 }) + (show ? ln(P(1)[0], P(1)[1] - 6, lx - 4, Y(1.235), 'pencil', 1) + tx(lx, Y(1.235) + 6, 'proportional limit', { size: 17 }) : ''));
                body += part(id, 'yield-point', dot(P(2), 'B') + tx(P(2)[0] - 2, P(2)[1] + 24, 'B', { size: 19 }) + (show ? ln(P(2)[0] + 2, P(2)[1] - 6, lx - 4, Y(1.11), 'pencil', 1) + tx(lx, Y(1.11) + 6, 'yield point (elastic limit)', { size: 17 }) : ''));
                body += dot(P(3), 'C') + tx(P(3)[0] + 4, P(3)[1] + 24, 'C', { size: 19 });
                body += part(id, 'ultimate', dot(P(6), 'D') + tx(P(6)[0] + 2, P(6)[1] - 10, 'D', { size: 19 }));
                body += part(id, 'fracture', dot(P(8), 'E') + tx(P(8)[0] + 8, P(8)[1] - 4, 'E', { size: 19 }) + (show ? tx(P(8)[0], P(8)[1] + 30, 'fracture point', { size: 17, anchor: 'middle' }) : ''));
            }
            if (s != null) {
                const q = [X(s.x), Y(s.y)], down = p.unload && !s.elastic && s.x > 0 && (p.t == null || s.phase === 'unloading' || s.phase === 'unloaded');
                if (down) {
                    const back = X(s.set), tq = [X(s.target), Y(s.yT)];
                    body += part(id, 'unloading', ln(tq[0], tq[1], back, Y(0), 'amber', 2.2, true) + arr(id, (tq[0] + back) / 2 + (tq[0] - back) * 0.1, (tq[1] + Y(0)) / 2 - (Y(0) - tq[1]) * 0.1, (tq[0] + back) / 2, (tq[1] + Y(0)) / 2, 'amber', 2.2));
                    if (p.t == null || s.phase === 'unloaded') body += part(id, 'permanent-set', `${ln(X(0), Y(0) - 3, back, Y(0) - 3, 'amber', 4)}${tx(back + 8, Y(0) - 12, 'permanent set', { size: 17, color: 'amber' })}`);
                }
                body += part(id, 'point', `${ln(q[0], q[1], q[0], Y(0), 'pencil', 1.1, '3 4')}${ln(q[0], q[1], X(0), q[1], 'pencil', 1.1, '3 4')}${ball(q[0], q[1], 7, 'var(--amber)')}`);
            }
            if (spec) {
                // the test wire: clamped at the top, pulled down; its length shows the strain (to the curve's own scale)
                const cx = 630, top = 58, L0 = 120, w0 = 14, x = s ? s.x : 0, e = (m.end ? x / m.end : 0) * 70, broken = s && p.curve === 'metal' && s.reached >= 1 - 1e-9 && s.phase !== 'loading';
                const neck = p.curve === 'metal' && s && s.reached > METAL[6][0] ? clamp((s.reached - METAL[6][0]) / (1 - METAL[6][0]), 0, 1) : 0;
                const yb = top + L0 + e, mid = top + (L0 + e) * 0.55, wn = w0 * (1 - 0.55 * neck);
                let w = `<rect x="${cx - 26}" y="${top - 22}" width="52" height="22" rx="3" style="fill:var(--pencil)"/>`;
                w += ln(cx - 30, top + L0 + 2, cx + 30, top + L0 + 2, 'pencil', 1.3, true) + tx(cx - 34, top + L0 + 7, 'end before', { size: 14, color: 'pencil', anchor: 'end' });
                const side = (y0, y1) => `M${cx - w0 / 2},${num(y0, 1)} L${cx - w0 / 2},${num(mid - 24, 1)} Q${cx - wn / 2},${num(mid, 1)} ${cx - w0 / 2},${num(mid + 24, 1)} L${cx - w0 / 2},${num(y1, 1)} L${cx + w0 / 2},${num(y1, 1)} L${cx + w0 / 2},${num(mid + 24, 1)} Q${cx + wn / 2},${num(mid, 1)} ${cx + w0 / 2},${num(mid - 24, 1)} L${cx + w0 / 2},${num(y0, 1)} Z`;
                if (broken) {
                    w += `<path d="M${cx - w0 / 2},${top} L${cx - w0 / 2},${num(mid - 24, 1)} Q${cx - wn / 2},${num(mid - 8, 1)} ${cx - 3},${num(mid - 6, 1)} L${cx + 2},${num(mid - 2, 1)} L${cx + 4},${num(mid - 7, 1)} Q${cx + wn / 2},${num(mid - 8, 1)} ${cx + w0 / 2},${num(mid - 24, 1)} L${cx + w0 / 2},${top} Z" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="1.8"/>`
                        + `<path d="M${cx - w0 / 2},${num(yb + 16, 1)} L${cx - w0 / 2},${num(mid + 40, 1)} Q${cx - wn / 2},${num(mid + 22, 1)} ${cx - 4},${num(mid + 20, 1)} L${cx},${num(mid + 25, 1)} L${cx + 4},${num(mid + 19, 1)} Q${cx + wn / 2},${num(mid + 22, 1)} ${cx + w0 / 2},${num(mid + 40, 1)} L${cx + w0 / 2},${num(yb + 16, 1)} Z" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="1.8"/>`
                        + tx(cx + 16, mid + 12, 'broken', { size: 17, color: 'a' });
                } else w += `<path d="${side(top, yb)}" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="1.8"/>`;
                const on = s && (s.phase === 'loading' || s.phase === 'held' || s.phase === 'still' || s.phase === 'unloading');
                w += `<rect x="${cx - 20}" y="${num(yb + (broken ? 16 : 0), 1)}" width="40" height="16" rx="3" style="fill:var(--pencil)"/>`;
                if (on && x > 0) w += arr(id, cx, yb + (broken ? 32 : 16), cx, yb + (broken ? 32 : 16) + 22 + 24 * (s.y / (m.y1 || 1)), 'a', 3);
                if (!broken && s && x > 0) w += dim(id, cx + 30, top + L0, cx + 30, yb, s.phase === 'unloaded' ? 'amber' : 'v') + tx(cx + 36, (top + L0 + yb) / 2 + 6, s.phase === 'unloaded' && s.set > 0 ? 'set' : 'ΔL', { size: 17, color: s.phase === 'unloaded' ? 'amber' : 'v' });
                if (neck > 0.05 && !broken) w += tx(cx - 14, mid + 6, 'necking', { size: 16, color: 'a', anchor: 'end' });
                body += part(id, 'specimen', w) + tx(cx, H - 40, 'test wire', { anchor: 'middle', size: 17, color: 'pencil' }) + tx(cx, H - 22, '(stretch magnified)', { anchor: 'middle', size: 14, color: 'pencil' });
            }
            const keyList = [['curve', 'stress–strain curve'], ['point', 'the state now'], ['unloading', 'unloading: parallel to the straight part'], ['permanent-set', 'permanent set'], ['energy', 'area = ½σε, energy stored per unit volume']];
            if (p.curve === 'metal') keyList.push(['proportional-limit', 'A: proportional limit'], ['yield-point', 'B: yield point (σ_y)'], ['ultimate', 'D: ultimate tensile strength (σ_u)'], ['fracture', 'E: fracture point']);
            if (p.regions && p.curve === 'metal') keyList.push(['elastic-region', 'elastic region, O to B'], ['plastic-region', 'plastic region, B to E']);
            if (spec) keyList.push(['specimen', 'the test wire']);
            if (p.also) keyList.push(['also', p.also.name ? `material ${p.also.name}` : 'second material']);
            return figure(id, W, H, body, label, key(keyList));
        }
    });

    /* ======================================================================
       Fig 8.4, Example 8.3  human pyramid: the bottom performer's thighbones are compressed
       ====================================================================== */
    const PY_STEP = 1.2;
    reg('human_pyramid', {
        title: 'Human pyramid: the load on the bottom performer\'s thighbones',
        use_when: 'Example 8.3 and Fig 8.4: the whole pyramid rests on the legs of a performer lying on his back; each thighbone (femur) carries half the extra load and is compressed by ΔL = FL/(AY), Y of bone from Table 8.1. Played, the pyramid is built up and the femur shortens.',
        params: {
            M: { type: 'number', required: true, min: 0, desc: 'total mass of everyone and everything, kg (book 280)' },
            m: { type: 'number', required: true, min: 0, desc: 'mass of the performer at the bottom, kg (book 60)' },
            L_cm: { type: 'number', required: true, min: 1, desc: 'length of each thighbone, cm (book 50)' },
            r_cm: { type: 'number', required: true, min: 0.1, desc: 'effective radius of a thighbone, cm (book 2.0)' },
            Y: { type: 'number', min: 0.01, desc: 'Young\'s modulus of bone, GPa (default 9.4, Table 8.1)' },
            g: { type: 'number', min: 0.1, desc: 'default 9.8' },
            t: { type: 'number', min: 0, desc: 'time when played, s: the performers climb on, two then one' },
            values: VALUES
        },
        parts: 'performer, femur, pyramid, load, bone',
        example: { M: 280, m: 60, L_cm: 50, r_cm: 2 },
        animate: { param: 't', end: () => 2 * PY_STEP + 0.8, label: 't' },
        controls: [{ param: 'M', label: 'total mass', min: 100, max: 500, step: 10, unit: 'kg' }, { param: 'r_cm', label: 'femur radius', min: 1, max: 3, step: 0.1, unit: 'cm' },
            { param: 'L_cm', label: 'femur length', min: 30, max: 60, step: 1, unit: 'cm' }],
        validate(p) { const e = checkParams(this.params, p); if (p.M <= p.m) e.push('M (everything) must be more than m (the bottom performer)'); return e; },
        compute(p) {
            // played: the lower plank and two performers (two thirds of the load), then the top one
            const k = p.t == null ? 1 : (2 / 3) * ease(p.t / PY_STEP) + (1 / 3) * ease((p.t - PY_STEP) / PY_STEP);
            const g = p.g || G, Y = (p.Y || 9.4) * 1e9, load = k * (p.M - p.m) * g, F = load / 2, A = Math.PI * (p.r_cm / 100) ** 2;
            return { load_fraction: k, load, F, A, stress: F / A, strain: F / A / Y, dL: F * (p.L_cm / 100) / (A * Y) };
        },
        readout(p) {
            const c = this.compute(p);
            return (p.t == null ? [] : [['on the legs now', pct(c.load_fraction) + ' of the pyramid']]).concat([['load on the legs (M − m)g', sig(c.load, 'N')], ['force on each femur', sig(c.F, 'N')], ['A = πr²', sig(c.A, 'm²')], ['stress F/A', sig(c.stress, 'N m⁻²')],
                ['each femur shortens ΔL = FL/(AY)', sig(c.dL, 'm')], ['strain ΔL/L', sig(c.strain)], ['Y of bone', `${gnum(p.Y || 9.4)} GPa (Table 8.1)`, 'note']]);
        },
        render(p, id, label) {
            const c = this.compute(p), W = 660, H = 420, gy = 400, hip = [300, gy - 14], knee = [300, gy - 96], foot = [300, gy - 176], squeeze = magnify(c.strain, 1, 6);
            let body = ground(40, 520, gy);
            const torso = `<path d="M${hip[0]},${hip[1]} L${hip[0] - 120},${hip[1]}" /><circle cx="${hip[0] - 136}" cy="${hip[1] - 4}" r="13" style="fill:var(--paper)"/><path d="M${hip[0] - 104},${hip[1]} L${hip[0] - 70},${hip[1] - 26} L${hip[0] - 40},${hip[1] - 32}"/>`;
            body += part(id, 'performer', `<g style="fill:none;stroke:var(--ink)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">${torso}<path d="M${knee[0]},${knee[1] + squeeze} L${foot[0]},${foot[1] + squeeze}"/></g>`);
            body += part(id, 'femur', `${ln(hip[0], hip[1], knee[0], knee[1] + squeeze, 'amber', 6)}${ball(knee[0], knee[1] + squeeze, 4, 'var(--ink)')}${dim(id, hip[0] + 22, hip[1], hip[0] + 22, knee[1] + squeeze, 'amber')}`
                + tx(hip[0] + 32, (hip[1] + knee[1]) / 2 + 2, 'femur', { size: 19, color: 'amber' }) + tx(hip[0] + 32, (hip[1] + knee[1]) / 2 + 24, `${giv(p, 'L', p.L_cm, 'cm')}, ${giv(p, 'r', p.r_cm, 'cm')}`, { size: 17, color: 'amber' }));
            // played, each group drops in from above as it climbs on
            const k1 = p.t == null ? 1 : ease(p.t / PY_STEP), k2 = p.t == null ? 1 : ease((p.t - PY_STEP) / PY_STEP);
            const py = foot[1] + squeeze, lift1 = (1 - k1) * 60, lift2 = (1 - k2) * 60;
            const lower = `<rect x="${foot[0] - 90}" y="${num(py - 8, 1)}" width="180" height="8" rx="2" style="fill:var(--pencil)"/>` + [-50, 50].map(dx => scaled(foot[0] + dx, py - 8, 0.66, person(foot[0] + dx, py - 8, 1, 'stand'))).join('');
            const upper = `<rect x="${foot[0] - 74}" y="${num(py - 100, 1)}" width="148" height="7" rx="2" style="fill:var(--pencil)"/>` + scaled(foot[0], py - 100, 0.6, person(foot[0], py - 100, 1, 'stand'));
            body += part(id, 'pyramid', (k1 > 0 ? `<g transform="translate(0 ${num(-lift1, 1)})" opacity="${num(0.25 + 0.75 * k1, 2)}">${lower}</g>` : '') + (k2 > 0 ? `<g transform="translate(0 ${num(-lift1 - lift2, 1)})" opacity="${num(0.25 + 0.75 * k2, 2)}">${upper}</g>` : ''));
            const len = (34 + 60 * clamp((p.M - p.m) / 400, 0, 1)) * c.load_fraction;
            if (c.load_fraction > 0.02) body += part(id, 'load', `${arr(id, foot[0] + 130, py - 4 - len, foot[0] + 130, py - 4, 'a', 3.2)}${tx(foot[0] + 142, py - 20 - len / 2, '(M − m)g', { size: 19, color: 'a' })}`);
            body += tx(18, 34, giv(p, 'M', p.M, 'kg') + ' (all)', { size: 19, color: 'pencil' }) + tx(18, 58, giv(p, 'm', p.m, 'kg') + ' (lying)', { size: 19, color: 'pencil' });
            // inset: one thighbone magnified, before and squeezed
            const bx = 595, bt = 60, bh = 110 + 2 * clamp(p.L_cm, 20, 60), sq = magnify(c.dL, 4, 40), bone = (y0, y1, dash) => `<path d="M${bx - 9},${num(y0 + 12, 1)} q-14,-16 0,-18 q9,-2 9,8 q0,-10 9,-8 q14,2 0,18 L${bx + 9},${num(y1 - 12, 1)} q14,16 0,18 q-9,2 -9,-8 q0,10 -9,8 q-14,-2 0,-18 Z" style="fill:${dash ? 'none' : 'var(--paper, #FCFAF4)'};stroke:${dash ? 'var(--pencil)' : 'var(--amber)'}" stroke-width="${dash ? 1.4 : 2.4}"${dash ? ' stroke-dasharray="5 4"' : ''}/>`;
            body += part(id, 'bone', `<rect x="${bx - 52}" y="${bt - 36}" width="104" height="${bh + 92}" rx="10" style="fill:none;stroke:var(--pencil)" stroke-width="1.2" stroke-dasharray="4 4"/>`
                + tx(bx, bt - 14, 'one femur', { anchor: 'middle', size: 16, color: 'pencil' }) + bone(bt, bt + bh, true) + bone(bt + sq, bt + bh, false)
                + (sq > 0.5 ? dim(id, bx + 36, bt, bx + 36, bt + sq, 'a') + tx(bx + 30, bt + bh + 28, 'ΔL', { size: 17, color: 'a', anchor: 'middle' }) : '')
                + tx(bx, bt + bh + 46, '(magnified)', { anchor: 'middle', size: 13, color: 'pencil' }));
            return figure(id, W, H, body, label, key([['performer', 'performer lying on his back'], ['femur', 'thighbone (femur), compressed'], ['pyramid', 'the rest of the pyramid'], ['load', 'load on the legs'], ['bone', 'one femur, magnified: before and compressed']]));
        }
    });

    /* ======================================================================
       Fig 8.5, Example 8.4  a slab riveted to the floor, sheared by a force on its top edge
       ====================================================================== */
    const SLAB_MATS = ['lead', 'aluminium', 'copper', 'steel'];
    reg('shear_slab', {
        title: 'A slab riveted to the floor, sheared by a force along its top',
        use_when: 'Shear modulus (Fig 8.5, Example 8.4, Exercise 8.6): a force on the top face, parallel to it, displaces the top by Δx = (F/A)L/G; A is the face the force acts along (side × thickness), L the height. Played, the force goes on and comes off: the slab springs back.',
        params: {
            F: { type: 'number', required: true, min: 0, desc: 'shearing force, N' },
            side: { type: 'number', required: true, min: 1e-4, desc: 'height L of the slab (and its width), m' },
            thickness: { type: 'number', required: true, min: 1e-4, desc: 'thickness, m: A = side × thickness' },
            material: { type: 'string', enum: Object.keys(MODULI).filter(k => MODULI[k].G), desc: 'G from Table 8.2' },
            G: { type: 'number', min: 1e-3, desc: 'shear modulus, GPa; wins over material' },
            choose: CHOOSE(['material'], 'the material (Table 8.2)'),
            t: T_PARAM, release: RELEASE, values: VALUES
        },
        parts: 'floor, slab, original, force, displacement, angle',
        example: { F: 9.0e4, side: 0.5, thickness: 0.1, material: 'lead' },
        animate: { param: 't', end: p => loadEnd(p.release !== false), label: 't' },
        controls(p) { const c = [upTo('F', 'F', p.F, 'N'), upTo('thickness', 'thickness', p.thickness, 'm', false)]; if (typeof p.G === 'number') c.push(upTo('G', 'G', p.G, 'GPa', false)); return c; },
        tappable: p => chose(p, 'material'),
        act(p, action) { const m = /^mat:(\w+)$/.exec(action || ''); if (!m || !(MODULI[m[1]] || {}).G) return null; const q = Object.assign({}, p, { material: m[1] }); delete q.G; return q; },
        validate(p) { const e = checkParams(this.params, p); if (p.G == null && !(MODULI[p.material] || {}).G) e.push('give G or a material from Table 8.2'); return e; },
        compute(p) {
            const k = loadAt(p.t, p.release !== false), Gm = (p.G != null ? p.G : MODULI[p.material].G) * 1e9, A = p.side * p.thickness, stress = k * p.F / A, strain = stress / Gm;
            return { load_fraction: k, A, stress, strain, dx: strain * p.side, G: Gm };
        },
        readout(p) {
            const c = this.compute(p), rel = p.release !== false;
            return (p.t == null ? [] : [['force now', unloading(p.t, rel) ? `${pct(c.load_fraction)} — coming off` : pct(c.load_fraction)]])
                .concat([['A = side × thickness', sig(c.A, 'm²')], ['shearing stress F/A', sig(c.stress, 'N m⁻²')], ['shearing strain Δx/L = stress/G', sig(c.strain)], ['Δx (top edge moves)', sig(c.dx, 'm')]],
                    unloading(p.t, rel) && c.load_fraction < 0.02 ? [['force removed', 'the slab springs back: elastic', 'good']] : [],
                    [['G', `${gnum(c.G / 1e9)} GPa${p.G == null ? ` (${p.material}, Table 8.2)` : ''}`, 'note']]);
        },
        render(p, id, label) {
            const c = this.compute(p), W = 620, H = 330 + (chose(p, 'material') ? 50 : 0), x0 = 260, base = 272, s0 = 196, dx = 36, dy = -24, s = magnify(c.strain, 12, 56), k = c.load_fraction;
            const top = base - s0, f = [[x0, base], [x0 + s0, base], [x0 + s0 + s, top], [x0 + s, top]];
            let body = part(id, 'floor', `${quad([[150, base + 4], [190, base - 22], [610, base - 22], [570, base + 4]], 'var(--sticky-gray, #EEF0F3)', 'ink', 1.6)}${quad([[150, base + 4], [570, base + 4], [570, base + 22], [150, base + 22]], 'var(--pencil)', 'ink', 1.6)}`);
            body += part(id, 'original', `<g style="fill:none;stroke:var(--pencil)" stroke-width="1.5" stroke-dasharray="6 5"><path d="M${x0},${base} V${top} H${x0 + s0} V${base} M${x0},${top} l${dx},${dy} h${s0} l${-dx},${-dy} M${x0 + s0 + dx},${top + dy} V${base + dy}"/></g>`);
            body += part(id, 'slab', `<g${R(id)}>${quad([[x0 + s0, base], [x0 + s0 + dx, base + dy], [x0 + s0 + dx + s, top + dy], [x0 + s0 + s, top]], 'var(--fig-box, #9CCBEA)')}`
                + `${quad([[x0 + s, top], [x0 + s + dx, top + dy], [x0 + s0 + s + dx, top + dy], [x0 + s0 + s, top]], 'var(--paper, #FCFAF4)')}${quad(f, 'var(--fig-box, #9CCBEA)')}</g>`
                + [0.2, 0.5, 0.8].map(q => ball(x0 + 6 + q * (s0 - 12), base - 6, 3, 'var(--ink)')).join(''));
            if (k > 0) body += part(id, 'force', `${arr(id, x0 + s - 4 - 88 * k, top + 8, x0 + s - 4, top + 8, 'a', 3.2)}${tx(x0 + s - 98, top + 15, giv(p, 'F', p.F, 'N'), { anchor: 'end', color: 'a', size: 20 })}`);
            body += part(id, 'displacement', `${dim(id, x0 + s0 + dx, top + dy - 18, x0 + s0 + dx + s, top + dy - 18, 'v')}${tx(x0 + s0 + dx + s + 8, top + dy - 12, 'Δx', { color: 'v', size: 20 })}`);
            const th = Math.atan(s / s0) * 180 / Math.PI;
            body += part(id, 'angle', `${arc(x0, base, 50, 90 - th, 90, 'amber', 2)}${tx(x0 - 4, base - 58, 'θ', { size: 20, color: 'amber', anchor: 'end' })}`);
            body += dim(id, x0 - 30, base, x0 - 30, top) + tx(x0 - 38, (base + top) / 2 + 7, giv(p, 'L', p.side, 'm'), { anchor: 'end', size: 19 });
            body += tx(x0 + s0 + dx + 14, base + dy - 6, giv(p, 't', p.thickness, 'm'), { size: 18, color: 'pencil' });
            body += tx(18, 30, `${p.material && p.G == null ? p.material + ': ' : ''}${p.values === false ? 'G' : `G = ${gnum(c.G / 1e9)} GPa`}`, { size: 19, color: 'pencil' });
            body += tx(W - 12, 322, 'riveted to the floor; shift magnified', { anchor: 'end', size: 15, color: 'pencil' });
            if (chose(p, 'material')) body += chips(18, 340, SLAB_MATS.map(m => ({ act: `mat:${m}`, text: m, on: p.material === m && p.G == null })));
            return figure(id, W, H, body, label, key([['floor', 'floor'], ['slab', 'slab, sheared'], ['original', 'slab before'], ['force', 'shearing force F'], ['displacement', 'displacement Δx of the top edge'], ['angle', 'shearing strain θ = Δx/L']]));
        }
    });

    /* ======================================================================
       Fig 8.6  a beam supported near its ends and loaded at the centre: δ = W l³/(4 b d³ Y)
       ====================================================================== */
    const BEAM_MATS = ['steel', 'aluminium', 'wood', 'concrete'];
    reg('beam_bending', {
        title: 'A beam supported at its ends and loaded at the centre sags by δ = Wl³/(4bd³Y)',
        use_when: 'Bending of a beam (Fig 8.6, Eq. 8.16): sag δ = W l³/(4 b d³ Y); depth d matters most (δ ∝ 1/d³), breadth b only as 1/b, span l as l³, so beams are deep and spans short. Live: turn the same beam on its side (swap b and d), change the material; played, the load is lowered on.',
        params: {
            W: { type: 'number', required: true, min: 0, desc: 'load at the centre, N' },
            l: { type: 'number', required: true, min: 0.01, desc: 'length (span), m' },
            b: { type: 'number', required: true, min: 1e-4, desc: 'breadth, m' },
            d: { type: 'number', required: true, min: 1e-4, desc: 'depth, m' },
            material: { type: 'string', enum: Object.keys(MODULI).filter(k => MODULI[k].Y), desc: 'Y from Table 8.1' },
            Y: { type: 'number', min: 0.01, desc: 'Young\'s modulus, GPa; wins over material' },
            choose: CHOOSE(['material', 'flip'], 'the material, or turn the beam on its side (b ↔ d)'),
            t: T_PARAM, release: { type: 'boolean', desc: 'when played, lift the load off again at the end (default false)' }, values: VALUES
        },
        parts: 'beam, original, supports, load, sag, span, depth, section',
        example: { W: 500, l: 1, b: 0.04, d: 0.02, material: 'steel' },
        animate: { param: 't', end: p => loadEnd(p.release === true), label: 't' },
        controls(p) { return [upTo('W', 'W', p.W, 'N'), upTo('d', 'depth d', p.d, 'm', false), upTo('l', 'span l', p.l, 'm', false), upTo('b', 'breadth b', p.b, 'm', false)]; },
        tappable: p => chose(p, 'material') || chose(p, 'flip'),
        act(p, action) {
            if (action === 'flip') return Object.assign({}, p, { b: p.d, d: p.b });
            const m = /^mat:(\w+)$/.exec(action || '');
            if (!m || !(MODULI[m[1]] || {}).Y) return null;
            const q = Object.assign({}, p, { material: m[1] }); delete q.Y; return q;
        },
        validate(p) { const e = checkParams(this.params, p); if (p.Y == null && !(MODULI[p.material] || {}).Y) e.push('give Y or a material from Table 8.1'); return e; },
        compute(p) {
            const k = loadAt(p.t, p.release === true), Y = (p.Y != null ? p.Y : MODULI[p.material].Y) * 1e9;
            return { load_fraction: k, delta: k * p.W * p.l ** 3 / (4 * p.b * p.d ** 3 * Y), Y, flat_ratio: (p.d / p.b) ** 2 };
        },
        readout(p) {
            const c = this.compute(p);
            return (p.t == null ? [] : [['load now', pct(c.load_fraction)]]).concat([['δ = Wl³/(4bd³Y)', sig(c.delta, 'm')], ['double the depth d', `δ ÷ 8 → ${sig(c.delta / 8, 'm')}`, 'good'], ['double the breadth b', `δ ÷ 2 → ${sig(c.delta / 2, 'm')}`, 'note'],
                [p.d >= p.b ? 'standing on edge vs lying flat' : 'lying flat vs on edge', p.d >= p.b ? `sags ${sig(c.flat_ratio)} × less` : `sags ${sig(1 / c.flat_ratio)} × more`, p.d >= p.b ? 'good' : 'bad'],
                ['Y', `${gnum(c.Y / 1e9)} GPa${p.Y == null ? ` (${p.material}, Table 8.1)` : ''}`, 'note']]);
        },
        render(p, id, label) {
            const c = this.compute(p), live = chose(p, 'material') || chose(p, 'flip'), W = 680, H = 330 + (live ? 50 : 0), x1 = 60, x2 = 410, xm = (x1 + x2) / 2, yt = 128;
            const dpx = clamp(16 + 220 * p.d / p.l, 12, 46), s = magnify(c.delta / p.l, 6, 58) * (c.load_fraction > 0 ? 1 : 0), k = c.load_fraction;
            const edge = y => `M${x1},${y} Q${xm},${num(y + 2 * s, 1)} ${x2},${y}`;
            let body = part(id, 'original', `<rect x="${x1}" y="${yt}" width="${x2 - x1}" height="${num(dpx, 1)}" style="fill:none;stroke:var(--pencil)" stroke-width="1.5" stroke-dasharray="6 5"/>`);
            body += part(id, 'beam', `<path d="${edge(yt)} L${x2},${num(yt + dpx, 1)} Q${xm},${num(yt + dpx + 2 * s, 1)} ${x1},${num(yt + dpx, 1)} Z" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="2"${R(id)}/>`);
            body += part(id, 'supports', [x1 + 12, x2 - 12].map(x => `<path d="M${x},${num(yt + dpx, 1)} l-13,24 h26 Z" style="fill:var(--sticky-gray, #EEF0F3);stroke:var(--ink)" stroke-width="1.6"/>`).join(''));
            // the load hangs from the middle of the beam; played, it is lowered on (its hanger goes slack until then)
            const yb = yt + dpx + s, wy = yb + 64 - 30 * (1 - Math.min(1, k * 3));
            body += part(id, 'load', `${ln(xm, yb, xm, wy, 'ink', 1.8)}${box(xm - 24, wy, 48, 34)}${tx(xm + 34, wy + 26, giv(p, 'W', p.W, 'N'), { size: 20 })}${k > 0.02 && k < 0.98 ? arr(id, xm - 40, wy + 4, xm - 40, wy + 30, 'a', 2.4) : ''}`);
            body += part(id, 'sag', `${dim(id, xm + 40, yt, xm + 40, yt + s, 'amber')}${tx(xm + 48, yt + s / 2 + 8, 'δ', { size: 21, color: 'amber' })}`);
            body += part(id, 'span', `${dim(id, x1, yt - 30, x2, yt - 30)}${tx(xm, yt - 40, giv(p, 'l', p.l, 'm'), { anchor: 'middle', size: 20 })}`);
            body += part(id, 'depth', `${dim(id, x2 + 22, yt, x2 + 22, yt + dpx)}${tx(x2 + 32, yt + dpx / 2 + 7, giv(p, 'd', p.d, 'm'), { size: 19 })}`);
            // the cross-section to scale, so turning the beam on its side shows
            const sc = 80 / Math.max(p.b, p.d), cx = 600, cy = 150, bw = p.b * sc, dh = p.d * sc;
            body += part(id, 'section', `${tx(cx, 66, 'cross-section', { anchor: 'middle', size: 16, color: 'pencil' })}<rect x="${num(cx - bw / 2, 1)}" y="${num(cy - dh / 2, 1)}" width="${num(bw, 1)}" height="${num(dh, 1)}" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="2"/>`
                + dim(id, cx - bw / 2, cy + dh / 2 + 14, cx + bw / 2, cy + dh / 2 + 14) + tx(cx, cy + dh / 2 + 34, 'b', { anchor: 'middle', size: 18 })
                + dim(id, cx + bw / 2 + 14, cy - dh / 2, cx + bw / 2 + 14, cy + dh / 2) + tx(cx + bw / 2 + 22, cy + 6, 'd', { size: 18 })
                + arr(id, cx, cy - dh / 2 - 34, cx, cy - dh / 2 - 6, 'a', 2.2) + tx(cx + 8, cy - dh / 2 - 22, 'W', { size: 16, color: 'a' }));
            body += tx(18, 30, `${giv(p, 'b', p.b, 'm')} (breadth, into the page)`, { size: 18, color: 'pencil' })
                + tx(18, 54, p.values === false ? 'Y' : `${p.Y == null && p.material ? p.material + ': ' : ''}Y = ${gnum(c.Y / 1e9)} GPa`, { size: 18, color: 'pencil' });
            body += tx(430, 322, 'sag magnified', { anchor: 'end', size: 15, color: 'pencil' });
            if (live) {
                const list = (chose(p, 'material') ? BEAM_MATS.map(m => ({ act: `mat:${m}`, text: m, on: p.material === m && p.Y == null })) : [])
                    .concat(chose(p, 'flip') ? [{ act: 'flip', text: p.d >= p.b ? 'lay it flat' : 'stand it on edge', on: false }] : []);
                body += chips(18, 340, list);
            }
            return figure(id, W, H, body, label, key([['beam', 'beam, bent'], ['original', 'beam unloaded'], ['supports', 'supports near the ends'], ['load', 'load W at the centre'], ['sag', 'sag δ'], ['span', 'length l'], ['depth', 'depth d'], ['section', 'cross-section b × d']]));
        }
    });

    /* ======================================================================
       Fig 8.7  cross-sections of a beam: a deep bar, a thin bar that buckles, the I-section
       ====================================================================== */
    const iSecond = p => (p.b * p.d ** 3 - (p.b - p.web) * (p.d - 2 * p.flange) ** 3) / 12;
    const BK_LOAD = 1.6, BK_END = 3.4;
    reg('beam_section', {
        title: 'Cross-section of a beam: deep bar, thin bar that buckles, I-section',
        use_when: 'Fig 8.7: why load-bearing bars are deep (stiffness ∝ bd³), why a deep thin bar buckles sideways (played: the load grows until the bar suddenly bows out), and why the I-section is used: depth for stiffness, flanges for a wide load-bearing surface, less weight (meter: stiffness and weight against a solid block).',
        params: {
            shape: { type: 'string', required: true, enum: ['bar', 'thin', 'i_section'], desc: 'bar: rectangular section b × d (8.7 a); thin: a thin deep bar and how it buckles (8.7 b); i_section (8.7 c)' },
            b: { type: 'number', min: 0.1, desc: 'breadth, cm (bar, i_section: flange width)' },
            d: { type: 'number', min: 0.1, desc: 'depth, cm' },
            web: { type: 'number', min: 0.05, desc: 'i_section: web thickness, cm' },
            flange: { type: 'number', min: 0.05, desc: 'i_section: flange thickness, cm' },
            meter: { type: 'boolean', desc: 'bar, i_section: bars for stiffness (∝ I) and weight (∝ area) against a solid b × d block' },
            choose: CHOOSE(['shape'], 'between the solid bar and the I-section of the same b × d'),
            t: { type: 'number', min: 0, desc: 'thin, when played, s: the load on top grows; past the critical load the bar buckles' },
            values: VALUES
        },
        parts: 'section, breadth, depth, buckled, load, stiffness, weight',
        example: { shape: 'bar', b: 4, d: 12 },
        animate: { param: 't', end: p => (p.shape === 'thin' ? BK_END : 0), label: 't' },
        controls(p) {
            if (p.shape === 'thin') return [];
            const i = p.shape === 'i_section';   // an I-section keeps room for its web and flanges
            return [{ param: 'd', label: 'depth d', min: i ? Math.floor(2 * p.flange) + 1 : 2, max: 30, step: 1, unit: 'cm' }, { param: 'b', label: 'breadth b', min: i ? Math.floor(p.web) + 1 : 2, max: 20, step: 1, unit: 'cm' }];
        },
        tappable: p => chose(p, 'shape') && p.shape !== 'thin',
        act(p, action) {
            if (action === 'shape:bar' && p.shape === 'i_section') return Object.assign({}, p, { shape: 'bar' });
            if (action === 'shape:i_section' && p.shape === 'bar') {
                const web = p.web != null && p.web < p.b ? p.web : Math.max(0.5, Math.round(p.b * 0.15 * 2) / 2), flange = p.flange != null && 2 * p.flange < p.d ? p.flange : Math.max(0.5, Math.round(p.d * 0.1 * 2) / 2);
                return Object.assign({}, p, { shape: 'i_section', web, flange });
            }
            return null;
        },
        validate(p) {
            const e = checkParams(this.params, p);
            if (p.shape !== 'thin' && (p.b == null || p.d == null)) e.push(`${p.shape} needs b and d`);
            if (p.shape === 'i_section') { if (p.web == null || p.flange == null) e.push('i_section needs web and flange'); else if (p.web >= p.b || 2 * p.flange >= p.d) e.push('the web and flanges must fit inside b × d'); }
            return e;
        },
        compute(p) {
            if (p.shape === 'thin') {
                const load = p.t == null ? 1 : clamp(p.t / BK_LOAD, 0, 1.6), bow = p.t == null ? 1 : load < 1 ? 0 : ease((p.t - BK_LOAD) / (BK_END - BK_LOAD - 0.4));
                return { load_fraction_of_critical: Math.min(load, 1.2), buckled: bow > 0.05, bow };
            }
            const area = p.shape === 'bar' ? p.b * p.d : p.b * p.d - (p.b - p.web) * (p.d - 2 * p.flange), I = p.shape === 'bar' ? p.b * p.d ** 3 / 12 : iSecond(p);
            return { area, I, flat: p.d * p.b ** 3 / 12, solid_same_area_depth: area * p.d ** 2 / 12, block_I: p.b * p.d ** 3 / 12, block_area: p.b * p.d };
        },
        readout(p) {
            if (p.shape === 'thin') {
                const c = this.compute(p);
                if (p.t != null) return [['load', c.buckled ? 'past the critical load' : 'below the critical load', c.buckled ? 'bad' : 'good'], ['the bar', c.buckled ? 'bows out sideways: it has buckled' : 'stays straight'], ['the cure', 'the I-section: depth with wide flanges', 'note']];
                return [['a deep, thin bar', 'stiff against bending, but it buckles sideways unless the load is exactly in place', 'bad'], ['the cure', 'the I-section: depth with wide flanges', 'good']];
            }
            const c = this.compute(p);
            if (p.shape === 'bar') return [['area b × d', sig(c.area, 'cm²')], ['bending stiffness ∝ bd³', sig(p.b * p.d ** 3, 'cm⁴')], ['standing on edge vs lying flat', `${sig(c.I / c.flat)} × stiffer`, 'good']];
            return [['area', sig(c.area, 'cm²')], ['I = (bd³ − (b − web)(d − 2·flange)³)/12', sig(c.I, 'cm⁴')], ['vs a solid bar of the same area and depth', `${sig(c.I / c.solid_same_area_depth)} × stiffer`, 'good'],
                ['vs the solid b × d block', `${pct(c.I / c.block_I)} of its stiffness for ${pct(c.area / c.block_area)} of its weight`, 'good']];
        },
        render(p, id, label) {
            const meter_ = p.meter && p.shape !== 'thin', live = chose(p, 'shape') && p.shape !== 'thin', W = meter_ ? 660 : 420, H = 330 + (live ? 50 : 0), cx = 210, cy = 160;
            let body = '';
            if (p.shape === 'thin') {
                const c = this.compute(p), h = 230, w = 22, x = cx - w / 2, t = cy - h / 2, bow = 48 * c.bow;
                body += part(id, 'section', `<rect x="${x}" y="${t}" width="${w}" height="${h}" style="fill:none;stroke:var(--pencil)" stroke-width="1.5" stroke-dasharray="6 5"/>`);
                body += part(id, 'buckled', `<path d="M${x},${t} Q${num(x + 2 * bow, 1)},${cy} ${x},${t + h} L${x + w},${t + h} Q${num(x + w + 2 * bow, 1)},${cy} ${x + w},${t} Z" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="2"${R(id)}/>`
                    + (c.buckled ? tx(cx + 30 + bow, cy + 6, 'buckles', { size: 19, color: 'a' }) : ''));
                const L = 26 + 30 * Math.min(c.load_fraction_of_critical, 1.2);
                body += part(id, 'load', `${arr(id, cx, t - 12 - L, cx, t - 6, 'a', 3)}${tx(cx + 12, t - 22, 'load', { size: 18, color: 'a' })}`);
                body += ln(cx - 60, t + h + 2, cx + 60, t + h + 2, 'ink', 2.4);
                return figure(id, W, H, body, label, key([['section', 'a thin bar, straight'], ['buckled', 'the same bar, buckled sideways'], ['load', 'the load on top']]));
            }
            const k = 230 / Math.max(p.b, p.d, 1e-9), bw = p.b * k, dh = p.d * k, x = cx - bw / 2, y = cy - dh / 2;
            if (p.shape === 'bar') body += part(id, 'section', `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(bw, 1)}" height="${num(dh, 1)}" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="2"${R(id)}/>`);
            else {
                const tw = p.web * k, tf = p.flange * k;
                body += part(id, 'section', `<rect x="${num(x, 1)}" y="${num(y, 1)}" width="${num(bw, 1)}" height="${num(dh, 1)}" style="fill:none;stroke:var(--pencil)" stroke-width="1.2" stroke-dasharray="5 4"/>`
                    + `<path d="M${num(x, 1)},${num(y, 1)} h${num(bw, 1)} v${num(tf, 1)} h${num(-(bw - tw) / 2, 1)} v${num(dh - 2 * tf, 1)} h${num((bw - tw) / 2, 1)} v${num(tf, 1)} h${num(-bw, 1)} v${num(-tf, 1)} h${num((bw - tw) / 2, 1)} v${num(-(dh - 2 * tf), 1)} h${num(-(bw - tw) / 2, 1)} Z" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="2"${R(id)}/>`);
            }
            body += part(id, 'breadth', `${dim(id, x, y + dh + 20, x + bw, y + dh + 20)}${tx(cx, y + dh + 44, giv(p, 'b', p.b, 'cm'), { anchor: 'middle', size: 19 })}`);
            body += part(id, 'depth', `${dim(id, x - 20, y, x - 20, y + dh)}${tx(x - 28, cy + 7, giv(p, 'd', p.d, 'cm'), { anchor: 'end', size: 19 })}`);
            if (meter_) {
                const c = this.compute(p), mx = 440, mw = 190;
                body += tx(mx, 70, 'against a solid b × d block', { size: 16, color: 'pencil' });
                body += part(id, 'stiffness', meter(mx, 112, mw, c.I / c.block_I, `stiffness: ${pct(c.I / c.block_I)}`, { color: 'green' }));
                body += part(id, 'weight', meter(mx, 172, mw, c.area / c.block_area, `weight: ${pct(c.area / c.block_area)}`, { color: 'amber' }));
                if (p.shape === 'i_section') body += tx(mx, 232, 'most of the stiffness,', { size: 16, color: 'green' }) + tx(mx, 252, 'a fraction of the weight', { size: 16, color: 'green' });
            }
            if (live) body += chips(18, 340, [{ act: 'shape:bar', text: 'solid bar', on: p.shape === 'bar' }, { act: 'shape:i_section', text: 'I-section', on: p.shape === 'i_section' }]);
            return figure(id, W, H, body, label, key([['section', p.shape === 'bar' ? 'rectangular section' : 'I-section'], ['breadth', 'breadth b'], ['depth', 'depth d']].concat(meter_ ? [['stiffness', 'bending stiffness'], ['weight', 'weight per length']] : [])));
        }
    });

    /* ======================================================================
       Fig 8.8  pillars: rounded ends vs distributed (flared) ends
       ====================================================================== */
    reg('pillar', {
        title: 'Pillar or column with rounded ends or distributed ends',
        use_when: 'Fig 8.8: a pillar with distributed (spread-out) ends supports more load than one with rounded ends: a rounded end touches the floor over a small patch, so the stress there is large; flared ends spread the load over a larger area. compare: both under the same load, with the stress at the ends.',
        params: {
            ends: { type: 'string', required: true, enum: ['rounded', 'distributed', 'compare'], desc: 'compare: both side by side under the same load' },
            W: { type: 'number', min: 0, desc: 'load on the pillar, kN (optional: draws the load and gives the stress at the ends)' },
            D: { type: 'number', min: 0.01, desc: 'diameter of the shaft, m (default 0.5)' },
            D_end: { type: 'number', min: 0.01, desc: 'distributed: diameter of the ends, m (default 2 × D)' },
            contact: { type: 'number', min: 0.05, max: 1, desc: 'rounded: diameter of the patch that touches, as a fraction of D (default 0.3)' },
            t: T_PARAM, values: VALUES
        },
        parts: 'pillar, ends, load, contact, stress',
        example: { ends: 'distributed', W: 500, D: 0.5 },
        animate: { param: 't', end: p => (p.W != null ? loadEnd(false) : 0), label: 't' },
        controls(p) { return typeof p.W === 'number' ? [upTo('W', 'load W', p.W, 'kN')] : []; },
        validate(p) { return checkParams(this.params, p); },
        compute(p) {
            const D = p.D || 0.5, k = loadAt(p.t, false), W = p.W != null ? k * p.W * 1e3 : null;
            const one = ends => {
                const De = ends === 'distributed' ? (p.D_end || 2 * D) : (p.contact || 0.3) * D, A = Math.PI * De * De / 4;
                return { end_area: A, end_stress: W != null ? W / A : null };
            };
            const shaft = W != null ? W / (Math.PI * D * D / 4) : null;
            if (p.ends === 'compare') { const r = one('rounded'), d = one('distributed'); return { load_fraction: k, rounded: r, distributed: d, shaft_stress: shaft, ratio: r.end_area ? d.end_area / r.end_area : null }; }
            return Object.assign({ load_fraction: k, shaft_stress: shaft }, one(p.ends));
        },
        readout(p) {
            const c = this.compute(p);
            if (p.ends === 'compare') {
                const rows = [['bearing area: rounded', sig(c.rounded.end_area, 'm²')], ['bearing area: distributed', sig(c.distributed.end_area, 'm²')]];
                if (c.shaft_stress != null) rows.push(['stress at a rounded end', sig(c.rounded.end_stress, 'N m⁻²'), 'bad'], ['stress at a distributed end', sig(c.distributed.end_stress, 'N m⁻²'), 'good']);
                return (p.t == null ? [] : [['load now', pct(c.load_fraction)]]).concat(rows, [['the same load', `${sig(c.ratio)} × less stress with distributed ends`, 'good']]);
            }
            const rows = [['bearing area at each end', sig(c.end_area, 'm²')]];
            if (c.end_stress != null) rows.push(['stress where it meets the floor', sig(c.end_stress, 'N m⁻²')], ['stress in the shaft', sig(c.shaft_stress, 'N m⁻²')]);
            return rows.concat([['why', p.ends === 'distributed' ? 'spread ends share the load over a larger area' : 'a rounded end bears on a small patch: the stress there is large', 'note']]);
        },
        render(p, id, label) {
            const c = this.compute(p), cmp = p.ends === 'compare', W = cmp ? 600 : 300, H = cmp ? 420 : 360, rx = 34, top = 96, h = 200, k = c.load_fraction;
            let body = '';
            const draw = (cx, ends, info) => {
                let s = '';
                const ex = ends === 'distributed' ? rx * 1.9 : rx, gy = top + h + (ends === 'distributed' ? 12 : 9);
                if (ends === 'rounded') {
                    // a shaft whose ends are domes: it touches the floor (and the beam above) over a small patch
                    s += part(id, 'pillar', `<g${R(id)}><path d="M${cx - rx},${top + 16} Q${cx - rx},${top - 18} ${cx},${top - 18} Q${cx + rx},${top - 18} ${cx + rx},${top + 16} L${cx + rx},${top + h - 16} Q${cx + rx},${top + h + 9} ${cx},${top + h + 9} Q${cx - rx},${top + h + 9} ${cx - rx},${top + h - 16} Z" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="1.8"/></g>`);
                    s += part(id, 'ends', '') + part(id, 'contact', `<rect x="${cx - 8}" y="${top + h + 6}" width="16" height="4" rx="2" style="fill:var(--fig-a)"/>`);
                } else {
                    s += part(id, 'pillar', `<g${R(id)}>${cylinder(cx, top, h, rx)}</g>`);
                    if (ends === 'distributed') {
                        const cap = (y, dir) => `<path d="M${cx - rx},${y + dir * 30} L${cx - ex},${y} A${ex},12 0 0 ${dir > 0 ? 1 : 0} ${cx + ex},${y} L${cx + rx},${y + dir * 30} Z" style="fill:var(--fig-box, #9CCBEA);stroke:var(--ink)" stroke-width="1.8"/>`;
                        s += part(id, 'ends', `${cap(top, 1)}<ellipse cx="${cx}" cy="${top}" rx="${ex}" ry="12" style="fill:var(--paper, #FCFAF4);stroke:var(--ink)" stroke-width="1.8"/>${cap(top + h, -1)}`)
                            + part(id, 'contact', `<rect x="${cx - ex}" y="${gy - 3}" width="${2 * ex}" height="4" rx="2" style="fill:var(--green)"/>`);
                    } else s += part(id, 'ends', '');
                }
                if (p.W != null && k > 0) {
                    let ars = '';
                    const len = clamp(14 + 8 * Math.log10(p.W + 1), 18, 52) * k, n = 5, spread = ends === 'rounded' ? 0.15 : 0.8;
                    for (let i = 0; i < n; i++) { const x = cx - ex * spread + i * ex * spread / 2; ars += arr(id, x, top - 20 - len, x, top - 20, 'a', 2.2); }
                    s += part(id, 'load', ars + tx(cx, top - 58, giv(p, 'W', p.W, 'kN'), { anchor: 'middle', size: 19, color: 'a' }));
                    // the floor pushes back over the contact: concentrated under a rounded end, spread under a distributed one
                    let up = '';
                    if (ends === 'rounded') up = arr(id, cx, gy + 14 + 40 * k, cx, gy + 6, 'a', 4.2);
                    else for (let i = 0; i < 7; i++) { const x = cx - ex + i * 2 * ex / 6; up += arr(id, x, gy + 12 + 18 * k, x, gy + 6, 'green', 2); }
                    s += part(id, 'stress', up);
                }
                s += ln(cx - 110, gy, cx + 110, gy, 'ink', 2);
                if (info) s += tx(cx, 352, info, { anchor: 'middle', size: 18 });
                return s;
            };
            if (cmp) {
                body += draw(150, 'rounded', 'rounded ends') + draw(450, 'distributed', 'distributed ends');
                if (c.shaft_stress != null && k > 0) {
                    const top_ = Math.max(c.rounded.end_stress, c.distributed.end_stress);
                    body += part(id, 'stress', meter(60, 392, 180, c.rounded.end_stress / top_, `at the end: ${sig(c.rounded.end_stress, 'Pa')}`, { color: 'a' }) + meter(360, 392, 180, c.distributed.end_stress / top_, `at the end: ${sig(c.distributed.end_stress, 'Pa')}`, { color: 'green' }));
                }
            } else body += draw(150, p.ends, '');
            return figure(id, W, H, body, label, key([['pillar', 'pillar'], ['ends', p.ends === 'distributed' ? 'distributed ends' : p.ends === 'rounded' ? 'rounded ends' : 'the ends'], ['contact', 'where it touches the floor'], ['load', 'load W'], ['stress', 'the floor pushing back']]));
        }
    });

    /* ======================================================================
       Fig 8.11, Example 8.2, Eq. 8.15  wires (or a rope) hanging in a line, loaded with masses
       ====================================================================== */
    const wireY = w => (w.Y != null ? w.Y : (MODULI[w.material] || {}).Y);
    const one = (p, sym, v, unit) => (p.values === false ? sym : `${sym} = ${Number.isInteger(v) && v < 100 ? v.toFixed(1) : gnum(v)} ${unit}`);
    const HW_STEP = 1.1;
    // played: the loads go on one at a time from the bottom up (the lowest mass first), each in HW_STEP s
    function hwLoads(p) {
        const ws = p.wires || [], order = [];
        if (typeof p.F === 'number') order.push('F');
        for (let i = ws.length - 1; i >= 0; i--) if (typeof ws[i].m === 'number') order.push(i);
        const on = {};
        order.forEach((k, j) => { on[k] = p.t == null ? 1 : ease((p.t - j * HW_STEP) / HW_STEP); });
        return { on, n: order.length };
    }
    reg('hanging_wires', {
        title: 'Wires hanging one below another, loaded: tension, stress and extension of each',
        use_when: 'Fig 8.11 (Exercise 8.5: a mass hangs below each wire, so the upper wire carries both), Example 8.2 (two wires end to end carry the same load), a crane rope (Eq. 8.15: stress must stay below the yield strength; a diameter slider), one wire stretched by a load; ΔL = TL/(AY) for each wire. Played, the masses are hung on one at a time.',
        params: {
            wires: { type: 'array', required: true, desc: '1–3 wires from the top: {L (m), d_mm (diameter), material or Y (GPa), name (e.g. "Steel"), m (kg hung at its lower end)}' },
            F: { type: 'number', min: 0, desc: 'a load W pulling the lowest end, N (instead of, or with, the masses)' },
            yield_MPa: { type: 'number', min: 0, desc: 'yield strength to compare the stress with, MPa (crane rope)' },
            g: { type: 'number', min: 0.1, desc: 'default 9.8' },
            t: { type: 'number', min: 0, desc: 'time when played, s: the loads are hung on one at a time' }, values: VALUES
        },
        parts: 'ceiling, wire-<n>, mass-<n>, load, tension-<n>, original, yield',
        example: { wires: [{ L: 1.5, d_mm: 2.5, material: 'steel', name: 'Steel', m: 4 }, { L: 1.0, d_mm: 2.5, material: 'brass', name: 'Brass', m: 6 }] },
        animate: { param: 't', end: p => hwLoads(p).n * HW_STEP + 0.5, label: 't' },
        controls(p) {
            const c = (p.wires || []).map((w, i) => (typeof w.m === 'number' ? upTo(`wires.${i}.m`, `mass ${i + 1}`, w.m || 5, 'kg') : null)).filter(Boolean);
            if (typeof p.F === 'number') c.push(upTo('F', 'load W', p.F, 'N'));
            if (p.yield_MPa && (p.wires || []).length === 1) c.push(upTo('wires.0.d_mm', 'diameter', p.wires[0].d_mm, 'mm', false));
            return c;
        },
        validate(p) {
            const e = checkParams(this.params, p), ws = p.wires || [];
            if (ws.length < 1 || ws.length > 3) e.push('wires must have 1–3 wires');
            ws.forEach((w, i) => {
                if (!(w.L > 0) || !(w.d_mm > 0)) e.push(`wires[${i}] needs L and d_mm`);
                if (wireY(w) == null) e.push(`wires[${i}] needs Y or a material from Table 8.1`);
            });
            if (!ws.some(w => w.m > 0) && !(p.F > 0) && !ws.some(w => typeof w.m === 'number') && typeof p.F !== 'number') e.push('give masses (m) or a load F');
            return e;
        },
        compute(p) {
            const g = p.g || G, ws = p.wires, on = hwLoads(p).on;
            const out = ws.map((w, i) => {
                const T = g * ws.slice(i).reduce((a, x, j) => a + (x.m || 0) * (on[i + j] != null ? on[i + j] : 1), 0) + (p.F || 0) * (on.F != null ? on.F : 1), A = Math.PI * (w.d_mm / 2000) ** 2, Y = wireY(w) * 1e9;
                return { T, A, stress: T / A, strain: T / A / Y, dL: T * w.L / (A * Y) };
            });
            return { wires: out, total_dL: out.reduce((a, x) => a + x.dL, 0) };
        },
        readout(p) {
            const c = this.compute(p), rows = [];
            c.wires.forEach((w, i) => {
                const n = p.wires[i].name || `wire ${i + 1}`;
                rows.push([`${n}: tension`, sig(w.T, 'N')], [`${n}: stress T/A`, sig(w.stress, 'N m⁻²')], [`${n}: ΔL = TL/(AY)`, sig(w.dL, 'm')]);
                if (p.yield_MPa) rows.push([`${n}: stress ÷ yield strength`, sig(w.stress / (p.yield_MPa * 1e6)), w.stress < p.yield_MPa * 1e6 ? 'good' : 'bad']);
            });
            if (c.wires.length > 1) rows.push(['total extension', sig(c.total_dL, 'm')]);
            return rows;
        },
        render(p, id, label) {
            const c = this.compute(p), ws = p.wires, on = hwLoads(p).on, W = p.yield_MPa ? 520 : 460, x = 150, y0 = 40, avail = 230 - 30 * ws.filter(w => typeof w.m === 'number').length;
            const tot = ws.reduce((a, w) => a + w.L, 0), sc = avail / tot, sub = ['₁', '₂', '₃'];
            let body = part(id, 'ceiling', ceiling(50, 250, y0)), y = y0, yOrig = y0, orig = '';
            ws.forEach((w, i) => {
                const len = w.L * sc + magnify(c.wires[i].strain, 2, 14) * (c.wires[i].T > 0 ? 1 : 0), wd = clamp(w.d_mm * 1.3, 2, 6);
                body += part(id, `wire-${i + 1}`, `${ln(x, y, x, y + len, i % 2 ? 'amber' : 'ink', wd)}${tx(x + 22, y + len / 2 - 4, one(p, 'L', w.L, 'm'), { size: 19 })}${tx(x + 22, y + len / 2 + 20, w.name || (w.material || ''), { size: 19 })}`);
                // the tension: the wire pulls up on whatever hangs from it
                if (c.wires[i].T > 0) body += part(id, `tension-${i + 1}`, `${arr(id, x - 16, y + len - 6, x - 16, y + len - 6 - clamp(18 + 10 * Math.log10(c.wires[i].T + 1), 22, 60), 'green', 2.4)}${tx(x - 24, y + len - 26, `T${ws.length > 1 ? sub[i] : ''}`, { size: 18, color: 'green', anchor: 'end' })}`);
                yOrig += w.L * sc;
                orig += ln(x - 30, yOrig, x + 14, yOrig, 'pencil', 1.3, '4 3');
                y += len;
                if (typeof w.m === 'number') {
                    const k = on[i] != null ? on[i] : 1;
                    if (k > 0.01) body += part(id, `mass-${i + 1}`, `<g transform="translate(0 ${num(-(1 - k) * 40, 1)})" opacity="${num(0.3 + 0.7 * k, 2)}">${box(x - 18, y, 36, 22)}${tx(x + 30, y + 18, one(p, 'm', w.m, 'kg'), { size: 19 })}</g>`);
                    else body += box(x - 18, y, 36, 22, null, true);
                    y += 22; yOrig += 22;
                }
            });
            // as tall as the wires at their longest and their loads: fixed, so the figure does not jump while it plays
            const H = Math.max(260, y0 + avail + 22 * ws.filter(w => typeof w.m === 'number').length + 14 * ws.length + (typeof p.F === 'number' ? 96 : 56));
            body += part(id, 'original', orig) + tx(18, H - 8, '┄ ends before stretching', { size: 15, color: 'pencil' });
            if (typeof p.F === 'number' && (on.F == null || on.F > 0.01)) body += part(id, 'load', `${arr(id, x, y, x, y + 54 * (on.F != null ? on.F : 1), 'a', 3)}${tx(x + 14, y + 44, giv(p, 'W', p.F, 'N'), { size: 20, color: 'a' })}`);
            if (p.yield_MPa) {
                const r = c.wires[0].stress / (p.yield_MPa * 1e6);
                body += part(id, 'yield', meter(300, 110, 200, r / 1.5, `stress ÷ yield: ${sig(r)}`, { limit: 1 / 1.5, color: 'v' }) + tx(300 + 200 / 1.5, 148, 'yield', { anchor: 'middle', size: 15 }));
            }
            body += tx(W - 12, 30, `${p.values === false ? 'd' : `d = ${gnum(ws[0].d_mm)} mm`}${ws.every(w => w.d_mm === ws[0].d_mm) ? '' : ' …'}`, { anchor: 'end', size: 18, color: 'pencil' });
            body += tx(W - 12, H - 8, 'extension magnified', { anchor: 'end', size: 15, color: 'pencil' });
            return figure(id, W, H, body, label, key([['ceiling', 'rigid support'], ...ws.map((w, i) => [`wire-${i + 1}`, w.name || `wire ${i + 1}`]), ...ws.map((w, i) => [`mass-${i + 1}`, `mass ${i + 1}`]), ['load', 'load W'],
                ...ws.map((w, i) => [`tension-${i + 1}`, `tension in ${w.name || `wire ${i + 1}`}`]), ['original', 'where the ends were before stretching'], ['yield', 'stress against the yield strength']]));
        }
    });

    /* ======================================================================
       Section 8.6  why mountains stop near 10 km: the rock at the base fails in shear when hρg passes its elastic limit
       ====================================================================== */
    const MT_GROW = 4;
    reg('mountain', {
        title: 'The highest a mountain can be: base stress hρg against the rock\'s elastic limit',
        use_when: 'Section 8.6: the stress at the base of a mountain of height h is hρg; once it passes the elastic limit of rock (about 30 × 10⁷ N m⁻²) the base flows, so h_max = σ/(ρg) ≈ 10 km, a little above Mt. Everest. Played, the mountain grows until its base gives.',
        params: {
            sigma: { type: 'number', min: 0.1, desc: 'elastic limit (critical shear stress) of the rock, 10⁸ N m⁻² (book 3)' },
            rho: { type: 'number', min: 100, desc: 'density of rock, kg m⁻³ (book 3 × 10³)' },
            g: { type: 'number', min: 0.1, desc: 'default 10, as in the book' },
            h_km: { type: 'number', min: 0, desc: 'height drawn, km (default: h_max; a slider to try heights)' },
            t: { type: 'number', min: 0, desc: 'time when played, s: the mountain grows from nothing' }
        },
        parts: 'mountain, base, everest, limit, stress',
        example: { sigma: 3, rho: 3000 },
        animate: { param: 't', end: () => MT_GROW + 0.6, label: 't' },
        controls(p) {
            const c = [{ param: 'sigma', label: 'elastic limit σ', min: 0.5, max: 6, step: 0.1, unit: '× 10⁸ Pa' }, { param: 'rho', label: 'density ρ', min: 1500, max: 6000, step: 100, unit: 'kg m⁻³' }];
            if (typeof p.h_km === 'number') c.unshift({ param: 'h_km', label: 'height h', min: 0, max: 20, step: 0.5, unit: 'km' });
            return c;
        },
        validate(p) { return checkParams(this.params, p); },
        compute(p) {
            const sg = (p.sigma || 3) * 1e8, rho = p.rho || 3000, g = p.g || 10, hmax = sg / (rho * g);
            const h = p.t != null ? 1.15 * hmax * ease(p.t / MT_GROW) : p.h_km != null ? p.h_km * 1e3 : hmax;
            return { h_max: hmax, h, base_stress: h * rho * g, sigma: sg, fails: h * rho * g > sg * (1 + 1e-9) };
        },
        readout(p) {
            const c = this.compute(p);
            return [['h_max = σ/(ρg)', sig(c.h_max / 1e3, 'km'), 'good'], ['height now', sig(c.h / 1e3, 'km')], ['stress at the base hρg', sig(c.base_stress, 'N m⁻²'), c.fails ? 'bad' : null],
                ['the base', c.fails ? 'past the elastic limit: the rock flows, the mountain sinks' : 'holds', c.fails ? 'bad' : 'good'], ['Mt. Everest', '8.85 km', 'note']];
        },
        render(p, id, label) {
            const c = this.compute(p), W = 600, H = 360, gy = 300, top = 60, km = (gy - top) / 15, X0 = 120, peak = Math.min(c.h, 15e3) / 1e3 * km;
            let body = '';
            // a tick scale of km on the left
            for (let k = 0; k <= 15; k += 5) body += ln(X0 - 60, gy - k * km, X0 - 54, gy - k * km, 'ink', 1.4) + tx(X0 - 64, gy - k * km + 6, `${k}`, { anchor: 'end', size: 16 });
            body += ln(X0 - 57, gy, X0 - 57, top - 6, 'ink', 1.4) + tx(X0 - 70, top - 14, 'km', { size: 16 });
            const mx = 300, half = 40 + peak * 0.9, sag = c.fails ? 6 : 0;
            body += part(id, 'mountain', peak > 0.5 ? `<path d="M${num(mx - half, 1)},${gy} L${num(mx - half * 0.35, 1)},${num(gy - peak * 0.72, 1)} L${num(mx - 14, 1)},${num(gy - peak + 6, 1)} L${mx},${num(gy - peak, 1)} L${num(mx + 18, 1)},${num(gy - peak + 9, 1)} L${num(mx + half * 0.4, 1)},${num(gy - peak * 0.66, 1)} L${num(mx + half, 1)},${gy} Z" style="fill:var(--sticky-gray, #D9D2C3);stroke:var(--ink)" stroke-width="2"${R(id)}/>`
                + `<path d="M${num(mx - 14, 1)},${num(gy - peak + 6, 1)} L${mx},${num(gy - peak, 1)} L${num(mx + 18, 1)},${num(gy - peak + 9, 1)} L${num(mx + 8, 1)},${num(gy - peak + 18, 1)} Z" style="fill:var(--paper, #FCFAF4);stroke:var(--ink)" stroke-width="1.2"/>` : '');
            body += ln(40, gy, 560, gy, 'ink', 2.2);
            body += part(id, 'base', `<rect x="${num(mx - half * 0.6, 1)}" y="${gy + 2}" width="${num(half * 1.2, 1)}" height="${6 + sag}" rx="3" style="fill:${c.fails ? 'var(--fig-a)' : 'var(--green)'}" opacity="0.75"/>`
                + (c.fails ? tx(mx, gy + 34, 'the base gives way', { anchor: 'middle', size: 17, color: 'a' }) : tx(mx, gy + 34, 'base holds', { anchor: 'middle', size: 17, color: 'green' })));
            body += part(id, 'everest', ln(X0 - 50, gy - 8.85 * km, 560, gy - 8.85 * km, 'pencil', 1.3, true) + tx(560, gy - 8.85 * km - 6, 'Mt. Everest 8.85 km', { anchor: 'end', size: 15, color: 'pencil' }));
            body += part(id, 'limit', ln(X0 - 50, gy - c.h_max / 1e3 * km, 560, gy - c.h_max / 1e3 * km, 'a', 1.6, '8 5') + tx(560, gy - c.h_max / 1e3 * km - 6, `h_max = σ/(ρg) = ${fmt(c.h_max / 1e3)} km`, { anchor: 'end', size: 16, color: 'a' }));
            body += part(id, 'stress', meter(370, 52, 190, c.base_stress / (1.2 * c.sigma), 'stress at the base, hρg', { limit: 1 / 1.2, color: c.fails ? 'a' : 'v' }) + tx(370 + 190 / 1.2, 86, 'elastic limit', { anchor: 'middle', size: 14 }));
            return figure(id, W, H, body, label, key([['mountain', 'mountain of height h'], ['base', 'rock at the base'], ['everest', 'height of Mt. Everest'], ['limit', 'highest possible mountain'], ['stress', 'stress at the base against the elastic limit']]));
        }
    });

    /* @@MORE@@ */

    F.phys = { fmt };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
